# After slim.py: what has three colours as .jpg, a third as large and with nothing to be seen of it.
import numpy as np,os
from PIL import Image
O='/home/user/orion/orbs/actor/'
def save(im,name,q):im.save(O+name+'.jpg',quality=q,subsampling=0 if q>88 else 2,optimize=True)
s=Image.open(O+'head_shape.png');a=np.asarray(s)
b=np.full(a.shape[:2]+(3,),128,np.uint8);b[...,:2]=np.where(a[...,2:3]+a[...,3:]>0,a[...,:2],128);save(Image.fromarray(b),'head_shape',90)
c=np.zeros((1024,1024,3),np.uint8);c[...,0]=np.asarray(Image.fromarray(a[...,2]).resize((1024,1024),Image.BOX));c[...,1]=np.asarray(Image.fromarray(a[...,3]).resize((1024,1024),Image.BOX));save(Image.fromarray(c),'head_shine',90)
save(Image.open(O+'head_colour.png'),'head_colour',88);save(Image.open(O+'eyes.png'),'eyes',92)
for n in('hat','sweater','collar1','collar2'):
    save(Image.open(O+n+'_colour.png'),n+'_colour',86);save(Image.open(O+n+'_shape.png'),n+'_shape',90)
for n in('head_shape','head_colour','eyes')+tuple(x+y for x in('hat','sweater','collar1','collar2') for y in('_colour','_shape')):os.remove(O+n+'.png')
