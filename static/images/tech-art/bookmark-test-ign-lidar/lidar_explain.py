"""IGN 라이다 지형 글의 설명 그림 (설명용 가짜 지형으로 원리만 보여 줌)."""
import sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
OUT = sys.argv[1]
fm.fontManager.addfont("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc")
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"] = False
rng = np.random.default_rng(7)

def fbm(n, oct=6, seed=1):
    r = np.random.default_rng(seed); z = np.zeros((n, n))
    for o in range(oct):
        k = 2 ** (o + 2); g = r.standard_normal((k + 1, k + 1))
        x = np.linspace(0, k, n); i = np.minimum(x.astype(int), k - 1); f = x - i
        f = f * f * (3 - 2 * f)
        a = g[i][:, i] * (1 - f)[:, None] * (1 - f)[None] + g[i + 1][:, i] * f[:, None] * (1 - f)[None] \
            + g[i][:, i + 1] * (1 - f)[:, None] * f[None] + g[i + 1][:, i + 1] * f[:, None] * f[None]
        z += a * 0.5 ** o
    return z

N = 256; STEP = 24.0  # 설명용: 한 칸 24m, 약 6km 정사각형
yy, xx = np.mgrid[0:N, 0:N] / N
dem = 1500 + 900 * np.exp(-((xx - .45) ** 2 + (yy - .5) ** 2) / .03) + 320 * fbm(N, 4)
ridge = np.abs(fbm(N, 5, 3)); dem += 140 * (1 - ridge)
lake = ((xx - .8) ** 2 + (yy - .25) ** 2) < .006
dem[lake] = dem[lake].min()

def shade(z, step=STEP, az=315, alt=40):
    gy, gx = np.gradient(z, step)
    a, e = np.radians(az), np.radians(alt)
    sl = np.arctan(np.hypot(gx, gy)); asp = np.arctan2(-gx, gy)
    return np.clip(np.sin(e) * np.cos(sl) + np.cos(e) * np.sin(sl) * np.cos(a - asp), 0, 1)

def box(a, r):
    k = np.ones(2 * r + 1) / (2 * r + 1)
    a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode="edge"), k, "valid"), 0, a)
    return np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode="edge"), k, "valid"), 1, a)

gy, gx = np.gradient(dem, STEP)
up = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)          # 1 = 평지
north = -gy * up                                   # 북쪽(위)을 보는 면 +
curv = np.clip((dem - box(dem, 3)) / 9, -1, 1)
n = fbm(N, 6, 9); n = (n - n.min()) / (n.max() - n.min())
def ss(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
C = lambda *c: np.array(c) / 255
grass = C(118, 132, 84) * (1 - ss(n, .38, .66))[..., None] + C(146, 150, 104) * ss(n, .38, .66)[..., None]
m_valley = ss(dem, 1950, 1500)
m_rock = ss(up + (n - .5) * .22, .84, .70)
h = dem + north * 260 * 4 + (n - .5) * 500 - curv * 110
m_snow = ss(h, 2230, 2330) * ss(up, .45, .68)
m_lake = lake.astype(float)
col = grass * (1 - m_valley[..., None]) + C(74, 98, 60) * m_valley[..., None]
col = col * (1 - m_rock[..., None]) + C(150, 132, 115) * m_rock[..., None]
col = col * (1 - m_snow[..., None]) + C(232, 236, 242) * m_snow[..., None]
col = col * (1 - m_lake[..., None]) + C(38, 62, 70) * m_lake[..., None]
lit = np.clip(col * (0.55 + 0.6 * shade(dem, alt=50))[..., None], 0, 1)
lit[lake] = C(38, 62, 70)

def save(fig, name):
    fig.savefig(f"{OUT}/{name}", dpi=110, facecolor="white", bbox_inches="tight"); plt.close(fig)

# ── 1. 단계별: 점 → 격자 → 메시 → 색 ──
fig = plt.figure(figsize=(16, 4.6))
ax = fig.add_subplot(1, 4, 1)
xs = np.sort(rng.uniform(0, 200, 700))
ground = 1600 + 25 * np.sin(xs / 30) + 8 * np.sin(xs / 7)
tree = (xs > 60) & (xs < 140)
hit_tree = tree & (rng.random(xs.size) < .65)
z = ground + np.where(hit_tree, rng.uniform(4, 18, xs.size), rng.normal(0, .3, xs.size))
ax.scatter(xs[hit_tree], z[hit_tree], s=5, c="#4f8a3a", label="나무에 맞은 점")
ax.scatter(xs[~hit_tree], z[~hit_tree], s=5, c="#8a6b4a", label="땅에 맞은 점")
ax.plot(xs, ground, c="k", lw=1.5, label="땅만 남긴 높이(MNT)")
ax.set_title("① 비행기에서 레이저를 쏴서\n점을 수억 개 찍는다 (옆에서 본 단면)", fontsize=11)
ax.set_xlabel("거리 (m)"); ax.set_ylabel("해발 (m)"); ax.legend(fontsize=8, loc="lower right")
ax = fig.add_subplot(1, 4, 2)
ax.imshow(dem, cmap="gray"); ax.set_xticks([]); ax.set_yticks([])
ax.set_title("② 땅 점만 골라 일정 간격 격자로\n= 높이맵 (밝을수록 높음)", fontsize=11)
ax = fig.add_subplot(1, 4, 3, projection="3d")
s = dem[96:160:4, 80:144:4]; X, Y = np.meshgrid(np.arange(s.shape[1]), np.arange(s.shape[0]))
ax.plot_wireframe(X, Y, s, color="#335", lw=.5); ax.set_axis_off(); ax.view_init(35, -60)
ax.set_title("③ 격자 한 칸 = 사각형 하나\n높이만큼 꼭짓점을 올린다", fontsize=11)
ax = fig.add_subplot(1, 4, 4)
ax.imshow(lit); ax.set_xticks([]); ax.set_yticks([])
ax.set_title("④ 높이·경사·방향 규칙으로\n색을 칠하고 빛을 비춘다", fontsize=11)
fig.suptitle("라이다 지형이 화면에 나오기까지 (설명용 예시 지형)", fontsize=13, y=1.04)
save(fig, "lidar_steps.png")

# ── 2. 색 규칙 마스크 ──
fig, axs = plt.subplots(1, 5, figsize=(17, 4))
for a_, (m, t) in zip(axs, [(m_valley, "낮은 곳 → 짙은 녹색"), (m_rock, "가파른 곳 → 바위"),
                           (m_snow, "높고 북쪽 면 → 눈"), (m_lake, "완전히 평평 → 호수"), (None, "합친 결과")]):
    a_.imshow(lit if m is None else m, cmap=None if m is None else "magma", vmin=0, vmax=1)
    a_.set_title(t, fontsize=12); a_.set_xticks([]); a_.set_yticks([])
fig.suptitle("색은 데이터에 없다: 규칙으로 '그럴듯하게' 칠한 것 (흰색 = 그 재질이 칠해지는 곳)", fontsize=13, y=1.03)
save(fig, "lidar_material_rules.png")

# ── 3. 격자 간격 비교 ──
M = 256
hi = 5 * fbm(M, 3, 21) + 0.5 * fbm(M, 7, 22)          # 0.5m 간격 가정, 128m 구역
def blk(a, k): return a.reshape(a.shape[0] // k, k, a.shape[1] // k, k).mean((1, 3))
fig, axs = plt.subplots(1, 4, figsize=(16, 4.2), gridspec_kw=dict(width_ratios=[1, 1, 1, 1.4]))
for a_, (k, t) in zip(axs, [(8, "4m 격자"), (4, "2m 격자 (원글·이번 시험)"), (1, "0.5m 격자 (IGN 공개 원본)")]):
    p = blk(hi, k); a_.imshow(shade(p, 0.5 * k, alt=55), cmap="gray", vmin=0, vmax=1, interpolation="nearest")
    a_.set_title(t, fontsize=12); a_.set_xticks([]); a_.set_yticks([])
    a_.set_xlabel(f"{M // k}×{M // k}칸, 같은 128m 구역", fontsize=10)
rows = [(4, "4m"), (2, "2m"), (.5, "0.5m")]
tris = [2 * (8000 / sp) * (6000 / sp) for sp, _ in rows]
lab = ["600만", "2,400만", "3억 8,400만"]
b = axs[3].bar([r[1] for r in rows], [t / 1e6 for t in tris], color=["#9bb", "#579", "#c54"])
for r_, v, l in zip(b, tris, lab):
    axs[3].text(r_.get_x() + r_.get_width() / 2, v / 1e6 * 1.2, l, ha="center", fontsize=11)
axs[3].set_yscale("log"); axs[3].set_ylim(1, 3000); axs[3].set_yticks([])
axs[3].set_title("8km×6km 전체 삼각형 수\n간격을 반으로 줄이면 4배", fontsize=12)
fig.suptitle("같은 산비탈을 격자 간격만 바꿔서 (설명용 예시)", fontsize=13, y=1.05)
save(fig, "lidar_resolution.png")
print("ok", tris)
