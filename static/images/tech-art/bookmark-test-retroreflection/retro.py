import numpy as np, json, sys
from PIL import Image, ImageDraw
W,H=480,300
def render(light, retro=True, n=60.0, kr=6.0):
    cam=np.array([0.,0.,0.])
    ys,xs=np.mgrid[0:H,0:W]
    d=np.stack([(xs-W/2)/W*1.2,-(ys-H/2)/W*1.2,-np.ones_like(xs,dtype=float)],-1)
    d/=np.linalg.norm(d,axis=-1,keepdims=True)
    t_best=np.full((H,W),np.inf); N=np.zeros((H,W,3)); mat=np.zeros((H,W),int)
    # ground y=-1.2
    t=np.where(d[...,1]<-1e-4,-1.2/np.minimum(d[...,1],-1e-4),np.inf)
    m=t<t_best; t_best[m]=t[m]; N[m]=[0,1,0]; mat[m]=1
    # sign: square plane at z=-12, x in[1.2,2.8], y in[-0.2,1.4], normal facing +z
    t=-12/d[...,2]; p=d*t[...,None]
    m=(p[...,0]>1.2)&(p[...,0]<2.8)&(p[...,1]>-0.2)&(p[...,1]<1.4)&(t<t_best)
    t_best[m]=t[m]; N[m]=[0,0,1]; mat[m]=2
    # pole
    m=(p[...,0]>1.95)&(p[...,0]<2.05)&(p[...,1]<-0.2)&(p[...,1]>-1.2)&(t<t_best); t_best[m]=t[m]; N[m]=[0,0,1]; mat[m]=1
    # eyes: two small spheres at z=-9, x=-1.6/-1.3, y=-0.6
    for cx in (-2.0,-1.6):
        c=np.array([cx,-0.7,-11.0]); r=0.12
        b=(d*c).sum(-1); disc=b*b-(c@c-r*r)
        tt=np.where(disc>0,b-np.sqrt(np.maximum(disc,0)),np.inf)
        m=(tt>0)&(tt<t_best); t_best[m]=tt[m]
        pp=d*tt[...,None]; nn=(pp-c)/r; N[m]=nn[m]; mat[m]=3
    P=d*np.where(np.isfinite(t_best),t_best,0)[...,None]
    Lv=light-P; dist2=(Lv**2).sum(-1); L=Lv/np.sqrt(dist2)[...,None]
    V=-d
    ndl=np.clip((N*L).sum(-1),0,None); vdl=np.clip((V*L).sum(-1),0,None)
    I=60.0/dist2
    alb=np.select([mat==1,mat==2,mat==3],[0.08,0.5,0.15],0)
    col=np.zeros((H,W,3))
    base=np.select([mat==1,mat==2,mat==3],[0,0,0],0)
    tint=np.zeros((H,W,3)); tint[mat==1]=[1,1,1]; tint[mat==2]=[1.0,0.85,0.1]; tint[mat==3]=[0.6,1.0,0.5]
    diff=alb*ndl*I
    col=tint*diff[...,None]
    if retro:
        rmask=(mat==2)|((mat==3)&((N*V).sum(-1)>0.6))
        r=kr*np.power(vdl,n)*I*rmask
        col+=tint*r[...,None]
    col+=0.004
    col=col/(1+col)
    img=(np.clip(col,0,1)**(1/2.2)*255).astype(np.uint8)
    return img, mat
def sign_mean(img,mat): return float(img[mat==2].mean())
