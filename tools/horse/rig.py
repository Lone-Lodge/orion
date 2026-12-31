"""How the skin follows: what each corner holds on to, and what every muscle does to it.

A horse is held in some hundred ways, with its muscles tight and slack as it happens. In each
the whole of it is worked out anew from its parts, and how far the skin then lies from
where the bones alone would bring it is learnt, corner by corner, as a sum over the few
muscles that matter there. In a game only that sum is left.
"""
import numpy as np
from scipy import sparse
from scipy.spatial import cKDTree
from form import FINE, Horse, trunk, spline
import anatomy

# How much a muscle that is as tight as it can be swells.
SWELLS = .42


def about_x(a):
    c, s = np.cos(a), np.sin(a)
    m = np.zeros(np.shape(a) + (3, 3)); m[..., 0, 0] = 1; m[..., 1, 1] = m[..., 2, 2] = c; m[..., 1, 2] = -s; m[..., 2, 1] = s
    return m


def about(axis, a):
    x = np.array(axis, float); k = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]])
    return np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * k @ k


# How far a joint turns about x, least and most, in radians: positive takes what hangs back.
BENDS = {"loin": (-.10, .12), "chest": (-.10, .10), "neck_0": (-.30, .55), "neck_1": (-.25, .35), "head": (-.35, .45), "tail_0": (-.6, .5), "tail_1": (-.4, .4), "tail_2": (-.4, .4),
         "blade": (-.24, .26), "arm": (-.45, .40), "fore": (-1.35, .22), "shank": (-.05, 1.75), "past": (-.75, .9), "hoof": (-.3, .5),
         "thigh": (-.50, .48), "gaskin": (-.30, 1.05), "hock": (-1.15, .28), "hpast": (-.75, .9), "hhoof": (-.3, .5)}


class Rig:
    def __init__(self, horse):
        self.h = horse
        self.m = horse.muscles
        self.nodes = [i * FINE for i in range(100)]

    def held(self, turns):
        """Where each bone is and how it is turned, when each joint is turned so against the one before."""
        h = self.h
        at, how = h.rest.copy(), np.tile(np.eye(3), (len(h.names), 1, 1))
        for i, u in enumerate(h.up):
            t = turns.get(h.names[i], np.eye(3))
            if u < 0: how[i] = t
            else:
                how[i] = how[u] @ t
                at[i] = at[u] + how[u] @ (h.rest[i] - h.rest[u])
        return at, how

    def by_chance(self, r):
        turns = {}
        for n in self.h.names:
            k = n[:-2] if n[-2:] in ("_l", "_r") else n
            if k in BENDS:
                a, b = BENDS[k]
                # Mostly near rest, and at times all the way.
                x = r.uniform(-1, 1); x = x * abs(x) ** .4
                turns[n] = about_x(np.array(x * b if x > 0 else -x * a))
                if k in ("neck_0", "neck_1", "loin", "chest"):
                    turns[n] = turns[n] @ about((0, 1, 0), r.normal() * (.12 if k[0] == "n" else .05))
        return turns

    def carried(self, P, bone, at, how):
        """Places that go with the bones in the shares of `bone`."""
        out = np.zeros_like(P)
        for b in range(bone.shape[1]):
            k = bone[:, b] > 0
            if k.any(): out[k] += bone[k, b, None] * ((P[k] - self.h.rest[b]) @ how[b].T + at[b])
        return out

    def turned(self, N, bone, how):
        out = np.zeros_like(N)
        for b in range(bone.shape[1]):
            k = bone[:, b] > 0
            if k.any(): out[k] += bone[k, b, None] * (N[k] @ how[b].T)
        return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)

    def lengths(self, at, how):
        """How long each muscle is, over its places."""
        h, out = self.h, []
        for m in self.m:
            k = np.arange(h.first[m], h.first[m + 1], FINE)
            p = self.carried(h.line[k], h.bone[k], at, how)
            out.append(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())
        return np.array(out)

    def shape(self, at, how, tight):
        """Every part of it when it is held so: a muscle that gets shorter gets thicker, and
        its belly gathers towards where it begins."""
        h = self.h
        line = h.line.copy()
        # The places between two that were set are bent anew, as a muscle is and a bone is not.
        for i in range(len(h.parts)):
            a, b = h.first[i], h.first[i + 1]
            k = np.arange(a, b, FINE)
            line[a:b] = spline(self.carried(h.line[k], h.bone[k], at, how), FINE)
        out = self.turned(h.out, h.bone, how)
        wt = h.wt.copy()
        short = self.rest_long / self.lengths(at, how)
        for j, m in enumerate(self.m):
            a, b = h.first[m], h.first[m + 1]
            u = np.linspace(0, 1, b - a)
            belly = np.sin(np.pi * np.clip(u, 0, 1) ** .85) ** 1.2
            by = short[j] ** .5 * (1 + SWELLS * tight[j])
            by = 1 + (np.clip(by, .72, 1.75) - 1) * belly
            wt[a:b, 1] *= by
            wt[a:b, 0] *= 1 + (by - 1) * .35
        return line, out, wt, short - 1

    def core(self, v):
        """How far places are from what lies under all muscles, when each goes with a corner of `v`."""
        h, trunks = self.h, trunk_bones(self.h, v)

        def far(p, at, how):
            # Where the trunk is here: the same place on it before it moved.
            back = np.zeros_like(p)
            for b in np.flatnonzero(trunks.any(0)):
                back += trunks[:, b, None] * ((p - at[b]) @ how[b] + h.rest[b])
            return trunk(back)
        return far

    @property
    def rest_long(self):
        if not hasattr(self, "_long"):
            self._long = self.lengths(self.h.rest, np.tile(np.eye(3), (len(self.h.names), 1, 1)))
        return self._long


def neighbours(n, f):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    e = np.concatenate([e, e[:, ::-1]])
    A = sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr()
    A.data[:] = 1
    return A


def even(A, x, times, much=.5):
    d = np.maximum(np.asarray(A.sum(1)).ravel(), 1)
    M = sparse.diags(1 / d) @ A
    shape = x.shape
    x = x.reshape(shape[0], -1)
    for _ in range(times): x = x * (1 - much) + much * (M @ x)
    return x.reshape(shape)


def holds(rig, v, A):
    """How much each bone has of each corner."""
    h = rig.h
    d, t = h.each(v)
    d = np.where(h.sheet, 9, d)
    share = np.zeros((len(v), len(h.names)))
    dt = trunk(v)
    least = np.minimum(d.min(1), dt)
    for i in range(len(h.parts)):
        # A muscle holds the skin less than what is bone under it.
        w = np.exp(-(d[:, i] - least) / .012)
        k = w > 1e-3
        j = h.first[i] + t[k, i]
        a = np.floor(j).astype(int); u = (j - a)[:, None]
        b = np.minimum(a + 1, h.first[i + 1] - 1)
        share[k] += w[k, None] * (h.bone[a] * (1 - u) + h.bone[b] * u)
    share += np.exp(-(dt - least) / .012)[:, None] * trunk_bones(h, v)
    share /= share.sum(1, keepdims=True)
    # The head and the hooves are hard.
    def all_to(name, k):
        k = np.clip(k, 0, 1)[:, None]; one = np.zeros(len(h.names)); one[h.index[name]] = 1
        share[:] = share * (1 - k) + k * one
    all_to("head", (v[:, 2] + .55 * (v[:, 1] - 1.9) - 1.03) / .10)
    for n in ("hoof_l", "hoof_r", "hhoof_l", "hhoof_r"):
        c = h.rest[h.index[n]]
        all_to(n, np.where((np.abs(v[:, 0] - c[0]) < .12) & (np.abs(v[:, 2] - c[2]) < .2), (.118 - v[:, 1]) / .02, 0))
    # Loose skin on the trunk gives over a hand's breadth, and that on the legs hardly at all.
    tight = even(A, share, 14)
    up = np.clip((v[:, 1] - .70) / .25, 0, 1)[:, None]
    share = tight * (1 - up) + even(A, tight, 40) * up
    # Inside the thighs and the buttocks the skin goes with the leg, as it does right outside.
    inner = between(v)
    k = np.flatnonzero(inner > 0)
    for s in (-1, 1):
        o = np.flatnonzero((v[:, 0] * s > .11) & (v[:, 2] < -.2) & (v[:, 1] > .5) & (v[:, 1] < 1.35))
        i = k[v[k, 0] * s > 0]
        _, j = cKDTree(v[o][:, 1:]).query(v[i][:, 1:], k=6)
        share[i] += inner[i, None] * (share[o[j]].mean(1) - share[i])
    share = even(A, share, 6)
    # The ears turn by themselves, from just over where they grow.
    for n in ("ear_l", "ear_r"):
        s = np.sign(h.rest[h.index[n]][0])
        all_to(n, np.where((v[:, 0] * s > .045) & (v[:, 2] > 1.05), (v[:, 1] - 1.962) / .028, 0))
    top = np.argsort(-share, 1)[:, 4:]
    np.put_along_axis(share, top, 0, 1)
    return share / share.sum(1, keepdims=True)


def between(v):
    """How much of a corner is in the cleft between the thighs."""
    return (np.clip((.09 - np.abs(v[:, 0])) / .05, 0, 1) *
            np.clip((-.40 - v[:, 2]) / .08, 0, 1) *
            np.clip((1.24 - v[:, 1]) / .14, 0, 1) * np.clip((v[:, 1] - .62) / .08, 0, 1))


def trunk_bones(h, v):
    z = np.array([a for a, _ in anatomy.TRUNK_BONES]); names = [n for _, n in anatomy.TRUNK_BONES]
    out = np.zeros((len(v), len(h.names)))
    for i in range(len(z)):
        hat = np.zeros(len(z)); hat[i] = 1
        out[:, h.index[names[i]]] += np.interp(v[:, 2], z, hat)
    return out


def learn(rig, v, n, share, A, soft, many=130, keep=6, seed=3):
    """What each muscle does to the skin: which ones matter at a corner, and how far out one of
    them brings it. What is asked of a muscle is how much shorter it is, and how tight.
    `soft` is 0 where there is nothing to learn, as on the head."""
    h = rig.h
    r = np.random.default_rng(seed)
    M = len(rig.m)
    names = [h.parts[m][0] for m in rig.m]
    core = rig.core(v)
    still = h.far(v, start=core(v, h.rest, np.tile(np.eye(3), (len(h.names), 1, 1))))
    rest = np.tile(np.eye(3), (len(h.names), 1, 1))
    full = np.zeros((len(v), 2 * M))
    # How tight: one after the other on a horse that stands, the left and the right at once.
    for j in [j for j, k in enumerate(names) if k.endswith("_l")]:
        k = names.index(names[j][:-2] + "_r")
        tight = np.zeros(M); tight[[j, k]] = 1
        line, out, wt, _ = rig.shape(h.rest, rest, tight)
        y = np.clip(still - h.far(v, line=line, out=out, wt=wt, start=core(v, h.rest, rest)), -.05, .05)
        left = np.clip(.5 + v[:, 0] / .04, 0, 1)
        full[:, M + j], full[:, M + k] = y * left, y * (1 - left)
    # How short: held by chance.
    X, Y = [], []
    for i in range(many):
        at, how = rig.held(rig.by_chance(r))
        line, out, wt, short = rig.shape(at, how, np.zeros(M))
        p = rig.carried(v, share, at, how)
        d = h.far(p, start=core(p, at, how), line=line, out=out, wt=wt) - still
        # Skin is drawn tight over what is under it, and does not go into folds.
        Y.append((even(A, np.clip(-d, -.04, .04), 8) * soft).astype("f4"))
        X.append(short)
    X, Y = np.array(X), np.array(Y)
    G, C = X.T @ X, X.T @ Y
    d, _ = h.each(v)
    near = d[:, rig.m] < .085
    ridge = many * .0008
    for part in np.array_split(np.arange(len(v)), max(1, len(v) // 1500)):
        left = near[part]
        K = np.where(left[:, :, None] & left[:, None, :], G, 0) + np.eye(M) * np.where(left, ridge, 1.)[:, :, None]
        full[part, :M] = np.linalg.solve(K, np.where(left, C[:, part].T, 0)[:, :, None])[:, :, 0]
    e = Y - X @ full[:, :M].T
    k = soft > .5
    print("the skin moves %.1f mm, and what is learnt misses %.1f" % (1e3 * np.sqrt((Y[:, k] ** 2).mean()), 1e3 * np.sqrt((e[:, k] ** 2).mean())))
    full = even(A, full * soft[:, None], 6)
    # Only the few that do the most are to be kept.
    weigh = np.concatenate([X.std(0) * 1.6, np.full(M, .45)])
    ids = np.argsort(-np.abs(full) * weigh, 1)[:, :keep]
    kept = np.zeros_like(full); np.put_along_axis(kept, ids, np.take_along_axis(full, ids, 1), 1)
    print("left out: %.2f mm" % (1e3 * np.sqrt((((kept - full) * weigh) ** 2).sum(1).mean())))
    return full, weigh


def slopes(v, n, f, x):
    """How a value on the skin changes along it, at each corner."""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    m = np.cross(b - a, c - a); area = np.linalg.norm(m, axis=1); m /= area[:, None] + 1e-12
    g = lambda i, e: x[f[:, i]][:, None, :] * np.cross(m, e)[:, :, None]
    face = (g(0, c - b) + g(1, a - c) + g(2, b - a)) / (area[:, None, None] + 1e-12)
    S = sparse.coo_matrix((np.tile(area, 3), (f.T.ravel(), np.tile(np.arange(len(f)), 3))), (len(v), len(f))).tocsr()
    out = (S @ face.reshape(len(f), -1)) / np.maximum(np.asarray(S.sum(1)), 1e-12)
    return out.reshape(len(v), 3, -1)
