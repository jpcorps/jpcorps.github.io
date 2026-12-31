import numpy as np, json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
import toy
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"] = False
z = np.load("scene.npz")
col, oid, depth = z["col"], z["oid"], z["depth"]
xs, ys, best, bestd, r = z["xs"], z["ys"], z["best"], z["bestd"], z["r"]
blended, w = toy.blend(col, oid, depth, xs, ys, best, bestd, r)
nodepth, _ = toy.blend(col, oid, depth, xs, ys, best, bestd, r, use_depth=False)
mirror, _ = toy.blend(col, oid, depth, xs, ys, best, bestd, r, use_depth=False, mirror_only=True)

# 1. 개념도
fig, ax = plt.subplots(figsize=(11, 4.2)); ax.set_xlim(0, 11); ax.set_ylim(0, 4.2); ax.axis("off")
steps = [("1. 평소처럼 그리기", "색과 깊이를\n그립니다"),
         ("2. ID 버퍼", "물체마다 다른\n번호를 칠합니다"),
         ("3. 가장자리 표시", "번호가 바뀌는 곳 근처\n픽셀만 고릅니다"),
         ("4. 이음매 찾기", "가장 가까운\n'남의 물체'를 찾습니다"),
         ("5. 거울 샘플", "이음매 건너편\n대칭 자리 색을 읽습니다"),
         ("6. 섞기", "거리·깊이 차이로\n비율을 정합니다")]
cols = ["#dfe9f5", "#f5e6d3", "#f9d6d6", "#e3f0dc", "#ece0f3", "#fff1c9"]
for i, (t, s) in enumerate(steps):
    x = 0.2 + i * 1.8
    ax.add_patch(FancyBboxPatch((x, 1.7), 1.55, 1.9, boxstyle="round,pad=0.05", fc=cols[i], ec="#555"))
    ax.text(x + 0.775, 3.25, t, ha="center", va="center", fontsize=10.5, weight="bold")
    ax.text(x + 0.775, 2.35, s, ha="center", va="center", fontsize=9)
    if i < 5:
        ax.add_patch(FancyArrowPatch((x + 1.6, 2.65), (x + 1.8, 2.65), arrowstyle="-|>", mutation_scale=14, color="#444"))
ax.add_patch(FancyBboxPatch((3.8, 0.25), 7.0, 1.05, boxstyle="round,pad=0.05", fc="#f2f2f2", ec="#999", ls="--"))
ax.text(7.3, 0.78, "3번에서 고른 픽셀(이 장면에서는 화면의 약 1/4)에만 4~6번을 돌립니다.\n물체 수와 상관없이 '이음매가 화면에 얼마나 보이느냐'로 비용이 정해집니다.",
        ha="center", va="center", fontsize=9.5)
ax.text(0.2, 0.78, "모두 후처리라서\n메시를 건드리지 않습니다", ha="left", va="center", fontsize=9.5, color="#335")
ax.set_title("화면 공간 메시 이음매 블렌딩의 흐름", fontsize=13, weight="bold")
plt.tight_layout(); plt.savefig("fig1_concept.png", dpi=130); plt.close()

# 2. 1차원 거울 섞기
x = np.linspace(-1, 1, 400)
A = np.array([0.36, 0.42, 0.20]); B = np.array([0.55, 0.54, 0.52])
orig = np.where(x[:, None] < 0, A, B)
mir = np.where(x[:, None] < 0, B, A)       # 대칭 자리는 언제나 건너편
R = 0.8
s = np.clip(1 - np.abs(x) / R, 0, 1); s = s * s * (3 - 2 * s); wt = 0.5 * s
res = orig * (1 - wt[:, None]) + mir * wt[:, None]
fig, axs = plt.subplots(4, 1, figsize=(8, 4.6), gridspec_kw=dict(height_ratios=[1, 1, 1, 1.6]))
for a, img, t in zip(axs[:3], [orig, mir, res], ["원래 색 (왼쪽 흙, 오른쪽 바위)", "거울 샘플 (이음매 건너편 대칭 자리 색)", "섞은 결과"]):
    a.imshow(np.repeat(img[None], 20, 0), aspect="auto", extent=(-1, 1, 0, 1)); a.set_yticks([]); a.set_xticks([])
    a.set_ylabel(t, rotation=0, ha="right", va="center", fontsize=9.5); a.axvline(0, color="r", lw=1)
axs[3].plot(x, wt, color="#c33", lw=2); axs[3].axvline(0, color="r", lw=1, ls=":")
axs[3].set_ylim(0, 0.6); axs[3].set_xlim(-1, 1); axs[3].set_ylabel("건너편 색 비율", rotation=0, ha="right", va="center", fontsize=9.5)
axs[3].set_xticks([-R, 0, R]); axs[3].set_xticklabels(["-반경", "이음매", "+반경"])
axs[3].text(0.05, 0.52, "이음매에서 딱 50%입니다", fontsize=9, color="#c33")
fig.suptitle("한 줄로 보면: 양쪽이 서로의 색을 50%씩 빌려 와서 이음매에서 같은 색이 됩니다", fontsize=10.5)
plt.tight_layout(); plt.savefig("fig2_mirror_1d.png", dpi=130); plt.close()

# 3. 원본 / ID / 가장자리 표시
idimg = np.zeros_like(col); pal = {-1: (0.15, 0.15, 0.2), 0: (0.2, 0.55, 0.3), 1: (0.85, 0.35, 0.3), 2: (0.3, 0.45, 0.9), 3: (0.9, 0.8, 0.2)}
for k, c in pal.items(): idimg[oid == k] = c
m = np.zeros(oid.shape, bool); m[ys, xs] = True
over = col.copy(); over[m] = over[m] * 0.4 + np.array([1, 0.1, 0.1]) * 0.6
fig, axs = plt.subplots(1, 3, figsize=(13, 2.8))
for a, img, t in zip(axs, [col, idimg, over], ["원래 화면", "ID 버퍼 (물체마다 다른 색)", f"섞을 후보 픽셀 (빨강, 화면의 {m.mean()*100:.0f}%)"]):
    a.imshow(img); a.set_title(t, fontsize=10.5); a.axis("off")
plt.tight_layout(); plt.savefig("fig3_id_mask.png", dpi=120); plt.close()

# 4. 접촉부 확대: 원본 / 거울만 / 섞기
y0, y1, x0, x1 = 150, 250, 60, 260
fig, axs = plt.subplots(1, 3, figsize=(13, 2.6))
for a, img, t in zip(axs, [col, mirror, blended], ["원래 (이음매가 칼같이 보입니다)", "거울 샘플만 (반경 안을 통째로 뒤집은 모습)", "거리에 따라 섞기"]):
    a.imshow(img[y0:y1, x0:x1], interpolation="nearest"); a.set_title(t, fontsize=10.5); a.axis("off")
plt.tight_layout(); plt.savefig("fig4_contact_zoom.png", dpi=130); plt.close()

# 5. 깊이 차이로 막기
y0, y1, x0, x1 = 80, 240, 300, 560
fig, axs = plt.subplots(1, 3, figsize=(13, 2.9))
for a, img, t in zip(axs, [col, nodepth, blended], ["원래", "깊이 검사 없이 섞기 (바위 윗선까지 번집니다)", "깊이 차이가 크면 안 섞기"]):
    a.imshow(img[y0:y1, x0:x1]); a.set_title(t, fontsize=10.5); a.axis("off")
plt.tight_layout(); plt.savefig("fig5_depth_falloff.png", dpi=130); plt.close()

# 6. 찾는 방법: 큰 원에서 시작해 좁히기 + 비용
res = json.load(open("result.json"))
# 픽셀 하나 골라서 원 그리기
cx_, cy_ = 165, 214
i = np.nonzero((xs == cx_) & (ys == cy_))[0]
fig, axs = plt.subplots(1, 2, figsize=(12, 4.4), gridspec_kw=dict(width_ratios=[1.25, 1]))
a = axs[0]
pad = int(toy.BLEND_WORLD * toy.focal / depth[cy_, cx_]) + 6
crop = idimg[cy_ - pad:cy_ + pad, cx_ - pad:cx_ + pad]
a.imshow(crop, extent=(-pad, pad, pad, -pad))
rr = toy.BLEND_WORLD * toy.focal / depth[cy_, cx_]
ccx, ccy, step = 0.0, 0.0, rr; bd = np.inf; bb = (0, 0)
colors = plt.cm.viridis(np.linspace(0, 1, 8))
for it in range(8):
    pts = []
    for ang in np.arange(16) * 2 * np.pi / 16:
        ox, oy = ccx + np.cos(ang) * step, ccy + np.sin(ang) * step
        o2 = oid[int(np.clip(round(cy_ + oy), 0, toy.H - 1)), int(np.clip(round(cx_ + ox), 0, toy.W - 1))]
        d_ = np.hypot(ox, oy)
        if o2 != oid[cy_, cx_] and o2 >= 0 and d_ < bd and d_ <= rr * 1.0001: bd = d_; bb = (ox, oy)
        pts.append((ox, oy))
    pts = np.array(pts)
    if it < 5: a.scatter(pts[:, 0], pts[:, 1], s=10, color=colors[it], label=f"{it+1}번째 원")
    if np.isfinite(bd): ccx, ccy = bb
    step *= 0.5
a.plot(0, 0, "w*", ms=13, mec="k"); a.plot(bb[0], bb[1], "o", ms=9, mfc="none", mec="w", mew=2)
a.plot(2 * bb[0], 2 * bb[1], "s", ms=9, mfc="none", mec="#ff0", mew=2)
a.set_xlim(-pad, pad); a.set_ylim(pad, -pad); a.set_xticks([]); a.set_yticks([])
a.legend(fontsize=8, loc="lower left"); a.set_title("★ 픽셀에서 이음매(○)를 좁혀 찾고, 거울 자리(□)를 읽습니다", fontsize=10)
b = axs[1]
labels = ["네모 격자 전부\n(21×21)", "원 16점 × 8번\n좁히기"]
b.bar(labels, [res["brute_samples"], res["refine_samples"]], color=["#aaa", "#4a7"])
for k, v in enumerate([res["brute_samples"], res["refine_samples"]]): b.text(k, v + 8, f"{v}번", ha="center", fontsize=11)
b.set_ylabel("픽셀 하나당 읽는 횟수")
b.text(0, res["brute_samples"] * 0.5, f"이음매 거리 오차\n95%가 {res['brute_err_px_p95']:.1f}픽셀 안", ha="center", fontsize=9)
b.text(1, res["refine_samples"] * 0.45, f"{res['refine_err_px_p95']:.1f}픽셀 안", ha="center", fontsize=9, color="w")
b.set_title("적게 읽고도 더 정확합니다", fontsize=11); b.set_ylim(0, 500)
plt.tight_layout(); plt.savefig("fig6_search.png", dpi=130); plt.close()

# 대표 그림: 반반
half = col.copy(); half[:, toy.W // 2:] = blended[:, toy.W // 2:]
fig, a = plt.subplots(figsize=(9, 5.06)); a.imshow(half); a.axvline(toy.W / 2, color="w", lw=1.5)
a.text(20, 340, "섞기 전", color="w", fontsize=14, weight="bold"); a.text(toy.W / 2 + 20, 340, "섞은 뒤", color="w", fontsize=14, weight="bold")
a.axis("off"); plt.tight_layout(pad=0); plt.savefig("cover.png", dpi=110); plt.close()
print("ok")
