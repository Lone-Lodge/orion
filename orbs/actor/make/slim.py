# Last of all: the pictures of the skin as small as they can be. The way the skin faces is kept as how steep it is along the
# picture (as the wrinkles are), roughness and shine lie beside it, and what no face uses is empty. Clothes at half size.
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
O='/home/user/orion/orbs/actor/';S=2048
b=open(O+'einar.face','rb').read();n,f=np.frombuffer(b[:8],'<u4')
g=lambda a,t,k:np.frombuffer(b[24+n*a:24+n*a+n*k*2],t).reshape(-1,k).astype(np.float64)
N=g(6,'<i2',3);uv=g(12,'<i2',2)/32000*S;GU=g(16,'<i2',3)/32000*200;GV=g(22,'<i2',3)/32000*200;T=np.frombuffer(b[24+n*30:24+n*30+f*6],'<u2').reshape(-1,3).astype(int)
at=np.zeros((S,S,3),np.float32);tri=np.full((S,S),-1,np.int32)
for i,t in enumerate(T):
    a,c,d=uv[t];x0,y0=np.floor(uv[t].min(0)-.5).astype(int);x1,y1=np.ceil(uv[t].max(0)+.5).astype(int);x0=max(x0,0);y0=max(y0,0);x1=min(x1,S-1);y1=min(y1,S-1)
    D=(c[0]-a[0])*(d[1]-a[1])-(d[0]-a[0])*(c[1]-a[1])
    if abs(D)<1e-9 or x1<x0 or y1<y0:continue
    X,Y=np.meshgrid(np.arange(x0,x1+1)+.5-a[0],np.arange(y0,y1+1)+.5-a[1]);u=(X*(d[1]-a[1])-Y*(d[0]-a[0]))/D;v=(Y*(c[0]-a[0])-X*(c[1]-a[1]))/D
    m=(u>=-.001)&(v>=-.001)&(u+v<=1.001);yy=Y[m]+a[1]-.5;xx=X[m]+a[0]-.5;yy=np.round(yy).astype(int);xx=np.round(xx).astype(int);tri[yy,xx]=i;at[yy,xx]=np.stack([1-u[m]-v[m],u[m],v[m]],-1)
on=tri>=0;w=at[on];q=T[tri[on]];mixd=lambda A:(A[q]*w[:,:,None]).sum(1)
W=mixd(N);W/=np.linalg.norm(W,axis=1,keepdims=True);U=mixd(GU);V=mixd(GV)
sh=np.asarray(Image.open(O+'head_shape.png')).astype(np.float64);co=np.asarray(Image.open(O+'head_colour.png'));se=np.asarray(Image.open(O+'head_shelter.png'))
m=sh[on][:,:3]/255*2-1;m/=np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-6);d=np.maximum((m*W).sum(1,keepdims=True),.35);r=W-m/d
r-=W*(r*W).sum(1,keepdims=True)
uu=(U*U).sum(1);vv=(V*V).sum(1);uvd=(U*V).sum(1);ru=(r*U).sum(1);rv=(r*V).sum(1);de=np.maximum(uu*vv-uvd**2,1e-4)
h=np.stack([(ru*vv-rv*uvd)/de,(rv*uu-ru*uvd)/de],1);print('steep',np.percentile(np.abs(h),[50,90,99,99.9]))
c=np.sign(h)*np.sqrt(np.minimum(np.abs(h)/1.5,1))*127+128
far,ix=distance_transform_edt(~on,return_indices=True);near=far<5
def out(name,val,levels):
    im=np.zeros((S,S,val.shape[1]),np.float32);im[on]=val;im[near]=im[ix[0],ix[1]][near]
    for k,l in enumerate(levels):im[...,k]=np.round(im[...,k]/l)*l
    im[~near]=0;im=np.clip(im,0,255).astype(np.uint8);Image.fromarray(im).save(O+name,compress_level=9);return im
rough=co[on][:,3:].astype(np.float64);spec=sh[on][:,3:]
out('head_colour.png',co[on][:,:3].astype(np.float64),(4,4,4))
out('head_shape.png',np.concatenate([c,rough,spec],1),(6,6,16,32))
def small(name,s,l):
    im=Image.open(O+name);im=im.resize((s,s),Image.BOX);a=np.asarray(im).astype(np.float32);a=np.clip(np.round(a/l)*l,0,255).astype(np.uint8)[...,:3];Image.fromarray(a).save(O+name,compress_level=9)
s4=np.asarray(Image.open(O+'head_shelter.png').resize((1024,1024),Image.BOX)).astype(np.float32);k=np.asarray(Image.fromarray(near).resize((1024,1024),Image.BOX)) if 0 else near[::2,::2]|near[1::2,1::2]
s4=np.round(s4/4)*4;s4[~k]=0;Image.fromarray(np.clip(s4,0,255).astype(np.uint8)).save(O+'head_shelter.png',compress_level=9)
for c_ in('hat','sweater','collar1','collar2'):
    z=1024 if c_=='hat' else 512
    small(c_+'_colour.png',z,4);small(c_+'_shape.png',z,6)
