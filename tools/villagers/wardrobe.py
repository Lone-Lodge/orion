"""Makes the clothes of a sex and keeps them in a folder: python wardrobe.py male out [names]"""

import sys, time
from garments import *
from heads import with_head
from people import PEOPLE

UNDER = {
    # name: how it is made, and what it lies on
    "male": {
        "hose": (lambda d, on: d.legs(fitted=True), ()),
        "trousers": (lambda d, on: d.legs(), ()),
        "boots": (lambda d, on: d.boots(), ()),
        "shirt": (lambda d, on: d.top(), ()),
        "rolled": (lambda d, on: d.top(sleeve=0.52, neck=(0.075, 0.09, 0.0)), ()),
        "jerkin": (lambda d, on: d.top(sleeve=0.0, wide=0.0, neck=(0.085, 0.16, 0.01), ease=0.0, blouse=0.0, low=0.16, over=0.022, fitted=True, frames=4), ("shirt",)),
        "kilt": (lambda d, on: d.skirt(0.47, 1.35, 1.35, waist_out=0.014, on=on), ("trousers",)),
        "robe": (lambda d, on: d.skirt(0.10, 1.4, 1.5, waist_out=0.014, on=on), ("trousers",)),
        "mantle": (lambda d, on: d.cape(0.36, on=on), ("shirt",)),
        "cloak": (lambda d, on: d.cape(1.05, flare=0.36, slope=0.9, front=0.35, on=on), ("shirt", "kilt")),
        "belt": (lambda d, on: d.belt(on), ("shirt", "kilt")),
        "straw": (lambda d, on: d.hat(), ()),
        "felt": (lambda d, on: d.hat(0.045, 0.125, 0.0, -0.045, 0.9, 0.003, -0.10), ()),
        "coif": (lambda d, on: d.coif(heads(d)), ()),
        "apron": (lambda d, on: d.apron(0.42, on=on), ("kilt",)),
    },
    "female": {
        "hose": (lambda d, on: d.legs(fitted=True), ()),
        "boots": (lambda d, on: d.boots(0.13), ()),
        "belt": (lambda d, on: d.belt(on, 0.022), ("bodice", "skirt")),
        "straw": (lambda d, on: d.hat(), ()),
        "felt": (lambda d, on: d.hat(0.045, 0.125, 0.0, -0.045, 0.9, 0.003, -0.10), ()),
        "coif": (lambda d, on: d.coif(heads(d)), ()),
        "bodice": (lambda d, on: d.top(wide=0.008, neck=(0.10, 0.10, 0.02), fitted=True), ()),
        "shift": (lambda d, on: d.top(sleeve=0.55, neck=(0.11, 0.09, 0.02), ease=0.02), ()),
        "corset": (lambda d, on: d.top(sleeve=0.0, wide=0.0, neck=(0.105, 0.17, 0.05), fitted=True, low=0.09, over=0.008, frames=4), ("shift",)),
        "skirt": (lambda d, on: d.skirt(0.05, 1.6, 1.6, waist_out=0.014), ()),
        "overskirt": (lambda d, on: d.skirt(0.24, 1.6, 2.1, waist_out=0.022, on=on), ("skirt",)),
        "apron": (lambda d, on: d.apron(0.22, 0.2, on=on, out=0.03), ("skirt",)),
        "shawl": (lambda d, on: d.cape(0.42, flare=0.5, on=on, out=0.02), ("bodice",)),
        "veil": (lambda d, on: d.veil(), ()),
    },
}


def heads(d):
    """all that are to go under one cap: without what sticks out of their ears, but with the whole crown"""
    L = lap(len(d.b.v), d.body[1])
    on_top = np.unique(d.body[1])
    on_top = on_top[d.b.v[on_top, 1] > d.b.at["head"][1] - 0.02]
    f = ss(0.09, 0.13, d.b.v[:, 1] - d.b.at["head"][1])[:, None]
    all_ = [with_head(d.b, s) for s in PEOPLE[d.b.sex]]
    return [(h * f + smooth(h, L, 25) * (1 - f))[on_top] for h in all_]


def made(sex, name, folder, d=None):
    at = f"{folder}/{sex}_{name}.npz"
    if not os.path.exists(at):
        d = d or Dresser(sex)
        make, on = UNDER[sex][name]
        worn = [made(sex, k, folder, d)[:2] for k in on]
        t0 = time.time()
        v, t, r = make(d, under(worn))
        v, t, used = only_those(v, t)
        r = r[used]
        if name == "veil":
            v = over_heads(v, t, heads(d))
        elif name == "corset":
            v = outside(v, t, [*worn, made(sex, "skirt", folder, d)[:2]])
        else:
            v = outside(v, t, worn)
        np.savez(at, v=v, t=t, r=r)
        print(sex, name, len(v), len(t), round(time.time() - t0), "s", flush=True)
    k = np.load(at)
    return k["v"], k["t"], k["r"]


if __name__ == "__main__":
    for name in sys.argv[3:] or UNDER[sys.argv[1]]:
        made(sys.argv[1], name, sys.argv[2])
