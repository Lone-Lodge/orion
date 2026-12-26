"""Cloth: cut out of what lies round the body, and dropped on it by Blender."""

import bpy
import scipy.sparse as sp
from scipy.spatial import cKDTree, ConvexHull
from body import *


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lap(n, t):
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    e = np.concatenate([e, e[:, ::-1]])
    a = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)).tocsr()
    a.data[:] = 1
    return sp.diags(1 / np.maximum(np.asarray(a.sum(1)).ravel(), 1)) @ a


def smooth(x, L, times, much=0.5):
    for _ in range(times):
        x = x + much * (L @ x - x)
    return x


def normals(v, t):
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    out = np.zeros_like(v)
    for k in range(3):
        np.add.at(out, t[:, k], n)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


def mesh(v, f):
    m = bpy.data.meshes.new("m")
    m.from_pydata(np.asarray(v).tolist(), [], np.asarray(f).tolist())
    m.update()
    o = bpy.data.objects.new("m", m)
    bpy.context.scene.collection.objects.link(o)
    return o


def read(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    e.calc_loop_triangles()
    v = np.zeros(len(e.vertices) * 3)
    e.vertices.foreach_get("co", v)
    t = np.zeros(len(e.loop_triangles) * 3, int)
    e.loop_triangles.foreach_get("vertices", t)
    return v.reshape(-1, 3), t.reshape(-1, 3)


def only(v, t, *more):
    """without the corners that no triangle has"""
    used, ix = np.unique(t, return_inverse=True)
    return (v[used], ix.reshape(-1, 3), *[m[used] for m in more])


def finer(v, f, levels):
    """rounded off, with four times as many faces for each level"""
    f = np.asarray(f)
    used, ix = np.unique(f, return_inverse=True)
    o = mesh(v[used], ix.reshape(f.shape))
    o.modifiers.new("s", "SUBSURF").levels = levels
    out = read(o)
    bpy.data.objects.remove(o)
    return out


def cut(V, T, field, *more):
    """what lies where `field` is over 0, with a clean edge"""
    keep = field > 0
    A = np.concatenate([V] + [m.reshape(len(V), -1) for m in more], 1)
    whole = T[keep[T].all(1)]
    part = T[keep[T].any(1) & ~keep[T].all(1)]
    new, made, tris = {}, [], []

    def on(a, b):
        k = (min(a, b), max(a, b))
        if k not in new:
            s = np.clip(field[a] / (field[a] - field[b]), 0.02, 0.98)
            new[k] = len(V) + len(made)
            made.append(A[a] * (1 - s) + A[b] * s)
        return new[k]

    for q in part:
        while not (keep[q[0]] and not keep[q[2]]):
            q = np.roll(q, 1)
        a, b, c = q
        if keep[b]:
            x, y = on(b, c), on(a, c)
            tris += [(a, b, x), (a, x, y)]
        else:
            tris += [(a, on(a, b), on(a, c))]
    A = np.concatenate([A, np.array(made).reshape(-1, A.shape[1])])
    T = np.concatenate([whole, np.array(tris, int).reshape(-1, 3)])
    used, ix = np.unique(T, return_inverse=True)
    A, T, at, out = A[used], ix.reshape(-1, 3), 3, []
    for m in more:
        k = m.reshape(len(V), -1).shape[1]
        out.append(A[:, at : at + k].reshape((-1,) + m.shape[1:]))
        at += k
    return (A[:, :3], T, *out)


def edges(t):
    """the open edges, as from and to"""
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    k = {tuple(x) for x in e.tolist()}
    return np.array([x for x in k if (x[1], x[0]) not in k])


def hemmed(V, T, *more, wide=0.014, thick=0.005):
    """the open edges are evened out and folded in, so that cloth is seen to be thick"""
    e = edges(T)
    ring, at = np.unique(e, return_inverse=True)
    at = at.reshape(-1, 2)
    m, n = len(ring), len(V)
    A = sp.coo_matrix((np.ones(2 * len(e)), (at.ravel(), at[:, ::-1].ravel())), shape=(m, m)).tocsr()
    along = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    V = V.copy()
    V[ring] = smooth(V[ring], along, 10)
    N = nrm(smooth(normals(V, T), lap(n, T), 2))
    # In from the edge, along the cloth.
    into = smooth((smooth(V, lap(n, T), 6) - V)[ring], along, 8)
    k = N[ring] = nrm(smooth(N[ring], along, 6))
    into = nrm(into - k * (into * k).sum(1, keepdims=True) + 1e-9)
    a = V[ring] - k * thick
    b = a + into * wide
    p, q = at[:, 0], at[:, 1]
    quad = lambda x0, x1, y0, y1: [np.stack([x1, x0, y0], 1), np.stack([x1, y0, y1], 1)]
    F = quad(e[:, 0], e[:, 1], n + p, n + q) + quad(n + p, n + q, n + m + p, n + m + q)
    return (np.concatenate([V, a, b]), np.concatenate([T] + F), *[np.concatenate([x, x[ring], x[ring]]) for x in more])


def dropped(V, T, on, pin, to=None, frames=60, drawn=25, stiff=3.0, gravity=1.0, gap=0.004, press=0.0, own=False, heavy=0.3, bend=0.8):
    """the cloth as it comes to rest on the bodies `on`. What is pinned goes to `to` in the first `drawn` pictures."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.gravity = (0, -9.81 * gravity, 0)
    s.frame_start, s.frame_end = 1, frames
    for v, t in on:
        o = mesh(v, t)
        o.modifiers.new("c", "COLLISION")
        o.collision.thickness_outer = gap
        o.collision.cloth_friction = 8
        o.collision.use_culling = True
        o.collision.use_normal = False
    o = mesh(V, T)
    g = o.vertex_groups.new(name="pin")
    for w in np.unique(np.round(pin, 2)):
        if w > 0:
            g.add(np.nonzero(np.round(pin, 2) == w)[0].tolist(), float(w), "REPLACE")
    if to is not None:
        o.shape_key_add(name="a")
        k = o.shape_key_add(name="b")
        k.data.foreach_set("co", np.asarray(to).ravel())
        k.value = 0
        k.keyframe_insert("value", frame=1)
        k.value = 1
        k.keyframe_insert("value", frame=drawn)
    m = o.modifiers.new("cloth", "CLOTH")
    c = m.settings
    c.quality = 7
    c.mass = heavy
    c.tension_stiffness = c.compression_stiffness = 15 * stiff
    c.shear_stiffness = 5 * stiff
    c.bending_stiffness = bend
    c.tension_damping = c.compression_damping = 5
    c.air_damping = 1.5
    c.vertex_group_mass = "pin"
    c.pin_stiffness = 2
    if press:
        c.use_pressure = True
        c.uniform_pressure_force = press
    m.collision_settings.collision_quality = 3
    m.collision_settings.distance_min = 0.003
    m.collision_settings.use_self_collision = own
    m.collision_settings.self_distance_min = 0.004
    m.point_cache.frame_end = frames
    for f in range(1, frames + 1):
        s.frame_set(f)
    v = np.zeros(len(V) * 3)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    e.vertices.foreach_get("co", v)
    return v.reshape(-1, 3)


def round_of(points, y, tall=0.02, many=96):
    """how far out the body goes at a height, all the way round without hollows: middle, and one reach for each way"""
    p = points[abs(points[:, 1] - y) < tall][:, [0, 2]]
    mid = np.array([0, (p[:, 1].min() + p[:, 1].max()) / 2])
    h = p[ConvexHull(p).vertices] - mid
    a = np.linspace(0, 2 * np.pi, many, endpoint=False)
    d = np.stack([np.sin(a), np.cos(a)], 1)
    h2 = np.roll(h, -1, 0)
    e = h2 - h
    cr = lambda x, y: x[..., 0] * y[..., 1] - x[..., 1] * y[..., 0]
    t = cr(h[None], e[None]) / np.where(abs(cr(d[:, None], e[None])) < 1e-12, 1e-12, cr(d[:, None], e[None]))
    u = cr(h[None], d[:, None]) / np.where(abs(cr(d[:, None], e[None])) < 1e-12, 1e-12, cr(d[:, None], e[None]))
    t = np.where((u >= -1e-6) & (u <= 1 + 1e-6) & (t > 0), t, 0)
    return mid, d, t.max(1)
