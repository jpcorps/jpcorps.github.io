import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

def mesh_arrays(tris):
    Ps=[];Is=[];off=0
    for t in tris:
        P=np.array(t['P'],dtype=np.float32).reshape(-1,3); I=np.array(t['I'],dtype=np.int64).reshape(-1,3)
        Ps.append(P); Is.append(I+off); off+=len(P)
    return np.vstack(Ps), np.vstack(Is)

def draw(ax, tris, view='side', color=(0.62,0.70,0.85), shift=np.zeros(3), alpha=1.0, light=np.array([0.4,0.6,0.7])):
    P,I=mesh_arrays(tris); P=P+shift
    if view=='side':   # look from +X: screen x = z, y = y, depth = x
        X,Y,D=P[:,2],P[:,1],P[:,0]
    elif view=='front': # look from +Z (character faces +Z): screen x = -x, depth = z
        X,Y,D=-P[:,0],P[:,1],P[:,2]
    elif view=='three': # 3/4
        a=np.radians(35); x=P[:,0]*np.cos(a)+P[:,2]*np.sin(a); z=-P[:,0]*np.sin(a)+P[:,2]*np.cos(a)
        X,Y,D=z*0+(-x), P[:,1], z
        X=-(P[:,0]*np.cos(a)-P[:,2]*np.sin(a)); D=P[:,0]*np.sin(a)+P[:,2]*np.cos(a)
    tri=I
    v0,v1,v2=P[tri[:,0]],P[tri[:,1]],P[tri[:,2]]
    n=np.cross(v1-v0,v2-v0); nl=np.linalg.norm(n,axis=1)+1e-12; n/=nl[:,None]
    if view=='side': vd=np.array([1,0,0])
    elif view=='front': vd=np.array([0,0,1])
    else: a=np.radians(35); vd=np.array([np.sin(a),0,np.cos(a)])
    shade=np.abs(n@ (light/np.linalg.norm(light)))*0.75+0.25
    depth=(D[tri[:,0]]+D[tri[:,1]]+D[tri[:,2]])/3
    order=np.argsort(depth)
    polys=np.stack([np.stack([X[tri[:,k]],Y[tri[:,k]]],1) for k in range(3)],1)[order]
    col=np.clip(np.array(color)[None,:]*shade[order,None],0,1)
    pc=PolyCollection(polys,facecolors=np.concatenate([col,np.full((len(col),1),alpha)],1),edgecolors='none',antialiased=False)
    ax.add_collection(pc)
    return X.min(),X.max(),Y.min(),Y.max()

def setup(ax, xlim, ylim):
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect('equal'); ax.axis('off')
