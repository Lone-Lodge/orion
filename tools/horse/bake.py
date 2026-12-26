"""Makes horse.flesh, the horse that `flesh` draws: python3 bake.py <horse_head.gltf> <out.flesh>

Needs numpy, scipy, numba, trimesh, libigl and bpy, and takes a minute and a half. The head is
`horse_head` by Tina from polyhaven.com (CC0); the rest is made here, from `anatomy.py`."""
import struct, sys, time
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
import anatomy, rig, skin
from form import FINE, Horse

SIZES = [62000, 17000, 3600]  # triangles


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


def main(head_file, out, step=.006, many=130):
    t = time.time()
    h = Horse(); r = rig.Rig(h); M = len(r.m)
    low, d = skin.grid(h, skin.Head(head_file), step)
    v, q = skin.net(d, low, step)
    f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    print("net", len(v), round(time.time() - t))
    read = lambda p: ndimage.map_coordinates(d, ((p - low) / step).T, order=1, mode="nearest")
    levels = []
    for many_faces in SIZES:
        a, b = fewer(v, f, many_faces)
        n = skin.facing(d, low, step, a)
        # How open to the light it is there.
        open_ = 1 - sum(np.clip(g - read(a + n * g), 0, g) / g * w for g, w in ((.02, .25), (.05, .35), (.11, .4)))
        levels.append([a, b, n, np.clip(open_ * 1.15, 0, 1)])
    a, b, n, _ = levels[0]
    A = rig.neighbours(len(a), b)
    share = rig.holds(r, a, A)
    index = h.index
    hard = share[:, [index[k] for k in ("head", "hoof_l", "hoof_r", "hhoof_l", "hhoof_r")]].sum(1)
    soft = rig.even(A, np.clip(1 - 1.4 * hard, 0, 1), 6)
    # What swells on the one thigh would go through the other.
    soft = soft * (1 - rig.even(A, rig.between(a), 4))
    full, weigh = rig.learn(r, a, n, share, A, soft, many)
    lean = rig.slopes(a, n, b, full)
    lean = rig.even(A, np.moveaxis(lean, 2, 1).reshape(len(a), -1), 1).reshape(len(a), 2 * M, 3)
    # How loose the flesh is, and which muscles it swings with.
    each, _ = h.each(a)
    bone = [i for i, p in enumerate(h.parts) if p[2] == "bone" and p[0][:-2] not in ("shoulder", "haunch")]
    deep = np.clip((each[:, bone].min(1) - .012) / .06, 0, 1)
    belly = np.clip((1.12 - a[:, 1]) / .2, 0, 1)
    ribs = skin.trunk(a) < .035
    deep = np.where(ribs, np.minimum(deep, .30 + .5 * belly), deep)
    loose = rig.even(A, deep * soft, 10)
    by = np.exp(-np.maximum(each[:, r.m], 0) / .018) * (np.abs(each[:, r.m]) < .2) + 1e-6
    for j, m in enumerate(r.m):
        if h.sheet[m]:
            k = np.arange(h.first[m], h.first[m + 1])
            away, i = cKDTree(h.line[k]).query(a)
            by[:, j] = .6 * np.exp(-np.maximum(away / h.wt[k[i], 0] - .4, 0) * 2)
    by = rig.even(A, by, 8)
    swing = np.argsort(-by, 1)[:, :2]
    hangs = np.take_along_axis(by, swing, 1); hangs = hangs / hangs.sum(1, keepdims=True) * loose[:, None]

    w = bytearray(b"FLESH001")
    put = lambda *x: w.extend(struct.pack("<%di" % len(x), *x))
    real = lambda *x: put(*[int(round(float(y) * 1e6)) for y in x])
    names = "\n".join(h.names).encode() + b"\n" + "\n".join(h.parts[m][0] for m in r.m).encode()
    names += b"\n" * (-len(names) % 4)
    put(len(h.names), M, len(levels), len(names)); w.extend(names)
    for i in range(len(h.names)): put(int(h.up[i])); real(*h.rest[i])
    for m in r.m:
        name, _, kind, at = h.parts[m]
        duty = next((i + 1 for i, k in enumerate(("down", "swing", "back")) if name[:-2] in anatomy.DUTY[k]), 0)
        put(int(kind == "sheet"), duty, len(at))
        for j, (bone_, z, y, x, wide, thick) in enumerate(at):
            put(index[bone_]); real(x, y, z, wide, thick, *h.out[h.first[m] + j * FINE])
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
        w.extend(np.round((v2 + [1, .1, 1]) / 2.6 * 65535).clip(0, 65535).astype("<u2").tobytes())
        w.extend(small(n2, 1).tobytes()); w.extend((o2 * 255).astype("u1").tobytes())
        w.extend(top.astype("u1").tobytes()); w.extend(shares(much, 4).tobytes())
        w.extend(ids.astype("u1").tobytes()); w.extend(small(amount, .05).tobytes()); w.extend(small(-way, 1.2).tobytes())
        w.extend(swing[i[:, 0]].astype("u1").tobytes()); w.extend((take(hangs) * 255).astype("u1").tobytes())
        w.extend(f2.astype("<u2").tobytes())
        print(len(v2), "corners", len(f2), "faces")
    open(out, "wb").write(w)
    np.savez(out + ".npz", v=a, f=b, n=n, share=share, full=full, lean=lean, hangs=hangs)
    print(len(w), "bytes in", round(time.time() - t), "s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *map(float, sys.argv[3:4]), *map(int, sys.argv[4:5]))
