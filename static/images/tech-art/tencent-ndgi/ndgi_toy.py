# NDGI 축소판 실험: 하루 26장 라이트맵을 작은 특징 격자 + 작은 MLP 로 압축해 보기
# (원 논문: Neural Dynamic GI, CVPR 2026, arXiv 2604.12625 의 구조를 따라 직접 새로 짬)
import math, json, sys, os
import numpy as np, torch, torch.nn.functional as F
torch.manual_seed(0); np.random.seed(0)
OUT = os.path.dirname(os.path.abspath(__file__))
N = 128

# ---------------- 1. 장면과 '정답' 라이트맵 만들기 ----------------
H = np.zeros((N, N), np.float32)
def box(x0, y0, x1, y1, h): H[y0:y1, x0:x1] = np.maximum(H[y0:y1, x0:x1], h)
box(20, 20, 50, 44, 22); box(78, 30, 100, 70, 30); box(30, 80, 46, 112, 14)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
H = np.maximum(H, np.where((xx-95)**2+(yy-100)**2 < 81, 18.0, 0.0)).astype(np.float32)

def shadow_to_dir(dx, dy, tan_el, maxd=90):
    lit = np.ones((N, N), np.float32)
    for s in range(1, maxd):
        sx = np.clip(np.round(xx + dx*s).astype(int), 0, N-1)
        sy = np.clip(np.round(yy + dy*s).astype(int), 0, N-1)
        inside = (xx + dx*s >= 0) & (xx + dx*s < N) & (yy + dy*s >= 0) & (yy + dy*s < N)
        occ = inside & (H[sy, sx] > H + s*tan_el)
        lit[occ] = 0
    return lit

def blur(img, r):
    R = int(math.ceil(2*r)); k = np.exp(-np.arange(-R, R+1)**2/(2*r*r)); k /= k.sum()
    pad = R
    if img.ndim == 2: img = img[..., None]
    out = np.pad(img, ((pad, pad), (pad, pad), (0, 0)), mode='edge')
    out = np.apply_along_axis(lambda m: np.convolve(m, k, 'valid'), 0, out)
    out = np.apply_along_axis(lambda m: np.convolve(m, k, 'valid'), 1, out)
    return out.squeeze()

# 하늘 가림(AO 비슷한 것): 8방향 지평선
ao = np.zeros((N, N), np.float32)
for a in range(8):
    th = a*math.pi/4
    ao += shadow_to_dir(math.cos(th), math.sin(th), math.tan(math.radians(25)), 40)
ao = blur(ao/8, 2.5).astype(np.float32)
# 지점 조명 2개(밤에만 켜짐), 그림자 포함
LIGHTS = [((62, 58), 10.0, np.array([1.0, 0.62, 0.3])), ((60, 100), 10.0, np.array([1.0, 0.75, 0.45]))]
lamp_terms = []
for (lx, ly), lh, col in LIGHTS:
    dx, dy = lx-xx, ly-yy; d = np.sqrt(dx*dx+dy*dy)+1e-3
    lit = np.ones((N, N), np.float32)
    for s in np.linspace(0.02, 0.98, 60):
        sx = np.clip(np.round(xx+dx*s).astype(int), 0, N-1); sy = np.clip(np.round(yy+dy*s).astype(int), 0, N-1)
        lit[H[sy, sx] > H + (lh-H)*s + 0.5] = 0
    hgt = np.maximum(lh-H, 1.0)
    irr = 500*hgt/((d*d+hgt*hgt)**1.5)
    lamp_terms.append(blur(lit*irr, 1)[..., None]*col)
lamp = sum(lamp_terms)

def sky_color(t):
    keys = [(0, (0.03, 0.04, 0.10)), (5, (0.03, 0.04, 0.10)), (6.5, (0.45, 0.32, 0.35)), (9, (0.35, 0.45, 0.62)),
            (15, (0.35, 0.45, 0.62)), (17.5, (0.50, 0.33, 0.30)), (19, (0.03, 0.04, 0.10)), (24, (0.03, 0.04, 0.10))]
    for (a, ca), (b, cb) in zip(keys, keys[1:]):
        if a <= t <= b:
            f = (t-a)/(b-a); return np.array(ca)*(1-f)+np.array(cb)*f
    return np.array(keys[0][1])

def lamps_on(t): return t >= 18.5 or t < 5.5

def lightmap(t):
    el = math.radians(65)*math.sin(math.pi*(t-6)/12) if 6 < t < 18 else -1
    L = ao[..., None]*sky_color(t)*0.9
    if el > 0.02:
        az = math.pi*(t-6)/12
        dx, dy = -math.cos(az), -0.35
        nrm = math.hypot(dx, dy); dx, dy = dx/nrm, dy/nrm
        sh = blur(shadow_to_dir(dx, dy, math.tan(el)), 1.2)
        warm = np.array([1.0, 0.55, 0.30]); white = np.array([1.0, 0.96, 0.88])
        f = min(1.0, el/math.radians(35)); scol = warm*(1-f)+white*f
        direct = (1.3*math.sin(el))*sh[..., None]*scol
        bounce = blur(direct.mean(-1), 6)[..., None]*np.array([0.55, 0.45, 0.35])*0.35
        L = L + direct + bounce
    if lamps_on(t):
        L = L + lamp + blur(lamp.mean(-1), 5)[..., None]*np.array([0.5, 0.4, 0.3])*0.4
    return L.astype(np.float32)

def to_display(L):  # 톤매핑 + 감마 (0~1)
    return (L/(1+L))**(1/2.2)

TIMES = list(range(24)) + [5.5, 18.5]
TIMES.sort()
print('baking', len(TIMES), 'lightmaps...', flush=True)
GT = np.stack([to_display(lightmap(t)) for t in TIMES])  # (26,N,N,3)
np.save(os.path.join(OUT, '_gt.npy'), GT)
GT_MID = to_display(lightmap(13.5))
GT_EVE = to_display(lightmap(18.0))

def psnr(a, b): return float(10*np.log10(1/np.mean((a-b)**2)))

# ---------------- 2. BC7 모드 6 비슷한 블록 압축 (끝점 2개 + 4비트 가중치) ----------------
def bc_encode(img, ebits=7, wbits=4, iters=3):
    """img: (h,w,k) in [0,1]. 4x4 블록마다 끝점 두 개와 16단계 가중치로 근사."""
    h, w, k = img.shape
    B = torch.tensor(img).reshape(h//4, 4, w//4, 4, k).permute(0, 2, 1, 3, 4).reshape(-1, 16, k)
    mean = B.mean(1, keepdim=True); C = B-mean
    cov = C.transpose(1, 2) @ C
    v = torch.ones(B.shape[0], k, 1)
    for _ in range(8): v = cov @ v; v = v/(v.norm(dim=1, keepdim=True)+1e-9)
    proj = (C @ v).squeeze(-1)
    e1 = (mean.squeeze(1) + proj.min(1).values[:, None]*v.squeeze(-1)).clamp(0, 1)
    e2 = (mean.squeeze(1) + proj.max(1).values[:, None]*v.squeeze(-1)).clamp(0, 1)
    qe, qw = 2**ebits-1, 2**wbits-1
    for _ in range(iters):
        e1 = torch.round(e1*qe)/qe; e2 = torch.round(e2*qe)/qe
        d = (e2-e1)[:, None, :]
        wgt = ((B-e1[:, None, :])*d).sum(-1)/((d*d).sum(-1)+1e-9)
        wgt = torch.round(wgt.clamp(0, 1)*qw)/qw
        # 최소제곱으로 끝점 다시 맞추기
        a = 1-wgt; b = wgt
        aa, bb, ab = (a*a).sum(1), (b*b).sum(1), (a*b).sum(1)
        ax = (a[..., None]*B).sum(1); bx = (b[..., None]*B).sum(1)
        det = (aa*bb-ab*ab)[:, None]+1e-9
        ne1 = (bb[:, None]*ax-ab[:, None]*bx)/det; ne2 = (aa[:, None]*bx-ab[:, None]*ax)/det
        ok = (det.squeeze(1) > 1e-6)
        e1 = torch.where(ok[:, None], ne1, e1).clamp(0, 1); e2 = torch.where(ok[:, None], ne2, e2).clamp(0, 1)
    e1 = torch.round(e1*qe)/qe; e2 = torch.round(e2*qe)/qe
    d = (e2-e1)[:, None, :]
    wgt = torch.round((((B-e1[:, None, :])*d).sum(-1)/((d*d).sum(-1)+1e-9)).clamp(0, 1)*qw)/qw
    return e1, e2, wgt

def bc_decode(e1, e2, wgt, h, w):
    k = e1.shape[-1]
    T = (1-wgt)[..., None]*e1[:, None, :] + wgt[..., None]*e2[:, None, :]
    return T.reshape(h//4, w//4, 4, 4, k).permute(0, 2, 1, 3, 4).reshape(h, w, k)

BC_BYTES_PER_BLOCK = 16  # BC7: 4x4 블록당 16바이트 = 텍셀당 1바이트

# ---------------- 3. NDGI 축소판 모델 ----------------
T_DIM = 26
tn = torch.tensor(TIMES, dtype=torch.float32)/24.0
SHAPES = {'uv': (N, N, 4), 'uvt': (12, 32, 32, 4), 'ut': (24, 64, 2), 'vt': (24, 64, 2)}

class Tiny(torch.nn.Module):
    def __init__(s, width=16):
        super().__init__()
        s.l1 = torch.nn.Linear(16, width); s.l2 = torch.nn.Linear(width, width); s.l3 = torch.nn.Linear(width, 3)
    def forward(s, x):
        return s.l3(F.gelu(s.l2(F.gelu(s.l1(x)))))

def tenc(t):
    return torch.stack([torch.sin(2*math.pi*t), torch.cos(2*math.pi*t), torch.sin(4*math.pi*t), torch.cos(4*math.pi*t)], -1)

def query(maps, mlp, u, v, t):
    # u,v,t in [0,1] -> grid_sample 좌표 [-1,1]
    g = lambda a: a*2-1
    uv = maps['uv'].permute(2, 0, 1)[None]
    f_uv = F.grid_sample(uv, torch.stack([g(u), g(v)], -1)[None, None], align_corners=True)[0, :, 0].T
    uvt = maps['uvt'].permute(3, 0, 1, 2)[None]  # (1,C,D=t,H=v,W=u)
    f_uvt = F.grid_sample(uvt, torch.stack([g(u), g(v), g(t)], -1)[None, None, None], align_corners=True)[0, :, 0, 0].T
    ut = maps['ut'].permute(2, 0, 1)[None]  # H=t, W=u
    f_ut = F.grid_sample(ut, torch.stack([g(u), g(t)], -1)[None, None], align_corners=True)[0, :, 0].T
    vt = maps['vt'].permute(2, 0, 1)[None]
    f_vt = F.grid_sample(vt, torch.stack([g(v), g(t)], -1)[None, None], align_corners=True)[0, :, 0].T
    return mlp(torch.cat([f_uvt, f_uv, f_ut, f_vt, tenc(t)], -1))

GTt = torch.tensor(GT)
ti_all, vi_all, ui_all = torch.meshgrid(torch.arange(T_DIM), torch.arange(N), torch.arange(N), indexing='ij')
ti_all, vi_all, ui_all = ti_all.flatten(), vi_all.flatten(), ui_all.flatten()
TARGET = GTt[ti_all, vi_all, ui_all]
U = ui_all.float()/(N-1); V = vi_all.float()/(N-1); TT = tn[ti_all]

def render(maps, mlp, t_hours):
    with torch.no_grad():
        gv, gu = torch.meshgrid(torch.arange(N), torch.arange(N), indexing='ij')
        u = gu.flatten().float()/(N-1); v = gv.flatten().float()/(N-1)
        t = torch.full_like(u, t_hours/24.0)
        return query(maps, mlp, u, v, t).clamp(0, 1).reshape(N, N, 3).numpy()

def eval_all(maps, mlp):
    rec = np.stack([render(maps, mlp, t) for t in TIMES])
    return rec, psnr(rec, GT)

# 3-1) 자유로운 텍셀로 학습
raw = {k: torch.nn.Parameter(torch.rand(*s)*0.2+0.4) for k, s in SHAPES.items()}
mlp = Tiny(16)
opt = torch.optim.Adam(list(raw.values())+list(mlp.parameters()), lr=1e-2)
STEPS = int(os.environ.get('STEPS', 6000))
sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS, eta_min=5e-4)
for it in range(STEPS):
    idx = torch.randint(0, TARGET.shape[0], (8192,))
    maps = {k: p.clamp(0, 1) for k, p in raw.items()}
    # 8비트 양자화 흉내(노이즈)
    maps = {k: m + (torch.rand_like(m)-0.5)/256 for k, m in maps.items()}
    loss = F.mse_loss(query(maps, mlp, U[idx], V[idx], TT[idx]), TARGET[idx])
    opt.zero_grad(); loss.backward(); opt.step(); sched.step()
    if it % 1000 == 0: print('stage1', it, float(loss), flush=True)
free_maps = {k: p.detach().clamp(0, 1) for k, p in raw.items()}
rec_free, p_free = eval_all(free_maps, mlp)
print('free texel PSNR', p_free, flush=True)

def to2d(k, m):  # 압축할 2D 이미지들로 (3D 맵은 시간 축으로 잘라 장마다)
    return [m[i] for i in range(m.shape[0])] if k == 'uvt' else [m]
def from2d(k, imgs):
    return torch.stack(imgs) if k == 'uvt' else imgs[0]

def bc_maps(maps):  # uv, uvt 는 BC, ut/vt 는 8비트
    out, enc = {}, {}
    for k, m in maps.items():
        if k in ('uv', 'uvt'):
            encs = [bc_encode(img.numpy()) for img in to2d(k, m)]
            enc[k] = encs
            out[k] = from2d(k, [bc_decode(*e, img.shape[0], img.shape[1]) for e, img in zip(encs, to2d(k, m))])
        else:
            out[k] = torch.round(m*255)/255
    return out, enc

import copy
mlp_free = copy.deepcopy(mlp)
post_maps, enc = bc_maps(free_maps)
rec_post, p_post = eval_all(post_maps, mlp_free)
print('post-hoc BC PSNR', p_post, flush=True)

# 3-2) BC 흉내 학습: 블록 끝점/가중치를 직접 학습 (STE 로 양자화)
def ste_round(x, q): return x + (torch.round(x*q)/q - x).detach()
blk = {}
for k, encs in enc.items():
    blk[k] = [(torch.nn.Parameter(e1.clone()), torch.nn.Parameter(e2.clone()), torch.nn.Parameter(w.clone())) for e1, e2, w in encs]
small = {k: torch.nn.Parameter(free_maps[k].clone()) for k in ('ut', 'vt')}
params = [p for lst in blk.values() for tpl in lst for p in tpl] + list(small.values()) + list(mlp.parameters())
opt = torch.optim.Adam(params, lr=2e-3)
def build(quant=True):
    maps = {}
    for k, lst in blk.items():
        shp = SHAPES[k]; h, w = (shp[1], shp[2]) if k == 'uvt' else (shp[0], shp[1])
        imgs = []
        for e1, e2, wt in lst:
            a, b, c = e1.clamp(0, 1), e2.clamp(0, 1), wt.clamp(0, 1)
            if quant: a, b, c = ste_round(a, 127), ste_round(b, 127), ste_round(c, 15)
            imgs.append(bc_decode(a, b, c, h, w))
        maps[k] = from2d(k, imgs)
    for k, p in small.items():
        maps[k] = ste_round(p.clamp(0, 1), 255) if quant else p.clamp(0, 1)
    return maps
S2 = int(os.environ.get('S2', 2500))
for it in range(S2):
    idx = torch.randint(0, TARGET.shape[0], (8192,))
    loss = F.mse_loss(query(build(), mlp, U[idx], V[idx], TT[idx]), TARGET[idx])
    opt.zero_grad(); loss.backward(); opt.step()
    if it % 500 == 0: print('stage2', it, float(loss), flush=True)
sim_maps = {k: m.detach() for k, m in build().items()}
rec_sim, p_sim = eval_all(sim_maps, mlp)
print('BC-sim PSNR', p_sim, flush=True)

# 저장 용량
n_tex = T_DIM*N*N
bc_bytes = (N*N + 12*32*32)  # BC7: 텍셀당 1바이트
small_bytes = 2*24*64*2
mlp_params = sum(p.numel() for p in mlp.parameters())
ndgi_bytes = bc_bytes + small_bytes + mlp_params*2 + T_DIM*0
raw8_bytes = n_tex*3
# 비교 1: 26장 전부 BC7 (RGB를 4채널 블록으로)
bc26 = []
for i in range(T_DIM):
    img = np.concatenate([GT[i], np.zeros((N, N, 1), np.float32)], -1)
    e = bc_encode(img); bc26.append(bc_decode(*e, N, N)[..., :3].numpy())
bc26 = np.stack(bc26); p_bc26 = psnr(bc26, GT); bc26_bytes = T_DIM*N*N
# 비교 2: 하루 4장(0,6,12,18시)만 두고 선형 보간
KEYS = [0, 6, 12, 18]
def key_lerp(t):
    for a, b in zip(KEYS, KEYS[1:]+[24]):
        if a <= t <= b:
            f = (t-a)/(b-a); return GT[TIMES.index(a)]*(1-f) + GT[TIMES.index(b % 24)]*f
rec_key = np.stack([key_lerp(t) for t in TIMES]); p_key = psnr(rec_key, GT)
key_bytes = 4*N*N  # BC7 로 저장했다고 치고 (압축 손실은 빼고 보간 손실만)

mid_ndgi = render(sim_maps, mlp, 13.5)
mid_lerp = 0.5*(GT[TIMES.index(13)]+GT[TIMES.index(14)])
eve_ndgi = render(sim_maps, mlp, 18.0)
res = dict(p_free=p_free, p_post=p_post, p_sim=p_sim, p_bc26=p_bc26, p_key=p_key,
           ndgi_bytes=ndgi_bytes, raw8_bytes=raw8_bytes, bc26_bytes=bc26_bytes, key_bytes=key_bytes,
           mlp_params=mlp_params, bpp_ndgi=ndgi_bytes*8/n_tex,
           p_mid_ndgi=psnr(mid_ndgi, GT_MID), p_mid_lerp=psnr(mid_lerp, GT_MID))
print(json.dumps(res, indent=1))
json.dump(res, open(os.path.join(OUT, '_results.json'), 'w'), indent=1)
np.savez_compressed(os.path.join(OUT, '_recs.npz'), rec_sim=rec_sim, rec_post=rec_post, rec_key=rec_key, bc26=bc26,
                    mid_ndgi=mid_ndgi, mid_lerp=mid_lerp, gt_mid=GT_MID, uv=sim_maps['uv'].numpy(),
                    uvt=sim_maps['uvt'].numpy(), times=np.array(TIMES))
