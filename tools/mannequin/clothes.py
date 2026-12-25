"""Clothes that are sewn wide, dropped on a body and left to fall into folds."""

import rig
from rig import *

KNIT, RIB, TWILL, LEATHER, SOLE, SKIN, CANVAS, NAIL, METAL, THREAD = range(10)
rig.KINDS = 10

# The faces of the base mesh that are nails, on the left hand.
NAILS = [9084, 9085, 9122, 9123, 9160, 9161, 9198, 9199, *range(9034, 9040)]
NAILS += [i + 186 * k for k in range(4) for i in range(8360, 8366)]


def widened(v, B, part, o):
    """the body as the clothes are cut: wide at the waist and round the arms, and straight legs"""
    s = v * np.where(v[:, :1] < 0, [-1, 1, 1], 1)
    flip = np.where(v[:, :1] < 0, [-1, 1, 1], 1)
    sh = B["uarm"][0]
    hy = B["thigh"][0][1]
    f = (s[:, 1] - hy) / (sh[1] - hy)
    out = np.full(len(v), 0.010)
    out += 0.016 * (part == 0) * ss(1.0, 0.5, f)
    out += 0.004 * (part == 1)
    return s, f, flip, out


def sloped(v, B):
    """the body with rounder shoulders: it is made with its arms out, and what is on top of them then stands out like
    pads when they hang"""
    flip = np.where(v[:, :1] < 0, [-1, 1, 1], 1)
    s = v * flip
    sh, frame, _ = B["uarm"]
    down = -frame[:, 1]
    up = nrm(np.array([0, 1, 0]) - down * down[1])
    along = (s - sh) @ down
    w = ss(-0.09, -0.01, along) * ss(0.19, 0.06, along)
    return (s - up * (w * 0.30 * np.maximum((s - sh) @ up, 0))[:, None]) * flip


def straight(s, B, name, least, start):
    """pushes what is thinner than `least` round a limb out to it, from `start` metres down"""
    q = loc(s, B[name])
    r = np.hypot(q[:, 0], q[:, 2])
    to = np.interp(-q[:, 1], *np.array(least).T)
    w = ss(start, start + 0.08, -q[:, 1])
    k = 1 + w * np.maximum(to / np.maximum(r, 1e-4) - 1, 0)
    q = q * np.stack([k, np.ones(len(s)), k], 1)
    return q @ B[name][1].T + B[name][0]


def kept(V, T, field):
    """the part of a mesh where a field is above nought, with an even edge"""
    A = np.concatenate([field[:, None], np.zeros((len(V), 3))], 1)
    V, T, A = cut_at(V, T, A, A[:, 0], 0.0)
    T = T[A[T][:, :, 0].mean(1) > 0]
    used = np.unique(T)
    ix = np.full(len(V), -1)
    ix[used] = np.arange(len(used))
    return V[used], ix[T]


def welded(V, T, tiny=0.0016):
    """no slivers, for a cloth of them does not hold together"""
    import bmesh

    m = bpy.data.meshes.new("w")
    m.from_pydata(V.tolist(), [], T.tolist())
    b = bmesh.new()
    b.from_mesh(m)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=tiny)
    bmesh.ops.triangulate(b, faces=b.faces)
    b.verts.index_update()
    V = np.array([p.co for p in b.verts])
    T = np.array([[p.index for p in f.verts] for f in b.faces])
    b.free()
    # The largest piece alone, and an even hem.
    g = sp.coo_matrix((np.ones(len(T) * 3), (T.ravel(), np.roll(T, 1, 1).ravel())), shape=(len(V), len(V)))
    l = sp.csgraph.connected_components(g, False)[1]
    T = T[l[T[:, 0]] == np.argmax(np.bincount(l))]
    used, T = np.unique(T, return_inverse=True)
    V, T = V[used], T.reshape(-1, 3)
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
    e, many = np.unique(e, axis=0, return_counts=True)
    e = e[many == 1]
    a = sp.coo_matrix((np.ones(2 * len(e)), (e.T.ravel(), e[:, ::-1].T.ravel())), shape=(len(V), len(V))).tocsr()
    at = np.unique(e)
    a = sp.diags(1 / np.maximum(np.asarray(a.sum(1)).ravel(), 1)) @ a
    for _ in range(12):
        V[at] += 0.5 * ((a @ V)[at] - V[at])
    return V, T


def fallen(V, T, bodies, loose, tight, pinned, frames=26, stiff=6.0):
    """the cloth after it has fallen: `loose` is how much larger it is cut, and it is `tight` at its bands"""
    scene = bpy.context.scene
    scene.gravity = (0, -9.81, 0)
    for i, (bv, bt) in enumerate(bodies):
        # What it falls on may be coarser than what is seen.
        bv, bt = remesh(bv, bt.tolist(), 0.009)
        m = bpy.data.meshes.new(f"b{i}")
        m.from_pydata(bv.tolist(), [], bt.tolist())
        ob = bpy.data.objects.new(f"b{i}", m)
        scene.collection.objects.link(ob)
        ob.modifiers.new("c", "COLLISION")
        ob.collision.thickness_outer = 0.003
        ob.collision.cloth_friction = 8
    m = bpy.data.meshes.new("cloth")
    m.from_pydata(V.tolist(), [], T.tolist())
    ob = bpy.data.objects.new("cloth", m)
    scene.collection.objects.link(ob)
    for name, w in (("tight", tight), ("pin", pinned)):
        g = ob.vertex_groups.new(name=name)
        for i in np.where(w > 0.001)[0]:
            g.add([int(i)], float(w[i]), "REPLACE")
    d = ob.modifiers.new("k", "CLOTH")
    c = d.settings
    c.quality = 6
    c.mass = 0.25
    c.tension_stiffness = c.compression_stiffness = 25
    c.shear_stiffness = 8
    c.bending_stiffness = stiff
    c.air_damping = 2
    c.vertex_group_shrink = "tight"
    c.shrink_min = -loose
    c.shrink_max = 0.10
    c.vertex_group_mass = "pin"
    c.pin_stiffness = 1
    d.collision_settings.collision_quality = 3
    d.collision_settings.distance_min = 0.003
    d.collision_settings.use_self_collision = False
    d.point_cache.frame_start = 1
    d.point_cache.frame_end = frames
    for k in range(1, frames + 1):
        scene.frame_set(k)
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    out = np.zeros(len(V) * 3)
    e.vertices.foreach_get("co", out)
    for x in list(bpy.data.objects):
        bpy.data.objects.remove(x)
    return out.reshape(-1, 3)


def shirt(v, t, N, B, part, o, high=0.0):
    """a T-shirt with short sleeves, that is tucked in"""
    s, f, flip, out = widened(v, B, part, o)
    out = np.where(part == 1, 0.018, out - 0.004)
    # In the trousers it lies closer than they do.
    out = out * ss(0.20, 0.25, f) - 0.005 * (1 - ss(0.20, 0.25, f))
    V, T = remesh(v + N * out[:, None], t.tolist(), 0.009)
    sh, frame, long = B["uarm"]
    hy = B["thigh"][0][1]
    ends_at = long * 0.62

    def where(V):
        s = V * np.where(V[:, :1] < 0, [-1, 1, 1], 1)
        q = loc(s, B["uarm"])
        f = (s[:, 1] - hy) / (sh[1] - hy)
        arm = (np.hypot(q[:, 0], q[:, 2]) < 0.11) & (s[:, 0] > sh[0] + 0.03) | (s[:, 0] > sh[0] + 0.12)
        neck = sh[1] + 0.066 + high - 0.30 * (s[:, 2] - 0.01) - s[:, 1] + 9 * np.maximum(s[:, 0] - 0.030, 0) ** 2
        return s, f, -q[:, 1], arm, np.where((f > 0.8) & ~arm, neck, 1)

    s, f, down, arm, neck = where(V)
    ends = np.where(arm, ends_at - down, (f - 0.12) * 0.5)
    V, T = welded(*kept(V, T, np.where(V[:, 1] > o[1] - 0.02, -0.05, np.minimum(ends, neck))))
    s, f, down, arm, neck = where(V)
    band = np.where(neck < 0.5, 0.017 - neck, -1)
    tight = np.maximum(ss(-0.004, 0.012, band) * 0.6, 0.5 * ss(0.66, 0.86, f) * ~arm)
    pin = np.maximum(np.where(neck < 0.5, ss(0.012, 0.006, neck), 0) * 0.9, ss(0.215, 0.20, f) * ~arm)
    return V, T, tight, pin, band, (KNIT, RIB)


def jersey(v, t, N, B, part, o, high=0.0, cloth=KNIT):
    """a sweatshirt or a jacket: wide, with ribs at the neck, the wrists and the waist. Its collar is `high` metres higher."""
    s, f, flip, out = widened(v, B, part, o)
    V, T = remesh(v + N * out[:, None], t.tolist(), 0.010)
    lf = B["farm"][2]
    sh = B["uarm"][0]
    hy = B["thigh"][0][1]

    def where(V):
        s = V * np.where(V[:, :1] < 0, [-1, 1, 1], 1)
        q = loc(s, B["farm"])
        f = (s[:, 1] - hy) / (sh[1] - hy)
        arm = (np.hypot(q[:, 0], q[:, 2]) < 0.10) & (q[:, 1] < 0.05) & (s[:, 0] > sh[0] + 0.05)
        # Metres below the edge of the collar, which is lower ahead than behind.
        neck = sh[1] + 0.074 + high - 0.30 * (s[:, 2] - 0.01) - s[:, 1] + 9 * np.maximum(s[:, 0] - 0.030, 0) ** 2
        return s, f, -q[:, 1], arm, np.where((f > 0.8) & ~arm, neck, 1)

    s, f, down, arm, neck = where(V)
    ends = np.where(arm, lf + 0.002 - down, np.where(s[:, 0] < 0.26, (f + 0.04) * 0.5, 1))
    V, T = welded(*kept(V, T, np.where(V[:, 1] > o[1] - 0.02, -0.05, np.minimum(ends, neck))))
    s, f, down, arm, neck = where(V)
    band = np.where(arm, down - (lf - 0.052), np.where(s[:, 0] < 0.26, (0.075 - f) * 0.5, -1))
    band = np.maximum(band, np.where(neck < 0.5, 0.021 - neck, -1))
    # Stiff cloth drawn too tight goes into a frill.
    ribs = np.where(neck < 0.5, 0.45, np.where(arm, 0.5, 0.8)) if cloth == CANVAS else np.where(neck < 0.5, 0.62, 1)
    # The yoke lies on the shoulders and is not wide.
    tight = np.maximum(ss(-0.004, 0.012, band) * ribs, 0.5 * ss(0.66, 0.86, f) * ~arm)
    pin = np.where(neck < 0.5, ss(0.012, 0.006, neck), 0) * 0.9
    return V, T, tight, pin, band, (cloth, RIB)


def trousers(v, t, N, B, part, o):
    """jeans: straight from the knee, and a little too long"""
    s, f, flip, out = widened(v, B, part, o)
    P = v + N * np.where(part == 2, 0.006, 0.005)[:, None]
    P = P * flip
    P = np.where((part == 2)[:, None], straight(P, B, "shin", [(0, 0.056), (0.12, 0.060), (0.45, 0.063)], -0.04), P)
    keep = (s[:, 1] > 0.03) & (part != 1)
    P, T = kept(P * flip, t, np.where(keep, 0.01, -0.01) * 1.0)
    faces = T.tolist() + cap(T.tolist())
    V, T = remesh(P, faces, 0.010)
    an = B["foot"][0][1]
    hy = B["thigh"][0][1]
    H = B["uarm"][0][1] - hy
    f = (V[:, 1] - hy) / H
    V, T = welded(*kept(V, T, np.minimum(V[:, 1] - (an - 0.012), (0.20 - f) * H)))
    f = (V[:, 1] - hy) / H
    band = (f - 0.125) * H
    tight = np.maximum(ss(-0.004, 0.006, band), 0.45 * ss(-0.75, -0.2, f))
    pin = ss(0.165, 0.18, f)
    return V, T, tight, pin, (f - 0.125) * H, (TWILL, TWILL)


def seam_of_legs(V, B):
    """how far it is to the seam along the outside of the leg, as it was cut"""
    s = V * np.where(V[:, :1] < 0, [-1, 1, 1], 1)
    q = loc(s, B["thigh"])
    r = loc(s, B["shin"])
    low = ss(0.05, -0.05, r[:, 1])
    z = q[:, 2] * (1 - low) + r[:, 2] * low
    return z, (q[:, 0] * (1 - low) + r[:, 0] * low) > 0.02


def seam_of_sleeves(V, B):
    """and to where the sleeve is sewn on"""
    s = V * np.where(V[:, :1] < 0, [-1, 1, 1], 1)
    sh = B["uarm"][0]
    d = (s - sh) @ nrm(np.array([0.95, -0.30, 0.0]))
    return d - 0.012, (s[:, 1] > sh[1] - 0.17) & (s[:, 0] < sh[0] + 0.09)


def details_of_jeans(V, B):
    """how far it is to what is sewn on them: waistband, fly, pockets and the yoke behind"""
    x, y, z = abs(V[:, 0]), V[:, 1] - B["thigh"][0][1], V[:, 2] - B["thigh"][0][2]
    H = B["uarm"][0][1] - B["thigh"][0][1]
    wide = B["thigh"][0][0] / 0.109
    top = 0.125 * H
    under = y < top - 0.001
    front = z > 0.02
    behind = z < -0.02
    # The mouth of a pocket goes in a bow from the waistband to the seam at the side.
    mouth = np.hypot((x - 0.175 * wide) / 1.05, y - top) - 0.085
    fly = np.where(y > -0.045, V[:, 0] - 0.036, np.hypot(np.maximum(V[:, 0], 0), y + 0.045) - 0.036)
    px, py = x - 0.088 * wide, y + 0.060
    pocket = np.maximum(
        abs(px) - 0.066 * wide + np.maximum(-py, 0) * 0.10, np.maximum(py - 0.062, -py - 0.085 + abs(px) * 0.28)
    )
    yoke = y - (top - 0.022 - 0.022 * (1 - x / (0.17 * wide)))
    return [
        (y - top, np.ones(len(V), bool)),
        (mouth, front & under & (x < 0.18 * wide)),
        (fly, front & under & (V[:, 0] > -0.004) & (y > -0.085)),
        (V[:, 0], (front | behind) & (y > -0.10)),
        (pocket, behind),
        (yoke, behind & under),
        # The button, last: it has no thread round it.
        (np.hypot(V[:, 0] - 0.012, y - top - 0.018) - 0.0085, front),
    ]


def details_of_jacket(V, B):
    """a zip, and two pockets that slant"""
    sh, hy = B["uarm"][0], B["thigh"][0][1]
    s = abs(V[:, 0])
    front = V[:, 2] > B["thigh"][0][2]
    y = (V[:, 1] - hy) / (sh[1] - hy)
    a, b = np.array([0.075, 0.42]), np.array([0.125, 0.14])
    p = np.stack([s, y], 1) - a
    way = b - a
    side = (p[:, 0] * way[1] - p[:, 1] * way[0]) / np.hypot(way[0], way[1] * (sh[1] - hy)) * (sh[1] - hy)
    return [(s - 0.007, front), (side, front & (y < a[1]) & (y > b[1]) & (s < 0.2))]


def threads(V, T, A, first, kind):
    """two rows of thread along each seam of the jeans"""
    for k in range(first, A.shape[1] - 4, 2):
        d, on = A[T][:, :, k].mean(1), A[T][:, :, k + 1].min(1) > 0.99
        kind = np.where(on & (abs(d) > 0.0029) & (abs(d) < 0.0046) & (d < 0), THREAD, kind)
    k = A.shape[1] - 4
    return np.where((A[T][:, :, k].max(1) < 0.0002) & (A[T][:, :, k + 1].min(1) > 0.99), METAL, kind)


def sewn(V, T, band, kinds, W, lines):
    """cuts the cloth along its seams and the edges of its bands, and pulls it in along them"""
    lines = lines + [(band, np.full(len(V), kinds[0] != kinds[1]))]
    A = np.concatenate([np.zeros((len(V), 3)), W] + [np.stack([d, on], 1) for d, on in lines], 1).astype(float)
    first = 3 + W.shape[1]
    for k in range(first, A.shape[1], 2):
        for at in (0.0, -0.0014, 0.0014, -0.0030, -0.0045, 0.0045):
            V, T, A = cut_at(V, T, A, A[:, k], at)
    up = np.zeros(len(V))
    for k in range(first, A.shape[1], 2):
        dent = np.interp(abs(A[:, k]), [0, 0.0014, 0.0045, 0.012], [-0.0016, 0.0009, 0.0007, 0])
        up += np.where(A[:, k + 1] > 0.99, dent, 0)
    band = A[:, -2]
    up += np.where(kinds[0] != kinds[1], np.interp(band, [0, 0.0014], [0, 0.0015]), 0)
    w = np.maximum(A[:, 3:first], 0)
    kind = np.where(band[T].mean(1) > 0, kinds[1], kinds[0])
    if kinds[0] == TWILL:
        kind = threads(V, T, A, first, kind)
    if kinds[0] == CANVAS:
        # The zip is what lies between the two edges of the front.
        kind = np.where((A[T][:, :, first + 2].max(1) < 0.0002) & (A[T][:, :, first + 3].min(1) > 0.99), METAL, kind)
    return V, T, kind, w / w.sum(1, keepdims=True), up


def hands(sex, muscle, weight, ideal, B, j, tree, W, bare=False):
    """both hands, or `bare` arms too, with their nails, out of the base mesh itself, and hanging as `relax` has them"""
    v, g, _ = shape(sex, muscle, weight, ideal)
    down = -loc(v, B["farm"])[:, 1]
    keep = [i for i, q in enumerate(g["body"]) if v[q, 0].min() > 0.2 and down[q].min() > B["farm"][2] - 0.045]
    keep = [i for i in keep if np.linalg.norm(v[g["body"][i]].mean(0) - B["hand"][0]) < 0.3]
    if bare:
        q, r = loc(v, B["uarm"]), loc(v, B["farm"])
        near = (np.hypot(q[:, 0], q[:, 2]) < 0.09) & (-q[:, 1] > B["uarm"][2] * 0.18) | (
            np.hypot(r[:, 0], r[:, 2]) < 0.09
        ) & (r[:, 1] < 0.03)
        near &= v[:, 0] > B["uarm"][0][0]
        keep = sorted({*keep, *(i for i, q in enumerate(g["body"]) if near[q].all())})
    used, ix = np.unique(np.concatenate([g["body"][i] for i in keep]), return_inverse=True)
    m = bpy.data.meshes.new("h")
    m.from_pydata(v[used].tolist(), [], ix.reshape(-1, 4).tolist())
    m.polygons.foreach_set("material_index", np.isin(keep, NAILS).astype(np.int32))
    for name in ("skin", "nail"):
        m.materials.append(bpy.data.materials.new(name))
    ob = bpy.data.objects.new("h", m)
    bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.new("s", "SUBSURF").levels = 1
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    e.calc_loop_triangles()
    V = np.array([p.co for p in e.vertices], float)
    T = np.array([q.vertices for q in e.loop_triangles], int)
    kind = np.where([q.material_index for q in e.loop_triangles], NAIL, SKIN)
    bpy.data.objects.remove(ob)
    w = W[tree.query(V)[1]]
    L = lap(len(V), T)
    for _ in range(6):
        w += 0.5 * (L @ w - w)
    V = sloped(relax(V, B, j, -0.45, True)[0], B)
    yield V, T, kind, w
    other = [
        BONES.index(b[:-2] + {"_l": "_r", "_r": "_l"}[b[-2:]]) if b[-2:] in ("_l", "_r") else i
        for i, b in enumerate(BONES)
    ]
    yield V * [-1, 1, 1], T[:, ::-1], kind, w[:, other]


def clothed(sex, muscle, weight, name, top, counts=(48000, 12000, 1800), legs=1.0, hipx=0.95, **more):
    """somebody in jeans and a `top`"""
    got = {}

    def also(v, t, S, names, B, j, o, part):
        W = weights(v, t, S, names, B, j, o, part)
        got.update(v=v, t=t, W=W, j=j, B=B, part=part, o=o)
        raise StopIteration

    try:
        dressed(sex, muscle, weight, also=also, **more)
    except StopIteration:
        pass
    v, t, W, B, part, o = (got[k] for k in ("v", "t", "W", "B", "part", "o"))
    v = sloped(v, B)
    N = normals(v, t)
    # Cloth bends where plates do not.
    L = lap(len(v), t)
    hand = np.clip(W[:, [I[b + sd] for b in ("hand", "grip", "curl") for sd in ("_l", "_r")]].sum(1), 0, 1)
    soft = W.copy()
    for _ in range(60):
        soft += ((1 - hand) * 0.5)[:, None] * (L @ soft - soft)
    tree = cKDTree(v)
    Vs, Ts, Ks, Ws, Ns = [], [], [], [], []

    def add(V, T, kind, W_, thick=None):
        n = normals(V, T)
        if thick is not None:
            V = V + n * thick[:, None]
            n = normals(V, T)
        Ts.append(T + sum(map(len, Vs)))
        Vs.append(V)
        Ks.append((kind if len(kind) == len(T) else np.median(kind[T], 1)).astype(int))
        Ws.append(W_)
        Ns.append(n)

    worn_low = trousers(v, t, N, B, part, o)
    # A jersey hangs from what stands out, and does not follow what lies between.
    calm = smooth(v, L, (part == 0) * 1.0, 260) + N * ((part == 0) * 0.008)[:, None]
    M = normals(calm, t)
    high = 0.014 if sex == "female" else 0
    if high:
        # The throat of a head may stand out more than the body's own.
        f = (v[:, 1] - B["thigh"][0][1]) / (B["uarm"][0][1] - B["thigh"][0][1])
        throat = ss(0.90, 1.0, f) * ss(0.12, 0.07, abs(v[:, 0])) * ss(-0.03, 0.02, v[:, 2])
        calm = calm + [0, 0, 0.016] * throat[:, None]
        M = normals(calm, t)
    if top == "shirt":
        calm = smooth(v, L, (part == 0) * 1.0, 120) + N * ((part == 0) * 0.004)[:, None]
        M = normals(calm, t)
        worn = shirt(calm, t, M, B, part, o, high)
    elif top == "jacket":
        worn = jersey(calm, t, M, B, part, o, 0.030 - high, CANVAS)
    else:
        worn = jersey(calm, t, M, B, part, o, high)
    y = v[:, 1]
    ankle = B["foot"][0][1] + 0.004
    shod = np.where(y < 0.024, 0.009, np.where(y < ankle, 0.006, 0.0))
    X = fallen(worn_low[0], worn_low[1], [(v + N * shod[:, None], t)], 0.045, worn_low[2], worn_low[3])
    # Canvas is stiff, and a T-shirt is thin.
    under, loose, stiff = {"shirt": (0.001, 0.03, 4.0), "jacket": (0.008, 0.045, 30.0)}.get(top, (0.004, 0.045, 14.0))
    Y = fallen(worn[0], worn[1], [(calm + M * under, t)], loose, worn[2], worn[3], stiff=stiff)
    for at, (V, T, tight, pin, band, kinds) in ((X, worn_low), (Y, worn)):
        d, near = tree.query(at, k=8)
        w = soft[near].mean(1)
        l = lap(len(at), T)
        for _ in range(12):
            w += 0.5 * (l @ w - w)
        if at is X:
            lines = [seam_of_legs(V, B), *details_of_jeans(V, B)]
        else:
            lines = [seam_of_sleeves(V, B), *(details_of_jacket(V, B) if top == "jacket" else [])]
        # No collar goes with the head.
        w[:, I["chest"]] += w[:, I["neck"]] + w[:, I["head"]]
        w[:, [I["neck"], I["head"]]] = 0
        add(*sewn(at, T, band, kinds, w, lines))
    # What sticks out: hands, and feet in shoes.
    s = v * np.where(v[:, :1] < 0, [-1, 1, 1], 1)
    for hand in hands(sex, muscle, weight, more.get("ideal", 1.0), B, got["j"], tree, W, top == "shirt"):
        add(*hand)
    keep = (s[:, 1] < B["foot"][0][1] + 0.05)[t].all(1)
    used, ix = np.unique(t[keep], return_inverse=True)
    sole = 0.024 - y[used]
    P, T, kind, w, up = sewn(v[used], ix.reshape(-1, 3), sole, (LEATHER, SOLE), W[used], [])
    y = P[:, 1]
    kind = np.where((kind == LEATHER) & (y[T].min(1) > ankle), RIB, kind)
    add(P, T, kind, w, np.interp(y, [0.024, 0.0254, ankle, ankle + 0.002], [0.009, 0.006, 0.006, 0]))
    R, T, k, w, n = np.concatenate(Vs), np.concatenate(Ts), np.concatenate(Ks), np.concatenate(Ws), np.concatenate(Ns)
    left = v * np.where(v[:, :1] < 0, [-1, 1, 1], 1)
    J = relax(left, B, got["j"], -0.45, True)[1]
    out = bones_in(v, B, got["j"], J, o, more.get("hs", 1.0), legs, hipx, counts, 0.022)
    # Threads and zips are thin, and would be the first to go.
    dear = np.zeros(len(R), bool)
    dear[T[k >= METAL].ravel()] = True
    write(name, out, R, T, k, n, w, counts, dear=dear)
