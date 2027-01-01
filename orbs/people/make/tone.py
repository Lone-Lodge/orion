# Makes orbs/people/tone.jpg and relief.jpg: what colours the skin of a face, and how high it stands, laid out as
# the flat form of ICT-FaceKit. Everything in them is worked out here, from where each place is on the mean head.
#
#   pip install numpy scipy pillow
#   python3 orbs/people/make/tone.py
#
# tone.jpg: red is how much blood shows, green how brown the skin is, 128 for the mean of both, and blue how
# much light a place lets go: pores, and the roots of a beard. relief.jpg is the height: pores, the net of
# lines between them, and in the middle of the face the real pores of pores.png.
import os

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
N = 2048
rng = np.random.default_rng(11)


# The corners, faces and places of people.head, as `read_people` in face.or reads them.
def head():
    b = np.frombuffer(open(os.path.join(here, 'people.head'), 'rb').read(), np.uint8)
    first = b[:76].view('<u4')
    many, skins, n = int(first[1]), int(first[5]), int(first[9]) * 3

    def i16(at, count):
        return (b[at:at + count].astype(int) + b[at + count:at + 2 * count].astype(int) * 256).astype(np.uint16).astype(np.int16).astype(float)

    at = 76 + 32
    places = i16(at, many * 3).reshape(3, many).T[:skins] * 1e-5
    marks_at = at + many * 9
    faces = np.cumsum(i16(marks_at + skins * 9, n).astype(int)).reshape(-1, 3)
    marks = b[marks_at:marks_at + skins * 9].reshape(9, skins).T / 255
    laid = len(b) - skins * 5
    on = i16(laid, skins * 2).reshape(2, skins).T / 32000
    on[:, 1] = 1 - on[:, 1]
    return places, faces, marks, on


# What the corners say, for every pixel of the picture.
def spread(values, faces, on):
    out = np.zeros((N, N, values.shape[1]))
    got = np.zeros((N, N), bool)
    p = on * N - 0.5
    for f in faces:
        if f.max() >= 9409:
            continue
        a, b, c = p[f]
        low = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)) - 1, 0).astype(int)
        high = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)) + 2, N).astype(int)
        # One over a seam lies across the whole picture.
        if (high - low).max() > N // 5:
            continue
        whole = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(whole) < 1e-9:
            continue
        x, y = np.meshgrid(np.arange(low[0], high[0]), np.arange(low[1], high[1]))
        v = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / whole
        w = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / whole
        ok = (v >= -0.02) & (w >= -0.02) & (v + w <= 1.02)
        out[y[ok], x[ok]] = values[f[0]] * (1 - v - w)[ok, None] + values[f[1]] * v[ok, None] + values[f[2]] * w[ok, None]
        got[y[ok], x[ok]] = True
    return out, got


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


places, faces, marks, on = head()
both, got = spread(np.c_[places, marks], faces, on)
X, Y, Z = both[..., 0], both[..., 1], both[..., 2]
lips, around, rim, beard, inside = both[..., 3], both[..., 7], both[..., 8], both[..., 6], both[..., 10]
side = abs(X)
# Metres to a pixel, which is not the same everywhere.
gy = np.gradient(both[..., :3], axis=0)
gx = np.gradient(both[..., :3], axis=1)
wide = gaussian_filter(np.where(got, np.clip(np.sqrt(np.linalg.norm(gx, axis=2) * np.linalg.norm(gy, axis=2)), 3e-5, 4e-4), 1.2e-4), 12)
ys, xs = np.where(got)
P = both[ys, xs, :3]


# Noise in the space of the head, so that nothing is drawn out where the picture is.
grid = rng.normal(size=(64, 64, 64))
grid = gaussian_filter(grid, 0.9, mode='wrap')
grid /= grid.std()


def noise(size, seed):
    out = np.zeros((N, N))
    q = P / size + np.array([seed * 7.3, seed * 3.1 + 11, seed * 5.7 + 5])
    out[ys, xs] = map_coordinates(grid, q.T, order=1, mode='grid-wrap')
    return out


def blob(c, r):
    return np.exp(-(((side - c[0]) / r[0]) ** 2 + ((Y - c[1]) / r[1]) ** 2 + ((Z - c[2]) / r[2]) ** 2))


# --- Spots: pores, freckles, moles, the roots of hairs ---
# Places no nearer each other than about `apart` metres.
def strewn(apart, share=1.0):
    many = int(len(P) * 0.9)
    pick = rng.permutation(len(P))[:many]
    taken, cells = [], set()
    for i in pick:
        k = tuple((P[i] / apart).astype(int))
        if k in cells:
            continue
        cells.add(k)
        taken.append(i)
    taken = np.array(taken)
    return taken[rng.random(len(taken)) < share]


def spots(at, size, much):
    near = cKDTree(P[at])
    far, which = near.query(P, distance_upper_bound=size.max() * 2.5)
    ok = np.isfinite(far)
    out = np.zeros((N, N))
    out[ys[ok], xs[ok]] = much[which[ok]] * np.exp(-(far[ok] / size[which[ok]]) ** 2)
    return out


at_pore = strewn(0.00085)
p = P[at_pore]
s = abs(p[:, 0])
# Largest on the nose and beside it, then the forehead and the chin.
coarse = np.exp(-((s / 0.030) ** 2 + ((p[:, 1] + 0.002) / 0.022) ** 2)) + 0.45 * np.exp(-((s / 0.03) ** 2 + ((p[:, 1] - 0.08) / 0.016) ** 2)) + 0.4 * np.exp(-((s / 0.02) ** 2 + ((p[:, 1] + 0.065) / 0.014) ** 2))
size = (0.00012 + 0.00013 * np.clip(coarse, 0, 1)) * rng.uniform(0.7, 1.25, len(p))
deep = (0.22 + 0.78 * np.clip(coarse, 0, 1)) * rng.uniform(0.3, 1, len(p))
pores = spots(at_pore, size, deep) * (1 - np.clip(lips * 2, 0, 1)) * (1 - 0.85 * np.clip(around, 0, 1))

at_root = strewn(0.0006, 0.8)
roots = spots(at_root, np.full(len(at_root), 0.00016), rng.uniform(0.4, 1, len(at_root))) * np.clip(beard * 1.2, 0, 1)

at_mark = strewn(0.0035, 0.2)
p = P[at_mark]
where = np.exp(-(((p[:, 1] - 0.012) / 0.03) ** 2)) * ease(0.03, 0.085, p[:, 2])
much = rng.random(len(p)) ** 2 * (0.25 + 0.75 * where)
marks_brown = spots(at_mark, rng.uniform(0.0003, 0.0009, len(p)), much)
at_red = strewn(0.006, 0.18)
marks_red = spots(at_red, rng.uniform(0.0006, 0.0018, len(at_red)), rng.random(len(at_red)) ** 2)

# --- Blood ---
cheek = blob([0.046, -0.002, 0.088], [0.024, 0.020, 0.05])
tip = blob([0, 0.002, 0.128], [0.013, 0.013, 0.022])
wings = blob([0.016, -0.006, 0.108], [0.007, 0.010, 0.02])
ear = ease(0.066, 0.074, side) * ease(0.05, 0.03, Z) * ease(-0.05, -0.03, Y) * ease(0.05, 0.035, Y)
chin = blob([0, -0.066, 0.108], [0.017, 0.012, 0.03])
under_nose = blob([0.006, -0.018, 0.115], [0.014, 0.006, 0.02])
between = blob([0, 0.05, 0.11], [0.014, 0.014, 0.03])
blood = 0.62 * cheek + 0.72 * tip + 0.7 * wings + 0.72 * ear + 0.34 * chin + 0.3 * under_nose + 0.22 * between + 0.42 * np.clip(around, 0, 1) + 0.9 * np.clip(rim, 0, 1)
# It gathers in clouds and in specks, the most where there is much of it.
cloud = 0.5 * noise(0.0085, 1) + 0.38 * noise(0.0036, 2) + 0.28 * noise(0.0015, 3) + 0.2 * noise(0.0007, 4)
blood = blood * (1 + 0.28 * cloud) + 0.085 * cloud + 0.3 * marks_red - 0.22 * blob([0.02, 0.083, 0.095], [0.05, 0.02, 0.05]) - 0.12 * ease(-0.03, -0.06, Y)
# Fine vessels: where two noises are both near 0 there is a thread.
threads = np.exp(-(noise(0.0042, 6) / 0.07) ** 2) * ease(0.3, 1.2, noise(0.007, 7))
blood += 0.24 * threads * np.clip(cheek * 1.1 + wings * 1.4 + tip * 0.7, 0, 1)

# --- Brown ---
patch = 0.45 * noise(0.011, 11) + 0.38 * noise(0.0042, 12) + 0.28 * noise(0.0019, 13) + 0.22 * noise(0.0009, 14)
brown = 0.07 * patch + 0.5 * marks_brown + 0.1 * blob([0.02, 0.083, 0.095], [0.05, 0.02, 0.05]) + 0.22 * np.clip(around, 0, 1) ** 1.5 - 0.05 * cheek + 0.05 * ease(-0.05, -0.09, Y)

lets_go = 0.5 * pores * (1 + 0.3 * noise(0.002, 21))
stub = roots

out = np.zeros((N, N, 3))
mid = lambda a, by: np.clip(128 + a * by, 0, 255)
out[..., 0] = mid(blood - blood[got].mean(), 110)
out[..., 1] = mid(brown - brown[got].mean(), 190)
# Pores take up to half, and the roots lie above: both are seen apart, for one who shaves and one who does not.
out[..., 2] = np.clip(128 - lets_go * 200 + stub * 120, 0, 255)


def grown_out(a, fill):
    # Beyond its edge a picture goes on as it was, or the edge is seen as a line.
    there = got.astype(float)
    done = np.where(got[..., None], a, 0)
    have = there.copy()
    for s in (2, 5, 12, 30):
        w = gaussian_filter(there, s)
        near = np.stack([gaussian_filter(np.where(got, a[..., k], 0), s) for k in range(a.shape[2])], -1) / np.maximum(w, 1e-5)[..., None]
        add = (have < 0.5) & (w > 0.002)
        done[add] = near[add]
        have[add] = 1
    done[have < 0.5] = fill
    return done


Image.fromarray(grown_out(out, 128).round().astype(np.uint8)).save(os.path.join(here, 'tone.jpg'), quality=90, subsampling=0)

# --- How high it stands ---
# The net of fine lines: the walls between cells that are drawn out across the way the skin moves.
at_cell = strewn(0.0011)
stretch = np.array([1.0, 1.35, 1.0])
near = cKDTree(P[at_cell] * stretch)
far, _ = near.query(P * stretch, k=2)
net = np.zeros((N, N))
net[ys, xs] = np.exp(-((far[:, 1] - far[:, 0]) / 0.00012) ** 2)
net *= (0.55 + 0.45 * np.clip(noise(0.004, 31), -1, 1)) * (1 - 0.8 * np.clip(lips, 0, 1))
scan = np.asarray(Image.open(os.path.join(here, 'make', 'pores.png')).convert('L').resize((N, N), 3)).astype(float) / 127 - 1
scan -= gaussian_filter(scan, 7)
middle = ease(0.055, 0.082, Z) * (1 - np.clip(around * 1.3, 0, 1)) * (1 - 0.3 * np.clip(lips, 0, 1))
high = -0.62 * np.clip(pores * 1.3, 0, 1) - 0.16 * net + 0.06 * noise(0.0013, 32) * (1 - lips) + 0.38 * scan * middle
# Lips: folds up and down, closer together in the middle.
folds = np.zeros((N, N))
q = np.c_[P[:, 0] / 0.0005, P[:, 1] / 0.008, P[:, 2] / 0.008]
folds[ys, xs] = map_coordinates(grid, q.T + 20, order=1, mode='grid-wrap')
high += 0.34 * np.clip(lips, 0, 1) * -np.exp(-(folds / 0.3) ** 2)
high -= gaussian_filter(high, 24)
Image.fromarray(np.clip(grown_out((128 + 120 * high)[..., None], 128)[..., 0], 0, 255).round().astype(np.uint8)).save(os.path.join(here, 'relief.jpg'), quality=90)
print('pixels of skin', got.mean(), 'metres to a pixel', np.median(wide[got]))
