from common import *
# name -> [(bone, 'loc'/'rot', axis, value)]
L=lambda b,ax,v:(b,'loc',ax,v)
def both(f): return {'left':f('L',1),'right':f('R',-1)}
SH={'jaw':[('MSTR-Jaw','rot',0,.349)],'press':[('MSTR-Jaw','rot',0,-.175)]}
def two(n,f):
    SH[n+'_left']=f('.L',1);SH[n+'_right']=f('.R',-1)
two('blink',lambda s,k:[L('Blink'+s,1,-.006)])
two('wide',lambda s,k:[L('Eyelid_Upper'+s,1,.003)])
two('squint',lambda s,k:[L('EyeRing'+s,1,.01)])
two('cheek',lambda s,k:[L('ACT-CheekRaise'+s,1,.01)])
two('smile',lambda s,k:[L('ACT-Mouth_Corner'+s,0,.01*k)])
two('frown',lambda s,k:[L('ACT-Mouth_Corner'+s,0,-.01*k)])
two('stretch',lambda s,k:[L('ACT-Mouth_Corner'+s,1,.01)])
two('pucker',lambda s,k:[L('ACT-Mouth_Corner'+s,1,-.01)])
two('upper',lambda s,k:[L('ACT-Lip_Upper_Sneer'+s,1,.01)])
two('lower',lambda s,k:[L('ACT-Lip_Lower_Sneer'+s,1,-.01)])
two('sneer',lambda s,k:[L('Nose_Sneer'+s,1,.01)])
two('brow_in_up',lambda s,k:[L('ACT-Eyebrow_Inner'+s,1,.01)])
two('brow_in_down',lambda s,k:[L('ACT-Eyebrow_Inner'+s,1,-.01)])
two('brow_out_up',lambda s,k:[L('ACT-Eyebrow_Outer'+s,1,.01)])
two('brow_out_down',lambda s,k:[L('ACT-Eyebrow_Outer'+s,1,-.01)])
SH['frown_mid']=[L('ACT-Eyebrow_Mid',1,.01)]
def pose(weights):
    a=bpy.data.objects['RIG-einar'];sumd={}
    for k in SH:
        for b,t,ax,v in SH[k]: sumd.setdefault((b,t,ax),0)
    for k,w in weights.items():
        for b,t,ax,v in SH[k]: sumd[(b,t,ax)]+=v*w
    for (b,t,ax),v in sumd.items():
        p=a.pose.bones[b]
        if t=='loc':p.location[ax]=v
        else:p.rotation_euler[ax]=v
    bpy.context.view_layer.update()
def sym(**k):
    o={}
    for n,w in k.items():
        if n in SH:o[n]=w
        else:o[n+'_left']=w;o[n+'_right']=w
    return o
FEEL={'glad':sym(smile=1,cheek=.8,squint=.5,jaw=.15,upper=.3),'angry':sym(brow_in_down=1,brow_out_down=.3,sneer=.7,squint=.5,press=.6),
'amazed':sym(brow_in_up=1,brow_out_up=1,wide=1,jaw=.6),'sad':sym(brow_in_up=.9,frown_mid=1,frown=.8,squint=.3),'blink':sym(blink=1),'shout':sym(jaw=1,upper=.8,lower=.8,brow_in_down=1,sneer=.8)}
