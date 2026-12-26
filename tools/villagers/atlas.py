"""Everything for one sex on one sheet, and in one .glb: python atlas.py male tiles out.glb [UAL1.glb UAL2.glb crowd.acts]

Each part of the .glb is something to wear, with the name of its material. How far to the right on the sheet a
corner lies says how it is dyed: 0 to 1 in the colour of the thing, 1 to 2 in that of the hair, 2 to 3 not at all.
Where blue is alone from 1 on, it says how much is there: hair, brows and lashes have holes."""

import glob
import io
import json
import struct
import sys
from PIL import Image
from scipy.ndimage import binary_erosion, distance_transform_edt, map_coordinates, gaussian_filter
from sheet import *

WIDE, HIGH = 4096, 2048
CLOTH = {"boots": "leather", "belt": "leather", "jerkin": "leather", "corset": "leather", "straw": "straw", "felt": "felt"}
BIG = np.random.default_rng(3).random((48, 48, 48))


def noise(P, often):
    q = np.moveaxis(P * often, -1, 0)
    return map_coordinates(BIG, q, order=1, mode="grid-wrap") - 0.5


def cloth(name, k):
    """what light a thing gives back before it is dyed, 0.62 in the middle"""
    P, ao = k["P"].astype(float), k["ao"].astype(float)
    if name == "coif":
        # So close to itself that nearly all of it would be in the dark.
        ao = 0.8 + 0.2 * ao
    kind = CLOTH.get(name, "wool")
    x = 0.62 * (0.35 + 0.65 * ao**1.2)
    worn = noise(P, 5) * 0.6 + noise(P, 13) * 0.4
    fine = noise(P, 90) + 0.7 * noise(P, 210)
    if kind == "leather":
        x *= 1 + 0.45 * worn + 0.22 * noise(P, 40) + 0.10 * fine
    elif kind == "straw":
        r = np.hypot(P[..., 0], P[..., 2] - P[..., 2][k["there"]].mean())
        a = np.arctan2(P[..., 0], P[..., 2] - P[..., 2][k["there"]].mean())
        s = (r + P[..., 1]) * 620
        x *= 1 + 0.20 * np.sin(s) + 0.13 * np.sin(a * 150 + np.floor(s / np.pi) * np.pi) + 0.4 * worn + 0.2 * fine
    else:
        x *= 1 + 0.22 * worn + (0.10 if kind == "felt" else 0.16) * fine
        # Mud along the ground.
        up = P[..., 1]
        x *= 1 - 0.42 * ss(0.30, 0.05, up + 0.12 * noise(P, 9)) * (name not in ("hose",))
    c = np.repeat(np.clip(x, 0, 1)[..., None], 3, 2)
    if kind == "wool":
        mud = 0.5 * ss(0.30, 0.05, P[..., 1] + 0.12 * noise(P, 9))[..., None]
        c = c * (1 - mud) + mud * c * np.array([1.12, 0.98, 0.78])
    return np.clip(c, 0, 1) ** (1 / 2.2)


def filled(a, there):
    at = distance_transform_edt(~there, return_distances=False, return_indices=True)
    return a[tuple(at)]


def packed(sizes, wide, high):
    """where each tile goes, or None"""
    sky = [(0, 0, wide)]  # left, height, width
    out = {}
    for i in sorted(range(len(sizes)), key=lambda i: (-sizes[i][1], -sizes[i][0])):
        w, h = sizes[i]
        best = None
        for a in range(len(sky)):
            x, y, room, b = sky[a][0], 0, 0, a
            while room < w and b < len(sky):
                y = max(y, sky[b][1])
                room += sky[b][2]
                b += 1
            if room >= w and y + h <= high and (best is None or (y + h, x) < best[:2]):
                best = (y + h, x, y)
        if best is None:
            return None
        top, x, y = best
        out[i] = (x, y)
        new = []
        for l, hh, ww in sky:
            r = l + ww
            if r <= x or l >= x + w:
                new.append((l, hh, ww))
                continue
            if l < x:
                new.append((l, hh, x - l))
            if r > x + w:
                new.append((x + w, hh, r - x - w))
        sky = sorted(new + [(x, top, w)])
    return out


def main():
    sex, tiles, out = sys.argv[1:4]
    things = []
    for f in sorted(glob.glob(f"{tiles}/{sex}_*.npz")):
        name = f.split(f"{sex}_")[-1][:-4]
        k = np.load(f)
        if "N" in k:
            there = k["there"] & (np.linalg.norm(k["N"].astype(float), axis=2) > 0.5)
            # What was baked along a rim is half of it something else.
            there = binary_erosion(there, iterations=2)
            col = filled(cloth(name, k), there)
            N = nrm(filled(k["N"].astype(np.float32), there))
            slot = np.zeros(len(k["t"]), int)
        else:
            col = k["colour"].astype(np.float32) / 255
            slot = k["slot"].copy()
            if col.shape[2] == 4:
                a = col[..., 3:]
                if "head" in name:
                    # The strip with eyes, brows and lashes.
                    s = np.zeros(col.shape[:2], bool)
                    s[1:129, 131:] = True
                    lash = np.concatenate([col[..., :1] * 0.4, col[..., :1] * 0, a], 2)
                    col = np.where(s[..., None], lash, col[..., :3])
                elif name.endswith("01") or name.endswith("02") or name.endswith("03") or name.endswith("04"):
                    # Hair: its colours go on under its holes.
                    g = filled(col[..., :1], a[..., 0] > 0.5)
                    col = np.concatenate([g, g, a], 2)
                    slot[:] = 1
                else:
                    col = col[..., :3]
            # The way it faces, corner by corner: laid on the sheet.
            N = spread_normals(k, col.shape[:2])
        things.append(dict(name=name, k=k, colour=col, N=N, slot=slot))
    scale = 1.0
    while True:
        size = [(int(t["colour"].shape[1] * scale) + 4, int(t["colour"].shape[0] * scale) + 4) for t in things]
        at = packed(size, WIDE, HIGH)
        if at:
            break
        scale -= 0.02
    print(sex, len(things), "things, tiles at", round(scale, 2), flush=True)
    colour, facing = np.zeros((HIGH, WIDE, 3), np.uint8), np.full((HIGH, WIDE, 3), 128, np.uint8)
    for i, t in enumerate(things):
        (w, h), (x, y) = size[i], at[i]
        for a, sheet in ((t["colour"], colour), (t["N"] * 0.5 + 0.5, facing)):
            p = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((w - 4, h - 4), Image.LANCZOS)
            sheet[y : y + h, x : x + w] = np.pad(np.asarray(p), ((2, 2), (2, 2), (0, 0)), "edge")
        t["uv"] = (t["k"]["uv"] * [w - 4, h - 4] + [x + 2, y + 2]) / [WIDE, HIGH]
    jpg = []
    for a, q in ((colour, 90), (facing, 90)):
        b = io.BytesIO()
        Image.fromarray(a[::-1]).save(b, "JPEG", quality=q, subsampling=0)
        jpg.append(b.getvalue())
    p = Body(sex).p
    write(out, things, p, jpg, sys.argv[4:7], sex)


def spread_normals(k, shape):
    """the corners' ways to face, painted over the triangles"""
    H, W = shape
    out, there = np.zeros((H, W, 3), np.float32), np.zeros((H, W), bool)
    uv, t, n = k["uv"] * [W, H], k["t"], k["Nv"]
    for q, c in zip(uv, t):
        lo, hi = np.floor(q.min(0) - 1).astype(int), np.ceil(q.max(0) + 1).astype(int)
        lo, hi = np.maximum(lo, 0), np.minimum(hi, [W, H])
        if (hi <= lo).any():
            continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0]) + 0.5, np.arange(lo[1], hi[1]) + 0.5)
        a, b, d = q
        den = (b[1] - d[1]) * (a[0] - d[0]) + (d[0] - b[0]) * (a[1] - d[1])
        if abs(den) < 1e-9:
            continue
        u = ((b[1] - d[1]) * (x - d[0]) + (d[0] - b[0]) * (y - d[1])) / den
        v = ((d[1] - a[1]) * (x - d[0]) + (a[0] - d[0]) * (y - d[1])) / den
        w = 1 - u - v
        ok = (u > -0.08) & (v > -0.08) & (w > -0.08)
        m = u[..., None] * n[c[0]] + v[..., None] * n[c[1]] + w[..., None] * n[c[2]]
        out[lo[1] : hi[1], lo[0] : hi[0]][ok] = m[ok]
        there[lo[1] : hi[1], lo[0] : hi[0]] |= ok
    return nrm(filled(out, there) + 1e-9)


def write(path, things, p, jpg, moves, sex):
    blob, views, accs = bytearray(), [], []

    def view(b):
        while len(blob) % 4:
            blob.append(0)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(b)})
        blob.extend(b)
        return len(views) - 1

    def acc(a, kind, ct, **more):
        accs.append({"bufferView": view(a.tobytes()), "componentType": ct, "count": len(a), "type": kind, **more})
        return len(accs) - 1

    names = BONES
    nodes = [{"name": b, "translation": (p[i] - (p[PARENT[i]] if PARENT[i] >= 0 else 0)).tolist()} for i, b in enumerate(names)]
    for i in range(len(names)):
        kids = [k for k in range(len(names)) if PARENT[k] == i]
        if kids:
            nodes[i]["children"] = kids
    back = np.tile(np.eye(4, dtype=np.float32), (len(names), 1, 1))
    back[:, 3, :3] = -p
    skin = {"joints": list(range(len(names))), "inverseBindMatrices": acc(back, "MAT4", 5126)}
    meshes, mats, roots = [], [], [0]
    total = 0
    for t in things:
        k = t["k"]
        v, f, w, more, uv = k["v"], k["t"], k["w"], k["more"], t["uv"].copy()
        uv[..., 0] += t["slot"][:, None]
        # A corner for each place on the sheet.
        key = np.concatenate([f.reshape(-1, 1).astype(float), np.round(uv.reshape(-1, 2) * 16384)], 1)
        _, first, ix = np.unique(key, axis=0, return_index=True, return_inverse=True)
        src = f.ravel()[first]
        P, U = v[src].astype(np.float32), uv.reshape(-1, 2)[first].astype(np.float32)
        U[:, 1] = 1 - U[:, 1]
        n = nrm(normals(v, f) + 1e-9)[src].astype(np.float32)
        four = np.argsort(-w[src], 1)[:, :4]
        h = np.take_along_axis(w[src], four, 1)
        h /= h.sum(1, keepdims=True)
        q = np.floor(h * 255).astype(int)
        q[:, 0] += 255 - q.sum(1)
        four = np.where(q > 0, four, 0)
        mats.append({"name": t["name"], "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "roughnessFactor": 0.85, "metallicFactor": 0}, "normalTexture": {"index": 1}, "alphaMode": "MASK" if t["slot"].max() == 1 and t["slot"].min() == 1 else "OPAQUE"})  # fmt: skip
        prim = {
            "attributes": {
                "POSITION": acc(P, "VEC3", 5126, min=P.min(0).tolist(), max=P.max(0).tolist()),
                "NORMAL": acc(n, "VEC3", 5126),
                "TEXCOORD_0": acc(U, "VEC2", 5126),
                "JOINTS_0": acc(four.astype(np.uint8), "VEC4", 5121),
                "WEIGHTS_0": acc(q.astype(np.uint8), "VEC4", 5121, normalized=True),
            },
            "indices": acc(ix.astype(np.uint16), "SCALAR", 5123),
            "material": len(mats) - 1,
        }  # fmt: skip
        m = more[src].astype(np.float32)
        if abs(m).max() > 1e-4:
            prim["targets"] = [{"POSITION": acc(m, "VEC3", 5126, min=m.min(0).tolist(), max=m.max(0).tolist())}]
        meshes.append({"name": t["name"], "primitives": [prim], **({"weights": [0], "extras": {"targetNames": ["stout"]}} if "targets" in prim else {})})
        nodes.append({"name": "wear_" + t["name"], "mesh": len(meshes) - 1, "skin": 0})
        roots.append(len(nodes) - 1)
        total += len(f)
    images = [{"bufferView": view(b), "mimeType": "image/jpeg"} for b in jpg]
    whole = {
        "asset": {"version": "2.0", "generator": "orion tools/villagers"}, "scene": 0, "scenes": [{"nodes": roots}],
        "nodes": nodes, "meshes": meshes, "materials": mats, "skins": [skin], "images": images,
        "samplers": [{}], "textures": [{"source": 0, "sampler": 0}, {"source": 1, "sampler": 0}],
    }  # fmt: skip
    if moves:
        from made import Library, Retold, moves_of, tracks, with_recorded
        from recorded import recorded

        on = Retold(sex)
        made = moves_of(on, [Library(m) for m in moves[:2]])
        whole["animations"] = tracks(with_recorded(made, recorded(on, moves[2], made["sit"].hips.mean(0))), p, acc)
    whole |= {"accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(blob)}]}
    j = json.dumps(whole, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    blob += b"\0" * (-len(blob) % 4)
    with open(path, "wb") as o:
        o.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(blob)))
        o.write(struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    print(path, total, "triangles", round((28 + len(j) + len(blob)) / 1e6, 2), "MB, pictures", [round(len(b) / 1e6, 2) for b in jpg], flush=True)


if __name__ == "__main__":
    main()
