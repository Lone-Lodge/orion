"""Which panel is where: for every corner, how far in from the rim of each panel it is, in metres."""

import numpy as np
from head import *

SUIT, SHELL, ACCENT, GLOW, METAL = range(5)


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

    def put(name, mat, d, where, also=None):
        if also is not None:
            d = smin(d, also, 0.03)
        P.append((name, mat, np.where(where, d, -0.05)))

    trunk = part == 0
    arm = part == 1
    leg = part == 2
    head = part == 3
    sh = B["uarm"][0]
    W = sh[0]
    ya = sh[1]  # shoulder height, all heights on the trunk go by it and by the hips
    hy = B["thigh"][0][1]
    H = ya - hy
    Y = lambda f: hy + H * f
    front = z > (-0.01)
    # the ribs, front and back in one
    # lowest in the middle, and up along the ribs to the sides
    fr = Y(0.47) + 0.62 * (np.sqrt(np.clip(x - 0.0, 0, 0.3) ** 2 + 0.05**2) - 0.05)
    bk = Y(0.42) + 0.60 * np.clip(x - 0.035, 0, 0.2) + 0.2 * np.clip(0.03 - x, 0, 0.1)
    qz = ss(-0.035, 0.035, z)
    low = fr * qz + bk * (1 - qz)
    neck = np.sqrt((x / 1.12) ** 2 + ((z - (0.018)) / 1.0) ** 2)
    ua = loc(s, B["uarm"])
    r = np.linalg.norm(s - (sh + np.array([0.004, -0.018, -0.004])), axis=1)
    # out to a ring round the shoulder, that leans outwards as the arm does
    ax = nrm(np.array([0.93, -0.12 + 0.0, 0.0]))
    side = (s - sh) @ ax
    ribs = smn(y - low, -(side + 0.034) + 0.0, neck + np.maximum(Y(0.97) - y, 0) * 0.8 - 0.082, k=0.03)
    put("ribs", SHELL, ribs, (y > Y(0.3)) & ~head)
    # small of the back, two on each side of the spine
    # the hips
    hip = B["thigh"][0]
    crease = (s - (hip + np.array([0.0, 0.018, 0.0]))) @ nrm(np.array([-0.62, 1, 0.0]))
    creaseb = (s - (hip + np.array([0.0, -0.052, 0.0]))) @ nrm(np.array([-0.35, 1, 0.0]))
    q = ss(-0.07, 0.05, z + 0.0)
    cut = crease
    top = Y(0.135) - 0.16 * x * (z > 0) - y + 0.10 * np.clip(-z, 0, 0.1)
    put(
        "hips",
        SHELL,
        smn(top + 0.0, cut, 0.128 - x, k=0.03),
        (y > hy - 0.16) & (y < Y(0.4)) & (part != 1) & (z > -0.0),
    )
    put(
        "back",
        SHELL,
        smn(Y(0.24) - y, (y - Y(-0.02)) * 0.9 + 0.040 - x * 0.8, y - Y(0.035), k=0.03),
        (y > hy - 0.1) & (y < Y(0.4)) & (z < -0.03) & (part != 1),
    )
    # the shoulder cap
    dc = s - (sh + np.array([0.030, 0.018, -0.002]))
    e1 = nrm(np.array([0.80, -0.60, 0]))
    e2 = np.array([0, 0, 1.0])
    put(
        "cap",
        SHELL,
        0.078
        - np.sqrt(
            (dc @ e1 / 1.12) ** 2 + (dc @ e2) ** 2 + (0.35 * np.minimum(dc @ nrm(np.array([0.6, 0.8, 0])), 0)) ** 2
        ),
        (side > -0.05) & (ua[:, 1] > -0.6 * B["uarm"][2]),
    )
    # upper arm
    lu = B["uarm"][2]
    t = -ua[:, 1]
    a = np.hypot(ua[:, 0], ua[:, 2])
    cz = ua[:, 2] / np.maximum(a, 1e-6)
    cx = ua[:, 0] / np.maximum(a, 1e-6)
    put(
        "uarm",
        SHELL,
        np.minimum(t - (0.098 + 0.012 * cx), lu * 0.835 - 0.026 * cz - t),
        arm & (t > 0.06) & (t < lu + 0.02),
        np.arccos(np.clip(-cx, -1, 1)) * a - (0.030 + 0.02 * ss(lu * 0.45, lu * 0.8, t)),
    )
    lf = B["farm"][2]
    fa = loc(s, B["farm"])
    t = -fa[:, 1]
    a = np.hypot(fa[:, 0], fa[:, 2])
    cz = fa[:, 2] / np.maximum(a, 1e-6)
    cx = fa[:, 0] / np.maximum(a, 1e-6)
    put(
        "farm",
        SHELL,
        np.minimum(t - (0.040 + 0.030 * cz), lf - 0.021 - t),
        arm & (t > -0.05) & (t < lf),
        np.arccos(np.clip(-cx * 0.9 + 0.43 * cz, -1, 1)) * a - 0.020,
    )
    # back of the hand
    ha = loc(s, B["hand"])
    t = -ha[:, 1]
    bx = ha[:, 0]
    put(
        "hand",
        SHELL,
        smn(t - 0.016, 0.092 - 0.25 * abs(ha[:, 2]) - t, 0.036 - abs(ha[:, 2] - 0.002), k=0.018),
        arm & (t > -0.01) & (ha[:, 0] > 0.002),
    )
    put(
        "cuff",
        ACCENT,
        np.minimum(-fa[:, 1] - (lf - 0.0165), lf - 0.0075 + fa[:, 1]),
        arm & (-fa[:, 1] > 0) & (-fa[:, 1] < lf + 0.02),
    )
    # thigh, knee, shin
    lt = B["thigh"][2]
    th = loc(s, B["thigh"])
    t = -th[:, 1]
    a = np.hypot(th[:, 0], th[:, 2] + 0.0)
    cz = th[:, 2] / np.maximum(a, 1e-6)
    cx = th[:, 0] / np.maximum(a, 1e-6)
    top = (crease * -1 - 0.012) * q + (creaseb * -1 - 0.012) * (1 - q)
    put(
        "thigh",
        SHELL,
        np.minimum(top, lt - 0.082 + 0.0 * cz + 0.030 * np.clip(-cz, 0, 1) * -1 - t),
        (part != 1) & (t > -0.08) & (t < lt),
        np.arccos(np.clip(-cx * 0.94 - 0.34 * cz, -1, 1)) * a - (0.050 + 0.02 * ss(lt * 0.9, lt * 0.5, t)),
    )
    kn = B["shin"][0]
    sn = loc(s, B["shin"])
    dk = np.sqrt(((sn[:, 0] + 0.002) / 0.041) ** 2 + ((sn[:, 1] - 0.006) / 0.057) ** 2)
    put("knee", SHELL, (1 - dk) * 0.045, leg & (sn[:, 2] > 0.0))
    ls = B["shin"][2]
    t = -sn[:, 1]
    a = np.hypot(sn[:, 0], sn[:, 2])
    cz = sn[:, 2] / np.maximum(a, 1e-6)
    put(
        "shin",
        SHELL,
        np.minimum(t - (0.066 + 0.012 * np.clip(cz, 0, 1) - 0.004), ls - 0.055 - t + 0.0 * cz),
        leg & (t > 0) & (t < ls),
        np.arccos(np.clip(-(sn[:, 0] / np.maximum(a, 1e-6)) * 0.5 - 0.866 * cz, -1, 1)) * a
        - (0.022 + 0.012 * ss(ls * 0.4, ls * 0.8, t)),
    )
    # shoe: heel and toes apart, so that it bends
    fo = loc(s, B["foot"])
    ball = j["l-toe-2-1"]
    bz = (ball - B["foot"][0]) @ B["foot"][1][:, 2]
    fz = fo[:, 2] + 0.25 * fo[:, 0]
    put("shoe", SHELL, smn(-(fo[:, 1] + 0.012), s[:, 1] - 0.016, k=0.012), leg & (s[:, 1] < B["foot"][0][1] + 0.02))
    # head
    p = (s - o) / hs
    line = p[:, 1] - (0.012 + (0.045 - p[:, 2]) * 0.62)
    rim = p[:, 2] - (
        0.008 + 0.9 * np.clip(p[:, 1] - 0.150, 0, 0.1) ** 1.0 * 1.0 + 0.10 * (0.10 - np.minimum(p[:, 1], 0.10))
    )
    put("mask", SHELL, smin((line - 0.004) * hs, rim * hs, 0.02), head)
    put("skull", SHELL, smin((line - 0.006) * hs, (-rim - 0.0085) * hs, 0.02), head)
    # joints with an axle to see
    for b, w, rr in ((fa, 1, 0.0205), (sn, 1, 0.026)):
        d = np.hypot(b[:, 1], b[:, 2] - (0.0))
        put("axle", METAL, rr - d, (arm if rr < 0.022 else leg) & (b[:, 0] > 0.01))
    return P


def seams(v, part, B, j, o, hs):
    """how far it is to the nearest line cut in a panel"""
    s = v.copy()
    s[:, 0] = abs(s[:, 0])
    x, y, z = s.T
    out = []

    def cut(d, where):
        out.append((d, where))

    trunk = part == 0
    leg = part == 2
    head = part == 3
    arm = part == 1
    sh = B["uarm"][0]
    hy = B["thigh"][0][1]
    H = sh[1] - hy
    Y = lambda f: hy + H * f
    cut(z - (0.0 + 0.10 * (y - Y(0.8))), (part == 0) & (y > Y(0.3)) & (y < Y(1.3)))  # along the side
    cut(y - (Y(0.655) + 0.35 * (np.sqrt(x**2 + 0.03**2) - 0.03)), trunk & (z > 0.0))  # under the chest
    cut(x - (0.032 + 0.10 * (y - Y(0.45))), trunk & (z < -0.02) & (y > Y(0.42)))  # along the back
    th = loc(s, B["thigh"])
    lt = B["thigh"][2]
    cut(th[:, 2] - 0.0, leg & (th[:, 1] > -lt + 0.02) & (th[:, 0] > 0))
    sn = loc(s, B["shin"])
    cut(sn[:, 2] + 0.004, leg & (-sn[:, 1] > 0.03))
    fa = loc(s, B["farm"])
    cut(-fa[:, 1] - B["farm"][2] * 0.70, arm & (-fa[:, 1] > 0) & (-fa[:, 1] < B["farm"][2]))
    fo = loc(s, B["foot"])
    cut(
        fo[:, 2] + 0.25 * fo[:, 0] - (j["l-toe-2-1"] - B["foot"][0]) @ B["foot"][1][:, 2],
        leg & (s[:, 1] < 0.09) & (s[:, 2] > B["foot"][0][2] + 0.05),
    )
    return out
