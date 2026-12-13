import numpy as np
from PIL import Image, ImageFilter
from nb_lib import *
V,VT,F,FT=load_obj('/home/user/work/meshes/spot.obj')
N=1024
pos,tid=bake_positions(V,VT,F,FT,N)
np.save('/home/user/work/nb/pos.npy',pos); np.save('/home/user/work/nb/tid.npy',tid)
m=tid>=0
rng=np.random.default_rng(3)
# spots: sum of a few smooth 3D bumps
centers=rng.uniform([-.5,-.4,-.4],[.5,.7,1.0],(26,3)); rad=rng.uniform(.12,.22,26)
d=np.full((N,N),9.)
for c,r in zip(centers,rad):
    d=np.minimum(d,np.linalg.norm(pos-c,axis=2)/r)
warp=.15*np.sin(pos[...,0]*17)*np.sin(pos[...,1]*13+pos[...,2]*11)
spot=(d+warp)<1
col=np.zeros((N,N,3)); col[:]=[0.95,0.93,0.88]
col[spot]=[0.12,0.11,0.11]
snout=pos[...,2]< -0.50; col[snout&~spot]=[0.93,0.62,0.62]; col[pos[...,2]<-0.50]=[0.93,0.62,0.62]
col[pos[...,1]< -0.62]=[0.25,0.22,0.2]
col[pos[...,1]>0.80]=[0.9,0.85,0.7]
img=np.full((N,N,3),0.5); img[m]=col[m]
im=Image.fromarray((img*255).astype(np.uint8))
# 4px padding so filtering doesn't bleed grey
mask=Image.fromarray((m*255).astype(np.uint8))
pad=im.filter(ImageFilter.MaxFilter(9)); grow=mask.filter(ImageFilter.MaxFilter(9))
out=Image.composite(im,Image.composite(pad,im,grow),mask)
out.save('/home/user/work/nb/spot_base.png')
Image.fromarray((m*255).astype(np.uint8)).save('/home/user/work/nb/spot_mask.png')
print(m.mean())
