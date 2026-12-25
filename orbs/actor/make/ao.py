import sys;sys.path.insert(0,'/home/user/scan')
from common import *
load();s=setup()
h=frozen('GEO-einar_head');bpy.data.objects['GEO-einar_head'].hide_render=True
for x in bpy.data.objects:
    if 'blood' in x.name:x.hide_render=True
s.world.light_settings.distance=0.12 if hasattr(s.world.light_settings,'distance') else 1
a=bake(h,'AO',1024,samples=48);np.save('/home/user/scan/out/head_ao.npy',a.astype(np.float16));print('@ao',a.mean())
