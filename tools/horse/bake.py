"""Makes horse.flesh, the horse that `flesh` draws: python3 bake.py <horse_head.gltf> <out.flesh>

Needs numpy, scipy, numba, trimesh, libigl and bpy, and takes a minute and a half. The head is
`horse_head` by Tina from polyhaven.com (CC0); the rest is made here, from `anatomy.py`."""
import sys, time
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
import rig, skin
from bake_flesh import fewer, write
from form import Horse

SIZES = [62000, 17000, 3600]  # triangles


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
    write(out, h, r, levels, a, share, full, lean, weigh, by, loose)
    print(round(time.time() - t), "s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *map(float, sys.argv[3:4]), *map(int, sys.argv[4:5]))
