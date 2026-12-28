# paint.py [size] : the lines of the sheet on the fine surface, baked into the pictures of the light mesh
import bpy, os, sys, math, time, numpy as np
from scipy.interpolate import PchipInterpolator as PC, CubicSpline
from PIL import Image, ImageDraw, ImageFont

size = int(sys.argv[1]) if len(sys.argv) > 1 else 2048
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
q = np.load("cage.npz")
V, Q, TAG = q["v"], q["q"], q["tag"]
n = len(V)


def mesh(name, v, f):
    m = bpy.data.meshes.new(name)
    m.from_pydata(v.tolist(), [], f.tolist())
    m.update()
    o = bpy.data.objects.new(name, m)
    S.collection.objects.link(o)
    return o


nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
lo = mesh("orion", V, Q)
lo.data.shade_smooth()
ek = {tuple(sorted(e.vertices)): e for e in lo.data.edges}
for a in q["cut"].tolist():
    ek[tuple(sorted(a))].use_seam = True
import bmesh

SHARP = []
_b = bmesh.new()
_b.from_mesh(lo.data)
for _e in _b.edges:
    if (
        len(_e.link_faces) == 2
        and _e.calc_face_angle() > math.radians(22 if max(_v.co.y for _v in _e.verts) < 0.007 else 48)
        and all(TAG[_v.index] in ("jaw", "shoe", "toe", "sole") for _v in _e.verts)
    ):
        _e.smooth = False
        SHARP.append([_v.index for _v in _e.verts])
print(
    "sharp",
    sum(not _e.smooth for _e in _b.edges),
    "of them no seam",
    sum((not _e.smooth) and not _e.seam for _e in _b.edges),
    {str(TAG[_e.verts[0].index]) for _e in _b.edges if not _e.smooth},
)
_b.to_mesh(lo.data)
_b.free()


# --- the fine surface goes through the corners of the light one
def sub(P, level):
    o = mesh("h", P, Q)
    cr = o.data.attributes.new("crease_edge", "FLOAT", "EDGE")
    kk = {tuple(sorted(e.vertices)): e.index for e in o.data.edges}
    for a in SHARP:
        cr.data[kk[tuple(sorted(a))]].value = 1.0 if max(P[a[0]][1], P[a[1]][1]) < 0.012 else 0.55
    for k in ("arm", "head", "foot", "leg", "trunk", "hand"):
        a = o.data.attributes.new(k, "FLOAT", "POINT")
        a.data.foreach_set("value", GR[k])
    m = o.modifiers.new("s", "SUBSURF")
    m.levels = level
    m.use_limit_surface = True
    return o, o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()


is_ = lambda *t: np.isin(TAG, t).astype(np.float32)
GR = dict(
    arm=is_("arm", "elbow", "fore", "wrist", "palm", "web", "finger1", "finger2", "finger3", "finger4", "thumb"),
    hand=is_("palm", "web", "finger1", "finger2", "finger3", "finger4", "thumb"),
    head=is_("jaw", "head"),
    foot=is_("shoe", "sole", "toe"),
    leg=is_("leg", "knee", "ankle", "hiplow", "under"),
    trunk=is_("trunk", "neck", "hip"),
)
C = V.copy()
for _ in range(7):
    o, e = sub(C, 2)
    p = np.zeros(len(e.vertices) * 3)
    e.vertices.foreach_get("co", p)
    p = p.reshape(-1, 3)[:n]
    C += (V - p) * 0.95
    bpy.data.objects.remove(o)
print("surface misses its corners by at most mm", round(float(np.linalg.norm(V - p, axis=1).max() * 1000), 2))
o, e = sub(C, 4)
m = len(e.vertices)
p = np.zeros(m * 3)
e.vertices.foreach_get("co", p)
p = p.reshape(-1, 3)
f = np.zeros(len(e.loops), np.int32)
e.loops.foreach_get("vertex_index", f)
f = f.reshape(-1, 4)
W = {}
for k in GR:
    a = np.zeros(m, np.float32)
    e.attributes[k].data.foreach_get("value", a)
    W[k] = a
bpy.data.objects.remove(o)
t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
print("fine corners", m)


def norms(v):
    c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    n_ = np.zeros_like(v)
    for i in range(3):
        for k in range(3):
            n_[:, k] += np.bincount(t[:, i], c[:, k], m)
    return nrm(n_)


N = norms(p)
# how fast something changes along the surface, out of the edges round each corner
E = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 3]], f[:, [3, 0]]])
El = np.linalg.norm(p[E[:, 0]] - p[E[:, 1]], axis=1) + 1e-9


def even(d, a=0.35, b=4):
    g = abs(d[E[:, 0]] - d[E[:, 1]]) / El
    r = np.zeros(m)
    np.maximum.at(r, E[:, 0], g)
    np.maximum.at(r, E[:, 1], g)
    return d / np.clip(r * 0.93, a, b)


s = p.copy()
s[:, 0] = abs(s[:, 0])
x, y, z = s.T
arm, hand, head, foot = W["arm"] > 0.5, W["hand"] > 0.5, W["head"] > 0.5, W["foot"] >= 0.499
leg = (W["leg"] > 0.5) & ~arm
trunk = ~(arm | head | foot | leg)
DK = []
LN = []
GV = []
dark = lambda d, on, dome=0.0: DK.append((np.where(on, even(d), -0.05), dome))


def line(d, on, half):
    LN.append(np.where(on, half - abs(even(d)), -0.05))


def groove(d, on, half):
    GV.append(np.where(on, half - abs(even(d)), -0.05))


def smin(a, b, k):
    h = np.maximum(k - abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k / 4


def along(pts, a, b, thick=(1, 1), smooth=12):
    """how far a place (a, b) is from a line through the points, and how far along it"""
    P = np.array(pts, float)
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    c = PC(u, P)
    L = c(np.linspace(0, u[-1], 90))
    d = np.full(len(a), 9.0)
    at = np.zeros(len(a))
    A = np.stack([a, b], 1)
    for i in range(89):
        g = L[i + 1] - L[i]
        k = np.clip((A - L[i]) @ g / (g @ g), 0, 1)
        r = np.linalg.norm(A - L[i] - k[:, None] * g, axis=1)
        w = r < d
        d = np.where(w, r, d)
        at = np.where(w, (i + k) / 89, at)
    return d, at


# --- armhole: a thin line round, that goes over in the blade down the side
xs = PC([1.27, 1.30, 1.33, 1.37, 1.42, 1.455, 1.50], [0.158, 0.163, 0.169, 0.173, 0.161, 0.144, 0.115])
hole = x - xs(np.clip(y, 1.27, 1.5))
near = (y > 1.27) & (y < 1.50) & (x > 0.10) & ~head & (x < 0.21)
from scipy.spatial import cKDTree

_h = q["hv"]
_h = np.vstack([_h, _h[:1]])
_u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_h, axis=0), axis=1))]
from scipy.interpolate import splprep, splev

_tk, _ = splprep(_h.T, u=_u, per=1, s=len(_h) * 0.0016**2)
_c = np.array(splev(np.linspace(0, _u[-1], 3000), _tk)).T
dark(0.0032 - cKDTree(_c).query(s)[0], near & (y > 1.29))
xi = PC(
    [1.040, 1.052, 1.079, 1.15, 1.223, 1.277, 1.31, 1.335],
    [0.0690, 0.0705, 0.0740, 0.0885, 0.1010, 0.1270, 0.1480, 0.1660],
)
xo = PC(
    [1.040, 1.052, 1.079, 1.15, 1.223, 1.277, 1.31, 1.335],
    [0.0692, 0.0720, 0.0815, 0.1050, 0.1290, 0.1530, 0.1650, 0.1690],
)
yy = np.clip(y, 1.040, 1.335)
dark(np.minimum(np.minimum(x - xi(yy), xo(yy) - x), (y - 1.043) * 0.5), (y > 1.035) & (y < 1.330) & ~arm & (x > 0.04))
# --- the band in the crease of the hip
UX = [0.0, 0.030, 0.061, 0.088, 0.110, 0.128, 0.142, 0.150, 0.20]
UY = [0.872, 0.893, 0.930, 0.963, 0.990, 1.008, 1.020, 1.028, 1.034]
lx = [0.0, 0.014, 0.036, 0.069, 0.098, 0.121, 0.139, 0.152, 0.160, 0.20]
ly = [0.874, 0.868, 0.867, 0.893, 0.925, 0.952, 0.974, 0.988, 0.997, 1.004]
hu, hl = PC(UX, UY)(x), PC(lx, ly)(x)
dark(
    smin(smin(even(hu + 0.0015 - y), even(y - hl + 0.0012), 0.004), (x - 0.0135) * 0.7, 0.006),
    ~arm & (y > 0.84) & (y < 1.05) & (x > 0.008),
)
# --- under the jaw
yh = 1.530 + 0.571 * (0.083 - z)
yn = PC([-0.06, -0.030, 0.005, 0.030, 0.052, 0.075, 0.10], [1.622, 1.597, 1.566, 1.534, 1.503, 1.498, 1.497])(
    np.clip(z, -0.06, 0.10)
)
DK.append(
    (
        np.where(
            ~arm & (y > 1.48) & (y < 1.68) & (W["head"] < 0.9),
            np.minimum(even(y - yn), (0.60 - W["head"]) * 0.03),
            -0.05,
        ),
        0.0,
    )
)
# --- elbow, knee, wrist, ankle
EL, SH, WR, H, hdn = q["EL"], q["SH"], q["WR"], q["H"], q["hdn"]
du, df = nrm(EL - SH), nrm(WR - EL)
bd = nrm(du + df)
zz = nrm(np.array([0, 0, 1.0]) - bd * bd[2])
ox = np.cross(-bd, zz)
r = s - EL
ea, eb, ec = r @ bd, r @ ox, r @ zz
okk = arm & (abs(ea) < 0.075) & ~hand
dark((1 - np.sqrt((eb / 0.0300) ** 2 + (ea / 0.0305) ** 2)) * 0.030, okk & (abs(ec) > 0.012), 0.0026)
dark(0.0135 - abs(ea - 0.002), okk)
Kc = np.array([0.1235, 0.556, 0.030])
ka, kb, kc = y - Kc[1], x - Kc[0], z - Kc[2]
dark((1 - np.sqrt((kb / 0.0335) ** 2 + (ka / 0.0420) ** 2)) * 0.037, leg & (abs(ka) < 0.075) & (kc > 0.0), 0.0036)
dark((1 - np.sqrt((kb / 0.0330) ** 2 + (ka / 0.0400) ** 2)) * 0.036, leg & (abs(ka) < 0.075) & (kc < 0.0), 0.0016)
dark(0.0034 - abs(ka + 0.004), leg & (abs(ka) < 0.05))
wa = (s - WR) @ hdn
dark(0.0105 - abs(wa + 0.002), arm & (abs(wa) < 0.05))
az = PC([-0.05, -0.034, -0.012, 0.006, 0.030, 0.058, 0.09], [0.112, 0.106, 0.090, 0.086, 0.100, 0.127, 0.140])(
    np.clip(z, -0.05, 0.09)
)
dark(0.0030 - abs(y - az), (leg | foot) & (y < 0.16) & (y > 0.06) & (z < 0.085))


# --- the lines on arms and legs, the seams on the trunk and the shoe
def ink(pts, on, half, ends=(0.35, 0.35)):
    d, u = along(pts, x, y)
    hw = half * np.clip(np.minimum(u / 0.10 + ends[0], (1 - u) / 0.10 + ends[1]), 0, 1)
    g = even(d)
    LN.append(np.where(on, hw - g, -0.05))


ink(
    [(0.171, 1.367), (0.198, 1.338), (0.226, 1.303), (0.249, 1.255), (0.262, 1.215), (0.269, 1.180)],
    arm & ~hand,
    0.0016,
)
ink(
    [(0.323, 1.115), (0.329, 1.079), (0.322, 1.040), (0.321, 1.015), (0.335, 0.965), (0.347, 0.932)],
    arm & ~hand & (ec > -0.01),
    0.0014,
)
ink(
    [
        (0.1925, 0.432),
        (0.186, 0.396),
        (0.171, 0.357),
        (0.151, 0.322),
        (0.1455, 0.300),
        (0.1480, 0.250),
        (0.1540, 0.142),
    ],
    leg & (y < 0.5),
    0.0016,
)
bl = lambda a: 1.187 + 4.3 * a**2
chest = trunk & (z > 0.02) & (x < xi(np.clip(y, 1.04, 1.335))) & (y > 1.17) & (y < 1.30)
STEP = np.where(
    chest, 0.0022 * np.clip((y - bl(x)) / 0.0012 + 0.5, 0, 1) * np.clip((bl(x) + 0.030 - y) / 0.030, 0, 1), 0
)
groove(y - bl(x), chest & (y < 1.27), 0.0013)
groove(
    y - (1.0135 + 0.036 * np.clip(x / 0.070, 0, 1.1) ** 3.2), trunk & (x < 0.0700) & (y > 0.99) & (y < 1.055), 0.0015
)
groove(
    y - (1.434 + 0.012 * np.clip(x / 0.03, 0, 1) + 0.05 * np.clip(x - 0.03, 0, 1)),
    trunk & (z > 0.0) & (x < 0.142) & (y > 1.42) & (y < 1.47),
    0.0010,
)
FC = np.array([0.158, 0, 0])
cw, sw = math.cos(0.16), math.sin(0.16)
r = s - FC
fa = r[:, 2] * cw + r[:, 0] * sw
fb = r[:, 0] * cw - r[:, 2] * sw
groove(y - 0.0205, foot, 0.0010)
groove(
    fa - (0.092 - 1.1 * np.clip(0.055 - y, -0.05, 0.05) * 1.0 - 6 * fb**2),
    foot & (y > 0.021) & (y < 0.09) & (fa > 0.03),
    0.0008,
)
groove(fa + 0.004 + 0.25 * (y - 0.05), foot & (y > 0.021) & (y < 0.088) & (fa < 0.03), 0.0007)
# fingers: a dark ring where each begins, a fine one at the other joints
for k, t_ in enumerate(("finger1", "finger2", "finger3", "finger4", "thumb")):
    fv = np.flatnonzero((TAG == t_) & (V[:, 0] > 0))
    R = V[fv[:-1]].reshape(-1, 8, 3)
    cc = R.mean(1)
    hn = arm & hand
    from scipy.spatial import cKDTree

    near_ = hn & (
        cKDTree(
            V[
                np.flatnonzero(
                    (np.isin(TAG, ("finger1", "finger2", "finger3", "finger4", "thumb", "palm", "web"))) & (V[:, 0] > 0)
                )
            ]
        ).query(s)[0]
        < 9
    )
    own = np.zeros(m, bool)
    idx = np.flatnonzero(hn)
    allf = np.concatenate(
        [np.flatnonzero((TAG == u) & (V[:, 0] > 0)) for u in ("finger1", "finger2", "finger3", "finger4", "thumb")]
    )
    lab = np.concatenate(
        [
            np.full(((TAG == u) & (V[:, 0] > 0)).sum(), i)
            for i, u in enumerate(("finger1", "finger2", "finger3", "finger4", "thumb"))
        ]
    )
    own[idx] = lab[cKDTree(V[allf]).query(s[idx])[1]] == k
    for ri, (kind, w_) in {0: ("d", 0.0017), 4: ("g", 0.0008), 8: ("g", 0.0008)}.items():
        ax = nrm(cc[min(ri + 1, len(cc) - 1)] - cc[max(ri - 1, 0)]) if ri else nrm(cc[1] - cc[0])
        d = (s - cc[ri] - (ax * -0.0010 if ri == 0 else 0)) @ ax
        on = own & (np.linalg.norm(s - cc[ri], axis=1) < 0.0175)
        (dark(w_ - abs(d), on) if kind == "d" else groove(d, on, w_))
# --- the shooting star: a line all the way round the head, that begins and ends in a star
phi = np.degrees(np.arctan2(p[:, 0], p[:, 2] - 0.044)) % 360
hq = head & (abs(p[:, 1] - 1.655) < 0.012)
ph = np.radians(np.arange(-60, 310, 10))
rd = np.array(
    [np.median(np.hypot(p[hq, 0], p[hq, 2] - 0.044)[abs((phi[hq] - np.degrees(a) + 180) % 360 - 180) < 4]) for a in ph]
)
ax_, az_ = rd * np.sin(ph), rd * np.cos(ph)
dg = np.degrees(ph)
i28 = np.interp(28, dg, ax_), np.interp(28, dg, az_)
i150 = np.interp(150, dg, az_)
hk = []
for g, xx, zz_ in zip(dg, ax_, az_):
    if g <= 28:
        hk.append(1.608 + 0.098 * np.clip((i28[0] - xx) / (i28[0] + 0.052), 0, 1.02))
    elif g <= 150:
        hk.append(1.608 + 0.099 * (i28[1] - zz_) / (i28[1] - i150))
    else:
        hk.append(np.nan)
hk = np.array(hk)
far = [(215, 1.628), (240, 1.622), (262, 1.638), (282, 1.672)]
g_ = dg[~np.isnan(hk)]
hk = hk[~np.isnan(hk)]
k_ = g_ > -52
g_ = np.r_[g_[k_], [180, 215, 245, 270, 290], g_[k_][0] + 360]
hk = np.r_[hk[k_], [1.677, 1.636, 1.630, 1.658, 1.690], hk[k_][0]]
print("head line", np.round(hk, 3))
hs = PC(g_, hk)(np.where(phi > g_[-1], phi - 360, phi))
STAR = np.array([float(i28[0]), 1.608])
LN.append(np.where(head & (y > 1.55), 0.0018 - even(abs(p[:, 1] - hs)), -0.05))
D = np.max([a for a, _ in DK], 0)
dm = np.array([b for _, b in DK])[np.argmax([a for a, _ in DK], 0)]
L_ = np.max(LN, 0)
G_ = np.max(GV, 0)
h = STEP
rim = np.exp(-((D / 0.0011) ** 2))
h = (
    h
    - 0.0016 * rim
    - 0.0008 * np.clip(D / 0.002, 0, 1) * (dm == 0)
    + dm * np.sqrt(np.clip(1 - (1 - np.clip(D / 0.026, 0, 1)) ** 2, 0, 1))
    - 0.0010 * np.clip(L_ / 0.0010 + 0.6, 0, 1)
    - 0.0007 * np.clip(G_ / 0.0008 + 0.5, 0, 1)
)
hi = mesh("fine", p + N * h[:, None], f)
hi.data.shade_smooth()
for k, a in (("d", D), ("l", L_), ("g", G_)):
    hi.data.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", a.astype(np.float32))
w = p.astype(np.float32).copy()
w[:, 2] = np.where(head & (p[:, 2] > 0.05), 1.0, np.where(trunk & (z > 0.0), -1.0, 0.0))
hi.data.attributes.new("p", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", w.ravel())
# --- the word on the chest
im = Image.new("L", (2048, 512), 0)
d = ImageDraw.Draw(im)
fnt = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 250)
for i, ch in enumerate("ORION"):
    d.text((1024 + (i - 2) * (400 if 1 else 0) + (0 if ch != "I" else 0), 256), ch, font=fnt, fill=255, anchor="mm")
im.save("word.png")
LIGHT, DARK, AMBER = (0.56, 0.545, 0.535), (0.026, 0.026, 0.028), (1.0, 0.42, 0.045)
mt = bpy.data.materials.new("fine")
mt.use_nodes = True
X = mt.node_tree.nodes
K = mt.node_tree.links
X.remove(X["Principled BSDF"])


def at(a):
    b = X.new("ShaderNodeAttribute")
    b.attribute_name = a
    return b.outputs


def ma(op, a, b=None):
    k = X.new("ShaderNodeMath")
    k.operation = op
    for i, v_ in enumerate((a, b)):
        if v_ is None:
            continue
        if isinstance(v_, (int, float)):
            k.inputs[i].default_value = v_
        else:
            K.new(v_, k.inputs[i])
    return k.outputs[0]


xyz = X.new("ShaderNodeSeparateXYZ")
K.new(at("p")["Vector"], xyz.inputs[0])
px, py, pw = xyz.outputs


def star(R, turn):
    u, v_ = ma("SUBTRACT", px, float(STAR[0])), ma("SUBTRACT", py, float(STAR[1]))
    u = ma("MULTIPLY", u, 1.22)
    c_, s_ = math.cos(turn), math.sin(turn)
    a = ma("ABSOLUTE", ma("ADD", ma("MULTIPLY", u, c_), ma("MULTIPLY", v_, s_)))
    b = ma("ABSOLUTE", ma("SUBTRACT", ma("MULTIPLY", v_, c_), ma("MULTIPLY", u, s_)))
    return ma(
        "MULTIPLY",
        ma("LESS_THAN", ma("ADD", ma("POWER", a, 0.62), ma("POWER", b, 0.62)), R**0.62),
        ma("GREATER_THAN", pw, 0.5),
    )


stars = ma("MAXIMUM", star(0.0140, 0.0), star(0.0085, math.pi / 4))
cv = X.new("ShaderNodeCombineXYZ")
K.new(ma("ADD", ma("DIVIDE", px, 0.158), 0.5), cv.inputs[0])
K.new(ma("ADD", ma("DIVIDE", ma("SUBTRACT", py, 1.399), 0.0395), 0.5), cv.inputs[1])
ti = X.new("ShaderNodeTexImage")
ti.image = bpy.data.images.load(os.path.abspath("word.png"))
ti.image.colorspace_settings.name = "Non-Color"
ti.extension = "CLIP"
K.new(cv.outputs[0], ti.inputs[0])
word = ma("MULTIPLY", ti.outputs[0], ma("LESS_THAN", pw, -0.5))


def bs(n_, c, ro):
    b = X.new("ShaderNodeBsdfPrincipled")
    b.name = n_
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = ro
    return b.outputs[0]


def mix(fa_, a, b):
    k = X.new("ShaderNodeMixShader")
    K.new(fa_, k.inputs[0])
    K.new(a, k.inputs[1])
    K.new(b, k.inputs[2])
    return k.outputs[0]


sh = mix(ma("GREATER_THAN", at("d")["Fac"], 0.0), bs("light", LIGHT, 0.50), bs("dark", DARK, 0.55))
sh = mix(ma("GREATER_THAN", at("l")["Fac"], 0.0), sh, bs("ink", DARK, 0.55))
sh = mix(ma("GREATER_THAN", at("g")["Fac"], 0.0), sh, bs("seam", (0.27, 0.262, 0.257), 0.5))
sh = mix(word, sh, bs("word", (0.05, 0.05, 0.055), 0.5))
sh = mix(stars, sh, bs("star", AMBER, 0.4))
K.new(sh, X["Material Output"].inputs[0])
hi.data.materials.append(mt)
# --- cut open and laid flat, the head larger than the rest
bpy.context.view_layer.objects.active = lo
bpy.ops.object.select_all(action="DESELECT")
lo.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.004)
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.object.mode_set(mode="OBJECT")
uv = lo.data.uv_layers.active.data
for g in lo.data.polygons:
    tg = TAG[list(g.vertices)]
    k = (
        1.7
        if np.isin(tg, ("head", "jaw")).all()
        else 1.15
        if np.isin(tg, ("finger1", "finger2", "finger3", "finger4", "thumb")).any()
        else 1.0
    )
    for l_ in g.loop_indices:
        uv[l_].uv = uv[l_].uv * k
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.pack_islands(rotate=True, scale=True, margin=0.003)
bpy.ops.object.mode_set(mode="OBJECT")
U = np.zeros(len(lo.data.loops) * 2)
lo.data.uv_layers.active.data.foreach_get("uv", U)
U = U.reshape(-1, 4, 2)
area = abs(sum(U[:, i, 0] * U[:, (i + 1) % 4, 1] - U[:, (i + 1) % 4, 0] * U[:, i, 1] for i in range(4))).sum() / 2
print("of the picture used", round(float(area), 2))
m_ = bpy.data.materials.new("orion")
m_.use_nodes = True
lo.data.materials.append(m_)
X = m_.node_tree.nodes
K = m_.node_tree.links
S.render.engine = "CYCLES"
S.cycles.use_denoising = False
S.cycles.samples = 16
B = S.render.bake
B.use_selected_to_active = True
B.cage_extrusion = 0.006
B.max_ray_distance = 0.014
B.margin = 8
bpy.ops.object.select_all(action="DESELECT")
hi.select_set(True)
lo.select_set(True)
bpy.context.view_layer.objects.active = lo
IM = {}


def bake(nm, kind, data):
    im = bpy.data.images.new(nm, size, size)
    im.colorspace_settings.name = "Non-Color" if data else "sRGB"
    k = X.new("ShaderNodeTexImage")
    k.image = im
    X.active = k
    t0 = time.time()
    bpy.ops.object.bake(type=kind)
    im.filepath_raw = os.path.abspath(nm + ".png")
    im.file_format = "PNG"
    im.save()
    IM[nm] = k
    print(nm, round(time.time() - t0, 1), "s")


bake("normal", "NORMAL", True)
bake("rough", "ROUGHNESS", True)


def glow(pick):
    for b in [k for k in mt.node_tree.nodes if k.type == "BSDF_PRINCIPLED"]:
        b.inputs["Emission Color"].default_value = (*pick(b), 1)
        b.inputs["Emission Strength"].default_value = 1


glow(lambda b: tuple(b.inputs["Base Color"].default_value)[:3])
bake("colour", "EMIT", False)
glow(lambda b: AMBER if b.name == "star" else (0, 0, 0))
bake("glow", "EMIT", False)
b = X["Principled BSDF"]
nm = X.new("ShaderNodeNormalMap")
K.new(IM["normal"].outputs[0], nm.inputs["Color"])
K.new(nm.outputs[0], b.inputs["Normal"])
K.new(IM["rough"].outputs[0], b.inputs["Roughness"])
K.new(IM["colour"].outputs[0], b.inputs["Base Color"])
K.new(IM["glow"].outputs[0], b.inputs["Emission Color"])
b.inputs["Emission Strength"].default_value = 0.9
bpy.data.objects.remove(hi)
lo.name = "orion_light"
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("orion.blend"))
