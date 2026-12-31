"""Makes the deer and the wolf of orbs/nature_sounds, with muscles under the skin: python animals.py <deer|wolf> <out folder> [step] [many]

They are the horse of `anatomy.py` drawn to other measures, so its gaits fit them: worked out as large as a horse, and written
in their own size. Needs numpy, scipy, numba, libigl and bpy."""
import sys, time
import numpy as np
import anatomy

mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)


def redrawn(place, wide):
    """Every joint, part and piece of the trunk goes to `place(bone, z, y, x)`, `wide(name, y)` times as thick."""
    J = anatomy.JOINTS
    for n, (up, z, y, x) in list(J.items()): J[n] = (up, *place(n, z, y, x))
    anatomy.PARTS[:] = [(name, seam, kind, [(b, *place(b, z, y, x), w * wide(name, y), t * wide(name, y)) for b, z, y, x, w, t in at]) for name, seam, kind, at in anatomy.PARTS]


def turned(z, y, z0, y0, by, long):
    c, s = np.cos(by), np.sin(by); a, b = (z - z0) * long, (y - y0) * long
    return z0 + a * c - b * s, y0 + a * s + b * c


def part(name, seam, kind, *at): anatomy.PARTS.append((name, seam, kind, list(at)))


def dock(*at): anatomy.PARTS[:] = [("dock", .03, "core", list(at)) if p[0] == "dock" else p for p in anatomy.PARTS]


NECK = ("neck_0", "neck_1", "head")


def deer():
    def place(b, z, y, x):
        if b in NECK:
            k = np.clip((z - .55) / .3, 0, 1); a, c = turned(z, y, .60, 1.25, .16, 1.0); z, y = mix(z, a, k), mix(y, c, k)
        return z, y, x * .84
    redrawn(place, lambda n, y: (.70 if n in ("neck", "splenius", "rhomboideus", "serratus_neck", "trapezius_neck", "sternocephalicus", "brachiocephalicus", "omotransversarius") else mix(.76, .84, (y - .3) / .7)))
    anatomy.TRUNK[:] = [(z, top - .02 * (z > .2), low + .05 * np.clip((.2 - z) / .5, 0, 1) + .015, w * .78, p, 2) for z, top, low, w, p, s in anatomy.TRUNK]
    _, z, y, _ = anatomy.JOINTS["head"]
    anatomy.FACE, anatomy.HOOF, anatomy.FUR = (z - .02, y), .72, .006
    h = lambda a, b, x, w, t: ("head", z + a, y + b, x, w, t)
    part("skull", .04, "core", h(-.02, .03, 0, .075, .056), h(.07, .045, 0, .078, .066), h(.17, -.02, 0, .066, .052), h(.29, -.115, 0, .046, .034), h(.385, -.19, 0, .040, .035), h(.42, -.215, 0, .026, .026))
    part("jaw", .03, "core", h(.03, -.06, 0, .05, .046), h(.15, -.115, 0, .036, .032), h(.34, -.225, 0, .020, .022))
    part("brow", .02, "bone", h(.075, .075, .048, .020, .016), h(.115, .045, .058, .020, .016), h(.13, .01, .052, .016, .012))
    part("eyeball", .003, "bone", h(.098, .030, .050, .017, .017), h(.112, .024, .050, .017, .017))
    part("ear", .012, "bone", h(-.01, .075, .050, .022, .016), h(-.045, .135, .105, .036, .012), h(-.075, .195, .165, .040, .010), h(-.10, .25, .215, .008, .005))
    part("pedicle", .015, "bone", h(.035, .10, .032, .020, .018), h(.025, .135, .040, .020, .018))
    a = anatomy.JOINTS["tail_0"]
    dock(("hips", a[1] + .06, a[2] - .03, 0, .05, .045), ("tail_0", a[1] - .03, a[2] - .05, 0, .035, .035), ("tail_1", a[1] - .075, a[2] - .13, 0, .030, .030), ("tail_1", a[1] - .085, a[2] - .20, 0, .008, .008))
    return .80, [26000, 8000, 2000]


def wolf():
    def place(b, z, y, x):
        if b in NECK:
            k = np.clip((z - .52) / .25, 0, 1); a, c = turned(z, y, .58, 1.30, -.50, .80); z, y = mix(z, a, k), mix(y, c, k)
        return z, y, x * .80
    redrawn(place, lambda n, y: 1.32 if n in ("neck",) else mix(1.35, .84, (y - .25) / .6))
    anatomy.TRUNK[:] = [(z, top - .035 - .05 * np.exp(-((z - .42) / .2) ** 2), low + mix(.04, .16, (.15 - z) / .5) - .01, w * .74, p, 2) for z, top, low, w, p, s in anatomy.TRUNK]
    _, z, y, _ = anatomy.JOINTS["head"]
    anatomy.FACE, anatomy.PAWS, anatomy.HOOF, anatomy.FUR = (z + .02, y), True, 1.05, .030
    h = lambda a, b, x, w, t: ("head", z + a, y + b, x, w, t)
    part("skull", .04, "core", h(-.05, .02, 0, .100, .095), h(.05, .035, 0, .095, .092), h(.13, .010, 0, .072, .066), h(.22, -.025, 0, .054, .044), h(.34, -.045, 0, .044, .036), h(.395, -.045, 0, .026, .025))
    part("jaw", .02, "core", h(.02, -.075, 0, .05, .060), h(.17, -.090, 0, .030, .036), h(.35, -.100, 0, .018, .022))
    part("ruff", .05, "bone", h(-.08, -.05, .075, .110, .050), h(-.02, -.055, .085, .085, .040), h(.05, -.04, .072, .045, .025))
    part("brow", .02, "bone", h(.07, .070, .035, .020, .016), h(.115, .040, .048, .018, .014))
    part("eyeball", .003, "bone", h(.113, .024, .045, .0135, .0135), h(.124, .020, .042, .0135, .0135))
    part("ear", .012, "bone", h(-.01, .085, .055, .046, .020), h(-.018, .155, .072, .038, .014), h(-.025, .215, .080, .020, .010), h(-.028, .245, .082, .005, .004))
    a = anatomy.JOINTS["tail_0"]
    dock(("hips", a[1] + .10, a[2] - .08, 0, .06, .055), ("tail_0", a[1] - .05, a[2] - .10, 0, .065, .060), ("tail_1", a[1] - .14, a[2] - .30, 0, .080, .075), ("tail_2", a[1] - .18, a[2] - .55, 0, .070, .065), ("tail_2", a[1] - .18, a[2] - .76, 0, .012, .012))
    return .52, [26000, 8000, 2000]


def main(name, folder, step=.0075, many=60):
    t = time.time()
    size, sizes = {"deer": deer, "wolf": wolf}[name]()
    from scipy import ndimage
    from scipy.spatial import cKDTree
    import rig, skin
    from bake_flesh import fewer, write
    from form import Horse
    h = Horse(); r = rig.Rig(h); M = len(r.m)
    low, d = skin.grid(h, step)
    v, q = skin.net(d, low, step)
    f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    print(name, "net", len(v), round(time.time() - t))
    read = lambda p: ndimage.map_coordinates(d, ((p - low) / step).T, order=1, mode="nearest")
    levels = []
    for faces in sizes:
        a, b = fewer(v, f, faces)
        n = skin.facing(d, low, step, a)
        open_ = 1 - sum(np.clip(g - read(a + n * g), 0, g) / g * w for g, w in ((.02, .25), (.05, .35), (.11, .4)))
        levels.append([a, b, n, np.clip(open_ * 1.15, 0, 1)])
    a, b, n, _ = levels[0]
    A = rig.neighbours(len(a), b)
    share = rig.holds(r, a, A)
    hard = share[:, [h.index[k] for k in ("head", "hoof_l", "hoof_r", "hhoof_l", "hhoof_r")]].sum(1)
    soft = rig.even(A, np.clip(1 - 1.4 * hard, 0, 1), 6)
    soft = soft * (1 - rig.even(A, rig.between(a), 4))
    full, weigh = rig.learn(r, a, n, share, A, soft, many)
    lean = rig.slopes(a, n, b, full)
    lean = rig.even(A, np.moveaxis(lean, 2, 1).reshape(len(a), -1), 1).reshape(len(a), 2 * M, 3)
    each, _ = h.each(a)
    bone = [i for i, p in enumerate(h.parts) if p[2] == "bone" and p[0][:-2] not in ("shoulder", "haunch")]
    deep = np.clip((each[:, bone].min(1) - .012) / .06, 0, 1)
    belly = np.clip((1.12 - a[:, 1]) / .2, 0, 1)
    deep = np.where(skin.trunk(a) < .035, np.minimum(deep, .30 + .5 * belly), deep)
    loose = rig.even(A, deep * soft, 10)
    by = np.exp(-np.maximum(each[:, r.m], 0) / .018) * (np.abs(each[:, r.m]) < .2) + 1e-6
    for j, m in enumerate(r.m):
        if h.sheet[m]:
            k = np.arange(h.first[m], h.first[m + 1])
            away, i = cKDTree(h.line[k]).query(a)
            by[:, j] = .6 * np.exp(-np.maximum(away / h.wt[k[i], 0] - .4, 0) * 2)
    by = rig.even(A, by, 8)
    write(f"{folder}/{name}.flesh", h, r, levels, a, share, full, lean, weigh, by, loose, size)
    print("head", anatomy.JOINTS["head"], "written", round(time.time() - t), "s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *map(float, sys.argv[3:4]), *map(int, sys.argv[4:5]))
