import bpy
bpy.ops.wm.open_mainfile(filepath='/home/user/scan/einar/einar_release_v1.blend',use_scripts=False,load_ui=False)
def show(m):
    for n in m.node_tree.nodes:
        if n.type in('BSDF_PRINCIPLED','OUTPUT_MATERIAL','MIX_SHADER','BSDF_HAIR_PRINCIPLED','BSDF_HAIR','BSDF_GLASS','BSDF_REFRACTION','BSDF_TRANSPARENT','EMISSION','BSDF_DIFFUSE','BSDF_GLOSSY','ADD_SHADER','SUBSURFACE_SCATTERING','BSDF_TRANSLUCENT') or (n.type=='GROUP' and any(s.type=='SHADER' for s in n.outputs)):
            print('@ ',m.name,n.type,n.name,'mute' if n.mute else '',[(s.name,(s.links[0].from_node.name+'.'+s.links[0].from_socket.name) if s.links else (tuple(round(x,3) for x in s.default_value) if hasattr(s.default_value,'__len__') else round(s.default_value,3)) if hasattr(s,'default_value') and not isinstance(s.default_value,(str,type(None))) else '') for s in n.inputs if s.enabled])
dg=bpy.context.evaluated_depsgraph_get()
for n in ['GEO-einar_head','GEO-eye.L','GEO-eye.cornea.L','GEO-eye.meniscus.L','GEO-eye.plica_semilunaris.L','GEO-einar_hat','GEO-einar_sweater','GEO-einar_jacket_collar1','GEO-einar_jacket_main','GEO-einar_beard','GEO-einar_beard.messy','GEO-einar_mustache','GEO-einar_eyebrows','GEO-einar_eyelashes','GEO-einar_hair','GEO-einar_hair.messy','GEO-einar_hair_nose','GEO-einar_hair_peach_fuzz.proxy','GEO-einar_eyebrows.proxy','GEO-einar_hair.proxy']:
    o=bpy.data.objects[n];e=o.evaluated_get(dg)
    print('@O',n,[m.name for m in o.data.materials],end=' ')
    if o.type=='MESH':
        me=e.to_mesh(); print('evalverts',len(me.vertices),len(me.polygons),[round(x,3) for x in (min(v.co.z for v in me.vertices),max(v.co.z for v in me.vertices))] if len(me.vertices) else '')
    else:
        c=e.data; print('curves',len(c.curves),'pts',len(c.points),[a.name for a in c.attributes],'hidden',[m.show_render for m in o.modifiers])
done=set()
for n in ['GEO-einar_head','GEO-eye.L','GEO-eye.cornea.L','GEO-eye.meniscus.L','GEO-einar_hat','GEO-einar_beard','GEO-einar_eyebrows','GEO-einar_eyelashes','GEO-einar_hair']:
    for m in bpy.data.objects[n].data.materials:
        if m.name not in done: done.add(m.name); show(m)
c=bpy.data.objects['CAM-Camera.1-Face'];print('@CAM',[list(r) for r in c.matrix_world],c.data.lens,c.data.sensor_width,c.data.dof.use_dof,c.data.dof.aperture_fstop)
for o in bpy.data.objects:
    if o.type=='LIGHT' and o.users_scene and 'area' not in o.name: print('@L',o.name,[[round(x,3) for x in r] for r in o.matrix_world],o.data.energy,o.data.color[:],o.data.shape,o.data.size,o.data.size_y,o.visible_get(),o.light_linking.receiver_collection)
v=bpy.context.scene.view_settings;print('@V',v.view_transform,v.look,v.exposure,v.gamma)
w=bpy.context.scene.world
for n in w.node_tree.nodes: print('@W',n.type,[(s.name,getattr(s,'default_value','') if not hasattr(getattr(s,'default_value',''),'__len__') else tuple(s.default_value) if not isinstance(s.default_value,str) else s.default_value) for s in n.inputs][:3])
