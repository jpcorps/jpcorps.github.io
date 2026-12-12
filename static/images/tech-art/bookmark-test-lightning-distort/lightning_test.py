import numpy as np, sys
from PIL import Image
out = sys.argv[1]
rng = np.random.default_rng(11)
# 1) low-res strip 32x256: jagged vertical bolt with one short fork
SW, SH = 32, 256
strip = np.zeros((SH, SW))
x = 16.0; xs = []
for y in range(SH):
    if y % 16 == 0: x = np.clip(x + rng.uniform(-5, 5), 6, 26)
    xs.append(x)
xs = np.convolve(xs, np.ones(9) / 9, mode='same'); xs[:4] = xs[4]; xs[-4:] = xs[-5]
yy, xx = np.mgrid[0:SH, 0:SW]
strip = np.clip(1.6 - np.abs(xx - xs[yy][:, None].reshape(SH, 1) if False else xx - xs[:, None]) / 1.2, 0, 1)
strip = np.clip(1.6 - np.abs(xx - xs[:, None]) / 1.2, 0, 1)
for y in range(90, 150):  # fork going right
    fx = xs[90] + (y - 90) * 0.18
    strip[y] = np.maximum(strip[y], np.clip(1.4 - np.abs(np.arange(SW) - fx) / 1.0, 0, 1))
# 2) tileable value noise 64x64
N = 64
g = rng.random((8, 8))
def vnoise(u, v):
    u = u * 8; v = v * 8
    i0 = np.floor(u).astype(int); j0 = np.floor(v).astype(int)
    fu = u - i0; fv = v - j0
    fu = fu * fu * (3 - 2 * fu); fv = fv * fv * (3 - 2 * fv)
    a = g[j0 % 8, i0 % 8]; b = g[j0 % 8, (i0 + 1) % 8]; c = g[(j0 + 1) % 8, i0 % 8]; d = g[(j0 + 1) % 8, (i0 + 1) % 8]
    return (a * (1 - fu) + b * fu) * (1 - fv) + (c * (1 - fu) + d * fu) * fv
def bilinear(t, u, v):
    H, W = t.shape
    x = np.clip(u * W - 0.5, 0, W - 1.001); y = np.clip(v * H - 0.5, 0, H - 1.001)
    x0 = x.astype(int); y0 = y.astype(int); fx = x - x0; fy = y - y0
    return (t[y0, x0] * (1 - fx) + t[y0, x0 + 1] * fx) * (1 - fy) + (t[y0 + 1, x0] * (1 - fx) + t[y0 + 1, x0 + 1] * fx) * fy
OW, OH = 128, 512
U, V = np.meshgrid((np.arange(OW) + 0.5) / OW, (np.arange(OH) + 0.5) / OH)
def bolt(seed, amp, t=0.0):
    r = np.random.default_rng(seed); ou, ov = r.random(2) * 10
    n = vnoise(U * 1.0 + ou, V * 2.0 + ov + t * 3) - 0.5
    n2 = vnoise(U * 2.0 + ov, V * 6.0 + ou - t * 5) - 0.5
    du = (n * 0.8 + n2 * 0.35) * amp
    return bilinear(strip, U + du, V)
def mask(img): return img > 0.5
def components(m):
    lab = np.zeros(m.shape, int); k = 0
    for sy, sx in zip(*np.nonzero(m)):
        if lab[sy, sx]: continue
        k += 1; st = [(sy, sx)]; lab[sy, sx] = k
        while st:
            y, x = st.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < m.shape[0] and 0 <= nx < m.shape[1] and m[ny, nx] and not lab[ny, nx]:
                        lab[ny, nx] = k; st.append((ny, nx))
    return k
def forked_rows(m):  # rows where the bolt shows 2+ separate segments
    d = np.diff(m.astype(int), axis=1)
    return int(((d == 1).sum(1) >= 2).sum())
def iou(a, b): return (a & b).sum() / max((a | b).sum(), 1)
base = bilinear(strip, U, V); mb = mask(base)
print("strip bytes R8", SW * SH, "noise bytes R8", N * N)
print("flipbook 16f 512x512 RGBA8 bytes", 16 * 512 * 512 * 4)
print("base components", components(mb), "forked rows", forked_rows(mb))
for amp in (0.05, 0.15, 0.3, 0.6):
    ms = [mask(bolt(s, amp)) for s in range(10)]
    comps = [components(m) for m in ms]; fr = [forked_rows(m) for m in ms]
    ious = [iou(ms[i], ms[j]) for i in range(10) for j in range(i + 1, 10)]
    print(f"amp {amp}: comps {min(comps)}-{max(comps)} forkedrows {min(fr)}-{max(fr)} pairIoU mean {np.mean(ious):.2f} max {np.max(ious):.2f}")
def col(img):
    c = np.clip(img, 0, 1)[..., None] * np.array([0.55, 0.95, 1.0]) + (np.clip(img, 0, 1) ** 4)[..., None] * 0.6
    return (np.clip(c + np.array([0.04, 0.05, 0.1]), 0, 1) * 255).astype(np.uint8)
gap = np.full((OH, 6, 3), 255, np.uint8)
rowA = [col(base)] + [col(bolt(s, 0.15)) for s in range(5)]
rowB = [col(bolt(s, 0.6)) for s in range(6)]
def join(r): 
    o = [];  [o.extend([p, gap]) for p in r]; return np.concatenate(o[:-1], 1)
Image.fromarray(np.concatenate([join(rowA), np.full((10, join(rowA).shape[1], 3), 255, np.uint8), join(rowB)], 0)).resize((6 * 134 // 1, 1034 // 1)).save(out + "/lightning_compare.png")
fr = []
for i in range(24):
    p = [col(bolt(s, 0.15, t=i * 0.02)) for s in range(3)]
    fr.append(Image.fromarray(join(p)).resize((396, 512)).quantize(48))
fr[0].save(out + "/lightning_anim.gif", save_all=True, append_images=fr[1:], duration=70, loop=0, optimize=True)
