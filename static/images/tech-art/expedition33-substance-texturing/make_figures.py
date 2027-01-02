# 33원정대 텍스처링 발표 소개글의 그림. numpy + matplotlib, 몇 초.
# 실제 Substance Painter 가 아니라, 발표에서 말한 레이어 순서를 numpy 로 흉내 낸 장난감입니다.
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.dirname(os.path.abspath(__file__))
R = {}
rng = np.random.default_rng(33)
N = 384

def blur(a, r):
    # 박스 블러 3번 = 가우시안 비슷
    for _ in range(3):
        for ax_ in (0, 1):
            p = np.pad(a, [(r + 1, r)] if a.ndim == 1 else ([(r + 1, r), (0, 0)] if ax_ == 0 else [(0, 0), (r + 1, r)]), mode="edge")
            c = np.cumsum(p, axis=ax_)
            a = (np.take(c, range(2 * r + 1, c.shape[ax_]), axis=ax_) - np.take(c, range(0, c.shape[ax_] - 2 * r - 1), axis=ax_)) / (2 * r + 1)
    return a

def noise(n, cell, seed):
    g = np.random.default_rng(seed).random((n // cell + 3, n // cell + 3))
    up = np.kron(g, np.ones((cell, cell)))[:n, :n]
    return blur(up, max(1, cell // 2))

def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

yy, xx = np.mgrid[0:N, 0:N] / N

# ---------- 갑옷 판 높이 ----------
def armor_height():
    # 둥근 사각 판
    dx = np.maximum(np.abs(xx - 0.5) - 0.34, 0); dy = np.maximum(np.abs(yy - 0.5) - 0.36, 0)
    d = np.sqrt(dx ** 2 + dy ** 2) - 0.06
    h = smooth(0.0, -0.035, d) * 0.6
    # 아르데코 햇살 무늬 (가운데 아래에서 퍼지는 띠)
    cx, cy = 0.5, 0.82
    ang = np.arctan2(yy - cy, xx - cx); rad = np.hypot(xx - cx, yy - cy)
    rays = smooth(0.55, 0.85, np.cos(ang * 18)) * smooth(0.12, 0.16, rad) * smooth(0.55, 0.5, rad)
    h += rays * 0.18 * (h > 0.3)
    # 가로 홈
    h -= smooth(0.012, 0.0, np.abs(yy - 0.24)) * 0.2 * (h > 0.3)
    # 리벳
    for px in (0.2, 0.35, 0.5, 0.65, 0.8):
        for py in (0.13,):
            r = np.hypot(xx - px, yy - py)
            h += np.sqrt(np.clip(1 - (r / 0.025) ** 2, 0, 1)) * 0.12
    return blur(h, 1)

def ao_of(h, scales=((6, 2.2), (18, 1.4))):
    occ = np.zeros_like(h)
    for r, k in scales:
        occ += np.clip(blur(h, r) - h, 0, None) * k
    return np.clip(1 - occ * 4, 0, 1)

def curvature_of(h):
    hs = blur(h, 2)
    lap = (np.roll(hs, 1, 0) + np.roll(hs, -1, 0) + np.roll(hs, 1, 1) + np.roll(hs, -1, 1) - 4 * hs) * N * 0.5
    cv = -lap
    convex = np.clip(cv / np.percentile(np.abs(cv), 99), 0, 1)
    concave = np.clip(-cv / np.percentile(np.abs(cv), 99), 0, 1)
    return convex, concave

def normal_y(h):
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * N * 0.5
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * N * 0.5
    n = np.stack([-gx, -gy, np.ones_like(h) * 3.0], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n

h = armor_height()
ao = ao_of(h)
cvx, ccv = curvature_of(h)
nrm = normal_y(h)
top = np.clip(-nrm[..., 1] * 2.2 + 0.0, 0, 1)   # 위쪽을 향한 면 (화면 위 = -y)
topgrad = 1 - yy                                # 위가 밝은 그라디언트

gray = np.full((N, N), 0.62)
s1 = gray.copy()
s2 = s1 * (0.35 + 0.65 * ao)                                  # AO 곱하기
s3 = s2 + (1 - s2) * cvx * 0.75                               # 커버처 오버레이(밝게)
s4 = s3 * (1 - ccv * 0.55)                                    # 뒤집은 커버처 = 캐비티(어둡게)
s5 = s4 + (1 - s4) * top * 0.55 + (1 - s4) * topgrad * 0.12                     # 라이트 제너레이터
# 그 위에 스마트 머티리얼: 흑요석 + 가장자리 금
obs = np.stack([0.16, 0.15, 0.2]) * (0.4 + 1.3 * s5[..., None]) + noise(N, 24, 5)[..., None] * 0.05
gold_mask = smooth(0.25, 0.55, cvx * 0.9 + (1 - ao) * 0.0) * (h > 0.25)
gold_mask = np.clip(gold_mask + smooth(0.9, 1.0, rays_mask := (h > 0.66).astype(float) * 0) , 0, 1)
gold = np.stack([0.86, 0.66, 0.30]) * (0.5 + 0.6 * s5[..., None])
dark_gold = np.stack([0.42, 0.30, 0.12]) * (0.5 + 0.6 * s5[..., None])
rust = smooth(0.45, 0.6, noise(N, 12, 9)) * (1 - ao) * 1.5
gcol = gold * (1 - np.clip(rust, 0, 1)[..., None]) + dark_gold * np.clip(rust, 0, 1)[..., None]
final = obs * (1 - gold_mask[..., None]) + gcol * gold_mask[..., None]
final = np.clip(final, 0, 1)
R["fig2_gold_cover_pct"] = round(float(gold_mask.mean() * 100), 1)

fig, axs = plt.subplots(2, 3, figsize=(11.5, 8.6), layout="constrained")
panels = [(s1, "① 회색 바탕, 러프니스 1", "반사를 없애서 형태만 보이게 합니다"),
          (s2, "② AO를 곱하기(multiply)", "홈과 틈이 어두워져 부피가 생깁니다"),
          (s3, "③ 커버처를 오버레이", "튀어나온 모서리가 밝아집니다"),
          (s4, "④ 커버처를 뒤집어 캐비티로", "오목한 곳이 한 번 더 어두워집니다"),
          (s5, "⑤ 라이트 제너레이터", "위에서 빛을 받은 듯 윗면이 밝아집니다"),
          (final, "⑥ 그다음 스마트 머티리얼", "흑요석 위에 가장자리 금을 얹었습니다")]
for ax, (img, t, sub) in zip(axs.flat, panels):
    ax.imshow(img if img.ndim == 3 else img, cmap=None if img.ndim == 3 else "gray", vmin=0, vmax=1)
    ax.set_title(t, fontsize=12, weight="bold"); ax.set_xlabel(sub, fontsize=9.5); ax.set_xticks([]); ax.set_yticks([])
fig.suptitle("발표의 'Base' 레이어 순서를 흉내 낸 장난감 (색만, 조명 없음)", fontsize=14, weight="bold")
fig.savefig(f"{OUT}/fig2_base_stack.png", dpi=110); plt.close(fig)

# ---------- 그림 3: 마스크 가장자리 깨기 ----------
def stone_height():
    h = np.zeros((N, N))
    rects = [(0.08, 0.1, 0.42, 0.42), (0.52, 0.08, 0.9, 0.36), (0.1, 0.52, 0.5, 0.9), (0.56, 0.46, 0.92, 0.92)]
    for x0, y0, x1, y1 in rects:
        inside = (xx > x0) & (xx < x1) & (yy > y0) & (yy < y1)
        h = np.maximum(h, inside * 0.5)
    return blur(h, 2)
hs = stone_height()
ao_s = ao_of(hs, ((10, 3.0),))
cvx_s, _ = curvature_of(hs)
def warp(img, amt, seed):
    wx = (noise(N, 32, seed) - 0.5) * amt; wy = (noise(N, 32, seed + 1) - 0.5) * amt
    ix = np.clip((xx + wx) * N, 0, N - 1).astype(int); iy = np.clip((yy + wy) * N, 0, N - 1).astype(int)
    return img[iy, ix]
ao_w = warp(ao_s, 0.18, 3)
ao_b = ao_w * (0.75 + 0.25 * smooth(0.3, 0.7, noise(N, 10, 7)))
cv_w = warp(cvx_s, 0.18, 3)
cv_b = np.clip(cv_w * 0.8 + warp(cvx_s, 0.06, 11) * smooth(0.45, 0.65, noise(N, 6, 13)) * 0.4, 0, 1)
fig, axs = plt.subplots(2, 3, figsize=(11.5, 8.2), layout="constrained")
rows = [(1 - ao_s, 1 - ao_w, 1 - ao_b, "AO 마스크"), (cvx_s, cv_w, cv_b, "커버처 마스크")]
titles = ["스마트 마스크 그대로", "+ 워프(warp)로 가장자리 흔들기", "+ 한 겹 더, 얕게 깨기"]
for r, row in enumerate(rows):
    for c in range(3):
        ax = axs[r, c]; ax.imshow(row[c], cmap="magma", vmin=0, vmax=1)
        ax.set_xticks([]); ax.set_yticks([])
        if r == 0: ax.set_title(titles[c], fontsize=12, weight="bold")
        if c == 0: ax.set_ylabel(row[3], fontsize=12)
fig.suptitle("반듯한 선은 가짜 티가 납니다: 마스크를 흔들고 한 겹 더 깨기", fontsize=14, weight="bold")
fig.savefig(f"{OUT}/fig3_mask_breakup.png", dpi=110); plt.close(fig)

# ---------- 그림 4: 큰 세트의 마스크 워크플로 ----------
# 기둥 하나: 세로 홈 + 위아래 띠
hc = np.zeros((N, N))
hc += (np.abs(xx - 0.5) < 0.32) * 0.4
hc -= smooth(0.55, 0.9, np.cos((xx - 0.5) * 2 * np.pi * 7)) * 0.12 * (np.abs(xx - 0.5) < 0.28) * (yy > 0.2) * (yy < 0.8)
for yb in (0.12, 0.88):
    hc += (np.abs(yy - yb) < 0.07) * (np.abs(xx - 0.5) < 0.4) * 0.25
hc = blur(hc, 2)
mask_col = (hc > 0.05).astype(float)
ao_c = ao_of(hc, ((8, 3.0),)); cvx_c, ccv_c = curvature_of(hc)
def tile_texture(seed, base, var):
    t = noise(96, 8, seed) * 0.6 + noise(96, 3, seed + 1) * 0.4
    t = np.tile(t, (N // 96 + 1, N // 96 + 1))[:N, :N]     # 타일링 반복
    return np.stack([base[i] + (t - 0.5) * var for i in range(3)], -1)
base1 = tile_texture(1, (0.72, 0.68, 0.6), 0.25)
bg = np.ones((N, N, 3)) * 0.93
def comp(img):
    return img * mask_col[..., None] + bg * (1 - mask_col[..., None])
p1 = comp(base1)
p2 = comp(np.clip(base1 * (0.45 + 0.55 * ao_c)[..., None] + cvx_c[..., None] * 0.35 * (1 - base1) - ccv_c[..., None] * 0.2, 0, 1))
# RGB 마스크 한 장: R=페인트 덧칠, G=금, B=흘러내린 페인트
m_r = smooth(0.55, 0.68, warp(noise(N, 40, 21), 0.1, 22)) * smooth(0.75, 0.5, yy) * smooth(0.2, 0.3, yy)
m_g = smooth(0.3, 0.6, cvx_c) * ((np.abs(yy - 0.12) < 0.08) | (np.abs(yy - 0.88) < 0.08))
drip = np.zeros((N, N))
for i, x0 in enumerate(rng.uniform(0.22, 0.78, 9)):
    L = rng.uniform(0.25, 0.6)
    drip += smooth(0.012, 0.004, np.abs(xx - x0 - 0.01 * np.sin(yy * 30 + i))) * (yy > 0.18) * (yy < 0.18 + L) * smooth(0.18 + L, 0.18 + L - 0.05, yy)
m_b = np.clip(drip, 0, 1)
rgbmask = np.stack([m_r, m_g, m_b], -1) * mask_col[..., None]
def finalize(base, hue_paint, gold_c):
    c = np.clip(base * (0.45 + 0.55 * ao_c)[..., None] + cvx_c[..., None] * 0.35 * (1 - base) - ccv_c[..., None] * 0.2, 0, 1)
    c = c * (1 - m_r[..., None] * 0.8) + np.array(hue_paint) * m_r[..., None] * 0.8
    c = c * (1 - m_g[..., None]) + np.array(gold_c) * (0.6 + 0.5 * cvx_c[..., None]) * m_g[..., None]
    c = c * (1 - m_b[..., None] * 0.85) + np.array([0.85, 0.2, 0.25]) * m_b[..., None] * 0.85
    return comp(np.clip(c, 0, 1))
p4 = finalize(base1, (0.95, 0.86, 0.8), (0.88, 0.68, 0.3))
base2 = tile_texture(7, (0.25, 0.22, 0.24), 0.2)
p5 = finalize(base2, (0.12, 0.1, 0.12), (0.9, 0.7, 0.32))
base3 = tile_texture(4, (0.55, 0.2, 0.18), 0.25)
p6 = finalize(base3, (0.9, 0.55, 0.35), (0.92, 0.78, 0.4))
fig, axs = plt.subplots(2, 3, figsize=(11.5, 8.8), layout="constrained")
pan = [(p1, "① 타일링 바탕 텍스처만", "아직 형태가 잘 안 읽힙니다"),
       (p2, "② + 커버처·AO 마스크", "형태가 훨씬 잘 읽힙니다"),
       (rgbmask, "③ RGB 마스크 한 장", "빨강=덧칠, 초록=금, 파랑=흐른 페인트"),
       (p4, "④ 합친 결과", "마스크마다 색과 재질을 얹었습니다"),
       (p5, "⑤ 같은 기둥, 다른 레벨", "바탕만 흑금 분위기로 바꿨습니다"),
       (p6, "⑥ 또 다른 레벨", "엔진 파라미터만 바꾼 변형입니다")]
for ax, (img, t, sub) in zip(axs.flat, pan):
    ax.imshow(img); ax.set_title(t, fontsize=12, weight="bold"); ax.set_xlabel(sub, fontsize=9.5)
    ax.set_xticks([]); ax.set_yticks([])
fig.suptitle("큰 건축물용 마스크 워크플로를 흉내 낸 장난감", fontsize=14, weight="bold")
fig.savefig(f"{OUT}/fig4_mask_workflow.png", dpi=110); plt.close(fig)

# ---------- 그림 5: 그림처럼 뭉개기 (쿠와하라 필터로 흉내) ----------
def kuwahara(img, r):
    out = np.zeros_like(img)
    lum = img.mean(-1)
    pad = lambda a: np.pad(a, [(r, r), (r, r)] + ([(0, 0)] if a.ndim == 3 else []), mode="edge")
    def box_mean(a):
        p = pad(a); c = p.cumsum(0).cumsum(1)
        c = np.pad(c, [(1, 0), (1, 0)] + ([(0, 0)] if a.ndim == 3 else []))
        res = {}
        for name, (oy, ox) in {"tl": (-r, -r), "tr": (-r, 0), "bl": (0, -r), "br": (0, 0)}.items():
            y0 = np.arange(N)[:, None] + r + oy; x0 = np.arange(N)[None, :] + r + ox
            y1 = y0 + r + 1; x1 = x0 + r + 1
            s = c[y1, x1] - c[y0, x1] - c[y1, x0] + c[y0, x0]
            res[name] = s / ((r + 1) ** 2)
        return res
    m = box_mean(img); m2 = box_mean(lum ** 2); ml = box_mean(lum)
    var = np.stack([m2[k] - ml[k] ** 2 for k in ("tl", "tr", "bl", "br")])
    pick = var.argmin(0)
    means = np.stack([m[k] for k in ("tl", "tr", "bl", "br")])
    return np.take_along_axis(means, pick[None, ..., None], 0)[0]
# 시끄러운 사실적 텍스처: 나뭇결 비슷한 무늬 + 잔노이즈
wood = 0.5 + 0.5 * np.sin((xx * 3 + noise(N, 48, 31) * 2.5) * 2 * np.pi * 4)
src = np.stack([0.45 + 0.35 * wood, 0.3 + 0.22 * wood, 0.18 + 0.12 * wood], -1)
src = np.clip(src + (rng.random((N, N, 1)) - 0.5) * 0.35 + (noise(N, 4, 41)[..., None] - 0.5) * 0.4, 0, 1)
k1 = kuwahara(src, 4); k2 = kuwahara(k1, 6)
def hf(img):  # 잔무늬 양: 원본과 살짝 흐린 것의 차이
    l = img.mean(-1); return float(np.abs(l - blur(l, 2)).mean())
R["fig5_detail_src"] = round(hf(src), 4); R["fig5_detail_k2"] = round(hf(k2), 4)
fig, axs = plt.subplots(1, 3, figsize=(11.5, 4.6), layout="constrained")
for ax, img, t in zip(axs, (src, k1, k2), ("원본: 잔노이즈가 많습니다", "필터 한 번", "한 번 더: 붓으로 뭉갠 느낌")):
    ax.imshow(img); ax.set_title(t, fontsize=12, weight="bold"); ax.set_xticks([]); ax.set_yticks([])
fig.suptitle("잔노이즈를 붓자국 덩어리로 바꾸는 필터의 원리 (쿠와하라 필터로 흉내)", fontsize=13.5, weight="bold")
fig.savefig(f"{OUT}/fig5_stylize.png", dpi=110); plt.close(fig)

# ---------- 그림 1: 개념도 ----------
def box(ax, x, y, w, h, fc, ec, title, sub="", fs=11.5, sfs=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.6))
    ax.text(x + w / 2, y + h * (0.7 if sub else 0.5), title, ha="center", va="center", fontsize=fs, weight="bold")
    if sub: ax.text(x + w / 2, y + h * 0.33, sub, ha="center", va="center", fontsize=sfs, color="#333")
def arrow(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=2, color="#555"))
fig, ax = plt.subplots(figsize=(12, 6.4))
ax.set_xlim(0, 12); ax.set_ylim(0, 6.4); ax.axis("off")
ax.set_title("33원정대 텍스처링을 한 장으로: 적은 사람으로 많은 에셋을 칠한 방법", fontsize=14, weight="bold")
box(ax, 0.2, 4.2, 3.2, 1.6, "#fff6dc", "#c9a227", "문제", "전담 머티리얼 아티스트 없음\n텍스처 에셋 약 1,000개\n캐릭터 약 120명, 레벨 수십 개", sfs=9)
box(ax, 4.2, 4.2, 3.6, 1.6, "#eef3fb", "#4a7fc1", "스마트 머티리얼 창고", "흑금 메탈, 흑요석, 대리석,\n'원정대 금' 등을 만들어 두고\n캐릭터·배경이 같이 씁니다", sfs=9)
box(ax, 8.6, 4.2, 3.2, 1.6, "#eaf6ea", "#4a9a4a", "결과", "드래그 앤 드롭 + 살짝 조정\n갑옷 한 벌 약 1시간\n캐릭터와 배경의 느낌이 한결같음", sfs=9)
arrow(ax, 3.45, 5.0, 4.15, 5.0); arrow(ax, 7.85, 5.0, 8.55, 5.0)
ax.text(6.0, 3.75, "이 창고가 잘 먹히게 받쳐 주는 네 가지", ha="center", fontsize=11.5, weight="bold", color="#444")
items = [("'Base' 레이어", "회색 + AO + 커버처\n+ 캐비티 + 빛\n형태부터 잡습니다"),
         ("UV로 나누기", "재봉선 따라 자르고\nUV 셸 선택으로\n재질을 나눕니다"),
         ("마스크 워크플로", "큰 건물은 타일 텍스처\n+ RGB 마스크로\n레벨마다 재사용합니다"),
         ("스타일라이즈 필터", "사실적 텍스처를\n붓자국 느낌으로\n한 번에 바꿉니다")]
for i, (a, b) in enumerate(items):
    box(ax, 0.2 + i * 2.95, 1.2, 2.7, 2.2, "white", "#888", a, b, fs=11, sfs=9)
ax.text(6.0, 0.55, "공통 원칙: 명암·재질·색 모두 대비를 크게. 손으로 칠하는 일은 최소로.", ha="center", fontsize=10.5, color="#2d5d99")
fig.savefig(f"{OUT}/fig1_concept.png", dpi=110, bbox_inches="tight"); plt.close(fig)

json.dump(R, open(f"{OUT}/result.json", "w"), ensure_ascii=False, indent=1)
print(R)
