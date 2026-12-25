# From which ways light can get to each corner of his skin: nine numbers a corner, smooth over the ball of ways,
# and nine more for when his eyes are shut and his mouth is open, with how far the corner has then gone.
# Reads einar.face (after pack_face.py) and out/*.npz, writes einar.seen.
import bpy,time,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
D='/home/user/scan/out/';O='/home/user/orion/orbs/actor/'
def ax(v): return np.stack([v[...,0],v[...,2],-v[...,1]],-1)
b=open(O+'einar.face','rb').read();n,f=np.frombuffer(b[:8],'<u4');P=np.frombuffer(b[24:24+n*6],'<i2').reshape(-1,3)*1e-5+np.array([0,1.6,.04]);N=np.frombuffer(b[24+n*6:24+n*12],'<i2').reshape(-1,3)/32000.
T=np.frombuffer(b[24+n*30:24+n*30+f*6],'<u2').reshape(-1,3).astype(int)
V=[P];F=[T];base=n
for k in('hat','collar1','collar2','sweater'):
    z=np.load(D+k+'.npz');v=ax(z['v']);V.append(v);F.append(z['lv'][z['tri']].reshape(-1,3)+base);base+=len(v)
V=np.concatenate(V);F=np.concatenate(F);t=time.time()
bvh=BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True);print('@tree',time.time()-t)
M=96;i=np.arange(M)+.5;y=1-2*i/M;ph=i*2.399963;r=np.sqrt(1-y*y);W=np.stack([r*np.cos(ph),y,r*np.sin(ph)],1)
def sh(d):
    x,y,z=d[...,0],d[...,1],d[...,2];return np.stack([.282095*np.ones_like(x),.488603*y,.488603*z,.488603*x,1.092548*x*y,1.092548*y*z,.315392*(3*z*z-1),1.092548*x*z,.546274*(x*x-y*y)],-1)
B=sh(W)
def carried(v,was,now):
    ax_=np.cross(was,now)[:,None];c=(was*now).sum(1)[:,None,None];return v*c+np.cross(ax_,v)+ax_*((ax_*v).sum(2,keepdims=True)/np.maximum(1+c,.05))
# what the muscles do, out of the same file
nk,nb,nh=np.frombuffer(b[8:20],'<u4');at=24+n*30+f*6;frm=np.frombuffer(b[at:at+(nk+1)*4],'<u4');at+=(nk+1)*4
be=np.frombuffer(b[at:at+nb*18],[('c','<u2'),('d','<i2',3),('n','i1',3),('w','u1',6),('x','u1')]);names=b[at+nb*18+nh*8:].decode().split(',')
def ways_of(P,N,N0):
    way=carried(np.broadcast_to(W,(n,M,3)),N0,N);V2=V.copy();V2[:n]=P;bvh=BVHTree.FromPolygons(V2.tolist(),F.tolist(),all_triangles=True)
    seen=np.ones((n,M),np.float32);
    Np=N0@W.T
    for j in range(n):
        o=Vector(P[j]+N[j]*.0015);dirs=way[j]
        for m in np.where(Np[j]>.03)[0]:
            if bvh.ray_cast(o,Vector(dirs[m]),.6)[0] is not None:seen[j,m]=0
    # and through his beard, as far as it lets it
    de=np.load(D+'dens.npy');lo=np.array([-.16,-.2,-.16])+np.array([0,1.6,.04]);G=.0025;dm=np.array(de.shape)
    for m in range(M):
        tau=np.zeros(n)
        for k in range(3,36):
            x=P+way[:,m]*(k*G);c=np.clip(((x-lo)/G).astype(int),0,dm-1);tau+=de[tuple(c.T)]*G*np.all((x>lo)&(x<lo+G*dm),1)
        seen[:,m]*=np.exp(-.35*tau)
    print('@rays',time.time()-t,flush=True)
    # below the skin: as its mirror above, so that the smooth curve does not dip at the horizon
    mir=W[None]-2*np.minimum(Np,0)[:,:,None]*N0[:,None];
    for j in range(0,n,2000):
        c=(mir[j:j+2000]@W.T).argmax(2);below=Np[j:j+2000]<=.03;s=np.take_along_axis(seen[j:j+2000],c,1);seen[j:j+2000]=np.where(below,s,seen[j:j+2000])
    C=seen@B*(4*np.pi/M);C*=np.array([1]+[.92]*3+[.75]*5)
    # as what is multiplied by 1, y, z, x, xy, yz, 3zz-1, xz, xx-yy
    C*=np.array([.282095]+[.488603]*3+[1.092548,1.092548,.315392,1.092548,.546274]);print('@',C.min(0),C.max(0),seen.mean())
    return C
C0=ways_of(P,N,N);d=np.zeros((n,3));l=np.zeros((n,3))
for k,w in(('blink_left',1),('blink_right',1),('jaw',.7),('jaw_half',.84),('lower_left',.4),('lower_right',.4),('upper_left',.4),('upper_right',.4)):
    i=names.index(k);e=be[frm[i]:frm[i+1]];np.add.at(d,e['c'],e['d']*1e-5*w);np.add.at(l,e['c'],e['n']/63.*w)
N1=N+l;N1/=np.linalg.norm(N1,axis=1,keepdims=True);C1=ways_of(P+d,N1,N);C=np.concatenate([C0,C1],1)
open(O+'einar.seen','wb').write(np.clip(np.round(C*20000),-32768,32767).astype('<i2').tobytes()+np.clip(np.round(np.linalg.norm(d,axis=1)*1e5),0,65535).astype('<u2').tobytes())
