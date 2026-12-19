"""Crosslight hull vs CSM: my own re-implementation for measurement (numpy).
Camera space: x right, y up, z forward. Frustum apex at camera (no near face)."""
import numpy as np

FOVY = np.radians(60); ASPECT = 16/9
TY = np.tan(FOVY/2); TX = TY*ASPECT
FAR = 150.0; NEAR = 0.3
EYE = 1.7; PITCH = np.radians(12)
ATLAS_W, ATLAS_H = 2048, 1024

# camera basis in world
FWD = np.array([0, -np.sin(PITCH), np.cos(PITCH)])
RGT = np.array([1.0, 0, 0])
UP = np.cross(FWD, RGT)  # (0,cos,sin)
CPOS = np.array([0, EYE, 0.0])
R_wc = np.stack([RGT, UP, FWD])          # world->cam rotation rows

def w2c_dir(v): return v @ R_wc.T
def c2w_pt(p): return p @ R_wc + CPOS

def sun(az_deg, el_deg):
    """toward-sun unit vector in world; az 0 = straight ahead (+z), 90 = +x side, 180 = behind"""
    az, el = np.radians(az_deg), np.radians(el_deg)
    return np.array([np.cos(el)*np.sin(az), np.sin(el), np.cos(el)*np.cos(az)])

# outward plane normals m, offsets c: inside means m.X <= c
FACES = {
    'right':  (np.array([1, 0, -TX]), 0.0),
    'left':   (np.array([-1, 0, -TX]), 0.0),
    'top':    (np.array([0, 1, -TY]), 0.0),
    'bottom': (np.array([0, -1, -TY]), 0.0),
    'far':    (np.array([0, 0, 1.0]), FAR),
}
NAMES = list(FACES)

def warp(z, k):   # depth along side face -> [0,1]; k = knee (metres). k->inf: linear
    return (z/(z+k)) / (FAR/(FAR+k))
def unwarp(u, k):
    a = u*FAR/(FAR+k); return a*k/(1-a)

class Crosslight:
    def __init__(self, d_cam, k=12.0, w=ATLAS_W, h=ATLAS_H):
        self.d = d_cam/np.linalg.norm(d_cam); self.k = k
        self.lit = [n for n in NAMES if FACES[n][0] @ self.d > 1e-9]
        n = len(self.lit); self.tw = w//n; self.th = h
        self.w, self.h = w, h
    def exit(self, P):
        """P (N,3) cam space -> face index into self.lit, exit point Q, s_P (signed dist of P along d from face)"""
        best_t = np.full(len(P), np.inf); best = np.full(len(P), -1)
        for i, n in enumerate(self.lit):
            m, c = FACES[n]
            t = (c - P @ m) / (m @ self.d)
            better = (t >= -1e-9) & (t < best_t)
            best_t[better] = t[better]; best[better] = i
        Q = P + best_t[:, None]*self.d
        return best, Q, -best_t
    def face_uv(self, fi, Q):
        u = np.zeros(len(Q)); v = np.zeros(len(Q))
        for i, n in enumerate(self.lit):
            s = fi == i
            if not s.any(): continue
            x, y, z = Q[s, 0], Q[s, 1], np.maximum(Q[s, 2], 1e-6)
            if n in ('right', 'left'):
                u[s] = warp(z, self.k); v[s] = (y/(z*TY)+1)/2
            elif n in ('top', 'bottom'):
                u[s] = warp(z, self.k); v[s] = (x/(z*TX)+1)/2
            else:
                u[s] = (x/(FAR*TX)+1)/2; v[s] = (y/(FAR*TY)+1)/2
        return u, v
    def texel(self, P):
        fi, Q, sP = self.exit(P)
        u, v = self.face_uv(fi, Q)
        tx = fi*self.tw + np.clip(u, 0, 1-1e-9)*self.tw
        ty = np.clip(v, 0, 1-1e-9)*self.th
        return tx, ty, fi, sP
    def texel_line(self, tx, ty):
        """texel centre -> (point on face, cam space)"""
        fi = (tx // self.tw).astype(int)
        u = (np.floor(tx) - fi*self.tw + 0.5)/self.tw
        v = (np.floor(ty) + 0.5)/self.th
        Q = np.zeros((len(tx), 3))
        for i, n in enumerate(self.lit):
            s = fi == i
            if not s.any(): continue
            if n in ('right', 'left', 'top', 'bottom'):
                z = unwarp(u[s], self.k); lat = 2*v[s]-1
                if n == 'right':  Q[s] = np.stack([z*TX, lat*z*TY, z], 1)
                if n == 'left':   Q[s] = np.stack([-z*TX, lat*z*TY, z], 1)
                if n == 'top':    Q[s] = np.stack([lat*z*TX, z*TY, z], 1)
                if n == 'bottom': Q[s] = np.stack([lat*z*TX, -z*TY, z], 1)
            else:
                Q[s] = np.stack([(2*u[s]-1)*FAR*TX, (2*v[s]-1)*FAR*TY, np.full(s.sum(), FAR)], 1)
        return Q

class CSM:
    def __init__(self, d_cam, res=1024, n=4, lam=0.75):
        self.d = d_cam/np.linalg.norm(d_cam); self.res = res; self.n = n
        a = np.cross(self.d, [0, 1, 0]);  a = a if np.linalg.norm(a) > 1e-3 else np.cross(self.d, [1, 0, 0])
        self.a = a/np.linalg.norm(a); self.b = np.cross(self.d, self.a)
        i = np.arange(n+1)/n
        self.splits = lam*NEAR*(FAR/NEAR)**i + (1-lam)*(NEAR+(FAR-NEAR)*i)
        self.c, self.R = [], []
        for z0, z1 in zip(self.splits[:-1], self.splits[1:]):
            cs = np.array([[sx*z*TX, sy*z*TY, z] for z in (z0, z1) for sx in (-1, 1) for sy in (-1, 1)])
            # min-ish enclosing sphere centred on axis
            zc = np.linspace(z0, z1, 400); best = None
            for zz in zc:
                r = np.linalg.norm(cs - [0, 0, zz], axis=1).max()
                if best is None or r < best[1]: best = (zz, r)
            self.c.append(np.array([0, 0, best[0]])); self.R.append(best[1])
        self.w, self.h = res*n, res
    def cascade(self, P):
        return np.clip(np.searchsorted(self.splits, P[:, 2]) - 1, 0, self.n-1)
    def texel(self, P):
        ci = self.cascade(P); C = np.array(self.c)[ci]; R = np.array(self.R)[ci]
        rel = P - C
        u = (rel @ self.a + R)/(2*R); v = (rel @ self.b + R)/(2*R)
        tx = ci*self.res + np.clip(u, 0, 1-1e-9)*self.res
        ty = np.clip(v, 0, 1-1e-9)*self.res
        return tx, ty, ci, P @ self.d
    def texel_line(self, tx, ty):
        ci = (tx // self.res).astype(int); C = np.array(self.c)[ci]; R = np.array(self.R)[ci]
        u = (np.floor(tx) - ci*self.res + 0.5)/self.res; v = (np.floor(ty)+0.5)/self.res
        return C + ((2*u-1)*R)[:, None]*self.a + ((2*v-1)*R)[:, None]*self.b

def texel_size(sm, P, eps=1e-3):
    """sqrt of light-perpendicular area covered by one texel at P (metres)"""
    d = sm.d; a = np.cross(d, [0, 1, 0]); a = a if np.linalg.norm(a) > 1e-3 else np.cross(d, [1, 0, 0])
    a /= np.linalg.norm(a); b = np.cross(d, a)
    t0 = np.stack(sm.texel(P)[:2], 1)
    ta = np.stack(sm.texel(P + eps*a)[:2], 1); tb = np.stack(sm.texel(P + eps*b)[:2], 1)
    J = np.stack([(ta-t0)/eps, (tb-t0)/eps], 2)
    det = np.abs(J[:, 0, 0]*J[:, 1, 1] - J[:, 0, 1]*J[:, 1, 0])
    return 1/np.sqrt(det)

# ---------- scene: boxes in world space ----------
def make_boxes():
    B = []
    for z in (3, 5, 7, 10, 14, 20, 28, 40, 55, 75, 100):
        for x in (-2.5, 2.5):
            B.append(((x-0.06, 0, z-0.06), (x+0.06, 2.2, z+0.06)))   # thin posts (12 cm)
    B.append(((-1.0, 0, 6.0), (-0.2, 0.9, 6.8)))     # crate
    B.append(((-6, 0, 45), (-3.5, 6, 50)))           # building block
    B.append(((4, 0, 60), (9, 4, 66)))
    return np.array([b[0] for b in B], float), np.array([b[1] for b in B], float)
BMIN, BMAX = make_boxes()

def line_top(Q_world, L):
    """for lines Q + s L, return largest s where the line is inside any box (=-inf if none)"""
    inv = 1/np.where(np.abs(L) < 1e-12, 1e-12, L)
    t1 = (BMIN[None]-Q_world[:, None])*inv; t2 = (BMAX[None]-Q_world[:, None])*inv
    tn = np.minimum(t1, t2).max(2); tf = np.maximum(t1, t2).min(2)
    hit = tn <= tf
    return np.where(hit, tf, -np.inf).max(1)
