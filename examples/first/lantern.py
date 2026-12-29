# Makes models/lantern.glb in Blender: blender -b -P lantern.py
import bpy, math, os

bpy.ops.wm.read_factory_settings(use_empty=True)


def paint(name, colour, glow=0.0, rough=0.6, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*colour, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Emission Color'].default_value = (*colour, 1)
    p.inputs['Emission Strength'].default_value = glow
    return m


iron = paint('Iron', (0.05, 0.045, 0.04), rough=0.5, metal=0.6)
flame = paint('Flame', (1, 0.5, 0.12), glow=3)


def done(what):
    o = bpy.context.object
    o.data.materials.append(what)


def post(x, y, z, wide, high, what, sides=6, top=None):
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=wide, radius2=wide if top is None else top, depth=high, location=(x, y, z + high / 2))
    done(what)


post(0, 0, 0, 0.2, 0.05, iron)
post(0, 0, 0.05, 0.13, 0.3, flame)
for i in range(6):
    a = math.tau * i / 6
    post(0.165 * math.cos(a), 0.165 * math.sin(a), 0.04, 0.014, 0.33, iron, 4)
post(0, 0, 0.36, 0.23, 0.13, iron, top=0.04)
bpy.ops.mesh.primitive_torus_add(location=(0, 0, 0.54), rotation=(math.pi / 2, 0, 0), major_radius=0.06, minor_radius=0.013, major_segments=16, minor_segments=6)
done(iron)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.join()
bpy.context.object.name = 'Lantern'
bpy.ops.export_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models', 'lantern.glb'), export_format='GLB')
