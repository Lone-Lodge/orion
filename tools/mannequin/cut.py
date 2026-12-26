"""Cuts the skin along the rims of the panels, lifts the panels and digs the seams."""

from panels import *


def parts(v, B, o, j):
    """0 trunk, 1 arm, 2 leg, 3 head"""
    s = v.copy()
    s[:, 0] = abs(s[:, 0])
    part = np.zeros(len(v), int)
    sh = B["uarm"][0]
    q = loc(s, B["uarm"])
    near = np.hypot(q[:, 0], q[:, 2]) < 0.10
    part[(near & (-q[:, 1] > 0.045) & (-q[:, 1] < B["uarm"][2] + 0.03)) | (s[:, 0] > B["uarm"][0][0] + 0.09)] = 1
    hip = B["thigh"][0]
    part[(s - (hip + np.array([0, -0.02, 0]))) @ nrm(np.array([-0.5, 1, 0])) < 0] = np.where(
        part[(s - (hip + np.array([0, -0.02, 0]))) @ nrm(np.array([-0.5, 1, 0])) < 0] == 1, 1, 2
    )
    p = s - o
    part[(p[:, 1] > -0.03 + (0.045 - p[:, 2]) * 0.5) & (s[:, 0] < 0.11) & (s[:, 1] > sh[1])] = 3
    return part


def cut_at(V, T, A, s, c):
    """cuts all triangles along where s is c; V corners, A what else each has"""
    d = s - c
    d = np.where(abs(d) < 1e-7, 1e-7, d)
    pos = d > 0
    tp = pos[T]
    n = tp.sum(1)
    mix = (n == 1) | (n == 2)
    M = T[mix]
    m = tp[mix]
    one = np.where(m.sum(1) == 1, m.argmax(1), (~m).argmax(1))
    r = np.arange(len(M))
    a, b, c3 = M[r, one], M[r, (one + 1) % 3], M[r, (one + 2) % 3]
    e = np.concatenate([np.sort(np.stack([a, b], 1), 1), np.sort(np.stack([a, c3], 1), 1)])
    u, inv = np.unique(e, axis=0, return_inverse=True)
    inv = inv.ravel()
    t = (d[u[:, 0]] / (d[u[:, 0]] - d[u[:, 1]]))[:, None]
    nV = V[u[:, 0]] * (1 - t) + V[u[:, 1]] * t
    nA = A[u[:, 0]] * (1 - t) + A[u[:, 1]] * t
    k = len(V)
    ab = k + inv[: len(M)]
    ac = k + inv[len(M) :]
    T2 = np.concatenate([T[~mix], np.stack([a, ab, ac], 1), np.stack([ab, b, c3], 1), np.stack([ab, c3, ac], 1)])
    nA[:, 2] = np.where(A[u[:, 0], 0] > A[u[:, 1], 0], A[u[:, 0], 2], A[u[:, 1], 2])
    return np.concatenate([V, nV]), T2, np.concatenate([A, nA])


def normals(V, T):
    c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    n = np.zeros_like(V)
    for i in range(3):
        for k in range(3):
            n[:, k] += np.bincount(T[:, i], c[:, k], len(V))
    return nrm(n)


def slope(V, T, s):
    """how fast s goes along the skin, for each corner"""
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    n = np.cross(b - a, c - a)
    A2 = np.maximum((n * n).sum(1), 1e-18)
    g = (
        np.cross(n, c - b) * s[T[:, 0], None]
        + np.cross(n, a - c) * s[T[:, 1], None]
        + np.cross(n, b - a) * s[T[:, 2], None]
    ) / A2[:, None]
    l = np.linalg.norm(g, axis=1)
    w = np.sqrt(A2)
    o = np.zeros(len(V))
    q = np.zeros(len(V))
    for i in range(3):
        o += np.bincount(T[:, i], l * w, len(V))
        q += np.bincount(T[:, i], w, len(V))
    return o / np.maximum(q, 1e-12)


def dressed(sex, muscle, weight, jaw=1.0, hs=1.0, also=None, ideal=1.0):
    v, t, L, j, raw, g = skin(sex, muscle, weight, ideal=ideal)
    top = raw[np.unique(g["body"])][:, 1].max()
    o = np.array([0, top - 0.217 * hs, 0.052])
    for k in (16, 8):
        v, full = new_head(v, L, t, o, hs, jaw)
        v = smooth(v, L, ((v[:, 1] > o[1] - 0.05) & (abs(v[:, 0]) < 0.11)).astype(float), k)
    B = bones_of(j)
    part = parts(v, B, o, j)
    # What is hard is calm: no muscle shows through it.
    left = v * np.where(v[:, :1] < 0, [-1, 1, 1], 1)
    hand = ss(-0.02, 0.0, -loc(left, B["hand"])[:, 1]) * (part == 1)
    calm = (1 - hand) * ss(0.10, 0.16, v[:, 1]) * (1 - ss(o[1] - 0.09, o[1] - 0.05, v[:, 1]) * (part == 3))
    v = smooth(v, L, calm, 45)
    P = panels(v, part, B, j, o, hs, sex)
    S = np.stack([p[2] for p in P], 1)
    mats = np.array([p[1] for p in P])
    S /= np.clip(np.stack([slope(v, t, S[:, i]) for i in range(S.shape[1])], 1), 0.6, 3)
    lines = [(d / np.clip(slope(v, t, d), 0.6, 3), w) for d, w in seams(v, part, B, j, o, hs)]
    seam = np.full(len(v), 0.05)
    best = S.max(1)
    which = S.argmax(1).astype(float)
    A = np.stack([best, seam, which, part.astype(float)], 1)
    V, T = v, t
    N0 = normals(v, t)
    A = np.concatenate([A, N0], 1)
    A = np.concatenate([A, np.stack([d for d, _ in lines] + [np.where(w, 1.0, 0.0) for _, w in lines], 1)], 1)
    m = len(lines)
    if also is not None:
        more, V = also(v, t, S, [p[0] for p in P], B, j, o, part)
        base = A.shape[1]
        A = np.concatenate([A, more], 1)
    V, T, A = cut_at(V, T, A, A[:, 0], 0.0)
    A[:, 0] = from_rim(V, T, A[:, 0])
    for c in LEVELS:
        V, T, A = cut_at(V, T, A, A[:, 0], c)
    # a line at a time: first where it is, and then its two sides
    for i in range(m):
        c = 7 + i
        V, T, A = cut_at(V, T, A, A[:, c], 0.0)
        far = np.where(A[:, 7 + m + i] > 0.99, abs(A[:, c]), 0.05)
        far = np.maximum(far, np.minimum(0.05, 0.0045 - A[:, 0]))
        A = np.concatenate([A, far[:, None]], 1)
        for e in (0.0006, 0.0014):
            V, T, A = cut_at(V, T, A, A[:, -1], e)
        A[:, 1] = np.minimum(A[:, 1], A[:, -1])
        A = A[:, :-1]
    return V, T, A, mats, P, B, j, o, part


# How high it is, by how far in from the rim: a round list in the groove, a wall, and the panel.
LEVELS = (-0.0056, -0.0044, -0.0030, -0.0016, -0.0005, 0.0007, 0.0022, 0.0060)
EDGE = np.array(
    [
        [-0.0056, 0.0],
        [-0.0044, 0.0015],
        [-0.0030, 0.0021],
        [-0.0016, 0.0015],
        [-0.0005, -0.0004],
        [0.0, 0.0],
        [0.0007, 0.0027],
        [0.0022, 0.0036],
        [0.0060, 0.0038],
    ]
)


def from_rim(V, T, s):
    """metres to the nearest rim, less than 0 outside of the panels"""
    from scipy.spatial import cKDTree

    e = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
    e = e[(abs(s[e]) < 1e-9).all(1)]
    a, b = V[e[:, 0]], V[e[:, 1]]
    at = np.concatenate([a + (b - a) * q for q in np.linspace(0, 1, 9)])
    return np.where(abs(s) < 1e-9, 0, np.sign(s) * cKDTree(at).query(V)[0])


def raised(V, T, A, mats):
    s = A[:, 0]
    kind = mats[np.clip(np.round(A[:, 2]).astype(int), 0, len(mats) - 1)]
    up = np.interp(s, EDGE[:, 0], EDGE[:, 1])
    # Small plates and what is darker lie lower.
    up = np.where((s > 0) & (kind == SECOND), up * 0.72, up)
    up = np.where((s > 0) & (kind == GLASS), up * 0.5, up)
    dig = np.interp(A[:, 1], [0, 0.0006, 0.0014], [0.0012, 0.0011, 0]) * np.clip(s / 0.003, 0, 1)
    return V + nrm(A[:, 4:7]) * (up - dig)[:, None]
