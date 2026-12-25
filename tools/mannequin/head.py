"""The head: a mask with planes and no features, as distances, and the skin drawn out to it."""

import bpy, numpy as np, sys, math
from skin import *
from scipy.spatial import cKDTree


def nrm(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


# --- the head: a mask with planes and no features ---
def ell(p, c, r):
    q = (p - c) / r
    k = np.linalg.norm(q, axis=1)
    g = np.linalg.norm(q / r, axis=1) / np.maximum(k, 1e-6)
    return (k - 1) / np.maximum(g, 1e-6)


def caps(p, a, b, ra, rb):
    a = np.array(a)
    b = np.array(b)
    d = b - a
    t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * d, axis=1) - (ra + (rb - ra) * t)


def smin(a, b, k):
    h = np.maximum(k - abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k / 4


def smax(a, b, k):
    return -smin(-a, -b, k)


FACE = np.array(
    [
        [0, 0.046, 0.034, 0.036],
        [0.012, 0.044, 0.042, 0.044],
        [0.035, 0.036, 0.0525, 0.0525],
        [0.065, 0.029, 0.0605, 0.0615],
        [0.095, 0.020, 0.0655, 0.071],
        [0.125, 0.012, 0.0685, 0.0785],
        [0.155, 0.004, 0.062, 0.078],
        [0.18, -0.004, 0.045, 0.06],
    ]
)


def head_far(p, s=1.0, jaw=1.0):
    p = p / s
    m = p * [1, 1, 1]
    m[:, 0] = abs(m[:, 0])
    y = np.clip(p[:, 1], 0, 0.18)
    r = [np.interp(y, FACE[:, 0], FACE[:, i]) for i in (1, 2, 3)]
    w = r[1] * (1 + (jaw - 1) * (1 - ss(0.03, 0.1, p[:, 1])))
    X = m[:, 0] / w
    Z = (p[:, 2] - r[0]) / r[2]
    k = np.sqrt(X * X + Z * Z) * 0.55 + 0.45 * (X**4 + Z**4) ** 0.25
    face = (k - 1) * np.minimum(w, r[2])
    face = smax(face, -p[:, 1], 0.02)
    face = smax(face, p[:, 1] - 0.150, 0.06)
    d = smin(face, ell(p, np.array([0, 0.132, -0.012]), np.array([0.0715, 0.0855, 0.0925])), 0.03)
    # one ridge from the brow to the chin, and a wide calm hollow on each side of it where eyes would be
    d = smin(d, caps(m, (0, 0.108, 0.081), (0, 0.060, 0.0835), 0.009, 0.0115), 0.04)
    d = smax(d, -ell(m, np.array([0.045, 0.091, 0.118]), np.array([0.034, 0.022, 0.040])), 0.026)
    return d * s


def new_head(v, L, t, o, s, jaw):
    """pushes the skin over the neck out or in to the mask"""
    c = o + np.array([0, 0.095, 0.008]) * s
    d = v - c
    n = nrm(d)
    lo = np.full(len(v), 0.01)
    hi = np.full(len(v), 0.2)
    ids = np.where((v[:, 1] > o[1] - 0.03) & (np.linalg.norm(d, axis=1) < 0.17))[0]
    lo, hi = lo[ids], hi[ids]
    for _ in range(26):
        mid = (lo + hi) / 2
        out = head_far(c + n[ids] * mid[:, None] - o, s, jaw) > 0
        hi = np.where(out, mid, hi)
        lo = np.where(out, lo, mid)
    # under the chin and behind it is the neck: from there on the skin is as it was
    p = v[ids] - o
    line = p[:, 1] - (0.004 + (0.045 - p[:, 2]) * 0.62)  # rises towards the nape
    w = ss(-0.012, 0.012, line)[:, None]
    v = v.copy()
    v[ids] = v[ids] * (1 - w) + (c + n[ids] * hi[:, None]) * w
    full = np.zeros(len(v))
    full[ids] = ss(-0.03, -0.005, line) * 1.0
    return v, full
