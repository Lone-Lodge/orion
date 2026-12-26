"""The two bodies that clothes are made on, with their arms down, and what holds each corner."""

from people import *

BODY = {"male": dict(old=0.3, muscle=0.45, weight=0.05), "female": dict(old=0.25, muscle=0.35, weight=0.05)}


def nrm(a):
    return a / np.linalg.norm(a, axis=-1, keepdims=True)


def between(a, b):
    """the turn that takes the way `a` to `b`"""
    a, b = nrm(np.asarray(a, float)), nrm(np.asarray(b, float))
    x = np.cross(a, b)
    s, c = np.linalg.norm(x), a @ b
    if s < 1e-9:
        return np.eye(3)
    k = x / s
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + s * K + (1 - c) * K @ K


def lowered(v, W, p):
    """the arms hang, a little out from the body: corners and joints"""
    M = np.tile(np.eye(4), (len(BONES), 1, 1))
    for s, x in (("_l", 1), ("_r", -1)):
        a, e, h = (p[I[b + s]] for b in ("uarm", "elbow", "hand"))
        up = between(e - a, [x * 0.30, -1, -0.03])
        low = between(up @ (h - e), [x * 0.22, -1, 0.16]) @ up
        e2 = a + up @ (e - a)
        for b in SIDE[1:8]:
            t, at, to = (up, a, a) if b == "uarm" else (low, e, e2)
            M[I[b + s]][:3, :3] = t
            M[I[b + s]][:3, 3] = to - t @ at
        half = between([1, 0, 0], up @ [1.0, 0, 0])
        # What lies under the arm goes half the way with it.
    out = np.einsum("vb,bij,vj->vi", W, M, np.c_[v, np.ones(len(v))])[:, :3]
    return out, np.array([M[i][:3, :3] @ p[i] + M[i][:3, 3] for i in range(len(BONES))]), M


WEIGHTS = weights()


class Body:
    def __init__(self, sex, **more):
        k = BODY[sex] | more
        v = grounded(person(sex, (1, 0, 0), k["old"], k["muscle"], k["weight"]))
        self.sex = sex
        self.apose = v
        self.v, self.p, self.M = lowered(v, WEIGHTS, places(joints(v)))
        self.at = {b: self.p[i] for b, i in I.items()}
