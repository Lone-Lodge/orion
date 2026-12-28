# bones.py : which of the engine's 33 bones hold each corner of the light mesh, and the mesh in bent poses as the engine bends it
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.spatial import cKDTree

q = np.load("cage.npz")
V, Q, T = q["v"], q["q"], q["tag"]
n = len(V)
SH, EL, WR, hdn, H, KN, AN, HIP, hv = (q[k] for k in ("SH", "EL", "WR", "hdn", "H", "KN", "AN", "HIP", "hv"))
MID = ["hips", "waist", "chest", "neck", "head"]
SIDE = [
    "shoulder",
    "uarm",
    "elbow",
    "farm",
    "twist",
    "hand",
    "grip",
    "curl",
    "hip",
    "thigh",
    "knee",
    "shin",
    "foot",
    "toes",
]
BONES = MID + [s + "_l" for s in SIDE] + [s + "_r" for s in SIDE]
I = {b: i for i, b in enumerate(BONES)}
nrm = lambda a: a / np.linalg.norm(a)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


s = V.copy()
s[:, 0] = abs(s[:, 0])
x, y, z = s.T
du, df = nrm(EL - SH), nrm(WR - EL)
HN = ["palm", "web", "finger1", "finger2", "finger3", "finger4", "thumb"]
hand = np.isin(T, HN)
armt = np.isin(T, ["arm", "elbow", "fore", "wrist"]) | hand
legt = np.isin(T, ["leg", "knee", "ankle", "shoe", "sole", "toe"])
headt = np.isin(T, ["head", "jaw", "crease"])
trunk = ~(armt | legt | headt)
E = np.unique(np.sort(np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1), axis=0)
Ln = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)
A = sp.coo_matrix((np.r_[1 / Ln, 1 / Ln], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n)).tocsr()
K = sp.diags(np.asarray(A.sum(1)).ravel()) - A


def spread(zero, one):
    g = np.zeros(n)
    g[one] = 1
    fx = zero | one
    fr = np.flatnonzero(~fx)
    g[fr] = sl.spsolve(K[fr][:, fr].tocsc(), -(K[fr][:, fx] @ g[fx]))
    g = np.clip(g, 0, 1)
    return g


inn = np.array([-1.0, 0, 0]) - du * (-du[0])
inn = nrm(inn)
dh = cKDTree(hv).query(s)[0]
along = (s - SH) @ du


def make(P=dict(sh=(0.045, 0.085), hip=(0.035, 0.105), knee=0.048, elb=0.034)):
    left = V[:, 0] >= 0
    # under the arm the skin stays by the ribs and gives over a longer way of the arm; on top the shoulder turns sooner
    low = np.clip(((s - SH) @ inn) / 0.055, 0, 1)
    a = spread(
        ((~armt) & (dh > P["sh"][0] * (1 - 0.6 * low))) | legt | headt, armt & (along > P["sh"][1] + 0.025 * low)
    )
    a = a ** (1 + 0.35 * low)

    lt = np.isin(T, ["hiplow", "under", "leg"])
    up = (HIP - s)[:, 1]
    l = spread(
        armt
        | headt
        | (trunk & ~lt & (cKDTree(s[T == "hiplow"]).query(s)[0] > P["hip"][0]))
        | ((x < 0.012) & (y > 0.80)),
        legt & (up > P["hip"][1]),
    )
    W = np.zeros((n, 33))

    def three(g, p, A_, M, B):
        W[:, I[A_]] += g * np.maximum(1 - 2 * p, 0)
        W[:, I[M]] += g * (1 - abs(2 * p - 1))
        W[:, I[B]] += g * np.maximum(2 * p - 1, 0)

    body = np.clip(1 - a - l, 0, 1)
    r = body
    # trunk: hips, waist, chest, neck, head
    pn = np.where(np.isin(T, ["head", "jaw"]), 1.0, ss(1.455, 1.575, y + 0.35 * (z - 0.02)))
    pw = ss(1.03, 1.21, y)
    core = r
    W_h = core * (1 - ss(1.40, 1.41, y))
    three(W_h, pw, "hips", "waist", "chest")
    three(core - W_h, pn, "chest", "neck", "head")
    for sd, on in (("_l", left), ("_r", ~left)):
        ga = np.where(on, a, 0)
        half = np.minimum(ga, 1 - ga)
        # between chest and upper arm the bone in between takes over
        k = I["shoulder" + sd]
        c = np.minimum(W[:, I["chest"]], half)
        W[:, I["chest"]] -= c
        W[:, k] += 2 * c
        u = np.clip(ga - c, 0, 1)
        pe = ss(-P["elb"], P["elb"], (s - EL) @ nrm(du + df))
        W[:, I["uarm" + sd]] += u * np.maximum(1 - 2 * pe, 0)
        W[:, I["elbow" + sd]] += u * (1 - abs(2 * pe - 1))
        low = u * np.maximum(2 * pe - 1, 0)
        fa = (s - EL) @ df
        Lf = np.linalg.norm(WR - EL)
        tw = ss(0.25 * Lf, 0.9 * Lf, fa)
        hw = ss(-0.022, 0.016, (s - WR) @ hdn)
        hw = np.where(hand, 1, hw)
        W[:, I["farm" + sd]] += low * (1 - hw) * (1 - tw)
        W[:, I["twist" + sd]] += low * (1 - hw) * tw
        hh = low * hw
        gr = np.zeros(n)
        cu = np.zeros(n)
        for f in ("finger1", "finger2", "finger3", "finger4"):
            fv = np.flatnonzero((T == f) & on)
            R = fv[:-1].reshape(-1, 8)
            g_ = [0.72, 1, 1] + [1] * 30
            c_ = [0, 0, 0, 0.18, 0.5, 0.82] + [1] * 30
            for i, rr in enumerate(R):
                gr[rr] = g_[i]
                cu[rr] = c_[i]
            gr[fv[-1]] = cu[fv[-1]] = 1
        wb = (T == "web") & on
        gr[wb] = 0.4
        W[:, I["hand" + sd]] += hh * (1 - gr)
        W[:, I["grip" + sd]] += hh * gr * (1 - cu)
        W[:, I["curl" + sd]] += hh * gr * cu
        gl = np.where(on, l, 0)
        half = np.minimum(gl, 1 - gl)
        c = np.minimum(W[:, 0], half)
        W[:, 0] -= c
        W[:, I["hip" + sd]] += 2 * c
        u = np.clip(gl - c, 0, 1)
        pk = ss(-P["knee"], P["knee"], KN[1] - y)
        W[:, I["thigh" + sd]] += u * np.maximum(1 - 2 * pk, 0)
        W[:, I["knee" + sd]] += u * (1 - abs(2 * pk - 1))
        low = u * np.maximum(2 * pk - 1, 0)
        pf = np.where(np.isin(T, ["shoe", "sole", "toe"]), 1.0, ss(-0.03, 0.03, 0.112 + 0.35 * z - y))
        pt = ss(0.085, 0.125, z)
        W[:, I["shin" + sd]] += low * (1 - pf)
        W[:, I["foot" + sd]] += low * pf * (1 - pt)
        W[:, I["toes" + sd]] += low * pf * pt
    # no more than four for each corner
    o = np.argsort(-W, 1)
    W[np.arange(n)[:, None], o[:, 4:]] = 0
    return W / W.sum(1, keepdims=True)


def rot(ax, deg):
    a = nrm(np.array(ax, float))
    t = np.radians(deg)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * k + (1 - np.cos(t)) * k @ k


from scipy.spatial.transform import Rotation as RO, Slerp

half = lambda A, B: Slerp([0, 1], RO.from_matrix([A, B]))(0.5).as_matrix()
M = np.diag([-1.0, 1, 1])
waist = np.array([0, 1.10, 0.0])
hips = np.array([0, HIP[1] + 0.018, 0])
neck = np.array([0, 1.485, 0.005])
head = np.array([0, 1.565, 0.02])
fg = [
    V[np.flatnonzero((T == f) & (V[:, 0] > 0))[:-1]].reshape(-1, 8, 3).mean(1)
    for f in ("finger1", "finger2", "finger3", "finger4")
]
KNU = np.mean([f[0] for f in fg], 0)
MIDJ = np.mean([f[4] for f in fg], 0)


def pose(W, hipR=np.eye(3), chestR=np.eye(3), headR=np.eye(3), L={}, R={}, drop=0.0):
    """each limb: ua fa ha th sh ft, turned in the world; the rest pose is the sheet's"""
    e = np.eye(3)
    B = {}
    B["hips"] = (hips, hips + [0, -drop, 0], hipR)
    at = lambda p, b: B[b][1] + B[b][2] @ (p - B[b][0])
    w = at(waist, "hips")
    B["waist"] = (waist, w, half(hipR, chestR))
    B["chest"] = (waist, w, chestR)
    B["neck"] = (neck, at(neck, "chest"), half(chestR, headR))
    B["head"] = (head, at(head, "neck"), headR)
    for sd, m, G in (("_l", e, L), ("_r", M, R)):
        g = lambda k, d=e: G.get(k, d)
        f = lambda p: m @ p
        ua, fa = g("ua", chestR), g("fa", g("ua", chestR))
        ha = g("ha", fa)
        th = g("th", hipR)
        sh = g("sh", th)
        ft = g("ft", e)
        a0 = at(f(SH), "chest")
        B["shoulder" + sd] = (f(SH), a0, half(chestR, ua))
        B["uarm" + sd] = (f(SH), a0, ua)
        e0 = at(f(EL), "uarm" + sd)
        B["elbow" + sd] = (f(EL), e0, half(ua, fa))
        B["farm" + sd] = B["twist" + sd] = (f(EL), e0, fa)
        w0 = at(f(WR), "farm" + sd)
        B["hand" + sd] = (f(WR), w0, ha)
        ax = f(H[:, 2]) * (1 if sd == "_l" else -1)
        gr = ha @ rot(ax, -g("grip", 0) * 70)
        cu = gr @ rot(ax, -g("grip", 0) * 80)
        B["grip" + sd] = (f(KNU), at(f(KNU), "hand" + sd), gr)
        B["curl" + sd] = (f(MIDJ), at(f(MIDJ), "grip" + sd), cu)
        h0 = at(f(HIP), "hips")
        B["hip" + sd] = (f(HIP), h0, half(hipR, th))
        B["thigh" + sd] = (f(HIP), h0, th)
        k0 = at(f(KN), "thigh" + sd)
        B["knee" + sd] = (f(KN), k0, half(th, sh))
        B["shin" + sd] = (f(KN), k0, sh)
        n0 = at(f(AN), "shin" + sd)
        B["foot" + sd] = (f(AN), n0, ft)
        tj = f(np.array([0.175, 0.02, 0.105]))
        B["toes" + sd] = (tj, at(tj, "foot" + sd), ft @ rot([1, 0, 0], -g("toe", 0)))
    out = np.zeros_like(V)
    for i, b in enumerate(BONES):
        p0, p1, r = B[b]
        out += W[:, i : i + 1] * ((V - p0) @ r.T + p1)
    return out


X, Y, Z = [1, 0, 0], [0, 1, 0], [0, 0, 1]


def POSES(W):
    P = {}
    up = rot(Z, 150)
    P["reach"] = pose(
        W,
        chestR=rot(X, -6),
        headR=rot(X, -22),
        L=dict(ua=up, fa=rot(Z, 164)),
        R=dict(ua=rot(X, -88) @ rot(Z, 18), fa=rot(X, -125) @ rot(Z, 18), grip=1.0),
        drop=0,
    )
    P["squat"] = pose(
        W,
        hipR=rot(X, 22),
        chestR=rot(X, 34),
        headR=rot(X, 2),
        L=dict(
            ua=rot(X, -42) @ rot(Z, -6),
            fa=rot(X, -150) @ rot(Z, -20),
            th=rot(Z, 14) @ rot(X, -98),
            sh=rot(X, 34) @ rot(Z, 4),
            grip=0.6,
        ),
        R=dict(
            ua=rot(X, -42) @ rot(Z, 6),
            fa=rot(X, -150) @ rot(Z, 20),
            th=rot(Z, -14) @ rot(X, -98),
            sh=rot(X, 34) @ rot(Z, -4),
            grip=0.6,
        ),
    )
    P["run"] = pose(
        W,
        hipR=rot(Y, -8) @ rot(X, 8),
        chestR=rot(Y, 14) @ rot(X, 12),
        headR=rot(X, 2),
        L=dict(
            ua=rot(X, 52) @ rot(Z, -10),
            fa=rot(X, -42) @ rot(Z, -14),
            th=rot(X, -72),
            sh=rot(X, 28),
            ft=rot(X, 10),
            grip=0.9,
        ),
        R=dict(
            ua=rot(X, -42) @ rot(Z, 12),
            fa=rot(X, -138) @ rot(Z, 20),
            th=rot(X, 24),
            sh=rot(X, 72),
            ft=rot(X, 64),
            toe=20,
            grip=0.9,
        ),
    )
    P["sit"] = pose(
        W,
        chestR=rot(X, -4),
        headR=rot(Y, 62),
        L=dict(ua=rot(X, -30), fa=rot(X, -78), th=rot(Z, 8) @ rot(X, -88), sh=rot(X, 4)),
        R=dict(ua=rot(Z, -62), fa=rot(Z, -150) @ rot(X, -20), th=rot(Z, -8) @ rot(X, -88), sh=rot(X, -6)),
    )
    for k in P:
        P[k][:, 1] -= P[k][:, 1].min()
    return P


if __name__ == "__main__":
    W = make()
    P = POSES(W)
    np.savez("poses.npz", W=W, **P)
    # how much the thickness is lost where it bends
    pv = lambda v: abs(
        np.einsum("ij,ij->i", v[Q[:, 0]], np.cross(v[Q[:, 1]], v[Q[:, 2]]))
        + np.einsum("ij,ij->i", v[Q[:, 0]], np.cross(v[Q[:, 2]], v[Q[:, 3]]))
    ).sum()
    vol = lambda v: (
        (
            np.einsum("ij,ij->i", v[Q[:, 0]], np.cross(v[Q[:, 1]], v[Q[:, 2]]))
            + np.einsum("ij,ij->i", v[Q[:, 0]], np.cross(v[Q[:, 2]], v[Q[:, 3]]))
        ).sum()
        / 6
    )
    print("litres", round(vol(V) * 1000, 1), {k: round(vol(p) * 1000, 1) for k, p in P.items()})
