# 추가 설명 그림 (numpy + matplotlib). 실행: python3 make_figures2.py
import numpy as np, matplotlib, os
matplotlib.use("Agg")
matplotlib.rcParams["axes.unicode_minus"] = False
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Polygon
from matplotlib import font_manager as fm
fm.fontManager.addfont("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc")
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
OUT = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(3)

# ---------- 5. 큰 조각 16개 → 작은 조각 37개 (2단계 깨기) ----------
W, H = 300, 220
yy, xx = np.mgrid[0:H, 0:W].astype(float)
inside = ((xx - 150) / 140) ** 2 + ((yy - 110) / 100) ** 2 < 1   # 오리 몸통 대신 타원
def voronoi(seeds, mask):
    d = (xx[..., None] - seeds[:, 0]) ** 2 + (yy[..., None] - seeds[:, 1]) ** 2
    lab = d.argmin(-1); lab[~mask] = -1; return lab
big_seeds = np.c_[rng.uniform(15, 285, 16), rng.uniform(15, 205, 16)]
big = voronoi(big_seeds, inside)
# 작은 조각: 큰 조각 중 6개를 골라 그 안을 다시 쪼갬 (합계 37개가 되게)
small = np.full_like(big, -1)
counts = [9, 7, 6, 6, 5, 4]  # 합 37
chosen = rng.choice(16, len(counts), replace=False)
nid = 0
for k, n in zip(chosen, counts):
    m = big == k
    ys, xs = np.nonzero(m)
    idx = rng.choice(len(xs), n, replace=False)
    s = np.c_[xs[idx], ys[idx]].astype(float)
    sub = voronoi(s, m)
    small[m] = sub[m] + nid; nid += n
def colorize(lab, n, edge=True):
    cmap = plt.get_cmap("tab20")
    img = np.ones((H, W, 3))
    for k in range(n):
        img[lab == k] = cmap(k % 20)[:3]
    if edge:
        e = (np.diff(lab, axis=0, prepend=lab[:1]) != 0) | (np.diff(lab, axis=1, prepend=lab[:, :1]) != 0)
        img[e & (lab >= 0)] = 0.15
    return img
whole = np.ones((H, W, 3)); whole[inside] = (0.80, 0.60, 0.38)
img_big = colorize(big, 16)
img_small = np.ones((H, W, 3)); img_small[inside] = (0.88, 0.88, 0.88)
cm = plt.get_cmap("tab20")
for k in range(nid):
    img_small[small == k] = cm(k % 20)[:3]
e = (np.diff(big, axis=0, prepend=big[:1]) != 0) | (np.diff(big, axis=1, prepend=big[:, :1]) != 0)
e2 = (np.diff(small, axis=0, prepend=small[:1]) != 0) | (np.diff(small, axis=1, prepend=small[:, :1]) != 0)
img_small[(e | e2) & inside] = 0.15
fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
for a, im, t in zip(ax, [whole, img_big, img_small],
                    ["① 통째 모델", "② 1단계: 큰 조각 16개\n(크게 한 입 물었을 때)", "③ 2단계: 큰 조각 몇 개를 다시 쪼갠\n작은 조각 37개 (잘게 부서질 때)"]):
    a.imshow(im); a.set_title(t, fontsize=13); a.axis("off")
plt.tight_layout(); plt.savefig(f"{OUT}/fracture_levels.png", dpi=110); plt.close()
print("small pieces", nid)

# ---------- 6. 한 입의 크기: 커질수록 같은 '한 입'이 다른 물건을 문다 ----------
fig, ax = plt.subplots(figsize=(14, 4.2)); ax.axis("off"); ax.set_xlim(0, 14); ax.set_ylim(0, 4.2)
stages = [("스테이플러", 0.35, "연필, 나무 장난감"), ("주먹만 한 크기", 0.7, "책, 의자 다리"),
          ("사람만 한 크기", 1.2, "탁자, 문짝"), ("집채만 한 크기", 1.8, "벽, 지붕, 집 한 채")]
x = 1.0
for i, (n, r, food) in enumerate(stages):
    ax.add_patch(Circle((x, 2.1), r, fc="#9bb8d3", ec="#335"))
    ax.add_patch(Polygon([[x + r * 0.2, 2.1], [x + r, 2.1 + r * 0.45], [x + r, 2.1 - r * 0.45]], fc="white", ec="none"))
    ax.text(x, 2.1 - r - 0.35, n, ha="center", fontsize=12.5, weight="bold")
    ax.text(x, 2.1 - r - 0.75, "무는 것: " + food, ha="center", fontsize=11)
    if i < 3:
        nx = x + r + 1.3 + stages[i + 1][1]
        ax.annotate("", xy=(nx - stages[i + 1][1] - 0.15, 2.1), xytext=(x + r + 0.15, 2.1), arrowprops=dict(arrowstyle="->", lw=1.8))
        x = nx
ax.text(7, 3.95, "물건을 먹을수록 커지고, 커질수록 더 큰 물건이 '한 입 거리'가 됩니다", ha="center", fontsize=12.5)
plt.savefig(f"{OUT}/bite_scale.png", dpi=110, bbox_inches="tight"); plt.close()

# ---------- 7. 지나가면 휘는 풀 (셰이더 원리) ----------
fig, ax = plt.subplots(1, 2, figsize=(13, 4.2))
xs = np.linspace(-4, 4, 33)
for a, (title, px) in zip(ax, [("캐릭터가 없을 때: 바람에만 살랑", None), ("캐릭터가 지나갈 때: 가까운 풀일수록 밖으로 눕기", 0.3)]):
    for gx in xs:
        h = 1.0 + 0.25 * np.sin(gx * 3.1)
        bend = 0.08 * np.sin(gx * 1.7)
        if px is not None:
            d = gx - px
            push = np.sign(d) * np.exp(-(d / 1.0) ** 2) * 0.9
            bend += push
        t = np.linspace(0, 1, 12)
        a.plot(gx + bend * t ** 2, h * t * np.sqrt(np.clip(1 - (bend * 0.7) ** 2, 0.2, 1)), c="#3c8c3c", lw=1.6)
    if px is not None:
        a.add_patch(Circle((px, 0.55), 0.5, fc="#e8dcc2", ec="#665"))
        a.text(px, 0.55, "스카이", ha="center", va="center", fontsize=10)
        dd = np.linspace(-3, 3, 100)
        a.plot(dd + px, -0.35 + 0.25 * np.exp(-(dd / 1.0) ** 2), c="crimson")
        a.text(px, -0.58, "밀어내는 세기 (가까울수록 큼)", fontsize=10, color="crimson", ha="center")
    a.set_xlim(-4.3, 4.3); a.set_ylim(-0.7, 1.6); a.set_aspect("equal"); a.axis("off"); a.set_title(title, fontsize=13)
plt.tight_layout(); plt.savefig(f"{OUT}/grass_bend.png", dpi=110); plt.close()

# ---------- 8. 글라이더: 속도에 따라 달라지는 힘 ----------
v = np.linspace(2, 20, 100)
lift = 0.045 * v ** 2 * 9.8 / 0.045 / 144  # 12 m/s 에서 양력 = 무게가 되게
fig, ax = plt.subplots(figsize=(8.5, 4.2))
ax.plot(v, lift, lw=2.5, label="날개가 받는 들림 힘 (속도의 제곱에 비례)")
ax.axhline(9.8, ls="--", c="gray", lw=2, label="몸무게 (중력)")
ax.fill_between(v, lift, 9.8, where=lift < 9.8, alpha=0.15, color="red")
ax.fill_between(v, lift, 9.8, where=lift >= 9.8, alpha=0.15, color="green")
ax.text(5.2, 5.5, "느리면 가라앉음", fontsize=12, color="darkred")
ax.text(14.5, 12.5, "빠르면 떠오름", fontsize=12, color="darkgreen")
ax.set_xlabel("속도", fontsize=12); ax.set_ylabel("힘", fontsize=12); ax.set_xticks([]); ax.set_yticks([])
ax.legend(fontsize=11, loc="upper left"); ax.set_title("글라이더 물리의 기본: 속도가 양력을 정한다", fontsize=13)
plt.tight_layout(); plt.savefig(f"{OUT}/glider_lift.png", dpi=110); plt.close()

# ---------- 9. 미션 지도 툴이 하는 일 ----------
fig, ax = plt.subplots(figsize=(10, 5.6)); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
tt = np.linspace(0, 2 * np.pi, 200)
ax.fill(5 + 4.4 * np.cos(tt) + 0.3 * np.sin(5 * tt), 3 + 2.6 * np.sin(tt) + 0.2 * np.cos(4 * tt), fc="#cfe5c0", ec="#5a7")
pts = {"시작": (1.6, 2.2), "폭포 뒤\n부서진 발판": (3.8, 4.4), "거미 동굴": (6.6, 4.3), "뿌리 벽": (8.0, 2.2), "목표": (5.2, 1.2)}
order = ["시작", "폭포 뒤\n부서진 발판", "거미 동굴", "뿌리 벽", "목표"]
for a, b in zip(order, order[1:]):
    (x1, y1), (x2, y2) = pts[a], pts[b]
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", lw=2, ls="--", color="#a33"))
for n, (x, y) in pts.items():
    ax.add_patch(Circle((x, y), 0.28, fc="#f6d77a" if n not in ("시작", "목표") else "#9bb8d3", ec="#555"))
    ax.text(x, y - 0.55, n, ha="center", va="top", fontsize=11.5)
ax.text(5, 5.75, "3D 지도 위에 관문을 찍고, 길을 잇고, 대사를 붙이면 → 플레이할 수 있는 퀘스트", ha="center", fontsize=12.5)
ax.text(5, 0.15, "관문 이름은 원문 예시, 배치는 제가 임의로 그린 것", ha="center", fontsize=10, color="#555")
plt.savefig(f"{OUT}/mission_map.png", dpi=110, bbox_inches="tight"); plt.close()

# ---------- 10. 추론 강도 손잡이 ----------
lv = ["Light", "Medium", "High", "Extra High", "Max", "Pro"]
fig, ax = plt.subplots(figsize=(12, 2.8)); ax.axis("off"); ax.set_xlim(0, 12); ax.set_ylim(0, 2.6)
for i, n in enumerate(lv):
    c = plt.get_cmap("Blues")(0.25 + i * 0.13)
    ax.add_patch(FancyBboxPatch((0.3 + i * 1.9, 1.0), 1.6, 0.8, boxstyle="round,pad=0.04", fc=c, ec="#335"))
    ax.text(1.1 + i * 1.9, 1.4, n, ha="center", va="center", fontsize=12, color="white" if i > 2 else "black")
ax.annotate("", xy=(11.6, 0.6), xytext=(0.4, 0.6), arrowprops=dict(arrowstyle="->", lw=2))
ax.text(6, 0.2, "오른쪽으로 갈수록 오래 생각함 → 결과는 좋아지고 시간·비용은 늘어남", ha="center", fontsize=12)
ax.text(6, 2.25, "따로 '계속 실행'(Persistent) 모드: 2시간 · 4시간 · 8시간 · 12시간", ha="center", fontsize=12)
plt.savefig(f"{OUT}/effort_levels.png", dpi=110, bbox_inches="tight"); plt.close()
print("done")
