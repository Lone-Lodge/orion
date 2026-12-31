"""The skin over an animal: a net over the soft union of all its parts."""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from form import Horse, trunk
from anatomy import FACE
import anatomy

STEP = .009


def mix(a, b, x):
    x = np.clip(x, 0, 1); x = x * x * (3 - 2 * x)
    return a + (b - a) * x


def hoof(P, coronet, ahead, wide):
    """A hoof under its coronet: a wall that leans 50 degrees before and stands wider on the ground."""
    x, y, z = (P - coronet).T
    y = P[:, 1]
    down = np.clip(1 - y / .105, 0, 1.05)
    front, rear = .036 + .050 * down, -.052 - .008 * down
    c, r = (front + rear) / 2 + ahead, (front - rear) / 2
    w = wide * (.84 + .22 * down)
    zz = (z - c) / r
    # Blunt at the toe, narrower at the heels.
    a = np.sqrt((x / (w * np.where(zz < 0, 1 - .16 * zz * zz, 1))) ** 2 + zz ** 2) + 1e-6
    d = (a - 1) * np.minimum(w, r)
    return np.maximum(np.maximum(d, y - .108 + .25 * np.maximum(-(z + .0), 0)), -y)


def paw(P, coronet, ahead, wide):
    """Four toes and a pad."""
    d = np.full(len(P), 9.)
    for x, z, r in ((-.62, .052, .030), (-.24, .085, .034), (.24, .085, .034), (.62, .052, .030), (0, .0, .055)):
        q = (P - [coronet[0] + x * wide, .036, coronet[2] + z]) / [1, .95, 1.35]
        e = np.linalg.norm(q, axis=1) - r
        h = np.maximum(.02 - np.abs(d - e), 0) / .02
        d = np.minimum(d, e) - h ** 3 * .02 / 6
    return np.maximum(d, -P[:, 1])


def fur(P):
    """Tufts that lie backwards and down, longest on the neck, the back and the tail."""
    from figures import noise
    q = np.stack([P[:, 0] * 34, P[:, 1] * 26 + P[:, 2] * 12, P[:, 2] * 11 - P[:, 1] * 8], 1)
    tuft = noise(q) * .65 + noise(q * 2.1 + 5) * .35
    long = mix(0, 1, (P[:, 1] - .78) / .35) * (1 - .8 * mix(0, 1, (P[:, 2] - FACE[0] - .10) / .12))
    long = np.maximum(long, mix(0, 1, (-.78 - P[:, 2]) / .06))
    return anatomy.FUR * long * tuft


def dock(horse):
    return next(i for i, p in enumerate(horse.parts) if p[0] == "dock")


def far(P, horse):
    # The tail is laid on last, or skin would be drawn from it to the thighs.
    d = horse.far(P, without=dock(horse))
    near = P[:, 1] < .14
    for n in ("hoof_l", "hoof_r", "hhoof_l", "hhoof_r"):
        c = horse.rest[horse.index[n]]
        k = near & (np.abs(P[:, 2] - c[2]) < .2) & (np.abs(P[:, 0] - c[0]) < .12)
        e = (paw if anatomy.PAWS else hoof)(P[k], c, .004, (.062 if n[1] == "o" else .057) * anatomy.HOOF)
        d[k] = np.maximum(np.minimum(d[k], e), -P[k, 1])
    if anatomy.FUR: d = d - fur(P)
    return d


def net(d, low, step):
    """A net over where `d` is 0: one corner in each cell it goes through."""
    inside = d < 0
    c = np.array(d.shape) - 1
    many = sum(inside[i:i + c[0], j:j + c[1], k:k + c[2]].astype(int) for i in (0, 1) for j in (0, 1) for k in (0, 1))
    here = (many > 0) & (many < 8)
    cell = np.argwhere(here)
    number = -np.ones(c, int); number[here] = np.arange(len(cell))
    total, times = np.zeros((len(cell), 3)), np.zeros(len(cell))
    corner = [np.array((i, j, k)) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for a in corner:
        for ax in range(3):
            if a[ax]: continue
            b = a.copy(); b[ax] = 1
            p, q = cell + a, cell + b
            u, v = d[tuple(p.T)], d[tuple(q.T)]
            x = (u < 0) != (v < 0)
            t = u[x] / (u[x] - v[x])
            total[x] += a + t[:, None] * (b - a); times[x] += 1
    v = low + step * (cell + total / times[:, None])
    faces = []
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        lo, hi = [slice(None)] * 3, [slice(None)] * 3
        lo[ax], hi[ax] = slice(None, -1), slice(1, None)
        e = np.argwhere(inside[tuple(lo)] != inside[tuple(hi)])
        e = e[(e[:, u] > 0) & (e[:, w] > 0) & (e[:, u] < c[u]) & (e[:, w] < c[w])]
        E = np.eye(3, dtype=int)
        q = np.stack([number[tuple((e - i * E[u] - j * E[w]).T)] for i, j in ((1, 1), (0, 1), (0, 0), (1, 0))], 1)
        back = ~inside[tuple(e.T)]
        q[back] = q[back][:, ::-1]
        faces.append(q)
    return v, np.concatenate(faces)


def closed(d, low, step, by):
    """The same, but that skin is stretched over hollows narrower than twice `by`."""
    v, _ = net(d - by, low, step)
    near = (d > -2.5 * step) & (d < by)
    q = low + step * np.argwhere(near)
    away, _ = cKDTree(v).query(q, workers=-1)
    out = d.copy()
    # Between the skin over the hollow and what lies under it, whichever is farther out.
    out[near] = np.minimum(d[near], by - away)
    return out


def grid(horse, step=STEP):
    low, high = np.array([-.40, -.04, -1.10]), np.array([.40, 2.30, 1.66])
    n = np.ceil((high - low) / step).astype(int)
    n[0] = 2 * int(round(.40 / step)) + 1
    low[0] = -(n[0] // 2) * step
    # One half is worked out and laid on the other side too.
    half = n[0] // 2
    ax = [low[i] + step * np.arange(n[i]) for i in range(3)]
    ax[0] = ax[0][half:]
    P = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
    d = np.concatenate([far(p, horse) for p in np.array_split(P, 8)]).reshape(half + 1, n[1], n[2])
    d = np.concatenate([d[:0:-1], d])
    y = ax[1][None, :, None]
    z = ax[2][None, None, :]
    face = mix(0, 1, (z - FACE[0] + .55 * (y - FACE[1])) / .12)
    wide, tight = closed(d, low, step, .048), closed(d, low, step, .022)
    high_up = mix(0, 1, (y - .50) / .16)
    d = d * face + (1 - face) * (tight + (wide - tight) * high_up)
    # Between the thighs there is air, high up, and no skin from one to the other.
    x = np.abs(low[0] + step * np.arange(n[0]))[:, None, None]
    slot = np.minimum(np.minimum(.014 - x, (1.17 - y) * .6), (-.43 - .5 * np.maximum(y - 1., 0) - z) * .6)
    h = np.maximum(.03 - np.abs(d - slot), 0) / .03
    d = np.maximum(d, slot) + h ** 3 * .03 / 6
    e = np.full(len(P), 1.)
    k = np.flatnonzero((P[:, 2] < -.5) & (P[:, 1] > .55) & (P[:, 0] < .15))
    e[k] = horse.each(P[k], only=dock(horse))
    e = e.reshape(half + 1, n[1], n[2])
    e = np.concatenate([e[:0:-1], e])
    h = np.maximum(.02 - np.abs(d - e), 0) / .02
    d = np.minimum(d, e) - h ** 3 * .02 / 6
    # Fat and skin lie over it all: thick on the trunk, thin on the legs and the head.
    thick = ndimage.gaussian_filter(d, .0085 / step)
    thin = ndimage.gaussian_filter(d, .0035 / step)
    share = mix(0, 1, (y - .62) / .3) * mix(1, 0, (z - FACE[0] + .55 * (y - FACE[1])) / .12)
    return low, thin * (1 - share) + thick * share


def facing(d, low, step, v):
    g = np.stack(np.gradient(ndimage.gaussian_filter(d, .6)), 0)
    n = np.stack([ndimage.map_coordinates(g[i], ((v - low) / step).T, order=1) for i in range(3)], 1)
    return n / np.linalg.norm(n, axis=1, keepdims=True)
