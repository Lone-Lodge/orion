import sys;sys.path.insert(0,'/home/user/scan')
from common import *
import mathutils
load();s=setup()
for q in ('hat','sweater','collar1','collar2','jacket_main'):
    for m in bpy.data.objects['GEO-einar_'+('jacket_'+q if q.startswith('collar') else q)].modifiers:
        if m.type=='SUBSURF':m.levels=min(m.levels,2 if q!='jacket_main' else 1)
def geo(o,uvn,f):
    R=np.array(o.matrix_world);me=o.data
    v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)@R[:3,:3].T+R[:3,3]
    me.calc_loop_triangles()
    tr=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',tr)
    lv=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',lv)
    uv=np.zeros(len(me.loops)*2,np.float32)
    if uvn: me.uv_layers[uvn].data.foreach_get('uv',uv)
    nn=np.empty(len(me.loops)*3,np.float32);me.corner_normals.foreach_get('vector',nn)
    nm=nn.reshape(-1,3)@np.linalg.inv(R[:3,:3]);nm/=np.linalg.norm(nm,axis=1,keepdims=True)
    np.savez('/home/user/scan/out/%s.npz'%f,v=v,tri=tr,lv=lv,uv=uv.reshape(-1,2),n=nm,R=R)
def princ(m):
    return [n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0].name
todo=sys.argv[1].split(',')
for name,f,S in (('GEO-einar_hat','hat',1024),('GEO-einar_sweater','sweater',1024),('GEO-einar_jacket_collar1','collar1',1024),('GEO-einar_jacket_collar2','collar2',1024),('GEO-einar_jacket_main','jacket',1024)):
    if f not in todo: continue
    o=frozen(name)
    for x in bpy.data.objects:
        if x!=o:x.hide_render=True
    print('@',f,len(o.data.vertices),[m.name for m in o.data.materials])
    me=o.data;a=np.empty(len(me.loops)*2,np.float32);me.uv_layers['UVMap'].data.foreach_get('uv',a);a=a.reshape(-1,2)
    lo=a.min(0);hi=a.max(0);a=.01+.98*(a-lo)/(hi-lo);b=me.uv_layers.new(name='B');b=me.uv_layers['B'];b.data.foreach_set('uv',a.ravel())
    for x in bpy.context.view_layer.objects:x.select_set(False)
    o.select_set(True);bpy.context.view_layer.objects.active=o;me.uv_layers.active=me.uv_layers['B']
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=0.004,rotate=True);bpy.ops.object.mode_set(mode='OBJECT')
    me.uv_layers['UVMap'].active_render=True;me.uv_layers.active=me.uv_layers['B'];print('@bb',lo,hi)
    geo(o,'B',f)
    n=bake(o,'NORMAL',S);np.save('/home/user/scan/out/%s_n.npy'%f,n.astype(np.float16))
    for m in o.data.materials: emit(m,princ(m),'Base Color')
    a=bake(o,'EMIT',S);np.save('/home/user/scan/out/%s_c.npy'%f,a.astype(np.float16));print('@',f,a.mean())
if 'eyes' in todo:
    for name,f in (('GEO-eye.cornea.L','corneaL'),('GEO-eye.cornea.R','corneaR'),('GEO-eye.meniscus.L','meniscusL'),('GEO-eye.meniscus.R','meniscusR'),('GEO-eye.plica_semilunaris.L','plicaL'),('GEO-eye.plica_semilunaris.R','plicaR'),('GEO-einar_teeth_upper','teethU'),('GEO-einar_teeth_lower','teethL'),('GEO-einar_tongue','tongue')):
        o=frozen(name);geo(o,o.data.uv_layers[0].name if o.data.uv_layers else None,f);print('@',f,len(o.data.vertices),[m.name for m in o.data.materials])
    for side in 'LR':
        o=frozen('GEO-eye.'+side);geo(o,'UVMap','eye'+side)
        for x in bpy.data.objects:
            if x!=o:x.hide_render=True
        o.hide_render=False
        for m in o.data.materials: emit(m,princ(m),'Base Color')
        M=o.matrix_world;print('@eye',side,[list(r) for r in M],o.dimensions[:])
        v=np.load('/home/user/scan/out/eye%s.npz'%side)['v'];print('@',v.min(0),v.max(0))
        cd=bpy.data.cameras.new('c');cd.type='ORTHO';cam=bpy.data.objects.new('c',cd);s.collection.objects.link(cam)
        mid=M.translation;ax=(M.to_3x3()@mathutils.Vector((0,-1,0))).normalized()
        cam.location=mid+ax*0.1;cam.rotation_euler=ax.to_track_quat('Z','Y').to_euler();cd.ortho_scale=0.026;cd.clip_start=0.001
        s.camera=cam;s.render.resolution_x=s.render.resolution_y=512;s.render.resolution_percentage=100;s.cycles.samples=32;s.render.film_transparent=True
        s.view_settings.view_transform='Standard';s.view_settings.look='None';s.render.image_settings.file_format='PNG'
        s.render.filepath='/home/user/scan/out/eye%s.png'%side;bpy.ops.render.render(write_still=True);o.hide_render=True
