# Makes orbs/people/people.head from ICT-FaceKit: https://github.com/ICT-VGL/ICT-FaceKit (MIT, see
# ../LICENSE-ICT-FaceKit). Run it again only to change what is taken from there.
#
#   pip install numpy trimesh embreex
#   python3 orbs/people/make/people.py <folder of ICT-FaceKit>
#
# What it writes is told in `read_people` in ../lib.or, which reads it.
import glob, os, sys
import numpy as np
import trimesh

here = os.path.dirname(os.path.abspath(__file__))
model = os.path.join(sys.argv[1], 'FaceXModel')
MODES = 32
rng = np.random.default_rng(5)


def corners_of(path):
    return np.array([l.split()[1:4] for l in open(path) if l.startswith('v ')], dtype=np.float64) / 100


base = corners_of(os.path.join(model, 'generic_neutral_mesh.obj'))
quads, seams, laid = [], [], []
for line in open(os.path.join(model, 'generic_neutral_mesh.obj')):
    if line.startswith('vt '):
        laid.append([float(x) for x in line.split()[1:3]])
    if line.startswith('f '):
        q = [[int(x) - 1 for x in c.split('/')[:2]] for c in line.split()[1:]]
        quads.append([c[0] for c in q])
        seams.append([c[1] for c in q])
laid = np.array(laid)
modes = np.stack([corners_of(p) - base for p in sorted(glob.glob(os.path.join(model, 'identity*.obj')))[:MODES]])

# What a face can do, both sides where there are two. The order is `pull_names` in lib.or.
NAMES = '''jawOpen jawForward jawLeft jawRight mouthClose mouthFunnel mouthPucker mouthLeft mouthRight
mouthRollLower mouthRollUpper mouthShrugLower mouthShrugUpper mouthSmile_L mouthSmile_R mouthFrown_L mouthFrown_R
mouthDimple_L mouthDimple_R mouthStretch_L mouthStretch_R mouthPress_L mouthPress_R mouthLowerDown_L mouthLowerDown_R
mouthUpperUp_L mouthUpperUp_R noseSneer_L noseSneer_R cheekPuff_L cheekPuff_R cheekSquint_L cheekSquint_R
browDown_L browDown_R browInnerUp_L browInnerUp_R browOuterUp_L browOuterUp_R eyeBlink_L eyeBlink_R eyeSquint_L eyeSquint_R
eyeWide_L eyeWide_R eyeLookUp_L eyeLookUp_R eyeLookDown_L eyeLookDown_R'''.split()
moves = np.stack([corners_of(os.path.join(model, n + '.obj')) - base for n in NAMES])


def triangles(first, last):
    out = []
    for q in quads[first:last]:
        out.append([q[0], q[1], q[2]])
        if len(q) == 4:
            out.append([q[0], q[2], q[3]])
    return np.array(out)


def facing_of(at, faces):
    out = np.zeros_like(at)
    n = np.cross(at[faces[:, 1]] - at[faces[:, 0]], at[faces[:, 2]] - at[faces[:, 0]])
    for k in range(3):
        np.add.at(out, faces[:, k], n)
    return out / np.maximum(np.linalg.norm(out, axis=1), 1e-12)[:, None]


# --- The parts ---
# Corners: skin 0 to 14061 (face, head and neck, mouth, eye sockets), then gums, tongue and teeth
# without the wisdom teeth, then the wet edge and the shade of the eyes.
skin_faces = triangles(0, 14034)
inner_faces = triangles(14034, 21496)
wisdom = lambda a: (17039 <= a) & (a <= 17229) | (19056 <= a) & (a <= 19425) | (21272 <= a) & (a <= 21450)
inner_faces = inner_faces[~wisdom(inner_faces[:, 0])]
wet_faces = triangles(24692, 25018)
shade_faces = triangles(25048, 25304)
all_faces = np.concatenate([skin_faces, inner_faces, wet_faces, shade_faces])
facing = facing_of(base, all_faces)

used = np.concatenate([np.arange(14062), np.unique(inner_faces), np.unique(wet_faces), np.unique(shade_faces)])
new = np.full(len(base), -1)
new[used] = np.arange(len(used))
counts = [14062, len(np.unique(inner_faces)), len(np.unique(wet_faces)), len(np.unique(shade_faces))]

# A place that lies between corners goes along with them: rows of (corner, share).
between = [[(int(i), 1.0)] for i in used]
lifts = [np.zeros(3) for _ in used]

# --- Lashes: curves over ICT's cards ---
lash_points, lashes = 6, [0, 0]


def cards(first, last):
    left = {}
    for q, t in zip(quads[first:last], seams[first:last]):
        for a in q:
            left.setdefault(a, a)
        for a in q[1:]:
            left[find_root(left, a)] = find_root(left, q[0])
    groups = {}
    for q, t in zip(quads[first:last], seams[first:last]):
        groups.setdefault(find_root(left, q[0]), []).append((q, t))
    return list(groups.values())


def find_root(left, x):
    while left[x] != x:
        x = left[x]
    return x


def add_lashes(first, last, upper, lower):
    made = []
    for group in cards(first, last):
        places = {}
        for q, t in group:
            for a, b in zip(q, t):
                places.setdefault(a, laid[b])
        us = np.array(sorted({round(float(p[0]) * 40) / 40 for p in places.values()}))
        vs = np.array(sorted({round(float(p[1]) * 40) / 40 for p in places.values()}))[::-1]
        grid = {(int(np.argmin(abs(us - p[0]))), int(np.argmin(abs(vs - p[1])))): a for a, p in places.items()}
        columns = [i for i in range(len(us)) if all((i, j) in grid for j in range(len(vs)))]
        up = np.mean([base[grid[(i, len(vs) - 1)]][1] - base[grid[(i, 1)]][1] for i in columns]) > -0.0005
        many = upper if up else lower
        for k in range(many):
            u = (k + 0.5 + rng.uniform(-0.6, 0.6)) / many * (len(columns) - 1)
            lean = rng.normal(0, 0.3) if up else rng.normal(0, 0.45)
            # As the cards bend, but shorter, and shortest at the ends of the lid.
            long = (0.7 if up else 0.45) * rng.uniform(0.75, 1.05) * (1 - 0.3 * abs(2 * (k + 0.5) / many - 1) ** 3)
            row = []
            for j in range(lash_points):
                t = j / (lash_points - 1)
                v = t * (len(vs) - 1.001)
                w = np.clip(u + lean * t * t, 0, len(columns) - 1.001)
                i0, j0 = int(w), int(v)
                fu, fv = w - i0, v - j0
                here = [(i0, j0, (1 - fu) * (1 - fv)), (i0 + 1, j0, fu * (1 - fv)), (i0, j0 + 1, (1 - fu) * fv), (i0 + 1, j0 + 1, fu * fv)]
                r0 = int(np.clip(u, 0, len(columns) - 1.001))
                fr = np.clip(u, 0, len(columns) - 1.001) - r0
                row.append([(grid[(columns[i], n)], f * long) for i, n, f in here] + [(grid[(columns[r0], 0)], (1 - fr) * (1 - long)), (grid[(columns[r0 + 1], 0)], fr * (1 - long))])
            made.append(row)
    return made


# --- Brows: hairs that lie on the skin ---
brow_points = 5
skin_mesh = trimesh.Trimesh(base[:14062], skin_faces, process=False)
front = trimesh.Trimesh(base[:9409], triangles(0, 9230), process=False)


def on_face(x, y):
    hit, _, face = front.ray.intersects_location([[x, y, 0.2]], [[0, 0, -1]], multiple_hits=False)
    q = front.faces[face[0]]
    b = trimesh.triangles.points_to_barycentric(base[q][None], hit)[0]
    n = np.sum(facing[q] * b[:, None], axis=0)
    return [(int(a), float(w)) for a, w in zip(q, b)], n / np.linalg.norm(n), hit[0]


# The middle of a brow, from the nose and out, and half its height there.
line = np.array([[0.0108, 0.0532, 0.0040], [0.0175, 0.0550, 0.0047], [0.0250, 0.0570, 0.0043], [0.0335, 0.0586, 0.0036], [0.0415, 0.0582, 0.0027], [0.0480, 0.0562, 0.0018], [0.0530, 0.0535, 0.0008]])


def along(t):
    f = t * (len(line) - 1)
    i = min(int(f), len(line) - 2)
    p = [line[max(i - 1, 0)], line[i], line[i + 1], line[min(i + 2, len(line) - 1)]]
    f -= i
    return 0.5 * (2 * p[1] + (p[2] - p[0]) * f + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * f * f + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * f ** 3)


def brow(way, many):
    hairs = []
    for k in range(many):
        t = rng.beta(1.05, 1.15)
        c = along(t)
        d = along(min(t + 0.02, 1)) - along(max(t - 0.02, 0))
        tangent = d[:2] / np.linalg.norm(d[:2])
        off = np.clip(rng.normal(0, 0.55), -1.15, 1.15)
        root = c[:2] + np.array([-tangent[1], tangent[0]]) * off * c[2]
        # Up at the nose, out along the brow further on, those above down and those below up.
        steep = np.interp(t, [0, 0.12, 0.35, 0.7, 1], [1.0, 0.8, 0.45, 0.12, -0.05]) - off * np.interp(t, [0, 0.3, 1], [0.15, 0.5, 0.35]) + rng.normal(0, 0.1)
        go = np.array([tangent[0] * np.cos(steep) - tangent[1] * np.sin(steep), tangent[0] * np.sin(steep) + tangent[1] * np.cos(steep)])
        long = np.interp(t, [0, 0.2, 0.6, 1], [0.0062, 0.0082, 0.0078, 0.005]) * rng.uniform(0.7, 1.1)
        turnback = np.interp(t, [0, 0.4, 1], [-0.5, -0.35, -0.1])
        points, at = [], root - go * long * 0.15
        for j in range(brow_points):
            f = j / (brow_points - 1)
            share, n, _ = on_face(at[0] * way, at[1])
            points.append((share, n * (0.0001 + 0.0009 * f * (1.25 - f) * rng.uniform(0.7, 1.2))))
            a = turnback * f
            step = np.array([go[0] * np.cos(a) - go[1] * np.sin(a), go[0] * np.sin(a) + go[1] * np.cos(a)])
            at = at + step * long / (brow_points - 1)
        hairs.append((abs(off) + rng.uniform(0, 0.55), points))
    # The outermost last: a thinner brow is the first part of them.
    hairs.sort(key=lambda h: h[0])
    return [h[1] for h in hairs]


lash_first = len(between)
for n, (first, last) in enumerate([(25304, 25844), (25844, 26384)]):
    rows = add_lashes(first, last, 60, 18)
    rng.shuffle(rows)
    lashes[n] = len(rows)
    for row in rows:
        for share in row:
            between.append(share)
            lifts.append(np.zeros(3))
brow_many = 900
for way in (1, -1):
    for hair in brow(way, brow_many):
        for share, lift in hair:
            between.append(share)
            lifts.append(lift)
# The middles of the eyes, and a place on each iris, last.
eye_first = len(between)


def middle(p):
    a = np.c_[2 * p, np.ones(len(p))]
    r = np.linalg.lstsq(a, (p ** 2).sum(1), rcond=None)[0]
    return r[:3], np.sqrt(r[3] + (r[:3] ** 2).sum())


scleras = [(21451, 22221), (23021, 23791)]
# The ball without the bulge before the iris.
round_part = [np.arange(a, b)[base[a:b, 2] < 0.088] for a, b in scleras]
eyes = [middle(base[k]) for k in round_part]

rows = np.repeat(np.arange(len(between)), [len(s) for s in between])
cols = np.array([c for s in between for c, _ in s])
shares = np.array([w for s in between for _, w in s])


def gathered(field):
    out = np.zeros((len(between), 3))
    np.add.at(out, rows, field[cols] * shares[:, None])
    return out


places = gathered(base) + np.array(lifts)
facings = gathered(facing)
facings /= np.maximum(np.linalg.norm(facings, axis=1), 1e-9)[:, None]

# --- What the skin is like in each place ---
skin = base[:14062]
x, y, z = skin.T
side = abs(x)
ease = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
is_face = np.arange(14062) < 9409
is_mouth = (np.arange(14062) >= 11248) & (np.arange(14062) < 13294)
is_socket = np.arange(14062) >= 13294


def smooth_loop(ids, per=24):
    p = base[ids][:, :2]
    out = []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for t in np.arange(per) / per:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def inside_by(poly, p):
    a, b = poly, np.roll(poly, -1, 0)
    d = np.full(len(p), 1e9)
    odd = np.zeros(len(p), bool)
    for s, e in zip(a, b):
        t = np.clip(((p - s) @ (e - s)) / max(((e - s) ** 2).sum(), 1e-18), 0, 1)
        d = np.minimum(d, np.linalg.norm(p - s - t[:, None] * (e - s), axis=1))
        cross = (s[1] > p[:, 1]) != (e[1] > p[:, 1])
        odd ^= cross & (p[:, 0] < (e[0] - s[0]) * (p[:, 1] - s[1]) / (e[1] - s[1] if e[1] != s[1] else 1e-18) + s[0])
    return np.where(odd, d, -d)


MULTI = [int(v) for v in '1225 1888 1052 367 1719 1722 2199 1447 966 3661 4390 3927 3924 2608 3272 4088 3443 268 493 1914 2044 1401 3615 4240 4114 2734 2509 978 4527 4942 4857 1140 2075 1147 4269 3360 1507 1542 1537 1528 1518 1511 3742 3751 3756 3721 3725 3732 5708 5695 2081 0 4275 6200 6213 6346 6461 5518 5957 5841 5702 5711 5533 6216 6207 6470 5517 5966'.split()]
lip_line = smooth_loop(MULTI[48:60])
lips = ease(-0.0006, 0.0010, inside_by(lip_line, skin[:, :2])) * (z > 0.09) * is_face
eye_line = [smooth_loop(MULTI[36:42]), smooth_loop(MULTI[42:48])]
near_eye = np.maximum(inside_by(eye_line[0], skin[:, :2]), inside_by(eye_line[1], skin[:, :2]))
rim = ease(-0.0018, 0.0002, near_eye) * is_face * (z > 0.07)
around_eye = np.exp(-np.maximum(-near_eye - 0.001, 0) / 0.0075) * is_face * (z > 0.06)
blob = lambda c, r: np.exp(-(((np.c_[side, y, z] - c) / r) ** 2).sum(1))
ear = ease(0.066, 0.074, side) * ease(-0.045, -0.03, y) * ease(0.05, 0.04, y) * ease(-0.05, -0.03, z) * ease(0.045, 0.03, z)
red = np.clip(0.75 * blob([0.043, -0.004, 0.085], [0.020, 0.017, 0.05]) + 0.8 * blob([0, 0.004, 0.128], [0.014, 0.011, 0.02]) + 0.55 * blob([0.013, -0.004, 0.112], [0.008, 0.009, 0.02]) + 0.75 * ear + 0.35 * blob([0, -0.063, 0.108], [0.016, 0.012, 0.03]) + 0.35 * rim + 0.25 * around_eye, 0, 1)
# The hairline: over the forehead, in at the temples, down before the ears and behind them.
forehead = y - (0.099 - 0.35 * np.clip(side - 0.040, 0, 0.02))
temple = 0.052 - z + 0.35 * np.clip(y - 0.055, -0.02, 0.05)
behind = np.minimum(-0.018 - z, y + 0.062)
burn = np.minimum(np.minimum(0.035 - z, y - 0.012), z)
grows = np.maximum(np.maximum(np.minimum(forehead, 0.095 - z), np.minimum(temple, y - 0.040)), np.maximum(behind, burn))
hair = ease(-0.002, 0.007, grows) * (1 - np.clip(ear * 1.6, 0, 1)) * (is_face | (np.arange(14062) < 11248))
lower = np.maximum(ease(-0.020, -0.036, y - 0.42 * np.clip(side - 0.030, 0, 1)), 0) * ease(-0.108, -0.080, y) * ease(-0.012, 0.012, z)
mustache = blob([0.012, -0.0185, 0.112], [0.020, 0.0055, 0.03])
beard = np.clip(np.maximum(lower, mustache) * (1 - np.clip(lips * 1.5, 0, 1)), 0, 1) * is_face
# How much of the sky a place sees, with nothing before the mouth.
closed = trimesh.Trimesh(np.concatenate([base[:14062]]), skin_faces, process=False)
balls = [trimesh.creation.icosphere(3, r) for _, r in eyes]
for b, (c, _) in zip(balls, eyes):
    b.apply_translation(c)
scene = trimesh.util.concatenate([closed] + balls)
ways = rng.normal(size=(160, 3))
ways /= np.linalg.norm(ways, axis=1)[:, None]
free = np.zeros(14062)
weight = np.zeros(14062)
for w in ways:
    lean = facing[:14062] @ w
    ok = np.where(lean > 0.02)[0]
    hit = scene.ray.intersects_any(skin[ok] + facing[:14062][ok] * 0.0004 + w * 0.0002, np.repeat(w[None], len(ok), 0))
    free[ok] += lean[ok] * ~hit
    weight[ok] += lean[ok]
free /= np.maximum(weight, 1e-6)
free = np.where(is_mouth, 0.12, free)
print('sees the sky', free[:9409].mean())
# Shade under the brows, where the hairs stand close.
brows = np.zeros(14062)
for t in np.linspace(0, 1, 60):
    c = along(t)
    brows = np.maximum(brows, np.exp(-(((side - c[0]) / 0.0022) ** 2 + ((y - c[1]) / (c[2] * 0.8 + 0.0002)) ** 2)))
brows *= is_face * (z > 0.05)
inside = is_mouth * 1.0 + 0.5 * is_socket
marks = np.stack([lips, red, hair, beard, around_eye, rim, free, inside, brows], 1)
marks = np.round(np.clip(marks, 0, 1) * 255).astype(np.uint8)

# --- Written ---
out = bytearray()


def put_u32(*n):
    out.extend(np.array(n, dtype='<u4').tobytes())


def put_i16(a):
    # All low bytes and then all high ones, which packs better.
    a = np.asarray(a).astype('<i2').ravel()
    out.extend((a & 255).astype(np.uint8).tobytes())
    out.extend(((a >> 8) & 255).astype(np.uint8).tobytes())


UNIT = 1e-5  # a hundredth of a millimetre
faces = [new[f] for f in (skin_faces, inner_faces, wet_faces, shade_faces)]
put_u32(0x4F524931, len(between), len(facings), MODES, len(NAMES), *counts, *[len(f) for f in faces], lash_first, lash_points, *lashes, brow_points, brow_many)
for v, r in eyes:
    put_u32(*np.round((np.r_[v, r] + 1) * 1e6).astype(int))
put_i16((places / UNIT).round().T)
out.extend(np.round(facings * 127).astype(np.int8).T.tobytes())
out.extend(marks.T.tobytes())
for f in faces:
    # The way from the corner before.
    put_i16(np.diff(f.ravel(), prepend=0).astype(np.int64) if len(f) else [])
for m in range(MODES):
    d = gathered(modes[m])
    top = abs(d).max()
    put_u32(int(round(top * 1e7)))
    out.extend(np.round(d / top * 127).astype(np.int8).T.tobytes())
    for k, (c0, r0) in zip(round_part, eyes):
        c, r = middle(base[k] + modes[m][k])
        put_u32(*np.round((np.r_[c - c0, r - r0] + 1) * 1e6).astype(int))
total = 0
for n, m in zip(NAMES, moves):
    d = gathered(m)
    leans = gathered(facing_of(base + m, all_faces) - facing)
    size = np.linalg.norm(d, axis=1)
    keep = np.where(np.arange(len(size)) >= 11248, size > 3e-4, size > 1.2e-4)
    keep |= (np.linalg.norm(leans, axis=1) > 0.06) & (np.arange(len(size)) < 11248)
    ids = np.where(keep)[0]
    put_u32(len(ids))
    put_i16(np.diff(ids, prepend=0))
    put_i16((d[ids] / UNIT).round().T)
    out.extend(np.round(np.clip(leans[ids] / 2, -1, 1) * 127).astype(np.int8).T.tobytes())
    total += len(ids)

# --- Where each corner of the skin lies in the pictures of make/skin.py ---
own = [set() for _ in range(14062)]
beyond = np.zeros(14062, bool)
for q, seam in zip(quads, seams):
    ids = np.array(q)
    if (ids < 9409).all():
        for a, b in zip(q, seam):
            own[a].add(b)
    elif ((ids >= 9409) & (ids < 11248)).any():
        beyond[ids[ids < 9409]] = True
on = np.full((14062, 2), 0.5)
for a in range(9409):
    if own[a]:
        on[a] = laid[min(own[a])]
        beyond[a] |= len(own[a]) > 1
    else:
        beyond[a] = True
from scipy.spatial import cKDTree
with_place = np.array([a for a in range(9409) if own[a]])
others = np.setdiff1d(np.arange(14062), with_place)
on[others] = on[with_place[cKDTree(skin[with_place]).query(skin[others])[1]]]
photo = ease(0.001, 0.014, cKDTree(skin[beyond]).query(skin)[0]) * is_face
print('in the pictures', photo.mean(), 'u', on.min(0), on.max(0), 'edge', beyond.sum())
put_i16(np.round(on.T * 32000))
out.extend(np.round(photo * 255).astype(np.uint8).tobytes())
path = os.path.join(here, '..', 'people.head')
open(path, 'wb').write(out)
import zlib
print('corners', len(between), 'faces', [len(f) for f in faces], 'moved', total, 'lashes', lashes, 'bytes', len(out), 'packed', len(zlib.compress(bytes(out), 9)))
