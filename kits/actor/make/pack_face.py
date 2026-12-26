# out/moves.npz, folds and mouth -> kits/actor/einar.face (skin, teeth, tongue and what every muscle does), folds_1..3.png,
# and the mouth put into the pictures of the skin. Run after pack.py.
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
D='out/';O='../'
def ax(v): return np.stack([v[...,0],v[...,2],-v[...,1]],-1)
mid=np.array([0,1.6,0.04],np.float32);UN=1e-5
i16=lambda a:np.clip(np.round(a),-32768,32767).astype('<i2')
u8=lambda a:np.clip(np.round(a),0,255).astype(np.uint8)
unit=lambda n:n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9)
m=dict(np.load(D+'moves.npz'));m.update(np.load(D+'faces.npz'));K=[k[:-5] for k in m if k.endswith('/head') and not k.startswith(('rest','all'))]
V=[];LV=[];UV=[];T=[];src=[];base=0
for i,k in enumerate(('head','teethU','teethL','tongue')):
    r='rest/'+k;v=ax(m[r]);V.append(v);LV.append(m[r+'/lv']+base);UV.append(m[r+'/uv']);T.append(m[r+'/tri'].reshape(-1,3)+sum(map(len,LV[:-1])));src+=[i]*len(v);base+=len(v)
V=np.concatenate(V);LV=np.concatenate(LV);UV=np.concatenate(UV);T=np.concatenate(T);src=np.array(src)
SM=V.copy();SM[:len(m['rest/smooth'])]=ax(m['rest/smooth'])
tv=LV[T]
def normals(P):
    n=np.cross(P[tv[:,1]]-P[tv[:,0]],P[tv[:,2]]-P[tv[:,0]]);o=np.zeros_like(P)
    for a in range(3):np.add.at(o,tv[:,a],n)
    return unit(o)
N0=normals(SM)
keep=(V[tv][:,:,1].max(1)>1.44)
key=np.concatenate([LV[:,None].astype(float),np.round(UV*32000)],1)
_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
t=inv[T[keep]];used=np.unique(t);re=np.full(len(first),-1);re[used]=np.arange(len(used));t=re[t];first=first[used]
t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
cv=LV[first];cu=UV[first];n=len(first);print('corners',n,'faces',len(t))
P=V[cv];S=SM[cv]
# the ways in which u and v grow on the skin, one over metres
e1=S[t[:,1]]-S[t[:,0]];e2=S[t[:,2]]-S[t[:,0]];d1=cu[t[:,1]]-cu[t[:,0]];d2=cu[t[:,2]]-cu[t[:,0]]
nf=np.cross(e1,e2);A=np.linalg.norm(nf,axis=1,keepdims=True);nf/=np.maximum(A,1e-12)
det=(d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1])[:,None];det=np.where(np.abs(det)<1e-12,1e-12,det)
Pu=(e1*d2[:,1:]-e2*d1[:,1:])/det;Pv=(e2*d1[:,:1]-e1*d2[:,:1])/det
J=np.einsum('ij,ij->i',np.cross(Pu,Pv),nf)[:,None];J=np.where(np.abs(J)<1e-9,1e-9,J)
gu=np.cross(Pv,nf)/J;gv=np.cross(nf,Pu)/J
GU=np.zeros((n,3));GV=np.zeros((n,3));W=np.zeros((n,1))
for a in range(3):np.add.at(GU,t[:,a],gu*A);np.add.at(GV,t[:,a],gv*A);np.add.at(W,t[:,a],A)
GU/=np.maximum(W,1e-15);GV/=np.maximum(W,1e-15);print('per metre',np.percentile(np.linalg.norm(GU,axis=1),[5,50,95,100]))
G=200/32000.;GU=np.clip(GU/G,-32000,32000);GV=np.clip(GV/G,-32000,32000)
mouth=(src[cv]>0)
# --- what each muscle does
B=[];frm=[0]
for k in K:
    dv=np.concatenate([ax(m[k+'/'+p]) for p in('head','teethU','teethL','tongue')]);ds=dv.copy();ds[:len(m[k+'/smooth'])]=ax(m[k+'/smooth'])
    w=np.zeros((len(V),6),np.float32);w[:len(m[k+'/w'])]=m[k+'/w']
    if k=='jaw_half':
        j=lambda q:np.concatenate([ax(m['jaw/'+p]) for p in('head','teethU','teethL','tongue')]) if q else np.concatenate([ax(m['jaw/smooth']),ax(m['jaw/teethU']),ax(m['jaw/teethL']),ax(m['jaw/tongue'])])
        dv=dv-.5*j(1);ds=ds-.5*j(0);ln=normals(SM+.5*j(0)+ds)-.5*(N0+normals(SM+j(0)));w[:]=0
    elif k.startswith('blink') and k.endswith('half'):
        # Halfway down a lid goes round the eye, not through it.
        E_=np.array([0.028967,1.67646,0.110207]) if 'left' in k else np.array([-.029815,1.677056,.112484])
        f=np.concatenate([ax(m[k[:-5]+'/'+p]) for p in('head','teethU','teethL','tongue')]);a=V-E_;h_=a+.5*f
        ra=np.linalg.norm(a,axis=1);rb=np.linalg.norm(a+f,axis=1);rh=np.linalg.norm(h_,axis=1);dv=unit(h_)*((ra+rb)/2-rh)[:,None]*(np.linalg.norm(f,axis=1)>.0003)[:,None];dv[rh>.03]=0
        ln=np.zeros_like(dv);w[:]=0;print(k,'round the eye mm',np.abs(dv).max()*1000)
    else: ln=normals(SM+ds)-N0
    dv=dv[cv];ln=ln[cv];w=w[cv]
    on=np.where((np.linalg.norm(dv,axis=1)>.00006)|(w.max(1)>.01)|(np.linalg.norm(ln,axis=1)>.02))[0]
    b=np.zeros(len(on),[('c','<u2'),('d','<i2',3),('n','i1',3),('w','u1',6),('x','u1')]);b['c']=on;b['d']=i16(dv[on]/UN);b['n']=np.clip(np.round(ln[on]*63),-127,127);b['w']=u8(w[on]*125)
    B.append(b);frm.append(frm[-1]+len(on));
print(dict(zip(K,np.diff(frm))),frm[-1],B[0].dtype.itemsize)
# --- hair on the skin: the three corners round its root
h=open(O+'einar.hair','rb').read();many,each,_=np.frombuffer(h[:12],'<u4');q=np.frombuffer(h[12:12+many*each*6],'<i2').reshape(many,each,3)*UN+mid
root=q[:,0];tk=t[~mouth[t].any(1)];cen=P[tk].mean(1);_,near=cKDTree(cen).query(root,k=10)
best=np.full(many,9.);bi=np.zeros(many,int);bb=np.zeros((many,3))
for j in range(10):
    f=tk[near[:,j]];a,b_,c=P[f[:,0]],P[f[:,1]],P[f[:,2]];x,y,z=b_-a,c-a,root-a
    xx,xy,yy,zx,zy=[np.einsum('ij,ij->i',*p) for p in((x,x),(x,y),(y,y),(z,x),(z,y))];de=np.maximum(xx*yy-xy*xy,1e-20)
    v_=(yy*zx-xy*zy)/de;w_=(xx*zy-xy*zx)/de;br=np.clip(np.stack([1-v_-w_,v_,w_],1),0,1);br/=br.sum(1,keepdims=True)
    d=np.linalg.norm(a*br[:,:1]+b_*br[:,1:2]+c*br[:,2:]-root,axis=1);g=d<best;best[g]=d[g];bi[g]=near[g,j];bb[g]=br[g]
print('root off skin mm',np.percentile(best,[50,95,100])*1000)
rt=np.zeros(many,[('c','<u2',3),('b','u1',2)]);rt['c']=tk[bi];rt['b']=u8(bb[:,1:]*255)
names=','.join(K).encode()
out=np.array([n,len(t),len(K),frm[-1],many,len(names)],'<u4').tobytes()+i16((P-mid)/UN).tobytes()+i16(N0[cv]*32000).tobytes()+i16(np.stack([cu[:,0],1-cu[:,1]],1)*32000).tobytes()+i16(GU).tobytes()+i16(-GV).tobytes()+mouth.astype('<u2').tobytes()+t.astype('<u2').tobytes()+np.array(frm,'<u4').tobytes()+b''.join(b.tobytes() for b in B)+rt.tobytes()+names
open(O+'einar.face','wb').write(out);print('einar.face',len(out))
# --- slopes of the wrinkles, along u and down the picture
F={}
for k in 'ABCDEF':
    a=np.load(D+'fold_%s.npy'%k).reshape(1024,2,1024,2).mean((1,3))
    F[k]=((np.roll(a,-1,1)-np.roll(a,1,1))*512,(np.roll(a,-1,0)-np.roll(a,1,0))*512)
    print(k,np.percentile(np.abs(F[k]),[90,99,99.9]))
R=.5
for i,(a,b) in enumerate(('AB','CD','EF')):
    x=np.stack([F[a][0],F[a][1],F[b][0],F[b][1]],-1)/R
    x=np.sign(x)*np.sqrt(np.minimum(np.abs(x),1));x[np.abs(x)<.05]=0
    Image.fromarray(u8(np.round((x*127+128)/2)*2)).save(O+'folds_%d.png'%(i+1),compress_level=9)
# --- mouth into the pictures
import sys
if 'faces' in sys.argv:print(K);sys.exit()
S_=2048
def fill(nm,parts):
    im=np.asarray(Image.open(O+nm)).copy();cov=np.zeros((S_,S_),bool);val=np.zeros((S_,S_,im.shape[2]),np.float32)
    for f in('teethU','teethL','tongue'):
        a=parts(f);c=np.abs(np.load(D+f+'_n.npy')).max(2)>0;cov|=c;val[c]=a[c]
    dist,ix=distance_transform_edt(~cov,return_indices=True);z=(dist<4);
    if nm=='head_colour.png':
        fill.z=z&~fill.skin
    im[fill.z]=u8(val[ix[0],ix[1]][fill.z]);Image.fromarray(im).save(O+nm)
from PIL import ImageDraw
im=Image.new('L',(S_,S_));dr=ImageDraw.Draw(im);uv=m['rest/head/uv']
for a in m['rest/head/tri'].reshape(-1,3):dr.polygon([(uv[i,0]*S_,(1-uv[i,1])*S_) for i in a],fill=255)
fill.skin=distance_transform_edt(np.asarray(im)==0)<3
L=lambda f:np.load(D+f+'.npy').astype(np.float32)
srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.power(np.maximum(a,1e-6),1/2.4)-.055)
fill('head_colour.png',lambda f:np.concatenate([srgb(L(f+'_c')),np.full((S_,S_,1),.3 if 'teeth' in f else .35)],-1)*255)
fill('head_shape.png',lambda f:np.concatenate([unit(ax(L(f+'_n')*2-1))*.5+.5,np.full((S_,S_,1),1.)],-1)*255)
