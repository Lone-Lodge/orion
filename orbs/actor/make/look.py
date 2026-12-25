import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[1],use_scripts=False,load_ui=False)
for o in bpy.data.objects:
    if o.type in('MESH','CURVES','CURVE','ARMATURE','CAMERA','LIGHT'):
        d=o.data
        print(o.type,o.name,len(d.vertices) if o.type=='MESH' else '',[m.type for m in o.modifiers],o.hide_render, len(d.shape_keys.key_blocks) if o.type=='MESH' and d.shape_keys else '',o.parent.name if o.parent else '')
for i in bpy.data.images: print('IMG',i.name,tuple(i.size),i.filepath)
