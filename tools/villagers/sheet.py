"""One thing made ready: few triangles, laid flat on a tile, with what the fine one looked like painted on it.

python sheet.py male kilt clothes tiles"""

import ctypes
import sys
import meshoptimizer as mo
from garments import *

# How many triangles near by, and how large a tile: wide, high.
SIZE = {
    "hose": (1300, 384, 512), "trousers": (1700, 512, 640), "boots": (900, 384, 384), "shirt": (2600, 768, 640),
    "rolled": (2300, 640, 640), "jerkin": (1300, 512, 512), "kilt": (1800, 768, 384), "robe": (2300, 768, 640),
    "mantle": (1500, 640, 384), "cloak": (2200, 768, 640), "apron": (700, 320, 512), "belt": (360, 384, 96),
    "straw": (560, 512, 384), "felt": (560, 384, 384), "coif": (600, 384, 384), "bodice": (2200, 640, 640),
    "shift": (2300, 640, 640), "corset": (1000, 384, 512), "skirt": (2300, 896, 640), "overskirt": (2100, 768, 512),
    "shawl": (1600, 640, 448), "veil": (900, 448, 448),
}  # fmt: skip


def simpler(T, p, n, count, error=0.3, about=0.35):
    """about `count` of the triangles, that still lie as those did"""
    f = mo.simplifier.lib.meshopt_simplifyWithAttributes
    size, ptr = ctypes.c_size_t, ctypes.c_void_p
    f.argtypes = [ptr, ptr, size, ptr, size, size, ptr, size, ptr, size, ptr, size, ctypes.c_float, ctypes.c_uint, ptr]
    f.restype = size
    dest, err = np.zeros(T.size, np.uint32), np.zeros(1, np.float32)
    t = np.ascontiguousarray(T, np.uint32)
    P, N = np.ascontiguousarray(p, np.float32), np.ascontiguousarray(n, np.float32)
    w = np.full(3, about, np.float32)
    at = lambda a: a.ctypes.data
    many = f(at(dest), at(t), T.size, at(P), len(P), 12, at(N), 12, at(w), 3, None, count * 3, error, 0, at(err))
    return dest[:many].reshape(-1, 3).astype(int), float(err[0])


def panels(name, v, t, w):
    """which piece of cloth each triangle is cut from"""
    L = lap(len(v), t)
    n = normals(smooth(v, L, 25), t)[t].mean(1)
    c = v[t].mean(1)
    sides = [[I[b + s] for b in ("uarm", "elbow", "farm", "twist", "hand", "grip", "curl")] for s in ("_l", "_r")]
    arm = np.stack([w[:, s].sum(1)[t].mean(1) for s in sides], 1)
    front = (n[:, 2] > 0).astype(int)
    if name in ("skirt", "robe", "kilt", "overskirt", "mantle", "shawl", "cloak"):
        mid = np.array([c[:, 0].mean() * 0, (c[:, 2].max() + c[:, 2].min()) / 2])
        return (np.arctan2(c[:, 0], c[:, 2] - mid[1]) > 0).astype(int) if name != "cloak" else (c[:, 0] > 0).astype(int)
    if name in ("straw", "felt"):
        r = np.hypot(c[:, 0], c[:, 2] - c[:, 2].mean())
        return np.where(n[:, 1] < -0.2, 0, np.where(r > np.percentile(r, 60), 1, 2))
    if name in ("hose", "trousers"):
        return front + 2 * (c[:, 0] > 0)
    if name == "boots":
        return np.where(n[:, 1] < -0.6, 4, (n[:, 0] > 0).astype(int)) + 5 * (c[:, 0] > 0)
    if name == "coif":
        return (c[:, 0] > 0).astype(int)
    if name in ("apron", "veil", "belt"):
        return np.zeros(len(t), int) if name != "belt" else front
    k = np.where(arm.max(1) > 0.5, 1 + arm.argmax(1), 0)
    return front + 2 * k


def calmed(part, t, times=6):
    """the borders between the pieces without teeth"""
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1)
    f = np.tile(np.arange(len(t)), 3)
    o = np.lexsort((e[:, 1], e[:, 0]))
    e, f = e[o], f[o]
    same = np.nonzero((e[1:] == e[:-1]).all(1))[0]
    a, b = f[same], f[same + 1]
    for _ in range(times):
        votes = np.zeros((len(t), part.max() + 1))
        votes[np.arange(len(t)), part] = 1.1
        np.add.at(votes, a, np.eye(part.max() + 1)[part[b]])
        np.add.at(votes, b, np.eye(part.max() + 1)[part[a]])
        part = votes.argmax(1)
    return part


def flat(v, t, part, margin=0.012):
    """each corner of each triangle on the tile, 0 to 1"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = smooth(v, lap(len(v), t), 3)
    o = mesh(s, t)
    m = o.data
    m.uv_layers.new(name="uv")
    side = {}
    for i, q in enumerate(t.tolist()):
        for a, b in zip(q, q[1:] + q[:1]):
            side.setdefault((min(a, b), max(a, b)), []).append(i)
    for e in m.edges:
        k = tuple(sorted(e.vertices))
        fs = side[k]
        e.use_seam = bool(len(fs) != 2 or part[fs[0]] != part[fs[1]])
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=margin)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(margin=margin, rotate=True, scale=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.zeros(len(t) * 6)
    m.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 3, 2)
    low, high = uv.min((0, 1)), uv.max((0, 1))
    return (uv - low) / (high - low) * 0.97 + 0.015


def painted(fine, coarse, uv, wide, high, worn, reach=0.014):
    """the way the fine one faces, how much of the sky it sees and where it is, on the tile of the coarse one"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.render.threads_mode, s.render.threads = "FIXED", 2
    s.world = bpy.data.worlds.new("w")
    s.world.light_settings.distance = 0.25
    for v, t in worn:
        mesh(v, t)
    a = mesh(*fine)
    a.data.shade_smooth()
    b = mesh(*coarse)
    b.data.shade_smooth()
    b.data.uv_layers.new(name="uv").data.foreach_set("uv", uv.astype(np.float32).ravel())
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    b.data.materials.append(m)
    # The coarse one must not shade the fine.
    b.visible_diffuse = b.visible_shadow = b.visible_glossy = False
    node = m.node_tree.nodes.new("ShaderNodeTexImage")
    m.node_tree.nodes.active = node
    a.select_set(True)
    b.select_set(True)
    bpy.context.view_layer.objects.active = b
    out = {}
    k = s.render.bake
    k.use_selected_to_active, k.cage_extrusion, k.max_ray_distance, k.margin = True, reach, reach * 2.0, 0
    for kind, samples in (("NORMAL", 4), ("AO", 48), ("POSITION", 1)):
        im = bpy.data.images.new(kind, wide, high, alpha=True, float_buffer=True)
        im.colorspace_settings.name = "Non-Color"
        im.generated_color = (0, 0, 0, 0)
        im.pixels.foreach_set(np.zeros(wide * high * 4, np.float32))
        node.image = im
        s.cycles.samples = samples
        k.normal_space = "OBJECT"
        k.normal_r, k.normal_g, k.normal_b = "POS_X", "POS_Y", "POS_Z"
        bpy.ops.object.bake(type=kind, use_clear=False)
        x = np.zeros(wide * high * 4, np.float32)
        im.pixels.foreach_get(x)
        out[kind] = x.reshape(high, wide, 4)
    return out["NORMAL"][..., :3] * 2 - 1, out["AO"][..., 0], out["POSITION"][..., :3], out["POSITION"][..., 3] > 0.5


def main():
    sex, name, clothes, out = sys.argv[1:5]
    count, wide, high = SIZE[name]
    d = Body(sex)
    k = np.load(f"{clothes}/{sex}_{name}.npz")
    v, t = k["v"], k["t"]
    # What holds the cloth: the body near by, evenly.
    used = np.unique(GROUP["body"])
    tree = cKDTree(d.v[used])
    dist, near = tree.query(v, k=8)
    w = WEIGHTS[used][near].mean(1)
    if name in ("straw", "felt", "coif", "veil"):
        w[:] = 0
        w[:, I["head"]] = 1
    much = person(sex, (1, 0, 0), 0.3, 0.3, 0.9) - person(sex, (1, 0, 0), 0.3, 0.3, 0.05)
    # As the arms were let down.
    much = np.einsum("vb,bij,vj->vi", WEIGHTS, d.M[:, :3, :3], much)
    j = joints(much)
    more = much[used][near].mean(1)
    L = lap(len(v), t)
    if name not in ("straw", "felt", "coif", "boots"):
        w = smooth(w, L, 60 if "skirt" in name or name in ("robe", "kilt", "apron", "cloak") else 15)
        more = smooth(more, L, 60)
    if name == "veil":
        # From the shoulders down it goes with them.
        f = ss(d.at["neck"][1] + 0.05, d.at["neck"][1] - 0.06, v[:, 1])[:, None]
        w[:, I["chest"]] += f[:, 0]
        w /= w.sum(1, keepdims=True)
        more *= 0.3
    if len(edges(t)):
        v, t, w, more = hemmed(v, t, w, more)
    few, err = simpler(t, v, normals(v, t), count)
    cv, ct, cw, cm = only(v, few, w, more)
    part = calmed(panels(name, cv, ct, cw), ct)
    uv = flat(cv, ct, part)
    worn = [(d.v, triangles(GROUP["body"]))] if name not in ("straw", "felt", "coif", "veil", "boots", "hose") else []
    N, ao, P, there = painted((v, t), (cv, ct), uv, wide, high, worn)
    np.savez_compressed(f"{out}/{sex}_{name}.npz", v=cv, t=ct, w=cw, more=cm, uv=uv, N=N.astype(np.float16), ao=ao.astype(np.float16), P=P.astype(np.float32), there=there)
    print(sex, name, len(t), "->", len(ct), "off", round(err, 4), "tile", round(float(there.mean()), 2), "ao", round(float(ao[there].mean()), 2), flush=True)


if __name__ == "__main__":
    main()
