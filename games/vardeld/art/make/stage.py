# What all the drawings of Vardeld are made with: small models built of round forms, seen aslant from above by a camera without
# perspective, and drawn as colour, lean and glow. `figures.py` and `things.py` say what they look like.
#
#   pip install bpy OpenEXR pillow
#   python figures.py [name ...]    python things.py    python ground.py
import math, os, sys
import bpy, numpy as np, OpenEXR
from mathutils import Matrix, Vector, noise
from PIL import Image

PPM = 72                      # pixels to a metre, if nothing else is said
TILT = math.radians(46)       # how far the camera looks down
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
TMP = "/tmp/vardeld_art"
os.makedirs(TMP, exist_ok=True)

def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = 20
    s.cycles.use_denoising = False
    s.cycles.max_bounces = 0
    s.render.film_transparent = True
    s.render.use_persistent_data = True
    s.render.image_settings.media_type = "MULTI_LAYER_IMAGE"
    s.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"
    v = s.view_layers[0]
    v.use_pass_diffuse_color = v.use_pass_normal = v.use_pass_emit = v.use_pass_ambient_occlusion = True
    w = bpy.data.worlds.new("w"); s.world = w
    w.light_settings.distance = 0.5
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; o = bpy.data.objects.new("c", c); s.collection.objects.link(o); s.camera = o
    return s

MATS = {}
def mat(name, colour, glow=0.0, rough=0.0, scale=9.0):
    """A colour, uneven by `rough`, that glows by itself if `glow` is over 0."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    rgb = tuple(int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = tuple(c ** 2.2 for c in rgb)
    b.inputs["Specular IOR Level"].default_value = 0
    b.inputs["Roughness"].default_value = 1
    if rough:
        t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 5
        co = n.new("ShaderNodeTexCoord"); l.new(co.outputs["Object"], t.inputs["Vector"])
        r = n.new("ShaderNodeValToRGB"); l.new(t.outputs["Fac"], r.inputs["Fac"])
        r.color_ramp.elements[0].position = 0.32; r.color_ramp.elements[1].position = 0.68
        r.color_ramp.elements[0].color = tuple(c * (1 - rough) for c in lin) + (1,)
        r.color_ramp.elements[1].color = tuple(min(1, c * (1 + rough)) for c in lin) + (1,)
        l.new(r.outputs["Color"], b.inputs["Base Color"])
    else: b.inputs["Base Color"].default_value = lin + (1,)
    if glow:
        b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        b.inputs["Emission Strength"].default_value = glow
    MATS[name] = m
    return m

def joint(at=(0, 0, 0), parent=None):
    o = bpy.data.objects.new("j", None); o.location = at
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def mesh(verts, faces, m, parent=None, at=(0, 0, 0), soft=True, sub=0):
    d = bpy.data.meshes.new("m"); d.from_pydata([tuple(v) for v in verts], [], faces); d.update()
    if soft: d.shade_smooth()
    d.materials.append(m)
    o = bpy.data.objects.new("m", d); o.location = at
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    if sub:
        x = o.modifiers.new("s", "SUBSURF"); x.levels = x.render_levels = sub
    return o

def lathe(profile, m, parent=None, at=(0, 0, 0), n=20, squash=(1, 1), rough=0.0, seed=0, turn=(0, 0, 0), soft=True, sub=0):
    """`profile` is (radius, height) from below upwards, turned round an upright axis."""
    vs, fs = [], []
    for j, (r, z) in enumerate(profile):
        for i in range(n):
            a = i / n * math.tau
            k = 1 + (rough * noise.noise(Vector((math.cos(a) * 1.7 + seed * 7.1, math.sin(a) * 1.7, z * 2.3 + seed))) if rough else 0)
            vs.append((math.cos(a) * r * k * squash[0], math.sin(a) * r * k * squash[1], z))
    for j in range(len(profile) - 1):
        for i in range(n): fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    fs.append(tuple(range(n - 1, -1, -1))); fs.append(tuple(range((len(profile) - 1) * n, len(profile) * n)))
    o = mesh(vs, fs, m, parent, at, soft, sub); o.rotation_euler = turn
    return o

def ball(size, m, parent=None, at=(0, 0, 0), turn=(0, 0, 0), rough=0.0, seed=0, n=18):
    s = (size, size, size) if not isinstance(size, tuple) else size
    prof = [(max(0.001, math.sin(k / 10 * math.pi)), -math.cos(k / 10 * math.pi)) for k in range(11)]
    o = lathe(prof, m, parent, at, n, rough=rough, seed=seed, turn=turn); o.scale = s
    return o

def limb(long, r0, r1, m, parent, at=(0, 0, 0), n=12, bulge=1.1):
    """Hangs down from its joint."""
    p = [(0.02, -long - r1 * 0.8), (r1 * 0.8, -long - r1 * 0.5), (r1, -long), ((r0 + r1) / 2 * bulge, -long / 2), (r0, 0), (r0 * 0.8, r0 * 0.5), (0.02, r0 * 0.8)]
    return lathe(p, m, parent, at, n)

def box(size, m, parent=None, at=(0, 0, 0), turn=(0, 0, 0), round=0.02):
    x, y, z = (s / 2 for s in size)
    o = mesh([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, parent, at, soft=False)
    o.rotation_euler = turn
    b = o.modifiers.new("b", "BEVEL"); b.width = round; b.segments = 2
    return o

def srgb(x): return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - 0.055)

FINE = 2
def shoot(half_w, up, down, middle=(0, 0, 0), PPM=PPM):
    """The picture of what stands round `middle`: colour and lean, `half_w` metres each way, `up` and `down` on the picture."""
    s = bpy.context.scene
    w, h = round(half_w * 2 * PPM), round((up + down) * PPM)
    s.render.resolution_x, s.render.resolution_y = w * FINE, h * FINE
    c = s.camera
    fwd = Vector((0, math.cos(TILT), -math.sin(TILT))); upv = Vector((0, math.sin(TILT), math.cos(TILT)))
    c.rotation_euler = (math.pi / 2 - TILT, 0, 0)
    c.location = Vector(middle) + upv * ((up - down) / 2) - fwd * 30
    c.data.ortho_scale = max(w, h) / PPM; c.data.clip_end = 100
    s.render.filepath = TMP + "/f" + str(os.getpid())
    bpy.ops.render.render(write_still=True)
    p = s.render.filepath + ".exr"
    f = {k: v for part in OpenEXR.File(p, separate_channels=True).parts for k, v in part.channels.items()}
    g = lambda pas, ch: next(v.pixels for k, v in f.items() if k.endswith(pas + "." + ch))
    a = g("Combined", "A").astype(np.float32)
    col = np.stack([g("Diffuse Color", k) for k in "RGB"], -1); ao = g("Ambient Occlusion", "R"); n = np.stack([g("Normal", k) for k in "XYZ"], -1); em = g("Emission", "R")
    os.remove(p)
    def less(x):
        q = x.reshape(h, FINE, w, FINE, -1).mean((1, 3)); return q
    A = less(a)
    col, ao, n, em = less(col), less(ao), less(n), less(em)
    k = np.maximum(A, 1e-4)
    col, ao, n, em = col / k, np.clip(ao / k, 0, 1), n / k, np.clip(em / k, 0, 1)
    shade = (0.35 + 0.65 * ao) * (0.80 + 0.20 * np.clip(n[..., 2:3], 0, 1))
    rgb = srgb(np.clip(col * np.where(em > 0.3, 1, shade), 0, 1))
    lean = n[..., :2] * np.clip(A, 0, 1)
    rgba = np.concatenate([rgb, np.clip(A, 0, 1)], -1)
    r = np.concatenate([np.clip(lean * 0.5 + 128 / 255, 0, 1), em, np.ones_like(em)], -1)
    return (rgba * 255 + 0.5).astype(np.uint8), (r * 255 + 0.5).astype(np.uint8)
