# Re-implementation (not pixelcore's code) of the idea: 2.5D G-buffer -> computed light + depth-offset shadows -> palette snap with ordered dither
import numpy as np, math
from PIL import Image
W,H=320,180
def scene(ox=0):
    """layers: albedo(sRGB 0..1), normal xyz, depth z (0 near .. 1 far). ox = camera pan in px (world anchored)"""
    X=np.arange(W)[None,:]+ox; Y=np.arange(H)[:,None]
    X=np.broadcast_to(X,(H,W)).astype(float); Y=np.broadcast_to(Y,(H,W)).astype(float)
    alb=np.zeros((H,W,3)); nrm=np.zeros((H,W,3)); nrm[...,2]=1; z=np.ones((H,W))
    # sky
    alb[:]=np.array([0.55,0.68,0.85]); z[:]=1.0
    # far hills (parallax would shift slower; keep simple: same pan)
    hill=110+18*np.sin(X/37)+9*np.sin(X/13)
    m=Y>hill; alb[m]=[0.35,0.45,0.42]; z[m]=0.8
    # back wall with bricks
    m=(Y>60)&(Y<150)&(X>60)&(X<260)
    brick=((np.floor(Y/6)%2==0)^(np.floor((X+3*(np.floor(Y/6)%2))/12)%2==0))
    alb[m]=np.where(brick[m][:,None],[0.62,0.40,0.30],[0.56,0.36,0.27]); z[m]=0.5
    joint=m&((Y%6<1)|(((X+6*(np.floor(Y/6)%2))%12)<1)); alb[joint]=[0.30,0.22,0.20]
    # round pillar in front of wall (normal from cylinder)
    cx=130; r=14; m=(np.abs(X-cx)<r)&(Y>50)&(Y<150)
    u=(X-cx)/r; alb[m]=[0.70,0.70,0.66]; nrm[m]=np.stack([u[m],np.zeros(m.sum()),np.sqrt(np.clip(1-u[m]**2,0,1))],-1); z[m]=0.3
    # box (crate) with lit top
    m=(X>190)&(X<230)&(Y>120)&(Y<150); alb[m]=[0.66,0.50,0.25]; z[m]=0.32
    mt=(X>190)&(X<230)&(Y>114)&(Y<=120); alb[mt]=[0.74,0.58,0.30]; nrm[mt]=[0,0.8,0.6]; z[mt]=0.32
    # floor
    m=Y>=150; alb[m]=[0.45,0.42,0.38]; nrm[m]=[0,0.9,0.44]; z[m]=0.35+ (180-Y[m])/30*0.3
    return alb,nrm,z
def lin(c): return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def enc(c): c=np.clip(c,0,1); return np.where(c<=0.0031308,c*12.92,1.055*c**(1/2.4)-0.055)
def light(alb,nrm,z,sun_deg=35,shadow_len=120,steps=48):
    a=math.radians(sun_deg); L=np.array([math.cos(a)*0.8,math.sin(a)*0.8,0.6]); L/=np.linalg.norm(L)
    lam=np.clip((nrm*L).sum(-1),0,1)
    # depth-offset screen-space shadow: march toward light in screen space (y down => light up = -y)
    d=np.array([L[0],-L[1]]); d/=np.linalg.norm(d)
    vis=np.ones((H,W)); Ys,Xs=np.mgrid[0:H,0:W]
    for i in range(1,steps+1):
        t=i*1.0 if i<=8 else 8+(i-8)*2.5
        xs=np.clip((Xs+d[0]*t).round().astype(int),0,W-1); ys=np.clip((Ys+d[1]*t).round().astype(int),0,H-1)
        zo=z[ys,xs]; occ=(zo<z-0.02)&((z-zo)*shadow_len>=t-1)
        vis=np.minimum(vis,np.where(occ,0.0,1.0))
    vis[z>=1]=1
    key=np.array([1.0,0.92,0.78])*1.6; amb=np.array([0.35,0.42,0.6])*0.55
    hdr=lin(alb)*(amb+key*(lam*vis)[...,None])
    return enc(hdr), vis
# palette: ramps
def ramp(c0,c1,n): return [tuple(np.array(c0)+(np.array(c1)-c0)*k/(n-1)) for k in range(n)]
PAL=np.array(ramp([.10,.12,.20],[.75,.85,1.0],6)+ramp([.12,.08,.07],[.95,.70,.50],7)+ramp([.10,.14,.12],[.65,.78,.60],5)+ramp([.15,.14,.13],[.95,.93,.88],6))
def oklab(c):
    c=lin(c); l=np.cbrt(c@np.array([[0.4122214708,0.2119034982,0.0883024619],[0.5363325363,0.6806995451,0.2817188376],[0.0514459929,0.1073969566,0.6299787005]]))
    return l@np.array([[0.2104542553,1.9779984951,0.0259040371],[0.7936177850,-2.4285922050,0.7827717662],[-0.0040720468,0.4505937099,-0.8086757660]])
PL=oklab(PAL)
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
def snap(img, ox=0, dither=1.0, anchor='world', space='oklab'):
    flat=img.reshape(-1,3)
    if space=='rgb':
        d=((flat[:,None,:]-PAL[None])**2).sum(-1); return PAL[d.argmin(1)].reshape(img.shape)
    q=oklab(flat); w=np.array([1,4,4])
    d=(((q[:,None,:]-PL[None])*w)**2).sum(-1); o=np.argsort(d,1); i1=o[:,0]; i2=o[:,1]
    a=PL[i1]; b=PL[i2]; ab=(b-a)*w; t=np.clip((((q-a)*w)*ab).sum(-1)/np.maximum((ab*ab).sum(-1),1e-9),0,0.5)
    far=np.sqrt((ab*ab).sum(-1))>0.25; t[far]=0
    p=np.maximum(0,0.5-(0.5-t)/max(dither,1e-6))
    Ys,Xs=np.mgrid[0:H,0:W]; gx=Xs+ox if anchor=='world' else Xs
    thr=B4[Ys%4, gx.astype(int)%4].reshape(-1)
    idx=np.where(p>thr,i2,i1)
    return PAL[idx].reshape(img.shape)
def save(a,name,s=3): Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).resize((W*s,H*s),Image.NEAREST).save(name)
if __name__=='__main__':
    alb,n,z=scene(); lit,vis=light(alb,n,z)
    flat=enc(lin(alb)*1.0)
    save(alb,'albedo.png'); save(lit,'lit.png'); save(snap(lit),'snap_dither.png'); save(snap(lit,space='rgb'),'snap_rgb.png'); save(snap(lit,dither=0),'snap_hard.png')
    print('shadow px share',(vis<1).mean())
    # crawl test: pan camera by 1..8 px; compare with previous frame shifted back
    for anchor in ['world','screen']:
        diffs=[]
        prev=None
        for ox in range(0,9):
            a,nn,zz=scene(ox); im,_=light(a,nn,zz); s=snap(im,ox=ox,anchor=anchor)
            if prev is not None:
                d=np.any(np.abs(s[:,:-1]-prev[:,1:])>1e-6,-1)   # same world pixel should keep colour
                diffs.append(d.mean())
            prev=s
        print(anchor,'changed share per 1px pan',np.mean(diffs))
