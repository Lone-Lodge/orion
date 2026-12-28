# cage.py : the light mesh, all quads. Rings round every limb, three to five at each joint, a loop along the hip crease
# and one round the armhole. Built for the left half, laid on body.npz, made even, and mirrored.
from form import *
import numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator as PC

q = np.load("body.npz")
BV, BT = q["v"], q["t"]
J = {k[2:]: q[k] for k in q.files if k[:2] == "j_"}
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def normals(v, t):
    c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    n = np.zeros_like(v)
    for i in range(3):
        for k in range(3):
            n[:, k] += np.bincount(t[:, i], c[:, k], len(v))
    return nrm(n)


BN = normals(BV, BT)
K = cKDTree(BV)


def D(p):
    d, i = K.query(p, k=6)
    w = 1 / (d + 1e-4) ** 2
    w /= w.sum(1, keepdims=True)
    return (((p[:, None] - BV[i]) * BN[i]).sum(-1) * w).sum(1)


def lay(p, it=4):
    for _ in range(it):
        d, i = K.query(p, k=8)
        w = 1 / (d + 1e-3) ** 2
        w /= w.sum(1, keepdims=True)
        n = nrm((BN[i] * w[..., None]).sum(1))
        e = (((p[:, None] - BV[i]) * BN[i]).sum(-1) * w).sum(1)
        p = p - n * e[:, None]
    return p


def shoot(c, d, f, far=0.3, n=60):
    """from inside, outwards along d, the first place where f is 0"""
    c = np.broadcast_to(c, d.shape)
    lo = np.zeros(len(d))
    hi = np.full(len(d), far)
    found = np.zeros(len(d), bool)
    last = np.zeros(len(d))
    for s in np.linspace(far / n, far, n):
        out = (f(c + d * s) > 0) & ~found
        hi[out] = s
        lo[out] = last[out]
        found |= out
        last = np.where(found, last, s)
    for _ in range(18):
        m = (lo + hi) / 2
        o = f(c + d * m[:, None]) > 0
        hi = np.where(o, m, hi)
        lo = np.where(o, lo, m)
    return c + d * hi[:, None]


def shoe_whole(p):
    a = (p - FC) @ yaw
    return smin(shoe(p), cone(a, (0, 0.105, 0.018), (0, 0.034, 0.095), 0.036, 0.0335), 0.03)


V = []
Q = []
PIN = []
TAG = []


def add(p, pin=0, tag=""):
    k = len(V)
    V.extend(np.asarray(p, float))
    PIN.extend([pin] * len(p))
    TAG.extend([tag] * len(p))
    return np.arange(k, k + len(p))


def band(a, b, closed=True):
    n = len(a)
    for i in range(n if closed else n - 1):
        Q.append((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))


def grid(top, right, bottom, left, f, pin=1, tag=""):
    """fills a loop of four sides, each from its first corner to its last: top and bottom go the same way, left and right too"""
    n, m = len(top) - 1, len(left) - 1
    G = np.zeros((m + 1, n + 1), int)
    G[0] = top
    G[m] = bottom
    G[:, 0] = left
    G[:, n] = right
    P = np.array(V)
    for r in range(1, m):
        for c in range(1, n):
            u, w = c / n, r / m
            p = (
                (1 - w) * P[top[c]]
                + w * P[bottom[c]]
                + (1 - u) * P[left[r]]
                + u * P[right[r]]
                - (
                    (1 - u) * (1 - w) * P[top[0]]
                    + u * (1 - w) * P[top[n]]
                    + (1 - u) * w * P[bottom[0]]
                    + u * w * P[bottom[n]]
                )
            )
            G[r, c] = add(f(p[None]), pin, tag)[0]
    for r in range(m):
        for c in range(n):
            Q.append((G[r, c], G[r, c + 1], G[r + 1, c + 1], G[r + 1, c]))
    return G


S = 17
# --- hip band: its upper and lower rim, over how far round one is (0 ahead, 8 at the side, 16 behind)
hx = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8.0])
UY = np.array([0.872, 0.893, 0.930, 0.963, 0.990, 1.008, 1.020, 1.028, 1.031])
UX = np.array([0.0, 0.030, 0.061, 0.088, 0.110, 0.128, 0.142, 0.150, 0.153])
LY = np.array([0.858, 0.866, 0.893, 0.925, 0.952, 0.974, 0.988, 0.997, 1.000])
LX = np.array([0.0, 0.036, 0.069, 0.098, 0.121, 0.139, 0.152, 0.160, 0.163])


def rim(X, Y, front):
    out = []
    for i in range(S):
        k = i if i <= 8 else 16 - i
        s = 1 if i < 8 else -1 if i > 8 else 0
        zf = (
            np.interp(k, [0, 2, 4, 6, 7, 8], [0.12, 0.115, 0.10, 0.075, 0.045, 0.012])
            if s >= 0
            else -np.interp(k, [0, 2, 4, 6, 7, 8], [0.05, 0.065, 0.06, 0.045, 0.02, -0.012])
        )
        out.append((X[k], Y[k], zf))
    return lay(np.array(out), 8)


r0 = rim(UX, UY, 1)
r0[[0, 16], 0] = 0
rows = [add(r0, 1, "hip")]
# --- the armhole: 20 places on it
xs = PC([1.27, 1.30, 1.33, 1.37, 1.42, 1.455, 1.50], [0.158, 0.163, 0.169, 0.173, 0.161, 0.144, 0.115])
C = np.array([0, 1.380, -0.002])


def hole_f(p):
    z = p.copy()
    z[:, 0] = xs(np.clip(p[:, 1], 1.27, 1.5))
    return D(z)


th = np.arange(20) * 2 * np.pi / 20
hp = shoot(C + [0.16, 0, 0], np.stack([0 * th, np.cos(th), np.sin(th)], 1), hole_f, 0.14)
hp[:, 0] = xs(np.clip(hp[:, 1], 1.27, 1.5))
hp = lay(hp, 3)
# th 0 is up, 90 ahead, 180 down.  In the trunk: columns 6 to 10, rows b to b+6
b = 9
HI = {}
for c in range(5):
    HI[(b + 6, 6 + c)] = (2 - c) % 20
    HI[(b, 6 + c)] = (8 + c) % 20
for r in range(1, 6):
    HI[(b + r, 6)] = 8 - r
    HI[(b + r, 10)] = (12 + r) % 20
hv = add(hp, 1, "armhole")
# --- the trunk between: heights ahead, at the side and behind for each row
FM = [
    0.872,
    0.912,
    0.955,
    1.000,
    1.046,
    1.092,
    1.140,
    1.187,
    1.224,
    1.258,
    1.290,
    1.322,
    1.354,
    1.385,
    1.412,
    1.434,
    1.456,
    1.474,
    1.490,
]
SM = [1.031, 1.046, 1.062, 1.080, 1.103, 1.131, 1.164, 1.200, 1.238, 1.29, 0, 0, 0, 0, 0, 1.462, 1.471, 1.482, 1.497]
BM = [
    0.872,
    0.915,
    0.958,
    1.000,
    1.044,
    1.090,
    1.138,
    1.186,
    1.228,
    1.266,
    1.300,
    1.334,
    1.368,
    1.400,
    1.430,
    1.458,
    1.482,
    1.506,
    1.530,
]
SX = [0] * 15 + [0.143, 0.115, 0.088, 0.068]
ZC = 0.02


def trunk_f(p):
    return D(p)


for r in range(1, 19):
    o = np.zeros(S, int)
    need = []
    for i in range(S):
        if (r, i) in HI:
            o[i] = hv[HI[(r, i)]]
            continue
        if b < r < b + 6 and 6 < i < 10:
            o[i] = -1
            continue
        need.append(i)
    P = []
    for i in need:
        w = np.interp(i, [0, 4, 8], [0, 0.42, 1]) ** 1.3 if i <= 8 else np.interp(i, [8, 12, 16], [1, 0.42, 0]) ** 1.3
        if b <= r <= b + 6:
            e = hp[HI[(r, 6 if i < 8 else 10)]]
            m = FM[r] if i < 8 else BM[r]
            k = i / 6 if i < 8 else (16 - i) / 6
            y = m + (e[1] - m) * k**1.7
            a = k * np.arctan2(e[0], abs(e[2] - ZC))
            a = a if i < 8 else np.pi - a
        else:
            y = (FM[r] if i <= 8 else BM[r]) * (1 - w) + SM[r] * w
            a = i * np.pi / 16
            if r > b + 6:
                a = i * np.pi / 16
            elif r < b:  # as they stand on the rim of the hips, and little by little even
                pass
        P.append((a, y))
    P = np.array(P)
    yc = P[:, 1]
    zc = np.interp(yc, [0.86, 1.0, 1.1, 1.3, 1.42, 1.5], [0.030, 0.035, 0.045, 0.030, 0.010, 0.008])
    d = np.stack([np.sin(P[:, 0]), 0 * yc, np.cos(P[:, 0])], 1)
    c = np.stack([0 * yc, yc, zc], 1)
    flat = lambda p: np.maximum(D(p), (p[:, 0] - xs(np.clip(p[:, 1], 1.27, 1.5))) if b - 2 <= r <= b + 6 else -1.0)
    p = shoot(c, d, flat, 0.24)
    p[[i in (0, 16) for i in need], 0] = 0
    o[need] = add(p, 0, "trunk")
    rows.append(o)
for r in range(18):
    a, c = rows[r], rows[r + 1]
    for i in range(16):
        if b <= r < b + 6 and 6 <= i < 10:
            continue
        Q.append((a[i], a[i + 1], c[i + 1], c[i]))
# --- neck, the crease under the jaw, the rim of the jaw, the head
A17 = np.arange(S) * np.pi / 16


def jawplane(x, z):
    return 1.530 + 0.571 * (0.083 - z)


def ringin(f, cz, lift):
    d = np.stack([np.sin(A17), 0 * A17, np.cos(A17)], 1)
    lo = np.zeros(S)
    hi = np.full(S, 0.16)
    for _ in range(24):
        m = (lo + hi) / 2
        p = np.array([0, 0, cz]) + d * m[:, None]
        p[:, 1] = jawplane(0, p[:, 2]) + lift
        o = f(p) > 0
        hi = np.where(o, m, hi)
        lo = np.where(o, lo, m)
    p = np.array([0, 0, cz]) + d * hi[:, None]
    p[:, 1] = jawplane(0, p[:, 2]) + lift
    return p


nk = lambda p: neckd(p)
crease = ringin(nk, 0.012, 0.004)
rimj = ringin(lambda p: headd(p + [0, 0.012, 0]), 0.030, -0.0005)
n19 = (
    lay(
        np.stack(
            [
                0.056 * np.sin(A17),
                np.interp(np.cos(A17), [-1, 0, 1], [1.562, 1.520, 1.503]),
                0.012 + np.where(np.cos(A17) > 0, 0.052, 0.048) * np.cos(A17),
            ],
            1,
        ),
        4,
    )
    * 0
    + 0
)
base = np.array(V)[rows[18]]
mid = [base * (1 - w) + crease * w for w in (0.36, 0.70)]
for m in mid:
    c = np.stack([0 * A17, m[:, 1], np.interp(m[:, 1], [1.45, 1.62], [-0.002, 0.018])], 1)
    d = m - c
    m_ = c + nrm(d) * np.maximum(np.linalg.norm(d, axis=1), 0.0)[:, None]
    w = 0.6
    fit = m_ - 0
    e = neckd(m_)
    m_ = m_ - nrm(d) * (e * np.clip((m[:, 1] - 1.50) / 0.03, 0, 1))[:, None]
    m_[[0, 16], 0] = 0
    rows.append(add(m_, 1, "neck"))
crease[[0, 16], 0] = 0
rimj[[0, 16], 0] = 0
rows.append(add(crease, 1, "crease"))
rows.append(add(rimj, 1, "jaw"))
c0 = np.array([0, 1.655, 0.044])
rd = nrm(rimj - c0)
up = np.array([0, 1.0, 0])
el0 = np.arcsin(rd[:, 1])
az = np.arctan2(rd[:, 0], rd[:, 2])
az[[0, 16]] = 0, np.pi
for w in (0.075, 0.18, 0.30, 0.42, 0.54, 0.66, 0.78):
    el = el0 + (np.radians(74) - el0) * w
    a = az * (1 - w) + A17 * w
    d = np.stack([np.cos(el) * np.sin(a), np.sin(el), np.cos(el) * np.cos(a)], 1)
    p = shoot(c0, d, headd, 0.2)
    p[[0, 16], 0] = 0
    rows.append(add(p, 1, "head"))
for r in range(18, len(rows) - 1):
    for i in range(16):
        Q.append((rows[r][i], rows[r][i + 1], rows[r + 1][i + 1], rows[r + 1][i]))
T = rows[-1]  # half of a ring of 32: corners at 4 and 12, the middle line x=0 from 0 to 16
f = lambda p: shoot(c0, nrm(p - c0), headd, 0.2)
P = np.array(V)
midl = []
for k in range(1, 8):
    p = P[T[0]] * (1 - k / 8) + P[T[16]] * k / 8
    p = f((p + [0, 0.03, 0])[None])
    p[:, 0] = 0
    midl.append(add(p, 1, "head")[0])
grid(T[4:13], T[12:17], np.array([T[0], *midl, T[16]]), T[4::-1], lambda p: f(p + [0, 0.02, 0]), 1, "head")
# --- arm: rings from the armhole out along the arm
SH, EL, WR = J["shoulder"], J["elbow"], J["wrist"]
Lu, Lf = np.linalg.norm(EL - SH), np.linalg.norm(WR - EL)
du, df = nrm(EL - SH), nrm(WR - EL)
hdn = nrm(np.array([-0.05, -0.985, 0.10]))


def frame_(d, z=np.array([0, 0, 1.0])):
    zz = nrm(z - d * (z @ d))
    return np.stack([np.cross(-d, zz), -d, zz], 1)  # out, up, ahead


def ring(c, d, f, far=0.09, n=20, rot=0.0, z=np.array([0, 0, 1.0])):
    F = frame_(d, z)
    t = np.arange(n) * 2 * np.pi / n + rot
    w = np.cos(t)[:, None] * F[:, 0] + np.sin(t)[:, None] * F[:, 2]
    return shoot(c, w, f, far)


arm = [hv]
n0 = nrm(np.array([0.97, -0.12, 0]))
# round the shoulder the planes turn from the armhole to straight across the arm
hc = hp.mean(0)
_w = np.array([0, 0.18, 0.36, 0.56, 0.76, 0.92])
_c = np.array(
    [hc, hc + [0.013, -0.002, 0], hc + [0.024, -0.012, 0], hc + [0.034, -0.030, 0], SH + du * 0.060, SH + du * 0.092]
)
for w in (0.12, 0.24, 0.36, 0.48, 0.60, 0.71, 0.82, 0.92):
    cc = np.array([np.interp(w, _w, _c[:, k]) for k in range(3)])
    d = nrm(n0 * (1 - w) + du * w)
    arm.append(add(ring(cc, d, D, 0.12), 0, "arm"))
for t in (0.125, 0.158, 0.190, 0.214):
    arm.append(add(ring(SH + du * t, du, D), 0, "arm"))
bend = nrm(du + df)
for e in (-0.030, -0.015, 0.0, 0.015, 0.030):
    d = nrm(du * (0.5 - e / 0.06) + df * (0.5 + e / 0.06))
    arm.append(add(ring(EL + (du if e < 0 else df) * abs(e) * np.sign(e), d, D), 1, "elbow"))
for t in (0.056, 0.088, 0.122, 0.156, 0.190, 0.218):
    arm.append(add(ring(EL + df * t, nrm(df * (1 - max(0, t - 0.15) * 3) + hdn * max(0, t - 0.15) * 3), D), 0, "fore"))
# --- the hand, drawn by its own measures: a along the fingers, b to the thumb, c out from the palm
H = frame_(hdn)
at = lambda a, b_, c: WR + hdn * a + H[:, 2] * b_ + H[:, 0] * c


def palm(a, hb, hc_, b0=0.0, c0_=0.0, p=2.6):
    # the corners of a flat box, rounded: 8 on the back, 2 on each edge
    k = np.array([(4 - i, 1.0) for i in range(4, 9)])
    idx = []
    for i in range(20):
        j_ = (i + 4) % 20
        if j_ <= 8:
            u, w = (j_ - 4) / 4, 1.0
        elif j_ <= 10:
            u, w = 1.0, 1 - (j_ - 8)
        elif j_ <= 18:
            u, w = 1 - (j_ - 10) / 4, -1.0
        else:
            u, w = -1.0, -1 + (j_ - 18)
        t = (1 - (abs(u) ** p)) ** (1 / p) if abs(u) < 1 else 0
        cc = w * max(t, 0.55)
        bb = u * (1 if w == 0 else 0.94)
        idx.append(at(a, b0 + bb * hb, c0_ + cc * hc_))
    return np.array(idx)


wr_ = [add(ring(WR + hdn * (-0.013), hdn, D), 1, "wrist"), None]
w0 = np.array(V)[wr_[0]]


def mixr(a, hb, hc_, w, **k):
    p = palm(a, hb, hc_, **k)
    t = np.arange(20) * 2 * np.pi / 20
    e = (
        at(a, k.get("b0", 0), k.get("c0_", 0))
        + np.cos(t)[:, None] * H[:, 0] * hc_ * 1.02
        + np.sin(t)[:, None] * H[:, 2] * hb
    )
    return e * (1 - w) + p * w


wrist2 = add(mixr(0.009, 0.0285, 0.0225, 0.0), 1, "wrist")
h1 = add(mixr(0.022, 0.0330, 0.0215, 0.35), 1, "palm")
h2 = add(mixr(0.036, 0.0385, 0.0200, 0.7, b0=0.001), 1, "palm")
h3 = add(mixr(0.050, 0.0425, 0.0185, 1.0, b0=0.001), 1, "palm")
h4 = add(mixr(0.067, 0.0445, 0.0165, 1.0, b0=0.000), 1, "palm")
h5 = add(mixr(0.083, 0.0440, 0.0140, 1.0, b0=-0.001, c0_=-0.001), 1, "palm")
arm += [wr_[0], wrist2, h1, h2, h3, h4, h5]
i_th = len(arm) - 5  # the thumb leaves between h1, h2 and h3
for r in range(len(arm) - 1):
    for i in range(20):
        if arm[r] is h1 and i in (4, 5):
            continue
        if arm[r] is h2 and i in (4, 5):
            continue
        Q.append((arm[r][i], arm[r][(i + 1) % 20], arm[r + 1][(i + 1) % 20], arm[r + 1][i]))


def finger(loop, joints, rad, first, tag):
    """a tube of eight along the joints. `loop` begins at the back of the finger and goes towards the thumb side"""
    J_ = [np.array(p) for p in joints]
    prev = loop
    P0 = np.array(V)[loop]
    fr = [None, 1.0]

    # which way is the back: from the middle to the first corner of the loop
    def put(c, d, r, w=1.0):
        if fr[0] is None:
            x0 = nrm(P0[0] - P0.mean(0))
            y0 = P0[2] - P0.mean(0)
            fr[0] = x0
            fr[1] = 1.0 if np.cross(x0 - d * (x0 @ d), y0) @ d > 0 else -1.0
        # each ring takes over the way of the one before, so the finger is never wrung inside out
        b0 = nrm(fr[0] - d * (fr[0] @ d))
        fr[0] = b0
        s0 = np.cross(d, b0) * fr[1]
        t = np.arange(8) * np.pi / 4
        return c + (np.cos(t)[:, None] * b0 + np.sin(t)[:, None] * s0) * r

    st = []
    for k in range(3):
        a, b_ = J_[k], J_[k + 1]
        d = nrm(b_ - a)
        L = np.linalg.norm(b_ - a)
        ra, rb = rad[k], rad[k + 1]
        dp = nrm(d + nrm(J_[k] - J_[k - 1])) if k else d
        if k:
            st += [
                (a - nrm(J_[k] - J_[k - 1]) * 0.0042, nrm(J_[k] - J_[k - 1]), ra),
                (a, dp, ra * 1.0),
                (a + d * 0.0042, d, ra),
            ]
        else:
            st += [(a + d * first, d, ra), (a + d * (first + 0.0055), d, ra)]
        st += (
            [(a + d * L * 0.52, d, (ra + rb) / 2)]
            if k < 2
            else [(a + d * L * 0.50, d, ra * 0.98), (a + d * L * 0.80, d, ra * 0.86), (a + d * L * 0.955, d, ra * 0.56)]
        )
    for c, d, r in st:
        n_ = add(put(c, d, r), 1, tag)
        band(prev, n_)
        prev = n_
    e = prev
    tip = add([J_[3] + 0 * d], 1, tag)[0]  # four quads close it
    for i in range(0, 8, 2):
        Q.append((e[(i - 1) % 8], e[i], e[(i + 1) % 8], tip))


h5P = np.array(V)[h5]
midk = [h5[5]]
for k in range(1, 8):
    u = 1 - k / 4
    midk.append(add([at(0.0865, -0.001 + u * 0.0440, -0.001)], 1, "web")[0])
midk.append(h5[15])
out_ = [h5[(4 - i) % 20] for i in range(9)]
inn = [h5[6 + i] for i in range(9)]


def bent(a0, b0, c0, ln, ang, splay):
    p = [at(a0, b0, c0)]
    q_ = 0.0
    for l, a in zip(ln, ang):
        q_ = np.radians(a)
        d = hdn * np.cos(q_) - H[:, 0] * np.sin(q_)
        d = nrm(d + H[:, 2] * splay)
        p.append(p[-1] + d * l)
    return p


FG = [
    (0.033, (0.038, 0.025, 0.0215), (8, 30, 48), 0.05, 0.0103),
    (0.011, (0.043, 0.028, 0.0225), (9, 33, 52), 0.0, 0.0106),
    (-0.0115, (0.040, 0.026, 0.0215), (10, 36, 56), -0.04, 0.0102),
    (-0.0335, (0.031, 0.021, 0.0190), (12, 38, 60), -0.09, 0.0092),
]
for f_, (b0, ln, ang, sp, r) in enumerate(FG):
    o0, o1, o2 = out_[2 * f_], out_[2 * f_ + 1], out_[2 * f_ + 2]
    m0, m2 = midk[2 * f_], midk[2 * f_ + 2]
    i0, i1, i2 = inn[2 * f_], inn[2 * f_ + 1], inn[2 * f_ + 2]
    finger(
        [o1, o0, m0, i0, i1, i2, m2, o2],
        bent(0.083 - 0.004 * (f_ == 3) - 0.002 * (f_ == 0), b0, -0.001, ln, ang, sp),
        (r, r * 0.97, r * 0.92, r * 0.8),
        0.006,
        f"finger{f_ + 1}",
    )
th_loop = [h1[5], h1[4], h2[4], h3[4], h3[5], h3[6], h2[6], h1[6]]
t0 = at(0.034, 0.034, -0.004)
d1 = nrm(hdn * 0.66 + H[:, 2] * 0.62 - H[:, 0] * 0.42)
d2 = nrm(hdn * 0.90 + H[:, 2] * 0.26 - H[:, 0] * 0.36)
d3 = nrm(hdn * 0.95 - H[:, 2] * 0.02 - H[:, 0] * 0.32)
finger(
    th_loop,
    [t0, t0 + d1 * 0.036, t0 + d1 * 0.036 + d2 * 0.030, t0 + d1 * 0.036 + d2 * 0.030 + d3 * 0.026],
    (0.0150, 0.0118, 0.0110, 0.009),
    0.010,
    "thumb",
)
# --- leg: first the lower rim of the hip band, with three places between the legs
l0 = rim(LX, LY, 1)
l0[[0, 16], 0] = 0
bridge = []


def under(z):
    return np.array([0, 0.846 + 0.18 * (z - 0.02) ** 2 / 0.05, z])


lm = (r0 + l0) / 2
lm = lay(lm, 4)
lm[[0, 16], 0] = 0
# the band is as wide as nothing between the legs: both rims meet there
half = add(lm, 1, "hipband")
low = add(l0, 1, "hiplow")
band(rows[0][::-1], half[::-1], False)
band(half[::-1], low[::-1], False)
br = add([under(z) for z in (0.076, 0.030, -0.018)], 1, "under")
leg = [np.concatenate([low, br[::-1]])]  # 0 ahead .. 8 side .. 16 behind, 17 18 19 between the legs
HIPc = np.array([0.098, 0.905, 0.030])
KN = np.array([0.1235, 0.553, 0.030])
AN = np.array([0.1535, 0.118, 0.008])
A20 = np.concatenate([np.linspace(-28, 208, 17), [241, 270, 299]])


def leg_c(y):
    t = np.clip((y - 0.118) / (0.85 - 0.118), 0, 1)
    return np.stack(
        [
            PC([0.118, 0.25, 0.45, 0.553, 0.70, 0.85], [0.1545, 0.152, 0.1365, 0.1235, 0.1085, 0.096])(
                np.clip(y, 0.118, 0.85)
            ),
            y,
            PC([0.118, 0.25, 0.45, 0.553, 0.70, 0.85], [0.010, 0.012, 0.010, 0.030, 0.048, 0.045])(
                np.clip(y, 0.118, 0.85)
            ),
        ],
        -1,
    )


def legring(y, slant=0.0, pin=0, tag="leg"):
    a = np.radians(A20)
    c = leg_c(np.array(y))
    a0 = np.concatenate([np.linspace(0, np.pi, 17), np.pi + np.array([1, 2, 3]) * np.pi / 4])
    # evenly round, 0 ahead and a little inwards
    a = np.linspace(0, 2 * np.pi, 21)[:20] * 1.0
    a = np.interp(np.arange(20), [0, 8, 16, 20], [-0.62, np.pi / 2, np.pi + 0.62, 2 * np.pi - 0.62])
    d = np.stack([np.sin(a), slant * np.sin(a) * 1.0, np.cos(a)], 1)
    return add(shoot(c, nrm(d), lambda p: np.maximum(D(p), 0.004 - p[:, 0]), 0.16), pin, tag)


for y, s in ((0.838, 0.95), (0.806, 0.62), (0.768, 0.34), (0.728, 0.14), (0.688, 0), (0.650, 0), (0.616, 0)):
    leg.append(legring(y, s))
for y in (0.592, 0.572, 0.553, 0.533, 0.512):
    leg.append(legring(y, 0, 1, "knee"))
for y in (0.482, 0.446, 0.406, 0.362, 0.314, 0.262, 0.212, 0.170, 0.142):
    leg.append(legring(y))


# ankle and shoe_whole: 2 to 8 turned to the toes
def ankle(y, f=shoe_whole, cz=0.0, tilt=0.0):
    a = np.arange(20) * 2 * np.pi / 20
    idx = np.arange(20)
    return a


for r in range(len(leg) - 1):
    band(leg[r], leg[r + 1])
Ap = []
aa = np.interp(np.arange(20), [0, 8, 16, 20], [-0.62, np.pi / 2, np.pi + 0.62, 2 * np.pi - 0.62])


def srow(y, cz, k):
    d = np.stack([np.sin(aa), 0 * aa, np.cos(aa)], 1) @ yaw.T
    c = FC + yaw @ np.array([0, y, cz])
    return shoot(c, d, shoe_whole, 0.2)


top = add(
    shoot(
        leg_c(np.array(0.118))[None][0],
        np.stack([np.sin(aa), 0.0 * aa, np.cos(aa)], 1),
        lambda p: np.minimum(D(p), shoe_whole(p)),
        0.1,
    ),
    1,
    "ankle",
)
band(leg[-1], top)
F0 = [top]
np.savez("cage_part.npz", V=np.array(V))
# columns 17..4 round the front are the ones that open for the toes: seven of them, middle at 0.. (ahead is between 1 and 2)
fr0 = 17 - 0  # ahead is where aa is 0
ahead = int(np.argmin(abs(aa)))
cols = [(ahead - 3 + i) % 20 for i in range(7)]
rest = [(cols[-1] + i) % 20 for i in range(1, 14)]
ys = [0.093, 0.068, 0.040, 0.008]
for k, y in enumerate(ys):
    o = np.full(20, -1)
    d = np.stack([np.sin(aa), 0 * aa, np.cos(aa)], 1) @ yaw.T
    side = [cols[0], cols[-1]]
    use = rest + side
    p = shoot(FC + yaw @ np.array([0, y, -0.004]), d, shoe_whole, 0.2)
    # the sides of the opening stand under each other a bit ahead of the ankle
    o[rest] = add(p[rest], 1, "shoe")
    for s_, sd in ((cols[0], -1), (cols[-1], 1)):
        c = FC + yaw @ np.array([0, y, 0.040 + 0.006 * k])
        o[s_] = add(shoot(c, (yaw @ np.array([sd * 1.0, 0, 0]))[None], shoe_whole, 0.1), 1, "shoe")[0]
    F0.append(o)
# which side is which: aa grows from the inside over ahead to the outside
P = np.array(V)
bot = F0[-1]
for i, c_ in enumerate(cols[1:-1]):
    u = (i + 1) / 6
    p = P[bot[cols[0]]] * (1 - u) + P[bot[cols[-1]]] * u
    p[1] = 0.0025
    bot[c_] = add(p[None], 1, "sole")[0]
P = np.array(V)
for c_ in range(20):
    V[bot[c_]][1] = 0.0025 if c_ in cols else V[bot[c_]][1]
for r in range(4):
    for i in range(20):
        i2 = (i + 1) % 20
        if i in cols[:-1]:
            continue
        Q.append((F0[r][i], F0[r][i2], F0[r + 1][i2], F0[r + 1][i]))
loop = (
    [top[c_] for c_ in cols]
    + [F0[r][cols[-1]] for r in (1, 2, 3)]
    + [bot[c_] for c_ in cols[::-1]]
    + [F0[r][cols[0]] for r in (3, 2, 1)]
)
prev = np.array(loop)
LP = (np.array(V)[prev] - FC) @ yaw
LOOPS = []
stations = [0.066, 0.092, 0.118, 0.142, 0.163, 0.180]
ang = np.concatenate([np.linspace(158, 22, 7), [2, -14, -28], np.linspace(-40, -140, 7), [-152, -166, 178]])
ang = np.radians(ang)
for k, z in enumerate(stations):
    w = min(1, (k + 1) / 3)
    c = np.array([0.004, 0.030, z])
    # the first of the loop is on the inside, which is where x is less
    d = np.stack([np.cos(ang), np.sin(ang), 0 * ang], 1)
    tilt = np.array([0, 0, -0.55 * (1 - w)])
    d = nrm(d + np.maximum(np.sin(ang), 0)[:, None] * tilt)
    p = shoot(FC + yaw @ c, d @ yaw.T, shoe_whole, 0.12)
    p[10:17, 1] = 0.0025
    n_ = add(p, 1, "shoe")
    band(prev, n_)
    prev = n_
    LOOPS.append(n_)
cc = FC + yaw @ np.array([0.004, 0.024, 0.13])
grid(
    prev[0:7],
    prev[6:11],
    prev[16:9:-1],
    np.array([prev[0], prev[19], prev[18], prev[17], prev[16]]),
    lambda p: shoot(cc, nrm(p - cc), shoe_whole, 0.12),
    1,
    "toe",
)
B_ = [bot[c_] for c_ in cols]
o_ = [bot[c_] for c_ in rest]  # 7 ahead, 13 round the heel
grid(
    np.array(B_),
    np.array([B_[-1], *o_[0:4]]),
    np.array(o_[3:10][::-1]),
    np.array([B_[0], *o_[::-1][0:4]]),
    lambda p: p * [1, 0, 1] + [0, 0.0025, 0],
    1,
    "sole",
)
for v_ in o_:
    V[v_][1] = 0.0045
V = np.array(V)
Q = np.array(Q)
PIN = np.array(PIN)
TAG = np.array(TAG)
V[abs(V[:, 0]) < 1e-4, 0] = 0
print("half: corners", len(V), "quads", len(Q))
# --- all faces the same way out
from collections import defaultdict, deque


def outward(Q):
    by = defaultdict(list)
    for f_, q_ in enumerate(Q):
        for a in range(4):
            by[tuple(sorted((q_[a], q_[(a + 1) % 4])))].append((f_, q_[a] < q_[(a + 1) % 4]))
    seen = np.zeros(len(Q), int)
    seen[0] = 1
    dq = deque([0])
    while dq:
        f_ = dq.popleft()
        for a in range(4):
            e_ = tuple(sorted((Q[f_][a], Q[f_][(a + 1) % 4])))
            me = [w for g_, w in by[e_] if g_ == f_][0]
            for g_, w in by[e_]:
                if g_ != f_ and not seen[g_]:
                    seen[g_] = seen[f_] * (-1 if w == me else 1)
                    dq.append(g_)
    Q = np.array([q_ if s_ > 0 else q_[::-1] for q_, s_ in zip(Q, seen)])
    print("one piece", (seen != 0).all())
    return Q


Q = outward(Q)
P = V[Q]
vol = (
    np.einsum("ij,ij->i", P[:, 0], np.cross(P[:, 1], P[:, 2]))
    + np.einsum("ij,ij->i", P[:, 0], np.cross(P[:, 2], P[:, 3]))
).sum()
if vol < 0:
    Q = Q[:, ::-1]
# --- make it even: each free corner to the middle of its neighbours, and back on the body
import scipy.sparse as sp


def edges(Q):
    return np.unique(np.sort(np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1), axis=0)


E = edges(Q)
n = len(V)
A = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n)).tocsr()
deg = np.asarray(A.sum(1)).ravel()
free = (PIN == 0) & (deg > 0)
mid_ = free & (V[:, 0] == 0) & np.isin(TAG, ["trunk"])
soft = np.isin(TAG, ["shoe", "ankle"]) & (V[:, 1] > 0.03) & (V[:, 2] < 0.17)  # the shoe_whole is laid on its own shape


def layf(p, f, it=1):
    for _ in range(it):
        d0 = f(p)
        gr = np.stack([f(p + np.eye(3)[i] * 1e-4) - d0 for i in range(3)], 1) / 1e-4
        p = p - gr * d0[:, None]
    return p


ids_ = lambda *a: np.array([x for y in a for x in y])
near = np.zeros(n, bool)
near[
    ids_(
        [h1[i] for i in (3, 4, 5, 6, 7)],
        [h2[i] for i in (2, 3, 4, 6, 7, 8)],
        [h3[i] for i in (3, 4, 5, 6, 7)],
        [h1[i] for i in (2, 8)],
        [h3[i] for i in (2, 8)],
    )
] = True


def even(V, w, on, back, it):
    for _ in range(it):
        m = (A @ V) / np.maximum(deg, 1)[:, None]
        W = V + w * (m - V)
        W[on] = back(W[on])
        V = np.where(on[:, None], W, V)
    return V


def bk(p):
    z = np.flatnonzero(mid_[free])
    p[z, 0] = 0
    p = lay(p, 1)
    p[z, 0] = 0
    return p


V = even(V, 0.5, free, bk, 260)
V = even(V, 0.5, soft, lambda p: layf(p, shoe_whole), 60)
V = even(V, 0.4, near, lambda p: p, 3)
_t = (TAG == "toe") & (V[:, 1] < 0.0145)
V[_t, 1] = 0.0025
_t = (TAG == "toe") & (V[:, 1] > 0.02) & (V[:, 1] < 0.030)
V[_t, 1] -= 0.0085
for _k, _L in enumerate(LOOPS):  # the edge of the sole goes over from corner 10 and 16 to 9 and 17 before the toe
    _w = min(1, max(0, (_k - 1) / 3))
    _m = V[_L[13]].copy()
    for _a, _b in ((9, 10), (17, 16)):
        V[_L[_a]][1] = V[_L[_a]][1] * (1 - _w) + 0.0025 * _w
        V[_L[_b]] += (_m - V[_L[_b]]) * 0.16 * _w
# where the picture is cut open
ln = lambda a: [(a[i], a[i + 1]) for i in range(len(a) - 1)]
ringed = lambda a: ln(list(a) + [a[0]])
CUT = (
    ringed(hv) + ringed(leg[0]) + ringed(top) + ringed(wrist2) + [(rows[21][i], rows[21][i + 1]) for i in range(16)]
    if len(rows) > 21
    else []
)
NR = [k for k, rw in enumerate(rows) if TAG[rw[0]] == "jaw"][0]
CUT = ringed(hv) + ringed(leg[0]) + ringed(top) + ringed(wrist2) + ln(rows[NR])
CUT += (
    ln([rows[k][8] for k in range(0, b + 1)] + [])
    + [(rows[0][8], half[8]), (half[8], low[8])]
    + ln([rows[k][8] for k in range(b + 6, NR + 1)])
)
CUT += ln([rows[k][16] for k in range(NR, len(rows))])
CUT += ln([a[10] for a in arm[: [i for i, a in enumerate(arm) if a is wrist2][0] + 1]])
CUT += ln([a[18] for a in leg] + [top[18]])
k0 = [i for i, a in enumerate(arm) if a is wrist2][0]
CUT += ln([a[15] for a in arm[k0:]]) + [(wrist2[5], h1[5]), (h3[5], h4[5]), (h4[5], h5[5])]
for f_ in range(4):
    CUT += ringed(
        [
            out_[2 * f_ + 1],
            out_[2 * f_],
            midk[2 * f_],
            inn[2 * f_],
            inn[2 * f_ + 1],
            inn[2 * f_ + 2],
            midk[2 * f_ + 2],
            out_[2 * f_ + 2],
        ]
    )
CUT += ringed(th_loop)
for f_ in ("finger1", "finger2", "finger3", "finger4", "thumb"):
    fv = np.flatnonzero(TAG == f_)
    tip = fv[-1]
    rg = fv[:-1].reshape(-1, 8)
    base = [inn[2 * int(f_[-1]) - 1]] if f_ != "thumb" else [th_loop[4]]
    CUT += ln(base + [a[4] for a in rg]) + [(rg[-1][4], rg[-1][3]), (rg[-1][3], tip)]
heel = o_[6]
CUT += ln([top[rest[6]]] + [F0[r][rest[6]] for r in (1, 2, 3, 4)])
SV = [[x for x in LS] for LS in LOOPS]
CUT += ln([bot[c_] for c_ in rest])
CUT += [(bot[cols[-1]], bot[rest[0]]), (bot[rest[-1]], bot[cols[0]])]
CUT += (
    ln([bot[cols[0]]] + [l_[16] for l_ in SV])
    + ln([bot[cols[-1]]] + [l_[10] for l_ in SV])
    + ln([SV[-1][i] for i in range(10, 17)])
)
RING = np.full(n, -1.0)  # which ring of the arm, for the bands
for i, a in enumerate(arm[1:]):
    RING[a] = i + 1
# mirrored
on = V[:, 0] == 0
M = np.arange(n)
M[~on] = n + np.arange((~on).sum())
V2 = np.concatenate([V, V[~on] * [-1, 1, 1]])
Q2 = np.concatenate([Q, M[Q][:, ::-1]])
T2 = np.concatenate([TAG, TAG[~on]])
side = np.concatenate([np.where(on, 0, 1), np.full((~on).sum(), -1)])
CUT = np.array(CUT)
CUT = np.concatenate([CUT, M[CUT]])
used = np.unique(Q2)
re = np.full(len(V2), -1)
re[used] = np.arange(len(used))
V2 = V2[used]
Q2 = re[Q2]
T2 = T2[used]
side = side[used]
CUT = re[CUT]
assert (CUT >= 0).all()
e = np.sort(np.concatenate([Q2[:, [0, 1]], Q2[:, [1, 2]], Q2[:, [2, 3]], Q2[:, [3, 0]]]), 1)
u, c = np.unique(e, axis=0, return_counts=True)
val = np.bincount(u.ravel())
print(
    "corners",
    len(V2),
    "quads",
    len(Q2),
    "triangles",
    2 * len(Q2),
    "open edges",
    (c != 2).sum(),
    "valence",
    np.bincount(val),
)
bad = u[c != 2]
print([(T2[a], np.round(V2[a], 3).tolist()) for a, b in bad[:12]])
for _f in ("finger1", "finger2", "finger3", "finger4", "thumb"):
    _i = np.flatnonzero((T2 == _f) & (V2[:, 0] > 0))[:-1].reshape(-1, 8)
    _c = V2[_i].mean(1)
    _bad = 0
    for _q in Q2[np.isin(Q2, _i).all(1)]:
        _p = V2[_q]
        _m = _p.mean(0)
        _bad += np.cross(_p[2] - _p[0], _p[3] - _p[1]) @ (_m - _c[np.argmin(np.linalg.norm(_c - _m, axis=1))]) < 0
    print(_f, "faces turned in", int(_bad))
np.savez(
    "cage.npz",
    hv=V[hv],
    cut=CUT,
    v=V2,
    q=Q2,
    tag=T2,
    side=side,
    SH=SH,
    EL=EL,
    WR=WR,
    hdn=hdn,
    H=H,
    KN=KN,
    AN=AN,
    HIP=HIPc,
)
