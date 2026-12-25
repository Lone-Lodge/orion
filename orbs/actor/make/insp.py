import bpy
bpy.ops.wm.open_mainfile(filepath='/home/user/scan/einar/einar_release_v1.blend',use_scripts=False,load_ui=False)
h=bpy.data.objects['GEO-einar_head']
print('@HEAD',[(m.type,m.name,getattr(m,'levels',''),getattr(m,'render_levels',''),m.show_render) for m in h.modifiers])
print('@KEYS',[(k.name,round(k.value,2)) for k in h.data.shape_keys.key_blocks] if h.data.shape_keys else None)
print('@MATS',[m.name for m in h.data.materials], [u.name for u in h.data.uv_layers], [ (a.name,a.domain,a.data_type) for a in h.data.attributes][:40])
print('@PROPS',[(k,h[k]) for k in h.keys() if not hasattr(h[k],'keys')])
for i in bpy.data.images: print('@IMG',i.name,tuple(i.size),i.source,i.filepath,i.colorspace_settings.name)
def walk(t,d=0,seen=set()):
    for n in t.nodes:
        x=getattr(n,'node_tree',None); im=getattr(n,'image',None)
        print('@N','  '*d,n.type,n.name,n.label,('G:'+x.name) if x else '',im.name if im else '', getattr(n,'attribute_name',''))
        if x and x.name not in seen and d<2: seen.add(x.name); walk(x,d+1,seen)
for m in h.data.materials: 
    print('@MAT',m.name); walk(m.node_tree)
for m in h.modifiers:
    if m.type=='NODES': print('@GN',m.name,m.node_group.name,[ (k,m[k]) for k in m.keys()][:20])
arm=bpy.data.objects['RIG-einar']
print('@BONES',len(arm.data.bones),[b.name for b in arm.data.bones if b.use_deform and ('DEF' in b.name)][:200])
print('@TXT',[t.name for t in bpy.data.texts])
