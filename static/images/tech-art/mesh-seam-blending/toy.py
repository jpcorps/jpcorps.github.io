# 화면 공간 메시 이음매 블렌딩 장난감 구현 (numpy)
import numpy as np, json

W, H = 640, 360
FOV = np.radians(50)
focal = (H / 2) / np.tan(FOV / 2)

def hash3(ix, iy):
    h = (ix * 374761393 + iy * 668265263) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return (h & 0xffff) / 65535.0

def vnoise(x, y):
    ix, iy = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - ix, y - iy
    ux, uy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = hash3(ix, iy); b = hash3(ix + 1, iy); c = hash3(ix, iy + 1); d = hash3(ix + 1, iy + 1)
    return (a * (1 - ux) + b * ux) * (1 - uy) + (c * (1 - ux) + d * ux) * uy

def fbm(x, y, o=4):
    s, a, f = 0, 0.5, 1
    for _ in range(o):
        s = s + a * vnoise(x * f, y * f); a *= 0.5; f *= 2.03
    return s

def render():
    cam = np.array([0.0, 1.7, -4.2]); tgt = np.array([0.0, 0.2, 2.0])
    fw = tgt - cam; fw /= np.linalg.norm(fw)
    rt = np.cross(np.array([0, 1.0, 0]), fw); rt /= np.linalg.norm(rt)
    up = np.cross(fw, rt)
    px, py = np.meshgrid(np.arange(W) + 0.5 - W / 2, H / 2 - (np.arange(H) + 0.5))
    d = fw[None, None] * focal + rt[None, None] * px[..., None] + up[None, None] * py[..., None]
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    t = np.full((H, W), np.inf); oid = np.zeros((H, W), np.int32); nrm = np.zeros((H, W, 3))
    # 바닥 y = 0
    tg = np.where(d[..., 1] < -1e-4, -cam[1] / d[..., 1], np.inf)
    t = tg.copy(); nrm[:] = (0, 1, 0)
    # 바위: 반쯤 묻힌 타원체 (중심, 반지름 xyz)
    rocks = [((-1.6, 0.15, 1.5), (1.4, 0.9, 1.1)),
             ((1.9, 0.0, 4.0), (1.7, 1.4, 1.5)),
             ((0.4, -0.1, -0.8), (0.7, 0.45, 0.6))]
    for k, (c, r) in enumerate(rocks):
        c = np.array(c); r = np.array(r)
        o = (cam - c) / r; dd = d / r
        A = (dd * dd).sum(-1); B = 2 * (o[None, None] * dd).sum(-1); C = (o * o).sum() - 1
        disc = B * B - 4 * A * C
        tk = np.where(disc > 0, (-B - np.sqrt(np.maximum(disc, 0))) / (2 * A), np.inf)
        tk = np.where(tk > 0, tk, np.inf)
        hit = tk < t
        p = cam + d * np.where(np.isfinite(tk), tk, 0)[..., None]
        n = (p - c) / (r * r); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
        t = np.where(hit, tk, t); oid = np.where(hit, k + 1, oid); nrm = np.where(hit[..., None], n, nrm)
    p = cam + d * np.where(np.isfinite(t), t, 0)[..., None]
    sun = np.array([0.5, 0.8, -0.35]); sun /= np.linalg.norm(sun)
    lam = np.clip((nrm * sun).sum(-1), 0, 1)
    # 바닥 무늬: 흙 + 풀
    g = fbm(p[..., 0] * 1.3, p[..., 2] * 1.3)
    gfine = fbm(p[..., 0] * 9, p[..., 2] * 9)
    ground = np.stack([0.42, 0.36, 0.22], -1)[None, None] * (1 - g[..., None]) + np.array([0.30, 0.42, 0.18]) * g[..., None]
    ground = ground * (0.8 + 0.4 * gfine[..., None])
    # 바위 무늬: 회색 줄무늬
    rn = fbm(p[..., 0] * 3 + p[..., 1] * 5, p[..., 2] * 3 - p[..., 1] * 2)
    rock = np.array([0.50, 0.49, 0.47])[None, None] * (0.6 + 0.6 * rn[..., None])
    alb = np.where((oid > 0)[..., None], rock, ground)
    col = alb * (0.35 + 0.85 * lam[..., None])
    sky = np.array([0.62, 0.74, 0.88])
    miss = ~np.isfinite(t)
    col[miss] = sky; oid[miss] = -1
    # 깊이 = 시선 방향 거리
    depth = np.where(miss, 1e4, t * (d @ fw))
    return np.clip(col, 0, 1), oid, depth

def sample(img, x, y):
    xi = np.clip(np.round(x).astype(int), 0, W - 1); yi = np.clip(np.round(y).astype(int), 0, H - 1)
    return img[yi, xi]

BLEND_WORLD = 0.35          # 세계 기준 섞는 반경(미터)
DEPTH_FALL = 1.0            # 깊이 차이 허용 = DEPTH_FALL * BLEND_WORLD

def edge_mask(oid, depth):
    r = BLEND_WORLD * focal / depth
    ys, xs = np.mgrid[0:H, 0:W]
    m = np.zeros((H, W), bool)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        o2 = sample(oid, xs + dx * r, ys + dy * r)
        m |= (o2 != oid) & (o2 >= 0)
    return m & (oid >= 0)

def refine_search(oid, depth, xs, ys, iters=8, steps=16):
    # 큰 원에서 시작해 가장 가까운 '다른 ID' 쪽으로 원을 줄여 가며 좁힘
    r = BLEND_WORLD * focal / depth[ys, xs]
    me = oid[ys, xs]
    best = np.zeros((len(xs), 2)); bestd = np.full(len(xs), np.inf)
    ang = np.arange(steps) * 2 * np.pi / steps
    cx, cy = np.zeros(len(xs)), np.zeros(len(xs))
    step = r.copy()
    n = 0
    for it in range(iters):
        for a in ang:
            ox = cx + np.cos(a) * step; oy = cy + np.sin(a) * step
            other = sample(oid, xs + ox, ys + oy)
            n += 1
            dist = np.hypot(ox, oy)
            ok = (other != me) & (other >= 0) & (dist < bestd) & (dist <= r * 1.0001)
            best[ok] = np.stack([ox, oy], -1)[ok]; bestd[ok] = dist[ok]
        found = np.isfinite(bestd)
        cx = np.where(found, best[:, 0], 0); cy = np.where(found, best[:, 1], 0)
        step = step * 0.5
    return best, bestd, r, n

def brute_search(oid, depth, xs, ys, K=21):
    r = BLEND_WORLD * focal / depth[ys, xs]
    me = oid[ys, xs]; bestd = np.full(len(xs), np.inf); best = np.zeros((len(xs), 2))
    g = np.linspace(-1, 1, K)
    for gx in g:
        for gy in g:
            ox, oy = gx * r, gy * r
            other = sample(oid, xs + ox, ys + oy)
            dist = np.hypot(ox, oy)
            ok = (other != me) & (other >= 0) & (dist < bestd) & (dist <= r)
            best[ok] = np.stack([ox, oy], -1)[ok]; bestd[ok] = dist[ok]
    return best, bestd, K * K

def exact_dist(oid, depth, xs, ys):
    # 정답: 반경 안 모든 픽셀을 다 보고 가장 가까운 다른 ID 거리
    r = BLEND_WORLD * focal / depth[ys, xs]
    out = np.full(len(xs), np.inf)
    R = int(np.ceil(r.max())) + 1
    me = oid[ys, xs]
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            dist = np.hypot(dx, dy)
            other = oid[np.clip(ys + dy, 0, H - 1), np.clip(xs + dx, 0, W - 1)]
            ok = (other != me) & (other >= 0) & (dist <= r) & (dist < out)
            out[ok] = dist
    return out

def blend(col, oid, depth, xs, ys, best, bestd, r, use_depth=True, mirror_only=False):
    out = col.copy()
    found = np.isfinite(bestd)
    mx = xs + 2 * best[:, 0]; my = ys + 2 * best[:, 1]
    mc = sample(col, mx, my); md = sample(depth, mx, my); mo = sample(oid, mx, my)
    other = sample(oid, xs + best[:, 0], ys + best[:, 1])
    ok = found & (mo == other)          # 거울 자리가 같은 상대 물체일 때만
    s = np.clip(1 - bestd / r, 0, 1); s = s * s * (3 - 2 * s)   # 이음매 1, 반경 끝 0
    w = 0.5 * s
    if use_depth:
        dd = np.abs(md - depth[ys, xs])
        w = w * np.clip(1 - dd / (DEPTH_FALL * BLEND_WORLD), 0, 1)
    if mirror_only:
        w = np.where(bestd < r, 1.0, 0.0)
    w = np.where(ok, w, 0)
    out[ys, xs] = col[ys, xs] * (1 - w[:, None]) + mc * w[:, None]
    return out, w

if __name__ == "__main__":
    import time
    col, oid, depth = render()
    m = edge_mask(oid, depth)
    ys, xs = np.nonzero(m)
    t0 = time.time(); best, bestd, r, n_ref = refine_search(oid, depth, xs, ys); t_ref = time.time() - t0
    bb, bbd, n_br = brute_search(oid, depth, xs, ys)
    ex = exact_dist(oid, depth, xs, ys)
    has = np.isfinite(ex)
    err_ref = np.abs(np.where(np.isfinite(bestd), bestd, r) - ex)[has]
    err_br = np.abs(np.where(np.isfinite(bbd), bbd, r) - ex)[has]
    miss_ref = (~np.isfinite(bestd) & has).sum() / has.sum()
    miss_br = (~np.isfinite(bbd) & has).sum() / has.sum()
    res = dict(W=W, H=H, mask_pixels=int(m.sum()), mask_frac=float(m.mean()),
               near_seam_pixels=int(has.sum()),
               refine_samples=n_ref, brute_samples=n_br,
               refine_err_px_mean=float(err_ref.mean()), refine_err_px_p95=float(np.percentile(err_ref, 95)),
               brute_err_px_mean=float(err_br.mean()), brute_err_px_p95=float(np.percentile(err_br, 95)),
               refine_miss=float(miss_ref), brute_miss=float(miss_br),
               radius_px_min=float(r.min()), radius_px_max=float(r.max()))
    print(json.dumps(res, indent=1))
    np.savez("scene.npz", col=col, oid=oid, depth=depth, xs=xs, ys=ys, best=best, bestd=bestd, r=r, ex=ex)
    json.dump(res, open("result.json", "w"), indent=1)
