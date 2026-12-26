"""Which bones hold each corner, how the fingers rest, three finenesses of it, and the file."""

from cut import *
import scipy.sparse.linalg as sl, json, struct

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
RIGID = {
    "ribs": "chest",
    "keel": "chest",
    "spine": "chest",
    "belly": "chest",
    "lap": "waist",
    "loin": "waist",
    "tail": "waist",
    "under": "farm",
    "ham": "thigh",
    "calf": "shin",
    "heel": "foot",
    "glass": "head",
    "finger0": "grip",
    "finger1": "curl",
    "finger2": "curl",
    "cap": "shoulder",
    "uarm": "uarm",
    "farm": "farm",
    "cuff": "twist",
    "hand": "hand",
    "hips": "hips",
    "back": "hips",
    "thigh": "thigh",
    "knee": "knee",
    "shin": "shin",
    "shoe": "foot",
    "mask": "head",
    "skull": "head",
}


def fingers(j):
    return [[np.array(j[f"l-finger-{k}-{i}"]) for i in (1, 2, 3, 4)] for k in (1, 2, 3, 4, 5)]


def seg(p, a, b):
    d = b - a
    t = ((p - a) @ d) / (d @ d)
    q = np.clip(t, 0, 1)
    return np.linalg.norm(p - a - q[:, None] * d, axis=1), t * np.linalg.norm(d)


def rot(axis, ang):
    a = nrm(np.array(axis, float))
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def hand_of(v, B, j):
    """for the left hand: which finger, and how far out on it"""
    F = fingers(j)
    d = []
    u = []
    for f in F:
        a = [seg(v, f[i], f[i + 1]) for i in range(3)]
        d.append(np.min([x[0] for x in a], 0))
        ln = [np.linalg.norm(f[i + 1] - f[i]) for i in range(3)]
        k = np.argmin([x[0] for x in a], 0)
        tt = np.choose(
            k,
            [np.where((a[i][1] < 0) & (i == 0), a[i][1], np.clip(a[i][1], 0, ln[i])) + sum(ln[:i]) for i in range(3)],
        )
        u.append(tt)
    d = np.array(d)
    which = d.argmin(0)
    return F, which, np.array(u)[which, np.arange(len(v))], d.min(0)


def relax(v, B, j, thumb=-0.30, rests=False):
    """the fingers as they hang, bent a little and closer together, or more of both in a hand that `rests`; only where s is the left side"""
    F, w, u, d = hand_of(v, B, j)
    wr, fr, _ = B["hand"]
    near = (((v - wr) @ fr)[:, 1] < -0.03) & (d < 0.03)
    out = v.copy()
    J = {}
    R0 = fr
    mean = nrm(sum(nrm(f[3] - f[0]) for f in F[1:]))
    for k, f in enumerate(F):
        l1 = np.linalg.norm(f[1] - f[0])
        l2 = np.linalg.norm(f[2] - f[1])
        pts = [p.copy() for p in f]
        sel = near & (w == k)
        q = out[sel]
        uu = u[sel]
        g = [x.copy() for x in f]
        if k == 0:
            ax = [fr[:, 1] * 1.0, fr[:, 2], fr[:, 2]]
            an = [thumb, -0.05, -0.18]
            if rests:
                # Along the hand, and not out from it.
                to = nrm(f[3] - f[0])
                flat = nrm(to - fr[:, 0] * (to @ fr[:, 0]))
                m = nrm(mean - fr[:, 0] * (mean @ fr[:, 0]))
                Rk = rot(fr[:, 0], np.arcsin(np.clip(np.cross(flat, m) @ fr[:, 0], -1, 1)) * 0.28)
                s = ss(-0.012, 0.014, uu)[:, None]
                q = q * (1 - s) + (g[0] + (q - g[0]) @ Rk.T) * s
                g = [g[0]] + [g[0] + Rk @ (x - g[0]) for x in g[1:]]
                ax = [Rk @ a for a in ax]
        else:
            to = nrm(f[3] - f[0])
            flat = nrm(to - fr[:, 0] * (to @ fr[:, 0]))
            m = nrm(mean - fr[:, 0] * (mean @ fr[:, 0]))
            sw = np.arcsin(np.clip(np.cross(flat, m) @ fr[:, 0], -1, 1)) * (0.85 if rests else 0.62)
            ax = [fr[:, 2]] * 3
            an = [-0.20 - 0.05 * k, -0.34 - 0.05 * k, -0.16 - 0.02 * k]
            if rests:
                an = [-0.22 - 0.06 * k, -0.42 - 0.05 * k, -0.22 - 0.02 * k]
            Rk = rot(fr[:, 0], sw)
            s = ss(-0.012, 0.010, uu)[:, None]
            q = q * (1 - s) + (g[0] + (q - g[0]) @ Rk.T) * s
            g = [g[0]] + [g[0] + Rk @ (x - g[0]) for x in g[1:]]
            ax = [Rk @ a for a in ax]
        for i, at in enumerate((0.0, l1, l1 + l2)):
            Rk = rot(ax[i], an[i])
            s = ss(at - 0.007, at + 0.007, uu)[:, None]
            q = q * (1 - s) + (g[i] + (q - g[i]) @ Rk.T) * s
            g = g[: i + 1] + [g[i] + Rk @ (x - g[i]) for x in g[i + 1 :]]
        out[sel] = q
        J[k] = g
    return out, J


def weights(v, t, S, names, B, j, o, part):
    n = len(v)
    W = np.zeros((n, len(BONES)))
    fixed = np.zeros(n, bool)
    left = v[:, 0] >= 0
    side = np.where(left, "l", "r")
    s = v.copy()
    s[:, 0] = abs(s[:, 0])
    for i, nm in enumerate(names):
        m = S[:, i] > 0
        b = [(RIGID[nm], m)]
        for bone, mm in b:
            W[mm] = 0
            if bone in MID:
                W[mm, I[bone]] = 1
            else:
                for sd, q in (("_l", left), ("_r", ~left)):
                    W[mm & q, I[bone + sd]] = 1
            fixed |= mm
    # a cap goes over into the arm below it, and a shoe bends at the ball of the foot
    down = ss(-0.03, 0.085, -loc(s, B["uarm"])[:, 1])
    toe = j["l-toe-2-1"]
    q4 = loc(s, B["foot"])
    g4 = ss(-0.022, 0.022, q4[:, 2] + 0.25 * q4[:, 0] - (toe - B["foot"][0]) @ B["foot"][1][:, 2])
    for sd in ("_l", "_r"):
        for a_, b_, c_, h in (("cap", "shoulder", "uarm", down), ("shoe", "foot", "toes", g4)):
            m = (S[:, names.index(a_)] > 0) & (W[:, I[b_ + sd]] > 0)
            W[m, I[c_ + sd]] = h[m]
            W[m, I[b_ + sd]] = 1 - h[m]
    # the forearm turns little by little into the hand
    fa = -loc(s, B["farm"])[:, 1]
    lf = B["farm"][2]
    tw = ss(0.35 * lf, 1.0 * lf, fa)
    # the hand
    F, w, u, d = hand_of(s, B, j)
    ha = loc(s, B["hand"])
    hand = (ha[:, 1] < -0.022) & (d < 0.035) & (part == 1) & ~fixed
    l1 = np.array([np.linalg.norm(f[1] - f[0]) for f in F])[w]
    g = np.where(w > 0, ss(-0.009, 0.009, u), 0)
    c = np.where(w > 0, ss(l1 - 0.008, l1 + 0.008, u), 0)
    for sd, q in (("_l", left), ("_r", ~left)):
        m = hand & q
        W[m, I["hand" + sd]] = (1 - g)[m]
        W[m, I["grip" + sd]] = (g - c)[m]
        W[m, I["curl" + sd]] = c[m]
    fixed |= hand
    hi = B["thigh"][0]
    m = (s[:, 0] < 0.022) & (v[:, 1] > hi[1] - 0.13) & (v[:, 1] < hi[1] + 0.05) & ~fixed
    W[m] = 0
    W[m, 0] = 1
    fixed |= m
    m = (part == 2) & (s[:, 1] < 0.02) & ~fixed
    toe = j["l-toe-2-1"]
    fz = loc(s, B["foot"])[:, 2] > (toe - B["foot"][0]) @ B["foot"][1][:, 2]
    for sd, q in (("_l", left), ("_r", ~left)):
        W[m & q & fz, I["toes" + sd]] = 1
        W[m & q & ~fz, I["foot" + sd]] = 1
    fixed |= m
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    e = np.concatenate([e, e[:, ::-1]])
    a = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)).tocsr()
    a.data[:] = 1
    K = sp.diags(np.asarray(a.sum(1)).ravel()) - a
    free = np.where(~fixed)[0]
    fx = np.where(fixed)[0]
    lu = sl.splu(K[free][:, free].tocsc(), permc_spec="MMD_AT_PLUS_A", options=dict(SymmetricMode=True))
    W[free] = lu.solve(-(K[free][:, fx] @ W[fx]))
    W = np.maximum(W, 0)

    def mid(a, b, m):
        x, y = W[:, I[a]].copy(), W[:, I[b]].copy()
        z = x + y
        p = y / np.maximum(z, 1e-9)
        h = 1 - abs(2 * p - 1)
        W[:, I[a]] = z * np.maximum(1 - 2 * p, 0)
        W[:, I[b]] = z * np.maximum(2 * p - 1, 0)
        W[:, I[m]] += z * h

    mid("hips", "chest", "waist")
    mid("chest", "head", "neck")
    for sd in ("_l", "_r"):
        mid("uarm" + sd, "farm" + sd, "elbow" + sd)
        mid("thigh" + sd, "shin" + sd, "knee" + sd)
        mid("hips", "thigh" + sd, "hip" + sd)
        mid("chest", "uarm" + sd, "shoulder" + sd)
        f = W[:, I["farm" + sd]].copy()
        W[:, I["twist" + sd]] += f * tw
        W[:, I["farm" + sd]] = f * (1 - tw)
    return W / W.sum(1, keepdims=True)


def coarse(R, T, km, count, dear=None):
    """the same with about `count` triangles, that are taken last from the corners that are `dear`"""
    m = bpy.data.meshes.new("c")
    m.from_pydata([tuple(p) for p in R.astype(float)], [], T.tolist())
    m.polygons.foreach_set("material_index", km.astype(np.int32))
    for i in range(2 * KINDS):
        m.materials.append(bpy.data.materials.new("x"))
    ob = bpy.data.objects.new("c", m)
    bpy.context.scene.collection.objects.link(ob)
    d = ob.modifiers.new("d", "DECIMATE")
    d.ratio = count / len(T)
    d.use_symmetry = False
    if dear is not None:
        g = ob.vertex_groups.new(name="free")
        g.add(np.where(~dear)[0].tolist(), 1.0, "REPLACE")
        g.add(np.where(dear)[0].tolist(), 0.02, "REPLACE")
        d.vertex_group = "free"
        d.vertex_group_factor = 1.0
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    e.calc_loop_triangles()
    nt = len(e.loop_triangles)
    v = np.zeros(len(e.vertices) * 3)
    e.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    t = np.zeros(nt * 3, int)
    e.loop_triangles.foreach_get("vertices", t)
    t = t.reshape(-1, 3)
    k = np.zeros(nt, int)
    e.loop_triangles.foreach_get("material_index", k)
    bpy.data.objects.remove(ob)
    # a corner for each stuff it is part of, with what the fine one has nearest to it
    key = t * 2 * KINDS + k[:, None]
    u, ix = np.unique(key, return_inverse=True)
    ix = ix.reshape(-1, 3)
    p = v[u // (2 * KINDS)]
    kk = u % (2 * KINDS)
    # only corners of the same stuff, or the ridge of a panel would take the light of the suit
    hk = np.zeros((len(R), 2 * KINDS), bool)
    for i in range(2 * KINDS):
        hk[T[km == i].ravel(), i] = True
    near = np.zeros(len(u), int)
    for i in range(2 * KINDS):
        q = np.where(hk[:, i])[0]
        m_ = kk == i
        if m_.any():
            near[m_] = q[cKDTree(R[q]).query(p[m_])[1]]
    return p, ix, kk, near


def shade(p, n, R, T, lift, rays=72, reach=0.16):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector

    b = BVHTree.FromPolygons([tuple(x) for x in R.astype(float)], T.tolist())
    rng = np.random.default_rng(3)
    d = nrm(rng.normal(size=(rays, 3)))
    out = np.zeros(len(p))
    for i in range(len(p)):
        s = 0
        q = Vector(p[i] + n[i] * lift[i])
        for x in d:
            w = nrm(x + n[i] * 1.02)
            h = b.ray_cast(q, Vector(w), reach)
            if h[0] is not None:
                s += 1 - (h[3] / reach) ** 0.7
        out[i] = 1 - s / rays
    return out


# Orion, as one sees it from the north: where each star is, how large, and which ones a line goes between.
STARS = [
    (-0.50, 0.60, 1.25, EMBER),
    (0.38, 0.52, 0.85, GLOW),
    (-0.19, -0.08, 0.6, GLOW),
    (-0.01, 0.00, 0.6, GLOW),
    (0.17, 0.08, 0.6, GLOW),
    (-0.34, -0.66, 0.8, GLOW),
    (0.46, -0.58, 1.2, GLOW),
]
LINES = [(0, 1), (0, 2), (1, 4), (2, 3), (3, 4), (2, 5), (4, 6)]


def mark(p, ix, k, nr, Wn, R, T, y, r):
    """the mark on the keel: seven stars under a round glass"""
    from mathutils.bvhtree import BVHTree

    b = BVHTree.FromPolygons([tuple(x) for x in R.astype(float)], T.tolist())
    # The keel is taken away under it, or it would come up through the glass.
    under = (np.hypot(p[:, 0], p[:, 1] - y) < r * 1.05) & (p[:, 2] > 0)
    ix = ix[~under[ix].all(1)]
    p = p - under[:, None] * [0, 0, 0.004]
    chest = np.zeros((1, len(BONES)))
    chest[0, I["chest"]] = 1

    def lay(x, up, h):
        """a place on the breast, h above it, and how it faces"""
        hit = b.ray_cast((float(x), float(y + up), 1.0), (0, 0, -1))
        n = nrm(np.array([x * 3.0, 0.10, 1.0]))
        return np.array(hit[0]) + n * (h + 0.0014), n

    def add(at, F, kind):
        nonlocal p, ix, k, nr, Wn
        ix = np.concatenate([ix, np.array(F) + len(p)])
        p = np.concatenate([p, [a for a, _ in at]])
        nr = np.concatenate([nr, [n for _, n in at]])
        k = np.concatenate([k, np.full(len(at), kind)])
        Wn = np.concatenate([Wn, np.repeat(chest, len(at), 0)])

    def disc(x, up, rows, U, kind, open_=False):
        """rows of radius, height and lean outwards, with a lid unless it is a ring"""
        at = []
        for rr, h, lean in rows:
            for m in range(U):
                c, q = np.cos(2 * np.pi * m / U), np.sin(2 * np.pi * m / U)
                a, n = lay(x + c * rr, up + q * rr, h)
                at.append((a, nrm(n + np.array([c, q, 0]) * lean)))
        at.append(lay(x, up, rows[-1][1]))
        F = []
        for a in range(len(rows) - 1):
            for m in range(U):
                e, g = a * U + m, a * U + (m + 1) % U
                F += [[e, g, g + U], [e, g + U, e + U]]
        a = (len(rows) - 1) * U
        if not open_:
            F += [[a + m, a + (m + 1) % U, len(rows) * U] for m in range(U)]
        add(at, F, kind)

    disc(
        0,
        0,
        [(r * 1.16, -0.0006, 1.5), (r * 1.13, 0.0012, 0.8), (r * 1.08, 0.0017, 0), (r * 1.02, 0.0013, -0.9)],
        48,
        METAL,
        True,
    )
    disc(0, 0, [(r * 1.03, 0.0014, 0.15), (r * 0.7, 0.0019, 0.10), (r * 0.35, 0.0021, 0.05)], 48, GLASS)
    for x, up, s, kind in STARS:
        disc(x * r, up * r, [(0.0040 * s, 0.0022, 0.5), (0.0024 * s, 0.0036, 0.2)], 12, kind)
    for a, c in LINES:
        q, w = np.array(STARS[a][:2]) * r, np.array(STARS[c][:2]) * r
        way = nrm(w - q)
        q, w = q + way * 0.0050, w - way * 0.0050
        over = np.array([-way[1], way[0]]) * 0.00065
        add([lay(*e, 0.0025) for e in (q - over, w - over, w + over, q + over)], [[0, 1, 2], [0, 2, 3]], GLOW)
    return p, ix, k, nr, Wn


def quat(m):
    w = np.sqrt(max(0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    x = np.sqrt(max(0, 1 + m[0, 0] - m[1, 1] - m[2, 2])) / 2
    y = np.sqrt(max(0, 1 - m[0, 0] + m[1, 1] - m[2, 2])) / 2
    z = np.sqrt(max(0, 1 - m[0, 0] - m[1, 1] + m[2, 2])) / 2
    return np.array(
        [np.copysign(x, m[2, 1] - m[1, 2]), np.copysign(y, m[0, 2] - m[2, 0]), np.copysign(z, m[1, 0] - m[0, 1]), w]
    )


def bones_in(R, B, j, J, o, hs, legs, hipx, counts, hangs=0.0):
    """the first part of a file: the build of a body, where each bone is and how it was turned.
    The body was made with its arms out: when they hang, the shoulders come `hangs` metres down, and in."""
    I3 = np.eye(3)
    sh, el, wr = (B[k][0] for k in ("uarm", "farm", "hand"))
    hi, kn, an = (B[k][0] for k in ("thigh", "shin", "foot"))
    H = sh[1] - hi[1]
    hips = np.array([0, hi[1] + 0.018, hi[2]])
    waist = np.array([0, hi[1] + 0.36 * H, j["spine-3"][2]])
    mid = np.array([0, sh[1] + 0.018, sh[2]])
    neck = np.array([0, sh[1] + 0.045, j["neck"][2] - 0.004])
    head = o + np.array([0, 0.072, -0.008]) * hs
    toe = j["l-toe-2-1"].copy()
    toe[1] = 0.02
    g1 = np.mean([J[k][0] for k in (1, 2, 3, 4)], 0)
    g2 = np.mean([J[k][1] for k in (1, 2, 3, 4)], 0)
    place = {"hips": (hips, I3), "waist": (waist, I3), "chest": (waist, I3), "neck": (neck, I3), "head": (head, I3)}
    L = {
        "shoulder": (sh, B["uarm"][1]),
        "uarm": B["uarm"][:2],
        "elbow": (el, B["farm"][1]),
        "farm": B["farm"][:2],
        "twist": B["farm"][:2],
        "hand": B["hand"][:2],
        "grip": (g1, B["hand"][1]),
        "curl": (g2, B["hand"][1]),
        "hip": (hi, B["thigh"][1]),
        "thigh": B["thigh"][:2],
        "knee": (kn, B["shin"][1]),
        "shin": B["shin"][:2],
        "foot": B["foot"][:2],
        "toes": (toe, B["foot"][1]),
    }
    M = np.diag([-1, 1, 1])
    for k, (a, f) in L.items():
        place[k + "_l"] = (a, f)
        place[k + "_r"] = (M @ a, M @ f @ M)
    top = R[:, 1].max()
    high = top + (legs - 1) * (B["thigh"][2] + B["shin"][2])
    build = dict(
        high=high,
        hip=(hi[0] * hipx, -0.018, 0),
        waist=waist - hips,
        back=mid - waist,
        shoulder=(sh - mid) * [0.955 - 2.2 * hangs, 1, 1] - [0, hangs, 0],
        neck=head - mid,
        thigh=B["thigh"][2] * legs,
        shin=B["shin"][2] * legs,
        sole=an[1],
        foot=float(R[(R[:, 0] > 0) & (R[:, 1] < 0.05)][:, 2].max() - R[(R[:, 0] > 0) & (R[:, 1] < 0.05)][:, 2].min()),
        arm=B["uarm"][2],
        forearm=B["farm"][2],
        hand=B["hand"][2],
        head=top - head[1],
    )
    foot_neck = neck - mid
    nums = []
    for k in (
        "high",
        "hip",
        "waist",
        "back",
        "shoulder",
        "neck",
        "thigh",
        "shin",
        "sole",
        "foot",
        "arm",
        "forearm",
        "hand",
        "head",
    ):
        nums += list(np.atleast_1d(build[k]))
    nums += list(foot_neck)
    for b_ in BONES:
        a, f = place[b_]
        nums += [*a, *quat(f)]
    out = (
        bytearray(b"MANNE001")
        + struct.pack("<3i", len(nums), len(BONES), len(counts))
        + struct.pack(f"<{len(nums)}i", *[int(round(x * 1e6)) for x in nums])
    )
    print({k: np.round(v, 3) for k, v in build.items()}, "neck foot", np.round(foot_neck, 3))
    return out


def made(sex, muscle, weight, name, counts=(52000, 14000, 1600), jaw=1.0, hs=1.0, legs=1.05, hipx=0.93):
    keep = {}

    def also(v, t, S, names, B, j, o, part):
        W = weights(v, t, S, names, B, j, o, part)
        l = v.copy()
        l[:, 0] = abs(l[:, 0])
        out, J = relax(l, B, j)
        out[:, 0] *= np.where(v[:, 0] < 0, -1, 1)
        keep["J"] = J
        keep["N"] = normals(out, t)
        return np.concatenate([W, keep["N"]], 1), out

    V, T, A, mats, P, B, j, o, part = dressed(sex, muscle, weight, jaw=jaw, hs=hs, also=also)
    A[:, 4:7] = A[:, -3:]
    W = A[:, -3 - len(BONES) : -3]
    J = keep["J"]
    R = raised(V, T, A, mats)
    c = A[T].mean(1)
    km = np.where(
        c[:, 0] > 0,
        mats[np.clip(np.round(np.median(A[T][:, :, 2], 1)).astype(int), 0, len(mats) - 1)],
        np.where(c[:, 0] > LEVELS[0], RUBBER, SUIT),
    )
    N = normals(R, T)
    # Past its rounded edge a panel is as smooth as the skin it was cut from.
    smooth_skin = nrm(A[:, 4:7])
    edge = (c[:, 0] > 0) & ((c[:, 0] < LEVELS[-2]) | (c[:, 1] < 0.0014))
    km = np.where(edge, km + KINDS, km)
    out = bones_in(R, B, j, J, o, hs, legs, hipx, counts)
    sh, hi = B["uarm"][0], B["thigh"][0]
    H = sh[1] - hi[1]
    write(name, out, R, T, km, N, W, counts, smooth_skin, (hi[1] + H * 0.80, 0.034 * sh[0] / 0.17))


def write(name, out, R, T, km, N, W, counts, smooth_skin=None, marked=None, dear=None):
    """three finenesses of a body after what `out` says about its bones, and the file"""
    lods = []
    for n in counts:
        p, ix, k, near = coarse(R, T, km, n, dear if n > 20000 else None)
        lift = np.full(len(p), 0.0012)
        nr = N[near]
        Wn = W[near]
        if smooth_skin is not None:
            flat = np.isin(k, (SHELL, SECOND, GLASS))
            nr = np.where(flat[:, None], smooth_skin[near], nr)
            # A panel looks for shade from above the groove round it, or the groove would run out over it.
            lift = np.where(flat, 0.007, lift)
        k = k % KINDS
        if n > 3000 and marked:
            p, ix, k, nr, Wn = mark(p, ix, k, nr, Wn, R, T, *marked)
            lift = np.concatenate([lift, np.full(len(p) - len(lift), 0.0035)])
        a = shade(p, nr, R, T, lift) if n > 3000 else lods[0][1][cKDTree(lods[0][0]).query(p)[1]]
        four = np.argsort(-Wn, 1)[:, :4]
        held = np.take_along_axis(Wn, four, 1)
        held /= held.sum(1, keepdims=True)
        q = np.floor(held * 255).astype(int)
        q[:, 0] += 255 - q.sum(1)
        lods.append((p, a))
        P16 = np.clip(np.round((p + np.array([1, 0.1, 1])) / 2.2 * 65535), 0, 65535).astype("<u2")
        N8 = np.clip(np.round(nr * 127), -127, 127).astype("i1")
        out += (
            struct.pack("<2i", len(p), len(ix))
            + P16.tobytes()
            + N8.tobytes()
            + np.stack([np.clip(np.round(a * 255), 0, 255), k], 1).astype("u1").tobytes()
            + four.astype("u1").tobytes()
            + q.astype("u1").tobytes()
            + ix.astype("<u2").tobytes()
        )
        assert len(p) < 65536
    open(name + ".manne", "wb").write(out)
