"""Pictures of meshes, to look at while the villagers are made."""
import bpy, numpy as np, math
from mathutils import Vector

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def material(name, image=None, colour=(0.6, 0.6, 0.6), alpha=None, rough=0.6, normal=None, sss=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]; p.inputs["Roughness"].default_value = rough
    p.inputs["Base Color"].default_value = (*colour, 1)
    if image:
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(image, check_existing=True) if isinstance(image, str) else image
        x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
        x.inputs[7].default_value = (*colour, 1)
        l.new(t.outputs[0], x.inputs[6]); l.new(x.outputs[2], p.inputs["Base Color"])
        if alpha: l.new(t.outputs[1], p.inputs["Alpha"])
    return m

def add(name, v, f, m, uv=None, fuv=None, at=(0, 0, 0)):
    """v as x to its left, y up, z ahead"""
    me = bpy.data.meshes.new(name)
    v = np.asarray(v) + at
    me.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).tolist(), [], np.asarray(f).tolist())
    if uv is not None:
        lay = me.uv_layers.new(); lay.data.foreach_set("uv", np.asarray(uv)[np.asarray(fuv).ravel()].astype(np.float32).ravel())
    me.materials.append(m); me.shade_smooth()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def shoot(path, eye, to, w=1600, h=900, lens=50, samples=24):
    s = bpy.context.scene
    f = lambda p: Vector((p[0], -p[2], p[1]))
    c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(c); s.camera = c
    c.data.lens = lens; c.location = f(eye); c.rotation_euler = (f(to) - f(eye)).to_track_quat("-Z", "Y").to_euler()
    if not s.world:
        s.world = bpy.data.worlds.new("w"); s.world.use_nodes = True
        s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.65, 0.8, 1); s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.7
        L = bpy.data.lights.new("s", "SUN"); L.energy = 3.2; L.angle = 0.05; L.color = (1, 0.95, 0.87)
        o = bpy.data.objects.new("s", L); s.collection.objects.link(o); o.rotation_euler = (math.radians(50), 0, math.radians(35))
    s.render.engine = "CYCLES"; s.cycles.samples = samples; s.cycles.use_denoising = False; s.cycles.max_bounces = 3
    s.render.resolution_x, s.render.resolution_y = w, h; s.view_settings.view_transform = "AgX"
    s.render.image_settings.file_format = "JPEG" ; s.render.filepath = path; s.render.threads_mode = "FIXED"; s.render.threads = 4
    bpy.ops.render.render(write_still=True)
