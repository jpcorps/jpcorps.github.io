"""스프라이트 스택킹 vs 복셀 메시: 같은 장면을 직접 래스터라이즈해서 조각(fragment) 수를 센다.
numpy 소프트웨어 래스터라이저(직교 카메라). GPU 시간이 아니라 GPU 와 상관없는 '할 일의 양'을 잰다.
"""
import numpy as np, json, sys

rng = np.random.default_rng(7)

# ---------- 복셀 물체 만들기 ----------
PAL = {
 'wall': [(196,170,140),(170,190,200),(200,160,160),(180,180,150)],
 'win': (60,80,110), 'winlit': (240,210,120), 'roof': [(150,70,60),(90,100,120),(120,90,70)],
 'trunk': (110,80,50), 'leaf': [(70,140,70),(90,160,60),(60,120,80)],
}
def building(w, d, h):
    V = np.zeros((w, d, h, 3), np.uint8); M = np.zeros((w, d, h), bool)
    wall = PAL['wall'][rng.integers(4)]; roof = PAL['roof'][rng.integers(3)]
    M[:] = True; V[:] = wall
    for z in range(2, h-2):
        if z % 3 == 0: continue
        for x in range(1, w-1):
            if x % 3 == 0: continue
            c = PAL['winlit'] if rng.random() < 0.25 else PAL['win']
            V[x, 0, z] = c; V[x, d-1, z] = c
        for y in range(1, d-1):
            if y % 3 == 0: continue
            c = PAL['winlit'] if rng.random() < 0.25 else PAL['win']
            V[0, y, z] = c; V[w-1, y, z] = c
    V[:, :, h-1] = roof
    return V, M
def tree(h=14):
    w = 9; V = np.zeros((w, w, h, 3), np.uint8); M = np.zeros((w, w, h), bool)
    M[3:6, 3:6, :5] = True; V[3:6, 3:6, :5] = PAL['trunk']
    leaf = np.array(PAL['leaf'][rng.integers(3)])
    cz = h - 5
    for x in range(w):
        for y in range(w):
            for z in range(4, h):
                r = np.sqrt((x-4)**2 + (y-4)**2 + ((z-cz)*1.1)**2)
                if r < 4.3 + 0.4*rng.random():
                    M[x, y, z] = True; V[x, y, z] = np.clip(leaf*(0.85+0.3*rng.random()), 0, 255)
    return V, M

def make_scene(max_h=24, nx=10, ny=7, spacing=20, seed=7):
    global rng
    rng = np.random.default_rng(seed)
    objs = []
    for i in range(nx):
        for j in range(ny):
            ox, oy = i*spacing, j*spacing
            if rng.random() < 0.3:
                V, M = tree()
            else:
                w = int(rng.integers(10, 16)); d = int(rng.integers(10, 16))
                h = int(rng.integers(max(4, max_h//3), max_h+1))
                V, M = building(w, d, h)
            objs.append((ox, oy, V, M))
    return objs, (nx*spacing, ny*spacing)

# ---------- 카메라 (직교, 비스듬히 내려다봄) ----------
class Cam:
    def __init__(self, yaw_deg, pitch_deg, scale, cx, cy, W, H):
        self.cy_, self.sy = np.cos(np.radians(yaw_deg)), np.sin(np.radians(yaw_deg))
        self.cp, self.sp = np.cos(np.radians(pitch_deg)), np.sin(np.radians(pitch_deg))
        self.s, self.cx, self.cyy, self.W, self.H = scale, cx, cy, W, H
    def rot(self, p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        return x*self.cy_ - y*self.sy, x*self.sy + y*self.cy_, z
    def proj(self, p):
        xr, yr, z = self.rot(np.asarray(p, float))
        u = self.cx + xr*self.s
        v = self.cyy + (yr*self.sp - z*self.cp)*self.s
        c = yr*self.cp + z*self.sp          # 클수록 카메라에 가까움
        return u, v, c
    def tocam_world(self):
        # 회전 좌표계에서 카메라 쪽 방향 (0, cp, sp) 를 월드로
        a, b = 0.0, self.cp
        return np.array([a*self.cy_ + b*self.sy, -a*self.sy + b*self.cy_, self.sp])

# ---------- 평행사변형 래스터라이저 ----------
class Target:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.col = np.zeros((H, W, 3), np.float32); self.col[:] = (34, 38, 46)
        self.z = np.full((H, W), -1e9, np.float32)
        self.raster = np.zeros((H, W), np.int32)   # 사각형 안에 들어간 조각(셰이더가 도는 수, 최악)
        self.alpha = np.zeros((H, W), np.int32)    # 알파를 통과한 조각
        self.early = np.zeros((H, W), np.int32)    # 깊이 먼저 검사로 살아남는 조각(앞에서 뒤로 그릴 때)

def draw_quad(T, cam, P0, E1, E2, tex=None, mask=None, color=None, alpha_test=False):
    u0, v0, c0 = cam.proj(P0)
    u1, v1, c1 = cam.proj(P0 + E1); u2, v2, c2 = cam.proj(P0 + E2)
    a = np.array([u1-u0, v1-v0]); b = np.array([u2-u0, v2-v0])
    det = a[0]*b[1] - a[1]*b[0]
    if abs(det) < 1e-9: return
    us = [u0, u1, u2, u1+u2-u0]; vs = [v0, v1, v2, v1+v2-v0]
    x0 = max(int(np.floor(min(us))), 0); x1 = min(int(np.ceil(max(us))), T.W)
    y0 = max(int(np.floor(min(vs))), 0); y1 = min(int(np.ceil(max(vs))), T.H)
    if x0 >= x1 or y0 >= y1: return
    X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
    px, py = X - u0, Y - v0
    s = (px*b[1] - py*b[0]) / det; t = (a[0]*py - a[1]*px) / det
    inside = (s >= 0) & (s < 1) & (t >= 0) & (t < 1)
    if not inside.any(): return
    depth = c0 + s*(c1-c0) + t*(c2-c0)
    sl = (slice(y0, y1), slice(x0, x1))
    T.raster[sl] += inside
    zt = depth > T.z[sl]
    if tex is not None:
        h, w = mask.shape
        ix = np.clip((s*h).astype(int), 0, h-1); iy = np.clip((t*w).astype(int), 0, w-1)
        ok = inside & mask[ix, iy]
        cc = tex[ix, iy]
    else:
        ok = inside; cc = np.broadcast_to(np.array(color, np.float32), inside.shape + (3,))
    T.early[sl] += inside & zt
    T.alpha[sl] += ok
    win = ok & zt
    T.z[sl] = np.where(win, depth, T.z[sl])
    T.col[sl] = np.where(win[..., None], cc, T.col[sl])

# ---------- 두 가지 그리기 ----------
def stack_quads(objs, trim=False):
    """한 층 = 바닥과 평행한 사각형 하나. trim=True 면 층마다 내용이 있는 범위로 사각형을 줄임."""
    Q = []
    for ox, oy, V, M in objs:
        w, d, h = M.shape
        for z in range(h):
            m = M[:, :, z]
            if not m.any(): continue
            if trim:
                xs = np.where(m.any(1))[0]; ys = np.where(m.any(0))[0]
                ax, bx, ay, by = xs[0], xs[-1]+1, ys[0], ys[-1]+1
            else:
                ax, bx, ay, by = 0, w, 0, d
            shade = 0.72 + 0.28*(z+1)/h
            tex = (V[ax:bx, ay:by, z].astype(np.float32)*shade)
            Q.append((np.array([ox+ax, oy+ay, z+1.0]), np.array([bx-ax, 0, 0.]), np.array([0, by-ay, 0.]),
                      tex, m[ax:bx, ay:by]))
    return Q

DIRS = [((1,0,0),0.80),((-1,0,0),0.80),((0,1,0),0.66),((0,-1,0),0.66),((0,0,1),1.0),((0,0,-1),0.5)]
def voxel_faces(objs, cam):
    """보이는 면만(옆 칸이 비어 있고 카메라를 향한 면)."""
    tc = cam.tocam_world(); F = []
    for ox, oy, V, M in objs:
        P = np.pad(M, 1)
        for (dx, dy, dz), sh in DIRS:
            if dx*tc[0] + dy*tc[1] + dz*tc[2] <= 0: continue
            nb = P[1+dx:P.shape[0]-1+dx, 1+dy:P.shape[1]-1+dy, 1+dz:P.shape[2]-1+dz]
            face = M & ~nb
            for x, y, z in zip(*np.nonzero(face)):
                if dz == 1:   P0, E1, E2 = (x, y, z+1), (1,0,0), (0,1,0)
                elif dz == -1:P0, E1, E2 = (x, y, z), (1,0,0), (0,1,0)
                elif dx == 1: P0, E1, E2 = (x+1, y, z), (0,1,0), (0,0,1)
                elif dx == -1:P0, E1, E2 = (x, y, z), (0,1,0), (0,0,1)
                elif dy == 1: P0, E1, E2 = (x, y+1, z), (1,0,0), (0,0,1)
                else:         P0, E1, E2 = (x, y, z), (1,0,0), (0,0,1)
                F.append((np.array(P0, float)+(ox, oy, 0), np.array(E1, float), np.array(E2, float), V[x,y,z]*sh))
    return F

def count_faces(objs):
    """보이는지 상관없이 바깥 면 수와, 같은 색끼리 탐욕 병합(greedy meshing)한 사각형 수."""
    total = 0; greedy = 0
    for ox, oy, V, M in objs:
        P = np.pad(M, 1)
        key = V[..., 0].astype(np.int64)*65536 + V[..., 1].astype(np.int64)*256 + V[..., 2]
        for (dx, dy, dz), _ in DIRS:
            nb = P[1+dx:P.shape[0]-1+dx, 1+dy:P.shape[1]-1+dy, 1+dz:P.shape[2]-1+dz]
            face = M & ~nb; total += int(face.sum())
            ax = 0 if dx else (1 if dy else 2)
            for k in range(M.shape[ax]):
                f = np.take(face, k, axis=ax).copy(); c = np.take(key, k, axis=ax)
                greedy += greedy_count(f, c)
    return total, greedy

def greedy_count(f, c):
    n = 0; used = np.zeros_like(f)
    H, W = f.shape
    for i in range(H):
        for j in range(W):
            if not f[i, j] or used[i, j]: continue
            col = c[i, j]; w = 1
            while j+w < W and f[i, j+w] and not used[i, j+w] and c[i, j+w] == col: w += 1
            h = 1
            while i+h < H and all(f[i+h, j+jj] and not used[i+h, j+jj] and c[i+h, j+jj] == col for jj in range(w)): h += 1
            used[i:i+h, j:j+w] = True; n += 1
    return n

def fit_cam(objs, yaw, pitch, W, H, margin=20):
    pts = []
    for ox, oy, V, M in objs:
        w, d, h = M.shape
        for p in [(0,0,0),(w,0,0),(0,d,0),(w,d,0),(0,0,h),(w,0,h),(0,d,h),(w,d,h)]:
            pts.append((ox+p[0], oy+p[1], p[2]))
    pts = np.array(pts, float)
    c = Cam(yaw, pitch, 1, 0, 0, W, H); u, v, _ = c.proj(pts)
    s = min((W-2*margin)/(u.max()-u.min()), (H-2*margin)/(v.max()-v.min()))
    return Cam(yaw, pitch, s, W/2 - s*(u.max()+u.min())/2, H/2 - s*(v.max()+v.min())/2, W, H)

def render(objs, cam, mode, order='front', trim=False):
    T = Target(cam.W, cam.H)
    if mode == 'stack':
        Q = stack_quads(objs, trim)
        cen = [cam.proj(P0 + 0.5*E1 + 0.5*E2)[2] for P0, E1, E2, _, _ in Q]
        idx = np.argsort(cen); idx = idx[::-1] if order == 'front' else idx
        for i in idx:
            P0, E1, E2, tex, m = Q[i]; draw_quad(T, cam, P0, E1, E2, tex=tex, mask=m)
        n = len(Q)
    else:
        F = voxel_faces(objs, cam)
        cen = np.array([cam.proj(P0 + 0.5*E1 + 0.5*E2)[2] for P0, E1, E2, _ in F])
        idx = np.argsort(cen); idx = idx[::-1] if order == 'front' else idx
        for i in idx:
            P0, E1, E2, col = F[i]; draw_quad(T, cam, P0, E1, E2, color=col)
        n = len(F)
    return T, n
