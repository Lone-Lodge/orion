"""The faces: each is a sum of MakeHuman's targets, picked by a number."""

import numpy as np
from mh import *

ROOM = {
    # What changes in a face, and how much at most to each side.
    "nose/nose-scale-horiz": ("decr", "incr", 0.7), "nose/nose-scale-vert": ("decr", "incr", 0.6),
    "nose/nose-hump": ("decr", "incr", 0.8), "nose/nose-curve": ("concave", "convex", 0.7),
    "nose/nose-point": ("down", "up", 0.7), "nose/nose-width1": ("decr", "incr", 0.6),
    "nose/nose-width3": ("decr", "incr", 0.8), "nose/nose-volume": ("decr", "incr", 0.5),
    "mouth/mouth-scale-horiz": ("decr", "incr", 0.6), "mouth/mouth-lowerlip-volume": ("decr", "incr", 0.7),
    "mouth/mouth-upperlip-volume": ("decr", "incr", 0.7), "mouth/mouth-angles": ("down", "up", 0.5),
    "chin/chin-width": ("decr", "incr", 0.8), "chin/chin-height": ("decr", "incr", 0.6),
    "chin/chin-prominent": ("decr", "incr", 0.7), "chin/chin-bones": ("decr", "incr", 0.7),
    "forehead/forehead-scale-vert": ("decr", "incr", 0.5), "forehead/forehead-nubian": ("decr", "incr", 0.4),
    "eyebrows/eyebrows-trans": ("down", "up", 0.6), "eyebrows/eyebrows-angle": ("down", "up", 0.6),
    "head/head-fat": ("decr", "incr", 0.7), "neck/neck-scale-horiz": ("decr", "incr", 0.3),
}  # fmt: skip
BOTH = {
    "cheek/{}-cheek-bones": ("decr", "incr", 0.7), "cheek/{}-cheek-volume": ("decr", "incr", 0.7),
    "eyes/{}-eye-scale": ("decr", "incr", 0.4), "eyes/{}-eye-height2": ("decr", "incr", 0.5),
    "eyes/{}-eye-trans": ("in", "out", 0.4), "eyes/{}-eye-bag": ("decr", "incr", 0.6),
    "ears/{}-ear-scale": ("decr", "incr", 0.6), "ears/{}-ear-rot": ("backward", "forward", 0.4),
}  # fmt: skip
FORMS = ["oval", "round", "rectangular", "square", "triangular", "diamond", None, None]


def features(seed, much=1.0):
    r = np.random.default_rng(seed)
    out = []
    for name, (low, high, most) in ROOM.items():
        x = np.clip(r.normal(0, 0.5), -1, 1) * most * much
        out.append((f"{name}-{low if x < 0 else high}", abs(x)))
    for name, (low, high, most) in BOTH.items():
        x = np.clip(r.normal(0, 0.5), -1, 1) * most * much
        for side in "lr":
            # No face is the same on both sides.
            y = x + r.normal(0, 0.07)
            out.append((f"{name.format(side)}-{low if y < 0 else high}", abs(y)))
    form = FORMS[r.integers(len(FORMS))]
    if form:
        out.append((f"head/head-{form}", r.uniform(0.3, 0.7)))
    return out


def exists(name):
    return os.path.exists(f"{DATA}/targets/{name}.target")
