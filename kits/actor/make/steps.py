# The last one: einar.face, einar.seen, einar.hair, einar.head and the pictures -> what is in kits/actor/steps, each in some
# versions, small ones first. steps.py <folder with those files> <folder to write to>. See `him_in` in lib.or for what is in head_*.him.
import ctypes,os,sys
import meshoptimizer as mo,numpy as np
from PIL import Image
from scipy.spatial import cKDTree
I,O=sys.argv[1]+'/',sys.argv[2]+'/';os.makedirs(O,exist_ok=True)
rd=lambda n:open(I+n,'rb').read()
# --- what there is
b=rd('einar.face');n,nf,nm,nb,nh,nn=np.frombuffer(b[:24],'<u4').astype(int);at=24
def take(count,t,*shape):
    global at
    a=np.frombuffer(b,t,count,at);at+=a.nbytes;return a.reshape(-1,*shape) if shape else a
P=take(n*3,'<i2',3);N=take(n*3,'<i2',3);U=take(n*2,'<i2',2);GU=take(n*3,'<i2',3);GV=take(n*3,'<i2',3);M=take(n,'<u2');T=take(nf*3,'<u2',3).astype(int)
FROM=take(nm+1,'<u4').astype(int);BT=np.dtype([('c','<u2'),('d','<i2',3),('n','i1',3),('w','u1',6),('x','u1')]);B=take(nb,BT);RT=np.dtype([('c','<u2',3),('b','u1',2)]);R=take(nh,RT);NAMES=b[at:at+nn]
s=rd('einar.seen');W=np.frombuffer(s,'<i2',n*18).reshape(n,18);FAR=np.frombuffer(s,'<u2',n,n*36)
h=rd('einar.hair');many,each,always=np.frombuffer(h[:12],'<u4').astype(int);assert each==10
H=np.frombuffer(h,'<i2',many*30,12).reshape(many,30);k=12+many*60;MARK=np.frombuffer(h,'u1',many*3,k).reshape(-1,3);OPEN=np.frombuffer(h,'u1',many*8,k+many*3).reshape(-1,8)
b=rd('einar.head');at=0;PARTS=[]
for _ in range(take(1,'<u4')[0]):
    m,f=take(2,'<u4').astype(int);PARTS.append((take(m*3,'<i2',3),take(m*3,'<i2',3),take(m*2,'<i2',2),take(m*4,'<i2',4),take(f*3,'<u4',3).astype(int)))
def simpler(T,p,n,count,uv):
    if count>=len(T):return T
    f=mo.simplifier.lib.meshopt_simplifyWithAttributes;size,ptr=ctypes.c_size_t,ctypes.c_void_p
    f.argtypes=[ptr,ptr,size,ptr,size,size,ptr,size,ptr,size,ptr,size,ctypes.c_float,ctypes.c_uint,ptr];f.restype=size
    d=np.zeros(T.size,np.uint32);e=np.zeros(1,np.float32);t=np.ascontiguousarray(T,np.uint32);P_=np.ascontiguousarray(p,np.float32)
    A=np.ascontiguousarray(np.concatenate([n/32000.*.35,uv/32000.*.5],1),np.float32);w=np.ones(5,np.float32);a=lambda x:x.ctypes.data
    m=f(a(d),a(t),T.size,a(P_),len(P_),12,a(A),20,a(w),5,None,count*3,.3,0,a(e));return d[:m].reshape(-1,3).astype(int)
def even(x):return x+b'\0'*(-len(x)%4)
def step(name,skin,hairs,parts):
    t=simpler(T,P,N,skin,U);keep,t=np.unique(t,return_inverse=True);t=t.reshape(-1,3);re=np.full(n,-1);re[keep]=np.arange(len(keep))
    out=[];frm=[0]
    for j in range(nm):
        x=B[FROM[j]:FROM[j+1]].copy();x=x[re[x['c']]>=0]
        if skin<nf:x=x[(np.abs(x['d']).max(1)>25)|(x['w'].max(1)>12)]
        x['c']=re[x['c']];out.append(x);frm.append(frm[-1]+len(x))
    bends=np.concatenate(out)
    # The hairs that come first are spread over all of him; lashes and brows are always there.
    al=min(always,max(hairs*always//many,hairs//5));pick=np.concatenate([np.round(np.linspace(0,always-1,al)).astype(int),always+np.arange(hairs-al)]) if hairs<many else np.arange(many)
    r=R[pick].copy()
    if len(keep)<n:
        # Their roots stand on other triangles now: the nearest one, and where on it.
        root=H[pick,:3].astype(float);p=P[keep].astype(float);tk=t[~(M[keep][t]>0).any(1)];_,near=cKDTree(p[tk].mean(1)).query(root,k=12);best=np.full(len(root),1e9)
        for j in range(12):
            f=tk[near[:,j]];a,b_,c=p[f[:,0]],p[f[:,1]],p[f[:,2]];x,y,z=b_-a,c-a,root-a
            xx,xy,yy,zx,zy=[np.einsum('ij,ij->i',*q) for q in((x,x),(x,y),(y,y),(z,x),(z,y))];de=np.maximum(xx*yy-xy*xy,1e-9)
            v,w=(yy*zx-xy*zy)/de,(xx*zy-xy*zx)/de;br=np.clip(np.stack([1-v-w,v,w],1),0,1);br/=br.sum(1,keepdims=True)
            d=np.linalg.norm(a*br[:,:1]+b_*br[:,1:2]+c*br[:,2:]-root,axis=1);g=d<best;best[g]=d[g];r['c'][g]=f[g];r['b'][g]=np.round(br[g,1:]*255)
    ps=[]
    for (p,no,u,o,f),c in zip(PARTS,parts):
        f=simpler(f,p,no,c,u);kp,f=np.unique(f,return_inverse=True);ps.append((np.concatenate([p,no,u,o],1)[kp].astype('<i2'),f.reshape(-1,3).astype('<u2')))
    head=[len(keep),len(t),nm,len(bends),len(pick),al,nh,always,len(NAMES),len(ps)]+[x for c,f in ps for x in(len(c),len(f))]
    body=[np.array(head,'<u4').tobytes(),np.concatenate([P,N,U],1)[keep].astype('<i2').tobytes(),
        np.concatenate([GU,GV,W,M[:,None].astype('<i2'),FAR[:,None].view('<i2')],1)[keep].astype('<i2').tobytes(),even(t.astype('<u2').tobytes()),
        np.concatenate([H[pick].view('u1').reshape(-1,60),MARK[pick],np.zeros((len(pick),1),'u1'),OPEN[pick],r.view('u1').reshape(-1,8)],1).tobytes()]
    for c,f in ps:body+=[c.tobytes(),even(f.tobytes())]
    body+=[np.array(frm,'<u4').tobytes(),even(bends.tobytes()),even(NAMES)]
    x=b''.join(body);open(O+name,'wb').write(x)
    import gzip;print(name,len(x),'packed',len(gzip.compress(x,6)),'skin',len(keep),len(t),'bends',len(bends),'hair',len(pick),al,'parts',[(len(c),len(f)) for c,f in ps])
step('head_1.him',3000,2200,(200,200,700,700,300,500))
step('head_2.him',16000,16000,(1500,1500,6000,6000,3000,5000))
step('head_3.him',nf,many,(5000,5000,99999,99999,99999,99999))
# --- pictures: at most three numbers in each pixel, so that all of them are .jpg
def pic(name,a,sizes,light=False,q=(85,88,90)):
    a=np.asarray(a,np.float32)/255
    for i,S in enumerate(sizes):
        k=a.shape[0]//S;x=a**2.2 if light else a
        x=x.reshape(S,k,x.shape[1]//k,k,3).mean((1,3)) if k>1 else x
        if light:x=x**(1/2.2)
        f=O+f'{name}_{i+1}.jpg';Image.fromarray(np.round(x*255).clip(0,255).astype('u1')).save(f,quality=q[min(i,2)],subsampling=2 if light and i else 0,optimize=True);print(f,S,os.path.getsize(f))
im=lambda f:np.asarray(Image.open(I+f))
def copy(name,f,sizes,light):
    pic(name,im(f),sizes[:-1],light);x=im(f)
    # The sharpest as it was made: packed anew it would only get worse.
    assert x.shape[0]==sizes[-1];open(O+f'{name}_{len(sizes)}.jpg','wb').write(rd(f));print(name,sizes[-1],len(rd(f)))
copy('skin_colour','head_colour.jpg',(128,512,2048),True);copy('skin_shape','head_shape.jpg',(128,512,2048),False);copy('skin_shine','head_shine.jpg',(128,512,1024),False)
# From where the light gets there, as long as there is much of it.
x=im('head_shelter.png').astype(np.float32)/255;w=x[...,:3]*2-1;w/=np.maximum(np.linalg.norm(w,axis=-1,keepdims=True),1e-6);pic('shelter',(w*x[...,3:]*.5+.5)*255,(128,1024))
f=[im(f'folds_{i}.png') for i in(1,2,3)];f=np.concatenate([x if x.shape[2]==4 else np.dstack([x,np.full(x.shape[:2],128,'u1')]) for x in f],2)
for i in range(4):pic(f'folds{i+1}',f[...,i*3:i*3+3],(64,1024))
copy('iris','eyes.jpg',(64,512),True)
for c,S in(('hat',1024),('sweater',512),('collar1',512),('collar2',512)):copy(c+'_colour',c+'_colour.jpg',(128,S),True);copy(c+'_shape',c+'_shape.jpg',(128,S),False)
