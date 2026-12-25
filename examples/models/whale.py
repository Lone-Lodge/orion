# Makes whale.glb in Blender: blender -b -P whale.py
# A whale of one mesh with bones along its back and in its fins, that swims in "Swim", dives in
# "Dive" and turns over in "Roll". It is about three metres long, and swims towards -y here,
# which is +z in the file.
import bpy, math, os
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = 24
WIDE, LONG = 24, 40


def look(name, colour, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*colour, 1)
    p.inputs['Roughness'].default_value = rough
    return m


def between(rows, t):
    for (a, x), (b, y) in zip(rows, rows[1:]):
        if t <= b:
            k = (t - a) / (b - a)
            k = k * k * (3 - 2 * k)
            return x + (y - x) * k
    return rows[-1][1]


# How wide and high the body is from the nose, 0, to the tail, 1.
wide = [(0, 0.02), (0.05, 0.24), (0.16, 0.42), (0.34, 0.5), (0.6, 0.3), (0.85, 0.09), (1, 0.05)]
high = [(0, 0.02), (0.05, 0.2), (0.16, 0.37), (0.34, 0.45), (0.6, 0.31), (0.85, 0.12), (1, 0.035)]
corners, faces, paints = [], [], []
for i in range(LONG + 1):
    t = i / LONG
    for k in range(WIDE):
        a = k / WIDE * math.tau
        x, z = math.cos(a) * between(wide, t), math.sin(a) * between(high, t)
        corners.append((x, -1.5 + 3 * t, z * (0.85 if z < 0 else 1)))
for i in range(LONG):
    for k in range(WIDE):
        n = (k + 1) % WIDE
        faces.append((i * WIDE + k, i * WIDE + n, (i + 1) * WIDE + n, (i + 1) * WIDE + k))
        low = math.sin((k + 0.5) / WIDE * math.tau) < -0.3 and i < LONG * 0.62
        paints.append(2 if low and k % 2 else 1 if low else 0)
faces += [tuple(range(WIDE)), tuple(range(LONG * WIDE, (LONG + 1) * WIDE))[::-1]]
paints += [0, 0]


# A fin: a flat drop from `root` along `way`, `back` being towards the tail.
def fin(root, way, back, long, broad):
    root, way, back = Vector(root), Vector(way).normalized(), Vector(back).normalized()
    up, first, steps = way.cross(back).normalized(), len(corners), 10
    for i in range(steps + 1):
        t = i / steps
        half = broad * (math.sqrt(max(1 - t ** 2.2, 0)) * 0.5 + 0.02)
        middle = root + way * long * t + back * (t * t * long * 0.45)
        for side, thick in ((-half, 0), (0, 0.045 * (1 - t) + 0.006), (half, 0), (0, -0.045 * (1 - t) - 0.006)):
            corners.append(tuple(middle + back * side + up * thick))
    for i in range(steps):
        for k in range(4):
            a, b = first + i * 4 + k, first + i * 4 + (k + 1) % 4
            faces.append((a, b, b + 4, a + 4))
            paints.append(0)


body = len(corners)
fin((0.36, -0.75, -0.16), (1, 0.35, -0.28), (0, 1, 0), 0.95, 0.42)
left = len(corners)
fin((-0.36, -0.75, -0.16), (-1, 0.35, -0.28), (0, 1, 0), 0.95, 0.42)
right = len(corners)
fin((0, 1.42, 0), (1, 0.25, 0), (0, 1, 0), 0.62, 0.36)
fin((0, 1.42, 0), (-1, 0.25, 0), (0, 1, 0), 0.62, 0.36)
fin((0, 0.42, 0.3), (0, 0.35, 1), (0, 1, 0), 0.26, 0.34)

mesh = bpy.data.meshes.new('Whale')
mesh.from_pydata(corners, [], faces)
for m in (look('back', (0.035, 0.12, 0.3), 0.45), look('belly', (0.86, 0.84, 0.76), 0.6), look('groove', (0.5, 0.56, 0.62), 0.7)):
    mesh.materials.append(m)
for face, paint in zip(mesh.polygons, paints):
    face.material_index, face.use_smooth = paint, True
whale = bpy.data.objects.new('Whale', mesh)
bpy.context.collection.objects.link(whale)
bpy.context.view_layer.objects.active = whale
whale.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode='OBJECT')

# The bones: five along the back, from the head to the tail, and one in each fin.
JOINTS = [-1.5, -0.6, 0.1, 0.65, 1.1, 1.75]
NAMES = ['head', 'chest', 'waist', 'stem', 'tail']
bpy.ops.object.armature_add(location=(0, 0, 0))
rig = bpy.context.object
rig.name = 'Rig'
bpy.ops.object.mode_set(mode='EDIT')
rig.data.edit_bones.remove(rig.data.edit_bones[0])
# The chest carries the rest, so that the head and the tail move about it.
for name, under in (('chest', None), ('head', 'chest'), ('waist', 'chest'), ('stem', 'waist'), ('tail', 'stem')):
    i, b = NAMES.index(name), rig.data.edit_bones.new(name)
    ends = (JOINTS[i], JOINTS[i + 1])
    b.head, b.tail = (0, ends[1 if name == 'head' else 0], 0), (0, ends[0 if name == 'head' else 1], 0)
    b.parent = rig.data.edit_bones[under] if under else None
for name, side in (('fin_left', 1), ('fin_right', -1)):
    b = rig.data.edit_bones.new(name)
    b.head, b.tail, b.parent = (0.36 * side, -0.75, -0.16), (1.2 * side, -0.4, -0.4), rig.data.edit_bones['chest']
bpy.ops.object.mode_set(mode='OBJECT')

# Each corner follows the bones nearest to it along the back, softly from one to the next.
groups = {name: whale.vertex_groups.new(name=name) for name in NAMES + ['fin_left', 'fin_right']}
middles = [(a + b) / 2 for a, b in zip(JOINTS, JOINTS[1:])]
for i, (x, y, z) in enumerate(corners):
    if body <= i < right:
        side = 'fin_left' if i < left else 'fin_right'
        much = min(max((abs(x) - 0.34) / 0.2, 0), 1)
        groups[side].add([i], much, 'REPLACE')
        groups['chest'].add([i], 1 - much, 'REPLACE')
        continue
    k = 0
    while k < 3 and y > middles[k + 1]:
        k += 1
    part = min(max((y - middles[k]) / (middles[k + 1] - middles[k]), 0), 1)
    groups[NAMES[k]].add([i], 1 - part, 'REPLACE')
    groups[NAMES[k + 1]].add([i], part, 'REPLACE')
whale.parent = rig
whale.modifiers.new('Rig', 'ARMATURE').object = rig

# Two eyes, that hang in the head as they are.
bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.05)
ball = bpy.context.object.data
ball.materials.append(look('eye', (0.01, 0.01, 0.012), 0.12))
bpy.ops.object.shade_smooth()
bpy.data.objects.remove(bpy.context.object)
for side in (1, -1):
    eye = bpy.data.objects.new('Eye', ball)
    bpy.context.collection.objects.link(eye)
    eye.parent, eye.parent_type, eye.parent_bone = rig, 'BONE', 'head'
    bpy.context.view_layer.update()
    eye.matrix_world.translation = (0.375 * side, -1.08, -0.03)


# --- Its movements ---
def act(name, frames, pose):
    action = bpy.data.actions.new(name)
    rig.animation_data_create().action = action
    for frame in range(0, frames + 1, 6):
        held = pose(frame / frames)
        for bone in rig.pose.bones:
            bone.rotation_mode = 'XYZ'
            bone.rotation_euler = [math.radians(a) for a in held.get(bone.name, (0, 0, 0))]
            bone.location = held.get(bone.name + '_at', (0, 0, 0))
            bone.keyframe_insert('rotation_euler', frame=frame)
            bone.keyframe_insert('location', frame=frame)
    track = rig.animation_data.nla_tracks.new()
    track.name = name
    track.strips.new(name, 0, action)
    rig.animation_data.action = None


# A wave that runs from the head to the tail, and grows on its way.
def swim(t, much=1.0):
    def wave(late, size):
        return math.sin((t - late) * math.tau) * size * much
    return {'chest': (wave(0, 4), 0, 0), 'chest_at': (0, 0, wave(0.25, 0.05)), 'head': (wave(0.1, 5), 0, 0), 'waist': (wave(0.12, 11), 0, 0),
            'stem': (wave(0.24, 17), 0, 0), 'tail': (wave(0.38, 26), 0, 0),
            'fin_left': (wave(0.1, 16), 0, 0), 'fin_right': (wave(0.1, 16), 0, 0)}


def dive(t):
    out = swim((t * 3) % 1, 0.7)
    x, y, z = out['chest']
    out['chest'] = (x + math.sin(t * math.tau) * 38, y, z)
    out['chest_at'] = (0, 0, math.cos(t * math.tau) * 0.35 - 0.35)
    return out


def roll(t):
    out = swim((t * 2) % 1, 0.6)
    k = t * t * (3 - 2 * t)
    out['chest'] = (out['chest'][0], k * 360, 0)
    return out


act('Swim', 72, swim)
act('Dive', 144, dive)
act('Roll', 96, roll)
bpy.ops.export_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'whale.glb'), export_format='GLB')
