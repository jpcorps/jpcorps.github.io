import sys, numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0,'/home/user/work/scripts')
from nb_lib import *
name=sys.argv[1]
N=1024
raw=Image.open(f'/home/user/work/nb/{name}_raw.png').convert('RGB').resize((N,N),Image.LANCZOS)
raw.save(f'/home/user/work/nb/{name}_tex.png')
a=np.asarray(raw,float)/255
mask=np.asarray(Image.open('/home/user/work/nb/spot_mask.png'))>0
grey=np.abs(a-a[5:40,5:40].reshape(-1,3).mean(0)).sum(2)<0.08   # background colour sampled top-left
painted=~grey
inner=np.asarray(Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.MinFilter(9)))>0
outer=np.asarray(Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)))>0
print('island texels painted (inner, 4px in):', round(painted[inner].mean()*100,1),'%')
print('paint outside islands (beyond 4px):', round(painted[~outer].mean()*100,2),'% of background')
# overlay image: red = painted outside islands, blue = island left unpainted
ov=a.copy(); ov[painted&~outer]=[1,0,0]; ov[inner&~painted]=[0,.3,1]
Image.fromarray((ov*255).astype(np.uint8)).save(f'/home/user/work/nb/{name}_overlay.png')
# seam check: compare colours on both sides of UV seams via 3D position
pos=np.load('/home/user/work/nb/pos.npy'); tid=np.load('/home/user/work/nb/tid.npy')
V,VT,F,FT=load_obj('/home/user/work/meshes/spot.obj')
# seam edges: mesh edge whose two faces use different uv indices
from collections import defaultdict
ed=defaultdict(list)
for fi,(f,ft) in enumerate(zip(F,FT)):
    for k in range(3):
        a0,b0=f[k],f[(k+1)%3]; ua,ub=ft[k],ft[(k+1)%3]
        key=(min(a0,b0),max(a0,b0)); ed[key].append((ua,ub) if a0<b0 else (ub,ua))
diffs=[]; base=np.asarray(Image.open('/home/user/work/nb/spot_base.png').convert('RGB'),float)/255; bd=[]
def samp(img,uv):
    x=np.clip((uv[0]*N).astype(int),0,N-1); y=np.clip(((1-uv[1])*N).astype(int),0,N-1); return img[y,x]
for key,l in ed.items():
    if len(l)==2 and l[0]!=l[1]:
        for t in np.linspace(.2,.8,4):
            # step 3px inward is hard; sample on the edge itself
            u1=VT[l[0][0]]*(1-t)+VT[l[0][1]]*t; u2=VT[l[1][0]]*(1-t)+VT[l[1][1]]*t
            diffs.append(np.abs(samp(a,u1)-samp(a,u2)).mean()); bd.append(np.abs(samp(base,u1)-samp(base,u2)).mean())
print('seam colour jump (mean abs, 0-1): result', round(float(np.mean(diffs)),3),' base', round(float(np.mean(bd)),3), ' n', len(diffs))
