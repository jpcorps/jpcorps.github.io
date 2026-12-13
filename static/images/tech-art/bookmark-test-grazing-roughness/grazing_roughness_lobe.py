import numpy as np, json
from grazing_roughness_render import schlick, smith_g1
rng=np.random.default_rng(3)
def width(theta_deg, rough, n=200000):
    a=rough*rough
    t=np.radians(theta_deg); V=np.array([np.sin(t),0,np.cos(t)])
    u1,u2=rng.random(n),rng.random(n)
    th=np.arctan(a*np.sqrt(u1/(1-u1))); ph=2*np.pi*u2
    H=np.stack([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)],-1)
    VoH=H@V; L=2*VoH[:,None]*H-V
    w=(L[:,2]>0)&(VoH>0)
    g=smith_g1(L[:,2],a)*w
    Rm=np.array([-V[0],0,V[2]])
    ang=np.degrees(np.arccos(np.clip(L@Rm,-1,1)))
    o=np.argsort(ang); cw=np.cumsum(g[o]); cw/=cw[-1]
    return float(ang[o][np.searchsorted(cw,0.5)]), float(g.mean())
res={}
for th in [0,30,50,65,75,80,85]:
    nov=np.cos(np.radians(th)); r2=0.5+(0.1-0.5)*schlick(nov,0.0337)
    w1,k1=width(th,0.5); w2,k2=width(th,r2)
    res[th]=dict(const_w=round(w1,1),const_kept=round(k1,3),trick_r=round(float(r2),3),trick_w=round(w2,1),trick_kept=round(k2,3))
print(json.dumps(res,indent=1)); json.dump(res,open('lobe.json','w'),indent=1)
