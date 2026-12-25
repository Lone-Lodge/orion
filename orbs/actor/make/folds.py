# The six pictures of wrinkles, as how much higher than at rest, and what teeth and tongue look like.
import sys;sys.path.insert(0,'/home/user/scan')
from common import *
load()
def px(n):
    im=bpy.data.images[n];a=np.empty(im.size[0]*im.size[1]*im.channels,np.float32);im.pixels.foreach_get(a);return a.reshape(im.size[1],im.size[0],-1)[::-1,:,0]
b=px('disp_default')
for k in 'ABCDEF':
    a=(px('disp_facial_shapes_'+k)-b)*.008;a=a.reshape(2048,2,2048,2).mean((1,3));np.save('out/fold_%s.npy'%k,a.astype(np.float32));print('@',k,a.min(),a.max(),np.percentile(a,[1,50,99]),flush=True)
for n in('GEO-einar_teeth_upper','GEO-einar_teeth_lower','GEO-einar_tongue'):
    o=bpy.data.objects[n]
    for m in o.data.materials:
        for x in m.node_tree.nodes:
            if x.type in('TEX_IMAGE','BSDF_PRINCIPLED','GROUP','ATTRIBUTE'):print('@',n,m.name,x.type,x.name,x.image.name if x.type=='TEX_IMAGE' and x.image else '',[(s.name,s.links[0].from_node.name if s.links else (s.default_value[:] if hasattr(s.default_value,'__len__') else s.default_value)) for s in x.inputs[:3]] if x.type=='BSDF_PRINCIPLED' else '')
