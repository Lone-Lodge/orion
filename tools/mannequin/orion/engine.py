# engine.py out/ : orion.manne (three finenesses, bones, uv) and orion.png (the lean of the surface, what it is made of, how much light gets to it)
import bpy, os, sys, struct, math, numpy as np
import bones as B
from PIL import Image
from scipy.spatial import cKDTree

out = sys.argv[1]
nrm = B.nrm
W = np.load("poses.npz")["W"]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("orion.blend"))
o = [x for x in bpy.data.objects if x.type == "MESH"][0]
S = bpy.context.scene
# --- how much light gets to it
S.render.engine = "CYCLES"
S.cycles.samples = 24
S.world = S.world or bpy.data.worlds.new("w")
S.world.light_settings.distance = 0.22
S.render.bake.use_selected_to_active = False
S.render.bake.margin = 8
im = bpy.data.images.new("open", 512, 512)
im.colorspace_settings.name = "Non-Color"
X = o.data.materials[0].node_tree.nodes
k = X.new("ShaderNodeTexImage")
k.image = im
X.active = k
bpy.ops.object.select_all(action="DESELECT")
o.select_set(True)
bpy.context.view_layer.objects.active = o
bpy.ops.object.bake(type="AO")
a = np.array(im.pixels[:], np.float32).reshape(512, 512, 4)[::-1, :, 0]
from scipy.ndimage import gaussian_filter, distance_transform_edt, binary_erosion

wide = lambda m, ok: m[
    tuple(distance_transform_edt(~ok, return_distances=False, return_indices=True))
]  # what lies outside is as the nearest inside
OK = np.asarray(Image.open("colour.png").convert("L")) > 0
OK = binary_erosion(OK, iterations=6)
a = wide(a, OK[2::4, 2::4])
a = gaussian_filter(a, 1.0)
n = np.asarray(Image.open("normal.png").convert("RGB")).astype(int)
c = (np.asarray(Image.open("colour.png").convert("L")) / 255.0) ** 2.2
g = np.asarray(Image.open("glow.png").convert("RGB"))[:, :, 0] / 255.0
lean = n[:, :, :2] - 128
lean[np.abs(lean) <= 2] = 0
made = np.clip((0.545 - c) / (0.545 - 0.027), 0, 1) * 0.5
made = np.where(made < 0.03, 0, made)
made = np.maximum(made, g)
op = (
    np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("u1")).resize((2048, 2048), Image.BICUBIC)).astype(int)
    // 4
    * 4
)
P = np.stack([lean[:, :, 0] + 128, lean[:, :, 1] + 128, np.round(made * 255), op], 2).clip(0, 255).astype("u1")
P = wide(P, OK)
P[:, :, 3] = np.maximum(P[:, :, 3], 1)
Image.fromarray(P, "RGBA").save(out + "orion.png", optimize=True)


# --- three finenesses
def corners(ob):
    m = ob.data
    m.calc_loop_triangles()
    L = np.array([t.loops[:] for t in m.loop_triangles]).ravel()
    lv = np.zeros(len(m.loops), int)
    m.loops.foreach_get("vertex_index", lv)
    uv = np.zeros(len(m.loops) * 2)
    m.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    uv[:, 1] = 1 - uv[:, 1]
    nr = np.zeros(len(m.loops) * 3)
    m.corner_normals.foreach_get("vector", nr)
    nr = nr.reshape(-1, 3)
    co = np.zeros(len(m.vertices) * 3)
    m.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    # welded where place, uv and facing are the same
    key = np.concatenate([lv[:, None], np.round(uv * 65535), np.round(nr * 60)], 1).astype(int)
    u, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    T = inv.ravel()[L].reshape(-1, 3)
    p, t2, nn = co[lv[first]], uv[first], nr[first]
    # which way the picture goes to the right
    ab, ac = p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]]
    x, y = t2[T[:, 1]] - t2[T[:, 0]], t2[T[:, 2]] - t2[T[:, 0]]
    det = x[:, 0] * y[:, 1] - x[:, 1] * y[:, 0]
    r = (ab * y[:, 1:] - ac * x[:, 1:]) * np.sign(det)[:, None]
    s = np.zeros_like(p)
    [np.add.at(s, T[:, i], r) for i in range(3)]
    s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-12)
    print("corners", len(p), "triangles", len(T), "mirrored", round(float((det > 0).mean()), 4))
    return p, nn, s, t2, T


lods = [corners(o)]
for ratio in (0.30, 0.085):
    d = o.copy()
    d.data = o.data.copy()
    S.collection.objects.link(d)
    md = d.modifiers.new("d", "DECIMATE")
    md.ratio = ratio
    md.use_symmetry = True
    md.symmetry_axis = "X"
    e = d.evaluated_get(bpy.context.evaluated_depsgraph_get())
    d2 = bpy.data.objects.new("x", bpy.data.meshes.new_from_object(e))
    lods.append(corners(d2))
    bpy.data.objects.remove(d)
# --- the bones
I3 = np.eye(3)


def frame(d, z=np.array([0, 0, 1.0])):
    zz = nrm(z - d * (z @ d))
    return np.stack([np.cross(-d, zz), -d, zz], 1)


def quat(m):
    from scipy.spatial.transform import Rotation as R

    return R.from_matrix(m).as_quat()


SH, EL, WR, HIP, KN, AN = B.SH, B.EL, B.WR, B.HIP, B.KN, B.AN
V = B.V
H = SH[1] - HIP[1]
hips = np.array([0, HIP[1] + 0.018, HIP[2]])
waist = np.array([0, HIP[1] + 0.36 * H, 0.0])
mid = np.array([0, SH[1] + 0.018, SH[2]])
neck = B.neck
head = B.head
L = np.linalg.norm
toe = np.array([0.175, 0.02, 0.105])
top = V[:, 1].max()
fu, ff, ft, fs = (frame(nrm(b - a)) for a, b in ((SH, EL), (EL, WR), (HIP, KN), (KN, AN)))
foot = V[(V[:, 0] > 0) & (V[:, 1] < 0.05)][:, 2]
pl = {"hips": (hips, I3), "waist": (waist, I3), "chest": (waist, I3), "neck": (neck, I3), "head": (head, I3)}
M = np.diag([-1, 1, 1])
for k, (a_, f) in dict(
    shoulder=(SH, fu),
    uarm=(SH, fu),
    elbow=(EL, ff),
    farm=(EL, ff),
    twist=(EL, ff),
    hand=(WR, B.H),
    grip=(B.KNU, B.H),
    curl=(B.MIDJ, B.H),
    hip=(HIP, ft),
    thigh=(HIP, ft),
    knee=(KN, fs),
    shin=(KN, fs),
    foot=(AN, I3),
    toes=(toe, I3),
).items():
    pl[k + "_l"] = (a_, f)
    pl[k + "_r"] = (M @ a_, M @ f @ M)
b = dict(
    high=top,
    hip=(HIP[0], -0.018, 0),
    waist=waist - hips,
    back=mid - waist,
    shoulder=SH - mid,
    neck=head - mid,
    thigh=L(KN - HIP),
    shin=L(AN - KN),
    sole=AN[1],
    foot=foot.max() - foot.min(),
    arm=L(EL - SH),
    forearm=L(WR - EL),
    hand=0.19,
    head=top - head[1],
)
print({k: np.round(v, 3).tolist() for k, v in b.items()})
nums = [x for v in b.values() for x in np.atleast_1d(v)] + list(neck - mid)
for k in B.BONES:
    nums += [*pl[k][0], *quat(pl[k][1])]
F = (
    bytearray(b"MANNE002")
    + struct.pack("<3i", len(nums), 33, 3)
    + struct.pack(f"<{len(nums)}i", *[int(round(x * 1e6)) for x in nums])
)
i8 = lambda v: np.clip(np.round(v * 127), -127, 127).astype("i1").tobytes()
tr = cKDTree(V)
for p, nr, s, uv, T in lods:
    dd, ii = tr.query(p, k=3)
    ww = 1 / np.maximum(dd, 1e-6) ** 2
    ww /= ww.sum(1, keepdims=True)
    w = np.einsum("ij,ijk->ik", ww, W[ii])
    four = np.argsort(-w, 1)[:, :4]
    h = np.take_along_axis(w, four, 1)
    h /= h.sum(1, keepdims=True)
    qn = np.floor(h * 255).astype(int)
    qn[:, 0] += 255 - qn.sum(1)
    F += (
        struct.pack("<2i", len(p), len(T))
        + np.clip(np.round((p + [1, 0.1, 1]) / 2.2 * 65535), 0, 65535).astype("<u2").tobytes()
        + i8(nr)
        + i8(s)
        + np.clip(np.round(uv * 65535), 0, 65535).astype("<u2").tobytes()
        + four.astype("u1").tobytes()
        + qn.astype("u1").tobytes()
        + T.astype("<u2").tobytes()
    )
open(out + "orion.manne", "wb").write(F)
print("bytes", len(F))
