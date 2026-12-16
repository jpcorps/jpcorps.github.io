# God rays test: screen-space radial blur (Mitchell, GPU Gems 3) vs raymarched shadow-map volumetric
import numpy as np, time, json, sys
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]
W, H = 480, 320
rng = np.random.default_rng(7)
# ---------- scene ----------
trees = []
while len(trees) < 75:
    x, z = rng.uniform(-30, 30), rng.uniform(6, 60)
    if abs(x) < 3 and z < 14: continue
    r = rng.uniform(0.25, 0.5); h = rng.uniform(6.5, 9.0)
    cans = [(x + rng.uniform(-1.2, 1.2), h + rng.uniform(0, 2.2), z + rng.uniform(-1.2, 1.2), rng.uniform(1.6, 2.7)) for _ in range(3)]
    trees.append((x, z, r, h, cans))
SPH = np.array([c for t in trees for c in t[4]])  # cx,cy,cz,rad
CYL = np.array([(t[0], t[1], t[2], t[3] + 1.0) for t in trees])  # x,z,r,height
sun_el = np.radians(14)
L = np.array([0.0, np.sin(sun_el), np.cos(sun_el)])  # toward sun
SUN = np.array([1.0, 0.86, 0.62]) * 6.0

def hit_scene(o, d, tmax=1e9):
    """o:(N,3) or (3,), d:(N,3). returns t (inf if miss)"""
    o = np.broadcast_to(o, d.shape)
    t = np.full(len(d), np.inf)
    # ground y=0
    with np.errstate(divide='ignore', invalid='ignore'):
        tg = -o[:, 1] / d[:, 1]
    tg[(d[:, 1] >= 0) | ~np.isfinite(tg)] = np.inf
    t = np.minimum(t, tg)
    for cx, cy, cz, rad in SPH:
        oc = o - (cx, cy, cz)
        b = (oc * d).sum(1); c = (oc * oc).sum(1) - rad * rad
        disc = b * b - c
        m = disc > 0
        s = np.sqrt(np.where(m, disc, 0))
        t0 = -b - s; t1 = -b + s
        tt = np.where(t0 > 1e-3, t0, np.where(t1 > 1e-3, t1, np.inf))
        t = np.minimum(t, np.where(m, tt, np.inf))
    for cx, cz, r, h in CYL:
        ox, oz = o[:, 0] - cx, o[:, 2] - cz
        a = d[:, 0]**2 + d[:, 2]**2
        b = ox * d[:, 0] + oz * d[:, 2]
        c = ox * ox + oz * oz - r * r
        disc = b * b - a * c
        m = (disc > 0) & (a > 1e-9)
        s = np.sqrt(np.where(m, disc, 0))
        with np.errstate(divide='ignore', invalid='ignore'):
            t0 = (-b - s) / a; t1 = (-b + s) / a
        tt = np.where(t0 > 1e-3, t0, np.where(t1 > 1e-3, t1, np.inf))
        y = o[:, 1] + d[:, 1] * tt
        ok = m & (y >= 0) & (y <= h)
        t = np.minimum(t, np.where(ok, tt, np.inf))
    return t

# ---------- shadow map (orthographic, from the sun) ----------
up = np.array([0, 1.0, 0]); U = np.cross(up, L); U /= np.linalg.norm(U); V = np.cross(L, U)
C0 = np.array([0, 0, 35.0]); EXT = 60.0; SM = 640; FAR = 120.0
uu, vv = np.meshgrid(np.linspace(-EXT, EXT, SM), np.linspace(-EXT, EXT, SM))
P0 = C0 + L * FAR
so = P0 + uu.reshape(-1, 1) * U + vv.reshape(-1, 1) * V
sd = np.broadcast_to(-L, so.shape).copy()
SMAP = hit_scene(so, sd).reshape(SM, SM)  # distance from the light plane
def lit(p):
    rel = p - C0
    u = (rel @ U + EXT) / (2 * EXT) * (SM - 1); v = (rel @ V + EXT) / (2 * EXT) * (SM - 1)
    depth = FAR - rel @ L
    ui = np.clip(np.round(u).astype(int), 0, SM - 1); vi = np.clip(np.round(v).astype(int), 0, SM - 1)
    inside = (u >= 0) & (u < SM) & (v >= 0) & (v < SM)
    return np.where(inside, depth <= SMAP[vi, ui] + 0.6, 1.0)

# ---------- camera ----------
CAM = np.array([0, 1.7, 0.0])
def rays(yaw_deg, w=W, h=H, fov=62):
    yaw, pitch = np.radians(yaw_deg), np.radians(9)
    f = np.array([np.sin(yaw) * np.cos(pitch), np.sin(pitch), np.cos(yaw) * np.cos(pitch)])
    r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f)
    th = np.tan(np.radians(fov) / 2); asp = w / h
    xs = (np.arange(w) + 0.5) / w * 2 - 1; ys = 1 - (np.arange(h) + 0.5) / h * 2
    X, Y = np.meshgrid(xs, ys)
    d = f + X[..., None] * th * asp * r + Y[..., None] * th * u
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    # sun screen position
    sc = np.array([L @ r, L @ u, L @ f])
    sx = (sc[0] / sc[2] / (th * asp) + 1) / 2 * w; sy = (1 - sc[1] / sc[2] / th) / 2 * h
    return d.reshape(-1, 3), (sx, sy, sc[2] > 0)

def shade(d, t):
    p = CAM + d * np.where(np.isfinite(t), t, 0)[:, None]
    sky = (np.array([0.55, 0.62, 0.70]) * (0.6 + 0.4 * np.clip(d[:, 1:2] * 3, 0, 1))
           + SUN * 0.25 * np.clip(d @ L, 0, 1)[:, None] ** 40 + SUN * 2.0 * (d @ L > 0.9995)[:, None])
    n = np.zeros_like(p); n[:, 1] = 1  # crude normals: ground up; trees get flat lambert
    ground = np.abs(p[:, 1]) < 1e-3
    l = lit(p + L * 0.05)
    alb = np.where(ground[:, None], [0.16, 0.14, 0.10], [0.06, 0.06, 0.05])
    surf = alb * (0.35 + l[:, None] * SUN * 0.18)
    col = np.where(np.isfinite(t)[:, None], surf, sky)
    return col, sky

def fog_T(d, t):
    tt = np.minimum(np.where(np.isfinite(t), t, 300), 300)
    # optical depth for sigma = 0.05 exp(-y/10) along the ray (analytic)
    dy = d[:, 1]; y0 = CAM[1]
    k = np.where(np.abs(dy) > 1e-4, (1 - np.exp(-dy * tt / 10)) * 10 / np.where(np.abs(dy) > 1e-4, dy, 1), tt)
    return np.exp(-0.05 * np.exp(-y0 / 10) * k)

def screen_space(d, t, sunpos, n=96, decay=0.975):
    sx, sy, front = sunpos
    mask = np.where(np.isfinite(t), 0.0, np.clip(d @ L, 0, 1) ** 64).reshape(H, W)  # sky near sun, occluders black
    if not front: return np.zeros((H, W)), mask
    Y, X = np.mgrid[0:H, 0:W].astype(float)
    dx, dy = (X - sx) / n, (Y - sy) / n
    acc = np.zeros((H, W)); w = 1.0; cx, cy = X.copy(), Y.copy()
    for i in range(n):
        cx -= dx; cy -= dy
        xi, yi = np.round(cx).astype(int), np.round(cy).astype(int)
        ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
        acc += np.where(ok, mask[np.clip(yi, 0, H - 1), np.clip(xi, 0, W - 1)], 0) * w
        w *= decay
    return acc / n, mask

def ign(w, h):
    Y, X = np.mgrid[0:h, 0:w].astype(float)
    return (52.9829189 * ((0.06711056 * X + 0.00583715 * Y) % 1)) % 1

def raymarch(d, t, steps=16, jitter=True, w=W, h=H):
    tmax = np.minimum(np.where(np.isfinite(t), t, 1e9), 60.0)
    off = ign(w, h).reshape(-1) if jitter else np.full(len(d), 0.5)
    g = 0.25; cos = d @ L
    phase = (1 - g * g) / (4 * np.pi * (1 + g * g - 2 * g * cos) ** 1.5)
    dt = tmax / steps; T = np.ones(len(d)); acc = np.zeros(len(d))
    for i in range(steps):
        ti = (i + off) * dt
        p = CAM + d * ti[:, None]
        sig = 0.05 * np.exp(-p[:, 1] / 10)
        acc += sig * phase * lit(p) * T * dt
        T *= np.exp(-sig * dt)
    # beyond 60 m: treated as lit (as in the original's limits), coarse tail up to the surface or 300 m
    far = np.minimum(np.where(np.isfinite(t), t, 300), 300)
    tail = np.maximum(far - 60, 0); n2 = 6; dt2 = tail / n2
    for i in range(n2):
        p = CAM + d * (60 + (i + 0.5) * dt2)[:, None]
        sig = 0.05 * np.exp(-np.maximum(p[:, 1], 0) / 10)
        acc += sig * phase * T * dt2; T *= np.exp(-sig * dt2)
    return acc  # scalar, times SUN later

def bilateral9(img, depth):
    out = np.zeros_like(img); ws = np.zeros_like(img)
    z = np.where(np.isfinite(depth), depth, 300)
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            si = np.roll(np.roll(img, oy, 0), ox, 1); sz = np.roll(np.roll(z, oy, 0), ox, 1)
            wt = np.exp(-np.abs(sz - z) / (0.05 * z + 0.1))
            out += si * wt; ws += wt
    return out / ws

def tonemap(c):
    c = 1 - np.exp(-c * 1.1)
    return (np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)

FAMB = np.array([0.42, 0.45, 0.48])
def frame(yaw):
    d, sunpos = rays(yaw)
    t = hit_scene(CAM, d)
    col, _ = shade(d, t)
    T = fog_T(d, t)
    base = col * T[:, None] + FAMB * 0.55 * (1 - T[:, None])
    ss, mask = screen_space(d, t, sunpos)
    rm = bilateral9(raymarch(d, t).reshape(H, W), t.reshape(H, W))
    img_ss = base.reshape(H, W, 3) + ss[..., None] * SUN * 0.9
    img_rm = base.reshape(H, W, 3) + rm[..., None] * SUN * 2.2
    return dict(d=d, t=t, base=base.reshape(H, W, 3), ss=ss, mask=mask, rm=rm, img_ss=img_ss, img_rm=img_rm, sun=sunpos)

res = {}
F0 = frame(0); F1 = frame(55)
res['ss_light_front'] = float(F0['ss'].sum()); res['ss_light_rot'] = float(F1['ss'].sum())
res['rm_light_front'] = float(F0['rm'].sum()); res['rm_light_rot'] = float(F1['rm'].sum())
res['ss_ratio'] = res['ss_light_rot'] / res['ss_light_front']
res['rm_ratio'] = res['rm_light_rot'] / res['rm_light_front']
sweep = {}
for yw in (0, 10, 20, 30, 40, 50, 55, 60, 70, 80, 90):
    Fy = F0 if yw == 0 else (F1 if yw == 55 else frame(yw))
    sweep[yw] = (float(Fy['ss'].sum() / res['ss_light_front']), float(Fy['rm'].sum() / res['rm_light_front']), float(np.std(Fy['rm'])/np.std(F0['rm'])))
res['sweep_ss_rm_rmstd'] = sweep
res['sun_screen_rot'] = [float(F1['sun'][0]), float(F1['sun'][1])]

# ---------- banding ----------
d0, t0 = F0['d'], F0['t']
rm_nojit = raymarch(d0, t0, 16, jitter=False).reshape(H, W)
rm_jit = raymarch(d0, t0, 16, jitter=True).reshape(H, W)
rm_jit_blur = bilateral9(rm_jit, t0.reshape(H, W))
rm_ref = raymarch(d0, t0, 128, jitter=False).reshape(H, W)
def err(a): return float(np.sqrt(np.mean((a - rm_ref) ** 2)) / rm_ref.mean())
res['rmse_vs_128'] = dict(nojitter16=err(rm_nojit), jitter16=err(rm_jit), jitter16_blur=err(rm_jit_blur))

# ---------- timing at half res (CPU numpy, relative only) ----------
hw, hh = W // 2, H // 2
dh, sph = rays(0, hw, hh); th_ = hit_scene(CAM, dh)
def time_it(fn, n=3):
    best = 1e9
    for _ in range(n):
        s = time.perf_counter(); fn(); best = min(best, time.perf_counter() - s)
    return best * 1000
Wb, Hb = W, H
def ss_half():
    global W, H
    W, H = hw, hh
    try: screen_space(dh, th_, sph)
    finally: W, H = Wb, Hb
tim = {'screen_space_96tap_ms': time_it(ss_half)}
for s in (16, 32, 64):
    tim[f'raymarch_{s}_ms'] = time_it(lambda: raymarch(dh, th_, s, True, hw, hh))
res['timing_half_res_cpu'] = tim
json.dump(res, open(f'{OUT}/result.json', 'w'), indent=2)
print(json.dumps(res, indent=2))

# ---------- figures ----------
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
except Exception: font = ImageFont.load_default()
def label(img, text, pos=(8, 6)):
    dr = ImageDraw.Draw(img); x, y = pos
    bb = dr.textbbox((x, y), text, font=font); dr.rectangle((bb[0] - 4, bb[1] - 3, bb[2] + 4, bb[3] + 3), fill=(0, 0, 0))
    dr.text((x, y), text, font=font, fill=(255, 255, 255)); return img
def im(a): return Image.fromarray(tonemap(a))
def gray(a, s=None):
    s = s or a.max(); return Image.fromarray((np.clip(a / s, 0, 1) ** 0.5 * 255).astype(np.uint8)).convert('RGB')

# 1) main comparison 2x2
g = Image.new('RGB', (W * 2 + 6, H * 2 + 6), (20, 20, 20))
g.paste(label(im(F0['img_ss']), 'SCREEN-SPACE  facing sun: 100%'), (0, 0))
g.paste(label(im(F0['img_rm']), 'RAYMARCH 16  facing sun: 100%'), (W + 6, 0))
g.paste(label(im(F1['img_ss']), f"SCREEN-SPACE  turned 55deg: {res['ss_ratio']*100:.0f}%"), (0, H + 6))
g.paste(label(im(F1['img_rm']), f"RAYMARCH 16  turned 55deg: {res['rm_ratio']*100:.0f}%"), (W + 6, H + 6))
g.save(f'{OUT}/godrays_compare.png')
# 2) screen-space steps
s1 = Image.new('RGB', (W * 3 + 12, H), (20, 20, 20))
s1.paste(label(im(F0['base']), '1. scene (no shafts)'), (0, 0))
s1.paste(label(gray(F0['mask']), '2. mask: sky near sun'), (W + 6, 0))
s1.paste(label(gray(F0['ss']), '3. 96 samples toward sun'), (W * 2 + 12, 0))
s1.save(f'{OUT}/screen_space_steps.png')
# 3) raymarch steps: lit-air term, shadow map
smi = gray(np.where(np.isfinite(SMAP), FAR + 20 - SMAP, 0)).resize((H, H))
s2 = Image.new('RGB', (H + W * 2 + 12, H), (20, 20, 20))
s2.paste(label(smi, "1. sun's shadow map"), (0, 0))
s2.paste(label(gray(rm_ref), '2. lit air along each ray'), (H + 6, 0))
s2.paste(label(im(F0['img_rm']), '3. added to scene'), (H + W + 12, 0))
s2.save(f'{OUT}/raymarch_steps.png')
# 4) banding crop (zoom)
cy0, cx0, ch, cw = 40, 150, 150, 200
def crop(a): return gray(a[cy0:cy0 + ch, cx0:cx0 + cw], rm_ref[cy0:cy0 + ch, cx0:cx0 + cw].max()).resize((cw * 2, ch * 2), Image.NEAREST)
b = Image.new('RGB', (cw * 2 * 4 + 18, ch * 2), (20, 20, 20))
for i, (a, tx) in enumerate([(rm_nojit, '16 steps, same offset'), (rm_jit, '16 steps + IGN jitter'), (rm_jit_blur, '+ 9-tap depth blur'), (rm_ref, 'reference 128 steps')]):
    b.paste(label(crop(a), tx), (i * (cw * 2 + 6), 0))
b.save(f'{OUT}/banding.png')
# sweep chart
sc = Image.new('RGB', (620, 300), (250, 250, 248)); dr = ImageDraw.Draw(sc)
x0, y0, x1, y1 = 60, 20, 600, 250
dr.line((x0, y1, x1, y1), fill=(0,0,0)); dr.line((x0, y0, x0, y1), fill=(0,0,0))
for k in (0, 50, 100, 150):
    yy = y1 - (y1 - y0) * k / 150; dr.text((15, yy - 8), f'{k}%', font=font, fill=(0,0,0))
for a in (0, 30, 60, 90):
    xx = x0 + (x1 - x0) * a / 90; dr.text((xx - 10, y1 + 8), f'{a}', font=font, fill=(0,0,0))
dr.text((260, y1 + 28), 'camera turned away (deg)', font=font, fill=(0,0,0))
edge = np.degrees(np.arctan(np.tan(np.radians(31)) * W / H))
xe = x0 + (x1 - x0) * edge / 90; dr.line((xe, y0, xe, y1), fill=(150,150,150)); dr.text((xe + 6, y0 + 4), 'sun leaves screen', font=font, fill=(120,120,120))
for idx, colr, nm in ((0, (90,120,200), 'screen-space'), (1, (220,150,70), 'raymarch')):
    pts = [(x0 + (x1 - x0) * int(a) / 90, y1 - (y1 - y0) * min(v[idx], 1.5) / 1.5) for a, v in sweep.items()]
    dr.line(pts, fill=colr, width=4)
dr.text((x0 + 20, y0 + 150), 'screen-space', font=font, fill=(90,120,200)); dr.text((x0 + 20, y0 + 170), 'raymarch', font=font, fill=(220,150,70))
sc.save(f'{OUT}/sweep.png')
# 5) timing bar chart
tb = Image.new('RGB', (620, 210), (250, 250, 248)); dr = ImageDraw.Draw(tb)
items = [('screen-space 96 taps', tim['screen_space_96tap_ms']), ('raymarch 16 steps', tim['raymarch_16_ms']),
         ('raymarch 32 steps', tim['raymarch_32_ms']), ('raymarch 64 steps', tim['raymarch_64_ms'])]
mx = max(v for _, v in items)
for i, (n_, v) in enumerate(items):
    y = 20 + i * 45
    dr.text((10, y + 6), n_, font=font, fill=(30, 30, 30))
    dr.rectangle((200, y, 200 + int(330 * v / mx), y + 28), fill=(90, 120, 200) if 'screen' in n_ else (220, 150, 70))
    dr.text((208 + int(330 * v / mx), y + 6), f'{v:.0f} ms', font=font, fill=(30, 30, 30))
tb.save(f'{OUT}/timing.png')
