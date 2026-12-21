# GPT-Ada 게임 개발 글 설명 그림 (numpy + matplotlib). 실행: python3 make_figures.py
import numpy as np, matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["axes.unicode_minus"] = False
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon
from matplotlib import font_manager as fm
import os
fm.fontManager.addfont("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc")
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
OUT = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)

# ---------- 1. 나뭇결이 조각 사이로 이어지는가 ----------
W, H = 400, 260
yy, xx = np.mgrid[0:H, 0:W].astype(float)
def grain(x, y, cx=-120.0, cy=130.0, seed=0):
    r = np.hypot(x - cx, (y - cy) * 2.2)
    n = np.sin(x * 0.045 + seed) * 4 + np.sin(y * 0.08 + seed * 2) * 3
    v = 0.5 + 0.5 * np.sin((r + n) * 0.35)
    return v
def wood_rgb(v):
    a = np.array([0.80, 0.60, 0.38]); b = np.array([0.55, 0.36, 0.20])
    return a[None, None] * (1 - v[..., None]) + b[None, None] * v[..., None]
# Voronoi 조각 9개
seeds = np.c_[rng.uniform(20, W - 20, 9), rng.uniform(20, H - 20, 9)]
d = (xx[..., None] - seeds[:, 0]) ** 2 + (yy[..., None] - seeds[:, 1]) ** 2
label = d.argmin(-1)
center = np.array([W / 2, H / 2])
offs = (seeds - center) * 0.22

def exploded(per_piece_random):
    img = np.ones((H + 120, W + 140, 3))
    for k in range(len(seeds)):
        m = label == k
        ys, xs = np.nonzero(m)
        ox, oy = offs[k]
        tx = (xs + 70 + ox).astype(int); ty = (ys + 60 + oy).astype(int)
        if per_piece_random:
            ang = rng.uniform(0, np.pi); s = rng.uniform(0.6, 1.6)
            u = (xs * np.cos(ang) - ys * np.sin(ang)) * s
            w = (xs * np.sin(ang) + ys * np.cos(ang)) * s
            v = grain(u + rng.uniform(-200, 200), w, seed=k)
        else:
            v = grain(xs.astype(float), ys.astype(float))
        img[ty, tx] = wood_rgb(v[None])[0]
    return img

full = np.ones((H + 120, W + 140, 3)); full[60:60 + H, 70:70 + W] = wood_rgb(grain(xx, yy))
good = exploded(False); bad = exploded(True)
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
for a, im, t in zip(ax, [full, good, bad],
                    ["① 부서지기 전 나무 토막", "② 결을 '토막 기준'으로 칠한 조각\n(벌어져도 무늬가 이어져 보임)",
                     "③ 조각마다 따로 칠한 조각\n(무늬가 제각각이라 가짜 티가 남)"]):
    a.imshow(im); a.set_title(t, fontsize=13); a.axis("off")
plt.tight_layout(); plt.savefig(f"{OUT}/grain_continuity.png", dpi=110); plt.close()

# ---------- 2. 충돌 모양: 조각 그대로 vs 볼록 껍질 ----------
def convex_hull(P):
    P = sorted(map(tuple, P))
    def cross(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return np.array(lo[:-1] + up[:-1])
t = np.linspace(0, 2 * np.pi, 46, endpoint=False)
r = 1 + 0.18 * np.sin(5 * t) + 0.12 * rng.standard_normal(len(t))
r[10:14] *= 0.55; r[30:33] *= 0.6
frag = np.c_[r * np.cos(t) * 1.3, r * np.sin(t)]
hull = convex_hull(frag)
fig, ax = plt.subplots(1, 2, figsize=(11, 5.2))
for a, title in zip(ax, [f"조각 모양 그대로 충돌\n점 {len(frag)}개, 오목한 곳까지 계산",
                         f"볼록 껍질(Convex Hull)로 충돌\n점 {len(hull)}개, 계산이 훨씬 가벼움"]):
    a.add_patch(Polygon(frag, closed=True, fc=(0.80, 0.60, 0.38), ec=(0.4, 0.25, 0.1), lw=1.5))
    a.set_xlim(-1.9, 1.9); a.set_ylim(-1.45, 1.45); a.set_aspect("equal"); a.axis("off"); a.set_title(title, fontsize=13)
ax[0].plot(frag[:, 0], frag[:, 1], "o", ms=3, c="k")
ax[1].add_patch(Polygon(hull, closed=True, fill=False, ec="crimson", lw=2.5))
ax[1].plot(hull[:, 0], hull[:, 1], "o", ms=5, c="crimson")
plt.subplots_adjust(top=0.84, bottom=0.02, left=0.02, right=0.98); plt.savefig(f"{OUT}/collision_hull.png", dpi=110); plt.close()
print("frag pts", len(frag), "hull pts", len(hull))

# ---------- 3. 부서지는 오리 한 개를 만드는 순서 ----------
steps = ["디자인\n참고 그림", "통째 3D 모델\n(나무 오리)", "큰 조각 16개", "작은 조각 37개",
         "조각마다 메시·텍스처\n+ 나뭇결 잇기", "조각별\n충돌 모양", "Geometry\nCollection", "언리얼 Chaos 물리로\n깨물면 부서짐"]
fig, ax = plt.subplots(figsize=(16, 2.3)); ax.axis("off"); ax.set_xlim(0, len(steps) * 2); ax.set_ylim(0, 1.7)
for i, s in enumerate(steps):
    c = "#f3e3c9" if i < 5 else "#d9e8f5"
    ax.add_patch(FancyBboxPatch((i * 2 + 0.1, 0.45), 1.75, 1.1, boxstyle="round,pad=0.05", fc=c, ec="#555"))
    ax.text(i * 2 + 0.975, 1.0, s, ha="center", va="center", fontsize=11.5)
    if i < len(steps) - 1:
        ax.annotate("", xy=(i * 2 + 2.08, 1.0), xytext=(i * 2 + 1.9, 1.0), arrowprops=dict(arrowstyle="->", lw=1.6))
ax.text(5, 0.12, "아트 쪽 일 (모양·무늬)", ha="center", fontsize=11, color="#8a5a1f")
ax.text(13, 0.12, "기술 쪽 일 (엔진에 넣고 물리 연결)", ha="center", fontsize=11, color="#2a5d8a")
plt.tight_layout(); plt.savefig(f"{OUT}/duck_pipeline.png", dpi=110); plt.close()

# ---------- 4. 원문 예시의 세 단계 (캐릭터 → 애니 → 이펙트) ----------
cols = [("1단계: 캐릭터", "넣는 것: 2D 참고 그림 + 지시문",
         "받는 것: 재질·리그가 들어간 GLB\n+ 빙 도는 10초 영상"),
        ("2단계: 애니메이션", "넣는 것: 1단계 GLB + 짧은 설명",
         "받는 것: Idle·Walk·Jump·Landing 클립\n+ 조작해 보는 HTML 데모\n+ 20초 미리보기 영상"),
        ("3단계: 이펙트", "넣는 것: 2단계 GLB + 이펙트 설명",
         "받는 것: 이펙트 붙은 GLB\n+ 소리까지 들어간 미리보기")]
fig, ax = plt.subplots(figsize=(15, 3.0)); ax.axis("off"); ax.set_xlim(0, 15); ax.set_ylim(-0.2, 3.8)
for i, (h, a_, b_) in enumerate(cols):
    x = i * 5 + 0.2
    ax.add_patch(FancyBboxPatch((x, 0.3), 4.3, 3.3, boxstyle="round,pad=0.05", fc="#eef3f8", ec="#555"))
    ax.text(x + 2.15, 3.25, h, ha="center", fontsize=14, weight="bold")
    ax.text(x + 2.15, 2.55, a_, ha="center", fontsize=11.5)
    ax.text(x + 2.15, 1.35, b_, ha="center", va="center", fontsize=11.5)
    if i < 2:
        ax.annotate("", xy=(x + 4.85, 1.9), xytext=(x + 4.45, 1.9), arrowprops=dict(arrowstyle="->", lw=2))
ax.text(7.5, 0.0, "각 단계의 '생각하는 양'(Light 부터 Pro, 최대 12시간 연속 실행)을 올릴수록 결과가 좋아진다는 게 원문 주장",
        ha="center", fontsize=11, color="#444")
plt.tight_layout(); plt.savefig(f"{OUT}/three_stages.png", dpi=110); plt.close()
print("done")
