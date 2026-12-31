"""The carrion bird: the plumage of a real buzzard, scanned in a museum, torn open over a real skeleton, with a vulture's skull on a bare neck, and laid
with some two thousand feathers of their own. `python carrion.py ../../kits/carrion/carrion.glb` takes three minutes. Who made the scans is in the README of the kit."""
import os, pickle, subprocess, sys, tempfile, time
from types import SimpleNamespace as NS
import numpy as np
from PIL import Image
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter, gaussian_filter1d, maximum_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree
import figures
from figures import FOUND, mix, noise, on_one, rough, step, write
from found import laid_out, painted

T0 = time.time(); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = tempfile.mkdtemp(); WIDE = 4096; rng = np.random.default_rng(4)
subprocess.run([sys.executable, f"{HERE}/scans.py", "ready", f"{FOUND}/carrion", OUT], check=True, stdout=subprocess.DEVNULL)
h, (fv, fn), B = pickle.load(open(f"{OUT}/ready.pkl", "rb"))
unit=lambda x:x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)
J=["body","neck","neck2","skull","jaw","tail","arm_l","hand_l","tip_l","arm_r","hand_r","tip_r","leg_l","foot_l","leg_r","foot_r"]; I={k:i for i,k in enumerate(J)}
S,E,WR,HE,TIP=(np.array(x) for x in ((.085,.095,.03),(.165,.118,.035),(.212,.150,.196),(.345,.166,.085),(.63,.0,-.33)))
NECK=np.array([[0,.045,.085],[0,.085,.135],[0,.112,.185],[0,.128,.235],[0,.150,.280]]); HEAD=NECK[-1]
PIV={"body":[0,0,0],"neck":NECK[0],"neck2":NECK[2],"skull":HEAD,"jaw":HEAD+[0,-.030,-.004],"tail":[0,-.05,-.27],"arm_l":S,"hand_l":WR,"tip_l":WR+(TIP-WR)*.45,"leg_l":[.055,-.12,.0],"foot_l":[.075,-.262,.115]}
for k in ("arm","hand","tip","leg","foot"): PIV[k+"_r"]=np.array(PIV[k+"_l"])*[-1,1,1]
UPS={"neck":"body","neck2":"neck","skull":"neck2","jaw":"skull","tail":"body","arm_l":"body","hand_l":"arm_l","tip_l":"hand_l","arm_r":"body","hand_r":"arm_r","tip_r":"hand_r","leg_l":"body","foot_l":"leg_l","leg_r":"body","foot_r":"leg_r"}
pieces=[]
def one(name,n): h=np.zeros((n,len(J))); h[:,I[name]]=1; return h
# ---------- skin ----------
near=cKDTree(fv)
v,t,uv,n=h["v"],h["t"],h["uv"],h["n"]
# weld for the graph
key=np.round(v*1e5).astype(int); _,pick,back=np.unique(key,axis=0,return_index=True,return_inverse=True); back=back.ravel(); v=v[pick]; t=back[t]
ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); t,uv,n=t[ok],uv[ok],n[ok]
e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); d=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1); g=coo_matrix((d,(e[:,0],e[:,1])),shape=(len(v),)*2).tocsr()
nc,lab=connected_components(g,directed=False); size=np.bincount(lab); keepv=size[lab]>400
def far(src): return dijkstra(g,directed=False,indices=np.flatnonzero(src),min_only=True)
Dw=far((v[:,0]>.27)); Db=far((v[:,0]<.02)&(v[:,2]>-.3)&(v[:,2]<.12)|((v[:,1]<-.10)&(v[:,0]<.2)&(v[:,2]>-.25)))
arm=step(.30,.80,np.where(np.isfinite(Db),Db,0)/np.maximum(np.where(np.isfinite(Db),Db,0)+np.where(np.isfinite(Dw),Dw,1e3),1e-9))
def wing(P,arm):
    """How much each point of the left wing belongs to arm, hand and tip."""
    out=np.array([.44,0,-.17])-WR*[1,0,1]; out/=np.linalg.norm(out); side=np.array([-out[2],0,out[0]]); side*=np.sign(side@(TIP-WR)); q=P-WR
    hand=step(-.035,.045,q@side)*step(.0,.05,arm); tip=step(.12,.34,q@unit(TIP-WR))*hand
    return arm-hand*arm,(hand-tip)*arm,tip*arm
def skin_hold(v,arm,sgn):
    H=np.zeros((len(v),len(J))); a,b,c=wing(v,arm); L="_l" if sgn>0 else "_r"
    H[:,I["arm"+L]],H[:,I["hand"+L]],H[:,I["tip"+L]]=a,b,c; rest=1-arm
    tail=step(-.24,-.34,v[:,2])*rest; leg=step(-.10,-.17,v[:,1])*step(-.13,-.06,v[:,2])*(rest-tail)*step(.012,.03,v[:,0]); nk=step(.085,.135,v[:,2]+.35*v[:,1])*(rest-tail-leg)*.6
    H[:,I["tail"]],H[:,I["leg"+L]],H[:,I["neck"]]=tail,leg,nk; H[:,0]=rest-tail-leg-nk; return H
def seg(P,a,b): a,b=np.array(a),np.array(b); u=np.clip((P-a)@(b-a)/((b-a)@(b-a)),0,1); return np.linalg.norm(P-a-u[:,None]*(b-a),axis=1),u
def cut(P,sgn,arm):
    """Above 0: gone. P is on the left half; `sgn` says which side it is for, so that they are not alike."""
    M=P*[sgn,1,1]; w=rough(M+3,38,3)-.5; w2=rough(M+9,90,2)-.5; f=np.full(len(P),-1.)
    def grow(x):
        nonlocal f; f=np.maximum(f,x)
    grow((P@[0,.35,.94]-.118+w*.05+w2*.02)*30*(P[:,0]<.085))                               # the head
    grow((-.190-P[:,1]+w*.05)*30); grow(np.where((P[:,2]>.10)&(P[:,1]<-.105),1,-1))          # the feet and the branch
    ball=lambda c,r: 1-np.linalg.norm((M-np.array(c))/np.array(r),axis=1)+w*1.5+w2*.8
    grow(np.where(arm<.5,ball((-.075,-.035,.085),(.055,.075,.060)),-1)); grow(np.where(arm<.5,ball((.09,-.055,-.03),(.06,.052,.085)),-1)); grow(np.where(arm<.5,ball((-.09,-.05,-.13),(.04,.03,.05)),-1))
    grow(ball((.015,.10,-.06),(.030,.05,.045)))
    # The forearm bare, with the feathers left behind it.
    up=P[:,1]>(.105+.15*(P[:,0]-.17))
    d,u=seg(P*[1,.5,1],E*[1,.5,1],WR*[1,.5,1]); grow(np.where((arm>.55)&up,1-d/(.024 if sgn>0 else .020)+w*2.0+w2-(0 if sgn>0 else step(.35,.0,u)*2),-1))
    d,u=seg(P*[1,.5,1],WR*[1,.5,1],HE*[1,.5,1]); grow(np.where((arm>.55)&up,1-d/(.017)+w*2.2+w2-(step(.45,.8,u)*2 if sgn>0 else 0),-1))
    # What lies behind the coverts is feathers of their own, not the scan.
    d=np.minimum(seg(P*[1,0,1],S*[1,0,1],E*[1,0,1])[0],np.minimum(seg(P*[1,0,1],E*[1,0,1],WR*[1,0,1])[0],seg(P*[1,0,1],WR*[1,0,1],HE*[1,0,1])[0]))
    grow(np.where(arm>.6,(d-.105+w*.03)*30,-1)); grow(np.where(arm<.4,(-.345-P[:,2]+w*.04)*30,-1))
    return f
ARM=arm; holes=[]; CUTS={}
def skin_paint(P,c,sgn):
    big,small=rough(P,7,3),rough(P,80,2); g=c.mean(1,keepdims=True); c=g+(c-g)*.55
    c=np.clip(c,0,1)**1.35*np.array([.50,.455,.42]); c=mix(c,np.array([.030,.026,.024]),step(.42,.70,big)*.72)           # black with grime in places
    c=mix(c,np.array([.105,.072,.045]),step(.60,.80,small*.5+rough(P,16,3)*.55)*.45)                                     # and dried mud
    return c*.62
for sgn in (1,-1):
    f=cut(v,sgn,arm); gone=f>0; keep=~gone[t].any(1)&keepv[t[:,0]]
    g2=coo_matrix((np.ones(keep.sum()*2),(np.r_[t[keep][:,0],t[keep][:,1]],np.r_[t[keep][:,1],t[keep][:,2]])),shape=(len(v),)*2); lb=connected_components(g2,directed=False)[1]; sz=np.bincount(lb[t[:,0]][keep],minlength=lb.max()+1); keep&=sz[lb[t[:,0]]]>60
    here=np.zeros(len(v),bool); here[t[keep]]=True; CUTS[sgn]=(cKDTree(v[~here]),cKDTree(v[here]))
    # pull what is just inside the edge to it, so that the rim is not a saw
    rim=np.zeros(len(v),bool); rim[t[~keep]]=True
    V=v.copy(); U=t[keep]; m=np.array([sgn,1,1.])
    hold=skin_hold(v,arm,sgn)
    if sgn<0: U=U[:,::-1]
    dist=np.full(len(v),9.); src=rim&keepv; dist=far(src) if src.any() else dist
    def paint(new,pc,sgn=sgn,edge=None,v=None):
        k,at,of,c,face,ro,me=painted(pc.f,new,WIDE); L=at*[sgn,1,1]
        dd,i=near.query(L,k=3); nn=unit((fn[i]/(dd[...,None]+1e-4)).sum(1)); face=nn*[sgn,1,1]
        c=skin_paint(at,c,sgn); e=step(.022,.002,pc.edge.query(L)[0]+(rough(at,60,2)-.5)*.012)
        c=mix(c,np.array([.085,.030,.022]),e*.85); return k,c,face,np.clip(.86-.30*e,0,1),np.zeros(len(c)),np.zeros(len(c))
    edge=cKDTree(v[rim])
    P=NS(v=V*m,t=U,uv=(uv[keep] if sgn>0 else uv[keep][:,::-1]),n=(n[keep] if sgn>0 else n[keep][:,::-1])*m,m=np.zeros(len(U),int),sheets=h["sheets"],names=h["names"])
    pieces.append(NS(v=P.v,t=P.t,uv=P.uv,n=P.n,hold=hold,f=P,paint=paint,edge=edge))
    # the inside of the body, seen through the holes
    ins=keep&(arm[t].max(1)<.55)&(v[t][:,:,2].min(1)>-.33); ti=t[ins]; vn=np.zeros_like(v); 
    for j in range(3): np.add.at(vn,t[:,j],n[:,j])
    vn=unit(vn); vi=v-vn*.0055; tt=ti[:,::-1] if sgn>0 else ti
    def flesh(new,pc,sgn=sgn):
        k,at,of,c,face,ro,me=painted(pc.f,new,WIDE); b=rough(at,30,3); s=noise(at*[200,60,200]); c=mix(np.array([.055,.016,.012]),np.array([.16,.055,.035]),np.clip(b*.8+s*.4-.2,0,1)); return k,c,face,.55+.3*b,np.zeros(len(c)),np.zeros(len(c))
    Q=NS(v=vi*m,t=tt,uv=uv[ins][:,::-1] if sgn>0 else uv[ins],n=-(vn[tt])*m,m=np.zeros(len(tt),int),sheets=[{"colour":np.ones(3),"rough":.6,"metal":0.,"facing":None}],names=["in"])
    pieces.append(NS(v=Q.v,t=Q.t,uv=Q.uv,n=Q.n,hold=hold,f=Q,paint=flesh)); holes.append(v[rim&(arm<.5)&(v[:,2]>-.3)]*m)
print("skin",sum(len(p.t) for p in pieces),round(time.time()-T0))
# ---------- bones ----------
def bone_paint(tone,horn=False,wet=0.,fine_=None):
    def paint(new,pc):
        k,at,of,c,face,ro,me=painted(pc.f,new,WIDE); b,s,g=rough(at,18,3),rough(at,120,2),noise(at*[420,420,420])
        if fine_ is not None:
            tr,nn=fine_; dd,i=tr.query(at,k=3); face=unit((nn[i]/(dd[...,None]+1e-5)).sum(1))
        if horn: c=mix(np.array([.018,.015,.014]),np.array([.10,.075,.05]),np.clip(s*.9-.15,0,1)); return k,c,face,np.clip(.30+.4*b,0,1),np.zeros(len(c)),np.zeros(len(c))
        c=mix(np.array([.52,.465,.385]),np.array([.33,.265,.19]),np.clip(b*1.2-.1,0,1))*tone; c=mix(c,np.array([.095,.055,.032]),step(.52,.78,s*.55+b*.5)*.8)
        c=mix(c,np.array([.12,.030,.020]),step(.50,.72,rough(at+5,24,3))*wet); crack=step(.965,.995,1-np.abs(rough(at+2,34,3)-.5)*2); c=mix(c,np.array([.04,.025,.018]),crack*.8)
        return k,c,face,np.clip(.62+.25*b-.25*wet*step(.5,.72,rough(at+5,24,3)),0,1),np.zeros(len(c)),np.zeros(len(c))
    return paint
def put(x,to,hold,paint,flip=False):
    """`to`: how a point and a direction of the bone go over."""
    v,fv_=to(x["v"]),to(x["fv"]); 
    e=1e-3*np.ptp(x["v"],0).max(); nn=unit(to(x["v"]+x["n"]*e)-v); fnn=unit(to(x["fv"]+x["fn"]*e)-fv_)
    p=v[x["t"]]; g=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); f=(g*nn[x["t"]].mean(1)).sum(1).sum()<0
    t=x["t"][:,::-1] if f else x["t"]; uv=x["uv"][:,::-1] if f else x["uv"]
    F=NS(v=v,t=t,uv=uv,n=nn[t],m=np.zeros(len(t),int),sheets=[{"colour":np.ones(3),"rough":.6,"metal":0.,"facing":None}],names=["bone"])
    pieces.append(NS(v=v,t=t,uv=uv,n=F.n,hold=hold(v) if callable(hold) else one(hold,len(v)),f=F,paint=paint if not isinstance(paint,tuple) else bone_paint(*paint,fine_=(cKDTree(fv_),fnn))))
def turn_to(a,b):
    a,b=unit(np.array(a,float)),unit(np.array(b,float)); w=np.cross(a,b); c=a@b; K=np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]); return np.eye(3)+K+K@K/(1+c+1e-9)
def ends(x):
    p=x["v"]-x["v"].mean(0); _,_,vt=np.linalg.svd(p,full_matrices=False); s=p@vt[0]; lo,hi=x["v"][s<np.quantile(s,.04)].mean(0),x["v"][s>np.quantile(s,.96)].mean(0); return lo,hi
def stretched(x,a,b,thick,first):
    """Laid between a and b. `first` is a point of the skeleton near the end that goes to a."""
    lo,hi=ends(x); 
    if np.linalg.norm(lo-first)>np.linalg.norm(hi-first): lo,hi=hi,lo
    R=turn_to(hi-lo,b-a); k=np.linalg.norm(b-a)/np.linalg.norm(hi-lo); d=unit(b-a)
    def to(P): q=(P-lo)@R.T; al=(q@d)[:,None]*d; return a+al*k+(q-al)*thick
    return to
lift=np.array([0,-.004,0])
def wingbones(sgn):
    m=np.array([sgn,1,1.]); L="_l" if sgn>0 else "_r"; q=lambda to:(lambda P:to(P)*m)
    s0,s1,s2,s3=np.array([.4,2.7,.6]),np.array([.42,2.75,-.75]),np.array([1.45,3.35,1.25]),np.array([2.2,2.9,.55]); th=.115
    a,b,c_,d_=S+lift*2,E+lift*0,WR+[-.004,.0,-.010],HE+[-.0,-.006,-.004]
    put(B["L_humerusWing"],q(stretched(B["L_humerusWing"],a,b,th,s0)),"arm"+L,(1.,False,.5))
    put(B["L_ulnaWing"],q(stretched(B["L_ulnaWing"],b+[.005,-.002,-.006],c_+[.004,0,-.004],th*1.05,s1)),"arm"+L,(1.,False,.35))
    put(B["L_radiusWing"],q(stretched(B["L_radiusWing"],b+[-.002,.004,.006],c_+[-.006,.002,.002],th*1.05,s1)),"arm"+L,(1.05,False,.35))
    put(B["L_metacarpus"],q(stretched(B["L_metacarpus"],c_,d_,th*.9,s2)),"hand"+L,(1.,False,.4)); d2=d_+unit(TIP-HE)*.055
    put(B["L_phalangesWing1"],q(stretched(B["L_phalangesWing1"],d_,d2,th*.9,s3)),"hand"+L,(1.,False,.4)); put(B["L_phalangesWing2"],q(stretched(B["L_phalangesWing2"],d2,d2+unit(TIP-HE)*.035,th*.9,s3)),"hand"+L,(1.,False,.4))
for s_ in (1,-1): wingbones(s_)
def trunk(P): x=P[:,0]+.21-.127*(P[:,2]-.1); return np.stack([x*.205,(P[:,1]-2.45)*.185+.074,(P[:,2]-.6)*.165-.012],1)
for k in B:
    if k.startswith(("thoracic","lumbar","sacrum")) or "ib" in k and k[:2] in("L_","R_") and "fibula" not in k or k in("sternum","Furculum","L_corucoid","R_corucoid","L_scapulaWing","R_scapulaWing"): put(B[k],trunk,"body",(.9,False,.75))
# the neck: a path through its places, and each of its bones on it
spl=CubicSpline(np.linspace(0,1,len(NECK)),NECK)
cv=[f"cervical{i}" for i in range(1,10)]+["cervical110","cervical11"]; mid=np.array([B[k]["fv"].mean(0) for k in cv]); tan=np.gradient(mid,axis=0)
def neck_hold(v):
    H=np.zeros((len(v),len(J))); d=np.linalg.norm(v[:,None]-spl(np.linspace(0,1,60))[None],axis=2).argmin(1)/59; a,b,c=step(.02,.22,d),step(.38,.62,d),step(.90,1.,d); H[:,0]=1-a; H[:,1]=a-b*a; H[:,2]=b-c*b; H[:,3]=c*b; return H/H.sum(1,keepdims=True)
for i,k in enumerate(cv):
    u=(i+.4)/11; at=spl(u); R=turn_to(tan[i],spl(u,1)); put(B[k],lambda P,at=at,R=R,i=i:(P-mid[i])@R.T*.185*(1.04-.012*i)+at,neck_hold,(1.,False,.7)); pieces[-1].spine=True
# the skull
sk=B["SKULL"]; hk=.00150; Rh=turn_to([0,0,1],[0,-.10,1]); back_=np.array([1.,30,-27])
def head(P): return (P-back_)@Rh.T*hk+HEAD
def is_jaw(p): return (p[:,1]<np.interp(p[:,2],[-25,-14,0,20,26,43],[18.5,20.5,22.,23.6,23.8,23.8]))&(p[:,2]>-22)&(p[:,2]<43)
def skull_hold(v): j=is_jaw((v-HEAD)@Rh/hk+back_)*1.; H=np.zeros((len(v),len(J))); H[:,I["jaw"]]=j; H[:,I["skull"]]=1-j; return H
j_=is_jaw(sk["v"])[sk["t"]]; joins=j_.any(1)&~j_.all(1)&(sk["v"][sk["t"]][:,:,2].mean(1)>-10); sk={**sk,"t":sk["t"][~joins],"uv":sk["uv"][~joins]}
put(sk,head,skull_hold,(1.05,False,.35)); pieces[-1].head=True
# legs with claws
def leg(sgn):
    m=np.array([sgn,1,1.]); L="_l" if sgn>0 else "_r"; el,wr=np.array([.38,1.25,.45]),np.array([.45,.86,1.30]); H,Kn=np.array([.062,-.150,.030]),np.array([.075,-.262,.115])
    R=turn_to(wr-el,Kn-H); k=np.linalg.norm(Kn-H)/np.linalg.norm(wr-el); print("claw scale",k)
    for n_ in B:
        if n_ in("L_radius","L_ulna"): put(B[n_],lambda P:(((P-el)@R.T)*k+H)*m,"leg"+L,(.8,False,.8))
        elif n_=="L_wrist" or "finger" in n_: put(B[n_],lambda P:(((P-wr)@R.T)*k*1.1+Kn)*m,"foot"+L,(.62,False,.6))
        elif "talon" in n_: put(B[n_],lambda P:(((P-wr)@R.T)*k*1.1+Kn)*m,"foot"+L,(.8,n_.endswith("horn"),.2))
leg(1); leg(-1)
print("bones",sum(len(p.t) for p in pieces),round(time.time()-T0))
# ---------- skin on the neck, sinews ----------
def tube(path_,rad,round_,paint,hold,keep=None,both=False):
    P=path_; n_=len(P); tg=unit(np.gradient(P,axis=0)); u0=unit(np.cross(tg,[.13,.2,.97] if abs(tg[0]@[0,0,1])<.9 else [1,0,0])); w0=np.cross(tg,u0); a=np.linspace(0,2*np.pi,round_+1)
    X=P[:,None]+(np.cos(a)[None,:,None]*u0[:,None]+np.sin(a)[None,:,None]*w0[:,None])*(rad(np.linspace(0,1,n_)[:,None],a[None]) if callable(rad) else rad)[...,None]
    i=np.arange(n_*(round_+1)).reshape(n_,round_+1); A,B_,C,D=(x.ravel() for x in(i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1])); t=np.concatenate([np.stack([A,B_,C],1),np.stack([A,C,D],1)]); v=X.reshape(-1,3)
    uv=np.stack(np.meshgrid(a/6.28*.12,np.linspace(0,1,n_)*.5),-1).reshape(-1,2); vn=np.zeros_like(v); x=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    for j in range(3): np.add.at(vn,t[:,j],x)
    vn[::round_+1]+=0; vn=unit(vn); out=unit(v-np.repeat(P,round_+1,0)); 
    if (vn*out).sum()<0: t=t[:,::-1]; vn=-vn
    if keep is not None: t=t[keep(v[t].mean(1))]
    for s_ in ((1,-1) if both else (1,)):
        tt=t if s_>0 else t[:,::-1]; F=NS(v=v if s_>0 else v-vn*.0012,t=tt,uv=uv[tt],n=s_*vn[tt],m=np.zeros(len(tt),int),sheets=[{"colour":np.ones(3),"rough":.6,"metal":0.,"facing":None}],names=["skin"]); pieces.append(NS(v=F.v,t=tt,uv=F.uv,n=F.n,hold=hold(F.v) if callable(hold) else one(hold,len(v)),f=F,paint=paint))
def hide(new,pc):
    k,at,of,c,face,ro,me=painted(pc.f,new,WIDE); w=noise(at*[90,260,260]); b=rough(at,26,3); c=mix(np.array([.135,.052,.042]),np.array([.055,.030,.028]),np.clip(b*1.3-.2,0,1)); c=mix(c,np.array([.34,.235,.17]),step(.62,.85,w)*.35)
    e=1e-3; g=np.stack([noise((at+d)*[90,260,260])-w for d in np.eye(3)*e],1)/e; face=unit(face-.0016*(g-(g*face).sum(1,keepdims=True)*face)); return k,c,face,np.clip(.42+.35*b,0,1),np.zeros(len(c)),np.zeros(len(c))
def cord(new,pc):
    k,at,of,c,face,ro,me=painted(pc.f,new,WIDE); b=rough(at,60,2); return k,mix(np.array([.085,.022,.016]),np.array([.21,.125,.075]),b),face,np.full(len(c),.42),np.zeros(len(c)),np.zeros(len(c))
us=np.linspace(-.05,1.0,60); ring=26
def tight():
    vv=np.concatenate([p.v for p in pieces if getattr(p,"spine",False)]); P=spl(us); i=cKDTree(P).query(vv)[1]; tg=unit(np.gradient(P,axis=0)); u0=unit(np.cross(tg,[.13,.2,.97])); w0=np.cross(tg,u0); q=vv-P[i]
    a=np.arctan2((q*w0[i]).sum(1),(q*u0[i]).sum(1)); r=np.hypot((q*w0[i]).sum(1),(q*u0[i]).sum(1)); G=np.zeros((60,ring)); k=(np.floor(a/6.28318*ring)%ring).astype(int); np.maximum.at(G,(i,k),r)
    G=np.minimum(G,.024); G=gaussian_filter(maximum_filter(G,(3,3),mode=("nearest","wrap")),(1.1,1.0),mode=("nearest","wrap"))+.0006; return np.concatenate([G,G[:,:1]],1)
flat=lambda rx,ry:lambda s_,a:hk/np.sqrt((np.cos(a)/ry)**2+(np.sin(a)/rx(s_))**2)
z_=np.linspace(-16,36,14); tube(head(np.stack([0*z_+1,np.interp(z_,[-16,20,36],[19.5,20.5,20]),z_],1)),flat(lambda s_:13.5-9.5*s_,1.6),14,hide,"jaw")
z_=np.linspace(-14,42,14); tube(head(np.stack([0*z_+1,np.interp(z_,[-14,20,42],[25.5,26.5,27]),z_],1)),flat(lambda s_:14.5-10.5*s_,1.4),14,hide,"skull")
GR=tight()
tube(spl(us),lambda s_,a:GR*(1+.10*(rough(np.stack([np.cos(a)*np.ones_like(s_)*.4,np.sin(a)*np.ones_like(s_)*.4,s_*np.ones_like(a)*5],-1).reshape(-1,3),3.,3).reshape(len(s_),-1)-.5)),ring,hide,neck_hold,keep=lambda P:rough(P+7,34,3)+.05*step(.17,.05,P[:,2])-.05*step(.22,.27,P[:,2])<.545,both=True)
core=CubicSpline([0,.4,1],[[0,.078,.130],[0,.008,.092],[0,-.02,-.06]])(np.linspace(0,1,14)); tube(core,lambda s_,a:.034*np.sin(np.clip(s_*.93+.07,0,1)*3.14)**.5*(1+.5*(rough(np.stack([np.cos(a)*np.ones_like(s_),np.sin(a)*np.ones_like(s_),s_*np.ones_like(a)*3],-1).reshape(-1,3),2.,3).reshape(len(s_),-1)-.5))+.001,16,hide,"body")
for i in range(15):
    a=rng.random()*6.28; u0=rng.random()*.6; u1=min(u0+.25+.3*rng.random(),1.02); x=np.linspace(u0,u1,9); r=np.interp(x,us,GR.mean(1))+.0008; c0=spl(x); w=np.array([np.cos(a),np.sin(a)*.8,0]); tube(c0+w*r[:,None]*(1-.12*np.sin(np.linspace(0,np.pi,9)))[:,None],np.full((9,1),.0011+.0008*rng.random())*np.ones((1,6)),5,cord,neck_hold)
for sgn in (1,-1):
    for i in range(7):  # from bone to feathers along the bare arm
        u=rng.random(); a_=(E+(WR-E)*u); b_=a_+np.array([.012+.02*rng.random(),-.004,-.022-.02*rng.random()]); x=np.linspace(0,1,7)[:,None]; tube((a_*(1-x)+b_*x+[0,-.004,0]*np.sin(x*np.pi))*[sgn,1,1],np.full((7,1),.0010+.0007*rng.random())*np.ones((1,5)),4,cord,"arm_l" if sgn>0 else "arm_r")
# ---------- feathers ----------
up_,dn_=cKDTree(fv[fn[:,1]>.12]),cKDTree(fv[fn[:,1]<-.12]); UPV,UPN,DNV,DNN=fv[fn[:,1]>.12],fn[fn[:,1]>.12],fv[fn[:,1]<-.12],fn[fn[:,1]<-.12]
def vane(C,O,wide,hold,seed,worn=.3,left=.75,right=1.1,round_=.62,lie=.15):
    """A feather along the points C with O out from it: shaft, two vanes that split along the barbs, both ragged."""
    r=np.random.default_rng(seed); n_=len(C); y=np.linspace(0,1,n_); al=unit(np.gradient(C,axis=0)); O=unit(O-al*(O*al).sum(1,keepdims=True)); sd=np.cross(al,O); long=np.linalg.norm(np.diff(C,axis=0),axis=1).sum()
    w=wide*np.minimum(1,(y+.04)/.22)**.7*(1-round_*y**2)*np.sqrt(np.clip(1-((y-.80)/.215)*np.abs((y-.80)/.215)*(y>.80),0,1)); w[0]=wide*.12
    def edge(k):
        x=.90+.10*r.random(n_); j=r.random(n_)<worn*.5; x[j]=.30+.45*r.random(j.sum()); x=np.where(y>.8,x*(1-worn*r.random(n_)*.6),x); return w*x*k
    l,q=edge(left),edge(right); L=C-sd*l[:,None]-O*(l*lie)[:,None]+al*(l*.75)[:,None]*np.minimum(1,(1-y)*4)[:,None]; R=C+sd*q[:,None]-O*(q*lie)[:,None]+al*(q*.75)[:,None]*np.minimum(1,(1-y)*4)[:,None]
    v=np.concatenate([L,C,R]); i=np.arange(n_-1); f=lambda o:np.concatenate([np.stack([o+i,o+n_+i,o+n_+i+1],1),np.stack([o+i,o+n_+i+1,o+i+1],1)]); t=np.concatenate([f(0),f(n_)])
    s2=long/.12; uv=np.concatenate([np.stack([.5-.5*l/wide,y],1),np.stack([np.full(n_,.5),y],1),np.stack([.5+.45*q/wide,y],1)]); nn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    if (nn*O[t[:,0]%n_]).sum()<0: t=t[:,::-1]
    vn=np.concatenate([unit(O-sd*.35),O,unit(O+sd*.35)]); return v,t,uv,vn,hold(v) if callable(hold) else one(hold,len(v)),long,wide
Q=[]; TWO=[]
def add(v7,two,m=np.ones(3)): 
    v,t,uv,vn,h,l,w=v7; f=np.prod(m)<0; Q.append((v*m,t[:,::-1] if f else t,uv,vn*m,h,l,w)); TWO.append(two)
def on(P,top): 
    T,V_,N_=(up_,UPV,UPN) if top else (dn_,DNV,DNN); d,i=T.query(P*[1,.35,1] if False else P,k=6); w=1/(d[...,None]+1e-4); return (V_[i]*w).sum(1)/w.sum(1),unit((N_[i]*w).sum(1))
def spans(p,d):
    """How far the scan's wing or tail goes from p along d, seen from above."""
    q=(fv[::7]-p)[:,[0,2]]; d2=unit(d[[0,2]]); al=q@d2; si=np.abs(q@[-d2[1],d2[0]]); return al[si<.012].max()
def flight(p,d,long,wide,hold,seed,m,low,bent,worn,top=True):
    n_=16; y=np.linspace(0,1,n_); line=p+unit(d)*(y*long)[:,None]; a,_=on(line,True); b,_=on(line,False); mid=(a+b)/2; near_=np.linalg.norm((mid-line)[:,[0,2]],axis=1)<.02
    h_=np.interp(y,y[near_],mid[near_,1]) if near_.sum()>3 else line[:,1]; h_=gaussian_filter1d(h_,3,mode="nearest"); C=line.copy(); C[:,1]=h_+low; sw=np.cross(unit(d),[0,1,0]); C+=sw*(bent*long*y**2)[:,None]-np.array([0,1,0])*(.03*long*y**2)[:,None]
    add(vane(C,np.tile([0.,1,0],(n_,1)),wide,hold,seed,worn,left=.62,right=1.15,round_=.30,lie=.10),True,m)
for sgn in (1,-1):
    m=np.array([sgn,1,1.]); L="_l" if sgn>0 else "_r"; rr=np.random.default_rng(11 if sgn>0 else 24); hw=lambda v,sgn=sgn:skin_hold(v,np.ones(len(v)),sgn)
    wh=lambda v:hw(v)
    for i in range(23):
        if i<13: u=i/12.; p=E+[-.045,0,-.01]+(WR-E+[.045,0,0])*u; d=np.array([.10+.34*u,0,-1.]); wide=.021
        else: u=(i-12)/10.; p=WR+(HE-WR)*u; d=np.array([.44+.55*u**1.1,0,-1.]); wide=.0215
        full=spans(p,d); k=rr.random(); 
        if k<.13: continue
        long=full*(.50+.25*rr.random() if k<.30 else .93+.10*rr.random()); d=unit(d)+np.array([1,0,0])*(rr.random()-.5)*.09
        flight(p,d,long,wide*(.9+.2*rr.random()),wh,300+i+40*sgn,m,.0009*(i%2)-.0006*i/23,.05,.35+.5*rr.random())
    for i in range(6):
        u=(i+.5)/6; p=np.array([.004+.030*u,-.05,-.275]); d=np.array([.02+.62*u,0,-1.]); 
        if rr.random()<.16: continue
        flight(p,d,(spans(p,d) if i<5 else .26)*(1.02 if rr.random()<.6 else .7),.025,"tail",500+i+40*sgn,m,.002*i*.4,.03,.4+.5*rr.random())
    # Coverts: small feathers laid as tiles over all that is left of the skin.
    gone_,here_=CUTS[sgn]; tri=v[t]; nrm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); ar=np.linalg.norm(nrm,axis=1)/2; pick=rr.choice(len(t),9000,p=ar/ar.sum()); w_=rr.dirichlet([1,1,1],9000); P=(tri[pick]*w_[...,None]).sum(1); N_=unit(nrm[pick]); am=(arm[t[pick]]*w_).sum(1)
    dg,dh=gone_.query(P)[0],here_.query(P)[0]; good=dh<dg; P,N_,am,dg=P[good],N_[good],am[good],dg[good]
    bald=rough(P*[sgn,1,1]+20,17,3); 
    dl=np.minimum(seg(P*[1,0,1],E*[1,0,1],WR*[1,0,1])[0],np.minimum(seg(P*[1,0,1],WR*[1,0,1],HE*[1,0,1])[0],seg(P*[1,0,1],S*[1,0,1],E*[1,0,1])[0]))
    size_=np.where(am>.5,.020+.42*np.minimum(dl,.10),np.where(P[:,2]<-.24,.052,np.where(P[:,1]<-.13,.040,.034+.010*bald)))*(.8+.4*rr.random(len(P))); taken=[]; tree=np.zeros((0,3)); keep_=[]
    order=np.arange(len(P)); cell={}
    for i in order:
        if bald[i]>.63: continue
        r_=size_[i]*.30; c_=tuple((P[i]//.02).astype(int)); ok_=True
        for x in range(c_[0]-1,c_[0]+2):
            for y_ in range(c_[1]-1,c_[1]+2):
                for z in range(c_[2]-1,c_[2]+2):
                    for j in cell.get((x,y_,z),()):
                        if N_[i]@N_[j]>0 and ((P[i]-P[j])**2).sum()<r_*r_: ok_=False; break
                    if not ok_: break
                if not ok_: break
            if not ok_: break
        if ok_: cell.setdefault(c_,[]).append(i); keep_.append(i)
    print("coverts",len(keep_))
    for i in keep_:
        p,nn=P[i],N_[i]; a_=am[i]; dw=unit(np.array([p[0]-.165,0,p[2]-.46])); db=unit(np.array([.25*np.sign(p[0]-.02)*min(1,abs(p[0])/.05),-.35,-1])); dt=unit(np.array([.12,-1,-.55])); d=dw*a_+(1-a_)*(dt if p[1]<-.13 and p[2]>-.2 else db)
        wild=rr.random()<(.10+.5*step(.03,.0,dg[i])); d=d-nn*(d@nn); d=unit(d); sd=np.cross(d,nn); d=unit(d+sd*(rr.normal()*(.42 if wild else .13))); l=size_[i]*(1.25 if a_>.5 else 1.15); n_=5 if l<.045 else 6; y=np.linspace(-.12,1,n_)[:,None]
        lift_=.0011+.0009*rr.random()+ (l*(.34*rr.random()+.05) if wild else l*(.05+.07*rr.random()))*np.maximum(y,0)**1.6; line=p+d*(y*l); dd,ii=near.query(line,k=8); same=(fn[ii]@nn>.1); ww=same/(dd+1e-4)+1e-9; sf=(fv[ii]*ww[...,None]).sum(1)/ww.sum(1,keepdims=True); off=((sf-line)@nn)[:,None]; ok_=(dd.min(1)<.02)[:,None]; off=np.where(ok_,np.clip(off,-.35*l,.012),0); off=np.minimum.accumulate(np.where(ok_,off,9))*0+off
        C=line+nn*(off+lift_); add(vane(C,np.tile(nn,(n_,1)),l*(.21+.05*rr.random()),lambda v,a_=a_,sgn=sgn:np.repeat(skin_hold(p[None]*1.,np.array([a_]),sgn),len(v),0),int(rr.integers(1<<30)),.45 if wild else .22,.9,1.0,.18,.22),wild,m)
# The ruff round the root of the neck, long and thin.
for i in range(70):
    a=i/70*6.283*3+rng.random()*.3; at=spl(.02+.05*(i%3)+.03*rng.random()); o=np.array([np.cos(a),np.sin(a)*.95,.0]); l=.040+.045*rng.random(); y=np.linspace(0,1,8)[:,None]; d=unit(o*.55+[0,-.12,-1]); C=at+o*.015+d*(y*l)+o*(.012*np.sin(y*2.2))+[0,-1,0]*(y**2*l*.12); add(vane(C,np.tile(o+[0,0,.5],(8,1)),.0060+.003*rng.random(),neck_hold,900+i,.6,.9,1.,.45,.2),True)
def heap(Q):
    k0=np.cumsum([0]+[len(q[0]) for q in Q]); c=[len(q[1]) for q in Q]
    return np.concatenate([q[0] for q in Q]),np.concatenate([q[1]+k for q,k in zip(Q,k0)]),np.concatenate([q[2] for q in Q]),np.concatenate([q[3] for q in Q]),np.concatenate([q[4] for q in Q]),np.repeat(np.arange(len(Q)),c),np.repeat([[q[6]*2,q[5]] for q in Q],c,0)
def feather(new,pc):
    k,at,of,c,face,ro,me=painted(pc.f,new,WIDE); f2=NS(**{**vars(pc.f)}); f2.sheets=[{"colour":SQ,"rough":.6,"metal":0.,"facing":None}]; c=painted(f2,new,WIDE)[3]
    f2.sheets=[{"colour":np.ones(3),"rough":.6,"metal":0.,"facing":None}]; f2=NS(**vars(f2)); f2.v=np.zeros((len(pc.f.t)*3,3)); f2.v[:,0]=np.repeat(pc.long,3); f2.v[:,1]=np.repeat(TONE[pc.which%len(TONE)],3); f2.v[:,2]=np.repeat(TONE[(pc.which*7+3)%len(TONE)],3); f2.t=np.arange(len(pc.f.t)*3).reshape(-1,3); X=painted(f2,new,WIDE)[1]; L,t1,t2=X.T
    c0=c[:,0].copy(); x,y=np.abs(c[:,0]-.5),c[:,1]; run=y*L-x*.018; wob=noise(np.stack([run*900,t1*50,x*3],1)); barb=np.sin((run+wob*.0006)*6.283/.0021)*.5+.5; clump=noise(np.stack([run*260,t1*90,x*2],1)); r_=step(.034,.012,x)*step(1.02,.75,y); big=rough(at,10,3)
    base=mix(np.array([.030,.026,.025]),np.array([.115,.085,.062]),np.clip(t1*.75+big*.6-.25,0,1)); base=mix(base,np.array([.25,.20,.15]),(step(.72,.9,t2)*.6*step(.30,.42,x+.1*y))) # some with pale edges
    c=base*(.40+.62*barb+1.15*(clump-.40))[:,None]; c=mix(c,np.array([.015,.013,.013]),step(.35,.02,y)*.55); c=mix(c,np.array([.16,.12,.08]),step(.62,.8,rough(at+3,40,2))*.35); c=mix(c,np.array([.17,.125,.09])*(.7+.6*t2[:,None]),r_*np.where(L>.09,.8,.42)); split=step(.62,.80,noise(np.stack([run*420,t2*70,np.sign(c0-.5)*3],1)))*step(.10,.40,x); c=mix(c,np.array([.010,.009,.009]),split*.85)
    g=np.cos((run+wob*.0006)*6.283/.0021)*.30+(clump-.5)*.6; T=unit(np.cross(face,[1.,0.02,0])); return k,np.maximum(c,.004),unit(face+T*g[:,None]),np.clip(.70-.12*barb+.1*big,0,1),np.zeros(len(c)),np.zeros(len(c))
TONE=np.random.default_rng(8).random(997)
yy,xx=np.mgrid[0:64,0:64]/63.; SQ=np.stack([xx,1-yy,np.zeros_like(xx)],-1).astype("f4")
for s_ in (1,-1):
    fv_,ft,fuv,fnn,fh,which,big_=heap(Q if s_>0 else [q for q,w in zip(Q,TWO) if w]); tt=ft if s_>0 else ft[:,::-1]; w3=which if s_>0 else which; bb=big_ if s_>0 else big_; u2=np.clip(fuv,.008,.992)
    F=NS(v=fv_-(0 if s_>0 else 1)*fnn*.0005,t=tt,uv=u2[tt],n=s_*fnn[tt],m=np.zeros(len(tt),int),sheets=[{"colour":np.ones(3),"rough":.6,"metal":0.,"facing":None}],names=["feather"]); pieces.append(NS(v=F.v,t=tt,uv=fuv[tt]*bb[:,None]+w3[:,None,None]*[2.,0],n=F.n,hold=fh,f=F,paint=feather,long=bb[:,1],which=w3))
print("all",sum(len(p.t) for p in pieces),round(time.time()-T0))
# ---------- together ----------
first=np.cumsum([0]+[len(p.v) for p in pieces]); count=np.cumsum([0]+[len(p.t) for p in pieces])
v,t,uv,n,H=np.concatenate([p.v for p in pieces]),np.concatenate([p.t+a for p,a in zip(pieces,first)]),np.concatenate([p.uv for p in pieces]),np.concatenate([p.n for p in pieces]).reshape(-1,3),np.concatenate([p.hold for p in pieces])
uv=laid_out(v,t,uv,margin=.0008); print("laid out",round(time.time()-T0))
def lighter(x,p):
    k,c,*r=x; return (k,np.clip(c,0,1)**(1. if p.paint.__qualname__.startswith("bone") else .70),*r)
pic=on_one([lighter(p.paint(uv[a:b],p),p) for p,a,b in zip(pieces,count[:-1],count[1:])],WIDE); print("painted",round(time.time()-T0))
key=np.concatenate([np.repeat(t.reshape(-1)[:,None],1,1),np.round(uv.reshape(-1,2)*1e6),np.round(n*1e3)],1).astype(np.int64); _,pick,back=np.unique(key,axis=0,return_index=True,return_inverse=True); back=back.ravel()
vv,nn_,uu,HH=v[t.reshape(-1)[pick]],n[pick],uv.reshape(-1,2)[pick],H[t.reshape(-1)[pick]]
top=np.argsort(-HH,1)[:,:4]; much=np.take_along_axis(HH,top,1); much/=much.sum(1,keepdims=True)
figures.NAMES=J; figures.UP=[J.index(UPS[k]) if k in UPS else -1 for k in J]; figures.BONES=[(k,UPS.get(k),None) for k in J]
P_=np.array([PIV[k] for k in J],float); still={'still':(np.array([0,1.]),np.zeros((2,3)),np.tile(np.eye(3),(2,len(J),1,1)))}; uu=np.clip(uu,.0002,.9998)+[3,0]
f=NS(turns=np.tile(np.eye(3),(len(J),1,1)),here=P_,rest=P_)
write(sys.argv[1],vv,nn_,uu,back.reshape(-1,3),top,much,f,still,pic)
# What lies deep among bones and feathers is darker, and the sheets are as wide as a card should carry.
subprocess.run([sys.executable,f"{HERE}/scans.py","open",sys.argv[1],f"{OUT}/open.npy"],check=True,stdout=subprocess.DEVNULL)
a=np.asarray(Image.fromarray(np.load(f"{OUT}/open.npy").astype("f4")).resize((WIDE,WIDE),Image.BILINEAR)); a=np.clip(.30+.80*np.clip(a,0,1),0,1.05)
half=lambda x:np.stack([np.asarray(Image.fromarray(x[...,i]).reduce(2)) for i in range(x.shape[2])],-1)
c=pic[0].copy(); c[...,:3]=np.clip(c[...,:3]*a[...,None],0,255); write(sys.argv[1],vv,nn_,uu,back.reshape(-1,3),top,much,f,still,(half(c),half(pic[1]))); print("corners",len(vv),"triangles",len(t),round(time.time()-T0),"s")
