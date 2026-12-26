# What each muscle does to his skin, teeth and tongue, and how deep it draws the wrinkles.
import sys,time;sys.path.insert(0,'.')
from poses import *
load()
h=bpy.data.objects['GEO-einar_head'];h.modifiers['RIG-Subdivision'].levels=1
D=h.modifiers['RIG-Displacement'];h.driver_remove('modifiers["RIG-Displacement"].show_viewport');D.show_viewport=True
for o in bpy.data.objects:
    if any(k in o.name for k in('beard','mustache','eyebrow','eyelash','hair','jacket','sweater','hat','blood','glove','trouser','boot')) and o.type!='ARMATURE':o.hide_viewport=True
names={'head':'GEO-einar_head','teethU':'GEO-einar_teeth_upper','teethL':'GEO-einar_teeth_lower','tongue':'GEO-einar_tongue','corneaL':'GEO-eye.cornea.L','corneaR':'GEO-eye.cornea.R'}
def grab(full=False):
    dg=bpy.context.evaluated_depsgraph_get();r={}
    for k,n in names.items():
        e=bpy.data.objects[n].evaluated_get(dg);m=e.data;M=np.array(e.matrix_world);N=len(m.vertices)
        v=np.empty(N*3,np.float32);m.vertices.foreach_get('co',v);r[k]=(v.reshape(-1,3)@M[:3,:3].T+M[:3,3]).astype(np.float32)
        if k=='head':
            for a in('shape_influence.ABC','shape_influence.DEF'):
                q=m.attributes[a];x=np.empty(len(q.data)*3,np.float32);q.data.foreach_get('vector',x);r[a]=(q.domain,x.reshape(-1,3))
        if full:
            m.calc_loop_triangles();t=np.empty(len(m.loop_triangles)*3,np.int32);m.loop_triangles.foreach_get('loops',t)
            lv=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',lv);uv=np.empty(len(m.loops)*2,np.float32);(m.uv_layers.get('UVMap') or m.uv_layers[0]).uv.foreach_get('vector',uv)
            nn=np.empty(len(m.loops)*3,np.float32);m.corner_normals.foreach_get('vector',nn)
            r[k+'/tri']=t;r[k+'/lv']=lv;r[k+'/uv']=uv.reshape(-1,2);r[k+'/n']=nn.reshape(-1,3)@M[:3,:3].T
    return r
pose({});R=grab(True);out={}
for k,v in R.items():out['rest/'+k]=v[1] if k.startswith('shape') else v
print('@rest',{k:v.shape for k,v in out.items()},R['shape_influence.ABC'][0],flush=True)
L=list(SH)
def smooth():
    # The same skin without the folds in it: how it leans is told from that, and the folds from pictures.
    D.show_viewport=False;e=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.data;v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);M=np.array(e.matrix_world)
    D.show_viewport=True;return (v.reshape(-1,3)@M[:3,:3].T+M[:3,3]).astype(np.float32)
S0=smooth();out['rest/smooth']=S0
def add(tag,w):
    t=time.time();pose(w);out[tag+'/smooth']=smooth()-S0;bpy.context.view_layer.update();g=grab()
    for k in names:out[tag+'/'+k]=g[k]-R[k]
    out[tag+'/w']=np.concatenate([g[a][1]-R[a][1] for a in('shape_influence.ABC','shape_influence.DEF')],1)
    print('@',tag,[round(float(np.abs(out[tag+'/'+k]).max())*1000,2) for k in names],np.abs(out[tag+'/w']).max(0).round(2),round(time.time()-t,2),flush=True)
if 'faces' in sys.argv:
    # The whole faces that the artists of Blender Studio made for him.
    a=bpy.data.objects['RIG-einar'];z=lambda:a.pose.bones
    BONES=[b for b in a.pose.bones if b.name.startswith(('ACT-','Lip_','Eyelid_','EyeRing','MSTR-Jaw','Nose_Sneer','Ear1'))]
    def use(n):
        ac=bpy.data.actions[n];a.animation_data_create();a.animation_data.action=ac
        if ac.slots:a.animation_data.action_slot=ac.slots[0]
        bpy.context.scene.frame_set(int(ac.frame_range[0]));bpy.context.view_layer.update()
        return {b.name:(b.location.copy(),b.rotation_euler.copy()) for b in BONES}
    old=(a.animation_data.action if a.animation_data else None);rest={b.name:(b.location.copy(),b.rotation_euler.copy()) for b in BONES}
    F0=use('Face_default');FS={k:use(v) for k,v in dict(content='Face_content',sad='Face_sad2',angry='Face_angry',shout='Face_angry2',scared='Face_scared',squeezed='Face_compressed1').items()}
    a.animation_data.action=None
    real=pose
    def pose(w):
        for b in BONES:b.location,b.rotation_euler=rest[b.name]
        if w:
            f=FS[list(w)[0]]
            for b in BONES:
                # Lids are left to blinks and looks, as they do not shut in any of these.
                b.location=[x+y-q for x,y,q in zip(rest[b.name][0],f[b.name][0],F0[b.name][0])];b.rotation_euler=[x+y-q for x,y,q in zip(rest[b.name][1],f[b.name][1],F0[b.name][1])]
        bpy.context.view_layer.update()
    for n in FS:add(n,{n:1})
    np.savez('out/faces.npz',**{k:v for k,v in out.items() if k.split('/')[0] in FS});sys.exit()
for n in L:add(n,{n:1})
for n in('jaw','blink_left','blink_right'):add(n+'_half',{n:.5})
add('all',FEEL['angry'])
for k in 'ABCDEF':
    im=bpy.data.images['disp_facial_shapes_'+k];print('@im',k,im.size[:],im.filepath,im.colorspace_settings.name,flush=True)
im=bpy.data.images['disp_default'];print('@im',im.size[:],im.filepath,im.colorspace_settings.name)
np.savez('out/moves.npz',**out)
