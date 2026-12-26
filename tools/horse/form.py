"""How far any place is from a horse made of `anatomy`, however it is held."""
import numpy as np
from numba import njit, prange
import anatomy

FINE = 8  # pieces between two places of a muscle


def spline(at, fine=FINE):
    """A soft line through the rows of `at`."""
    at = np.asarray(at, float)
    p = np.concatenate([2 * at[:1] - at[1:2], at, 2 * at[-1:] - at[-2:-1]])
    t = np.linspace(0, len(at) - 1, (len(at) - 1) * fine + 1)
    i = np.minimum(t.astype(int), len(at) - 2)
    u = (t - i)[:, None]
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)


def outwards(kind, name, line):
    """Which way is out through the skin, at each place of a line."""
    out = np.zeros_like(line)
    if kind == "core":
        out[:, 0] = 1
        return out
    s = 1 if name.endswith("_l") else -1
    out[:, 0] = s
    # What lies on the back or under the belly looks up or down, as far as it is near the middle.
    if name[:-2] in ("rhomboideus", "longissimus", "gluteus_mid", "trapezius_back", "latissimus", "splenius", "trapezius_neck"):
        out[:, 1] = np.clip((line[:, 1] - (1.42 if line[:, 2].mean() < .4 else 1.30 + (line[:, 2] - .5) * .9)) * 9, 0, 1) * np.clip(1.6 - np.abs(line[:, 0]) * 8, .1, 1.6)
    if name[:-2] in ("rectus", "pectoralis_deep", "gracilis"):
        out[:, 1] = -1.6
    if name[:-2] in ("pectoralis_front",):
        out[:, 2] = 1.5
        out[:, 1] = -.3
    if name[:-2] == "sternocephalicus":
        out[:, 2], out[:, 1] = .9, -.7
    if name[:-2] in ("flexor_carpi", "flexor_inside", "tibialis", "semimembranosus"):
        out[:, 0] = -s if name[:-2] != "semimembranosus" else s * .3
        if name[:-2] == "semimembranosus": out[:, 2] = -1
    if name[:-2] == "semitendinosus":
        out[:, 2] = -.8
    if name[:-2] in ("extensor_carpi", "extensor_long"):
        out[:, 2] = .7
    if name[:-2] in ("gastrocnemius", "ulnaris"):
        out[:, 2] = -.5
    return out / np.linalg.norm(out, axis=1, keepdims=True)


@njit(parallel=True, fastmath=True, cache=True)
def _far(P, first, line, out, wt, seam, mids, reach, start, most, sheet):
    """Distance to the soft union, beginning from `start`."""
    n = len(P)
    d = np.empty(n)
    for i in prange(n):
        x, y, z = P[i]
        got, thick = start[i], 0.
        for m in range(len(seam)):
            dx, dy, dz = x - mids[m, 0], y - mids[m, 1], z - mids[m, 2]
            if reach[m] < 0 or dx * dx + dy * dy + dz * dz > (reach[m] + most) ** 2:
                continue
            if sheet[m]:
                thick += _over(x, y, z, line, wt, first[m], first[m + 1])
                continue
            here = _one(x, y, z, line, out, wt, first[m], first[m + 1])[0]
            k = seam[m]
            h = max(k - abs(got - here), 0.) / k
            got = min(got, here) - h * h * h * k / 6
        d[i] = got - thick
    return d


@njit(fastmath=True, cache=True)
def _over(x, y, z, line, wt, a, b):
    """How much a sheet adds to what lies under it."""
    most = 0.
    for j in range(a, b - 1):
        ex, ey, ez = line[j + 1, 0] - line[j, 0], line[j + 1, 1] - line[j, 1], line[j + 1, 2] - line[j, 2]
        px, py, pz = x - line[j, 0], y - line[j, 1], z - line[j, 2]
        t = min(max((px * ex + py * ey + pz * ez) / (ex * ex + ey * ey + ez * ez + 1e-12), 0.), 1.)
        q = (px - t * ex) ** 2 + (py - t * ey) ** 2 + (pz - t * ez) ** 2
        w = wt[j, 0] * (1 - t) + wt[j + 1, 0] * t
        if q < w * w:
            most = max(most, (wt[j, 1] * (1 - t) + wt[j + 1, 1] * t) * (1 - q / (w * w)) ** 2)
    return most


@njit(fastmath=True, cache=True)
def _one(x, y, z, line, out, wt, a, b):
    best, ba, bt = 1e9, a, 0.
    for j in range(a, b - 1):
        ax, ay, az = line[j]
        ex, ey, ez = line[j + 1, 0] - ax, line[j + 1, 1] - ay, line[j + 1, 2] - az
        px, py, pz = x - ax, y - ay, z - az
        t = (px * ex + py * ey + pz * ez) / (ex * ex + ey * ey + ez * ez + 1e-12)
        t = min(max(t, 0.), 1.)
        qx, qy, qz = px - t * ex, py - t * ey, pz - t * ez
        q = qx * qx + qy * qy + qz * qz
        if q < best:
            best, ba, bt = q, j, t
    j, t = ba, bt
    ex, ey, ez = line[j + 1, 0] - line[j, 0], line[j + 1, 1] - line[j, 1], line[j + 1, 2] - line[j, 2]
    el = np.sqrt(ex * ex + ey * ey + ez * ez) + 1e-9
    ex, ey, ez = ex / el, ey / el, ez / el
    qx, qy, qz = x - line[j, 0] - t * ex * el, y - line[j, 1] - t * ey * el, z - line[j, 2] - t * ez * el
    ox = out[j, 0] * (1 - t) + out[j + 1, 0] * t
    oy = out[j, 1] * (1 - t) + out[j + 1, 1] * t
    oz = out[j, 2] * (1 - t) + out[j + 1, 2] * t
    k = ox * ex + oy * ey + oz * ez
    ox, oy, oz = ox - k * ex, oy - k * ey, oz - k * ez
    ol = np.sqrt(ox * ox + oy * oy + oz * oz) + 1e-9
    ox, oy, oz = ox / ol, oy / ol, oz / ol
    w = wt[j, 0] * (1 - t) + wt[j + 1, 0] * t
    h = wt[j, 1] * (1 - t) + wt[j + 1, 1] * t
    v = qx * ox + qy * oy + qz * oz
    e = qx * ex + qy * ey + qz * ez
    u2 = max(qx * qx + qy * qy + qz * qz - v * v - e * e, 0.)
    s = min(w, h)
    k0 = np.sqrt(u2 / (w * w) + v * v / (h * h) + e * e / (s * s)) + 1e-9
    k1 = np.sqrt(u2 / w ** 4 + v * v / h ** 4 + e * e / s ** 4) + 1e-9
    # Far away the short way to the line is truer than the ellipse's own.
    return k0 * (k0 - 1) / k1, j - a + t


@njit(parallel=True, fastmath=True, cache=True)
def _each(P, first, line, out, wt):
    n, m = len(P), len(first) - 1
    d, t = np.empty((n, m)), np.empty((n, m))
    for i in prange(n):
        for k in range(m):
            d[i, k], t[i, k] = _one(P[i, 0], P[i, 1], P[i, 2], line, out, wt, first[k], first[k + 1])
    return d, t


class Horse:
    """All parts laid out, as it stands."""

    def __init__(self):
        self.joints, self.parts = anatomy.both()
        self.names = list(self.joints)
        self.index = {n: i for i, n in enumerate(self.names)}
        self.rest = np.array([(x, y, z) for _, z, y, x in self.joints.values()], float)
        self.up = np.array([-1 if u is None else self.index[u] for u, *_ in self.joints.values()])
        first, line, out, wt, bone = [0], [], [], [], []
        for name, seam, kind, at in self.parts:
            l = spline([(x, y, z) for _, z, y, x, _, _ in at])
            w = np.maximum(spline([(w, t) for *_, w, t in at]), .003)
            line.append(l); wt.append(w); out.append(outwards(kind, name, l))
            # Between two places it goes with both bones, in shares.
            b = np.zeros((len(l), len(self.names)))
            for j in range(len(l)):
                i, u = divmod(j / FINE, 1)
                i = min(int(i), len(at) - 1); n = min(i + 1, len(at) - 1)
                b[j, self.index[at[i][0]]] += 1 - u
                b[j, self.index[at[n][0]]] += u
            bone.append(b)
            first.append(first[-1] + len(l))
        self.first = np.array(first)
        self.line, self.out, self.wt, self.bone = map(np.concatenate, (line, out, wt, bone))
        self.seam = np.array([p[1] for p in self.parts], float)
        self.sheet = np.array([p[2] == "sheet" for p in self.parts])
        self.muscles = [i for i, p in enumerate(self.parts) if p[2] in ("muscle", "sheet")]

    def places_of(self, m):
        """Each place of a muscle: its bone, where it is, how wide and thick, and which way is out."""
        return [(self.index[bone], x, y, z, wide, thick, *self.out[self.first[m] + j * FINE]) for j, (bone, z, y, x, wide, thick) in enumerate(self.parts[m][3])]

    def duty_of(self, m):
        return next((i + 1 for i, k in enumerate(("down", "swing", "back")) if self.parts[m][0][:-2] in anatomy.DUTY[k]), 0)

    def layout(self, line=None, wt=None):
        line = self.line if line is None else line
        wt = self.wt if wt is None else wt
        a, b = self.first[:-1], self.first[1:]
        mids = np.array([(line[i:j].min(0) + line[i:j].max(0)) / 2 for i, j in zip(a, b)])
        reach = np.array([np.linalg.norm(line[i:j] - c, axis=1).max() + wt[i:j].max() for i, j, c in zip(a, b, mids)])
        return mids, reach

    def far(self, P, start=None, line=None, out=None, wt=None, most=.12, without=None):
        line = self.line if line is None else line
        out = self.out if out is None else out
        wt = self.wt if wt is None else wt
        mids, reach = self.layout(line, wt)
        if without is not None: reach[without] = -9
        start = trunk(P) if start is None else start
        return _far(P, self.first, line, out, wt, self.seam, mids, reach, start, most, self.sheet)

    def each(self, P, line=None, out=None, wt=None, only=None):
        if only is not None: return _each(P, self.first[only:only + 2], self.line, self.out, self.wt)[0][:, 0]
        return _each(P, self.first, self.line if line is None else line, self.out if out is None else out, self.wt if wt is None else wt)


T = np.array(anatomy.TRUNK)
_fine = spline(T, 12)


def trunk(P):
    z = P[:, 2]
    top, low, wide, peak, sq = [np.interp(z, _fine[:, 0], _fine[:, i]) for i in range(1, 6)]
    wide = np.maximum(wide, .01)
    mid = low + (top - low) * peak
    y = P[:, 1] - mid
    h = np.where(y > 0, top - mid, mid - low)
    # Narrow over the withers and the back: a roof more than a barrel.
    a, b = np.abs(P[:, 0]) / wide + 1e-6, np.abs(y) / h + 1e-6
    r = (a ** sq + b ** sq) ** (1 / sq)
    gx = (a / r) ** (sq - 1) / wide
    gy = (b / r) ** (sq - 1) / h
    d = (r - 1) / np.sqrt(gx * gx + gy * gy)
    ends = np.maximum(_fine[0, 0] - z, z - _fine[-1, 0])
    return np.where(ends > 0, np.sqrt(np.maximum(d, 0) ** 2 + ends ** 2), d)
