# 2026-12-19 'Crosslight Hull' 글 그림. 실행: python3 make_figures.py (몇 초)
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch
from scipy.spatial import ConvexHull
import os
OUT = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans CJK KR", "Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ---------- 카메라·태양 ----------
FOVY = np.radians(60); ASPECT = 16/9; NEAR = 0.5; FAR = 100.0
UP = np.array([0, 1, 0.])
def splits(n=4, lam=0.75):
    i = np.arange(n+1)/n
    log = NEAR*(FAR/NEAR)**i; lin = NEAR+(FAR-NEAR)*i
    return lam*log+(1-lam)*lin
def slab_corners(z0, z1):
    ty = np.tan(FOVY/2); tx = ty*ASPECT; pts = []
    for z in (z0, z1):
        for sx in (-1, 1):
            for sy in (-1, 1):
                pts.append([sx*tx*z, sy*ty*z, z])   # 카메라는 원점에서 +z 를 본다
    return np.array(pts)
def sun_dir(az_deg, el_deg):
    # 빛이 '나아가는' 방향. az 는 시선(+z)에서 잰 각도, 90 이면 정옆
    a, e = np.radians(az_deg), np.radians(el_deg)
    to_sun = np.array([np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)])
    return -to_sun
def light_basis(D):
    r = np.cross(D, UP); r /= np.linalg.norm(r); u = np.cross(r, D)
    return r, u
def cascade_stats(az, el, n=4):
    D = sun_dir(az, el); r, u = light_basis(D); s = splits(n); out = []
    for i in range(n):
        P = slab_corners(s[i], s[i+1]); q = np.c_[P@r, P@u]
        hull = ConvexHull(q); area = hull.volume
        w, h = np.ptp(q[:, 0]), np.ptp(q[:, 1])
        c = P.mean(0); rad = np.max(np.linalg.norm(P-c, axis=1))
        out.append(dict(q=q, hull=hull, area=area, rect=w*h, sphere=(2*rad)**2, w=w, h=h, rad=rad))
    return out

# ---------- 그림 1: CSM 상자가 얼마나 비는가 ----------
fig, axs = plt.subplots(1, 2, figsize=(12, 5.2), gridspec_kw=dict(width_ratios=[1.15, 1]))
st = cascade_stats(62, 24)
ax = axs[0]; cols = ["#e45756", "#f58518", "#54a24b", "#4c78a8"]
for i, c in enumerate(st):
    q = c["q"]; v = q[c["hull"].vertices]
    x0, y0 = q.min(0)
    ax.add_patch(Rectangle((x0, y0), c["w"], c["h"], fill=False, ec=cols[i], lw=1.6, ls="--"))
    ax.add_patch(Polygon(v, closed=True, fc=cols[i], alpha=0.45, ec=cols[i]))
    ax.text(0.66, 0.30-0.06*i, f"{i+1}번 상자: {c['area']/c['rect']*100:.0f}% 사용", color=cols[i], fontsize=10, transform=ax.transAxes, va="top")
ax.set_aspect("equal"); ax.autoscale(); ax.margins(0.06); xl = ax.get_xlim(); ax.set_xlim(xl[0], xl[1]+(xl[1]-xl[0])*0.55)
ax.text(0.66, 0.36, "1번이 가장 가깝고 작은 상자", fontsize=9, color="#555", transform=ax.transAxes, va="top"); ax.set_title("해가 보는 쪽에서 본 시야 절두체와 CSM 상자 4개\n(색칠: 실제로 화면에 보이는 부분, 점선: 섀도 맵 상자)", fontsize=11)
ax.set_xticks([]); ax.set_yticks([])
ax = axs[1]
azs = np.arange(0, 181, 5)
for el, ls in ((24, "-"), (60, ":")):
    tight, sph = [], []
    for a in azs:
        s_ = cascade_stats(a, el)
        tight.append(np.mean([c["area"]/c["rect"] for c in s_]))
        sph.append(np.mean([c["area"]/c["sphere"] for c in s_]))
    ax.plot(azs, np.array(tight)*100, ls, color="#4c78a8", lw=2, label=f"꼭 맞춘 상자 (해 높이 {el}°)")
    ax.plot(azs, np.array(sph)*100, ls, color="#e45756", lw=2, label=f"흔들림 막는 구 상자 (해 높이 {el}°)")
ax.axhspan(20, 50, color="#999", alpha=0.15); ax.text(92, 46, "원문이 말한 사용률\n(50~80% 낭비)", fontsize=9, color="#555", ha="center", va="top")
ax.set_xlabel("해의 방향 (0° = 등 뒤에서 비춤, 90° = 정옆, 180° = 정면에서 마주 봄)")
ax.set_ylabel("섀도 맵 중 실제로 쓰는 넓이 (%)"); ax.set_ylim(0, 100); ax.set_xlim(0, 180)
ax.set_title("CSM 상자 4개 평균 사용률", fontsize=11); ax.legend(fontsize=8.5, loc="lower left"); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(f"{OUT}/csm_waste.png", dpi=110); plt.close(fig)
for el in (24, 60):
    a = [np.mean([c["area"]/c["rect"] for c in cascade_stats(x, el)]) for x in azs]
    b = [np.mean([c["area"]/c["sphere"] for c in cascade_stats(x, el)]) for x in azs]
    print(f"el {el}: tight {min(a)*100:.0f}-{max(a)*100:.0f}%  sphere {min(b)*100:.0f}-{max(b)*100:.0f}%")
print("62/24 per cascade:", [round(c['area']/c['rect']*100) for c in st])

# ---------- 그림 2: 개념도 (2D 위에서 본 모습) ----------
fig, axs = plt.subplots(1, 2, figsize=(12, 5))
th = np.radians(30); n2, f2 = 2.0, 20.0
trap = np.array([[-n2*np.tan(th), n2], [n2*np.tan(th), n2], [f2*np.tan(th), f2], [-f2*np.tan(th), f2]])
ax = axs[0]
ax.add_patch(Polygon(trap, closed=True, fc="#dde8f5", ec="#4c78a8", lw=1.5))
# 해는 오른쪽 약간 앞에서 (정옆에 가까운 '엇갈린 빛')
L = np.array([-np.cos(np.radians(15)), -np.sin(np.radians(15))])  # 빛이 나아가는 방향 (2D: x, z)
right_edge = (trap[1], trap[2]); far_edge = (trap[2], trap[3])
ax.plot(*zip(*right_edge), color="#f58518", lw=5, solid_capstyle="round")
ax.plot(*zip(*far_edge), color="#f58518", lw=5, solid_capstyle="round")
for y in np.linspace(3, 21, 7):
    x0 = 13; ax.annotate("", xy=(x0+L[0]*2.2, y+L[1]*2.2), xytext=(x0, y), arrowprops=dict(arrowstyle="->", color="#e0a100", lw=1.5))
ax.text(13.3, 22.3, "햇빛", color="#c08a00", fontsize=11)
P = np.array([-3.0, 9.0])
# P 에서 해 쪽(-L)으로 가다가 절두체를 빠져나가는 점
def exit_point(P, d):
    best = None
    for a, b in ((trap[1], trap[2]), (trap[2], trap[3]), (trap[0], trap[1]), (trap[3], trap[0])):
        M = np.array([d, a-b]).T
        try: t, s = np.linalg.solve(M, a-P)
        except np.linalg.LinAlgError: continue
        if t > 1e-6 and 0 <= s <= 1 and (best is None or t < best[0]): best = (t, P+t*d)
    return best[1]
Q = exit_point(P, -L)
ax.plot(*P, "ko", ms=6); ax.text(P[0]-0.3, P[1]-2.4, "그늘인지 알고\n싶은 점", fontsize=9, ha="center")
ax.plot([P[0], Q[0]], [P[1], Q[1]], "k:", lw=1.3); ax.plot(*Q, "o", color="#e45756", ms=7)
ax.text(Q[0]-0.6, Q[1]+1.0, "여기 저장된 깊이와 비교한다", fontsize=9, color="#e45756", ha="right")
ax.plot(0, 0, "k^", ms=10); ax.text(0, -1.3, "카메라", ha="center", fontsize=10)
ax.text(-5.5, 16.0, "주황색 면 = 해를 마주 보는 면\n이 면 위에 깊이를 기록한다", fontsize=10, color="#c25f00")
ax.set_xlim(-14, 16); ax.set_ylim(-2.5, 24); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
ax.set_title("① 절두체의 '해 쪽 면'에 섀도 맵을 붙인다 (위에서 본 모습)", fontsize=11)
ax = axs[1]
ax.add_patch(Rectangle((0, 0), 1, 1, fc="#dde8f5", ec="#4c78a8", lw=1.5))
ax.plot([1, 1], [0, 1], color="#f58518", lw=5); ax.plot([0, 1], [1, 1], color="#f58518", lw=5)
s_knee = 4.0
for z in np.linspace(n2, f2, 10):
    v = (z-n2)/(z+s_knee)/((f2-n2)/(f2+s_knee))
    ax.plot([0, 1], [v, v], color="#4c78a8", lw=0.6, alpha=0.7)
ax.text(0.5, -0.12, "가까운 면", ha="center", fontsize=10); ax.text(0.5, 1.06, "먼 면", ha="center", fontsize=10)
ax.text(1.04, 0.5, "옆면", va="center", fontsize=10)
ax.text(-0.98, 0.5, "가로줄은 같은 간격의\n실제 거리(2m마다).\n가까운 쪽 줄이 성기다\n= 가까운 곳에 칸을\n더 많이 준다", fontsize=9, va="center")
# 아틀라스
ax.add_patch(Rectangle((1.35+0.05, 0.25), 0.5, 0.25, fc="#ffe2c2", ec="#c25f00")); ax.text(1.65, 0.375, "옆면", ha="center", va="center", fontsize=9)
ax.add_patch(Rectangle((1.9, 0.25), 0.5, 0.25, fc="#ffe2c2", ec="#c25f00")); ax.text(2.15, 0.375, "먼 면", ha="center", va="center", fontsize=9)
ax.text(1.9, 0.58, "2:1 아틀라스 한 장에\n해 쪽 면만 나란히", ha="center", fontsize=9)
ax.set_xlim(-1.0, 2.5); ax.set_ylim(-0.25, 1.2); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("② 절두체를 반듯한 상자로 펴고, 해 쪽 면만 모은다", fontsize=11)
fig.tight_layout(); fig.savefig(f"{OUT}/concept.png", dpi=110); plt.close(fig)

# ---------- 그림 3: 거리별 그림자 칸 크기 ----------
z = np.linspace(NEAR, FAR, 2000)
pix = 2*z*np.tan(FOVY/2)/1080              # 1080p 화면 한 픽셀이 덮는 크기
st = cascade_stats(90, 24); sp = splits()
csm = np.zeros_like(z)
for i, c in enumerate(st):
    m = (z >= sp[i]) & (z <= sp[i+1]); csm[m] = max(c["w"], c["h"])/1024
def hull_texel(zz, s, N=1024):
    du = (NEAR+s)*(FAR+s)/((FAR-NEAR)*(zz+s)**2)   # u(z) = (z-n)(f+s)/((z+s)(f-n)) 의 미분
    return 1/(N*du)
fig, ax = plt.subplots(figsize=(10, 5.2))
ax.plot(z, pix, color="k", lw=2, label="화면 한 픽셀 크기 (1080p, 세로 시야 60°)")
ax.plot(z, csm, color="#e45756", lw=2, label="CSM 4단, 1024² × 4장 (419만 칸)")
for s, ls in ((2, ":"), (12, "-"), (1e6, "--")):
    lab = "펴기 정도 s = 12 m (원문 기본값)" if s == 12 else ("s = 2 m (원근 쪽)" if s == 2 else "s = 무한대 (그냥 균등)")
    ax.plot(z, hull_texel(z, s), ls, color="#4c78a8", lw=2, label=f"해 쪽 옆면 1024칸, {lab}")
ax.set_yscale("log"); ax.set_xlabel("카메라에서 떨어진 거리 (m)"); ax.set_ylabel("그림자 한 칸이 덮는 길이 (m)")
ax.set_title("정옆에서 해가 비출 때, 거리마다 그림자 한 칸의 크기 (낮을수록 선명)\n제가 만든 2D 장난감 모형", fontsize=11)
ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=9, loc="lower right"); ax.set_xlim(0, FAR)
fig.tight_layout(); fig.savefig(f"{OUT}/texel_size.png", dpi=110); plt.close(fig)
for zz in (2, 10, 30, 90):
    i = np.argmin(abs(z-zz)); print(f"z={zz}: pix {pix[i]*100:.1f}cm csm {csm[i]*100:.1f}cm hull12 {hull_texel(zz,12)*100:.1f}cm hull_inf {hull_texel(zz,1e6)*100:.1f}cm")

# ---------- 그림 4: 바이어스 (옆에서 본 모습) ----------
t = 0.5; H = 10.0
def ground(x): return np.where(x < 10, 0.0, 0.3*(x-10))
def slope(x): return np.where(x < 10, 0.0, 0.3)
plank = (3.0, 6.0, 0.25)
def top_surface(x):
    y = ground(x).astype(float)
    m = (x >= plank[0]) & (x <= plank[1]); y[m] = np.maximum(y[m], plank[2])
    return y
xs = np.linspace(0, 20, 4001)
centers = (np.floor(xs/t)+0.5)*t
stored = H - top_surface(centers)            # 텍셀 가운데에서 잰 깊이
recv = H - ground(xs)
cases = [("바이어스가 작다 (0.02): 비탈에 줄무늬가 생긴다 (그림자 여드름)", 0.02+0*xs),
         ("바이어스가 크다 (0.4): 줄무늬는 사라졌지만 판자 밑 그림자도 사라졌다 (떠 보임)", 0.4+0*xs),
         ("기울기만큼만 더해 준다 (0.02 + 기울기 × 칸 크기 ÷ 2 × 1.2)", 0.02+slope(xs)*t/2*1.2)]
fig, axs = plt.subplots(3, 1, figsize=(11, 6.6), sharex=True)
for ax, (title, b) in zip(axs, cases):
    shadow = recv - b > stored + 1e-9
    gy = ground(xs)
    ax.fill_between(xs, gy-0.6, gy, color="#e9e2d4")
    for lit, col in ((False, "#2b2b2b"), (True, "#ffcc33")):
        m = shadow != lit
        yy = np.where(m, gy, np.nan); ax.plot(xs, yy, color=col, lw=4, solid_capstyle="butt")
    ax.add_patch(Rectangle((plank[0], plank[2]-0.06), plank[1]-plank[0], 0.08, color="#7a5c3c"))
    ax.step(np.arange(0, 20, t)+t, H-stored[np.searchsorted(xs, np.arange(0, 20, t)+t/2)], where="pre", color="#4c78a8", lw=0.8, ls="--")
    for xa in np.arange(1, 20, 2.5):
        ax.annotate("", xy=(xa, 3.5), xytext=(xa, 4.1), arrowprops=dict(arrowstyle="->", color="#e0a100"))
    ax.set_title(title, fontsize=10.5, loc="left"); ax.set_ylim(-0.6, 4.3); ax.set_yticks([])
axs[0].text(0.2, 2.6, "해 (바로 위에서)", fontsize=9, color="#c08a00")
axs[0].text(0.2, 1.4, "파란 점선 = 섀도 맵에 저장된 깊이(칸마다 한 값)", fontsize=9, color="#4c78a8")
axs[2].text(0.2, 1.6, "노란 땅 = 빛, 검은 땅 = 그림자, 갈색 = 바닥에 가까이 놓인 판자", fontsize=9)
axs[2].set_xticks([])
fig.tight_layout(); fig.savefig(f"{OUT}/bias.png", dpi=110); plt.close(fig)
for (title, b) in cases:
    shadow = recv - b > stored + 1e-9
    slope_m = xs > 10.2; under = (xs > plank[0]+0.3) & (xs < plank[1]-0.3)
    print(title[:20], "slope shadowed %.0f%%" % (shadow[slope_m].mean()*100), "under plank shadowed %.0f%%" % (shadow[under].mean()*100))
