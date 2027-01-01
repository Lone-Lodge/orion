"""What makes the people of the town differ from dolls, seen from two metres: fingers that hang together, skin that has been out in the weather, beards, and clothes
with woven edges and fur. `folk.py` calls `dressed` on the parts it has taken out of a figure."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from figures import noise, rough as uneven, step

unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)

# Where there is room in the picture of each: so far from the left, from the top, so wide and so high. And how the edges of clothes are
# named, which way round they go, and how wide they are in metres. An edge has its own colours, or those of its dye.
ROOM = {"male": {"fur": (2516, 804, 312, 300), "beard": (2516, 1112, 312, 140), "edge": (436, 4, 888, 52), "band": (436, 60, 888, 50)},
        "female": {"fur": (3572, 1452, 312, 300), "beard": (3572, 1760, 312, 140), "edge": (4, 4, 888, 52), "band": (4, 60, 888, 50)}}
EDGES = {"male": [("robe", "low", .060, "edge"), ("kilt", "low", .050, "edge"), ("mantle", "low", .035, "band"), ("cloak", "all", .035, "band"), ("shirt", "top", .030, "edge"), ("jerkin", "all", .018, "band")],
         "female": [("skirt", "low", .065, "edge"), ("overskirt", "low", .045, "band"), ("bodice", "top", .026, "edge"), ("shawl", "low", .035, "band"), ("veil", "all", .020, "band"), ("corset", "all", .014, "band")]}


def welded(v):
    _, first, back = np.unique(v.round(4), axis=0, return_index=True, return_inverse=True); return first, back.ravel()


def rim(m, which):
    """Points close together along the edges of a garment: the lowest, the highest or all."""
    first, back = welded(m["v"]); t = back[m["t"]]; v = m["v"][first]
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); u, n = np.unique(e, axis=0, return_counts=True); u = u[n == 1]
    _, of = connected_components(coo_matrix((np.ones(len(u)), (u[:, 0], u[:, 1])), (len(v), len(v))), directed=False); of = of[u[:, 0]]
    parts = [u[of == k] for k in np.unique(of) if (of == k).sum() > 7]
    if which != "all": parts = [(min if which == "low" else max)(parts, key=lambda p: v[p].mean((0, 1))[1])]
    out, along = [], []
    for p in parts:
        # Round it from corner to corner, and how far one has come.
        after = {}
        for a, b in p: after.setdefault(a, []).append(b); after.setdefault(b, []).append(a)
        line = [p[0, 0]]; seen = {line[0]}
        while True:
            more = [k for k in after[line[-1]] if k not in seen]
            if not more: break
            line.append(more[0]); seen.add(more[0])
        q = np.concatenate([v[line], v[line[:1]]]); long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); at = np.arange(0, long[-1], .004)
        out.append(np.stack([np.interp(at, long, q[:, k]) for k in range(3)], 1)); along.append(at)
    return np.concatenate(out), np.concatenate(along)


def much_of(m, i, w):
    """What holds a corner that lies between those of `m` in `i`, as `w` says."""
    many = m["bones"].max() + 1; x = np.zeros((len(i), many)); rows = np.repeat(np.arange(len(i)), 4)
    for k in range(i.shape[1]): np.add.at(x, (rows, m["bones"][i[:, k]].ravel()), (m["much"][i[:, k]] * w[:, k:k + 1]).ravel())
    top = np.argsort(-x, 1)[:, :4]; much = np.take_along_axis(x, top, 1); much /= much.sum(1, keepdims=True)
    if many <= 4: top = np.pad(top, ((0, 0), (0, 4 - top.shape[1]))); much = np.pad(much, ((0, 0), (0, 4 - much.shape[1])))
    if m["much8"]: big = np.floor(much * 255); big[:, 0] += 255 - big.sum(1); much = big / 255
    return top, much


def part(like, v, n, uv, t, bones, much, stout=None):
    """A new part that hangs on the same bones as `like`."""
    return {"like": like, "v": v, "n": unit(n), "uv": uv, "bones": bones, "much": much, "much8": like["much8"], "t": t.astype(int), "stout": stout}


def edge_of(m, which, wide, sheet, size):
    """The outermost `wide` metres of a garment as a part of its own, a little outside it, with a woven band laid along."""
    line, along = rim(m, which); tree = cKDTree(line); far, near = tree.query(m["v"])
    shape = m["shapes"][0][1] if m["shapes"] else np.zeros_like(m["v"])
    X0, Y0, W, H = sheet; round_ = .9 * wide / .05 * 50 / H * W / 888
    cols = [[], [], [], []]; I, S = [], []; tris = []
    for t in m["t"]:
        d = far[t]
        if d.min() >= wide: continue
        # What is beyond the edge of the band is cut off.
        poly = []
        for a in range(3):
            b = (a + 1) % 3; i, j = t[a], t[b]
            if d[a] < wide: poly.append((i, i, 0.))
            if (d[a] < wide) != (d[b] < wide): poly.append((i, j, (wide - d[a]) / (d[b] - d[a])))
        k = len(I)
        for i, j, s in poly: I.append((i, j)); S.append(s)
        tris += [(k, k + q, k + q + 1) for q in range(1, len(poly) - 1)]
    I, S, tris = np.array(I), np.array(S)[:, None], np.array(tris); mid = lambda x: x[I[:, 0]] * (1 - S) + x[I[:, 1]] * S
    v, n, dv = mid(m["v"]), unit(mid(m["n"])), mid(shape); d, near = tree.query(v); long = along[near].copy()
    # Every triangle lies in one piece of the band, also where the edge has gone all the way round.
    one = long[tris]; turn = along.max()
    for c in range(3): one[:, c] += turn * ((one[:, 0] - one[:, c]) > turn / 2) - turn * ((one[:, c] - one[:, 0]) > turn / 2)
    period = round_ / 12; one -= (np.floor(one.min(1) / period) * period)[:, None]
    flat = tris.ravel(); uv = np.stack([np.clip(one.ravel() / round_, 0, 1) * (W - 4) + X0 + 2, np.clip(d[flat] / wide, 0, 1) * (H - 4) + Y0 + 2], 1) / size
    bones, much = much_of(m, I, np.concatenate([1 - S, S], 1)); out = part(m, v[flat] + n[flat] * .0025, n[flat], uv, np.arange(len(flat)).reshape(-1, 3), bones[flat], much[flat], dv[flat]); return joined(out)


def joined(p):
    """Corners that are alike in everything are one."""
    key = np.concatenate([p["v"].round(4), p["uv"].round(5)], 1); _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    for k in ("v", "n", "uv", "bones", "much", "stout"):
        if p[k] is not None: p[k] = p[k][first]
    p["t"] = back.ravel()[p["t"]]; t = p["t"]; p["t"] = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; return p


def tufts(at, out, down, long, wide, sheet, size, dice):
    """Two-sided cards that stand out from `at` and bend `down`, with strands on them."""
    X0, Y0, W, H = sheet; V, N, U, T = [], [], [], []
    for p, o, w in zip(at, out, down):
        side = unit(np.cross(o, w)) * wide * (.7 + .6 * dice.random()) / 2; l = long * (.7 + .6 * dice.random()); k = len(V); x = X0 + 2 + dice.integers(0, 4) * W / 4
        tip = p + (o * .55 + w * .85) * l; half = p + (o * .42 + w * .3) * l
        for q, (c, y) in enumerate(((p, 0), (half, .5), (tip, 1))):
            for s in (-1, 1): V.append(c + side * s * (1 - .25 * y)); N.append(o + side * s * 6 + w * .15); U.append((x + (s + 1) / 2 * (W / 4 - 4), Y0 + 2 + y * (H - 4)))
        T += [(k, k + 1, k + 2), (k + 1, k + 3, k + 2), (k + 2, k + 3, k + 4), (k + 3, k + 5, k + 4)]
    V = np.array(V); return V, np.array(N), np.array(U) / size + [1, 0], np.array(T)


def hung_on(m, v):
    """What holds points that lie beside a garment."""
    far, i = cKDTree(m["v"]).query(v, 3); w = 1 / np.maximum(far, 1e-3); w /= w.sum(1, keepdims=True); b, much = much_of(m, i, w)
    return b, much, (m["shapes"][0][1][i] * w[..., None]).sum(1) if m["shapes"] else np.zeros_like(v)


def roll_of_fur(m, line, thick, sheet, size, seed):
    """A roll of fur along a line that goes round: a soft core, and tufts that break its outline."""
    dice = np.random.default_rng(seed); mid = line.mean(0); turn = np.arctan2(line[:, 0] - mid[0], line[:, 2] - mid[2]); many, round_ = 30, 7
    # By the way round and not by the line, which the neck makes uneven.
    a = np.linspace(-np.pi, np.pi, many + 1); order = np.argsort(turn); at = np.stack([np.interp(a, turn[order], line[order, k], period=2 * np.pi) for k in range(3)], 1)
    for _ in range(3): at[:-1] = (np.roll(at[:-1], 1, 0) + 2 * at[:-1] + np.roll(at[:-1], -1, 0)) / 4
    at[-1] = at[0]; out = unit((at - mid) * [1, 0, 1]); up = np.array([0, 1., 0]); at = at + out * thick * .55 - up * thick * .15
    V, N, U = [], [], []; X0, Y0, W, H = sheet
    for i in range(many + 1):
        fat = thick * (.85 + .3 * np.sin(i * 2.1 + seed) ** 2)
        for k in range(round_ + 1):
            b = k / round_ * 2 * np.pi; w = out[i] * np.cos(b) + up * np.sin(b) * .8; V.append(at[i] + w * fat); N.append(w); U.append((X0 + 4 + (W - 8) * abs((i / 10) % 2 - 1), Y0 + 4 + (H * .45 - 8) * abs(k / round_ * 2 - 1)))
    wide = round_ + 1; T = [(i * wide + k, i * wide + k + 1, (i + 1) * wide + k) for i in range(many) for k in range(round_)] + [(i * wide + k + 1, (i + 1) * wide + k + 1, (i + 1) * wide + k) for i in range(many) for k in range(round_)]
    V, N, U, T = np.array(V), np.array(N), np.array(U) / size + [1, 0], np.array(T)
    if (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T[:, 0]]).sum() < 0: T = T[:, ::-1]
    i = np.repeat(np.arange(many), 5); b = dice.uniform(-1.3, 2.0, len(i)); w = out[i] * np.cos(b)[:, None] + up * np.sin(b)[:, None] * .8
    low = (X0, Y0 + H * .5, W, H * .5); v, n, u, t = tufts(at[i] + w * thick * .8, unit(w), unit(out[i] * .4 - up + dice.normal(0, .25, (len(i), 3))), thick * 1.1, thick * 1.5, low, size, dice)
    return [np.concatenate(x) for x in ((V, v), (N, n), (U, u), (T, t + len(V)))]


def fur_collar(m, sheet, size):
    first, _ = welded(m["v"]); line, _ = rim(m, "top" if "neck" in m else "all")
    if "neck" not in m: line = line[line[:, 1] > line[:, 1].max() - .10]
    v, n, u, t = roll_of_fur(m, line, .040, sheet, size, 5); b, much, dv = hung_on(m, v); return part(m, v, n, u, t, b, much, dv)


def fur_hat(head, skull, sheet, size):
    """A tall cap of curled lambskin, as one wears where the winters are long."""
    s = skull[0]; top = s[:, 1].max(); band = s[(s[:, 1] > top - .075) & (s[:, 1] < top - .05)]; mid = (band.min(0) + band.max(0)) / 2; rx, rz = (band.max(0) - band.min(0))[[0, 2]] / 2 + .012
    dice = np.random.default_rng(3); many = 26; rows = [(-.080, 1.0), (-.070, 1.07), (-.02, 1.08), (.035, 1.04), (.062, .96), (.074, .78), (.076, .4), (.074, .01)]; X0, Y0, W, H = sheet; V, N, U = [], [], []
    for r, (y, w) in enumerate(rows):
        for i in range(many + 1):
            a = i / many * 2 * np.pi; c = np.array([np.sin(a) * rx * w, y + .25 * np.cos(a) * -.05 + .004 * np.sin(a * 3 + r), np.cos(a) * rz * w]); V.append([mid[0], top, mid[2]] + c)
            N.append([np.sin(a), 0 if r < 4 else (r - 3) * .8, np.cos(a)]); U.append((X0 + 4 + (W - 8) * abs((i / 9) % 2 - 1), Y0 + 4 + (H * .45 - 8) * abs((r / 3.) % 2 - 1)))
    wide = many + 1; T = [x for r in range(len(rows) - 1) for i in range(many) for x in ((r * wide + i, r * wide + i + 1, (r + 1) * wide + i), (r * wide + i + 1, (r + 1) * wide + i + 1, (r + 1) * wide + i))]
    V, N, U, T = np.array(V), unit(np.array(N)), np.array(U) / size + [1, 0], np.array(T)
    i = dice.integers(0, 5 * wide, 130); v, n, u, t = tufts(V[i] - N[i] * .004, N[i], unit(np.cross(N[i], dice.normal(0, 1, (len(i), 3)))), .020, .030, (X0, Y0 + H * .5, W, H * .5), size, dice)
    V, N, U, T = (np.concatenate(x) for x in ((V, v), (N, n), (U, u), (T, t + len(V)))); k = np.bincount(head["bones"].ravel(), head["much"].ravel()).argmax()
    return part(head, V, N, U, T, np.tile([k, 0, 0, 0], (len(V), 1)), np.tile([1., 0, 0, 0], (len(V), 1)))


def face_marks(m, picture):
    """Where the eyes, the tip of the nose, the mouth and the chin of a head are."""
    kind = np.floor(m["uv"][:, 0]); eye = np.abs(m["v"][kind == 2]).mean(0); skin = m["v"][kind < 1]; mid = skin[np.abs(skin[:, 0]) < .012]
    nose = mid[(mid[:, 1] < eye[1]) & (mid[:, 1] > eye[1] - .07)]; nose = nose[nose[:, 2].argmax()]; front = mid[mid[:, 2] > nose[2] - .06]; chin = front[front[:, 1] < nose[1] - .03]; chin = np.array([0, chin[:, 1].min(), chin[:, 2].max()])
    return {"eye": eye, "nose": nose, "chin": chin, "mouth": nose[1] - .42 * (nose[1] - chin[1])}


def beard_at(P, f):
    """How much beard grows there: under a line from the ear to below the nose, and on the throat a little way."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; lip, nose, chin = f["mouth"], f["nose"][1], f["chin"][1]
    line = np.interp(x, [0, .022, .034, .05, .068], [nose - .008, nose - .010, lip + .004, lip + .014, f["eye"][1] - .006]); cheek = step(line + .004, line - .008, y)
    lips = step(1.25, .8, np.hypot(x / .025, (y - lip) / .0085)) * (z > f["chin"][2] - .03); under = step(chin - .035, chin - .012, y + .25 * np.clip(f["chin"][2] - z, 0, .1)); return cheek * (1 - lips) * under * step(f["chin"][2] - .105, f["chin"][2] - .085, z)


def beard(heads, skull, marks, sheet, size, long, seed):
    """A beard that sits on any of these chins. It lies close to the cheek and hangs free below the jaw."""
    dice = np.random.default_rng(seed); k, f = heads[1], marks[1]; own = np.floor(k["uv"][:, 0]) < 1; v, n = k["v"][own], k["n"][own]; grows = beard_at(v, f)
    # On the cheek it is so short that it is painted on the skin.
    grows = grows * ((v[:, 1] < f["mouth"] + .004) | (np.abs(v[:, 0]) < .030)); i = np.flatnonzero(grows > .45)
    front = np.repeat(i, np.where(v[i, 1] < f["mouth"], 3, 2)); at = v[front] + dice.normal(0, .003, (len(front), 3)); o = n[front]
    # Out of the thickest of the chins that may wear it.
    way, near = cKDTree(skull[0]).query(at, 12); d = ((skull[0][near] - at[:, None]) * o[:, None]).sum(-1).max(1); at = at + o * np.clip(d, -.002, .008)[:, None]
    down = unit(np.array([0, -1., .25]) + .35 * o + dice.normal(0, .24, o.shape) - np.stack([at[:, 0] * 5, 0 * at[:, 0], 0 * at[:, 0]], 1)); low = step(f["mouth"] + .01, f["chin"][1], at[:, 1]); V, N, U, T = [], [], [], []
    for part_, l in ((low < .3, .012), ((low >= .3) & (low < .75), .016 + .35 * long), (low >= .75, .018 + long)):
        if not part_.any(): continue
        x = tufts(at[part_] - o[part_] * .002, o[part_] * .7, down[part_], l, .021, sheet, size, dice); k0 = sum(map(len, V)); V.append(x[0]); N.append(x[1]); U.append(x[2]); T.append(x[3] + k0)
    V, N, U, T = map(np.concatenate, (V, N, U, T)); b = np.bincount(k["bones"].ravel(), k["much"].ravel()).argmax()
    return part(k, V, N, U, T, np.tile([b, 0, 0, 0], (len(V), 1)), np.tile([1., 0, 0, 0], (len(V), 1)))


def hanging_hands(m, names):
    """The fingers were made spread as on a drawing of a hand. They come together, and bend the more the farther from the thumb."""
    first, back = welded(m["v"]); v, n = m["v"].copy(), m["n"].copy(); w = v[first]; t = back[m["t"]]
    def share(*which): return np.isin(m["bones"][first], [names.index(x) for x in which]) * m["much"][first]
    for side in "lr":
        s = -1 if side == "r" else 1; finger = share(f"grip_{side}", f"curl_{side}").sum(1); palm = share(f"hand_{side}", f"grip_{side}", f"curl_{side}", f"twist_{side}").sum(1) > .5
        # How far from the wrist, along the surface: where the fingers part each is a piece of its own.
        best = None
        for y in np.arange(w[palm][:, 1].max() - .07, w[palm][:, 1].min() + .02, -.002):
            on = palm & (w[:, 1] < y); e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = e[on[e].all(1)]
            _, of = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(w), len(w))), directed=False); ids, c = np.unique(of[on], return_counts=True); big = [i for i, k in zip(ids, c) if k > 7]
            if len(big) >= 4: best = [np.flatnonzero((of == i) & on) for i in big]; break
        if best is None: print("no fingers", side); continue
        best.sort(key=lambda q: w[q][:, 2].mean()); print(side, [len(q) for q in best], round(float(y), 3))
        tips = [w[q][w[q][:, 1].argmin()] for q in best]; roots = [w[q][w[q][:, 1] > w[q][:, 1].max() - .008].mean(0) for q in best]; ways = [unit(b - a) for a, b in zip(roots, tips)]
        # The thumb is the one farthest forward; it is left where it parts later than the others.
        four = list(range(len(best)))[:4] if len(best) > 4 else list(range(4)); mean = unit(sum(ways[i] for i in four[1:3])); new = w.copy()
        for q, a, b, d, k in zip(best, roots, tips, ways, range(len(best))):
            long = np.linalg.norm(b - a); along = np.clip((w[q] - a) @ d, 0, None); thumb = len(best) > 4 and k == 4
            # Together, in the plane of the palm.
            turn = np.arctan2(d[2], -d[1]) - np.arctan2(mean[2], -mean[1]); angle = -turn * (.45 if thumb else .78) * step(-.004, .012, (w[q] - a) @ d); c, z = np.cos(angle), np.sin(angle); x = w[q] - a
            x = np.stack([x[:, 0], x[:, 1] * c - x[:, 2] * -z * -1, x[:, 2] * c + x[:, 1] * -z], 1)
            # And in over the palm, towards the body.
            bend = ([.95, .78, .62, .48][k] if k < 4 else .25) * np.clip(along / long, 0, 1); y_, x_ = x[:, 1].copy(), x[:, 0].copy(); half = bend / 2; r = along * np.sinc(bend / 2 / np.pi)
            keep = x_; x[:, 1] = y_ + r * (1 - np.cos(half)) * 1 + keep * s * np.sin(bend) * .5; x[:, 0] = x_ * np.cos(bend) - s * r * np.sin(half); new[q] = x + a
        w = new
    v = w[back]; f = np.cross(v[m["t"][:, 1]] - v[m["t"][:, 0]], v[m["t"][:, 2]] - v[m["t"][:, 0]]); g = np.zeros_like(w)
    for c in range(3): np.add.at(g, back[m["t"][:, c]], f)
    moved = np.linalg.norm(v - m["v"], axis=1) > 1e-4; m["v"] = v; m["n"][moved] = unit(g)[back][moved]


def falls_free(m, names):
    """A cloak lies on the shoulders and no hand lifts it."""
    arm = [i for i, n in enumerate(names) if n[:-2] in ("elbow", "farm", "twist", "hand", "grip", "curl")]; upper = [i for i, n in enumerate(names) if n[:-2] == "uarm"]; chest = names.index("chest"); b = m["bones"]
    for c in range(4):
        on = np.isin(b[:, c], arm); b[on, c] = chest
        # The upper arm lifts it a little, but at the hem it hangs.
        low = np.isin(b[:, c], upper) & (m["v"][:, 1] < 1.25); b[low, c] = chest


def lived_in(P, N, c, face, f, man, k):
    """Weather on a face: red where the wind takes, dark where no light comes, lines where it has laughed and frowned, pores, and a razor some days ago."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; eye, nose, chin, lip = f["eye"], f["nose"], f["chin"], f["mouth"]; spot = lambda a, b, d, r: np.exp(-((x - a) ** 2 + (y - b) ** 2 + (z - d) ** 2) / r ** 2)
    ahead = step(nose[2] - .09, nose[2] - .05, z); old = ((k * 5 + 3 * man) % 8) / 7; patch = .6 + .8 * uneven(P + k, 60, 3)
    red = np.clip(.75 * spot(.036, nose[1] + .010, nose[2] - .035, .020) + .8 * spot(0, nose[1], nose[2], .015) + .35 * spot(0, chin[1] + .012, chin[2], .018) + .5 * step(.062, .072, x) * (np.abs(y - nose[1]) < .04), 0, 1) * patch
    lips = step(1.15, .75, np.hypot(x / .024, (y - lip) / .0085)) * ahead; shade = np.clip(.75 * spot(.017, eye[1] + .008, eye[2] - .002, .011) + .5 * spot(.030, eye[1] - .010, eye[2], .012) + .7 * step(.0045, .0015, np.abs(y - lip)) * (x < .023) * ahead
        + .5 * spot(0, lip - .014, chin[2] - .004, .010) + .8 * step(chin[1] + .002, chin[1] - .02, y) * step(chin[2] - .10, chin[2] - .02, z) + .55 * spot(.009, nose[1] - .007, nose[2] - .012, .006), 0, 1)
    speck = step(.60, .74, uneven(P + 3 * k, 330, 2)) * step(.35, .6, uneven(P, 25, 2)) * ahead * (.42 if k % 3 == 1 else .10); blotch = (uneven(P + k, 110, 3) - .5) * .30
    c = c * (1 + blotch)[:, None]; c = c * (1 - red[:, None] * [.02, .15, .15]); c = c * (1 - lips[:, None] * ([.16, .26, .22] if man else [.08, .24, .18])); c = c * (1 - shade[:, None] * [.38, .50, .52]); c = c * (1 - speck[:, None] * [.25, .42, .5])
    if man:
        grows = beard_at(P, f); dark = grows * (.30 + .5 * ((k * 3) % 4) / 3) * (.55 + .9 * uneven(P, 700, 2)); c = c * (1 - np.clip(dark, 0, .8)[:, None] * [.62, .58, .50])
    def high(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; wave = uneven(P, 70, 2); brow = step(eye[1] + .022, eye[1] + .034, y) * step(.045, .02, x) * ahead
        lines = .55 * brow * step(.3, .6, uneven(P, 50, 2)) * np.abs(np.sin((y + .016 * wave + x * x * 1.5) * 430)) ** 8 + .9 * np.exp(-((x - .018 - (nose[1] + .004 - y) * .42) / .0016) ** 2) * (y < nose[1] + .006) * (y > lip - .006) * ahead
        crow = step(.040, .046, x) * step(.062, .054, x) * (np.abs(y - eye[1]) < .013) * np.abs(np.sin((y - eye[1]) * 520 * (1 - 4 * (x - .045)))) ** 5 * ahead
        return -.00055 * (.35 + old) * (lines + crow) + .00016 * uneven(P, 900, 2) + .0005 * uneven(P, 170, 2)
    e = .0004; h = high(P); g = np.stack([(high(P + np.eye(3)[i] * e) - h) / e for i in range(3)], 1); g -= N * (g * N).sum(1, keepdims=True); d = unit(face * 2 - 1 - g * .9); line = np.clip(-h / .0005, 0, 1)
    return c * (1 - .12 * line)[:, None], d * .5 + .5


def draws_sheets(colour, face, third, room):
    """Fur, strands and two woven bands, in the room that was left in the picture."""
    def tile(name, c, d, a): X, Y, W, H = room[name]; colour[Y:Y + H, X:X + W] = c; face[Y:Y + H, X:X + W] = d; third[Y:Y + H, X:X + W] = a
    X, Y, W, H = room["fur"]; y, x = np.mgrid[0:H, 0:W].astype(float); P = np.stack([x / W, y / H, 0 * x], -1).reshape(-1, 3); wave = (uneven(P, 7, 3).reshape(H, W) - .5); hair = uneven(np.stack([(x / W + wave * .16) * 1.0, y / H * .10, 0 * x], -1).reshape(-1, 3), 90, 3).reshape(H, W)
    curl = uneven(P, 15, 2).reshape(H, W); dense = np.clip(.30 + .55 * hair + .55 * (curl - .5), .12, 1); low = y > H * .5; q = (y / H - .5) * 2; u = (x / W * 4) % 1
    strand = uneven(np.stack([x / W + wave * .05 * q, 0 * x, 0 * x], -1).reshape(-1, 3), 120, 2).reshape(H, W); there = (strand + .42 * (1 - np.abs(u * 2 - 1) ** 2.5) > .48 + .46 * q ** 1.5) & (np.abs(u - .5) < .47)
    r = np.where(low, np.clip(.28 + .45 * strand + .30 * q, 0, 1), dense); b = np.where(low, there * 1., 1.); tile("fur", np.stack([r, r, b], -1), (.5, .5, 1.), (0, .9, 0))
    X, Y, W, H = room["beard"]; y, x = np.mgrid[0:H, 0:W].astype(float); q = y / H; u = (x / W * 4) % 1; w = uneven(np.stack([x / W, q * .4, 0 * x], -1).reshape(-1, 3), 9, 2).reshape(H, W) - .5
    s = uneven(np.stack([x / W + w * .09 * q, 0 * x, 0 * x], -1).reshape(-1, 3), 130, 2).reshape(H, W); there = (s + .40 * (1 - np.abs(u * 2 - 1) ** 2.2) > .42 + .50 * q ** 1.8) & (np.abs(u - .5) < .47)
    r = np.clip(.30 + .55 * s + .1 * q, 0, 1); tile("beard", np.stack([r, r, there * 1.], -1), (.5, .5, 1.), (0, .6, 0))
    for name in ("edge", "band"):
        X, Y, W, H = room[name]; y, x = np.mgrid[0:H, 0:W].astype(float); n = W / 12; u = (x % n) / n * 2 - 1; v = y / (H - 1) * 2 - 1; thread = .84 + .16 * np.sin(x * 2.1) * np.sin(y * 2.1); base = np.ones((H, W, 3)) * [.80, .78, .74]
        if name == "edge":
            # Lozenges with a cross in them between two cords: dark and red on the dye.
            l = np.abs(u) + np.abs(v) * 1.25; red = (np.abs(l - .78) < .13) | (l < .24); dark = (np.abs(np.abs(v) - .84) < .07) | ((np.abs(np.abs(u) - 1) < .16) & (np.abs(v) < .3)); base[red] = [.74, .22, .16]; base[dark] = [.30, .22, .20]
        else:
            z = np.abs(((u * 2) % 2) - 1) * 1.1 - .55; gold = np.abs(v - z) < .2; dark = np.abs(np.abs(v) - .86) < .10; base[gold] = [.50, .28, .20]; base[dark] = [.52, .40, .32]
        ridge = np.stack([.5 + .10 * np.sin(x * 2.1), .5 + .10 * np.sin(y * 2.1), np.full_like(x, .96)], -1); wear = .78 + .4 * uneven(np.stack([x / W, y / W, 0 * x], -1).reshape(-1, 3), 30, 3).reshape(H, W); tile(name, base * (thread * wear)[..., None], ridge, (0, .8, 0))


def dressed(ms, skull, names, who, size):
    """The new parts, by name, that go with those in `ms`."""
    falls_free(ms["belt"], names)
    man = who == "male"; room = ROOM[who]; new = {}; hanging_hands(ms["hands"], names)
    if man: falls_free(ms["cloak"], names); ms["mantle"]["neck"] = True
    else: ms["shawl"]["neck"] = True
    for name, which, wide, sheet in EDGES[who]: new[f"{name}_edge"] = edge_of(ms[name], which, wide, room[sheet], size)
    new["fur"] = fur_collar(ms["mantle" if man else "shawl"], room["fur"], size)
    if man: new["cloak_fur"] = fur_collar(ms["cloak"], room["fur"], size)
    heads = [ms[f"head{i}"] for i in range(8)]; new["furhat"] = fur_hat(heads[0], skull, room["fur"], size)
    if man:
        marks = [face_marks(h, None) for h in heads]; full, short = (beard(heads, skull, marks, room["beard"], size, l, s) for l, s in ((.024, 1), (.004, 2))); new["beard"] = full
        for name, hair, b in (("bearded01", "short01", full), ("bearded02", "short02", short), ("bearded04", "short04", full)):
            h = ms[hair]; k = len(h["v"]); new[name] = part(h, *(np.concatenate([h[x], b[x]]) for x in ("v", "n", "uv")), np.concatenate([h["t"], b["t"] + k]), *(np.concatenate([h[x], b[x]]) for x in ("bones", "much")))
    return new


# --- How one stands who waits ---

def times(a, b):
    ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)


def turned(q, v): return times(times(q, np.concatenate([np.broadcast_to(v, q.shape[:-1] + (3,)), np.zeros(q.shape[:-1] + (1,))], -1)), q * [-1, -1, -1, 1])[..., :3]


def frame(way, side):
    """The turn that takes a pair of ways at right angles to each other from the axes, as columns."""
    a = unit(way); b = unit(side - a * (side * a).sum(-1, keepdims=True)); return np.stack([a, b, np.cross(a, b)], -1)


def as_quat(m):
    from scipy.spatial.transform import Rotation
    return Rotation.from_matrix(m).as_quat()


def between(a, b, s=.5):
    b = np.where((a * b).sum(-1, keepdims=True) < 0, -b, b); return unit(a + (b - a) * s)


# Where the wrist of the left hand is, which way the hand points, where its palm is, where the elbow is and what they go along with. The right hand is its like,
# if it is not said apart. In metres for a man whose shoulders are 1.394 over the ground.
HANG = ((.262, .925, .060), (-.06, -1, .16), (-1, 0, -.25), (.35, 0, -1), "chest"); STANCES = {
    "stand": ("stand", HANG, HANG), "listen_1": ("listen_1", HANG, HANG), "listen_2": ("listen_2", HANG, HANG),
    "clasped": ("listen_1", ((.090, 1.010, .230), (-.80, -.42, .16), (0, -.25, -1), (1, -.1, -.5), "waist"), ((.075, .985, .250), (-.80, -.40, .10), (0, -.25, -1), (1, -.1, -.5), "waist")),
    "akimbo": ("listen_2", ((.225, 1.075, -.005), (-.30, -.50, .80), (-1, -.1, -.3), (1, .1, -.6), "hips"), None),
    "behind": ("listen_1", ((.085, 1.000, -.135), (-.85, -.40, -.20), (.1, 0, -1), (.8, 0, -1), "waist"), ((.060, .975, -.165), (-.85, -.35, -.15), (.1, 0, -1), (.8, 0, -1), "waist")),
    "belt": ("listen_2", HANG, ((.100, 1.070, .205), (-.70, -.45, .25), (0, -.15, -1), (1, -.1, -.5), "waist")),
    "at_hip": ("listen_1", ((.225, 1.075, -.005), (-.30, -.50, .80), (-1, -.1, -.3), (1, .1, -.6), "hips"), HANG)}


def stances(g):
    """Ways to stand with something to do for one's hands, made of what the body does when one listens. Those hands were only guessed at when they were recorded."""
    import copy
    j = g.j; nodes = j["nodes"]; over = {c: k for k, n in enumerate(nodes) for c in n.get("children", [])}; names = {n["name"]: k for k, n in enumerate(nodes)}; off = np.array([n.get("translation", [0, 0, 0]) for n in nodes], float)
    rest = {}
    for k in range(len(nodes)): rest[k] = off[k] + (rest[over[k]] if k in over else 0)
    large = rest[names["uarm_l"]][1] / 1.394; told = {a["name"]: a for a in j["animations"]}; taken = {}
    for of in {x[0] for x in STANCES.values()} | {"arms"}:
        a = told[of]; taken[of] = {(c["target"]["node"], c["target"]["path"]): g.got(a["samplers"][c["sampler"]]["output"]).astype(float) for c in a["channels"]}
    def put(name, base, turns):
        a = told[base]
        if name != base: a = copy.deepcopy(a); a["name"] = name; j["animations"].append(a)
        for c in a["channels"]:
            k = c["target"]["node"]
            if c["target"]["path"] != "rotation" or k not in turns: continue
            s = a["samplers"][c["sampler"]]; j["accessors"].append({x: y for x, y in j["accessors"][s["output"]].items() if x not in ("min", "max")}); s["output"] = len(j["accessors"]) - 1; g.put(s["output"], turns[k])
    for name, (base, left, right) in STANCES.items():
        have = taken[base]; many = len(have[0, "rotation"]); world, at = {}, {}
        def stood(k):
            if k in world: return
            own = have.get((k, "rotation"), np.tile([0, 0, 0, 1.], (many, 1)))
            if k not in over: world[k] = own; at[k] = have.get((k, "translation"), np.tile(off[k], (many, 1))); return
            stood(over[k]); u = over[k]; world[k] = times(world[u], own); at[k] = at[u] + turned(world[u], off[k])
        turns = {}
        for side, s, it in (("l", 1, left), ("r", -1, right or left)):
            wrist, points, palm, elbow, goes = it; flip = np.array([s, 1, 1]); b = {x: names[f"{x}_{side}"] for x in ("shoulder", "uarm", "elbow", "farm", "twist", "hand", "grip", "curl")}; f = names[goes]
            for k in (f, b["uarm"]): stood(k)
            S = at[b["uarm"]]; W = at[f] + turned(world[f], np.array(wrist) * flip * large - rest[f]); u0, l0 = rest[b["farm"]] - rest[b["uarm"]], rest[b["hand"]] - rest[b["farm"]]; L1, L2 = np.linalg.norm(u0), np.linalg.norm(l0)
            d = np.linalg.norm(W - S, axis=1); way = unit(W - S); d = np.minimum(d, (L1 + L2) * .995)[:, None]; a = (L1 ** 2 - L2 ** 2 + d ** 2) / (2 * d); out = turned(world[f], np.array(elbow) * flip); out = unit(out - way * (out * way).sum(1, keepdims=True))
            E = S + way * a + out * np.sqrt(np.maximum(L1 ** 2 - a ** 2, 0)); W = S + way * d; bent = np.cross(E - S, W - E); hinge = np.cross(u0, l0)
            upper, lower = (as_quat(frame(x, bent) @ frame(x0, hinge).T) for x, x0 in ((E - S, u0), (W - E, l0)))
            h0 = rest[b["grip"]] - rest[b["hand"]]; h, p = (turned(world[f], np.array(x) * flip) for x in (points, palm)); hand = as_quat(frame(h, p) @ frame(h0, np.array([-s, 0., 0])).T)
            # The fingers lie easily bent.
            axis = unit(np.cross(unit(h0), [-s, 0., 0])); soft = lambda x: np.tile(np.append(axis * np.sin(x / 2), np.cos(x / 2)), (many, 1)); back = lambda q: q * [-1, -1, -1, 1]
            turns |= {b["uarm"]: times(back(world[b["shoulder"]]), upper), b["farm"]: times(back(upper), lower), b["elbow"]: between(np.tile([0, 0, 0, 1.], (many, 1)), times(back(upper), lower)), b["twist"]: between(np.tile([0, 0, 0, 1.], (many, 1)), times(back(lower), hand))}
            turns |= {b["hand"]: times(back(times(lower, turns[b["twist"]])), hand), b["grip"]: soft(.22), b["curl"]: soft(.35)}
        put(name, base, turns)
    # Crossed arms, as somebody had them who did it with the whole body, on one who only stands.
    have = taken["arms"]; n = len(taken["listen_2"][0, "rotation"]); arm = [names[f"{x}_{s}"] for x in ("shoulder", "uarm", "elbow", "farm", "twist", "hand", "grip", "curl") for s in "lr"]
    put("folded", "listen_2", {k: np.tile(have[k, "rotation"][len(have[k, "rotation"]) // 2], (n, 1)) for k in arm if (k, "rotation") in have})
