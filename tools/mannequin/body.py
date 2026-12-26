"""MakeHuman's base mesh as somebody of a sex and a build. The mesh and its targets are CC0."""

import os
import sys
import numpy as np

D = sys.argv[1]  # the folder with MakeHuman's files


def load():
    v = []
    g = {}
    cur = None
    for l in open(os.path.join(D, "base.obj")):
        p = l.split()
        if not p:
            continue
        if p[0] == "v":
            v.append([float(x) for x in p[1:4]])
        elif p[0] == "g":
            cur = p[1]
            g.setdefault(cur, [])
        elif p[0] == "f":
            g[cur].append([int(x.split("/")[0]) - 1 for x in p[1:]])
    return np.array(v), g


def target(name, n):
    d = np.zeros((n, 3))
    for l in open(os.path.join(D, name)):
        p = l.split()
        if len(p) == 4 and p[0][0] != "#":
            d[int(p[0])] += [float(x) for x in p[1:]]
    return d


def shape(sex, muscle, weight, ideal=1.0):
    """muscle 0..1 from average to most, weight -1..1 from least to most, `ideal` 0..1 from anybody to a hero"""
    v, g = load()
    n = len(v)
    v = v + target(f"caucasian-{sex}-young.target", n)
    w = {"averageweight": 1 - abs(weight), ("minweight" if weight < 0 else "maxweight"): abs(weight)}
    for m, a in (("averagemuscle", 1 - muscle), ("maxmuscle", muscle)):
        for k, b in w.items():
            if a * b == 0:
                continue
            v = v + a * b * target(f"universal-{sex}-young-{m}-{k}.target", n)
            v = v + a * b * ideal * target(f"prop-{sex}-{m}-{k}.target", n)
    v = v * 0.1
    j = {k[6:]: v[np.unique(f)].mean(0) for k, f in g.items() if k.startswith("joint-")}
    low = v[np.unique(g["body"])][:, 1].min()
    v[:, 1] -= low
    for k in j:
        j[k][1] -= low
    return v, g, j
