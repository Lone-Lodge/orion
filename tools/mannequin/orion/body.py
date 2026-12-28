# body.py : the body of the model sheet, smooth and without its lines. Metres; x to its left, y up, z ahead.
from form import *
import skin as sk, rig
from cut import *
from sdf import ell, cone
from scipy.interpolate import PchipInterpolator as PC
from scipy.ndimage import gaussian_filter1d as g1

whole_ = sk.smooth
sk.smooth = lambda v, L, w, it, mu=0.0: whole_(v, L, w, 14 if it == 60 and w[v[:, 1] > 0.6].max() > 0.5 else it, mu)
v, t, L, j, raw, g = sk.skin("male", 0.92, -0.15, size=0.0034, ideal=1.0)


def mc(rows):
    r = np.array(sorted(rows), float)
    return lambda y: np.stack([PC(r[:, 0], r[:, i])(np.clip(y, r[0, 0], r[-1, 0])) for i in range(1, r.shape[1])], -1)


# --- the sheet: y, half width of the trunk, how far ahead, how far behind
TR = mc(
    [
        (1.515, 0.064, 0.066, -0.041),
        (1.485, 0.104, 0.062, -0.058),
        (1.455, 0.142, 0.077, -0.071),
        (1.425, 0.150, 0.105, -0.084),
        (1.395, 0.164, 0.124, -0.090),
        (1.365, 0.174, 0.139, -0.092),
        (1.335, 0.172, 0.148, -0.088),
        (1.309, 0.170, 0.154, -0.082),
        (1.266, 0.156, 0.154, -0.071),
        (1.223, 0.132, 0.152, -0.063),
        (1.18, 0.121, 0.146, -0.055),
        (1.137, 0.115, 0.142, -0.049),
        (1.094, 0.118, 0.141, -0.050),
        (1.052, 0.130, 0.141, -0.056),
        (1.009, 0.145, 0.136, -0.064),
        (0.966, 0.159, 0.131, -0.070),
        (0.923, 0.171, 0.133, -0.066),
        (0.88, 0.178, 0.137, -0.052),
    ]
)
# y, outside, inside, ahead, behind of a leg
LG = mc(
    [
        (0.88, 0.178, 0.012, 0.137, -0.052),
        (0.837, 0.182, 0.0235, 0.139, -0.045),
        (0.794, 0.183, 0.026, 0.137, -0.039),
        (0.751, 0.180, 0.032, 0.131, -0.034),
        (0.708, 0.172, 0.043, 0.124, -0.026),
        (0.665, 0.167, 0.051, 0.114, -0.017),
        (0.622, 0.162, 0.058, 0.103, -0.012),
        (0.579, 0.162, 0.066, 0.094, -0.012),
        (0.536, 0.170, 0.080, 0.086, -0.026),
        (0.494, 0.183, 0.079, 0.079, -0.043),
        (0.451, 0.194, 0.077, 0.075, -0.056),
        (0.408, 0.198, 0.079, 0.071, -0.058),
        (0.365, 0.197, 0.087, 0.064, -0.054),
        (0.322, 0.193, 0.099, 0.057, -0.045),
        (0.279, 0.189, 0.111, 0.053, -0.034),
        (0.236, 0.185, 0.118, 0.050, -0.028),
        (0.193, 0.185, 0.122, 0.050, -0.027),
        (0.15, 0.186, 0.123, 0.052, -0.030),
        (0.115, 0.187, 0.122, 0.058, -0.036),
        (0.085, 0.196, 0.118, 0.090, -0.045),
        (0.06, 0.207, 0.115, 0.150, -0.055),
        (0.02, 0.222, 0.115, 0.200, -0.058),
    ]
)
SH = np.array([0.190, 1.402, 0.000])
EL = np.array([0.259, 1.148, -0.014])
WR = np.array([0.347, 0.918, 0.040])
l = v * np.where(v[:, :1] < 0, [-1.0, 1, 1], 1.0)
sg = np.where(v[:, :1] < 0, [-1.0, 1, 1], 1.0)
B = bones_of(j)
l, FJ = rig.relax(l, B, j, rests=True)
for k in range(5):
    for i in range(4):
        j[f"l-finger-{k + 1}-{i + 1}"] = FJ[k][i]
sh, el, wr = B["uarm"][0], B["farm"][0], B["hand"][0]
hi, kn, an = B["thigh"][0], B["shin"][0], B["foot"][0]
fi = j["l-finger-3-4"]


def off(l, a, b):
    return np.linalg.norm(l - a - np.clip((l - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)[:, None] * (b - a), axis=1)


far = np.minimum(np.minimum(off(l, sh, el), off(l, el, wr)), off(l, wr, fi))
n = nrm(np.array([0.93, -0.36, 0]))
pl = (l - sh) @ n
wa = ss(-0.070, 0.050, pl) * np.where(pl > 0.12, (far < 0.13) * 1.0, 1 - ss(0.075, 0.150, far)) * (l[:, 0] > 0.08)
arm = wa > 0.5
# --- the trunk and the legs, drawn to the sheet height by height
mid = l[(abs(l[:, 0]) < 0.006) & (l[:, 1] > 0.6) & (l[:, 1] < 1.0)]
cro = mid[:, 1].min()
print("crotch", cro, "hip", hi, "knee", kn, "ankle", an, "shoulder", sh)
yw = PC([0, an[1], kn[1], cro, 1.06, sh[1], 1.62, 2.2], [0, 0.095, 0.553, 0.866, 1.080, SH[1], 1.60, 2.18])
Y = yw(l[:, 1])
body = ~arm
bins = np.linspace(0, 1.6, 161)
q = np.zeros((160, 6))
leg = Y < 0.858
for i in range(160):
    m = body & (abs(Y - (bins[i] + 0.005)) < 0.008)
    if m.sum() < 5:
        q[i] = np.nan
        continue
    p = l[m]
    q[i] = [p[:, 0].max(), p[:, 0].min(), p[:, 2].max(), p[:, 2].min(), 0, 0]
for c in range(4):
    a = q[:, c]
    ok = np.isfinite(a)
    a[:] = np.interp(np.arange(160), np.flatnonzero(ok), a[ok])
yc = bins[:160] + 0.005
low = yc < 0.858
Q = q.copy()
for c in range(4):
    Q[low, c] = g1(q[low, c], 1.3)
    Q[~low, c] = g1(q[~low, c], 1.3)
at = lambda c: np.interp(Y, yc, Q[:, c])
T_ = TR(Y)
G_ = LG(Y)
kx = SH[0] / sh[0]
# above the waist the arms are in the way of the measure: there the joint says how wide it is
wm = np.maximum(at(0), 1e-3)
s_t = T_[:, 0] / wm
s_t = (
    s_t * (1 - ss(1.27, 1.35, Y)) + kx * ss(1.27, 1.35, Y) * (1 - ss(1.46, 1.51, Y)) + ss(1.46, 1.51, Y) * T_[:, 0] / wm
)
xt = l[:, 0] * s_t
xl = G_[:, 1] + (l[:, 0] - at(1)) / np.maximum(at(0) - at(1), 1e-3) * (G_[:, 0] - G_[:, 1])
h = ss(0.835, 0.885, Y)
X = xl * (1 - h) + xt * h


def zm(f, b):
    return b + (l[:, 2] - at(3)) / np.maximum(at(2) - at(3), 1e-3) * (f - b)


Z = zm(G_[:, 2], G_[:, 3]) * (1 - h) + zm(T_[:, 1], T_[:, 2]) * h
new = np.stack([X, Y, Z], 1)


# --- the arm: long as on the sheet, each part round its own line
def seg_(p, F, a, b, la, ra):
    """from a part with place a, frame F to one at b, `la` times as long and `ra` thick"""
    q_ = (p - a) @ F[0]
    q_ = q_ * np.stack([ra, np.full(len(p), la), ra], 1)
    return q_ @ F[1].T + b


def fr(way, x):
    return frame(-nrm(way), x=x)


R = turn = None


def turn_to(a, b):
    a, b = nrm(a), nrm(b)
    c = np.cross(a, b)
    return rig.rot(c, np.arccos(np.clip(a @ b, -1, 1)))


U, F, Hd = B["uarm"][1], B["farm"][1], B["hand"][1]
Ru = turn_to(el - sh, EL - SH)
Rf = turn_to(Ru @ (wr - el), WR - EL) @ Ru
Rh = rig.rot(np.array([0, 1.0, 0]), -0.10) @ turn_to(Rf @ (fi - wr), np.array([-0.05, -0.98, 0.12])) @ Rf
lu, lf = np.linalg.norm(el - sh), np.linalg.norm(wr - el)
Lu, Lf = np.linalg.norm(EL - SH), np.linalg.norm(WR - EL)
tu = -(l - sh) @ U[:, 1]
tf = -(l - el) @ F[:, 1]


def mean_r(t_, p0, F_, L_):
    out = []
    for c in np.linspace(0.05, 0.95, 10):
        m = arm & (abs(t_ / L_ - c) < 0.04) & (far < 0.11)
        d = (l[m] - p0) - np.outer((l[m] - p0) @ F_[:, 1], F_[:, 1])
        out.append(np.median(np.linalg.norm(d, axis=1)))
    return np.array(out)


c = np.linspace(0.05, 0.95, 10)
mu, mf = mean_r(tu, sh, U, lu), mean_r(tf, el, F, lf)
print("arm radii", np.round(mu, 3), np.round(mf, 3))
want_u = np.interp(c, [0, 0.2, 0.4, 0.7, 0.9, 1], [0.057, 0.0520, 0.0450, 0.0410, 0.0385, 0.0370])
want_f = np.interp(c, [0, 0.12, 0.3, 0.6, 0.85, 1], [0.0370, 0.0440, 0.0475, 0.0370, 0.0285, 0.0265])
ru = np.interp(tu / lu, c, g1(want_u / mu, 1.0))
rf = np.interp(tf / lf, c, g1(want_f / mf, 1.0))
pu = seg_(l, (U, Ru @ U), sh, SH, Lu / lu, ru)
pf = seg_(l, (F, Rf @ F), el, EL, Lf / lf, rf)
hs = 1.0
ph = (l - wr) @ Rh.T * hs + WR
wf = ss(-0.030, 0.030, tf)[:, None]
wh = ss(-0.018, 0.018, -(l - wr) @ Hd[:, 1])[:, None]
isf = ((tu > lu * 0.45) | (np.minimum(off(l, el, wr), off(l, wr, fi)) < 0.1))[:, None]
pf[:, 0] += 0.009 * np.sin(np.pi * np.clip(tf / lf, 0, 1))
pa = pu * (1 - wf * isf) + (pf * (1 - wh) + ph * wh) * wf * isf
new = new * (1 - wa[:, None]) + pa * wa[:, None]
J = {"shoulder": SH, "elbow": EL, "wrist": WR}
for k in range(5):
    for i in range(4):
        J[f"f{k + 1}{i + 1}"] = (FJ[k][i] - wr) @ Rh.T * hs + WR
v = new * sg
# --- calm where the parts were joined, and everywhere a little: the sheet is smooth
s = new
nearj = np.maximum(
    1 - ss(0.08, 0.17, np.linalg.norm(s - (SH + [-0.03, -0.04, 0]), axis=1)),
    0.6 * (1 - ss(0.04, 0.09, np.linalg.norm(s - EL, axis=1))),
)
hand = ss(0.0, 0.03, WR[1] - s[:, 1]) * (s[:, 0] > 0.24)
v = whole_(v, L, nearj, 26)
v = whole_(v, L, (1 - hand), 24)


# --- head, neck and shoe out of round masses
def pull(v, f, w, it=16, sm=0.5):
    for k in range(it):
        s = v * np.where(v[:, :1] < 0, [-1, 1, 1], 1)
        sg = np.where(v[:, :1] < 0, [-1.0, 1, 1], 1.0)
        m = w > 0
        p = s[m]
        d0 = f(p)
        e = 1e-4
        gr = np.stack([f(p + np.eye(3)[i] * e) - d0 for i in range(3)], 1) / e
        s[m] = p - gr * (np.clip(d0, -0.03, 0.03) * w[m] * (0.8 if k < it - 1 else 1))[:, None]
        v = s * sg
        if k < it - 1:
            v = whole_(v, L, w * sm, 3)
    return v


s = v * np.where(v[:, :1] < 0, [-1, 1, 1], 1)
trunk = (s[:, 0] < 0.12) & (s[:, 1] > 1.40)
o = np.array([0, 1.560, 0.045])
hd = lambda p: smin(headd(p), neckd(p), 0.004)
v = pull(v, neckd, ss(1.500, 1.545, s[:, 1]) * trunk, 10, 0.6)
import head as hm

c0 = np.array([0, 1.645, 0.046])
d_ = v - c0
r_ = np.linalg.norm(d_, axis=1)
n_ = nrm(d_)
up = v[:, 1] > 1.49
ids = np.where(up & (abs(v[:, 0]) < 0.13) & (r_ < 0.24))[0]
lo = np.full(len(ids), 0.01)
hi_ = np.full(len(ids), 0.22)
for _ in range(28):
    m_ = (lo + hi_) / 2
    out = headd(c0 + n_[ids] * m_[:, None]) > 0
    hi_ = np.where(out, m_, hi_)
    lo = np.where(out, lo, m_)
p = v[ids]
jaw = p[:, 1] - (1.530 + 0.571 * (0.083 - p[:, 2]))
w = ss(-0.020, 0.002, jaw)[:, None]
v[ids] = p * (1 - w) + (c0 + n_[ids] * hi_[:, None]) * w
v = whole_(v, L, (v[:, 1] > 1.47) * (abs(v[:, 0]) < 0.12) * 1.0, 12)
v = pull(v, hd, ss(1.525, 1.550, v[:, 1]) * (abs(v[:, 0]) < 0.12), 6, 0.4)
s = v * np.where(v[:, :1] < 0, [-1, 1, 1], 1)
v = pull(v, shoe, 1 - ss(0.085, 0.130, s[:, 1]), 18, 0.6)
v[:, 1] -= v[:, 1].min()
print(v.min(0), v.max(0))
np.savez("body.npz", v=v, t=t, **{"j_" + a: b for a, b in J.items()})
