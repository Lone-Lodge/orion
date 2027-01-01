"""Goes over the people of the town (kits/villagers) once more, for who meets them face to face: cloth that is woven, worn and muddy at the hem, leather
that is smooth, hats and shoulders that are round, and hair that no scalp comes through.
    python3 folk.py old.glb new.glb
It takes the figures as they were first made (git show ef5b131:kits/villagers/male.glb), so it is not to be run on its own work."""
import io, json, os, struct, sys

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

import dress, figures
from figures import FOUND, _spots, rough as uneven, step

KINDS = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
HAIR = ("short", "long", "ponytail", "braid", "afro", "bob")
SKIN = ("head", "hands", "chest", "forearms")
LEATHER = ("belt", "boots")
WOOD = ("lute", "flute", "drum", "mug", "basket", "stick", "straw")
# What one sees the outline of, and what is worn next to the skin.
ROUND = ("felt", "straw", "coif", "shirt", "shift", "rolled", "bodice")
NEXT = ("shirt", "shift", "rolled", "bodice", "robe")


class Sheets:
    """A .glb taken apart, and put together again."""

    def __init__(self, path):
        raw = open(path, "rb").read(); n = struct.unpack("<I", raw[12:16])[0]; self.j = json.loads(raw[20:20 + n]); b = raw[28 + n:]
        self.bytes = [b[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]] for v in self.j["bufferViews"]]

    def got(self, i):
        a = self.j["accessors"][i]; o = a.get("byteOffset", 0); w = WIDTHS[a["type"]]
        return np.frombuffer(self.bytes[a["bufferView"]], KINDS[a["componentType"]], a["count"] * w, o).reshape(-1, w).copy()

    def put(self, i, x):
        a = self.j["accessors"][i]; x = x.astype(KINDS[a["componentType"]]); a["count"] = x.size // WIDTHS[a["type"]]
        a.pop("byteOffset", None); self.j["bufferViews"].append({"buffer": 0}); self.bytes.append(x.tobytes()); a["bufferView"] = len(self.bytes) - 1
        if "min" in a: x = x.reshape(-1, WIDTHS[a["type"]]); a["min"], a["max"] = x.min(0).tolist(), x.max(0).tolist()

    def picture(self, i): return np.asarray(Image.open(io.BytesIO(self.bytes[self.j["images"][i]["bufferView"]])).convert("RGB"), "f4") / 255

    def draw(self, i, x, quality, **more):
        b = io.BytesIO(); Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype("u1")).save(b, "JPEG", quality=quality, optimize=True, **more)
        self.j["bufferViews"].append({"buffer": 0}); self.bytes.append(b.getvalue()); new = {"bufferView": len(self.bytes) - 1, "mimeType": "image/jpeg"}
        if i < len(self.j["images"]): self.j["images"][i] = new
        else: self.j["images"].append(new); self.j["textures"].append({"source": i})

    def adds(self, name, m):
        """A new part that hangs on the same bones as the one it is `like`."""
        j = self.j; like = m["like"]["at"]
        def one(a, x, kind):
            j["accessors"].append({k: v for k, v in j["accessors"][a].items() if k not in ("min", "max", "sparse")} | {"type": kind} | ({"min": 0, "max": 0} if kind == "VEC3" else {})); self.put(len(j["accessors"]) - 1, x); return len(j["accessors"]) - 1
        a = like["attributes"]; much = np.round(m["much"] * 255) if m["much8"] else m["much"]
        p = {"attributes": {"POSITION": one(a["POSITION"], m["v"], "VEC3"), "NORMAL": one(a["NORMAL"], m["n"], "VEC3"), "TEXCOORD_0": one(a["TEXCOORD_0"], m["uv"], "VEC2"), "JOINTS_0": one(a["JOINTS_0"], m["bones"], "VEC4"), "WEIGHTS_0": one(a["WEIGHTS_0"], much, "VEC4")}, "indices": one(like["indices"], m["t"].reshape(-1), "SCALAR"), "material": len(j["materials"])}
        j["materials"].append({**j["materials"][like["material"]], "name": name, "alphaMode": "MASK" if m["uv"][:, 0].max() > 1 else "OPAQUE"}); mesh = {"name": name, "primitives": [p]}
        if m["stout"] is not None: p["targets"] = [{"POSITION": one(a["POSITION"], m["stout"], "VEC3")}]; mesh |= {"weights": [0], "extras": {"targetNames": ["stout"]}}
        j["meshes"].append(mesh); skin = next(n["skin"] for n in j["nodes"] if "skin" in n); j["nodes"].append({"name": f"wear_{name}", "mesh": len(j["meshes"]) - 1, "skin": skin}); j["scenes"][0]["nodes"].append(len(j["nodes"]) - 1); print(name, len(m["v"]), len(m["t"]))

    def write(self, path):
        used = sorted({a["bufferView"] for a in self.j["accessors"]} | {i["bufferView"] for i in self.j["images"]}); place = {b: k for k, b in enumerate(used)}
        blob, views = bytearray(), []
        for b in used:
            while len(blob) % 4: blob.append(0)
            views.append({**{k: v for k, v in self.j["bufferViews"][b].items() if k in ("target", "byteStride")}, "buffer": 0, "byteOffset": len(blob), "byteLength": len(self.bytes[b])}); blob.extend(self.bytes[b])
        while len(blob) % 4: blob.append(0)
        for x in self.j["accessors"] + self.j["images"]: x["bufferView"] = place[x["bufferView"]]
        self.j["bufferViews"], self.j["buffers"] = views, [{"byteLength": len(blob)}]
        s = json.dumps(self.j, separators=(",", ":")).encode(); s += b" " * (-len(s) % 4)
        with open(path, "wb") as o: o.write(struct.pack("<4sII", b"glTF", 2, 28 + len(s) + len(blob)) + struct.pack("<I4s", len(s), b"JSON") + s + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def rounder(m, least=.9):
    """New corners in the middle of the edges that bend, out on the bow that the facings of the old ones tell of. What is flat stays as it is."""
    t = m["t"]; e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); u, back = np.unique(e, axis=0, return_inverse=True); back = back.ravel(); k = len(t)
    # An edge where the cloth is sewn has its like on the other side, and the two are to do the same.
    first, same = dress.welded(m["v"]); way = np.round((m["n"][u[:, 0]] * m["n"][u[:, 1]]).sum(1), 6); pair = np.sort(same[u], 1); _, of = np.unique(pair, axis=0, return_inverse=True); of = of.ravel(); low = np.full(of.max() + 1, 2.); np.minimum.at(low, of, way)
    bends = low[of] < least; where = np.full(len(u), -1); where[bends] = np.arange(bends.sum()) + len(m["v"]); u = u[bends]; back = where[back]
    a, b = u.T; v, n = m["v"], m["n"]; mid = (v[a] + v[b]) / 2
    on = lambda i: mid - n[i] * ((mid - v[i]) * n[i]).sum(1, keepdims=True)
    # Where the cloth has a hard fold it stays one.
    bow = np.clip((n[a] * n[b]).sum(1, keepdims=True) * 2 - .6, 0, 1); new = mid + (.5 * (on(a) + on(b)) - mid) * .75 * bow
    f = n[a] + n[b]; f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9)
    # Which bones hold a new corner: the four that have most of it, of those that hold the two.
    many = max(m["bones"].max() + 1, 1); w = np.zeros((len(u), many))
    for i in (a, b):
        for c in range(4): np.add.at(w, (np.arange(len(u)), m["bones"][i, c]), m["much"][i, c] * .5)
    top = np.argsort(-w, 1)[:, :4]; much = np.take_along_axis(w, top, 1); much /= much.sum(1, keepdims=True)
    if m["much8"]: big = np.floor(much * 255); big[np.arange(len(big)), 0] += 255 - big.sum(1); much = big / 255
    x, y, z = back[:k], back[k:2 * k], back[2 * k:]
    out = []
    for (p, q, r_), mids in zip(t, np.stack([x, y, z], 1)):
        on = mids >= 0
        if on.all(): i, j, l = mids; out += [(p, i, l), (i, q, j), (l, j, r_), (i, j, l)]
        elif not on.any(): out.append((p, q, r_))
        else:
            # Turned so that the first edge has a new corner, and with two of them the second too.
            c = (p, q, r_); s = next(s for s in range(3) if on[s] and (on.sum() == 1 or on[(s + 1) % 3])); p_, q_, l_ = c[s], c[(s + 1) % 3], c[(s + 2) % 3]; i, j = mids[s], mids[(s + 1) % 3]
            out += [(p_, i, l_), (i, q_, l_)] if on.sum() == 1 else [(i, q_, j), (p_, i, j), (p_, j, l_)]
    m["t"] = np.array(out)
    m["v"], m["n"], m["uv"] = np.concatenate([v, new]), np.concatenate([n, f]), np.concatenate([m["uv"], (m["uv"][a] + m["uv"][b]) / 2])
    m["shapes"] = [(i, np.concatenate([x, (x[a] + x[b]) / 2])) for i, x in m["shapes"]]
    m["bones"], m["much"] = np.concatenate([m["bones"], top]), np.concatenate([m["much"], much])


def out_of(m, body, far, near=.05):
    """Moves what lies inside `body`, or closer than `far` to its skin, out to there."""
    way, i = cKDTree(body[0]).query(m["v"], 4); w = 1 / np.maximum(way, 1e-4); w /= w.sum(1, keepdims=True)
    n = (body[1][i] * w[..., None]).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); q = (body[0][i] * w[..., None]).sum(1)
    d = ((m["v"] - q) * n).sum(1); m["v"] = m["v"] + n * (np.clip(far - d, 0, .02) * (way[:, 0] < near))[:, None]


def woven(P, N, picture, facing, size):
    """The colour and the facing of a cloth that is `size` metres wide, laid on from the three sides."""
    w = np.abs(N) ** 4; w /= w.sum(1, keepdims=True); c, f = np.zeros(len(P)), np.zeros((len(P), 3)); wide = picture.shape[0]
    for i, (a, b) in enumerate(((2, 1), (0, 2), (0, 1))):
        x, y = (np.floor(P[:, k] / size * wide).astype(int) % wide for k in (a, b)); c += w[:, i] * picture[y, x]
        f[:, a] += w[:, i] * facing[y, x, 0]; f[:, b] += w[:, i] * facing[y, x, 1]
    return c, f


def gone_over(old, new):
    g = Sheets(old); ms = {}
    for mesh in g.j["meshes"]:
        p = mesh["primitives"][0]; a = p["attributes"]; much = g.got(a["WEIGHTS_0"]).astype(float); eight = g.j["accessors"][a["WEIGHTS_0"]]["componentType"] == 5121
        ms[mesh["name"]] = {"at": p, "v": g.got(a["POSITION"]).astype(float), "n": g.got(a["NORMAL"]).astype(float), "uv": g.got(a["TEXCOORD_0"]).astype(float), "bones": g.got(a["JOINTS_0"]).astype(int), "much": much / (255 if eight else 1), "much8": eight, "t": g.got(p["indices"]).reshape(-1, 3).astype(int),
                            "shapes": [(i, g.got(i)) for x in p.get("targets", []) for i in x.values()]}
    is_a = lambda name, of: name.startswith(of)
    # The skulls under the hair, without eyes and lashes.
    skull = [np.concatenate([m[k][m["uv"][:, 0] < 1] for n, m in ms.items() if is_a(n, "head")]) for k in ("v", "n")]; body = (ms["chest"]["v"], ms["chest"]["n"])
    for name, m in ms.items():
        if is_a(name, HAIR): out_of(m, skull, .007)
        if is_a(name, NEXT): out_of(m, body, .008)
        if name in ROUND: rounder(m)
        if is_a(name, NEXT): out_of(m, body, .008)
    names = [g.j["nodes"][i]["name"] for i in g.j["skins"][0]["joints"]]; who = "female" if "skirt" in ms else "male"; wide, high = Image.open(io.BytesIO(g.bytes[g.j["images"][0]["bufferView"]])).size
    new_ones = dress.dressed(ms, skull, names, who, np.array([wide, high])); marks = {n: dress.face_marks(m, None) for n, m in ms.items() if is_a(n, "head")}
    colour, face = g.picture(0), g.picture(1); high, wide = colour.shape[:2]; third = np.full((high, wide, 3), (0, .9, 0), "f4")
    def cloth_of(what):
        have = os.listdir(f"{FOUND}/cloth/{what}"); one = lambda *w: np.asarray(Image.open(f"{FOUND}/cloth/{what}/" + next(x for x in have if any(y in x for y in w))).convert("RGB").resize((1024, 1024)), "f4") / 255
        c = one("diff").mean(-1); return c / c.mean(), (one("nor")[..., :2] * 2 - 1) * [1, -1]
    linen = cloth_of("rough_linen")
    for name, m in ms.items():
        uv = m["uv"]; uv = np.stack([uv[:, 0] % 1, uv[:, 1]], 1)[m["t"]].reshape(-1, 2)
        # The sheet is twice as wide as it is high.
        square = uv * [1, high / wide]; on, tri, p, q = _spots(square, np.arange(len(uv)).reshape(-1, 3), wide); k = on[:high] > 0
        if is_a(name, HAIR): third[k] = (0, .55, 0); continue
        if is_a(name, SKIN):
            third[k] = (0, .52, 0)
            if not is_a(name, "head"): continue
            # The eyes and lashes of a head lie in the picture beside its skin.
            own = (uv.reshape(-1, 3, 2)[tri, 0, 1] * 0 + (m["uv"][m["t"]][:, 0, 0] < 1)[tri])[:high] > 0; k = k & own
        w = np.stack([p[:high][k], q[:high][k], 1 - p[:high][k] - q[:high][k]], 1); tr = m["t"][tri[:high][k]]
        P, N = ((m[x][tr] * w[..., None]).sum(1) for x in ("v", "n")); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        if is_a(name, "head"): colour[k], face[k] = dress.lived_in(P, N, colour[k], face[k], marks[name], who == "male", int(name[4:])); continue
        if is_a(name, WOOD): third[k] = (0, .62, 0); continue
        big, small = uneven(P, 6, 3), uneven(P, 45, 2); mud = step(.42, .02, P[:, 1]) * (.35 + big)
        if is_a(name, LEATHER) or name in ("jerkin", "corset"):
            third[k] = np.stack([big * 0, .50 + .28 * small + .15 * np.clip(mud, 0, 1), big * 0], 1); colour[k] = colour[k] * (.72 + .5 * small * big + .12 * big)[:, None]
        else:
            thick = name in ("cloak", "mantle", "robe", "skirt", "kilt", "overskirt", "shawl", "hose", "trousers", "felt"); c, f = woven(P, N, *linen, .30 if thick else .22)
            f -= N * (f * N).sum(1, keepdims=True); d = face[k] * 2 - 1 + f * (.9 if thick else .6); face[k] = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9) * .5 + .5
            worn = .74 + .34 * big + .14 * small; colour[k] = colour[k] * (np.clip(.45 + .55 * c, .55, 1.3) * worn)[:, None]; third[k] = (0, .93, 0)
        # Mud, and dirt that no wash takes, low on all of it.
        mud = (np.clip(mud, 0, 1) * .6)[:, None]; colour[k] = colour[k] * (1 - mud) + colour[k] * np.array([.52, .43, .33]) * mud
    dress.stances(g)
    dress.draws_sheets(colour, face, third, dress.ROOM[who])
    for name, m in new_ones.items(): g.adds(name, m)
    for m in ms.values():
        a = m["at"]["attributes"]; g.put(a["POSITION"], m["v"]); g.put(a["NORMAL"], m["n"]); g.put(a["TEXCOORD_0"], m["uv"]); g.put(a["JOINTS_0"], m["bones"])
        g.put(a["WEIGHTS_0"], np.round(m["much"] * 255) if m["much8"] else m["much"]); g.put(m["at"]["indices"], m["t"].reshape(-1))
        for i, x in m["shapes"]: g.put(i, x)
    g.draw(0, colour, 90); g.draw(1, face, 88, subsampling=0); g.draw(2, third[::2, ::2], 88)
    for x in g.j["materials"]: x["pbrMetallicRoughness"].update({"metallicRoughnessTexture": {"index": 2}, "metallicFactor": 1, "roughnessFactor": 1})
    g.write(new)


if __name__ == "__main__": gone_over(*sys.argv[1:3])
