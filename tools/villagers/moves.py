"""Movements drawn by hand by Quaternius (CC0), laid on the bones of the villagers, and some more made from them.

python moves.py UAL1_Standard.glb UAL2_Standard.glb male out.npz"""

import json
import struct
import sys
from body import *

RATE = 30


def qmul(a, b):
    ax, ay, az, aw = np.moveaxis(a, -1, 0)
    bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)


def mat(q):
    x, y, z, w = np.moveaxis(q / np.linalg.norm(q, axis=-1, keepdims=True), -1, 0)
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(x.shape + (3, 3))


def quat(m):
    """turns as x y z w"""
    m = np.asarray(m)
    out = np.zeros(m.shape[:-2] + (4,))
    t = np.stack([m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], m[..., 1, 1] - m[..., 0, 0] - m[..., 2, 2], m[..., 2, 2] - m[..., 0, 0] - m[..., 1, 1], m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2]], -1)
    k = t.argmax(-1)
    a = lambda i, j: m[..., i, j]
    s = np.sqrt(np.maximum(1 + t.max(-1), 1e-9)) * 2
    c = [
        [s / 4, (a(0, 1) + a(1, 0)) / s, (a(0, 2) + a(2, 0)) / s, (a(2, 1) - a(1, 2)) / s],
        [(a(0, 1) + a(1, 0)) / s, s / 4, (a(1, 2) + a(2, 1)) / s, (a(0, 2) - a(2, 0)) / s],
        [(a(0, 2) + a(2, 0)) / s, (a(1, 2) + a(2, 1)) / s, s / 4, (a(1, 0) - a(0, 1)) / s],
        [(a(2, 1) - a(1, 2)) / s, (a(0, 2) - a(2, 0)) / s, (a(1, 0) - a(0, 1)) / s, s / 4],
    ]
    for i in range(4):
        q = np.stack(c[i], -1)
        out[k == i] = q[k == i]
    return out / np.linalg.norm(out, axis=-1, keepdims=True)


class Library:
    def __init__(self, path):
        b = open(path, "rb").read()
        n = struct.unpack("<I", b[12:16])[0]
        self.j = j = json.loads(b[20 : 20 + n])
        self.bin = b[28 + n :]
        self.names = [x.get("name") for x in j["nodes"]]
        self.under = [-1] * len(self.names)
        for i, x in enumerate(j["nodes"]):
            for c in x.get("children", []):
                self.under[c] = i
        self.order = []
        todo = [i for i, u in enumerate(self.under) if u < 0]
        while todo:
            i = todo.pop()
            self.order.append(i)
            todo += j["nodes"][i].get("children", [])
        self.moves = {a["name"]: a for a in j["animations"]}
        self.rest = self.world({})

    def read(self, i):
        a = self.j["accessors"][i]
        v = self.j["bufferViews"][a["bufferView"]]
        k = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        assert a["componentType"] == 5126
        return np.frombuffer(self.bin, np.float32, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], k).astype(float)

    def world(self, local, many=1):
        R, P = {}, {}
        for i in self.order:
            x = self.j["nodes"][i]
            q = local.get((i, "rotation"), np.tile(np.array(x.get("rotation", [0, 0, 0, 1]), float), (many, 1)))
            t = local.get((i, "translation"), np.tile(np.array(x.get("translation", [0, 0, 0]), float), (many, 1)))
            s = np.array(x.get("scale", [1, 1, 1]), float)
            m, u = mat(q), self.under[i]
            if u < 0:
                R[i], P[i] = m, t
            else:
                R[i], P[i] = R[u] @ m, P[u] + np.einsum("nij,nj->ni", R[u] * self.size[u], t)
            self.size = getattr(self, "size", {})
            self.size[i] = s[0] * (self.size[u] if u >= 0 else 1)
        return {self.names[i]: (R[i], P[i]) for i in self.order}

    def move(self, name, rate=RATE):
        a = self.moves[name]
        ts = [self.read(s["input"])[:, 0] for s in a["samplers"]]
        end = max(t[-1] for t in ts)
        many = max(int(round(end * rate)), 1)
        at = np.arange(many + 1) / many * end
        local = {}
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]
            t, x = ts[c["sampler"]], self.read(s["output"])
            if s.get("interpolation") == "CUBICSPLINE":
                x = x[1::3]
            if c["target"]["path"] == "rotation":
                f = np.sign((x[1:] * x[:-1]).sum(1))
                x[1:] *= np.cumprod(np.where(f == 0, 1, f))[:, None]
            v = np.stack([np.interp(at, t, x[:, k]) for k in range(x.shape[1])], 1)
            local[(c["target"]["node"], c["target"]["path"])] = v
        return self.world(local, many + 1), end


THEIRS = {
    "hips": "pelvis", "waist": "spine_01", "chest": "spine_03", "neck": "neck_01", "head": "Head",
    "shoulder": "clavicle", "uarm": "upperarm", "elbow": "upperarm", "farm": "lowerarm", "twist": "lowerarm",
    "hand": "hand", "grip": "middle_01", "curl": "middle_02", "hip": "thigh", "thigh": "thigh", "knee": "calf",
    "shin": "calf", "foot": "foot", "toes": "ball",
}  # fmt: skip
UP, AHEAD = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])


def frame(way, side):
    a = nrm(way)
    b = nrm(np.cross(a, side))
    return np.stack([a, b, np.cross(a, b)], -1)


def theirs(b):
    s = b[-2:] if b[-2:] in ("_l", "_r") else ""
    n = THEIRS[b[:-2] if s else b]
    return n + s


class Retold:
    """their movements on the bones of a body"""

    def __init__(self, sex):
        self.b = b = Body(sex)
        self.p = b.p
        self.off = np.array([b.p[i] - (b.p[PARENT[i]] if PARENT[i] >= 0 else 0) for i in range(len(BONES))])
        j = joints(b.apose)
        self.tips = {}
        for a, s in (("l", "_l"), ("r", "_r")):
            M = b.M[I["hand" + s]]
            go = lambda k: M[:3, :3] @ j[f"{a}-{k}"] + M[:3, 3]
            self.tips[s] = (go("finger-3-1"), go("finger-3-2"), go("finger-3-4"), go("finger-2-1") - go("finger-5-1"))

    def ways(self, L):
        """for each bone the turn from how it stands here to how it stood there"""
        A, b = {}, self.b.at
        for n in BONES:
            s = n[-2:] if n[-2:] in ("_l", "_r") else ""
            k = n[:-2] if s else n
            r = lambda x: L.rest[x][1][0]
            if k in ("hips", "waist", "chest", "neck", "head"):
                A[n] = np.eye(3)
            elif k in ("uarm", "elbow"):
                A[n] = frame(r("lowerarm" + s) - r("upperarm" + s), AHEAD) @ frame(b["elbow" + s] - b["uarm" + s], AHEAD).T
            elif k in ("farm", "twist"):
                A[n] = frame(r("hand" + s) - r("lowerarm" + s), AHEAD) @ frame(b["hand" + s] - b["elbow" + s], AHEAD).T
            elif k in ("hand", "grip", "curl"):
                t = self.tips[s]
                way = {"hand": t[0] - b["hand" + s], "grip": t[1] - t[0], "curl": t[2] - t[1]}[k]
                there = {"hand": ("hand", "middle_01"), "grip": ("middle_01", "middle_02"), "curl": ("middle_02", "middle_03")}[k]
                A[n] = frame(r(there[1] + s) - r(there[0] + s), r("index_01" + s) - r("pinky_01" + s)) @ frame(way, t[3]).T
            elif k in ("hip", "thigh"):
                A[n] = frame(r("calf" + s) - r("thigh" + s), AHEAD) @ frame(b["knee" + s] - b["thigh" + s], AHEAD).T
            elif k in ("knee", "shin"):
                A[n] = frame(r("foot" + s) - r("calf" + s), AHEAD) @ frame(b["foot" + s] - b["knee" + s], AHEAD).T
            elif k == "foot":
                # Feet stand flat here as there, and point ahead as they do.
                f, g = r("ball" + s) - r("foot" + s), b["toes" + s] - b["foot" + s]
                A[n] = frame(f * [1, 0, 1], UP) @ frame(g * [1, 0, 1], UP).T
            elif k == "toes":
                A[n] = A["foot" + s]
            else:
                A[n] = np.eye(3)
        return A

    def told(self, L, name, stand=0.0, narrow=1.0):
        """turns of all bones in the world and where the hips are, picture by picture. `stand` straightens the legs"""
        w, end = L.move(name)
        A = self.ways(L)
        many = len(w["pelvis"][1])
        R = np.zeros((many, len(BONES), 3, 3))
        for i, n in enumerate(BONES):
            t = theirs(n)
            R[:, i] = w[t][0] @ L.rest[t][0][0].T @ A[n]
        for s in ("_l", "_r"):
            # The lower arm turns with the hand, half the way.
            R[:, I["twist" + s]] = halfway(R[:, I["farm" + s]], R[:, I["hand" + s]])
            R[:, I["elbow" + s]] = halfway(R[:, I["uarm" + s]], R[:, I["farm" + s]])
            R[:, I["knee" + s]] = halfway(R[:, I["thigh" + s]], R[:, I["shin" + s]])
            R[:, I["hip" + s]] = halfway(R[:, I["hips"]], R[:, I["thigh" + s]])
        size = self.b.at["thigh_l"][1] / L.rest["thigh_l"][1][0][1]
        # Where the middle between the thighs is, from there to here.
        mid = (w["thigh_l"][1] + w["thigh_r"][1]) / 2 * size
        hips = mid - np.einsum("nij,j->ni", R[:, 0], (self.b.at["thigh_l"] + self.b.at["thigh_r"]) / 2 - self.p[0])
        hips[:, 1] += stand
        feet = {}
        for s in ("_l", "_r"):
            to = w["foot" + s][1] * size
            to[:, 1] += self.b.at["foot" + s][1] - L.rest["foot" + s][1][0][1] * size
            c = mid.mean(0) * [1, 0, 1]
            to = (to - c) * [narrow, 1, narrow] + c
            feet[s] = to
        m = Move(self, R, hips, end)
        for s in ("_l", "_r"):
            m.reach("leg", s, feet[s])
        return m


def halfway(a, b):
    q, r = quat(a), quat(b)
    r = r * np.sign((q * r).sum(-1, keepdims=True) + 1e-12)
    return mat(q + r)


class Move:
    def __init__(self, on, R, hips, end):
        self.on, self.R, self.hips, self.end = on, R, hips, end

    def places(self):
        P = np.zeros(self.R.shape[:2] + (3,))
        for i in range(len(BONES)):
            u = PARENT[i]
            P[:, i] = self.hips if u < 0 else P[:, u] + np.einsum("nij,j->ni", self.R[:, u], self.on.off[i])
        return P

    def reach(self, limb, s, to, pole=None):
        """bends a leg or an arm so that ankle or wrist is at `to`"""
        up, low, end = {"leg": ("thigh", "shin", "foot"), "arm": ("uarm", "farm", "hand")}[limb]
        P = self.places()
        a, k, e = (P[:, I[x + s]] for x in (up, low, end))
        l1, l2 = np.linalg.norm(k - a, axis=1), np.linalg.norm(e - k, axis=1)
        d = to - a
        r = np.clip(np.linalg.norm(d, axis=1), abs(l1 - l2) + 0.01, (l1 + l2) * 0.998)
        way = nrm(d)
        out = (k - a) if pole is None else np.broadcast_to(pole, a.shape)
        out = out - way * (out * way).sum(1, keepdims=True)
        out = nrm(out + 1e-9)
        x = (l1**2 - l2**2 + r**2) / (2 * r)
        h = np.sqrt(np.maximum(l1**2 - x**2, 0))
        k2 = a + way * x[:, None] + out * h[:, None]
        e2 = a + way * r[:, None]
        for i in range(len(a)):
            T1 = between(k[i] - a[i], k2[i] - a[i])
            T2 = between(T1 @ (e[i] - k[i]), e2[i] - k2[i]) @ T1
            for b in {"leg": ("thigh",), "arm": ("uarm",)}[limb]:
                self.R[i, I[b + s]] = T1 @ self.R[i, I[b + s]]
            for b in {"leg": ("shin",), "arm": ("farm", "twist")}[limb]:
                self.R[i, I[b + s]] = T2 @ self.R[i, I[b + s]]
        mid, x, y = {"leg": ("knee", "thigh", "shin"), "arm": ("elbow", "uarm", "farm")}[limb]
        self.R[:, I[mid + s]] = halfway(self.R[:, I[x + s]], self.R[:, I[y + s]])
        return self

    def hand(self, s, fingers, thumb, much=1.0):
        """the hand so that its fingers point along `fingers`, and the thumb's side is towards `thumb`"""
        t = self.on.tips[s]
        F = frame(t[0] - self.on.b.at["hand" + s], t[3])
        many = len(self.R)
        fingers, thumb = np.broadcast_to(fingers, (many, 3)), np.broadcast_to(thumb, (many, 3))
        for i in range(many):
            H = frame(fingers[i], thumb[i]) @ F.T
            rel = [self.R[i, I["hand" + s]].T @ self.R[i, I[x + s]] for x in ("grip", "curl")]
            self.R[i, I["hand" + s]] = H
            for x, r in zip(("grip", "curl"), rel):
                self.R[i, I[x + s]] = H @ r
        self.R[:, I["twist" + s]] = halfway(self.R[:, I["farm" + s]], self.R[:, I["hand" + s]])
        return self

    def grip(self, s, much):
        """fingers bent: 0 straight, 1 a fist"""
        t = self.on.tips[s]
        # They bend round the line across the palm.
        across = nrm(t[3])
        way = nrm(t[0] - self.on.b.at["hand" + s])
        palm = nrm(np.cross(across, way)) * (1 if s == "_l" else -1)
        axis = np.cross(way, palm)
        much = np.broadcast_to(much, len(self.R))
        for i in range(len(self.R)):
            for b, a in (("grip", 1.35), ("curl", 2.6)):
                self.R[i, I[b + s]] = self.R[i, I["hand" + s]] @ about(axis, a * much[i])
        return self

    def lean(self, bones, axis, much):
        """turns some of the middle, and all that hangs from it, round an axis of the world"""
        much = np.broadcast_to(much, len(self.R))
        for b in bones:
            kids = [i for i in range(len(BONES)) if under(i, I[b])]
            for n in range(len(self.R)):
                self.R[n, kids] = about(axis, much[n] / len(bones)) @ self.R[n, kids]
        return self


def under(i, u):
    while i >= 0:
        if i == u:
            return True
        i = PARENT[i]
    return False


def about(axis, a):
    k = nrm(np.asarray(axis, float))
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


if __name__ == "__main__":
    L = Library(sys.argv[1])
    for n in ("pelvis", "spine_01", "spine_03", "Head", "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l", "middle_01_l", "index_01_l", "pinky_01_l", "thigh_l", "calf_l", "foot_l", "ball_l", "ball_leaf_l"):
        print(n, L.rest[n][1][0].round(3).tolist())
    for lib in sys.argv[1:3]:
        L = Library(lib)
        for m in L.moves:
            w, end = L.move(m)
            p = w["pelvis"][1]
            print(m, round(end, 2), "hips", p[0].round(2).tolist(), "to", p[-1].round(2).tolist(), "low", p[:, 1].min().round(2), "feet", w["foot_l"][1][0].round(2).tolist())
