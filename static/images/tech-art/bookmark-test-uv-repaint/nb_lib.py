import numpy as np
from PIL import Image

def load_obj(path):
    V, VT, F, FT = [], [], [], []
    for line in open(path, errors='ignore'):
        p = line.split()
        if not p: continue
        if p[0] == 'v': V.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt': VT.append([float(x) for x in p[1:3]])
        elif p[0] == 'f':
            ids = [q.split('/') for q in p[1:]]
            vi = [int(i[0]) - 1 for i in ids]; ti = [int(i[1]) - 1 for i in ids]
            for k in range(1, len(vi) - 1):
                F.append([vi[0], vi[k], vi[k+1]]); FT.append([ti[0], ti[k], ti[k+1]])
    return np.array(V), np.array(VT), np.array(F), np.array(FT)

def raster(tri2d, W, H, cb):
    """tri2d: (N,3,2) pixel coords. cb(i, xs, ys, w0,w1,w2) for covered pixels."""
    for i, t in enumerate(tri2d):
        x0, y0 = np.floor(t.min(0)).astype(int); x1, y1 = np.ceil(t.max(0)).astype(int)
        x0 = max(x0, 0); y0 = max(y0, 0); x1 = min(x1, W - 1); y1 = min(y1, H - 1)
        if x1 < x0 or y1 < y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        (ax, ay), (bx, by), (cx, cy) = t
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-12: continue
        w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / d
        w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / d
        w2 = 1 - w0 - w1
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if m.any(): cb(i, (xs[m] - .5).astype(int), (ys[m] - .5).astype(int), w0[m], w1[m], w2[m])

def bake_positions(V, VT, F, FT, N=1024):
    """per texel 3D position and triangle id (-1 empty)."""
    pos = np.zeros((N, N, 3)); tid = -np.ones((N, N), int)
    uv = VT[FT] * [N, N]; uv[..., 1] = N - uv[..., 1]
    P = V[F]
    def cb(i, xs, ys, a, b, c):
        pos[ys, xs] = a[:, None] * P[i, 0] + b[:, None] * P[i, 1] + c[:, None] * P[i, 2]; tid[ys, xs] = i
    raster(uv, N, N, cb)
    return pos, tid

def look_at(eye, target, up=(0, 1, 0)):
    eye = np.array(eye, float); f = np.array(target, float) - eye; f /= np.linalg.norm(f)
    r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f)
    return eye, r, u, f

def render(V, VT, F, FT, tex, eye, target=(0, .1, .1), W=640, H=640, fov=35, light=(.4, .7, .6)):
    eye, r, u, f = look_at(eye, target)
    rel = V - eye; x = rel @ r; y = rel @ u; z = rel @ f
    s = 1 / np.tan(np.radians(fov) / 2)
    px = np.stack([(x / z * s + 1) * W / 2, (1 - y / z * s) * H / 2], 1)
    tex = np.asarray(tex, float) / 255; th, tw = tex.shape[:2]
    img = np.full((H, W, 3), .93); depth = np.full((H, W), np.inf)
    nrm = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    L = np.array(light, float); L /= np.linalg.norm(L)
    T = px[F]; Z = z[F]; UV = VT[FT]
    def cb(i, xs, ys, a, b, c):
        iz = a / Z[i, 0] + b / Z[i, 1] + c / Z[i, 2]
        zz = 1 / iz
        m = zz < depth[ys, xs]
        if not m.any(): return
        xs, ys, a, b, c, zz = xs[m], ys[m], a[m], b[m], c[m], zz[m]
        pa, pb, pc = a / Z[i, 0] * zz, b / Z[i, 1] * zz, c / Z[i, 2] * zz
        uvp = pa[:, None] * UV[i, 0] + pb[:, None] * UV[i, 1] + pc[:, None] * UV[i, 2]
        tx = np.clip((uvp[:, 0] * tw).astype(int), 0, tw - 1); ty = np.clip(((1 - uvp[:, 1]) * th).astype(int), 0, th - 1)
        n = nrm[i]
        if n @ (V[F[i, 0]] - eye) > 0: n = -n
        sh = .35 + .65 * max(n @ L, 0)
        img[ys, xs] = tex[ty, tx, :3] * sh; depth[ys, xs] = zz
    raster(T, W, H, cb)
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
