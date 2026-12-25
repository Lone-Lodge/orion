import sys;sys.path.insert(0,'/home/user/scan')
from common import *
# AO and mean open way at the corners of eyes and clothes
load();s=setup()
names={'GEO-eye.cornea.L':'corneaL','GEO-eye.cornea.R':'corneaR','GEO-einar_hat':'hat','GEO-einar_sweater':'sweater','GEO-einar_jacket_collar1':'collar1','GEO-einar_jacket_collar2':'collar2','GEO-einar_jacket_main':'jacket','GEO-eye.plica_semilunaris.L':'plicaL','GEO-eye.plica_semilunaris.R':'plicaR'}
F={n:frozen(n) for n in names}
for x in bpy.data.objects:
    if 'blood' in x.name or x.type=='LIGHT' or 'eye' in x.name and not x.name.startswith('F_') and 'brow' not in x.name and 'lash' not in x.name: x.hide_render=True
for n in names:bpy.data.objects[n].hide_render=True
for n in names:
    if 'cornea' in n: F[n].hide_render=True
w=bpy.data.worlds.new('W');s.world=w;w.use_nodes=True;nt=w.node_tree;nt.nodes.clear()
tc=nt.nodes.new('ShaderNodeTexCoord');a=nt.nodes.new('ShaderNodeVectorMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=(.5,.5,.5);a.inputs[2].default_value=(.5,.5,.5)
bg=nt.nodes.new('ShaderNodeBackground');ou=nt.nodes.new('ShaderNodeOutputWorld');nt.links.new(tc.outputs['Generated'],a.inputs[0]);nt.links.new(bg.outputs[0],ou.inputs[0])
m=bpy.data.materials.new('white');m.use_nodes=True;m.node_tree.nodes.clear()
d=m.node_tree.nodes.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(1,1,1,1);o=m.node_tree.nodes.new('ShaderNodeOutputMaterial');m.node_tree.links.new(d.outputs[0],o.inputs[0])
b=s.render.bake;b.use_pass_indirect=False;b.use_pass_color=False;b.use_pass_direct=True;b.target='VERTEX_COLORS'
s.cycles.max_bounces=0;s.cycles.samples=32
def one(o):
    if 'X' in o.data.color_attributes:o.data.color_attributes.remove(o.data.color_attributes['X'])
    c=o.data.color_attributes.new('X','FLOAT_COLOR','POINT');o.data.color_attributes.active_color=c
    for x in bpy.context.view_layer.objects:x.select_set(False)
    h=o.hide_render;o.hide_render=False;o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.bake(type='DIFFUSE',target='VERTEX_COLORS');o.hide_render=h
    r=np.empty(len(o.data.vertices)*4,np.float32);o.data.color_attributes['X'].data.foreach_get('color',r);return r.reshape(-1,4)[:,:3]
out={}
for n,f in list(names.items())[:2]:
    o=F[n];keep=[x for x in o.data.materials]
    for i in range(len(o.data.materials)):o.data.materials[i]=m
    for l in list(bg.inputs[0].links):nt.links.remove(l)
    bg.inputs[0].default_value=(1,1,1,1);A=one(o);nt.links.new(a.outputs[0],bg.inputs[0]);B=one(o)
    for i,k in enumerate(keep):o.data.materials[i]=k
    out[f+'/a']=A[:,0];out[f+'/b']=B;print('@',f,A.mean(),B.mean(0))
np.savez('/home/user/scan/out/vshel.npz',**out)
