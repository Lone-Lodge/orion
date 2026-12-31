"""Makes scans ready for carrion.py, in Blender: `ready(folder, out)` writes the left half of the feathered buzzard, every bone of the skeleton
by its name, and the skull, each welded, coarser and with a sheet of its own. `open_to_sky` says how open every point of a figure's sheet is."""
import os, pickle, sys
import numpy as np

# How many triangles each kind of bone keeps.
KEEPS = {"cervical": 420, "thoracic": 260, "lumbar": 220, "sacrum": 400, "L_rib": 170, "R_rib": 170, "L_frontRib": 130, "R_frontRib": 130, "sternum": 700, "Furculum": 200, "L_corucoid": 160, "R_corucoid": 160,
         "L_scapulaWing": 150, "R_scapulaWing": 150, "L_humerusWing": 420, "L_radiusWing": 300, "L_ulnaWing": 420, "L_metacarpus": 420, "L_phalangesWing": 160, "L_radius_": 260, "L_ulna_": 340, "L_wrist": 520,
         "L_finger": 130, "L.finger": 130, "L_talon": 170}

swap = lambda x: np.stack([x[:, 0], x[:, 2], -x[:, 1]], 1)


def opened(path):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.name.startswith("Icosphere")]


def welded(those):
    """All of them as one, where it stands, with each corner once."""
    import bpy
    bpy.ops.object.select_all(action="DESELECT")
    for o in those: o.select_set(True)
    bpy.context.view_layer.objects.active = those[0]
    if len(those) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM"); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=max(o.dimensions) * 1e-6); bpy.ops.object.mode_set(mode="OBJECT")
    return o


def corners(o):
    v, n = np.empty(len(o.data.vertices) * 3), np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); o.data.vertices.foreach_get("normal", n)
    return swap(v.reshape(-1, 3)), swap(n.reshape(-1, 3))


def colours(o):
    """The colour of each corner, out of the pictures its maker laid on it."""
    many = len(o.data.vertices); c, n = np.zeros((many, 3)), np.zeros(many); at = np.empty(len(o.data.loops), "i4"); o.data.loops.foreach_get("vertex_index", at); uv = np.empty(len(at) * 2, "f4"); o.data.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2) % 1
    first, long, what = (np.empty(len(o.data.polygons), "i4") for _ in range(3)); o.data.polygons.foreach_get("loop_start", first); o.data.polygons.foreach_get("loop_total", long); o.data.polygons.foreach_get("material_index", what); of = np.empty(len(at), "i4"); of[np.repeat(first, long) + np.arange(long.sum()) - np.repeat(np.cumsum(long) - long, long)] = np.repeat(what, long)
    for i, slot in enumerate(o.material_slots):
        im = next(x for x in slot.material.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].links[0].from_node.image; w, h = im.size; p = np.empty(w * h * 4, "f4"); im.pixels.foreach_get(p); p = p.reshape(h, w, 4); k = of == i
        np.add.at(c, at[k], p[np.minimum((uv[k, 1] * h).astype(int), h - 1), np.minimum((uv[k, 0] * w).astype(int), w - 1), :3]); np.add.at(n, at[k], 1)
    return c / np.maximum(n, 1)[:, None]


def bone(those, many, real=False):
    """`real`: with the colours it was found with."""
    import bpy
    o = welded(those); fc = colours(o) if real else None
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); fv, fn = corners(o)
    def now(kind, **how):
        m = o.modifiers.new(kind, kind)
        for k, x in how.items(): setattr(m, k, x)
        bpy.ops.object.modifier_apply(modifier=m.name)
    if len(o.data.polygons) > many: now("DECIMATE", ratio=many / len(o.data.polygons))
    now("TRIANGULATE")
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.uv_layers.new(name="a")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=1.2, island_margin=.02); bpy.ops.object.mode_set(mode="OBJECT")
    v, n = corners(o); t = np.empty(len(o.data.polygons) * 3, "i4"); o.data.polygons.foreach_get("vertices", t); uv = np.empty(len(o.data.loops) * 2, "f4"); o.data.uv_layers[0].data.foreach_get("uv", uv)
    return dict(v=v, n=n, t=t.reshape(-1, 3), uv=uv.reshape(-1, 3, 2), fv=fv, fn=fn, fc=fc)


def half(path, out, many=34000):
    """The better half of the scan, with the middle of the body at 0, and the corners and facings of all of the fine one."""
    import bpy, bmesh, mathutils
    o = welded(opened(path)); m = mathutils.Matrix.Rotation(.02, 4, "Z").inverted() @ mathutils.Matrix.Translation((-.067, 0, -.34)); o.data.transform(m); fine = corners(o)
    o.modifiers.new("d", "DECIMATE").ratio = min(1, many / len(o.data.polygons)); bpy.ops.object.modifier_apply(modifier="d")
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True, dist=1e-5)
    for v in bm.verts:
        if abs(v.co.x) < 2e-4: v.co.x = 0
    bm.to_mesh(o.data); bm.free(); bpy.ops.export_scene.gltf(filepath=out, use_selection=True)
    return fine


def ready(folder, out):
    fine = half(f"{folder}/buzzard.glb", f"{out}/half.glb")
    from found import Found
    f = Found(f"{out}/half.glb", 1.); skin = dict(v=f.v / f.size + f.off, t=f.t, uv=f.uv, n=f.n, m=f.m, sheets=f.sheets, names=f.names)
    bones = {}
    for o in opened(f"{folder}/skeleton.glb"):
        k = next((k for k in KEEPS if o.name.startswith(k)), None)
        if k: bones[o.name.replace("_skeleton_0", "").replace("_Material.001_0", "_horn")] = bone([o], KEEPS[k])
    bones["SKULL"] = bone(opened(f"{folder}/skull.glb"), 9000)
    pickle.dump((skin, fine, bones), open(f"{out}/ready.pkl", "wb"))


def giant(folder, out):
    """Each bone of the giant deer by itself, and the skull of a deer with its antlers."""
    import bpy
    welded(opened(f"{folder}/giantdeer.glb")); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.separate(type="LOOSE"); bpy.ops.object.mode_set(mode="OBJECT")
    bones = [bone([o], max(260, min(len(o.data.polygons) // 14, 1100))) for o in [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.name.startswith("Icosphere") and len(o.data.polygons) > 500]]
    pickle.dump((bones, bone(opened(f"{folder}/deerskull.glb"), 16000, True)), open(f"{out}/giant.pkl", "wb"))


def open_to_sky(path, out, wide=1024):
    import bpy
    o = opened(path)[0]; sc = bpy.context.scene; im = bpy.data.images.new("open", wide, wide, float_buffer=True); nt = o.data.materials[0].node_tree
    for x in [x for x in nt.nodes if x.type == "NORMAL_MAP"]: nt.nodes.remove(x)
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = im; nt.nodes.active = n
    for l in o.data.uv_layers[0].data: l.uv[0] -= 3
    sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.world = bpy.data.worlds.new("w"); sc.world.light_settings.distance = .16
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.bake(type="AO", margin=6)
    x = np.empty(wide * wide * 4, "f4"); im.pixels.foreach_get(x); np.save(out, x.reshape(wide, wide, 4)[::-1, :, 0])


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    {"ready": ready, "giant": giant, "open": open_to_sky}[sys.argv[1]](*sys.argv[2:4])
