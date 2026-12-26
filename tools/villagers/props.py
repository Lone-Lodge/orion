"""What they hold: a lute, a flute, a drum, a mug and a basket, laid where the hands are in the movement.

python props.py UAL1.glb UAL2.glb tiles"""

import sys
from made import *
from sheet import normals


def turned(outline, many=20, axis=(0, 1, 0)):
    """something made on a lathe: (how far out, how far along) from end to end"""
    a = np.arange(many) / many * 2 * np.pi
    V, F, U = [], [], []
    for k, (r, h) in enumerate(outline):
        V.append(np.stack([np.sin(a) * r, np.full(many, h), np.cos(a) * r], 1))
    i, j = np.arange(many), (np.arange(many) + 1) % many
    n = len(outline)
    for k in range(n - 1):
        u0, u1, v0, v1 = i / many, (i + 1) / many, np.full(many, k / (n - 1)), np.full(many, (k + 1) / (n - 1))
        F += [np.stack([i + k * many, j + k * many, j + (k + 1) * many], 1), np.stack([i + k * many, j + (k + 1) * many, i + (k + 1) * many], 1)]
        U += [np.stack([np.stack([u0, v0], 1), np.stack([u1, v0], 1), np.stack([u1, v1], 1)], 1), np.stack([np.stack([u0, v0], 1), np.stack([u1, v1], 1), np.stack([u0, v1], 1)], 1)]
    V = np.concatenate(V) @ between([0, 1, 0], axis).T
    return V, np.concatenate(F), np.concatenate(U)


def joined(*parts):
    at, V, F, U, n = 0, [], [], [], len(parts)
    for k, (v, f, u) in enumerate(parts):
        V.append(v)
        F.append(f + at)
        # Each part has a strip of the tile to itself.
        U.append((u * 0.94 + 0.03 + [0, k]) / [1, n])
        at += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(U)


def tile(shades, wide=192, high=64, seed=1, grain=0.25, weave=0.0):
    """a strip for each part, wood as it grows or straw as it is plaited"""
    r = np.random.default_rng(seed)
    out = []
    for s in shades:
        n = np.repeat(r.normal(size=(high, 1)), wide, 1) * 0.5 + np.repeat(r.normal(size=(high, wide // 8)), 8, 1) * 0.35 + r.normal(size=(high, wide)) * 0.25
        y, x = np.mgrid[:high, :wide]
        w = np.sin(x * np.pi / 6) * np.sin(y * np.pi / 4 + np.pi / 2 * ((x // 6) % 2)) * weave
        out.append(np.clip(s * (1 + grain * n + w), 0.03, 1))
    return np.repeat(np.concatenate(out)[..., None], 3, 2) ** (1 / 2.2)


def main():
    libs = [Library(p) for p in sys.argv[1:3]]
    for sex in ("male", "female"):
        r = Retold(sex)
        M = moves_of(r, libs)
        size = r.b.at["neck"][1] / 1.498

        def give(name, move, bone, parts, pic, at=0.5):
            """`parts` stand where they are to be seen in the middle of the movement; back to where the bone rests"""
            m = M[move]
            i = int(at * (len(m.R) - 1))
            P, k = m.places()[i, I[bone]], I[bone]
            v, t, u = joined(*parts)
            v = (v - P) @ m.R[i, k] + r.b.p[k]
            w = np.zeros((len(v), len(BONES)))
            w[:, k] = 1
            np.savez_compressed(f"{sys.argv[3]}/{sex}_{name}.npz", v=v, t=t, w=w, more=0 * v, uv=u, colour=(np.clip(pic, 0, 1) * 255).astype(np.uint8), Nv=normals(v, t), slot=np.zeros(len(t), int))
            print(sex, name, len(t), flush=True)

        def of(move, at=0.5):
            m = M[move]
            i = int(at * (len(m.R) - 1))
            return m.places()[i], m.R[i]

        # The lute lies before the belly with its neck to the left.
        P, R = of("lute")
        a, b = P[I["hand_r"]], P[I["hand_l"]]
        grip = b + R[I["hand_l"]] @ (r.tips["_l"][0] - r.b.at["hand_l"]) * 0.8
        body = P[I["chest"]] * [0, 1, 0] + np.array([P[I["chest"]][0] - 0.10, -0.10, P[I["chest"]][2] + 0.185]) * 1.0
        way = nrm(grip - body)
        v, f, u = turned([(0.001, -0.20), (0.08, -0.185), (0.135, -0.12), (0.145, -0.05), (0.115, 0.04), (0.06, 0.13), (0.028, 0.18)], 20)
        v = v * [1, 1, 0.62]
        v[:, 2] = np.minimum(v[:, 2], 0.022)
        face = nrm(np.array([0, 0.18, 1]) - way * (np.array([0, 0.18, 1]) @ way))
        B = np.stack([np.cross(way, face), way, face], 1)
        far = np.linalg.norm(grip - body) + 0.06
        n1 = turned([(0.024, 0.15), (0.019, far), (0.022, far + 0.01), (0.001, far + 0.012)], 8)
        n2 = turned([(0.018, 0), (0.026, 0.04), (0.020, 0.13), (0.001, 0.135)], 6, (0, 0.25, -1))
        n2 = (n2[0] + [0, far, 0], n2[1], n2[2])
        hole = turned([(0.036, 0.0215), (0.034, 0.0245), (0.001, 0.0246)], 14, (0, 0, 1))
        hole = (hole[0] + [0, 0.0, 0.0], hole[1], hole[2])
        parts = [((p[0] * [1, 1, 1]) @ B.T + body, p[1], p[2]) for p in ((v, f, u), n1, n2, hole)]
        give("lute", "lute", "chest", parts, tile([0.62, 0.34, 0.26, 0.08]))
        # The flute goes down from the mouth.
        P, R = of("flute")
        mouth = P[I["head"]] + R[I["head"]] @ (np.array([0, 0.005, 0.108]) * size)
        way = nrm(np.array([0, -0.72, 0.69]))
        v, f, u = turned([(0.001, -0.004), (0.009, 0), (0.011, 0.03), (0.0095, 0.05), (0.0095, 0.33), (0.014, 0.36), (0.015, 0.385), (0.001, 0.386)], 9, way)
        give("flute", "flute", "head", [(v * size + mouth, f, u)], tile([0.5], seed=2))
        # The drum hangs before the belly, and has two sticks.
        P, R = of("drum")
        at = P[0] + np.array([0.05, 0.075, 0.265]) * size
        v, f, u = turned([(0.001, -0.10), (0.138, -0.10), (0.146, -0.098), (0.146, -0.075), (0.140, -0.07), (0.140, 0.07), (0.146, 0.075), (0.146, 0.098), (0.138, 0.10), (0.001, 0.101)], 22, (0, 1, 0.16))
        v2 = turned([(0.152, -0.012), (0.156, 0.0), (0.152, 0.012)], 22, (0, 1, 0.16))
        give("drum", "drum", "hips", [(v * size + at, f, u), (v2[0] * size + at, v2[1], v2[2])], tile([0.55, 0.2], seed=3))
        for s in ("_l", "_r"):
            h, t = P[I["hand" + s]], r.tips[s]
            palm = h + R[I["hand" + s]] @ (t[0] - r.b.at["hand" + s]) * 0.95
            to = nrm(at + np.array([0, 0.10, 0]) * size - palm + 1e-6)
            v, f, u = turned([(0.001, -0.07), (0.008, -0.065), (0.007, 0.17), (0.014, 0.185), (0.014, 0.20), (0.001, 0.21)], 7, to)
            give("stick" + s, "drum", "hand" + s, [(v + palm, f, u)], tile([0.6], seed=4))
        # A mug in the left hand, as they drink with it.
        P, R = of("drink", 0.5)
        h, t = P[I["hand_l"]], r.tips["_l"]
        palm = h + R[I["hand_l"]] @ (t[0] - r.b.at["hand_l"]) * 1.0 + R[I["hand_l"]] @ nrm(np.cross(nrm(t[3]), nrm(t[0] - r.b.at["hand_l"]))) * 0.045
        up = nrm(R[I["hand_l"]] @ nrm(t[3]))
        v, f, u = turned([(0.001, -0.055), (0.036, -0.055), (0.040, -0.03), (0.037, 0.02), (0.038, 0.055), (0.034, 0.056), (0.032, 0.03), (0.001, 0.028)], 14, up)
        give("mug", "drink", "hand_l", [(v + palm, f, u)], tile([0.45], seed=5))
        # A basket between both hands, held against the belly.
        P, R = of("carry", 0.25)
        a, b = P[I["grip_l"]], P[I["grip_r"]]
        at = (a + b) / 2 + np.array([0, 0.055, 0.03])
        wide = max(np.linalg.norm(a - b) / 2 - 0.02, 0.15)
        v, f, u = turned([(0.001, -0.095), (0.78, -0.095), (0.90, -0.05), (1.0, 0.03), (1.04, 0.075), (1.06, 0.09), (1.0, 0.094), (0.95, 0.06), (0.001, 0.055)], 22)
        v = v * [wide, 1, wide * 0.8]
        inside = [turned([(0.001, -0.05), (0.04, -0.03), (0.05, 0.0), (0.04, 0.03), (0.001, 0.05)], 8, d) for d in ((1, 0.3, 0), (0.2, 0.3, 1), (-1, 0.5, 0.4), (0.5, 1, -0.6), (-0.4, 0.4, -1))]
        spots = [(0.45, 0.075, 0.1), (0.05, 0.085, 0.42), (-0.45, 0.075, 0.05), (0.1, 0.10, -0.25), (-0.15, 0.08, -0.5)]
        parts = [(v + at, f, u)] + [(p[0] * 1.15 + at + np.array(s) * [wide, 1, wide * 0.8], p[1], p[2]) for p, s in zip(inside, spots)]
        give("basket", "carry", "chest", parts, tile([0.5, 0.8, 0.72, 0.85, 0.7, 0.8], seed=6, weave=0.35))


if __name__ == "__main__":
    main()
