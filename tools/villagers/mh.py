"""MakeHuman's base mesh as somebody of a sex, an age and a build, with a face, hair and eyes.

The mesh, its targets, skins and hair are CC0. DATA is the folder `makehuman/data` of the program."""

import glob
import os
import numpy as np

DATA = os.environ["MH_DATA"]  # targets, base mesh and rig: github.com/makehumancommunity/makehuman
PACK = os.environ["MH_PACK"]  # skins, hair, brows, lashes: MakeHuman's system assets

MID = ["hips", "waist", "chest", "neck", "head"]
SIDE = "shoulder uarm elbow farm twist hand grip curl hip thigh knee shin foot toes".split()
BONES = MID + [s + "_l" for s in SIDE] + [s + "_r" for s in SIDE]
I = {b: i for i, b in enumerate(BONES)}


def load():
    v, vt, g, gt, cur = [], [], {}, {}, None
    for l in open(DATA + "/3dobjs/base.obj"):
        p = l.split()
        if not p:
            continue
        if p[0] == "v":
            v.append([float(x) for x in p[1:4]])
        elif p[0] == "vt":
            vt.append([float(x) for x in p[1:3]])
        elif p[0] == "g":
            cur = p[1]
            g.setdefault(cur, [])
            gt.setdefault(cur, [])
        elif p[0] == "f":
            q = [x.split("/") for x in p[1:]]
            g[cur].append([int(x[0]) - 1 for x in q])
            gt[cur].append([int(x[1]) - 1 for x in q])
    return np.array(v) * 0.1, np.array(vt), g, gt


V0, VT, G, GT = load()
GROUP = {k: np.array(f) for k, f in G.items()}
GROUPT = {k: np.array(f) for k, f in GT.items()}
seen = {}


def target(name):
    if name not in seen:
        d = np.zeros((len(V0), 3))
        for l in open(f"{DATA}/targets/{name}.target"):
            p = l.split()
            if len(p) == 4 and p[0][0] != "#":
                d[int(p[0])] += [float(x) for x in p[1:]]
        seen[name] = d * 0.1
    return seen[name]


def person(sex, race=(1, 0, 0), old=0.0, muscle=0.3, weight=0.0, more=()):
    """race is how much european, african and asian, old 0..1, muscle 0..1, weight -1..1"""
    v = V0.copy()
    for age, a in (("young", 1 - old), ("old", old)):
        if a == 0:
            continue
        for r, b in zip(("caucasian", "african", "asian"), race):
            if b:
                v += a * b * target(f"macrodetails/{r}-{sex}-{age}")
        for m, c in (("averagemuscle", 1 - muscle), ("maxmuscle", muscle)):
            for w, e in (("averageweight", 1 - abs(weight)), ("minweight" if weight < 0 else "maxweight", abs(weight))):
                if c * e:
                    v += a * c * e * target(f"macrodetails/universal-{sex}-{age}-{m}-{w}")
    for name, much in more:
        v += much * target(name)
    return v


def joints(v):
    return {k[6:]: v[np.unique(f)].mean(0) for k, f in GROUP.items() if k.startswith("joint-")}


def grounded(v):
    v = v.copy()
    v[:, 1] -= v[np.unique(GROUP["body"])][:, 1].min()
    return v


# --- What is worn on the base mesh: hair, brows, lashes, shoes ---


def worn(name):
    """a mesh that MakeHuman ties to the base mesh, as (faces, faces in the picture, picture places, its ties)"""
    folder, stem = os.path.split(f"{PACK}/{name}")
    d = np.load(f"{folder}/{stem}.npz")
    ties, scales, on = [], {}, False
    for l in open(f"{folder}/{stem}.mhclo", errors="replace"):
        p = l.split()
        if not p or p[0][0] == "#":
            continue
        if p[0][:2] in ("x_", "y_", "z_") and p[0].endswith("scale"):
            scales["xyz".index(p[0][0])] = (int(p[1]), int(p[2]), float(p[3]))
        elif p[0] == "verts":
            on = True
        elif p[0] == "delete_verts":
            break
        elif on and p[0].isdigit():
            x = [float(q) for q in p]
            ties.append(x if len(x) == 9 else [x[0]] * 3 + [1, 0, 0, 0, 0, 0])
    return d["fvert"].astype(int), d["fuvs"].astype(int), d["texco"], np.array(ties), scales


def laid(thing, v):
    """where the corners of it are on the body `v`"""
    _, _, _, t, s = thing
    ix = t[:, :3].astype(int)
    out = (v[ix] * t[:, 3:6, None]).sum(1)
    size = np.array([abs(v[s[k][0], k] - v[s[k][1], k]) / (s[k][2] * 0.1) * 0.1 if k in s else 0.1 for k in range(3)])
    return out + t[:, 6:9] * size


def triangles(q):
    """quads, where the last corner may be the first or the third again, as triangles"""
    q = np.asarray(q)
    a = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    return a[(a[:, 0] != a[:, 1]) & (a[:, 1] != a[:, 2]) & (a[:, 0] != a[:, 2])]


# --- Bones ---

ROOT = {
    "root": "hips", "pelvis": "hips", "spine05": "waist", "spine04": "waist", "spine03": "chest", "spine02": "chest",
    "spine01": "chest", "breast": "chest", "neck": "neck", "clavicle": "shoulder", "shoulder01": "shoulder",
    "upperarm": "uarm", "lowerarm01": "farm", "lowerarm02": "twist", "wrist": "hand", "metacarpal": "hand",
    "upperleg": "thigh", "lowerleg": "shin", "foot": "foot", "toe": "toes",
}  # fmt: skip


def bone_of(name):
    side = {".L": "_l", ".R": "_r"}.get(name[-2:], "")
    stem = name[:-2] if side else name
    if stem.startswith("finger"):
        # The base of the thumb goes with the hand.
        k, i = int(stem[6]), int(stem[8])
        return ("hand" if (k, i) == (1, 1) else "grip" if i == 1 or k == 1 else "curl") + side
    for k, b in ROOT.items():
        if stem.startswith(k):
            return b if b in MID else b + side
    return "head"


def weights():
    import json

    raw = json.load(open(DATA + "/rigs/default_weights.mhw"))["weights"]
    w = np.zeros((len(V0), len(BONES)))
    for b, rows in raw.items():
        r = np.array(rows)
        np.add.at(w[:, I[bone_of(b)]], r[:, 0].astype(int), r[:, 1])
    none = w.sum(1) == 0
    w[none, 0] = 1
    return w / w.sum(1, keepdims=True)


def places(j):
    """where each bone turns"""
    p = {
        "hips": j["pelvis"], "waist": j["spine-3"], "chest": j["spine-2"], "neck": j["neck"], "head": j["head"],
    }  # fmt: skip
    for a, s in (("l", "_l"), ("r", "_r")):
        g = lambda k: j[f"{a}-{k}"]
        half = lambda x, y, t=0.5: x * (1 - t) + y * t
        p |= {
            "shoulder" + s: g("clavicle"), "uarm" + s: g("shoulder"), "elbow" + s: g("elbow"), "farm" + s: g("elbow"),
            "twist" + s: half(g("elbow"), g("hand")), "hand" + s: g("hand"), "grip" + s: g("finger-3-1"),
            "curl" + s: g("finger-3-2"), "hip" + s: g("upper-leg"), "thigh" + s: g("upper-leg"), "knee" + s: g("knee"),
            "shin" + s: g("knee"), "foot" + s: g("ankle"), "toes" + s: g("foot-1"),
        }  # fmt: skip
    return np.array([p[b] for b in BONES])


UNDER = dict(waist="hips", chest="waist", neck="chest", head="neck")
for s in ("_l", "_r"):
    for a, b in zip(SIDE, ["chest", "shoulder", "uarm", "uarm", "farm", "twist", "hand", "grip"]):
        UNDER[a + s] = b if b == "chest" else b + s
    for a, b in zip(SIDE[8:], ["hips", "hips", "thigh", "thigh", "shin", "foot"]):
        UNDER[a + s] = b if b == "hips" else b + s
PARENT = [I[UNDER[b]] if b in UNDER else -1 for b in BONES]
