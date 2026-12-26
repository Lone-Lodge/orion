"""Movements of real people out of a file that `packed` of the orb `mimic` made, on the bones of a body."""

from moves import *

HIGH = 1.75
# As `person(1.75)` of `motion` is built: from the hips to a thigh, and how long thigh, shin and sole are.
HIP, THIGH, SHIN, SOLE = np.array([0.052, -0.01, 0]) * HIGH, 0.24 * HIGH, 0.24 * HIGH, 0.04 * HIGH
DOWN = np.array([0, -1.0, 0])


def read(path):
    """name -> places of the hips and 15 turns: hips, chest, head, then upper, lower and end of arms and legs"""
    s = open(path, "rb").read()
    head, body = s.split(b"\n", 1)
    out, at = {}, 0
    for said in head.decode().split(";"):
        name, many = said.split("|")[:2]
        a = np.frombuffer(body, "<i2", int(many) * 48, at).reshape(-1, 48).astype(float)
        at += int(many) * 96
        # Round to where it began.
        a = np.concatenate([a, a[:1]])
        q = a[:, 3:].reshape(len(a), 15, 3) / 32767
        q = np.concatenate([q, np.sqrt(np.maximum(1 - (q**2).sum(-1, keepdims=True), 0))], -1)
        out[name] = a[:, :3] / 1000, mat(q)
    return out


def onto(a, b):
    """the shortest turn from one way to another"""
    a, b = nrm(a), nrm(b)
    v, c = np.cross(a, b), a @ b
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def recorded(r, path, sit):
    """`sit` is where the hips of who sits are to be"""
    out, b = {}, r.b.at
    for name, (at, q) in read(path).items():
        hips, chest, head = q[:, 0], q[:, 1], q[:, 2]
        R = np.zeros((len(at), len(BONES), 3, 3))
        R[:, I["hips"]], R[:, I["waist"]], R[:, I["chest"]] = hips, halfway(hips, chest), chest
        R[:, I["neck"]], R[:, I["head"]] = halfway(chest, head), head
        size = b["thigh_l"][1] / (THIGH + SHIN + SOLE)
        feet = {}
        for s, arm, leg, x in (("_l", 3, 9, 1), ("_r", 6, 12, -1)):
            upper, lower, tip = (q[:, arm + k] for k in range(3))
            up, low = onto(b["elbow" + s] - b["uarm" + s], DOWN), onto(b["hand" + s] - b["elbow" + s], DOWN)
            hand = tip @ onto(r.tips[s][0] - b["hand" + s], DOWN)
            R[:, I["uarm" + s]], R[:, I["farm" + s]] = upper @ up, lower @ low
            R[:, I["shoulder" + s]] = halfway(chest, halfway(chest, upper @ up))
            R[:, I["elbow" + s]] = halfway(upper @ up, lower @ low)
            R[:, I["twist" + s]] = halfway(lower @ low, hand)
            for k in ("hand", "grip", "curl"):
                R[:, I[k + s]] = hand
            thigh, shin, foot = (q[:, leg + k] for k in range(3))
            a, c = onto(b["knee" + s] - b["thigh" + s], DOWN), onto(b["foot" + s] - b["knee" + s], DOWN)
            R[:, I["thigh" + s]], R[:, I["shin" + s]] = thigh @ a, shin @ c
            R[:, I["knee" + s]], R[:, I["hip" + s]] = halfway(thigh @ a, shin @ c), halfway(hips, thigh @ a)
            R[:, I["foot" + s]] = R[:, I["toes" + s]] = foot
            ankle = at + hips @ (HIP * [x, 1, 1]) + thigh @ (DOWN * THIGH) + shin @ (DOWN * SHIN)
            feet[s] = ankle * size + [0, b["foot" + s][1] - SOLE * size, 0]
        mid = (at + hips @ (HIP * [0, 1, 1])) * size
        place = mid - np.einsum("nij,j->ni", hips, (b["thigh_l"] + b["thigh_r"]) / 2 - r.p[0])
        # Over its own place, with a foot on the ground, or down on the bench.
        both = (feet["_l"] + feet["_r"]) / 2
        low = np.percentile(np.minimum(feet["_l"][:, 1], feet["_r"][:, 1]), 8) - b["foot_l"][1]
        if name.startswith("sit"):
            to = sit - place.mean(0)
            place = place + to
            feet = {s: f + [to[0], -low, to[2]] for s, f in feet.items()}
        else:
            to = [-both[:, 0].mean(), -low, -both[:, 2].mean()]
            place = place + to
            feet = {s: f + to for s, f in feet.items()}
        m = Move(r, R, place, (len(at) - 1) / RATE)
        for s in ("_l", "_r"):
            m.reach("leg", s, feet[s])
            # Nobody goes about with the fingers straight.
            m.grip(s, 0.22)
        out[name.replace(" and ", " ").replace("pick up", "take").replace(" ", "_")] = m
    return out
