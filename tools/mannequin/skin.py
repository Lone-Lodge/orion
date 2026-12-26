"""One closed smooth skin out of the base mesh: suit + hands + a head without a face."""

import bpy, numpy as np, sys
from body import *
import scipy.sparse as sp


def lap(n, f):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    e = np.concatenate([e, e[:, ::-1]])
    a = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)).tocsr()
    a.data[:] = 1
    return sp.diags(1 / np.maximum(np.asarray(a.sum(1)).ravel(), 1)) @ a


def smooth(v, L, w, it, mu=0.0):
    for _ in range(it):
        v = v + w[:, None] * 0.5 * (L @ v - v)
        if mu:
            v = v - w[:, None] * mu * (L @ v - v)
    return v


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cap(f):
    """closes open rims of quads with fans"""
    c = {}
    for q in f:
        for a, b in zip(q, q[1:] + q[:1]):
            c[(a, b)] = 1
    nxt = {b: a for a, b in c if (b, a) not in c}
    out = []
    while nxt:
        s = next(iter(nxt))
        loop = [s]
        n = nxt.pop(s)
        while n != s:
            loop.append(n)
            n = nxt.pop(n)
        out.append(loop)
    return out


def remesh(v, f, size):
    m = bpy.data.meshes.new("r")
    m.from_pydata([tuple(map(float, p)) for p in v], [], f)
    m.update()
    o = bpy.data.objects.new("r", m)
    bpy.context.scene.collection.objects.link(o)
    d = o.modifiers.new("r", "REMESH")
    d.mode = "VOXEL"
    d.voxel_size = size
    d.adaptivity = 0
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    e.calc_loop_triangles()
    nv = np.zeros(len(e.vertices) * 3)
    e.vertices.foreach_get("co", nv)
    t = np.zeros(len(e.loop_triangles) * 3, int)
    e.loop_triangles.foreach_get("vertices", t)
    nv = nv.reshape(-1, 3)
    t = t.reshape(-1, 3)
    bpy.data.objects.remove(o)
    # only the largest piece, the outside
    n = len(nv)
    g = sp.coo_matrix((np.ones(len(t) * 3), (t.ravel(), np.roll(t, 1, 1).ravel())), shape=(n, n))
    _, l = sp.csgraph.connected_components(g, False)
    big = np.argmax(np.bincount(l))
    keep = l == big
    ix = np.cumsum(keep) - 1
    return nv[keep], ix[t[keep[t[:, 0]]]]


def skin(sex, muscle, weight, size=0.0036, headscale=1.0, ideal=1.0):
    v, g, j = shape(sex, muscle, weight, ideal)
    f = (
        [list(q) for q in g["body"]]
        + [list(q) for q in g["helper-tights"]]
        + cap([list(q) for q in g["helper-tights"]])
    )
    f += cap([list(q) for q in g["body"]])

    # no sockets and no mouth: they are plugged
    def ball(at, r):
        nonlocal v
        k = len(v)
        a = []
        U, H = 16, 9
        for i in range(H):
            th = np.pi * (i + 0.5) / H
            for m in range(U):
                a.append(
                    at
                    + np.array(r)
                    * [np.sin(th) * np.cos(2 * np.pi * m / U), np.cos(th), np.sin(th) * np.sin(2 * np.pi * m / U)]
                )
        v = np.concatenate([v, a])
        for i in range(H - 1):
            for m in range(U):
                f.append([k + i * U + m, k + i * U + (m + 1) % U, k + (i + 1) * U + (m + 1) % U, k + (i + 1) * U + m])
        f.append([k + m for m in range(U)])
        f.append([k + (H - 1) * U + m for m in range(U)][::-1])

    eye = j["l-eye"]
    for s in (1, -1):
        ball(eye * [s, 1, 1] + [0, 0, 0.0], (0.024, 0.021, 0.026))
    ball(np.array([0, j["mouth"][1] - 0.032, j["jaw"][2] - 0.026]), (0.034, 0.026, 0.036))
    nv, t = remesh(v, f, size)
    L = lap(len(nv), t)
    n = len(nv)
    y = nv[:, 1]
    x = np.abs(nv[:, 0])
    z = nv[:, 2]
    nv = smooth(nv, L, np.ones(n), 6, 0.0)
    feet = 1 - ss(0.05, 0.12, y)
    nv = smooth(nv, L, feet, 60)
    nv[:, 1] = np.where(nv[:, 1] < 0.030, 0.004 + 0.026 * (np.clip(nv[:, 1], 0, 0.03) / 0.030) ** 2, nv[:, 1])
    nv = smooth(nv, L, feet, 12)
    trunk = ss(0.80, 0.88, y) * (1 - ss(1.40, 1.46, y)) * (1 - ss(0.17, 0.24, x))
    nv = smooth(nv, L, trunk, 60)
    return nv, t, L, j, v, g
