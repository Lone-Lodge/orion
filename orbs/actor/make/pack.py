# out/*.np* -> orbs/actor/einar.head, einar.hair and pictures
import numpy as np,sys,os
from PIL import Image
D='/home/user/scan/out/';O='/home/user/orion/orbs/actor/';os.makedirs(O,exist_ok=True)
def ax(v): return np.stack([v[...,0],v[...,2],-v[...,1]],-1)
mid=np.array([0,1.6,0.04],np.float32);UN=1/100000
def i16(a): return np.clip(np.round(a),-32768,32767).astype('<i2')
def srgb(a): return np.where(a<=.0031308,a*12.92,1.055*np.power(np.maximum(a,1e-6),1/2.4)-.055)
def u8(a): return np.clip(np.round(a*255),0,255).astype(np.uint8)
def rs(a,S):
    n=a.shape[0]
    if n==S:return a
    if n>S: k=n//S;return a[:n//k*k,:n//k*k].reshape(S,k,S,k,-1).mean((1,3))
    k=S//n
    return np.stack([np.asarray(Image.fromarray(a[...,i].astype(np.float32)).resize((S,S),Image.BICUBIC)) for i in range(a.shape[2])],-1)
vs=np.load(D+'vshel.npz') if os.path.exists(D+'vshel.npz') else None
bent=np.load(D+'bent.npz')
def shelter(ao,b):
    # b=∫V cos(.5+.5d)/pi ; way = 2b-ao
    w=2*b-ao[...,None] if b.ndim==ao.ndim+1 else 2*b-ao
    w=ax(w);n=np.linalg.norm(w,axis=-1,keepdims=True);return w/np.maximum(n,1e-5)
def mesh(f,uvflip=True,crop=None):
    z=np.load(D+f+'.npz');v=ax(z['v'])-mid;lv=z['lv'];uv=z['uv'];n=ax(z['n']);tri=z['tri']
    key=np.concatenate([lv[:,None].astype(np.float64),np.round(uv*32000)],1)
    _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
    N=len(first);nn=np.zeros((len(v),3));np.add.at(nn,lv,n);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
    p=v[lv[first]];no=nn[lv[first]];t=inv[tri].reshape(-1,3);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
    u=uv[first].copy();u[:,1]=1-u[:,1]
    sh=np.zeros((N,4));sh[:,:3]=no;sh[:,3]=1
    if vs is not None and f+'/a' in vs:
        a=vs[f+'/a'];w=shelter(a[:,None][:,0],vs[f+'/b']);sh[:,:3]=w[lv[first]];sh[:,3]=a[lv[first]]
    return p,no,u,t,sh
def write(f,parts):
    b=np.array([len(parts)],'<u4').tobytes()
    for p,no,u,t,sh in parts:
        b+=np.array([len(p),len(t)],'<u4').tobytes()+i16(p/UN).tobytes()+i16(no*32000).tobytes()+i16(u*32000).tobytes()+i16(np.concatenate([sh[:,:3],sh[:,3:]],1)*32000).tobytes()+t.astype('<u4').tobytes()
    open(O+f,'wb').write(b);print(f,len(b),[ (len(p[0]),len(p[3])) for p in parts])
def pics(name,c,n,a4c,a4n,S):
    Image.fromarray(np.concatenate([u8(srgb(rs(c,S).astype(np.float32))),u8(rs(a4c,S)[...,:1])],-1)).save(O+name+'_colour.png')
    q=ax(rs(n,S).astype(np.float32)*2-1);q/=np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1e-6)
    Image.fromarray(np.concatenate([u8(q*.5+.5),u8(rs(a4n,S)[...,:1])],-1)).save(O+name+'_shape.png')
L=lambda f:np.load(D+f+'.npy').astype(np.float32)
S=2048
pics('head',L('head_c'),L('head_n'),L('head_r'),np.clip(L('head_s')*2,0,1),S)
ao=bent['ao'].astype(np.float32);w=shelter(ao[...,0],bent['b'].astype(np.float32))
Image.fromarray(np.concatenate([u8(w*.5+.5),u8(ao[...,:1])],-1)).save(O+'head_shelter.png')
cloth=[c for c in ('hat','sweater','collar1','collar2','jacket') if os.path.exists(D+c+'_c.npy')]
for c in cloth:
    n=L(c+'_n')*2-1;R=np.load(D+c+'.npz')['R'];Q=np.linalg.inv(R[:3,:3]);n=n@Q;n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-6)
    o=np.ones((4,4,1),np.float32);pics(c,L(c+'_c'),n*.5+.5,o,o,1024)
for s in 'LR':
    pass
e=np.concatenate([np.asarray(Image.open(D+'eye%s.png'%s).convert('RGB')) for s in 'LR'],1);Image.fromarray(e).save(O+'eyes.png')
# --- hair
h=np.load(D+'hair.npz');tex=np.asarray(Image.open('/home/user/scan/einar/textures/einar.hair.color.tif').convert('L')).astype(np.float32)/255
dirt=np.asarray(Image.open('/home/user/scan/einar/textures/face/einar.beard.dirt.tif').convert('L')).astype(np.float32)/255
print('tex',tex.mean(),dirt.mean())
from scipy.ndimage import gaussian_filter
LK=gaussian_filter(np.random.default_rng(5).random((1024,1024)).astype(np.float32),4,mode='wrap');LK=(LK-LK.mean())/LK.std()   # locks: some millimetres across
P=10;pts=[];val=[];dr=[];kind=[];wide=[];rng=np.random.default_rng(3)
def samp(t,uv): return t[np.clip(((1-uv[:,1])*t.shape[0]).astype(int),0,t.shape[0]-1),np.clip((uv[:,0]*t.shape[1]).astype(int),0,t.shape[1]-1)]
for n in ['beard','beard.messy','mustache','mustache.messy','eyebrows','eyelashes','hair','hair.messy','hair_ears','hair_nose']:
    p=ax(h[n+'/p'])-mid;k=h[n+'/k'];uv=h[n+'/uv'];st=np.concatenate([[0],np.cumsum(k)])
    q=np.empty((len(k),P,3),np.float32)
    for L_ in np.unique(k):
        i=np.where(k==L_)[0];a=p[st[i][:,None]+np.arange(L_)]
        if L_==1:q[i]=a;continue
        x=np.linspace(0,L_-1,P);j=np.minimum(x.astype(int),L_-2);f=(x-j)[None,:,None];q[i]=a[:,j]*(1-f)+a[:,j+1]*f
    len_=np.linalg.norm(np.diff(q,axis=1),axis=2).sum(1);ok=len_>.0008
    pts.append(q[ok]);m=ok.sum();val.append(np.clip((rng.random(m)+2*samp(tex,uv[ok])-1)-.32*np.clip(samp(LK,uv[ok])+.1,0,1),0,1) if n!='eyelashes' else rng.random(m));dr.append(samp(dirt,uv[ok]))
    kind.append(np.full(m,1 if n=='eyelashes' else 0 if 'hair' in n else 2 if 'brow' in n else 3))
    print(n,m,'len',len_[ok].mean(),'val',val[-1].mean())
q=np.concatenate(pts);val=np.concatenate(val);dr=np.concatenate(dr);kind=np.concatenate(kind)
np.savez(D+'strands.npz',q=q,val=val,dr=dr,kind=kind)
# shelter: how much hair and head there is on the way out, in 26 ways
G=.0025;lo=np.array([-.16,-.2,-.16]);dim=np.array([128,152,128])
dens=np.zeros(dim,np.float32)
def cell(p): return np.clip(((p-lo)/G).astype(int),0,dim-1)
c=cell(q.reshape(-1,3));seg=np.linalg.norm(q[:,1:]-q[:,:-1],axis=2);seg=np.concatenate([seg,seg[:,-1:]],1).ravel()*.9
np.add.at(dens,tuple(c.T),seg*1.0e-4/G**3*0.8)   # optical depth per metre: n*len*width/volume
np.save(D+'dens.npy',dens)
hard=np.zeros(dim,bool)
for f in ['head']+[x for x in cloth ]:
    z=np.load(D+f+'.npz');v=ax(z['v'])-mid;t=z['lv'][z['tri']].reshape(-1,3)
    for a in np.linspace(0,1,5):
        for b in np.linspace(0,1-a,4):
            x=v[t[:,0]]*(1-a-b)+v[t[:,1]]*a+v[t[:,2]]*b;x=x[np.all((x>lo)&(x<lo+G*dim),1)];hard[tuple(cell(x).T)]=True
dirs=np.array([(x,y,z) for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1) if x or y or z],float);dirs/=np.linalg.norm(dirs,axis=1,keepdims=True)
def look_out(p,start=2,solid=True):
    V=np.zeros((len(p),len(dirs)),np.float32)
    for di,d in enumerate(dirs):
        tau=np.zeros(len(p));blk=np.zeros(len(p),bool)
        for st_ in range(1,60):
            x=p+d*(st_*G+.0008);inn=np.all((x>lo)&(x<lo+G*dim),1);cc=cell(x);tau+=dens[tuple(cc.T)]*G*inn
            if st_>=start: blk|=hard[tuple(cc.T)]&inn
        V[:,di]=np.exp(-tau)*(~blk)
    return V
parts=[mesh('corneaL'),mesh('corneaR')]
for c in cloth:
    P_=mesh(c);p,no=P_[0],P_[1];V=look_out(p+no*.002,3);cs=np.maximum(no@dirs.T,0);a=(V*cs).sum(1)/cs.sum(1);w=(V*cs)@dirs;w/=np.maximum(np.linalg.norm(w,axis=1,keepdims=True),1e-5)
    P_[4][:,:3]=np.where(a[:,None]>.02,w,no);P_[4][:,3]=a;parts.append(P_);print(c,'open',a.mean())
write('einar.head',parts)
sel=[2,8];sh=[]
for s in sel:
    p=q[:,s];V=np.zeros((len(p),len(dirs)),np.float32)
    for di,d in enumerate(dirs):
        tau=np.zeros(len(p));blk=np.zeros(len(p),bool)
        for st_ in range(1,36):
            r=st_*G*1.0+.0008;x=p+d*r;inn=np.all((x>lo)&(x<lo+G*dim),1);cc=cell(x);tau+=dens[tuple(cc.T)]*G*inn
            if st_>1: blk|=hard[tuple(cc.T)]&inn
        V[:,di]=np.exp(-tau)*(~blk)
    a=V.mean(1);w=V@dirs;w/=np.maximum(np.linalg.norm(w,axis=1,keepdims=True),1e-5);sh.append(np.concatenate([w,a[:,None]],1));print('shelter',s,a.mean(),np.percentile(a,[5,50,95]))
order=rng.permutation(len(q))
# lashes and brows first: they are always all drawn
order=np.concatenate([order[np.isin(kind[order],[1,2])],order[~np.isin(kind[order],[1,2])]])
b=np.array([len(q),P,int(np.isin(kind,[1,2]).sum())],'<u4').tobytes()+i16(q[order]/UN).tobytes()+u8(np.stack([val,dr,kind/3],1)[order]).tobytes()+u8(np.concatenate([sh[0][:,:3]*.5+.5,sh[0][:,3:],sh[1][:,:3]*.5+.5,sh[1][:,3:]],1)[order]).tobytes()
open(O+'einar.hair','wb').write(b);print('hair',len(q),len(b))
os.system('ls -la '+O)
