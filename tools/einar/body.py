"""Out of what bake.py laid: three finenesses of his body, held by the bones of `mannequin`, and its pictures.

body.py <folder with laid.blend and the sheets> <folder to write to>
"""

import ctypes
import os
import struct
import sys

import bpy
import meshoptimizer as mo
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, maximum_filter
from scipy.spatial import cKDTree

SIDE = "shoulder uarm elbow farm twist hand grip curl hip thigh knee shin foot toes".split()
BONES = "hips waist chest neck head".split() + [s + e for e in ("_l", "_r") for s in SIDE]
I = {b: i for i, b in enumerate(BONES)}
COUNTS = (84000, 36000, 13000)
# From far away what is small may fall off whole (meshopt_SimplifyPrune).
FALL = 8
# His soles go this far under the floor of the film.
LIFT = 0.028


def at(x, y, z):
    """a place in Blender, as Orion has it"""
    return np.array([x, z + LIFT, -y])


# Where he bends, as his own rig stands in bake.py.
J = dict(
    hip=at(0.099, -0.012, 0.970),
    knee=at(0.115, -0.001, 0.509),
    ankle=at(0.132, 0.023, 0.087),
    toe=at(0.126, -0.120, 0.027),
    neck=at(0, -0.006, 1.518),
    head=at(0, -0.037, 1.623),
    top=at(0, -0.04, 1.815),
    shoulder_r=at(-0.186, 0.022, 1.415),
    elbow_r=at(-0.263, 0.039, 1.168),
    wrist_r=at(-0.310, 0.043, 0.900),
    first_r=at(-0.343, 0.027, 0.802),
    last_r=at(-0.325, 0.088, 0.826),
    grip_r=at(-0.337, 0.060, 0.811),
    curl_r=at(-0.328, 0.068, 0.764),
    shoulder_l=at(0.239, 0.011, 1.468),
    elbow_l=at(0.376, 0.022, 1.206),
    wrist_l=at(0.484, 0.026, 0.959),
    first_l=at(0.530, -0.009, 0.871),
    last_l=at(0.531, 0.065, 0.873),
    grip_l=at(0.532, 0.028, 0.869),
    curl_l=at(0.547, 0.028, 0.834),
)


def nrm(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def quat(m):
    w = np.sqrt(max(0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    x = np.sqrt(max(0, 1 + m[0, 0] - m[1, 1] - m[2, 2])) / 2
    y = np.sqrt(max(0, 1 - m[0, 0] + m[1, 1] - m[2, 2])) / 2
    z = np.sqrt(max(0, 1 - m[0, 0] - m[1, 1] + m[2, 2])) / 2
    return [np.copysign(x, m[2, 1] - m[1, 2]), np.copysign(y, m[0, 2] - m[2, 0]), np.copysign(z, m[1, 0] - m[0, 1]), w]


def frame(a, b, ahead=(0, 0, 1)):
    """how a bone from a down to b is turned, against one that hangs"""
    y = nrm(a - b)
    z = nrm(np.array(ahead, float) - y * (np.array(ahead) @ y))
    return np.stack([np.cross(y, z), y, z], 1)


def read(blend):
    """corners in Orion's axes, triangles, ways on the sheet, which thing, and what pulls each corner"""
    bpy.ops.wm.open_mainfile(filepath=blend, use_scripts=False)
    o = bpy.data.objects["einar"]
    m = o.data
    get = lambda c, k, n, t: (lambda a: (c.foreach_get(k, a), a)[1])(np.zeros(n, t))
    V = get(m.vertices, "co", len(m.vertices) * 3, np.float32).reshape(-1, 3).astype(float)
    V = np.stack([V[:, 0], V[:, 2] + LIFT, -V[:, 1]], 1)
    N = get(m.vertices, "normal", len(V) * 3, np.float32).reshape(-1, 3)
    N = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1)
    uv = get(m.uv_layers["sheet"].data, "uv", len(m.loops) * 2, np.float32).reshape(-1, 2)
    corner = get(m.loops, "vertex_index", len(m.loops), np.int32)
    m.calc_loop_triangles()
    L = get(m.loop_triangles, "loops", len(m.loop_triangles) * 3, np.int32).reshape(-1, 3)
    P = get(m.loop_triangles, "polygon_index", len(L), np.int32)
    thing = get(m.attributes["thing"].data, "value", len(m.polygons), np.int32)
    names = [g.name for g in o.vertex_groups]
    held = [(v.index, g.group, g.weight) for v in m.vertices for g in v.groups]
    return V, N, uv, corner, L, thing[P], names, np.array(held)


def pulled(V, part_of, names, held):
    """how much each of his bones holds each corner, as the bones of `mannequin`"""
    W = np.zeros((len(V), len(BONES)))
    hangs = np.array([n.startswith("hangs from ") for n in names])

    def bone(n):
        side = "_l" if n.endswith(".L") else "_r"
        n = n.replace("hangs from ", "")
        for k, b in (
            ("DEF-Spine", "waist"),
            ("DEF-RibCage", "waist"),
            ("DEF-Chest", "chest"),
            ("DEF-Collar", "chest"),
            ("DEF-Neck", "neck"),
            ("DEF-Thighs_Center", "hips"),
            ("DEF-Shoulder", "chest"),
            ("DEF-Robo_Shoulder", "chest"),
            ("DEF-UpperArm", "uarm" + side),
            ("DEF-Forearm", "farm" + side),
            ("DEF-Wrist", "hand" + side),
            ("DEF-Thigh.", "thigh" + side),
            ("DEF-Knee.", "shin" + side),
            ("DEF-Foot", "foot" + side),
            ("DEF-Toes", "toes" + side),
            ("Robo_Shield", "farm_l"),
            ("ORG-Forearm.L", "farm_l"),
            ("ORG-Wrist.L", "hand_l"),
            ("ROBO-Wrist", "hand_l"),
            ("FK-Chest", "chest"),
            ("FK-Shoulder.L", "chest"),
            ("Robo_Shoulder_X2", "uarm_l"),
            ("HLP-Piston", "uarm_l"),
            ("Robo_Shoulder_Y", "uarm_l"),
            ("Robo_Shoulder", "chest"),
            ("RoboArm_ShoulderFlap", "shoulder_l"),
        ):
            if n.startswith(k):
                return b
        if "-Finger_" in n:
            if "Carpal" in n or "Thumb" in n:
                return "hand" + side
            return ("grip" if "1." in n else "curl") + side

    v, g, w = held[:, 0].astype(int), held[:, 1].astype(int), held[:, 2]
    for i, n in enumerate(names):
        b = bone(n)
        if b:
            m = g == i
            np.add.at(W[:, I[b]], v[m], w[m])
    bag, strap = np.isin(part_of, BAG), np.isin(part_of, STRAP)
    W[bag | strap] = 0
    sum_ = W.sum(1)
    cloth = np.zeros(len(V), bool)
    cloth[v[~hangs[g]]] = True
    known = np.where((sum_ > 0.5) & cloth)[0]
    lost = np.where(sum_ < 0.05)[0]
    tree = cKDTree(V[known])
    d, near = tree.query(V[lost], k=12)
    share = 1 / (d + 0.004)
    near = W[known[near]]
    near /= near.sum(2, keepdims=True)
    W[lost] = (near * (share / share.sum(1, keepdims=True))[:, :, None]).sum(1)
    # What is small or hard goes as one.
    for i in np.unique(part_of[lost]):
        m = lost[part_of[lost] == i]
        if np.ptp(V[m], 0).max() < 0.05 or i in HARD:
            W[m] = W[m].mean(0)
    # The bag hangs at his hip, and its strap lies on the trunk and not on the arms.
    W[bag] = np.eye(len(BONES))[I["hips"]]
    arms = [I[k + e] for e in ("_l", "_r") for k in ("shoulder", "uarm", "farm", "hand", "grip", "curl")]
    W[np.ix_(strap, [I["chest"]])] += W[np.ix_(strap, arms)].sum(1, keepdims=True)
    W[np.ix_(strap, arms)] = 0
    W /= W.sum(1, keepdims=True)
    # Hoses go from what is still to what moves.
    for ks, a, b, joint, to in (
        (SLACK_TOP, "chest", "uarm_l", "shoulder_l", "elbow_l"),
        (SLACK_LOW, "uarm_l", "farm_l", "elbow_l", "wrist_l"),
    ):
        m = np.isin(part_of, ks)
        t = ss(-0.05, 0.09, (V[m] - J[joint]) @ nrm(J[to] - J[joint]))
        W[m] = 0
        W[m, I[a]], W[m, I[b]] = 1 - t, t
    # The trunk bends little by little on its way up.
    trunk = (W[:, I["waist"]] + W[:, I["chest"]]) * ~bag
    y = V[:, 1] - LIFT
    up, low = ss(1.02, 1.30, y), 1 - ss(0.92, 1.12, y)
    soft = (W[:, I["waist"]] > 0.02) & (trunk > 0)
    W[soft, I["hips"]] += (trunk * low)[soft]
    W[soft, I["chest"]] = (trunk * up)[soft]
    W[soft, I["waist"]] = (trunk * (1 - up - low).clip(0))[soft]

    def mid(a, b, m):
        x, y = W[:, I[a]].copy(), W[:, I[b]].copy()
        z = x + y
        p = y / np.maximum(z, 1e-9)
        W[:, I[a]] = z * np.maximum(1 - 2 * p, 0)
        W[:, I[b]] = z * np.maximum(2 * p - 1, 0)
        W[:, I[m]] += z * (1 - abs(2 * p - 1))

    for e in ("_l", "_r"):
        mid("uarm" + e, "farm" + e, "elbow" + e)
        mid("thigh" + e, "shin" + e, "knee" + e)
        mid("hips", "thigh" + e, "hip" + e)
        mid("chest", "uarm" + e, "shoulder" + e)
    # The right forearm is flesh, and turns with the hand.
    a, b = J["elbow_r"], J["wrist_r"]
    t = ss(0.35, 1.0, (V - a) @ (b - a) / ((b - a) @ (b - a)))
    f = W[:, I["farm_r"]].copy()
    W[:, I["twist_r"]] += f * t
    W[:, I["farm_r"]] = f * (1 - t)
    return W / W.sum(1, keepdims=True)


def bones_in(counts):
    """the first part of the file: his build with the right arm on both sides, and with the left, and each bone as he stood"""
    flat = np.eye(3)
    hi, kn, an = J["hip"], J["knee"], J["ankle"]
    hips = np.array([0, hi[1] + 0.018, hi[2] - 0.004])
    shy = (J["shoulder_l"][1] + J["shoulder_r"][1]) / 2
    waist = np.array([0, hi[1] + 0.36 * (shy - hi[1]), 0.004])
    mid = np.array([0, shy + 0.018, 0])
    place = dict(
        hips=(hips, flat), waist=(waist, flat), chest=(waist, flat), neck=(J["neck"], flat), head=(J["head"], flat)
    )
    builds = []
    for e, out in (("_r", -1), ("_l", 1)):
        side = np.array([out, 1, 1])
        sh, el, wr = J["shoulder" + e], J["elbow" + e], J["wrist" + e]
        h, k, a, toe = hi * side, kn * side, an * side, J["toe"] * side
        up, low = frame(sh, el), frame(el, wr)
        tip = frame(wr, J["grip" + e], J["first" + e] - J["last" + e])
        th, sn = frame(h, k), frame(k, a)
        ahead = nrm((toe - a) * [1, 0, 1])
        ft = np.stack([np.cross([0, 1, 0], ahead), [0, 1, 0], ahead], 1)
        for b, p, f in (
            ("shoulder", sh, up),
            ("uarm", sh, up),
            ("elbow", el, low),
            ("farm", el, low),
            ("twist", el, low),
            ("hand", wr, tip),
            ("grip", J["grip" + e], tip),
            ("curl", J["curl" + e], tip),
            ("hip", h, th),
            ("thigh", h, th),
            ("knee", k, sn),
            ("shin", k, sn),
            ("foot", a, ft),
            ("toes", toe, ft),
        ):
            place[b + e] = (p, f)
        n = np.linalg.norm
        builds.append(
            [J["top"][1]]
            + list(hi - hips)
            + list(waist - hips)
            + list(mid - waist)
            + list(sh * side - mid)
            + list(J["head"] - mid)
            + [n(kn - hi), n(an - kn), an[1], 0.31, n(el - sh), n(wr - el), 0.19, J["top"][1] - J["head"][1]]
            + list(J["neck"] - mid)
        )
    nums = builds[0] + builds[1]
    for b in BONES:
        p, f = place[b]
        assert abs(np.linalg.det(f) - 1) < 1e-6, b
        nums += [*p, *quat(f)]
    return bytearray(b"EINAR001") + struct.pack(
        f"<2i{len(nums)}i", len(nums), len(counts), *[round(x * 1e6) for x in nums]
    )


def simpler(T, p, n, count):
    """about `count` of the triangles, that still lie as those did"""
    # Called straight, for the package tells C nothing of its sizes, and falls over many corners.
    f = mo.simplifier.lib.meshopt_simplifyWithAttributes
    size, ptr = ctypes.c_size_t, ctypes.c_void_p
    f.argtypes = [ptr, ptr, size, ptr, size, size, ptr, size, ptr, size, ptr, size, ctypes.c_float, ctypes.c_uint, ptr]
    f.restype = size
    dest = np.zeros(T.size, np.uint32)
    err = np.zeros(1, np.float32)
    t = np.ascontiguousarray(T, np.uint32)
    P, N = np.ascontiguousarray(p, np.float32), np.ascontiguousarray(n, np.float32)
    w = np.full(3, 0.35, np.float32)
    at = lambda a: a.ctypes.data
    many = f(
        at(dest),
        at(t),
        T.size,
        at(P),
        len(P),
        12,
        at(N),
        12,
        at(w),
        3,
        None,
        count * 3,
        0.2,
        FALL if count < 60000 else 0,
        at(err),
    )
    return dest[:many].reshape(-1, 3), float(err[0])


def main():
    global HARD, SLACK_TOP, SLACK_LOW, BAG, STRAP
    folder, out = sys.argv[1:3]
    V, N, uv, corner, L, part, names, held = read(os.path.join(folder, "laid.blend"))
    things = [l.split()[2] for l in open(os.path.join(folder, "things.txt"))]
    which = lambda *ks: [i for i, n in enumerate(things) if any(k in n for k in ks)]
    HARD = which("tire_knee", "tire_shoulder", "buckle", "button")
    SLACK_TOP = which(
        "hoses_upper_arm",
        "hose_shoulder",
        "wires_motor_shoulder",
        "piston_shoulder",
        "rod_shoulder",
        "zip_tie.001",
        "zip_tie.004",
    )
    STRAP = [i for i in which("satchel_strap") if things[i] == "GEO-satchel_strap"]
    BAG = [i for i in which("satchel") if i not in STRAP]
    SLACK_LOW = which("hoses_lower_arm", "wires_forearm_thick", "hyd_rod_lower_arm")
    print("read", len(V), len(L), flush=True)
    part_of = np.zeros(len(V), int)
    part_of[corner[L]] = part[:, None]
    W = pulled(V, part_of, names, held)
    # One corner for each place on the sheet.
    key = np.concatenate([corner[:, None], np.round(uv * 65535).astype(np.int64)], 1)
    u, back = np.unique(key, axis=0, return_inverse=True)
    T = back.ravel()[L]
    p, n, w, on = V[u[:, 0]], N[u[:, 0]], W[u[:, 0]], u[:, 1:]
    # What no light comes to is not seen either, as the inside of the sleeves and what is under them.
    open_ = np.load(os.path.join(folder, "open.npy"))[..., 0].astype(np.float32)
    size = len(open_)
    lit = maximum_filter(open_, 3)
    spot = np.concatenate([on[T], on[T].mean(1, keepdims=True)], 1) / 65535 * (size - 1)
    spot = np.clip(np.round(spot).astype(int), 0, size - 1)
    seen = lit[spot[..., 1], spot[..., 0]].mean(1) > 0.03
    print("seen", seen.mean().round(3), flush=True)
    T = T[seen]
    file = bones_in(COUNTS)
    for count in COUNTS:
        t, err = simpler(T, p, n, count)
        keep, t = np.unique(t, return_inverse=True)
        t = t.reshape(-1, 3)
        print("made", len(keep), len(t), "off by", round(err, 5), flush=True)
        assert len(keep) < 65536
        four = np.argsort(-w[keep], 1)[:, :4]
        h = np.take_along_axis(w[keep], four, 1)
        h /= h.sum(1, keepdims=True)
        q = np.floor(h * 255).astype(int)
        q[:, 0] += 255 - q.sum(1)
        file += (
            struct.pack("<2i", len(keep), len(t))
            + np.clip(np.round((p[keep] + [1, 0.1, 1]) / 2.2 * 65535), 0, 65535).astype("<u2").tobytes()
            + np.clip(np.round(n[keep] * 127), -127, 127).astype("i1").tobytes()
            + np.stack([on[keep][:, 0], 65535 - on[keep][:, 1]], 1).astype("<u2").tobytes()
            + four.astype("u1").tobytes()
            + q.astype("u1").tobytes()
            + t.astype("<u2").tobytes()
        )
    open(os.path.join(out, "einar.body"), "wb").write(file)
    if "shape" not in sys.argv:
        pictures(folder, out)


def spread(a, there):
    """the empty places take what is nearest, so that no edge fades into black"""
    at = distance_transform_edt(~there, return_distances=False, return_indices=True)
    return a[tuple(at)]


def pictures(folder, out):
    sheet = lambda n: np.load(os.path.join(folder, n + ".npy")).astype(np.float32)[::-1]
    facing = sheet("facing")[..., :3]
    there = facing.sum(2) > 0
    n = facing * 2 - 1
    n = np.stack([n[..., 0], n[..., 2], -n[..., 1]], 2)
    byte = lambda a: np.clip(np.round(a * 255), 0, 255).astype("u1")
    colour = np.clip(sheet("colour")[..., :3], 0, 1)
    colour = np.where(colour < 0.0031308, colour * 12.92, 1.055 * np.maximum(colour, 1e-6) ** (1 / 2.4) - 0.055)
    size = len(there)
    free = np.repeat(np.repeat(sheet("open")[..., 0], 2, 0), 2, 1)[:size, :size]
    made = np.stack([free, sheet("rough")[..., 0], sheet("metal")[..., 0]], 2)
    for name, a in (("colour", colour), ("facing", nrm(n) * 0.5 + 0.5), ("made", made)):
        im = Image.fromarray(byte(spread(a, there)))
        for s in (size, size // 2):
            path = os.path.join(out, f"{name}{s}.jpg")
            halves(im, s).save(path, quality=82, subsampling=2)
            print(name, s, os.path.getsize(path), flush=True)


def halves(im, s):
    """the picture with one half as wide beside it, and under that one half as wide again, and so on"""
    all = Image.new("RGB", (s + s // 2, s))
    all.paste(im.resize((s, s), Image.LANCZOS), (0, 0))
    k, y = s // 2, 0
    while k >= 4:
        all.paste(im.resize((k, k), Image.BOX), (s, y))
        y += k
        k //= 2
    return all


main()
