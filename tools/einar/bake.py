"""Bakes the clothes, the boots, the hand and the machine arm of Einar (Blender Studio, CC-BY) to one sheet, as he stands
with his arms down. See README.md here.

<python with bpy> tools/einar/bake.py <einar_release_v1.blend> <folder to write in> [size]"""

import math
import os
import sys

import bpy
import numpy as np
import scipy.sparse as sp
import scipy.sparse.csgraph
from mathutils import Matrix

OTHERS = "satchel head eye teeth tongue hat blood fuzz stitching pipe_wrench dart lash brow nose Eye beard".split()


def turned(rig, name, degrees, axis):
    b = rig.pose.bones[name]
    bpy.context.view_layer.update()
    m = b.matrix.copy()
    at = Matrix.Translation(m.translation)
    b.matrix = at @ Matrix.Rotation(math.radians(degrees), 4, axis) @ at.inverted() @ m
    bpy.context.view_layer.update()


def stand():
    """His arms down: his own rig lays the folds of the sleeve for that."""
    rig = bpy.data.objects["RIG-einar"]
    for k in ("ik_left_upperarm", "ik_right_upperarm"):
        rig.pose.bones["Properties"][k] = 0.0
    rig.update_tag()
    turned(rig, "FK-Shoulder.R", -6, "Y")
    turned(rig, "FK-UpperArm.R", -68, "Y")
    turned(rig, "FK-Forearm.R", -4, "Y")
    turned(rig, "FK-Forearm.R", 10, "X")
    turned(rig, "FK-UpperArm.L", 66, "Y")
    turned(rig, "FK-Forearm.L", 8, "X")
    return rig


def is_his(o):
    if o.type != "MESH" or o.hide_render or not o.name.startswith("GEO-") or any(k in o.name for k in OTHERS):
        return False
    return not any(c.hide_render for c in o.users_collection)


def show(o):
    """What is only made for a finished picture, made here too."""
    for m in o.modifiers:
        for k in ("levels", "show_viewport"):
            if hasattr(m, k):
                o.driver_remove(f'modifiers["{m.name}"].{k}')
        if m.type == "SUBSURF":
            m.levels = m.render_levels
        if m.show_render:
            m.show_viewport = True


def ways_kept(all):
    """Every picture goes on by the way it went by, when another way is laid"""
    for o in all:
        uv = o.data.uv_layers
        first = uv.get("UVMap") or uv[0]
        for m in o.data.materials:
            if m and m.node_tree:
                name_ways(m.node_tree, "UVMap")
        first.name = "UVMap"


def laid(one, size):
    """All pieces on one sheet, as large on it as they are on him"""
    m = one.data
    n = len(m.loops)
    uv = np.zeros(n * 2, np.float32)
    m.uv_layers["UVMap"].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2).astype(float)
    corner = np.zeros(n, np.int32)
    m.loops.foreach_get("vertex_index", corner)
    V = np.zeros(len(m.vertices) * 3)
    m.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    m.calc_loop_triangles()
    T = np.zeros(len(m.loop_triangles) * 3, np.int32)
    m.loop_triangles.foreach_get("loops", T)
    T = T.reshape(-1, 3)
    # What hangs together both on him and on the way is a piece.
    key = np.concatenate([corner[:, None], np.round(uv * 20000).astype(np.int64)], 1)
    _, spot = np.unique(key, axis=0, return_inverse=True)
    spot = spot.ravel()
    e = np.concatenate([spot[T[:, [0, 1]]], spot[T[:, [1, 2]]]])
    k = spot.max() + 1
    piece = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(e)), e.T), shape=(k, k)), False)[1][spot]
    many = piece.max() + 1
    P, U = V[corner[T]], uv[T]
    real = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    a, b = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
    flat = abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])
    of = piece[T[:, 0]]
    large = np.sqrt(np.bincount(of, real, many) / np.maximum(np.bincount(of, flat, many), 1e-12))
    large[np.bincount(of, flat, many) < 1e-10] = 0
    # Nobody looks closely at a bolt or at the inside of a joint.
    area = np.bincount(of, real, many) / 2
    large *= np.select([area < 0.0006, area < 0.004], [0.4, 0.6], 1.0)
    uv = uv * large[piece][:, None]
    # Each turned to lie as low as it can.
    for i, at in enumerate(
        np.split(np.argsort(piece, kind="stable"), np.cumsum(np.bincount(piece, minlength=many))[:-1])
    ):
        q = uv[at] - uv[at].mean(0)
        best = None
        for w in np.linspace(0, np.pi / 2, 13)[:-1]:
            c, s = np.cos(w), np.sin(w)
            r = q @ np.array([[c, -s], [s, c]])
            box = np.ptp(r, 0)
            if best is None or box[0] * box[1] < best[0] - 1e-12:
                best = (box[0] * box[1], r)
        r = best[1]
        if np.ptp(r[:, 1]) > np.ptp(r[:, 0]):
            r = r[:, ::-1] * [1, -1]
        uv[at] = r - r.min(0)
    wide = np.zeros((many, 2))
    np.maximum.at(wide, piece, uv)
    # A strip laid by a slip far longer than he is tall is pressed together.
    long = np.maximum(wide / 1.5, 1)
    uv /= long[piece]
    wide /= long
    lo, hi = 0.0, 40.0 / np.sqrt(wide.prod(1).sum())
    for _ in range(24):
        by = (lo + hi) / 2
        spots = shelves(np.ceil(wide * by * size) + 6, size)
        lo, hi = (by, hi) if spots is not None else (lo, by)
    spots = shelves(np.ceil(wide * lo * size) + 6, size)
    uv = (uv * lo * size + spots[piece] + 3) / size
    print(
        "pieces",
        many,
        "one metre is",
        round(lo * size),
        "pixels; filled",
        (real.sum() / 2 * lo * lo).round(2),
        flush=True,
    )
    # A mesh holds no more than eight ways.
    if "Bake.Deformation" in m.uv_layers:
        m.uv_layers.remove(m.uv_layers["Bake.Deformation"])
    new = m.uv_layers.new(name="sheet", do_init=False)
    new.data.foreach_set("uv", uv.astype(np.float32).ravel())
    m.uv_layers.active = new


def shelves(boxes, size):
    """where each box lies when the lowest free place takes the tallest first, or None when there is no room"""
    order = np.lexsort((-boxes[:, 0], -boxes[:, 1]))
    out = np.zeros_like(boxes)
    # The edge of what is laid so far: from where, how far, how high.
    edge = [(0, size, 0)]
    for i in order:
        w, h = boxes[i]
        best = None
        for k, (x, _, _) in enumerate(edge):
            if x + w > size:
                break
            top = 0
            for x2, w2, y2 in edge[k:]:
                if x2 >= x + w:
                    break
                top = max(top, y2)
            if best is None or top < best[0]:
                best = (top, x)
        if best is None or best[0] + h > size:
            return None
        y, x = best
        out[i] = (x, y)
        new = []
        for x2, w2, y2 in edge:
            if x2 < x:
                new.append((x2, min(w2, x - x2), y2))
            if x2 + w2 > x + w:
                s = max(x2, x + w)
                new.append((s, x2 + w2 - s, y2))
        new.append((x, w, y + h))
        new.sort()
        edge = [new[0]]
        for q in new[1:]:
            if q[2] == edge[-1][2]:
                edge[-1] = (edge[-1][0], edge[-1][1] + q[1], q[2])
            else:
                edge.append(q)
    return out


def bone_of(o):
    """what a thing without weights of its own hangs from"""
    while o:
        if o.parent_type == "BONE" and o.parent_bone:
            return o.parent_bone
        for c in o.constraints:
            if c.type == "ARMATURE":
                return max(c.targets, key=lambda t: t.weight).subtarget
            if getattr(c, "subtarget", ""):
                return c.subtarget
        o = o.parent
    return ""


def whole(all):
    """All of them as one mesh as they are now: each remembers which it was, and what it hangs from."""
    bpy.context.scene.render.use_simplify = False
    bpy.context.view_layer.update()
    seen = bpy.context.evaluated_depsgraph_get()
    made = []
    # All places first: what is made below lets the later ones slip back to where they were drawn.
    places = [o.evaluated_get(seen).matrix_world.copy() for o in all]
    for i, o in enumerate(all):
        e = o.evaluated_get(seen)
        m = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=seen)
        m.transform(places[i])
        if places[i].determinant() < 0:
            m.flip_normals()
        new = bpy.data.objects.new(o.name + ".made", m)
        if len(o.vertex_groups):
            for g in o.vertex_groups:
                new.vertex_groups.new(name=g.name)
        else:
            g = new.vertex_groups.new(name="hangs from " + bone_of(o))
            g.add(range(len(m.vertices)), 1, "REPLACE")
        a = m.attributes.new("thing", "INT", "FACE")
        a.data.foreach_set("value", np.full(len(m.polygons), i, np.int32))
        made.append(new)
        print("thing", i, o.name, len(m.polygons), "weights" if len(o.vertex_groups) else bone_of(o))
    for o in set(bpy.data.objects) - set(made):
        bpy.data.objects.remove(o)
    for o in made:
        bpy.context.scene.collection.objects.link(o)
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    bpy.context.view_layer.update()
    bpy.ops.object.join()
    one = bpy.context.view_layer.objects.active
    one.name = "einar"
    return one


def name_ways(tree, name, seen=set()):
    """A picture that goes by the way that is active is told which that was."""
    # Every material calls its tree the same, so the name does not tell them apart.
    if tree.as_pointer() in seen:
        return
    seen.add(tree.as_pointer())
    for n in list(tree.nodes):
        if n.type == "GROUP" and n.node_tree:
            name_ways(n.node_tree, name)
        plain = (n.type == "TEX_IMAGE" and not n.inputs["Vector"].links) or n.type == "TEX_COORD"
        if n.type == "UVMAP" and not n.uv_map:
            n.uv_map = name
        elif plain:
            way = tree.nodes.new("ShaderNodeUVMap")
            way.uv_map = name
            if n.type == "TEX_IMAGE":
                tree.links.new(way.outputs[0], n.inputs["Vector"])
            else:
                for l in list(n.outputs["UV"].links):
                    tree.links.new(way.outputs[0], l.to_socket)


def trees_of(all):
    out = {}

    def add(t):
        if t.as_pointer() not in out:
            out[t.as_pointer()] = t
            for n in t.nodes:
                if n.type == "GROUP" and n.node_tree:
                    add(n.node_tree)

    for o in all:
        for m in o.data.materials:
            if m and m.node_tree:
                add(m.node_tree)
    return out.values()


def glow(all):
    """Lets every stuff shine with one of its own numbers, chosen by what is answered here."""
    ends = []
    for t in trees_of(all):
        for n in [n for n in t.nodes if n.type == "BSDF_PRINCIPLED"]:
            e = t.nodes.new("ShaderNodeEmission")
            to = [l.to_socket for l in n.outputs[0].links]
            ends.append((t, n, e, to))

    def shine(name):
        for t, n, e, to in ends:
            for l in list(e.inputs["Color"].links):
                t.links.remove(l)
            i = n.inputs[name]
            if i.links:
                t.links.new(i.links[0].from_socket, e.inputs["Color"])
            else:
                x = i.default_value
                e.inputs["Color"].default_value = tuple(x) if hasattr(x, "__len__") else (x, x, x, 1)
            for s in to:
                t.links.new(e.outputs[0], s)

    return shine


def baked(all, name, kind, size, folder, samples=1, colour=False, **how):
    im = bpy.data.images.new(name, size, size, alpha=True, float_buffer=not colour)
    im.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    for o in all:
        for m in o.data.materials:
            if not m or not m.node_tree:
                continue
            n = m.node_tree.nodes.get("baked here") or m.node_tree.nodes.new("ShaderNodeTexImage")
            n.name = "baked here"
            n.image = im
            m.node_tree.nodes.active = n
    s = bpy.context.scene
    s.cycles.samples = samples
    s.render.bake.margin = 6
    s.render.bake.margin_type = "EXTEND"
    bpy.ops.object.bake(type=kind, use_clear=False, **how)
    a = np.zeros(size * size * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(size, size, 4)
    np.save(os.path.join(folder, name + ".npy"), a.astype(np.float16))
    bpy.data.images.remove(im)
    print("baked", name, flush=True)


def main():
    blend, folder = sys.argv[1:3]
    size = int(sys.argv[3]) if len(sys.argv) > 3 else 4096
    bpy.ops.wm.open_mainfile(filepath=blend, use_scripts=False)
    stand()
    all = [o for o in bpy.data.objects if is_his(o)]
    for o in all:
        # What his rig would hide again is not worked out at all.
        for k in ("hide_viewport", "hide_render"):
            o.driver_remove(k)
        o.hide_viewport = False
        o.hide_select = False
        o.hide_set(False)
        for m in o.modifiers:
            m.show_viewport = m.type != "SUBSURF" and m.show_viewport
    all = [o for o in all if o.visible_get()]
    for o in all:
        o.data = o.data.copy()
    print(len(all), "things", len(bpy.context.selected_objects), flush=True)
    ways_kept(all)
    for o in all:
        show(o)
    all = [whole(all)]
    laid(all[0], size)
    print("one", len(all[0].data.polygons), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, "laid.blend"), compress=False)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    bpy.context.view_layer.update()
    baked(all, "facing", "NORMAL", size, folder, samples=4, normal_space="OBJECT")
    baked(all, "open", "AO", size // 2, folder, samples=24)
    shine = glow(all)
    for name, of, colour in (
        ("colour", "Base Color", False),
        ("rough", "Roughness", False),
        ("metal", "Metallic", False),
    ):
        shine(of)
        baked(all, name, "EMIT", size, folder, samples=4, colour=colour)


main()
