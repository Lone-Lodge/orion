# Makes post.glb in Blender: blender -b -P post.py
# A post of two bones that bends in "Wave" and grows in "Grow", with a picture on it, and a
# lamp that hangs in the upper bone and is no part of the bent mesh. It has two shapes to go over
# into: "Stout", twice as wide in its lower half, that comes and goes in "Puff", and "Slant".
import bpy, math, os
import bmesh
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24

def look(name, colour, rough=0.8, metal=0.0, glow=None, image=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*colour, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if glow:
        p.inputs['Emission Color'].default_value = (*glow, 1)
        p.inputs['Emission Strength'].default_value = 1
    if image:
        t = m.node_tree.nodes.new('ShaderNodeTexImage')
        t.image = image
        m.node_tree.links.new(t.outputs['Color'], p.inputs['Base Color'])
    return m

# Red below and blue above, 8 pixels high.
image = bpy.data.images.new('stripes', 4, 8)
image.pixels = [c for y in range(8) for x in range(4) for c in ((1, 0, 0, 1) if y < 4 else (0, 0, 1, 1))]
image.pack()

# A post 2 metres high and 0.4 wide, cut in eight along its height.
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.2, depth=2, location=(0, 0, 1))
post = bpy.context.object
post.name = 'Post'
bm = bmesh.new()
bm.from_mesh(post.data)
for i in range(1, 8):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -1 + i * 0.25), plane_no=(0, 0, 1))
uv = bm.loops.layers.uv.verify()
for f in bm.faces:
    for l in f.loops:
        l[uv].uv = (0.5, min(max((l.vert.co.z + 1) / 2, 0.01), 0.99))
bm.to_mesh(post.data)
bm.free()
bpy.ops.object.transform_apply(location=True)
post.data.materials.append(look('stripes', (1, 1, 1), image=image))

bpy.ops.object.armature_add(location=(0, 0, 0))
rig = bpy.context.object
rig.name = 'Rig'
bpy.ops.object.mode_set(mode='EDIT')
low = rig.data.edit_bones[0]
low.name = 'low'
low.head, low.tail = (0, 0, 0), (0, 0, 1)
high = rig.data.edit_bones.new('high')
high.head, high.tail, high.parent, high.use_connect = (0, 0, 1), (0, 0, 2), low, True
bpy.ops.object.mode_set(mode='OBJECT')
post.parent = rig
for name, inside in (('low', lambda z: z < 0.999), ('high', lambda z: z > 0.999)):
    group = post.vertex_groups.new(name=name)
    group.add([v.index for v in post.data.vertices if inside(v.co.z)], 1, 'REPLACE')
post.modifiers.new('Rig', 'ARMATURE').object = rig

post.shape_key_add(name='Basis')
stout, slant = post.shape_key_add(name='Stout'), post.shape_key_add(name='Slant')
for v in post.data.vertices:
    if v.co.z < 0.999:
        stout.data[v.index].co = (v.co.x * 2, v.co.y * 2, v.co.z)
    slant.data[v.index].co = (v.co.x + v.co.z * 0.5, v.co.y, v.co.z)
stout.value = slant.value = 0
keys = post.data.shape_keys
keys.animation_data_create()
keys.animation_data.action = bpy.data.actions.new('Puff')
for frame, much in ((0, 0), (24, 1), (48, 0)):
    stout.value = much
    stout.keyframe_insert('value', frame=frame)
track = keys.animation_data.nla_tracks.new()
track.name = 'Puff'
track.strips.new('Puff', 0, keys.animation_data.action)
keys.animation_data.action = None

bpy.ops.mesh.primitive_cube_add(size=0.2)
lamp = bpy.context.object
lamp.name = 'Lamp'
lamp.data.materials.append(look('lamp', (0.1, 0.1, 0.1), rough=0.3, metal=1, glow=(1, 0.5, 0)))
lamp.parent, lamp.parent_type, lamp.parent_bone = rig, 'BONE', 'high'
lamp.location = (0, 0.1, 0)

rig.animation_data_create()
bone = rig.pose.bones['high']
bone.rotation_mode = 'QUATERNION'
for name in ('Wave', 'Grow'):
    action = bpy.data.actions.new(name)
    rig.animation_data.action = action
    for frame, part in ((0, 0), (24, 1), (48, 0)):
        bone.rotation_quaternion = (1, 0, 0, 0)
        bone.scale = (1, 1, 1)
        if name == 'Wave':
            # Up to a right angle after a second.
            a = math.radians(90) * part
            bone.rotation_quaternion = (math.cos(a / 2), math.sin(a / 2), 0, 0)
            bone.keyframe_insert('rotation_quaternion', frame=frame)
        else:
            bone.scale = (1, 1 + part, 1)
            bone.keyframe_insert('scale', frame=frame)
    track = rig.animation_data.nla_tracks.new()
    track.name = name
    track.strips.new(name, 0, action)
rig.animation_data.action = None
bpy.ops.export_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'post.glb'), export_format='GLB')
