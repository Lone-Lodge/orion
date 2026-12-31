"""Gives a figure that somebody else has made, and lets us use, our own bones and movements.

What is found stands as its maker left it, with its arms hanging. It keeps that shape: each of our bones is laid where the joint is
in it, and told how it is turned there from how the mannequin has it. All its pictures become one, laid out anew, with the ways its
skin faces worked out from the maker's own. `wear` in figures.py puts together what is found with what is made there."""
import io
import numpy as np
from scipy.spatial import cKDTree


class Found:
    """The corners, triangles and pictures of a .glb, with its height along y and its face towards z, as tall as `tall` metres. What is `beside` it, as a sword, is not
    reckoned with where its middle is and how tall it is. `fine`: what keeps so many times more of its triangles than all else. `as_bound`: as it was when its own bones were put in,
    and not in the pose it was left in. `upside_down`: some hang so. `weld`: corners that lie in one place become one, or a coarser scan has holes."""

    def __init__(self, path, tall, without=(), only=(), most=0, beside=(), fine={}, as_bound=False, upside_down=False, weld=False):
        import bpy, json, struct
        raw = open(path, "rb").read(); n = struct.unpack("<I", raw[12:16])[0]; self.j, self.bin = json.loads(raw[20:20 + n]), raw[28 + n:]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=path)
        for o in bpy.context.scene.objects:
            if as_bound and o.type == "ARMATURE": o.data.pose_position = "REST"
        bpy.context.view_layer.update()
        self.sheets, self.names, seen = [], [], {}
        V, F, U, N, M = [], [], [], [], []
        first = 0
        all_ = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.data.uv_layers and o.material_slots and not any(w in x for w in without for x in [o.name] + [m.name for m in o.data.materials if m]) and (not only or any(w in x for w in only for x in [o.name] + [m.name for m in o.data.materials if m]))]
        if weld:
            bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = all_[0]
            for o in all_: o.select_set(True)
            if len(all_) > 1: bpy.ops.object.join()
            o = bpy.context.view_layer.objects.active; all_ = [o]
            bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=max(o.dimensions) * 1e-5 / max(o.matrix_world.to_scale())); bpy.ops.object.mode_set(mode="OBJECT")
        whole = sum(len(o.data.polygons) for o in all_)
        for o in all_:
            if most and whole > most and len(o.data.polygons) > 400:
                bpy.context.view_layer.objects.active = o
                m = o.modifiers.new("d", "DECIMATE"); m.ratio = min(most / whole * max([1] + [x for w, x in fine.items() if any(w in s.material.name for s in o.material_slots)]), 1)
            me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
            me.calc_loop_triangles()
            m = np.array(o.matrix_world)
            v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            li = np.empty(len(me.loop_triangles) * 3, "i4"); me.loop_triangles.foreach_get("loops", li)
            vi = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", vi)
            n = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get("vector", n); n = n.reshape(-1, 3) @ np.linalg.inv(m[:3, :3])
            uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get("uv", uv)
            mi = np.empty(len(me.loop_triangles), "i4"); me.loop_triangles.foreach_get("material_index", mi)
            where = []
            for s in o.material_slots:
                if s.material.name not in seen: seen[s.material.name] = len(self.sheets); self.sheets.append(self.pictures_of(s.material.name)); self.names.append(s.material.name)
                where.append(seen[s.material.name])
            t = vi[li].reshape(-1, 3)
            if np.linalg.det(m[:3, :3]) < 0: t = t[:, ::-1]; li = li.reshape(-1, 3)[:, ::-1].reshape(-1)
            V.append(v); F.append(t + first); U.append(uv.reshape(-1, 2)[li].reshape(-1, 3, 2)); N.append(n[li].reshape(-1, 3, 3)); M.append(np.array(where)[mi]); first += len(v)
        swap = lambda x: np.stack([x[..., 0], x[..., 2], -x[..., 1]], -1)
        v, self.t, self.uv, n, self.m = swap(np.concatenate(V)), np.concatenate(F), np.concatenate(U), swap(np.concatenate(N)), np.concatenate(M)
        if upside_down: v, n = v * [-1, -1, 1], n * [-1, -1, 1]
        own = v[np.unique(self.t[~np.isin(self.m, [i for i, n in enumerate(self.names) if any(w in n for w in beside)])])]; low, high = own.min(0), own.max(0)
        self.tall = tall; self.size = tall / (high[1] - low[1]); self.off = np.array([(low[0] + high[0]) / 2, low[1], (low[2] + high[2]) / 2])
        self.v = (v - self.off) * self.size
        self.n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
        del self.bin

    def keeps(self, those):
        """Only the triangles in `those` are left."""
        self.t, self.uv, self.n, self.m = self.t[those], self.uv[those], self.n[those], self.m[those]

    def pictures_of(self, name):
        """Its colours, facings, and how rough and how metal it is: each a picture, or one number where it has none."""
        from PIL import Image
        j = self.j; all_ = j.get("materials", []); m = next((m for m in all_ if m.get("name") == name), None) or next((m for m in all_ if name.startswith(m.get("name", "?"))), {})

        def seen(at, how="RGB"):
            if at is None: return None
            v = j["bufferViews"][j["images"][j["textures"][at["index"]]["source"]]["bufferView"]]; o = v.get("byteOffset", 0)
            return np.asarray(Image.open(io.BytesIO(self.bin[o:o + v["byteLength"]])).convert(how), "f4") / 255
        srgb = lambda c: np.clip(np.array(c[:3], float), 0, 1) ** (1 / 2.2)
        shiny = m.get("extensions", {}).get("KHR_materials_pbrSpecularGlossiness")
        out = {"facing": seen(m.get("normalTexture"))}
        if shiny is None:
            p = m.get("pbrMetallicRoughness", {}); c, x = seen(p.get("baseColorTexture")), seen(p.get("metallicRoughnessTexture")); f = srgb(p.get("baseColorFactor", [1, 1, 1]))
            rough, metal = p.get("roughnessFactor", 1.), p.get("metallicFactor", 1.)
            return {**out, "colour": f if c is None else c * f.astype("f4"), "rough": rough if x is None else x[..., 1] * rough, "metal": metal if x is None else x[..., 2] * metal}
        # The older way says how much is thrown back straight and how glossy it is. What throws back much is metal, and that is its colour.
        c, x = seen(shiny.get("diffuseTexture")), seen(shiny.get("specularGlossinessTexture"), "RGBA")
        if c is None: c = np.ones((4, 4, 3), "f4") * srgb(shiny.get("diffuseFactor", [1, 1, 1]))
        if x is None: return {**out, "colour": c, "rough": 1 - shiny.get("glossinessFactor", 1.), "metal": 0.}
        if x.shape[:2] != c.shape[:2]: x = np.asarray(Image.fromarray((x * 255).astype("u1")).resize(c.shape[1::-1]), "f4") / 255
        metal = step(.42, .62, x[..., :3].mean(-1)); return {**out, "colour": c * (1 - metal[..., None]) + x[..., :3] * metal[..., None], "rough": 1 - x[..., 3] * shiny.get("glossinessFactor", 1.), "metal": metal}

    @classmethod
    def sheet(cls, v, t, uv, picture):
        """Cloth of our own, with a picture on it. `uv` is where each corner is on it."""
        f = cls.__new__(cls); f.v, f.t, f.uv, f.m, f.sheets, f.names = v, t, uv[t], np.zeros(len(t), int), [picture], ["cloth"]
        n = np.zeros_like(v); p = v[t]; x = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        for i in range(3): np.add.at(n, t[:, i], x)
        f.n = (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9))[t]
        return f

    def turned(self, m):
        """Turned and moved by a matrix of four by four, as a sword into a hand."""
        self.v = self.v @ m[:3, :3].T + m[:3, 3]; self.n = self.n @ m[:3, :3].T
        return self


def read(picture, uv):
    """A picture between its points, over and over past its edges."""
    if np.ndim(picture) < 2: return np.tile(picture, (len(uv), 1)) if np.ndim(picture) == 1 else np.full(len(uv), picture)
    h, w = picture.shape[:2]
    x, y = uv[:, 0] * w - .5, (1 - uv[:, 1]) * h - .5
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j
    if picture.ndim > 2: u, v = u[:, None], v[:, None]
    at = lambda a, b: picture[b % h, a % w]
    return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v


def laid_out(v, t, uv, margin=.0012):
    """Each piece of the pictures as large as it is on the figure, and all of them beside each other on one."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new("m"); me.from_pydata(v.tolist(), [], t.tolist()); o = bpy.data.objects.new("m", me)
    assert len(me.polygons) == len(t)
    bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    me.uv_layers.new(name="a"); me.uv_layers[0].data.foreach_set("uv", uv.reshape(-1).astype("f4"))
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=margin, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    out = np.empty(len(me.loops) * 2, "f4"); o.data.uv_layers[0].data.foreach_get("uv", out)
    return out.reshape(-1, 3, 2).astype(float)


def tangents(f):
    """Which way each picture's right is on the skin, evenly round each corner."""
    p = f.v[f.t]; e1, e2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]
    d1, d2 = f.uv[:, 1] - f.uv[:, 0], f.uv[:, 2] - f.uv[:, 0]
    r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; hand = np.sign(r); hand[hand == 0] = 1
    T = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) * hand[:, None]
    key = np.concatenate([np.repeat(f.t.reshape(-1, 1), 1, 1), np.round(f.uv.reshape(-1, 2) * 4096).astype(int), np.repeat(hand > 0, 3)[:, None]], 1)
    _, back = np.unique(key, axis=0, return_inverse=True); back = back.ravel()
    s = np.zeros((back.max() + 1, 3)); np.add.at(s, back, np.repeat(T, 3, 0))
    return s[back].reshape(-1, 3, 3), hand


def painted(f, new, wide):
    """What is seen at each point of the new picture: colour and facing, and beside them how rough it is and how metal."""
    from figures import _spots
    T, hand = tangents(f)
    on, tri, p, q = _spots(new.reshape(-1, 2), np.arange(len(f.t) * 3).reshape(-1, 3), wide)
    k = on > 0; tri, w = tri[k], np.stack([p[k], q[k], 1 - p[k] - q[k]], 1)
    blend = lambda x: (x[tri] * w[..., None]).sum(1)
    uv, N, t = blend(f.uv), blend(f.n), blend(T)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    t -= N * (t * N).sum(1, keepdims=True); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    b = np.cross(N, t) * hand[tri][:, None]
    c, face, rough, metal = np.zeros((len(tri), 3)), N.copy(), np.zeros(len(tri)), np.zeros(len(tri))
    for i, s in enumerate(f.sheets):
        m = f.m[tri] == i
        if not m.any(): continue
        c[m] = read(s["colour"], uv[m]); rough[m] = read(s["rough"], uv[m]); metal[m] = read(s["metal"], uv[m])
        if s["facing"] is not None:
            x = read(s["facing"], uv[m]) * 2 - 1
            face[m] = t[m] * x[:, :1] + b[m] * x[:, 1:2] + N[m] * np.maximum(x[:, 2:], .05)
    face /= np.maximum(np.linalg.norm(face, axis=1, keepdims=True), 1e-9)
    return k, blend(f.v[f.t]), np.array(f.names)[f.m[tri]], c, face, rough, metal


# --- Its bones ---

def turn_to(a, b):
    """The shortest turn from one way to another."""
    from scipy.spatial.transform import Rotation
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); x = np.cross(a, b); s = np.linalg.norm(x)
    return np.eye(3) if s < 1e-9 else Rotation.from_rotvec(x / s * np.arctan2(s, a @ b)).as_matrix()


def islands(v, t):
    """Which piece each corner belongs to: what hangs together, where corners in the same place are one."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _, back = np.unique(np.round(v * 2e4).astype(int), axis=0, return_inverse=True); back = back.ravel()
    e = back[t]; n = back.max() + 1
    g = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 2]])), (n, n))
    return connected_components(g, directed=False)[1][back]


def held_by(v, t, names, joints, ends, wide, seam=.022, firm=.30, only=None):
    """How much each bone holds of each corner. `joints` are where the bones begin and `ends` where they end, `wide` how far out the
    skin is round each. A piece smaller than `firm` metres is a plate or a strap, and all of it goes one way."""
    d = np.empty((len(v), len(joints)))
    for i, (a, b) in enumerate(zip(joints, ends)):
        if wide[i] == 0: d[:, i] = 99; continue
        ab = b - a; u = np.clip(((v - a) @ ab) / max(ab @ ab, 1e-9), 0, 1); d[:, i] = np.linalg.norm(v - a - u[:, None] * ab, axis=1) / wide[i]
    # An arm holds nothing on the other side of the body, nor a leg.
    for i, n in enumerate(names):
        if n.endswith("_l"): d[v[:, 0] < -.03, i] = 99
        if n.endswith("_r"): d[v[:, 0] > .03, i] = 99
    if only is not None: only(v, d)
    w = np.exp(-(d - d.min(1, keepdims=True)) / (seam / .1)); w[d > 90] = 0; w /= w.sum(1, keepdims=True)
    # A little of what each has goes to who is beside it, so that skin bends and does not tear. Corners in the same place are one.
    from rig import neighbours, even
    u, back = np.unique(np.round(v * 1e5).astype(int), axis=0, return_inverse=True); back = back.ravel()
    one = np.zeros((len(u), len(joints))); one[back] = w; w = even(neighbours(len(u), back[t]), one, 4)[back]; w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
    k = islands(v, t); many = k.max() + 1
    low, high = np.full((many, 3), 9.), np.full((many, 3), -9.); np.minimum.at(low, k, v); np.maximum.at(high, k, v)
    # A heel lies right under the shin and is still the foot's, as all that ends below the ankle is.
    for side in ("_l", "_r"):
        shin, foot = names.index("shin" + side), names.index("foot" + side); under = (high[:, 1] < joints[foot][1] + .005)[k]
        w[under, foot] += w[under, shin]; w[under, shin] = 0
    small = np.linalg.norm(high - low, axis=1) < firm
    s, c = np.zeros((many, len(joints))), np.zeros(many); np.add.at(s, k, w); np.add.at(c, k, 1)
    s = s / c[:, None]; s = np.where(s < .25 * s.max(1, keepdims=True), 0, s) ** 2; s /= s.sum(1, keepdims=True)
    w[small[k]] = s[k][small[k]]
    return w, k


# What each limb ends in: who comes after a bone, and how far out the skin is round it, in parts of the height.
AFTER = {"hips": "waist", "waist": "belly", "belly": "chest", "chest": "neck", "neck": "head", "shoulder": "arm", "arm": "fore", "fore": "hand", "hand": "grip", "grip": "curl", "thigh": "shin", "shin": "foot", "foot": "toes"}
WIDE = {"hips": .085, "waist": .080, "belly": .085, "chest": .095, "neck": .038, "head": .055, "shoulder": .055, "arm": .036, "fore": .028, "hand": .022, "grip": .020, "curl": .018, "thigh": .048, "shin": .034, "foot": .028, "toes": .026}


def boned(f, found, where, wide={}, aims={}):
    """Lays the bones of a Figure in what is found. `where` says for each joint of the middle and the left side where it is, in parts of
    the height: across, up and ahead. A bone whose name is not there stays put. `aims` says which way what a hand holds points, for "_l" or "_r":
    the mannequin holds everything straight ahead."""
    from figures import NAMES, UP, INDEX
    tall = found.tall; here = f.rest.copy(); limb = lambda n: n[:-2] if n[-2:] in ("_l", "_r") else n
    for n in NAMES:
        # A name with its side goes before one without: not everybody stands alike on both.
        k = where.get(n, where.get(limb(n)))
        if k is None: continue
        side = -1 if n.endswith("_r") else 1
        here[INDEX[n]] = np.array([k[0] * side, k[1], k[2]]) * tall
    # How each is turned from how the mannequin has it: the arms hang here and are held straight out there.
    turns = np.tile(np.eye(3), (len(NAMES), 1, 1)); flat = f.rest.copy()
    for i, n in enumerate(NAMES):
        a = AFTER.get(limb(n)); a = None if a is None or limb(n) not in ("arm", "fore", "hand", "grip", "thigh", "shin", "foot") else INDEX[a + n[-2:]]
        if a is not None: turns[i] = turn_to(here[a] - here[i], f.rest[a] - f.rest[i])
        elif limb(n) in ("curl", "toes"): turns[i] = turns[UP[i]]
    for side, way in aims.items():
        i = INDEX["hand" + side]; R = turn_to(turns[i] @ way, np.array([0, 0, 1.]))
        for n in ("hand", "grip", "curl"): turns[INDEX[n + side]] = R @ turns[INDEX[n + side]]
    for i, u in enumerate(UP):
        flat[i] = here[i] if u < 0 else flat[u] + turns[u] @ (here[i] - here[u])
    # The soles are on the ground when the legs are straight.
    lower = flat[INDEX["foot_l"]][1] - here[INDEX["foot_l"]][1]; flat[:, 1] -= lower
    f.legs = flat[0, 1] / (f.rest[0, 1] / f.legs)
    f.rest, f.here, f.turns, f.found = flat, here, turns, found
    f.wide = np.array([{**WIDE, **wide}.get(limb(n), 0) for n in NAMES]) * tall
    return f


def ends_of(f):
    from figures import NAMES, INDEX
    out = f.here.copy()
    for i, n in enumerate(NAMES):
        side = n[-2:] if n[-2:] in ("_l", "_r") else ""; a = AFTER.get(n[:-2] if side else n)
        if a: out[i] = f.here[INDEX[a + side if a + side in INDEX else a]]
        elif n.startswith("curl") : out[i] = f.here[i] + (f.here[i] - f.here[INDEX["grip" + side]]) * 1.2
        elif n.startswith("toes"): out[i] = f.here[i] + [0, 0, .05]
        elif n == "head": out[i] = f.here[i] + [0, .13, 0]
    return out


def fabric(folder, tint=(1, 1, 1)):
    """A cloth of Poly Haven's (CC0), as three pictures in a folder: `diff`, `nor_gl` and `rough`."""
    import glob
    from PIL import Image
    x = {k: np.asarray(Image.open(glob.glob(f"{folder}/*_{k}_*.jpg")[0]).convert("RGB"), "f4") / 255 for k in ("diff", "nor_gl", "rough")}
    return {"colour": x["diff"] * tint, "facing": x["nor_gl"], "rough": x["rough"][..., 0], "metal": 0.}


def as_a_sword(f, hilt, long):
    """Lays what is found with its point along z, its guard across and its flat side up, and its grip round `hilt`."""
    v = f.v - f.v.mean(0); way = np.linalg.svd(v[::7], full_matrices=False)[2]
    on = v @ way[0]; bins = np.linspace(on.min(), on.max(), 60); out = np.abs(v @ way[1])
    guard = bins[np.argmax([out[(on >= a) & (on <= b)].max(initial=0) for a, b in zip(bins[:-1], bins[1:])])] + (bins[1] - bins[0]) / 2
    ahead = 1 if on.max() - guard > guard - on.min() else -1
    z, x = way[0] * ahead, way[1]; y = np.cross(z, x); R = np.stack([x, y, z]); s = long / (on.max() - on.min())
    f.v = v @ R.T * s; f.n = f.n @ R.T; f.v = f.v + hilt + [0, 0, .085 - guard * ahead * s]
    return f


def in_hand(f, thing, bone="hand_r"):
    """What is made as the mannequin holds it, straight ahead, laid as the hand of this one has it, and held by that hand alone."""
    from figures import NAMES, INDEX
    i = INDEX[bone]; thing.v = f.here[i] + (thing.v - f.rest[i]) @ f.turns[i]; thing.n = thing.n @ f.turns[i]
    return np.tile(np.eye(len(NAMES))[i], (len(thing.v), 1))


class Piece:
    """What one figure is put together of: corners, triangles, where they are on its own picture, what holds them, and how it is painted."""

    def __init__(self, found, holds, change=None): self.f, self.holds, self.change, self.dyed = found, holds, change, None
    v = property(lambda s: s.f.v); t = property(lambda s: s.f.t); uv = property(lambda s: s.f.uv); n = property(lambda s: s.f.n)

    def paint(self, new, wide):
        k, at, of, c, face, rough, metal = painted(self.f, new, wide)
        glow = np.zeros(len(c))
        if self.change is not None: c, rough, metal, glow = self.change(at, of, c, rough, metal, glow)
        return k, c, face, rough, metal, glow


def cloak(rows, picture, many=(44, 64), long=1.33, seed=3):
    """A heavy cloak that hangs from the shoulders in folds, worn to threads along its hem. `rows` are the places of the bones it hangs in, three rows of six."""
    r = np.random.default_rng(seed); w, h = many
    u, s = np.meshgrid(np.linspace(-1, 1, w + 1), np.linspace(0, 1, h + 1))
    wave = lambda x: sum(np.interp(x, np.linspace(-1, 1, 9), r.random(9) * 2 - 1) * k for k in (.03, .02))
    hem = (wave(u) + .012 * (r.random(u.shape) - .5)) * step(.8, 1, s); down = s * long + hem
    # Gathered at the neck and wide below; the folds begin small and grow, no two as wide, and some of them die out on the way down.
    half = .205 + .20 * s ** 1.1; turn = u * (1.15 - .25 * s); at = u + .16 * np.sin(u * 4.1 + 1.1) + .06 * np.sin(s * 3 + u * 2)
    folds = (np.cos(at * 8.5 + .5) * .5 + np.cos(at * 21 + 1.3 + s) * .24 * (1 - .8 * s) + np.cos(u * 4.3 - .8) * .4) * (.007 + .034 * s ** .8)
    top = (rows[0][0] + rows[2][0]) / 2; low = (rows[0][5] + rows[2][5]) / 2; lean = (low - top) / max(np.linalg.norm(low - top), 1e-9)
    p = np.stack([half * np.sin(turn) / np.sin(1.15) + folds * .35 * np.sin(turn * 2), 0 * u, .115 * (1 - np.cos(turn)) * (1 - .35 * s) - folds], -1) + top + down[..., None] * lean
    v = p.reshape(-1, 3); i = np.arange((w + 1) * (h + 1)).reshape(h + 1, w + 1)
    a, b, c, d = (x.reshape(-1) for x in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]))
    t = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    f = Found.sheet(v, t, np.stack([u.reshape(-1) * .85, 1 - down.reshape(-1)], 1) * 2.4, picture)
    # Held by the row to each side and the bone above and below.
    x = np.clip(u.reshape(-1) + 1, 0, 1.9999); j = x.astype(int); fx = x - j
    y = np.clip(down.reshape(-1) / .2366, 0, 4.9999); k = y.astype(int); fy = y - k
    return f, [(j, k, (1 - fx) * (1 - fy)), (j + 1, k, fx * (1 - fy)), (j, k + 1, (1 - fx) * fy), (j + 1, k + 1, fx * fy)]


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
