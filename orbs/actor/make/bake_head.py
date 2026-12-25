import sys;sys.path.insert(0,'/home/user/scan')
from common import *
import time
S=int(sys.argv[1]);t=time.time()
load();setup()
h=frozen('GEO-einar_head');print('@verts',len(h.data.vertices),len(h.data.polygons),[a.name for a in h.data.attributes][:30],time.time()-t)
allobj=[o for o in bpy.data.objects if o!=h and o.type in('MESH','CURVES','CURVE')]
was={o.name:o.hide_render for o in allobj}
for o in allobj:o.hide_render=True
m=h.data.materials[0];P='Principled BSDF.001'
n=bake(h,'NORMAL',S);np.save('/home/user/scan/out/head_n.npy',n.astype(np.float16));print('@n',time.time()-t)
out=[x for x in m.node_tree.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output][0]
for k,nm in (('Base Color','c'),('Roughness','r'),('Specular IOR Level','s'),('Coat Weight','coat'),('Coat Roughness','cr'),('Sheen Weight','sh')):
    emit(m,P,k);a=bake(h,'EMIT',S if nm=='c' else S//2);np.save('/home/user/scan/out/head_%s.npy'%nm,a.astype(np.float16));print('@',nm,a.reshape(-1,3).mean(0),a.max(),time.time()-t)
R=np.array(h.matrix_world)
me=h.data
v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)@R[:3,:3].T+R[:3,3]
me.calc_loop_triangles()
tr=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',tr)
lv=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',lv)
uv=np.empty(len(me.loops)*2,np.float32);me.uv_layers['UVMap'].data.foreach_get('uv',uv)
nn=np.empty(len(me.loops)*3,np.float32);me.corner_normals.foreach_get('vector',nn)
np.savez('/home/user/scan/out/head.npz',v=v,tri=tr,lv=lv,uv=uv.reshape(-1,2),n=nn.reshape(-1,3)@R[:3,:3].T,R=R)
print('@done',time.time()-t)
