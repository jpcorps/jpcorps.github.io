# Hölder Dither 따라 만들어 보기 (jpcorps.com 2026-12-14 글의 그림)
# 논문: Ergun Akleman, "Hölder Dither" (arXiv 2611.39169) 의 식을 보고 직접 새로 짠 코드
import numpy as np
from PIL import Image, ImageDraw
import os, sys
OUT = os.path.dirname(os.path.abspath(__file__))

def tri(t):                      # 삼각파 M(t): 선 위에서 0, 선과 선 한가운데서 1
    return 2.0 * np.abs(t - np.floor(t + 0.5))

def pencil(xx, yy, theta, T, ox=0.0, oy=0.0):  # 평행선 한 묶음(연필 한 자루)
    d = np.cos(theta) * (xx - ox) + np.sin(theta) * (yy - oy)
    return tri(d / T)

def holder(gs, p):                # 일반화 평균(횔더 평균)
    g = np.stack(gs)
    if p == np.inf:  return g.max(0)
    if p == -np.inf: return g.min(0)
    if p == 0:       return np.exp(np.log(np.maximum(g, 1e-9)).mean(0))
    if p < 0:
        out = (np.maximum(g, 1e-9) ** p).mean(0) ** (1 / p)
        return np.where((g <= 1e-9).any(0), 0.0, out)
    return (g ** p).mean(0) ** (1 / p)

def dither(f, G):                 # f > G 이면 흰색, 아니면 검정
    return (f > G).astype(np.float32)

def grid(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    return x + 0.5, y + 0.5

def save(a, name, scale=1):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(os.path.join(OUT, name)); return im

def label(im, text):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, 8 * len(text) + 8, 16], fill=255); d.text((4, 2), text, fill=0)
    return im

def row(ims, gap=6):
    w = sum(i.width for i in ims) + gap * (len(ims) - 1); h = max(i.height for i in ims)
    out = Image.new("L", (w, h), 255); x = 0
    for i in ims: out.paste(i, (x, 0)); x += i.width + gap
    return out

def col(ims, gap=6):
    w = max(i.width for i in ims); h = sum(i.height for i in ims) + gap * (len(ims) - 1)
    out = Image.new("L", (w, h), 255); y = 0
    for i in ims: out.paste(i, (0, y)); y += i.height + gap
    return out

# ---- 그림 1: 연필 한 자루, 밝기가 선 굵기가 된다 ----
n = 160; xx, yy = grid(n); T = 12
ims = []
for a in [0.2, 0.35, 0.5, 0.65, 0.8]:
    g = pencil(xx, yy, np.deg2rad(30), T)
    ims.append(label(Image.fromarray((dither(np.full_like(g, a), g) * 255).astype(np.uint8)), f"{a}"))
row(ims).save(os.path.join(OUT, "fig1_one_pencil.png"))
# 확인: 흰색 비율이 밝기 a 와 같은가
for a in [0.2, 0.5, 0.8]:
    g = pencil(*grid(512), np.deg2rad(30), T)
    print("one pencil a=%.2f white=%.3f" % (a, dither(np.full_like(g, a), g).mean()))

# ---- 그림 2: 연필 두 자루, 지수 p 만 바꾸기 (밝기 0.5 고정) ----
ps = [-np.inf, -1, 1, 2, 4, np.inf]
names = ["p=-inf(min)", "p=-1", "p=1", "p=2", "p=4", "p=+inf(max)"]
rows = []
for npen in [2, 3]:
    ims = []
    for p, nm in zip(ps, names):
        gs = [pencil(xx, yy, np.pi * i / npen + 0.2, T) for i in range(npen)]
        ims.append(label(Image.fromarray((dither(0.5, holder(gs, p)) * 255).astype(np.uint8)), nm))
    rows.append(row(ims))
col(rows).save(os.path.join(OUT, "fig2_p_sweep.png"))

# ---- 확인: p 가 커질수록 검정이 늘어나는가 ----
X, Y = grid(512)
gs2 = [pencil(X, Y, 0.2, T), pencil(X, Y, 0.2 + np.pi / 2, T)]
cov = []
for p in [-np.inf, -4, -1, 0, 1, 2, 4, 8, np.inf]:
    c = 1 - dither(0.5, holder(gs2, p)).mean(); cov.append((p, c))
    print("two pencils a=0.5 p=%s black=%.3f" % (p, c))

# ---- 시험 그림: 직접 만든 공 + 배경 그라데이션 ----
def test_image(n):
    x, y = grid(n); u = (x / n) * 2 - 1; v = (y / n) * 2 - 1
    bg = 0.85 - 0.45 * (y / n)
    r = 0.62; cx, cy = 0.05, 0.05
    dx, dy = (u - cx) / r, (v - cy) / r; d2 = dx * dx + dy * dy
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    L = np.array([-0.5, -0.6, 0.62]); L /= np.linalg.norm(L)
    shade = np.clip(dx * L[0] + dy * L[1] + nz * L[2], 0, 1) * 0.9 + 0.05
    img = np.where(d2 < 1, shade, bg)
    sh = ((u - 0.25) / 0.7) ** 2 + ((v - 0.78) / 0.12) ** 2   # 바닥 그림자
    img = np.where((d2 >= 1) & (sh < 1), img * (0.45 + 0.55 * sh), img)
    return img.astype(np.float32)

n = 320; f = test_image(n); xx, yy = grid(n); T = 7
ims = [label(Image.fromarray((f * 255).astype(np.uint8)), "input")]
for p, nm in [(np.inf, "p=+inf"), (2, "p=2"), (-np.inf, "p=-inf")]:
    gs = [pencil(xx, yy, np.deg2rad(45), T), pencil(xx, yy, np.deg2rad(135), T)]
    ims.append(label(Image.fromarray((dither(f, holder(gs, p)) * 255).astype(np.uint8)), nm))

row(ims).save(os.path.join(OUT, "fig3_sphere_p.png"))

# ---- 그림 4: 방향을 그림에 맞추기 (조각별로 고정된 방향) ----
def blur(a, r):
    k = np.ones(2 * r + 1) / (2 * r + 1)
    a = np.apply_along_axis(lambda m: np.convolve(np.pad(m, r, mode='edge'), k, 'valid'), 0, a)
    return np.apply_along_axis(lambda m: np.convolve(np.pad(m, r, mode='edge'), k, 'valid'), 1, a)

def sample(img, x, y):
    n = img.shape[0]
    xi = np.clip(np.round(x - 0.5).astype(int), 0, n - 1); yi = np.clip(np.round(y - 0.5).astype(int), 0, n - 1)
    return img[yi, xi]

def adaptive(f, K=8, R=6.0, T=7, p=np.inf, npen=2, tangent=False):
    s = blur(f, 3); xx, yy = grid(f.shape[0])
    phis = [np.pi * k / K for k in range(K)]          # 방향 후보 (선은 앞뒤 구분이 없으니 반 바퀴)
    C = np.stack([np.abs(sample(s, xx - 0.1 * R * np.cos(ph), yy - 0.1 * R * np.sin(ph))
                         - sample(s, xx + R * np.cos(ph), yy + R * np.sin(ph))) for ph in phis])
    kstar = C.argmax(0)
    G = np.zeros_like(f)
    for k, ph in enumerate(phis):                     # 방향 조각마다 고정된 연필로 계산
        th = ph + (np.pi / 2 if tangent else 0.0)
        gs = [pencil(xx, yy, th + np.pi * i / npen, T) for i in range(npen)]
        Gk = holder(gs, p) if npen > 1 else gs[0]
        G = np.where(kstar == k, Gk, G)
    return dither(f, G)

ims = [label(Image.fromarray((adaptive(f, npen=1) * 255).astype(np.uint8)), "1 pencil, gradient"),
       label(Image.fromarray((adaptive(f, npen=1, tangent=True) * 255).astype(np.uint8)), "1 pencil, tangent"),
       label(Image.fromarray((adaptive(f, npen=2) * 255).astype(np.uint8)), "2 pencils, p=+inf")]
row(ims).save(os.path.join(OUT, "fig4_adaptive.png"))

# ---- 그림 5: 지수를 자리마다 다르게 (밝은 곳은 점, 어두운 곳은 그물) ----
gs = [pencil(xx, yy, np.deg2rad(45), T), pencil(xx, yy, np.deg2rad(135), T)]
Gmax, Gmin = holder(gs, np.inf), holder(gs, 2)
t = np.clip((0.7 - f) / 0.4, 0, 1)               # 어두울수록 max 쪽
G = (1 - t) * Gmin + t * Gmax
row([label(Image.fromarray((dither(f, G) * 255).astype(np.uint8)), "blend p=2 / p=+inf")]).save(os.path.join(OUT, "fig5_blend.png"))
print("done")

# ---- 그림 6: 같은 밝기 0.5 인데 p 에 따라 검정 비율이 달라진다 ----
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
pv = np.linspace(-8, 8, 81); covs = [1 - dither(0.5, holder(gs2, float(p))).mean() for p in pv]
plt.figure(figsize=(6, 3.2), dpi=110)
plt.plot(pv, covs, lw=2); plt.axhline(0.5, ls="--", c="gray", lw=1)
plt.axhline(0.25, ls=":", c="gray", lw=1); plt.axhline(0.75, ls=":", c="gray", lw=1)
plt.xlabel("Holder exponent p  (2 pencils, input = 0.5)"); plt.ylabel("black coverage")
plt.ylim(0.2, 0.8); plt.grid(alpha=0.3); plt.tight_layout(); plt.savefig(os.path.join(OUT, "fig6_coverage.png"))
print("fig6 p=-8 %.3f p=8 %.3f" % (covs[0], covs[-1]))
