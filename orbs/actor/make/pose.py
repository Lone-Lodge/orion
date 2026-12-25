import sys;sys.path.insert(0,'/home/user/scan')
from common import *
load()
a=bpy.data.objects['RIG-einar'];h=bpy.data.objects['GEO-einar_head']
def ev():
    dg=bpy.context.evaluated_depsgraph_get();me=h.evaluated_get(dg).to_mesh();v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);return v.reshape(-1,3)
print('@',a.data.pose_position,a.animation_data.action if a.animation_data else None,bpy.context.scene.frame_current)
A=ev();a.data.pose_position='REST';bpy.context.view_layer.update();B=ev();d=np.linalg.norm(A-B,axis=1);print('@',len(A),d.max(),d.mean(),A.min(0),A.max(0),B.min(0),B.max(0))
print('@head',[ (b.name,[round(x,3) for x in b.head_local],[round(x,3) for x in b.tail_local]) for b in a.data.bones if b.use_deform and any(k in b.name.lower() for k in('head','neck','jaw','eye'))][:40])
