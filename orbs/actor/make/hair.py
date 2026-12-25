import sys;sys.path.insert(0,'/home/user/scan')
from common import *
load()
dg=bpy.context.evaluated_depsgraph_get()
out={}
for n in ['beard','beard.messy','mustache','mustache.messy','eyebrows','eyelashes','hair','hair.messy','hair_ears','hair_nose']:
    o=bpy.data.objects['GEO-einar_'+n];e=o.evaluated_get(dg);c=e.data
    M=np.array(o.matrix_world)
    N=len(c.points);p=np.empty(N*3,np.float32);c.attributes['position'].data.foreach_get('vector',p);p=p.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    r=np.empty(N,np.float32);c.attributes['radius'].data.foreach_get('value',r)
    uv=np.zeros(len(c.curves)*2,np.float32)
    if 'surface_uv_coordinate' in c.attributes: c.attributes['surface_uv_coordinate'].data.foreach_get('vector',uv)
    k=np.array([x.points_length for x in c.curves],np.int32)
    out[n+'/p']=p;out[n+'/r']=r;out[n+'/uv']=uv.reshape(-1,2);out[n+'/k']=k
    print('@',n,len(k),N,k.min(),k.max(),p.min(0),p.max(0),'r',r.min(),r.mean(),r.max(),o.scale[:],uv.max())
np.savez('/home/user/scan/out/hair.npz',**out)
print('@hinfo',bpy.context.scene.cycles_curves.shape if hasattr(bpy.context.scene,'cycles_curves') else '', bpy.context.scene.render.hair_type)
