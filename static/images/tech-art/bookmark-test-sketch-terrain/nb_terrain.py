"""Rebuild a height field from depth (+ optional normals) images and render it.
usage: nb_terrain.py outname sat.png depth.png [normals.png]"""
import sys, numpy as np
from PIL import Image
sys.path.insert(0,'/home/user/work/scripts')
from nb_lib import raster, look_at
G=256
def load(p, gray=False):
    im=Image.open(p).convert('L' if gray else 'RGB').resize((G,G),Image.LANCZOS); return np.asarray(im,float)/255
out, satp, depp = sys.argv[1:4]; norp = sys.argv[4] if len(sys.argv)>4 else None
sat=load(satp); dep=load(depp,True)
H=dep.copy()                      # white = high (we asked for that)
if norp:
    n=load(norp)*2-1; nz=np.clip(n[...,2],0.2,1)
    p=-n[...,0]/nz; q=n[...,1]/nz   # dz/dx, dz/dy (image y down, normal green up)
    # Frankot-Chellappa integration
    wx=np.fft.fftfreq(G)*2*np.pi; wy=np.fft.fftfreq(G)*2*np.pi; WX,WY=np.meshgrid(wx,wy)
    den=WX**2+WY**2; den[0,0]=1
    Z=np.real(np.fft.ifft2((-1j*WX*np.fft.fft2(p)-1j*WY*np.fft.fft2(q))/den))
    Z=(Z-Z.min())/(np.ptp(Z)+1e-9)
    # fuse: low frequencies from depth, high from normals
    from PIL import ImageFilter
    blur=lambda a,r: np.asarray(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),float)/255
    H=blur(dep,6)+ (Z-blur(Z,6))*1.0
np.save(f'/home/user/work/nb/terrain/{out}_H.npy',H)
# render heightfield
def render_hf(H, col, eye, target=(0,0,0), W=900, Hh=520, fov=40, scale=0.25):
    g=H.shape[0]; xs=np.linspace(-1,1,g); X,Y=np.meshgrid(xs,xs)
    V=np.stack([X, H*scale*2, Y],-1).reshape(-1,3)
    idx=np.arange(g*g).reshape(g,g)
    a=idx[:-1,:-1].ravel(); b=idx[:-1,1:].ravel(); c=idx[1:,:-1].ravel(); d=idx[1:,1:].ravel()
    F=np.concatenate([np.stack([a,c,b],1),np.stack([b,c,d],1)])
    C=col.reshape(-1,3)
    eye,r,u,f=look_at(eye,target); rel=V-eye; x=rel@r; y=rel@u; z=rel@f; s=1/np.tan(np.radians(fov)/2)
    px=np.stack([(x/z*s*Hh/W+1)*W/2,(1-y/z*s)*Hh/2],1)
    img=np.zeros((Hh,W,3)); img[:]=[0.08,0.09,0.13]; dep=np.full((Hh,W),np.inf)
    nrm=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)+1e-12
    nrm*=np.sign(nrm[:,1:2]+1e-9)
    L=np.array([.5,.8,.3]); L/=np.linalg.norm(L)
    T=px[F]; Z=z[F]
    def cb(i,xs_,ys_,w0,w1,w2):
        zz=1/(w0/Z[i,0]+w1/Z[i,1]+w2/Z[i,2]); m=zz<dep[ys_,xs_]
        if not m.any(): return
        xs_,ys_,w0,w1,w2,zz=xs_[m],ys_[m],w0[m],w1[m],w2[m],zz[m]
        cc=(w0[:,None]*C[F[i,0]]+w1[:,None]*C[F[i,1]]+w2[:,None]*C[F[i,2]])
        img[ys_,xs_]=cc*(.45+.75*max(nrm[i]@L,0)); dep[ys_,xs_]=zz
    raster(T,W,Hh,cb)
    return Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8))
render_hf(H,sat,(0.0,1.25,2.1),target=(0,0.05,0)).save(f'/home/user/work/nb/terrain/{out}_3d.png')
render_hf(H,sat,(1.9,1.0,-1.3),target=(0,0.05,0)).save(f'/home/user/work/nb/terrain/{out}_3d_b.png')
print('H range', H.min(), H.max())
