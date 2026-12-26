"""The skin over a horse: a net over the soft union of all its parts, and the head."""
import sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
import igl
import trimesh
from form import Horse, trunk

STEP = .009


def mix(a, b, x):
    x = np.clip(x, 0, 1); x = x * x * (3 - 2 * x)
    return a + (b - a) * x


class Head:
    """`horse_head` from Poly Haven (CC0): the left half on both sides, turned and made larger."""
    size, tilt, poll = 3.2, np.radians(13), np.array([0, .392, .083])
    at = np.array([0, 1.955, 1.10])

    def __init__(self, file):
        m = trimesh.load(file, force="mesh")
        self.v, self.f = np.asarray(m.vertices, float), np.asarray(m.faces, np.int64)
        p, _ = trimesh.sample.sample_surface_even(m, 700000, seed=1)
        self.tree = cKDTree(p[(p[:, 0] > -.004) & (p[:, 2] > .02) & (p[:, 1] > .2)])

    def back(self, P):
        q = (P - self.at) / self.size
        c, s = np.cos(-self.tilt), np.sin(-self.tilt)
        y, z = q[:, 1] * c - q[:, 2] * s, q[:, 1] * s + q[:, 2] * c
        return np.stack([np.abs(q[:, 0]), y, z], 1) + self.poll

    def far(self, P):
        q = self.back(P)
        d, _ = self.tree.query(q, workers=-1)
        side = igl.fast_winding_number(self.v, self.f, q)
        far = np.where(side > .5, -d, d)
        # An ear is thinner than the net is fine: a little is laid on it.
        far -= .0017 * mix(0, 1, (q[:, 1] - .394) / .008)
        # The lock of hair on its brow is taken off. Ours is of hair.
        brow = ((q[:, 2] - .149) * .020 + (q[:, 1] - .3725) * .049) / .053
        far = np.maximum(far, np.where(q[:, 0] < .021, brow - np.maximum(q[:, 0] - .014, 0) * 1.5, -1))
        # Only what is before the throat and the ears.
        cut = -(q[:, 2] - .083 + (.392 - q[:, 1]) * .10) 
        h = np.maximum(.012 - np.abs(far - cut), 0) / .012
        return (np.maximum(far, cut) + h ** 3 * .012 / 6) * self.size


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


def dock(horse):
    return next(i for i, p in enumerate(horse.parts) if p[0] == "dock")


def far(P, horse, head):
    # The tail is laid on last, or skin would be drawn from it to the thighs.
    d = horse.far(P, without=dock(horse))
    near = P[:, 1] < .14
    for n in ("hoof_l", "hoof_r", "hhoof_l", "hhoof_r"):
        c = horse.rest[horse.index[n]]
        k = near & (np.abs(P[:, 2] - c[2]) < .2) & (np.abs(P[:, 0] - c[0]) < .12)
        e = hoof(P[k], c, .004, .062 if n[1] == "o" else .057)
        d[k] = np.maximum(np.minimum(d[k], e), -P[k, 1])
    k = (P[:, 2] > .98) & (P[:, 1] > 1.25)
    if head is not None:
        e = head.far(P[k])
        s = .05
        h = np.maximum(s - np.abs(d[k] - e), 0) / s
        d[k] = np.minimum(d[k], e) - h ** 3 * s / 6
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


def grid(horse, head, step=STEP):
    low, high = np.array([-.40, -.04, -1.06]), np.array([.40, 2.20, 1.62])
    n = np.ceil((high - low) / step).astype(int)
    n[0] = 2 * int(round(.40 / step)) + 1
    low[0] = -(n[0] // 2) * step
    # One half is worked out and laid on the other side too.
    half = n[0] // 2
    ax = [low[i] + step * np.arange(n[i]) for i in range(3)]
    ax[0] = ax[0][half:]
    P = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
    d = np.concatenate([far(p, horse, head) for p in np.array_split(P, 8)]).reshape(half + 1, n[1], n[2])
    d = np.concatenate([d[:0:-1], d])
    y = ax[1][None, :, None]
    z = ax[2][None, None, :]
    face = mix(0, 1, (z + .55 * (y - 1.9) - 1.0) / .12)
    wide, tight = closed(d, low, step, .048), closed(d, low, step, .022)
    high_up = mix(0, 1, (y - .50) / .16)
    d = d * face + (1 - face) * (tight + (wide - tight) * high_up)
    # Between the thighs there is air, high up, and no skin from one to the other.
    x = np.abs(low[0] + step * np.arange(n[0]))[:, None, None]
    slot = np.minimum(np.minimum(.014 - x, (1.17 - y) * .6), (-.43 - .5 * np.maximum(y - 1., 0) - z) * .6)
    h = np.maximum(.03 - np.abs(d - slot), 0) / .03
    d = np.maximum(d, slot) + h ** 3 * .03 / 6
    e = np.full(len(P), 1.)
    k = np.flatnonzero((P[:, 2] < -.5) & (P[:, 1] > 1) & (P[:, 0] < .15))
    e[k] = horse.each(P[k], only=dock(horse))
    e = e.reshape(half + 1, n[1], n[2])
    e = np.concatenate([e[:0:-1], e])
    h = np.maximum(.02 - np.abs(d - e), 0) / .02
    d = np.minimum(d, e) - h ** 3 * .02 / 6
    # Fat and skin lie over it all: thick on the trunk, thin on the legs and the head.
    thick = ndimage.gaussian_filter(d, .0085 / step)
    thin = ndimage.gaussian_filter(d, .0035 / step)
    share = mix(0, 1, (y - .62) / .3) * mix(1, 0, (z + .55 * (y - 1.9) - 1.0) / .12)
    return low, thin * (1 - share) + thick * share


def facing(d, low, step, v):
    g = np.stack(np.gradient(ndimage.gaussian_filter(d, .6)), 0)
    n = np.stack([ndimage.map_coordinates(g[i], ((v - low) / step).T, order=1) for i in range(3)], 1)
    return n / np.linalg.norm(n, axis=1, keepdims=True)


if __name__ == "__main__":
    import time
    t = time.time()
    horse = Horse()
    head = Head(sys.argv[1])
    step = float(sys.argv[3]) if len(sys.argv) > 3 else STEP
    low, d = grid(horse, head, step)
    v, q = net(d, low, step)
    np.savez(sys.argv[2], v=v, q=q, n=facing(d, low, step, v), f=np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]))
    print(len(v), len(q), v.min(0), v.max(0), round(time.time() - t, 1), "s")
