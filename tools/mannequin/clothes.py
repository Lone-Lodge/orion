"""Clothes that are sewn wide, dropped on a body and left to fall into folds."""

from rig import *

KNIT, RIB, TWILL, LEATHER, SOLE, SKIN, LINING, NAIL = range(8)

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
    out += 0.012 * (part == 1)
    return s, f, flip, out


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


def jersey(v, t, N, B, part, o, high=0.0):
    """a sweatshirt: wide, with ribs at the neck, the wrists and the waist. Its collar is `high` metres higher."""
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
    # The yoke lies on the shoulders and is not wide.
    tight = np.maximum(ss(-0.004, 0.012, band) * np.where(neck < 0.5, 0.62, 1), 0.5 * ss(0.66, 0.86, f) * ~arm)
    pin = np.where(neck < 0.5, ss(0.012, 0.006, neck), 0) * 0.9
    return V, T, tight, pin, band, (KNIT, RIB)


def trousers(v, t, N, B, part, o):
    """jeans: straight from the knee, and a little too long"""
    s, f, flip, out = widened(v, B, part, o)
    P = v + N * np.where(part == 2, 0.008, 0.005)[:, None]
    P = P * flip
    P = np.where((part == 2)[:, None], straight(P, B, "shin", [(0, 0.064), (0.12, 0.072), (0.45, 0.076)], -0.04), P)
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
    return V, T, tight, pin, band - 0.012, (TWILL, TWILL)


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


def sewn(V, T, band, kinds, W, lines):
    """cuts the cloth along its seams and the edges of its bands, and pulls it in along them"""
    lines = lines + [(band, np.full(len(V), kinds[0] != kinds[1]))]
    A = np.concatenate([np.zeros((len(V), 3)), W] + [np.stack([d, on], 1) for d, on in lines], 1).astype(float)
    first = 3 + W.shape[1]
    for k in range(first, A.shape[1], 2):
        for at in (0.0, -0.0014, 0.0014, -0.0045, 0.0045):
            V, T, A = cut_at(V, T, A, A[:, k], at)
    up = np.zeros(len(V))
    for k in range(first, A.shape[1], 2):
        dent = np.interp(abs(A[:, k]), [0, 0.0014, 0.0045, 0.012], [-0.0016, 0.0009, 0.0007, 0])
        up += np.where(A[:, k + 1] > 0.99, dent, 0)
    band = A[:, -2]
    up += np.where(kinds[0] != kinds[1], np.interp(band, [0, 0.0014], [0, 0.0015]), 0)
    w = np.maximum(A[:, 3:first], 0)
    return V, T, np.where(band[T].mean(1) > 0, kinds[1], kinds[0]), w / w.sum(1, keepdims=True), up


def hands(sex, muscle, weight, B, j, tree, W):
    """both hands with their nails, out of the base mesh itself, and hanging as `relax` has them"""
    v, g, _ = shape(sex, muscle, weight)
    down = -loc(v, B["farm"])[:, 1]
    keep = [i for i, q in enumerate(g["body"]) if v[q, 0].min() > 0.2 and down[q].min() > B["farm"][2] - 0.045]
    keep = [i for i in keep if np.linalg.norm(v[g["body"][i]].mean(0) - B["hand"][0]) < 0.3]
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
    V = relax(V, B, j, -0.52)[0]
    yield V, T, kind, w
    other = [
        BONES.index(b[:-2] + {"_l": "_r", "_r": "_l"}[b[-2:]]) if b[-2:] in ("_l", "_r") else i
        for i, b in enumerate(BONES)
    ]
    yield V * [-1, 1, 1], T[:, ::-1], kind, w[:, other]


def clothed(sex, muscle, weight, name, like, counts=(48000, 12000, 1800), **more):
    """somebody in clothes, on the bones of the mannequin that is called `like`"""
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

    legs = trousers(v, t, N, B, part, o)
    # A jersey hangs from what stands out, and does not follow what lies between.
    calm = smooth(v, L, (part == 0) * 1.0, 260) + N * ((part == 0) * 0.008)[:, None]
    M = normals(calm, t)
    top = jersey(calm, t, M, B, part, o, 0.014 if sex == "female" else 0)
    y = v[:, 1]
    ankle = B["foot"][0][1] + 0.004
    shod = np.where(y < 0.024, 0.009, np.where(y < ankle, 0.006, 0.0))
    X = fallen(legs[0], legs[1], [(v + N * shod[:, None], t)], 0.08, legs[2], legs[3])
    Y = fallen(top[0], top[1], [(calm + M * 0.004, t)], 0.09, top[2], top[3])
    for at, (V, T, tight, pin, band, kinds) in ((X, legs), (Y, top)):
        d, near = tree.query(at, k=8)
        w = soft[near].mean(1)
        l = lap(len(at), T)
        for _ in range(12):
            w += 0.5 * (l @ w - w)
        if at is X:
            lines = [seam_of_legs(V, B)]
        else:
            lines = [seam_of_sleeves(V, B)]
        # No collar goes with the head.
        w[:, I["chest"]] += w[:, I["neck"]] + w[:, I["head"]]
        w[:, [I["neck"], I["head"]]] = 0
        add(*sewn(at, T, band, kinds, w, lines))
    # What sticks out: hands, and feet in shoes.
    s = v * np.where(v[:, :1] < 0, [-1, 1, 1], 1)
    for hand in hands(sex, muscle, weight, B, got["j"], tree, W):
        add(*hand)
    keep = (s[:, 1] < B["foot"][0][1] + 0.05)[t].all(1)
    used, ix = np.unique(t[keep], return_inverse=True)
    sole = 0.024 - y[used]
    P, T, kind, w, up = sewn(v[used], ix.reshape(-1, 3), sole, (LEATHER, SOLE), W[used], [])
    y = P[:, 1]
    kind = np.where((kind == LEATHER) & (y[T].min(1) > ankle), RIB, kind)
    add(P, T, kind, w, np.interp(y, [0.024, 0.0254, ankle, ankle + 0.002], [0.009, 0.006, 0.006, 0]))
    R, T, k, w, n = np.concatenate(Vs), np.concatenate(Ts), np.concatenate(Ks), np.concatenate(Ws), np.concatenate(Ns)
    head = open(like + ".manne", "rb").read()
    many = struct.unpack("<i", head[8:12])[0]
    write(name, bytearray(head[: 20 + many * 4]), R, T, k, n, w, counts)
