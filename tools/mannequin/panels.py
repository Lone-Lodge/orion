"""Which panel is where: for every corner, how far in from the rim of each panel it is, in metres."""

import numpy as np
from head import *

from scipy.interpolate import PchipInterpolator

SUIT, SHELL, ACCENT, GLOW, METAL, RUBBER, SECOND, GLASS, EMBER = range(9)
KINDS = 9  # the rounded edges of a panel are counted again after these, for they shine in their own way


def curve(*at):
    """a calm line through (x, y), as flat beyond its ends as at them"""
    x, y = np.array(at, float).T
    c = PchipInterpolator(x, y)
    return lambda q: c(np.clip(q, x[0], x[-1]))


def frame(y, x=None, z=None):
    y = nrm(np.array(y, float))
    if x is not None:
        x = np.array(x, float)
        x = nrm(x - y * (x @ y))
        z = np.cross(x, y)
    else:
        z = np.array(z, float)
        z = nrm(z - y * (z @ y))
        x = np.cross(y, z)
    return np.stack([x, y, z], 1)  # columns


def bones_of(j):
    """name -> (place, frame, length), the left side; how each is turned when it stands at rest is no turn at all"""
    J = lambda k: np.array(j[k])
    B = {}
    sh, el, wr = J("l-shoulder"), J("l-elbow"), J("l-hand")
    u = nrm(el - sh)
    f = nrm(wr - el)
    hx = nrm(np.cross(f, u))
    kn = (J("l-finger-2-1") + J("l-finger-3-1") + J("l-finger-4-1") + J("l-finger-5-1")) / 4
    h = nrm(kn - wr)
    thumbside = nrm(J("l-finger-2-1") - J("l-finger-5-1"))
    B["uarm"] = (sh, frame(-u, x=hx), np.linalg.norm(el - sh))
    B["farm"] = (el, frame(-f, x=hx), np.linalg.norm(wr - el))
    B["hand"] = (wr, frame(-h, z=thumbside), np.linalg.norm(J("l-finger-3-4") - wr))
    hi, k, a = J("l-upper-leg"), J("l-knee"), J("l-ankle")
    toe = J("l-toe-2-1")
    yaw = nrm((toe - a) * [1, 0, 1])
    x = nrm(np.cross([0, 1, 0], yaw))
    B["thigh"] = (hi, frame(hi - k, x=x), np.linalg.norm(k - hi))
    B["shin"] = (k, frame(k - a, x=x), np.linalg.norm(a - k))
    B["foot"] = (a, frame([0, 1, 0], z=yaw), a[1])
    return B


def loc(v, b):
    return (v - b[0]) @ b[1]


def smn(*a, k=0.02):
    r = a[0]
    for x in a[1:]:
        r = smin(r, x, k)
    return r


def panels(v, part, B, j, o, hs, sex):
    """for every corner: how many metres in from the rim of a panel it is, and which"""
    s = v.copy()
    s[:, 0] = abs(s[:, 0])
    x, y, z = s.T
    P = []
    gap = 0.0042  # from a rim to the middle of the list between two panels

    def put(name, mat, d, where):
        P.append((name, mat, np.where(where, d, -0.05)))

    arm = part == 1
    leg = part == 2
    head = part == 3
    sh = B["uarm"][0]
    hy = B["thigh"][0][1]
    H = sh[1] - hy
    W = sh[0] / 0.17
    f = (y - hy) / H  # 0 at the hips and 1 at the shoulders
    ang = np.degrees(np.arctan2(x, z - 0.005))  # round the trunk: 0 ahead, 180 behind
    ua = loc(s, B["uarm"])
    side = (s - sh) @ nrm(np.array([0.95, -0.16, 0.0]))
    trunk = (part != 1) & ~head
    round_ = 0.125 * W * np.pi / 180  # metres of a degree
    # A keel from the collar down to the navel, that carries the mark.
    keel = curve(
        (0.26, -0.004), (0.36, 0.011), (0.50, 0.021), (0.64, 0.032), (0.80, 0.049), (0.92, 0.047), (1.06, 0.040)
    )
    k = keel(f) * W - x
    neck = np.sqrt((x / 1.10) ** 2 + (z - 0.018) ** 2) + np.maximum(0.99 - f, 0) * H * 0.75 - 0.074 * W
    put("keel", SECOND, smn(k - gap, neck, (0.985 - f) * H, k=0.012), trunk & (z > 0.02) & (f > 0.1))
    # The ribs, front and back in one: from the keel up along the ribs, and down to the spine again.
    low = curve(
        (0, 0.47), (12, 0.50), (30, 0.57), (55, 0.66), (85, 0.725), (110, 0.70), (140, 0.60), (165, 0.50), (180, 0.46)
    )
    spine = x - 0.0135
    mid = np.where(z > 0, -k - gap, spine - gap)
    put("ribs", SHELL, smn((f - low(ang)) * H, -(side + 0.030), neck, mid, k=0.012), trunk & (f > 0.3))
    # Two plates on each side of the belly, as swept as the ribs, and open flanks.
    flank = (curve((0.1, 66), (0.35, 58), (0.6, 70), (0.7, 92))(f) - ang) * round_
    one = curve((0, 0.335), (15, 0.365), (40, 0.45), (70, 0.56))
    two = curve((0, 0.235), (15, 0.255), (40, 0.32), (70, 0.41))
    front = trunk & (z > -0.04) & (f > 0.05) & (f < 0.8)
    put("belly", SHELL, smn((low(ang) - f) * H - 2 * gap, (f - one(ang)) * H, flank, -k - gap, k=0.014), front)
    put("lap", SHELL, smn((one(ang) - f) * H - 2 * gap, (f - two(ang)) * H, flank, -k - gap, k=0.014), front)
    # The spine, and the small of the back on each side of it.
    back = trunk & (z < 0.03)
    put("spine", SECOND, smn(0.0135 - gap - x, (1.0 - f) * H, (f - 0.50) * H, k=0.006), back)
    put("tail", SECOND, smn(0.0135 - gap - x, (0.48 - f) * H, (f - 0.19) * H, k=0.006), back)
    behind = (ang - curve((0.1, 108), (0.35, 118), (0.6, 112))(f)) * round_
    put(
        "loin",
        SHELL,
        smn((low(ang) - f) * H - 2 * gap, (f - 0.20 + (ang - 180) * 0.0010) * H, behind, spine - gap, k=0.014),
        back & (f > 0.0),
    )
    # The hips: a plate ahead, swept as those of the belly, and one behind.
    hip = B["thigh"][0]
    crease = (s - (hip + np.array([0.0, 0.016, 0.0]))) @ nrm(np.array([-0.62, 1, 0.0]))
    creaseb = (s - (hip + np.array([0.0, -0.052, 0.0]))) @ nrm(np.array([-0.35, 1, 0.0]))
    q = ss(-0.07, 0.05, z)
    crest = curve((0, 0.150), (15, 0.165), (40, 0.225), (70, 0.30))
    put(
        "hips",
        SHELL,
        smn((crest(ang) - f) * H, crease - 0.011, (72 - ang) * round_, k=0.02),
        (f > -0.35) & (f < 0.5) & (part != 1) & (z > -0.04),
    )
    put(
        "back",
        SHELL,
        smn((0.125 - f) * H + 0.10 * x, y - hy + 0.040 + 0.02 - x * 0.55, (ang - 112) * round_, k=0.02),
        (f > -0.2) & (f < 0.4) & (z < 0.0) & (part != 1),
    )
    # The shoulder: from the ring round it out to a slanting line over the arm.
    lu = B["uarm"][2]
    t = -ua[:, 1]
    a = np.hypot(ua[:, 0], ua[:, 2])
    cz = ua[:, 2] / np.maximum(a, 1e-6)
    cx = ua[:, 0] / np.maximum(a, 1e-6)
    edge = 0.052 + 0.046 * cx + 0.012 * cz
    put(
        "cap",
        SHELL,
        smn(side + 0.030 - 2 * gap, edge - t, k=0.012),
        (side > -0.06) & (t < 0.6 * lu) & (a < 0.12) & ((y > sh[1] - 0.07) | arm),
    )
    pit = np.arccos(np.clip(-cx, -1, 1)) * a - curve((0.0, 0.050), (0.45, 0.022), (0.7, -0.010))(t / lu)
    put(
        "uarm",
        SHELL,
        smn(t - edge - 2 * gap, lu * 0.80 - 0.030 * cz - t, pit, k=0.010),
        (part != 2) & ~head & (a < 0.10) & (t < lu + 0.02),
    )
    # The forearm: a shell above, and a darker one under it.
    lf = B["farm"][2]
    fa = loc(s, B["farm"])
    t = -fa[:, 1]
    a = np.hypot(fa[:, 0], fa[:, 2])
    turn = np.degrees(np.arctan2(fa[:, 2], fa[:, 0]))  # 0 out from the body, 90 where the thumb is
    turn = (turn + 30 + 40 * t / lf + 180) % 360 - 180
    ends = np.minimum(t - (0.036 + 0.034 * fa[:, 2] / np.maximum(a, 1e-6)), lf - 0.026 - t)
    half = (96 - abs(turn)) * a * np.pi / 180
    fore = arm & (t > -0.05) & (t < lf + 0.01)
    put("farm", SHELL, smn(ends, half - gap, k=0.012), fore)
    put("under", SECOND, smn(ends - 0.004, -half - gap, k=0.012), fore)
    put("cuff", ACCENT, np.minimum(t - (lf - 0.0165), lf - 0.0125 - t), arm & (t > 0) & (t < lf + 0.02))
    # The back of the hand, and a small plate on each bone of the fingers.
    ha = loc(s, B["hand"])
    t = -ha[:, 1]
    put(
        "hand",
        SHELL,
        smn(t - 0.012, 0.081 - 0.22 * abs(ha[:, 2]) - t, 0.034 - abs(ha[:, 2] - 0.002), k=0.012),
        arm & (t > -0.01) & (t < 0.12) & (ha[:, 0] > 0.0),
    )
    for i in range(3):
        d = np.full(len(s), -0.05)
        for n in (2, 3, 4, 5):
            p0, p1 = np.array(j[f"l-finger-{n}-{i + 1}"]), np.array(j[f"l-finger-{n}-{i + 2}"])
            way = nrm(p1 - p0)
            up = nrm(B["hand"][1][:, 0] - way * (B["hand"][1][:, 0] @ way))
            c = s - p0
            l = c @ way
            u = c @ up
            w = c @ np.cross(way, up)
            r = np.linalg.norm(c - l[:, None] * way, axis=1)
            long = np.linalg.norm(p1 - p0)
            here = (r < 0.014) & (u > 0) & (l > -0.01) & (l < long + 0.012)
            d = np.where(here, np.maximum(d, smn(l - 0.0055, long - 0.0030 - l, 0.0060 - abs(w), k=0.004)), d)
        put(f"finger{i}", SECOND, d, arm)
    # The thigh: a shell ahead and out, a darker one behind, and cloth on the inside.
    lt = B["thigh"][2]
    th = loc(s, B["thigh"])
    t = -th[:, 1]
    a = np.hypot(th[:, 0], th[:, 2])
    turn = np.degrees(np.arctan2(th[:, 0], th[:, 2]))  # 0 ahead, 90 out from the body
    turn = turn - 24 * (t / lt - 0.5)
    deg = a * np.pi / 180
    top = (-crease - 0.019) * q + (-creaseb - 0.012) * (1 - q)
    on = (part != 1) & (t > -0.12) & (t < lt)
    put("thigh", SHELL, smn(top, lt - 0.068 - t, (turn + 62) * deg, (128 - turn) * deg, k=0.014), on)
    out = np.where(turn < -90, turn + 360, turn)
    put("ham", SECOND, smn(top, lt - 0.085 - t, (out - 128) * deg - 2 * gap, (222 - out) * deg, k=0.014), on)
    # The knee is a shield, and the shin a shell with the calf behind it.
    sn = loc(s, B["shin"])
    dk = np.sqrt(
        ((sn[:, 0] + 0.002) / (0.041 - 0.10 * np.clip(-sn[:, 1], 0, 0.1))) ** 2 + ((sn[:, 1] - 0.004) / 0.056) ** 2
    )
    put("knee", SHELL, (1 - dk) * 0.042, leg & (sn[:, 2] > 0.0) & (abs(sn[:, 1]) < 0.12))
    ls = B["shin"][2]
    t = -sn[:, 1]
    a = np.hypot(sn[:, 0], sn[:, 2])
    turn = abs(np.degrees(np.arctan2(sn[:, 0], sn[:, 2])))
    deg = a * np.pi / 180
    wide = curve((0, 84), (0.35, 88), (0.7, 108), (1, 128))(t / ls)
    on = leg & (t > 0) & (t < ls)
    put(
        "shin",
        SHELL,
        smn(t - (0.075 - 0.018 * np.clip((turn - 20) / 60, 0, 1)), ls - 0.050 - t, (wide - turn) * deg, k=0.014),
        on,
    )
    put("calf", SECOND, smn(t - 0.070, ls * 0.70 - t, (turn - wide) * deg - 2 * gap, k=0.016), on)
    # A shoe: a heel, and the rest over the foot, on a sole.
    fo = loc(s, B["foot"])
    sole = s[:, 1] - 0.016
    low = leg & (s[:, 1] < B["foot"][0][1] + 0.045)
    heel = fo[:, 2] + 0.9 * (fo[:, 1] + 0.05) - 0.012
    put("shoe", SHELL, smn(0.016 - fo[:, 1] - 0.45 * np.clip(fo[:, 2] - 0.02, 0, 0.1), sole, heel - gap, k=0.010), low)
    put("heel", SECOND, smn(0.020 - fo[:, 1], sole, -heel - gap, k=0.010), low)
    # The head: a calm face with a band of dark glass, and a shell behind it.
    p = (s - o) / hs
    line = p[:, 1] - (0.012 + (0.045 - p[:, 2]) * 0.62)
    phi = np.degrees(np.arctan2(p[:, 0], p[:, 2] + 0.012))
    rim = p[:, 2] + 0.022 - 0.55 * np.clip(p[:, 1] - 0.10, 0, 0.12) + 0.12 * np.clip(0.10 - p[:, 1], 0, 0.1)
    top = curve((0, 0.1060), (14, 0.1085), (34, 0.1155), (65, 0.1290), (92, 0.141))(phi)
    under = curve((0, 0.0700), (14, 0.0765), (34, 0.0885), (65, 0.1130), (92, 0.137))(phi)
    glass = np.minimum(top - p[:, 1], p[:, 1] - under)
    put("glass", GLASS, glass * hs, head & (phi < 100))
    put("mask", SHELL, smn((line - 0.004) * hs, (rim - gap) * hs, (-glass - 0.0068) * hs, k=0.006), head)
    put("skull", SHELL, smn((line - 0.004) * hs, (-rim - gap) * hs, k=0.012), head)
    return P


def seams(v, part, B, j, o, hs):
    """how far it is to the nearest line cut in a panel"""
    s = v.copy()
    s[:, 0] = abs(s[:, 0])
    x, y, z = s.T
    out = []
    leg = part == 2
    arm = part == 1
    sh = B["uarm"][0]
    hy = B["thigh"][0][1]
    H = sh[1] - hy
    f = (y - hy) / H
    out.append((z + 0.012 - 0.10 * (f - 0.8), (part == 0) & (f > 0.5)))  # over the shoulder and down the side
    for a in (0.58, 0.67, 0.76, 0.85, 0.28, 0.38):  # the spine
        out.append((y - (hy + H * a), (part == 0) & (z < -0.02) & (x < 0.012)))
    fa = loc(s, B["farm"])
    out.append((-fa[:, 1] - B["farm"][2] * 0.74, arm & (-fa[:, 1] > 0) & (-fa[:, 1] < B["farm"][2])))
    fo = loc(s, B["foot"])
    ball = (j["l-toe-2-1"] - B["foot"][0]) @ B["foot"][1][:, 2]
    out.append((fo[:, 2] + 0.25 * fo[:, 0] - ball, leg & (y < 0.09) & (z > B["foot"][0][2] + 0.05)))
    return out
