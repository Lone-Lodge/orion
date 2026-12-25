import bpy,sys,numpy as np
def load():
    bpy.ops.wm.open_mainfile(filepath='/home/user/scan/einar/einar_release_v1.blend',use_scripts=False,load_ui=False)
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type=='SUBSURF':
                o.driver_remove('modifiers["%s"].levels'%m.name); m.levels=m.render_levels
            if m.show_render!=m.show_viewport:
                try: m.show_viewport=m.show_render
                except Exception: pass
    bpy.context.scene.render.use_simplify=False
    bpy.context.view_layer.update()
def setup(samples=4):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=samples
    s.cycles.use_denoising=False;s.render.use_compositing=False;s.render.use_sequencer=False
    s.render.bake.margin=8;return s
def frozen(name):
    o=bpy.data.objects[name];dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg)
    me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg)
    n=bpy.data.objects.new('F_'+name,me);n.matrix_world=o.matrix_world.copy()
    for k in o.keys():
        try:
            if isinstance(o[k],(int,float)): n[k]=o[k]
        except Exception: pass
    bpy.context.scene.collection.objects.link(n)
    for m in range(len(me.materials)): me.materials[m]=o.data.materials[m] if m<len(o.data.materials) else me.materials[m]
    return n
def src(sock): return sock.links[0].from_socket if sock.links else sock.default_value
def emit(mat,node,sockname,raw=True):
    nt=mat.node_tree;p=nt.nodes[node];v=src(p.inputs[sockname])
    out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output][0]
    em=nt.nodes.get('XEMIT') or nt.nodes.new('ShaderNodeEmission');em.name='XEMIT'
    for l in list(em.inputs['Color'].links): nt.links.remove(l)
    if isinstance(v,bpy.types.NodeSocket): nt.links.new(v,em.inputs['Color'])
    else:
        c=tuple(v) if hasattr(v,'__len__') else (v,v,v,1);em.inputs['Color'].default_value=c
    nt.links.new(em.outputs[0],out.inputs['Surface'])
def bake(o,kind,size,uv=None,samples=1):
    s=bpy.context.scene;s.cycles.samples=samples
    im=bpy.data.images.new('B',size,size,alpha=False,float_buffer=True);im.colorspace_settings.name='Non-Color'
    for m in o.data.materials:
        nt=m.node_tree;t=nt.nodes.get('XBAKE') or nt.nodes.new('ShaderNodeTexImage');t.name='XBAKE';t.image=im
        for n in nt.nodes:n.select=False
        t.select=True;nt.nodes.active=t
    if uv: o.data.uv_layers.active=o.data.uv_layers[uv];o.data.uv_layers[uv].active_render=True
    for x in bpy.context.view_layer.objects: x.select_set(False)
    o.hide_render=False;o.select_set(True);bpy.context.view_layer.objects.active=o
    kw={'normal_space':'OBJECT'} if kind=='NORMAL' else {}
    bpy.ops.object.bake(type=kind,use_clear=True,**kw)
    a=np.empty(size*size*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im)
    return a.reshape(size,size,4)[::-1,:,:3]
