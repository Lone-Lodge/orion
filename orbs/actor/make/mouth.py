# Teeth, gums and tongue into the pictures of the skin, where the skin itself has nothing.
import sys;sys.path.insert(0,'/home/user/scan')
from common import *
load();s=setup(1);S=2048
import json
for nm,f in (('GEO-einar_teeth_upper','teethU'),('GEO-einar_teeth_lower','teethL'),('GEO-einar_tongue','tongue')):
    o=frozen(nm)
    for x in bpy.data.objects:
        if x!=o:x.hide_render=True
    uv=o.data.uv_layers.get('UVMap').name if o.data.uv_layers.get('UVMap') else o.data.uv_layers[0].name
    s.render.bake.margin=0
    n=bake(o,'NORMAL',S,uv);cov=np.abs(n).max(2)>0;np.save('out/%s_n.npy'%f,n.astype(np.float16))
    for k,p in(('c','Base Color'),('r','Roughness')):
        for m in o.data.materials: emit(m,[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0].name,p)
        a=bake(o,'EMIT',S,uv);np.save('out/%s_%s.npy'%(f,k),a.astype(np.float16));print('@',f,k,a[cov].mean(0),uv,[l.name for l in o.data.uv_layers],cov.mean(),flush=True)
