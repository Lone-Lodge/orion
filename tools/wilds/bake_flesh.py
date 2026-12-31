"""How a body with muscles is made coarser and written, for `read_flesh` in `orbs/people`."""
import struct
import numpy as np
from scipy.spatial import cKDTree


def fewer(v, f, many):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new("m"); me.from_pydata(v.tolist(), [], f.tolist())
    o = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = many / len(f); m.use_symmetry = True; m.symmetry_axis = "X"
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    e.calc_loop_triangles()
    a = np.empty(len(e.vertices) * 3); e.vertices.foreach_get("co", a)
    b = np.empty(len(e.loop_triangles) * 3, "i4"); e.loop_triangles.foreach_get("vertices", b)
    return a.reshape(-1, 3), b.reshape(-1, 3)


def small(x, most):
    return np.clip(np.round(x / most * 127), -127, 127).astype("i1")


def shares(x, k, whole=255):
    """Each row in `whole` parts that make exactly that many together."""
    y = np.floor(x * whole).astype(int)
    y[np.arange(len(y)), x.argmax(1)] += whole - y.sum(1)
    return y.astype("u1")


def open_to_light(p, n, v, t, rays=48, reach=.12):
    """how much of what is around each place it sees, 0 to 1"""
    import igl
    g = np.random.default_rng(1).normal(size=(rays, 3)); g /= np.linalg.norm(g, axis=1, keepdims=True)
    open_ = np.zeros(len(p)); all_ = np.zeros(len(p))
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    tree = BVHTree.FromPolygons(v.tolist(), t.tolist())
    for i in range(len(p)):
        o = Vector(p[i] + n[i] * .003)
        for d in g[g @ n[i] > .1][:16]:
            c = d @ n[i]; all_[i] += c
            hit = tree.ray_cast(o, Vector(d), reach)[3]
            open_[i] += c * (1 if hit is None else hit / reach)
    return open_ / np.maximum(all_, 1e-6)


def write(out, h, r, levels, a, share, full, lean, weigh, by, loose, size=1):
    """`by` is how much each corner swings with each muscle, and `loose` how much it swings at all"""
    swing = np.argsort(-by, 1)[:, :2]
    hangs = np.take_along_axis(by, swing, 1); hangs = hangs / hangs.sum(1, keepdims=True) * loose[:, None]

    w = bytearray(b"FLESH001")
    put = lambda *x: w.extend(struct.pack("<%di" % len(x), *x))
    real = lambda *x: put(*[int(round(float(y) * 1e6)) for y in x])
    M, index = len(r.m), h.index
    names = "\n".join(h.names).encode() + b"\n" + "\n".join(h.parts[m][0] for m in r.m).encode()
    names += b"\n" * (-len(names) % 4)
    put(len(h.names), M, len(levels), len(names)); w.extend(names)
    for i in range(len(h.names)): put(int(h.up[i])); real(*(h.rest[i] * size))
    for m in r.m:
        at = h.places_of(m)
        put(int(h.sheet[m]), h.duty_of(m), len(at))
        for bone, x, y, z, wide, thick, *way in at: put(bone); real(x * size, y * size, z * size, wide * size, thick * size, *way)
    tree = cKDTree(a)
    for v2, f2, n2, o2 in levels:
        far, i = tree.query(v2, k=3)
        c = 1 / (far + 1e-5); c /= c.sum(1, keepdims=True)
        take = lambda x: np.einsum("nk,nk...->n...", c, x[i])
        s2, full2, lean2 = take(share), take(full), None
        top = np.argsort(-s2, 1)[:, :4]; much = np.take_along_axis(s2, top, 1); much /= much.sum(1, keepdims=True)
        ids = np.argsort(-np.abs(full2) * weigh, 1)[:, :6]
        amount = np.take_along_axis(full2, ids, 1)
        way = np.zeros((len(v2), 6, 3))
        for k in range(3): way += c[:, k, None, None] * lean[i[:, k, None], ids]
        put(len(v2), len(f2))
        w.extend(np.round((v2 * size + [1, .1, 1]) / 2.6 * 65535).clip(0, 65535).astype("<u2").tobytes())
        w.extend(small(n2, 1).tobytes()); w.extend((o2 * 255).astype("u1").tobytes())
        w.extend(top.astype("u1").tobytes()); w.extend(shares(much, 4).tobytes())
        w.extend(ids.astype("u1").tobytes()); w.extend(small(amount * size, .05).tobytes()); w.extend(small(-way, 1.2).tobytes())
        w.extend(swing[i[:, 0]].astype("u1").tobytes()); w.extend((take(hangs) * 255).astype("u1").tobytes())
        w.extend(f2.astype("<u2").tobytes())
        print(len(v2), "corners", len(f2), "faces")
    open(out, "wb").write(w)
    print(len(w), "bytes")
