import sys;sys.path.insert(0,'/home/user/scan')
from common import *
load();s=setup()
h=frozen('GEO-einar_head');bpy.data.objects['GEO-einar_head'].hide_render=True
for x in bpy.data.objects:
    if 'blood' in x.name or x.type=='LIGHT':x.hide_render=True
w=bpy.data.worlds.new('W');s.world=w;w.use_nodes=True;nt=w.node_tree;nt.nodes.clear()
tc=nt.nodes.new('ShaderNodeTexCoord');a=nt.nodes.new('ShaderNodeVectorMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=(.5,.5,.5);a.inputs[2].default_value=(.5,.5,.5)
bg=nt.nodes.new('ShaderNodeBackground');ou=nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(tc.outputs['Generated'],a.inputs[0]);nt.links.new(bg.outputs[0],ou.inputs[0])
m=bpy.data.materials.new('white');m.use_nodes=True;m.node_tree.nodes.clear()
d=m.node_tree.nodes.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(1,1,1,1);o=m.node_tree.nodes.new('ShaderNodeOutputMaterial');m.node_tree.links.new(d.outputs[0],o.inputs[0])
for i in range(len(h.data.materials)):h.data.materials[i]=m
s.render.bake.use_pass_indirect=False;s.render.bake.use_pass_color=False;s.render.bake.use_pass_direct=True
s.cycles.max_bounces=0;s.cycles.transparent_max_bounces=2
S=1024
a1=bake(h,'DIFFUSE',S,samples=48);print('@w',a1.mean())
nt.links.new(a.outputs[0],bg.inputs[0])
a2=bake(h,'DIFFUSE',S,samples=48);print('@b',a2.reshape(-1,3).mean(0))
np.savez('/home/user/scan/out/bent.npz',ao=a1.astype(np.float16),b=a2.astype(np.float16))
