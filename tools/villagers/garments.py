"""What people wear, each made on a body with what is worn under it."""

from cloth import *


def under(things):
    """what outer clothes lie on: the inner ones without their folds, a little larger"""
    out = []
    for v, t in things:
        L = lap(len(v), t)
        p = smooth(v, L, 60)
        out.append((p + normals(p, t) * 0.008, t))
    return out


def outside(V, T, things, gap=0.006, times=5, most=0.03):
    """moved out where something under it comes through"""
    L = lap(len(V), T)
    A = L.copy()
    A.data[:] = 1
    for v, t in things:
        n = nrm(smooth(normals(v, t), lap(len(v), t), 10))
        tree = cKDTree(v)
        moved = np.zeros(len(V))
        N = nrm(smooth(normals(V, T), L, 30))
        for _ in range(times):
            P = V + N * moved[:, None]
            d, k = tree.query(P, k=4)
            # Only what goes the same way lies under it: a sleeve does not push the side.
            same = (n[k] * N[:, None]).sum(2) > 0.35
            deep = np.where(same & (d < 0.045), gap - ((P[:, None] - v[k]) * N[:, None]).sum(2), 0).max(1)
            need = np.clip(deep, 0, most)
            need = np.maximum(need, 0.8 * np.asarray(A.multiply(need).max(1).todense()).ravel())
            moved = np.minimum(moved + smooth(need, L, 3), most)
        V = V + N * smooth(moved, L, 3)[:, None]
    return V


def over_heads(V, T, heads, gap=0.006):
    """moved out from the middle of the head until it lies over all of them, since one size has to do"""
    all_ = np.concatenate(heads)
    mid = (all_.min(0) + all_.max(0)) / 2
    way, far = nrm(all_ - mid), np.linalg.norm(all_ - mid, axis=1)
    r = np.linalg.norm(V - mid, axis=1)
    d, k = cKDTree(way).query((V - mid) / r[:, None], k=24)
    # What hangs below the head is let be.
    need = np.where(d[:, 0] < 0.12, np.maximum(far[k].max(1) + gap - r, 0), 0)
    L = lap(len(V), T)
    more = np.maximum(need, smooth(need, L, 12))
    return V + (V - mid) / r[:, None] * smooth(more, L, 2)[:, None]


def only_those(V, T):
    used, ix = np.unique(T, return_inverse=True)
    return V[used], ix.reshape(T.shape), used


class Dresser:
    def __init__(self, sex):
        self.b = b = Body(sex)
        whole = triangles(GROUP["body"])
        self.body = (b.v, whole)
        hangs = WEIGHTS[:, [I[k + s] for k in ("farm", "twist", "hand", "grip", "curl") for s in ("_l", "_r")]].sum(1)
        # Skirts do not catch on hands.
        self.armless = (b.v, whole[(hangs[whole] < 0.01).all(1)])
        self.tv, self.tt = finer(b.v, GROUP["helper-tights"], 2)
        near = cKDTree(b.v[np.unique(GROUP["helper-tights"])])
        self.tw = WEIGHTS[np.unique(GROUP["helper-tights"])][near.query(self.tv)[1]]
        arms = [I[k + s] for k in ("uarm", "elbow", "farm", "twist", "hand", "grip", "curl") for s in ("_l", "_r")]
        self.arm = self.tw[:, arms].sum(1)
        self.trunk = self.tv[self.arm < 0.3]
        self.waist = b.at["waist"][1] + (0.02 if sex == "female" else -0.045)

    def ring(self, y, out, many):
        mid, d, r = round_of(self.trunk, y, many=many)
        r = smooth_ring(r, 3) + out
        return np.stack([mid[0] + d[:, 0] * r, np.full(many, y), mid[1] + d[:, 1] * r], 1)

    def along(self, v):
        """metres along the arm from the shoulder, and how far round"""
        s = np.where(v[:, :1] < 0, [-1, 1, 1], [1, 1, 1]) * v
        a, e, h = (self.b.at[k + "_l"] for k in ("uarm", "elbow", "hand"))
        u, l = nrm(e - a), nrm(h - e)
        up = np.linalg.norm(e - a)
        x = (s - a) @ u
        return np.where(x < up, x, up + (s - e) @ l), up, np.linalg.norm(h - e)

    def skirt(self, hem, full=1.7, flare=1.45, top=None, on=(), waist_out=0.010, open_front=0, frames=70, **more):
        """gathered at the waist, down to `hem` metres over the ground"""
        top = self.waist if top is None else top
        size = 0.0105
        end = self.ring(top, waist_out, 720)
        long = np.linalg.norm(np.roll(end, -1, 0) - end, axis=1).sum()
        many = int(long * full / size)
        end = self.ring(top, waist_out, many)
        hips = self.ring(top - 0.17, 0.03, many)
        mid = end.mean(0)
        down = int((top - hem) / size)
        rows = []
        for k in range(down + 1):
            f = k / down
            r = 1 + (flare - 1) * f
            p = (hips - hips.mean(0)) * max(full * 0.62, 1.05) * r + mid
            # Uneven, so that the folds are.
            a = np.arange(many) / many * 2 * np.pi
            p[:, 1] = top - k * size
            if k == 0:
                first = p.copy()
            p[:, [0, 2]] += (0.004 * np.sin(a * 23 + 1) + 0.004 * np.sin(a * 37))[:, None] * nrm(p[:, [0, 2]] - mid[[0, 2]])
            rows.append(p)
        V = np.concatenate(rows)
        i = np.arange(many)
        j = (i + 1) % many
        q = np.concatenate([np.stack([i + k * many, i + (k + 1) * many, j + (k + 1) * many, j + k * many], 1) for k in range(down)])
        to = V.copy()
        to[:many] = end
        to[many : 2 * many] = end - [0, size, 0]
        pin = np.zeros(len(V))
        pin[: 2 * many] = 1
        X = dropped(V, q, [self.armless, *on], pin, to, frames=frames, drawn=30, **more)
        return X, triangles(q), V

    def neckline(self, v, wide, deep, back=0.0):
        """under 0 within the opening for the neck: `wide` to each side, `deep` down in front and `back` behind"""
        n = self.b.at["neck"]
        x, y, z = v[:, 0] / wide, v[:, 1] - n[1] + 0.03, v[:, 2] - n[2]
        down = np.where(z > 0, deep, back + 0.01)
        # An egg that points down, seen from ahead.
        r = np.sqrt(x**2 + (np.minimum(y, 0) / down) ** 2)
        return np.where(y > -0.3, (r - 1) * wide, 1.0)

    def top(self, sleeve=1.0, ease=0.03, wide=0.03, blouse=0.05, neck=(0.075, 0.05, 0.0), cuff=0.004, on=(), low=0.05, long=0.0, frames=60, fitted=False, **more):
        """from the shoulders to under the belt; `sleeve` is how much of the arm it covers, 0 none"""
        v, t, arm = self.tv, self.tt, self.arm
        L = lap(len(v), t)
        # It hangs from what stands out.
        calm = smooth(v, L, 40)
        N = normals(calm, t)
        s, up, fore = self.along(v)
        reach = (up + fore) * sleeve
        y = v[:, 1]
        end = self.waist - low
        trunk = arm < 0.5
        arm_soft = smooth(arm, L, 8)
        field = np.where(trunk, y - end, reach - s) if sleeve > 0 else np.minimum(y - end, (0.3 - arm_soft) * 0.1)
        field = np.minimum(np.where(arm > 0.02, np.where(s < 0.08, 1, field), field) if sleeve > 0 else field, self.neckline(v, *neck))
        out = np.where(trunk, ease * ss(self.b.at["uarm_l"][1] + 0.01, self.b.at["uarm_l"][1] - 0.16, y) + 0.008, 0.012 + wide * ss(0.02, 0.18, s))
        out = smooth(out, L, 12)
        P = v + normals(v, t) * smooth(np.where(trunk, 0.007, 0.007 + wide), L, 12)[:, None] if fitted else calm * 0.6 + v * 0.4 + N * out[:, None]
        V, T, s2, a2, y2, base = cut(P, t, field, s, arm, y, v)
        V = V + normals(V, T) * more.pop("over", 0)
        pin = np.zeros(len(V))
        to = V.copy()
        # The waist is drawn in by the belt and up, and the cuffs to the wrists.
        at_waist = (a2 < 0.5) & (y2 < self.waist + 0.012)
        mid, d, r = round_of(self.trunk, self.waist, many=360)
        ang = np.arctan2(V[:, 0], V[:, 2] - mid[1]) % (2 * np.pi)
        r = np.interp(ang, np.linspace(0, 2 * np.pi, 361), np.append(smooth_ring(r, 3), r[0])) + 0.006
        if fitted:
            pin[a2 < 0.6] = 1
        w = at_waist & (not fitted)
        to[w] = np.stack([np.sin(ang[w]) * r[w], y2[w] + blouse, mid[1] + np.cos(ang[w]) * r[w]], 1)
        pin[w] = 1
        if sleeve > 0:
            c = (a2 > 0.5) & (s2 > reach - 0.014)
            nb = normals(self.tv, self.tt)[cKDTree(self.tv).query(base[c])[1]]
            to[c] = base[c] + nb * (cuff + 0.003)
            pin[c] = 1
        X = dropped(V, T, [self.body, *on], pin, to, frames=frames, drawn=25, **more)
        return X, T, V

    def cape(self, long=0.34, flare=0.62, out=0.012, front=0.0, up=0.0, on=(), frames=60, slope=0.55, **more):
        """hangs from the neck over the shoulders; `front` is half the way round that is open, in radians"""
        n = self.b.at["neck"]
        size, many = 0.012, 300
        a = np.linspace(front, 2 * np.pi - front, many, endpoint=front > 0)
        d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
        neck = self.tv[(abs(self.tv[:, 1] - n[1] + 0.005) < 0.02)][:, [0, 2]]
        mid = neck.mean(0)
        r0 = np.linalg.norm(neck - mid, axis=1).mean() + out
        rows, down = [], int(long / size)
        for k in range(down + 1):
            x = k * size
            wide = r0 + x * flare + 0.09 * ss(0, 0.16, x) * abs(d[:, 0]) ** 1.5
            rows.append(np.stack([mid[0] + d[:, 0] * wide, np.full(many, n[1] + 0.02 + up - x * slope), mid[1] + d[:, 2] * wide * 0.9], 1))
        V = np.concatenate(rows)
        i = np.arange(many if front == 0 else many - 1)
        j = (i + 1) % many
        q = np.concatenate([np.stack([i + k * many, i + (k + 1) * many, j + (k + 1) * many, j + k * many], 1) for k in range(down)])
        pin = np.zeros(len(V))
        pin[: 2 * many] = 1
        return dropped(V, q, [self.body, *on], pin, None, frames=frames, **more), triangles(q), V

    def apron(self, hem, wide=0.24, bib=0.0, on=(), out=0.02, frames=50, **more):
        """a cloth hung before the lap, and up over the chest when it has a `bib`"""
        size = 0.0105
        many = int(2 * wide * 1.25 / size)
        ring = self.ring(self.waist, out, 720)
        u = np.linspace(-1, 1, many)
        ang = u * wide / 0.17
        r = np.stack([np.interp(ang % (2 * np.pi), np.linspace(0, 2 * np.pi, 721), np.append(ring[:, k], ring[0, k])) for k in range(3)], 1)
        down = int((self.waist - hem) / size)
        rows = []
        for k in range(down + 1):
            p = r.copy()
            p[:, 1] = self.waist - k * size
            f = min(k / 12, 1)
            p[:, 0] = r[:, 0] * (1 - f) + f * u * wide * 1.1
            p[:, 2] = r[:, 2] + f * 0.055 + 0.004 * np.sin(u * 14) * f
            rows.append(p)
        V = np.concatenate(rows)
        i = np.arange(many - 1)
        q = np.concatenate([np.stack([i + k * many, i + (k + 1) * many, i + 1 + (k + 1) * many, i + 1 + k * many], 1) for k in range(down)])
        pin = np.zeros(len(V))
        pin[: 2 * many] = 1
        return dropped(V, q, [self.armless, *on], pin, None, frames=frames, **more), triangles(q), V

    def veil(self, reach=0.40, front=0.055, on=(), frames=60, **more):
        """a round cloth laid over the head, held along the edge of the hair"""
        h = self.b.at["head"]
        head = self.b.v[np.unique(GROUP["body"])]
        head = head[head[:, 1] > h[1] - 0.02]
        top = head[:, 1].max()
        size = 0.012
        n = int(reach / size)
        ix = {}
        V, F = [], []
        for a in range(-n, n + 1):
            for b in range(-n, n + 1):
                # Straight across the brow, round behind.
                if np.hypot(a, b) <= n and b * size < front:
                    ix[(a, b)] = len(V)
                    V.append([a * size, top + 0.012, h[2] + 0.02 + b * size])
        for (a, b), i in ix.items():
            q = [ix.get(k) for k in ((a, b), (a, b + 1), (a + 1, b + 1), (a + 1, b))]
            if None not in q:
                F.append(q)
        V = np.array(V)
        pin = np.where((abs(V[:, 0]) < 0.03) & (V[:, 2] > h[2] + 0.02 + front - 0.03), 1.0, 0)
        to = V.copy()
        to[pin > 0] -= [0, 0.016, 0]
        # It is tied behind: drawn in at the nape.
        return dropped(V, F, [self.body, *on], pin, to, frames=frames, drawn=12, **more), triangles(F), V

    def legs(self, ease=0.022, hem=0.10, fitted=False, frames=50, on=(), **more):
        v, t = self.tv, self.tt
        L = lap(len(v), t)
        y = v[:, 1]
        field = np.where(self.arm < 0.2, np.minimum(self.waist + 0.01 - y, y - hem), -1)
        out = np.full(len(v), 0.005) if fitted else 0.006 + ease * ss(self.waist, self.waist - 0.15, y)
        P = smooth(v, L, 6) + normals(v, t) * smooth(out, L, 10)[:, None]
        V, T, y2, base = cut(P, t, field, y, v)
        if fitted:
            return V, T, V
        pin = ((y2 > self.waist - 0.02) | (y2 < hem + 0.015)) * 1.0
        to = V.copy()
        nb = normals(v, t)[cKDTree(v).query(base)[1]]
        w = pin > 0
        to[w] = base[w] + nb[w] * 0.006
        return dropped(V, T, [self.body, *on], pin, to, frames=frames, **more), T, V

    def boots(self, high=0.20):
        """low boots, with a sole"""
        v, t = self.tv, self.tt
        L = lap(len(v), t)
        y = v[:, 1]
        foot = ss(0.10, 0.04, y)
        # Toes are not seen through leather.
        P = smooth(v, L, 25) * foot[:, None] + smooth(v, L, 4) * (1 - foot[:, None])
        P = P + normals(P, t) * (0.007 + 0.004 * foot + 0.006 * ss(high - 0.05, high, y))[:, None]
        V, T, y2 = cut(P, t, high - y, y)
        V[:, 1] = np.maximum(V[:, 1], 0.0)
        return V, T, V

    def belt(self, on, wide=0.035, thick=0.005, at=0.0, out=-0.012):
        """round everything that is worn at the waist"""
        pts = np.concatenate([v for v, _ in on])
        pts = pts[abs(pts[:, 0]) < self.b.at["uarm_l"][0] + 0.03]
        y = self.waist + at
        many = 120
        mid, d, r = round_of(pts, y, wide * 0.5, many)
        r = smooth_ring(r, 2) + out
        rows = []
        for h, o in ((-0.5, -0.004), (-0.5, thick), (-0.3, thick + 0.001), (0.3, thick + 0.001), (0.5, thick), (0.5, -0.004)):
            rows.append(np.stack([mid[0] + d[:, 0] * (r + o), np.full(many, y + h * wide), mid[1] + d[:, 1] * (r + o)], 1))
        V = np.concatenate(rows)
        i = np.arange(many)
        j = (i + 1) % many
        q = np.concatenate([np.stack([i + k * many, j + k * many, j + (k + 1) * many, i + (k + 1) * many], 1) for k in range(len(rows) - 1)])
        return V, triangles(q), V

    # --- For the head ---

    def crown(self):
        """the head without its face, as corners: what a hat sits on"""
        h = self.b.at["head"]
        v = self.b.v[np.unique(GROUP["body"])]
        return v[v[:, 1] > h[1] + 0.06]

    def hat(self, brim=0.15, high=0.105, lift=0.0, droop=0.03, tip=0.75, wobble=0.004, tilt=0.05, big=0.016):
        """a crown and a brim"""
        c = self.crown()
        low = c[:, 1].min() + 0.052 + lift
        many = 72
        mid, d, r = round_of(c, low, 0.02, many)
        r = smooth_ring(r, 6) + big
        a = np.arange(many) / many * 2 * np.pi
        top = c[:, 1].max() + 0.012
        high = max(high, top - low)
        rows = []
        wave = wobble * (np.sin(a * 2 + 0.5) + 0.6 * np.sin(a * 5))

        def row(f, y):
            rows.append(np.stack([mid[0] + d[:, 0] * (r * f[0] + f[1]), low + y, mid[1] + d[:, 1] * (r * f[0] + f[1])], 1))

        for k in range(9):
            # The brim, from below the edge and in.
            f = 1 - k / 8
            row((1, brim * f), -droop * f**2 + wave * 3 * f - 0.004)
        for k in range(1, 9):
            f = k / 8
            row((1, brim * f + 0.003), -droop * f**2 + wave * 3 * f + 0.003)
        under = np.concatenate(rows)
        rows = [rows[8]]
        for k in range(1, 14):
            f = k / 13
            s = np.cos(f * np.pi / 2) ** (0.5 * tip)
            row((max(s, 0.001), 0.004), high * np.sin(f * np.pi / 2) ** 0.9 + wave * 0.7)
        V = np.concatenate([under] + rows)
        i = np.arange(many)
        j = (i + 1) % many
        ring = lambda x, y: np.stack([i + x * many, j + x * many, j + y * many, i + y * many], 1)
        q = [ring(k, k + 1)[:, ::-1] for k in range(16)] + [ring(16, 0)[:, ::-1]] + [ring(k, k + 1)[:, ::-1] for k in range(17, 30)]
        T = triangles(np.concatenate(q))
        t = tilt
        p = V - [0, low, mid[1]]
        V = np.stack([p[:, 0], p[:, 1] * np.cos(t) - p[:, 2] * np.sin(t), p[:, 1] * np.sin(t) + p[:, 2] * np.cos(t)], 1) + [0, low, mid[1]]
        return V, T, V

    def coif(self, heads, out=0.007):
        """a cap of linen, close round every one of `heads`"""
        h = self.b.at["head"]
        all_ = np.concatenate(heads)
        mid = np.array([0, h[1] + 0.09, h[2] + 0.02])
        way, far = nrm(all_ - mid), np.linalg.norm(all_ - mid, axis=1)
        many, down = 96, 60
        a, f = np.meshgrid(np.arange(many) / many * 2 * np.pi, np.linspace(0, 0.80 * np.pi, down + 1)[1:])
        to = np.stack([np.sin(f) * np.sin(a), np.cos(f), np.sin(f) * np.cos(a)], 2).reshape(-1, 3)
        to = np.concatenate([[[0, 1.0, 0]], to])
        i = np.arange(many)
        j = (i + 1) % many
        q = np.concatenate([np.stack([1 + i + k * many, 1 + i + (k + 1) * many, 1 + j + (k + 1) * many, 1 + j + k * many], 1) for k in range(down - 1)])
        T = np.concatenate([np.stack([np.zeros(many, int), 1 + i, 1 + j], 1), triangles(q)])
        r = far[cKDTree(way).query(to, k=24)[1]].max(1)
        L = lap(len(to), T)
        r = np.maximum(smooth(r, L, 30), smooth(r, L, 4)) + out
        P = mid + to * r[:, None]
        y, z = P[:, 1] - h[1], P[:, 2] - h[2]
        # Behind a line from over the brow, down before the ears.
        line = np.minimum(0.108 - z - 0.12 * np.maximum(y - 0.10, 0) - 0.80 * np.maximum(0.10 - y, 0), y + 0.035)
        V, T = cut(P, T, line)
        return V, T, V


def smooth_ring(r, times):
    for _ in range(times):
        r = 0.5 * r + 0.25 * (np.roll(r, 1) + np.roll(r, -1))
    return r
