"""A body with its bones, and its muscles laid under its skin."""
import os
import sys
import numpy as np
from scipy.spatial import cKDTree
import igl
from scipy.spatial.transform import Rotation as Turn

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "horse"), os.path.join(HERE, "..", "mannequin")]
import form
import rig
from anatomy_of_people import MUSCLES
from body import shape
from panels import bones_of

SIDE = "shoulder uarm elbow farm twist hand grip curl hip thigh knee shin foot toes".split()
BONES = "hips waist chest neck head".split() + [s + e for e in ("_l", "_r") for s in SIDE]
UP = dict(waist="hips", chest="waist", neck="chest", head="neck", shoulder="chest", uarm="shoulder", elbow="uarm", farm="uarm", twist="farm", hand="farm",
          grip="hand", curl="grip", hip="hips", thigh="hip", knee="thigh", shin="thigh", foot="shin", toes="foot")
M = np.diag([-1, 1, 1])


def nrm(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def quads(g):
    f = np.array([q if len(q) == 4 else [*q, q[2]] for q in g])
    t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    return t[(t[:, 0] != t[:, 2]) & (t[:, 1] != t[:, 2])]


class Man(form.Horse):
    """The same as a horse to all that learns: lines with a width and a thickness, held by bones."""

    def __init__(self, sex, muscle, weight, ideal, folder):
        v, g, self.j = shape(sex, muscle, weight, ideal)
        t = quads(g["body"] + g["helper-l-eye"] + g["helper-r-eye"])
        used, t = np.unique(t, return_inverse=True)
        self.v, self.t = v[used], t.reshape(-1, 3)
        self.B = B = bones_of(self.j)
        self.names = BONES
        self.index = {b: i for i, b in enumerate(BONES)}
        self.up = np.array([-1 if b == "hips" else self.index[self.above(b)] for b in BONES])
        self.share = makehuman_weights(folder)(self, used)
        self.rest = self.places()
        self.thumbs(used, folder)
        self.stronger()
        self.n = nrm(igl.per_vertex_normals(self.v, self.t))
        self.tree = cKDTree(self.v)
        self.axes()
        self.parts = [(n + s, .012, kind, at) for n, kind, at in MUSCLES for s in ("_l", "_r")]
        first, line, out, wt, bone = [0], [], [], [], []
        for name, _, kind, at in self.parts:
            p, o, b = map(np.array, zip(*[self.under(*a, name[-2:]) for a in at]))
            l = form.spline(p)
            w = np.maximum(form.spline([(a[3] * 1.2, a[4]) for a in at]), .003)
            q = nrm(form.spline(o))
            j = np.linspace(0, len(at) - 1, len(l))
            i = np.minimum(j.astype(int), len(at) - 2)
            u = (j - i)[:, None]
            line.append(l); wt.append(w); out.append(q); bone.append(b[i] * (1 - u) + b[i + 1] * u)
            first.append(first[-1] + len(l))
        self.first = np.array(first)
        self.line, self.out, self.wt, self.bone = map(np.concatenate, (line, out, wt, bone))
        self.seam = np.array([p[1] for p in self.parts])
        self.sheet = np.array([p[2] == "sheet" for p in self.parts])
        self.muscles = list(range(len(self.parts)))

    def thumbs(self, used, folder):
        """The thumb in beside the hand, as when it holds something. In the base mesh it stands straight out."""
        import json
        d = json.load(open(os.path.join(folder, "default_weights.mhw")))["weights"]
        a, tip, near = (np.array(self.j[f"l-finger-{k}"]) for k in ("1-1", "1-4", "2-2"))
        axis = nrm(np.cross(tip - a, near - a))
        turn = Turn.from_rotvec(axis * np.radians(26)).as_matrix()
        for s, m in ((".L", np.eye(3)), (".R", M)):
            w = np.zeros(used.max() + 1)
            for n in ("finger1-1", "finger1-2", "finger1-3"):
                for i, x in d[n + s]:
                    if i <= used.max(): w[int(i)] += x
            w = np.clip(w[used], 0, 1)[:, None]
            p = self.v @ m
            self.v = (p * (1 - w) + ((p - a) @ turn.T + a) * w) @ m

    def stronger(self):
        """Thicker arms and thighs than the base mesh has at its strongest."""
        n = nrm(igl.per_vertex_normals(self.v, self.t))
        W = lambda *b: sum(self.share[:, self.index[x + s]] for x in b for s in ("_l", "_r"))
        more = .009 * W("uarm") + .005 * W("elbow", "farm") + .004 * W("shoulder") + .004 * W("thigh", "shin")
        A = rig.neighbours(len(self.v), self.t)
        self.v = self.v + n * rig.even(A, more, 6)[:, None]
        # A dimple over the spine that nobody has.
        x, y, z = self.v.T
        there = ((abs(x) < .035) & (z < 0) & (y > 1.02) & (y < 1.24))[:, None]
        self.v = np.where(there, rig.even(A, self.v, 30), self.v)

    def places_of(self, m):
        k = np.arange(self.first[m], self.first[m + 1], form.FINE)
        return [(int(self.bone[i].argmax()), *self.line[i], *self.wt[i], *self.out[i]) for i in k]

    def duty_of(self, m):
        return 0

    @staticmethod
    def above(b):
        s = b[-2:] if b[-2:] in ("_l", "_r") else ""
        u = UP[b[:-2] if s else b]
        return u + s if u + s in BONES else u

    def places(self):
        B, j = self.B, self.j
        sh, hi = B["uarm"][0], B["thigh"][0]
        H = sh[1] - hi[1]
        fingers = [[np.array(j[f"l-finger-{k}-{i}"]) for i in (1, 2)] for k in (2, 3, 4, 5)]
        toe = j["l-toe-2-1"].copy(); toe[1] = .02
        waist = np.array([0, hi[1] + .36 * H, j["spine-3"][2]])
        at = dict(hips=np.array([0, hi[1] + .018, hi[2]]), waist=waist, chest=waist, neck=np.array([0, sh[1] + .045, j["neck"][2] - .004]), head=np.array(j["head"]) * [0, 1, 1],
                  shoulder=sh, uarm=sh, elbow=B["farm"][0], farm=B["farm"][0], twist=B["farm"][0], hand=B["hand"][0], grip=np.mean([f[0] for f in fingers], 0), curl=np.mean([f[1] for f in fingers], 0),
                  hip=hi, thigh=hi, knee=B["shin"][0], shin=B["shin"][0], foot=B["foot"][0], toes=toe)
        return np.array([at[b] if b in at else at[b[:-2]] * ([1, 1, 1] if b.endswith("_l") else [-1, 1, 1]) for b in BONES], float)

    def axes(self):
        B = self.B
        r = dict(zip(BONES, self.rest))
        s, e, w, h, k, a = (r[n + "_l"] for n in ("uarm", "farm", "hand", "thigh", "shin", "foot"))
        flat = lambda x, d: nrm(x - d * (x @ d))
        u, f = nrm(e - s), nrm(w - e)
        out = {}
        front = flat(f, u)
        out["upper"] = (s, e, front, flat(np.array([1., .8, 0]), u))
        out["fore"] = (e, w, flat(-u, f), None)
        z, x = np.array([0, 0, 1.]), np.array([1., 0, 0])
        d = nrm(k - h); out["thigh"] = (h, k, flat(z, d), flat(x, d))
        d = nrm(a - k); out["shin"] = (k, a, flat(z, d), flat(x, d))
        self.limb = {}
        for n, (p, q, ahead, side) in out.items():
            d = nrm(q - p)
            across = np.cross(d, ahead)
            if n == "fore": side = np.cross(*(lambda o: (o[0], o[1]))((nrm(e - s), out["upper"][2])))
            if across @ side < 0: across = -across
            self.limb[n] = (p, q, ahead, across)
        self.low, self.high = r["hips"][1], self.j["neck"][1]

    def under(self, limb, far, turned, wide, thick, side):
        """The middle of a muscle under the skin there, which way out is, and which bones have it."""
        a = np.radians(turned)
        if limb == "trunk":
            y = self.low + far * (self.high - self.low)
            p = np.array([0, y, np.interp(far, [0, .3, .6, .9, 1.2], [.0, .0, .005, .005, .02])])
            way = np.array([np.sin(a), 0, np.cos(a)])
        else:
            s, e, ahead, across = self.limb[limb]
            p = s + (e - s) * far
            way = ahead * np.cos(a) + across * np.sin(a)
        # The farthest place in that direction that is still on this limb.
        q = p + way * self.out_through(p, way, f"{limb} {far} {turned}")
        _, k = self.tree.query(q, k=8)
        n = nrm(self.n[k].mean(0))
        b = self.share[k].mean(0)
        c = q - n * (thick * .85 + .003)
        if side == "_r":
            c, n = M @ c, M @ n
            b = b[[self.index[self.other(x)] for x in BONES]]
        return c, n, b

    def out_through(self, p, way, name):
        a, e, f = self.v[self.t[:, 0]], self.v[self.t[:, 1]] - self.v[self.t[:, 0]], self.v[self.t[:, 2]] - self.v[self.t[:, 0]]
        h = np.cross(way, f); d = (e * h).sum(1); d[abs(d) < 1e-14] = 1e-14
        s = p - a; u = (s * h).sum(1) / d
        q = np.cross(s, e); v = (q @ way) / d; far = (f * q).sum(1) / d
        # Out, and not in through a sheet of the mouth.
        hit = far[(u >= 0) & (v >= 0) & (u + v <= 1) & (far > .004) & (d < 0)]
        if not len(hit): raise SystemExit(f"no skin at {name}")
        return hit.min()

    @staticmethod
    def other(b):
        return b[:-2] + ("_r" if b.endswith("_l") else "_l") if b[-2:] in ("_l", "_r") else b


def makehuman_weights(folder):
    """MakeHuman's own weights (CC0), said with the bones of `motion`."""
    import json
    d = json.load(open(os.path.join(folder, "default_weights.mhw")))["weights"]

    def bone(n):
        s = {"L": "_l", "R": "_r"}.get(n.split(".")[-1], "") if "." in n else ""
        b = n.split(".")[0]
        if b in ("root", "pelvis", "spine05"): return "hips"
        if b.startswith("spine") or b in ("breast", "clavicle", "shoulder01"): return "chest"
        if b in ("neck01", "neck02"): return "neck"
        for a, to in (("upperarm", "uarm"), ("lowerarm", "farm"), ("wrist", "hand"), ("metacarpal", "hand"), ("finger1", "hand"), ("upperleg", "thigh"), ("lowerleg", "shin"), ("foot", "foot"), ("toe", "toes")):
            if b.startswith(a): return to + s
        if b.startswith("finger"): return ("grip" if b.endswith("-1") else "curl") + s
        return "head"

    def of(man, used):
        W = np.zeros((used.max() + 1, len(BONES)))
        for n, l in d.items():
            l = np.array(l); k = l[:, 0].astype(int); m = k <= used.max()
            np.add.at(W, (k[m], man.index[bone(n)]), l[m, 1])
        W = W[used]
        I = man.index

        def mid(a, b, m):
            x, y = W[:, I[a]].copy(), W[:, I[b]].copy()
            z = x + y; p = y / np.maximum(z, 1e-9)
            W[:, I[a]] = z * np.maximum(1 - 2 * p, 0); W[:, I[b]] = z * np.maximum(2 * p - 1, 0); W[:, I[m]] += z * (1 - abs(2 * p - 1))
        mid("hips", "chest", "waist")
        for s in ("_l", "_r"):
            mid("uarm" + s, "farm" + s, "elbow" + s); mid("thigh" + s, "shin" + s, "knee" + s)
            mid("hips", "thigh" + s, "hip" + s); mid("chest", "uarm" + s, "shoulder" + s)
            # The forearm turns little by little into the hand.
            p, f, l = man.B["farm"]
            v = man.v * ([1, 1, 1] if s == "_l" else [-1, 1, 1])
            t = np.clip((-(v - p) @ f[:, 1] / l - .35) / .65, 0, 1); t = t * t * (3 - 2 * t)
            w = W[:, I["farm" + s]].copy()
            W[:, I["twist" + s]] += w * t; W[:, I["farm" + s]] = w * (1 - t)
        # Over the shoulders the skin gives over a hand's breadth.
        A = rig.neighbours(len(W), man.t)
        about = np.min([np.linalg.norm(man.v - np.array(man.j[k + "-shoulder"]), axis=1) for k in ("l", "r")], 0)
        much = np.clip((.21 - about) / .08, 0, 1)[:, None]
        W = W * (1 - much) + rig.even(A, W, 9) * much
        return W / W.sum(1, keepdims=True)
    return of
