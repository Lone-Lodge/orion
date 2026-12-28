import numpy as np
from skimage.measure import marching_cubes
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter

A = lambda *a: np.array(a, float)


def smin(a, b, k):
    h = np.maximum(k - abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k / 4


def smax(a, b, k):
    return -smin(-a, -b, k)


def ball(p, c, r):
    return np.linalg.norm(p - A(*c), axis=-1) - r


def ell(p, c, r):
    q = (p - A(*c)) / A(*r)
    k = np.linalg.norm(q, axis=-1)
    g = np.linalg.norm(q / A(*r), axis=-1) / np.maximum(k, 1e-6)
    return (k - 1) / np.maximum(g, 1e-6)


def cone(p, a, b, ra, rb):
    a, b = A(*a), A(*b)
    d = b - a
    t = np.clip((p - a) @ d / (d @ d), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)


def box(p, c, h, r):
    q = abs(p - A(*c)) - A(*h) + r
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r


def torus(p, c, R, r, sq=1.0, axis=1):
    q = p - A(*c)
    o = [i for i in range(3) if i != axis]
    a = np.hypot(q[..., o[0]], q[..., o[1]] / sq)
    return np.hypot(a - R, q[..., axis]) - r


def cur(ys, vs):
    f = PchipInterpolator(ys, vs)
    return lambda y: f(np.clip(y, ys[0], ys[-1]))


def loft(p, rows, n=2.3, k=0.02, extra=None):
    """rows of y, half width, half depth, middle x, middle z; rounded at the ends"""
    R = np.array([tuple(r) + (0,) * (5 - len(r)) for r in rows], float)
    R = R[np.argsort(R[:, 0])]
    y = p[..., 1]
    w, d, cx, cz = [cur(R[:, 0], R[:, i])(y) for i in (1, 2, 3, 4)]
    x = (p[..., 0] - cx) / w
    z = (p[..., 2] - cz) / d
    q = (abs(x) ** n + abs(z) ** n) ** (1 / n)
    s = np.minimum(w, d)
    if extra is not None:
        q = q / (1 + extra(np.arctan2(x, z), y))
    e = (q - 1) * s
    return smax(smax(e, R[0, 0] - y, k), y - R[-1, 0], k)


def mesh(f, lo, hi, h=0.003, blur=0):
    lo = A(*lo) - 3 * h
    hi = A(*hi) + 3 * h
    n = np.ceil((hi - lo) / h).astype(int) + 1
    ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
    d = np.empty(n, np.float32)
    for i in range(0, n[0], 24):
        g = np.stack(np.meshgrid(ax[0][i : i + 24], ax[1], ax[2], indexing="ij"), -1)
        d[i : i + 24] = f(g)
    if blur:
        d = gaussian_filter(d, blur)
    d[[0, -1]] = 1
    d[:, [0, -1]] = 1
    d[:, :, [0, -1]] = 1
    d = np.clip(d, -0.05, 0.05)
    v, t, nr, _ = marching_cubes(d, 0, spacing=(h,) * 3)
    return v + lo, t[:, ::-1]
