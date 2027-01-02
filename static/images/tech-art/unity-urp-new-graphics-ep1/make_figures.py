# 유니티 URP 새 그래픽 기능 1편 글의 그림. numpy + matplotlib, 몇 초.
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.dirname(os.path.abspath(__file__))
R = {}

def box(ax, x, y, w, h, fc, ec, title, sub="", fs=11, sfs=8.8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.6))
    ax.text(x + w / 2, y + h * (0.66 if sub else 0.5), title, ha="center", va="center", fontsize=fs, weight="bold")
    if sub:
        ax.text(x + w / 2, y + h * 0.3, sub, ha="center", va="center", fontsize=sfs, color="#333")

# ---------- 그림 1: 개념도 ----------
fig, ax = plt.subplots(figsize=(11, 5.6))
ax.set_xlim(0, 11); ax.set_ylim(0, 5.6); ax.axis("off")
ax.text(1.6, 5.2, "지금까지", ha="center", fontsize=12, weight="bold", color="#555")
box(ax, 0.2, 3.3, 2.8, 1.4, "#e6f0fb", "#4a7fc1", "URP", "가볍고 빠릅니다\n모바일부터 PC까지")
box(ax, 0.2, 1.4, 2.8, 1.4, "#fbe9e6", "#c1584a", "HDRP", "화질 우선입니다\n고사양 PC·콘솔 전용")
ax.text(1.6, 0.8, "기능을 두 번 만들어야 합니다", ha="center", fontsize=9.5, color="#a33")
ax.annotate("", xy=(4.0, 2.9), xytext=(3.2, 2.9), arrowprops=dict(arrowstyle="-|>", lw=2.2, color="#555"))
ax.text(3.6, 3.15, "HDRP는\n점점 정리", ha="center", fontsize=8.5, color="#555")
ax.text(7.35, 5.2, "앞으로: URP 하나로 위아래를 다 맡습니다", ha="center", fontsize=12, weight="bold", color="#2d5d99")
ax.add_patch(FancyBboxPatch((4.1, 1.35), 6.5, 3.55, boxstyle="round,pad=0.02,rounding_size=0.1", fc="#f4f8fd", ec="#4a7fc1", lw=1.6))
feats = [("반사", "SSR", "화면에 보이는 걸\n되비춥니다"),
         ("구석 그늘", "GTAO", "틈과 모서리를\n더 정확히\n어둡게 합니다"),
         ("튕긴 빛", "Surface Cache GI", "굽지 않고 실시간으로\n간접광을 채웁니다"),
         ("텍스처 메모리", "뉴럴 텍스처 압축", "여러 장을 묶어\n절반 크기로 줄입니다")]
for i, (a, b, c) in enumerate(feats):
    x = 4.3 + i * 1.58
    ax.add_patch(FancyBboxPatch((x, 2.55), 1.45, 2.05, boxstyle="round,pad=0.02,rounding_size=0.06", fc="white", ec="#7aa0d0", lw=1.2))
    ax.text(x + 0.725, 4.3, a, ha="center", fontsize=10.5, weight="bold")
    ax.text(x + 0.725, 3.85, b, ha="center", fontsize=8.5, color="#2d5d99")
    ax.text(x + 0.725, 3.05, c, ha="center", va="center", fontsize=7.8, color="#333")
ax.add_patch(FancyBboxPatch((4.3, 1.55), 6.1, 0.75, boxstyle="round,pad=0.02,rounding_size=0.06", fc="#fff6dc", ec="#d6a72c", lw=1.2))
ax.text(7.35, 1.92, "바탕: 컴퓨트 셰이더를 씁니다. 못 쓰는 기기에서는 가벼운 대체 경로로 바꾸거나 끕니다", ha="center", va="center", fontsize=8.6)
ax.text(7.35, 0.8, "고사양 PC 쪽으로는 올리고, 중급 모바일까지는 내려서 쓰는 구조입니다", ha="center", fontsize=9.5, color="#2d5d99")
ax.set_title("유니티 6.7·7에서 URP에 들어오는 새 그래픽 기능 한눈에 보기", fontsize=13.5, weight="bold", pad=4)
fig.savefig(f"{OUT}/fig1_concept.png", dpi=130, bbox_inches="tight"); plt.close(fig)

# ---------- 그림 2: SSR 화면 공간 레이 마칭 ----------
# 2D 단면: 바닥 y=0, 뒤쪽 벽 x=10 (높이 4). 카메라에서 화면(시야각) 안에 보이는 것만 깊이 버퍼에 있다.
def ssr_panel(ax, cam, pitch_deg, fov_deg=50, title=""):
    cx, cy = cam
    ax.plot([-1, 11], [0, 0], color="#6b5", lw=3); ax.plot([10, 10], [0, 4.5], color="#b85", lw=5)
    ax.text(10.0, 4.75, "뒤쪽 벽", fontsize=9, ha="center")
    pitch = np.radians(pitch_deg); half = np.radians(fov_deg / 2)
    def in_view(px, py):
        a = np.arctan2(py - cy, px - cx)
        return abs(a - pitch) <= half
    for s in (-1, 1):
        a = pitch + s * half
        ax.plot([cx, cx + 14 * np.cos(a)], [cy, cy + 14 * np.sin(a)], color="#999", ls="--", lw=1)
    ax.add_patch(Polygon([[cx, cy], [cx + 14 * np.cos(pitch - half), cy + 14 * np.sin(pitch - half)],
                          [cx + 14 * np.cos(pitch + half), cy + 14 * np.sin(pitch + half)]], fc="#eef4ff", ec="none", zorder=0))
    ax.plot(cx, cy, "ks", ms=9); ax.text(cx - 0.2, cy + 0.35, "카메라", fontsize=9)
    # 바닥의 한 점을 보고, 거울 반사 방향으로 광선을 한 칸씩 밀어 본다
    px = 5.0
    d_in = np.array([px - cx, -cy]); d_in /= np.linalg.norm(d_in)
    r = np.array([d_in[0], -d_in[1]])
    ax.plot([cx, px], [cy, 0], color="#333", lw=1.2)
    hit = None; pts_in = []; pts_out = []
    for k in range(1, 60):
        p = np.array([px, 0]) + r * 0.22 * k
        if p[0] > 10.3: break
        if not in_view(*p):
            pts_out.append(p); continue
        pts_in.append(p)
        if p[0] >= 10:
            hit = p; break
    if pts_in:
        a = np.array(pts_in); ax.plot(a[:, 0], a[:, 1], "o", color="#2a8", ms=3.2)
    if pts_out:
        a = np.array(pts_out[:25]); ax.plot(a[:, 0], a[:, 1], "o", color="#d44", ms=3.2)
    if hit is not None:
        ax.plot(*hit, "*", color="#2a8", ms=16)
        ax.text(hit[0] - 5.6, hit[1] + 0.7, "깊이 버퍼에 그려진 벽과 만났습니다\n→ 그 픽셀 색을 반사로 씁니다", fontsize=9, color="#186")
    else:
        ax.text(3.2, 3.6, "벽은 거기 있지만 화면에 안 그려졌습니다\n→ 반사 프로브나 하늘로 대신합니다", fontsize=9, color="#b22")
    ax.set_xlim(-1, 11.5); ax.set_ylim(-0.6, 5.2); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=11)
    return hit is not None

fig, axs = plt.subplots(1, 2, figsize=(12, 3.9))
h1 = ssr_panel(axs[0], (0, 2.2), -8, title="① 앞을 보고 있을 때: 벽이 화면 안에 있습니다")
h2 = ssr_panel(axs[1], (0, 2.2), -42, title="② 바닥을 내려다볼 때: 벽이 화면 밖으로 나갑니다")
R["ssr_hit_front"] = bool(h1); R["ssr_hit_down"] = bool(h2)
fig.suptitle("화면 공간 반사(SSR)는 화면에 그려진 것만 되비춥니다 (초록 점은 화면 안, 빨간 점은 화면 밖입니다)", fontsize=11.5, weight="bold")
fig.savefig(f"{OUT}/fig2_ssr.png", dpi=130, bbox_inches="tight"); plt.close(fig)

# ---------- 그림 3: AO. 2D 높이 지형에서 정답 / 수평선 방식 / 무작위 샘플 방식 ----------
rng = np.random.default_rng(3)
N = 600; xs = np.linspace(0, 12, N)
h = 0.9 * np.exp(-((xs - 3) / 0.6) ** 2) * 2.2 + 1.6 * (np.abs(xs - 7.5) < 0.5) + 0.7 * np.exp(-((xs - 10) / 1.2) ** 2)
h += 0.04 * np.sin(xs * 9)
dx = xs[1] - xs[0]
def normal_at(i):
    g = (h[min(i + 1, N - 1)] - h[max(i - 1, 0)]) / (xs[min(i + 1, N - 1)] - xs[max(i - 1, 0)])
    n = np.array([-g, 1.0]); return n / np.linalg.norm(n)
RAD = 1.5
def ref_ao(i, nray=720):
    # 정답: 반지름 RAD 안의 가림을 코사인 가중으로 적분 (2D)
    n = normal_at(i); ang = np.linspace(-np.pi, np.pi, nray, endpoint=False)
    vis = 0; tot = 0
    for a in ang:
        d = np.array([np.cos(a), np.sin(a)]); c = d @ n
        if c <= 0: continue
        blocked = False
        for t in np.linspace(0.02, RAD, 60):
            q = np.array([xs[i], h[i]]) + d * t
            j = int(round(q[0] / dx))
            if j < 0 or j >= N: break
            if q[1] < h[j] - 1e-6: blocked = True; break
        tot += c; vis += 0 if blocked else c
    return vis / tot
def horizon_ao(i, steps=16):
    # 수평선 방식: 왼쪽·오른쪽으로 한 번씩 걸어가며 가장 높은 각도(수평선)를 찾고, 그 사이를 해석적으로 적분
    n = normal_at(i); p = np.array([xs[i], h[i]])
    hz = []
    for s in (-1, 1):
        best = -np.pi / 2  # 수평 기준 올려본 각도 (내리막이면 음수)
        for t in np.linspace(RAD / steps, RAD, steps):
            j = int(round((p[0] + s * t) / dx))
            if j < 0 or j >= N: break
            best = max(best, np.arctan2(h[j] - p[1], t))
        hz.append(best)
    # 열린 각도 구간 [hz_left, pi - hz_right] (위쪽 반원 기준, 0=오른쪽)
    lo, hi = hz[1], np.pi - hz[0]
    phi_n = np.arctan2(n[1], n[0])
    a0, a1 = max(lo, phi_n - np.pi / 2), min(hi, phi_n + np.pi / 2)
    if a1 <= a0: return 0.0
    vis = np.sin(a1 - phi_n) - np.sin(a0 - phi_n)   # ∫cos(a-phi_n) da
    return vis / 2.0
def random_ao(i, ns=8):
    n = normal_at(i); p = np.array([xs[i], h[i]]); occ = 0
    for _ in range(ns):
        while True:
            v = rng.uniform(-1, 1, 2)
            if v @ v <= 1 and v @ n > 0: break
        q = p + v * RAD
        j = int(round(q[0] / dx))
        if 0 <= j < N and q[1] < h[j]: occ += 1
    return 1 - occ / ns
idx = np.arange(0, N, 4)
ref = np.array([ref_ao(i) for i in idx]); hor = np.array([horizon_ao(i) for i in idx]); rnd = np.array([random_ao(i) for i in idx])
R["ao_rmse_horizon"] = float(np.sqrt(np.mean((hor - ref) ** 2)))
R["ao_rmse_random8"] = float(np.sqrt(np.mean((rnd - ref) ** 2)))
fig, axs = plt.subplots(2, 1, figsize=(11, 5.6), sharex=True, gridspec_kw=dict(height_ratios=[1, 1.3]))
axs[0].fill_between(xs, 0, h, color="#c9b38f"); axs[0].set_ylim(0, 2.6); axs[0].set_yticks([])
axs[0].set_title("2D로 단순하게 만든 지형 단면입니다 (언덕, 기둥, 낮은 둔덕)", fontsize=11)
axs[1].plot(xs[idx], ref, color="k", lw=2.2, label="정답 (광선 720개로 꼼꼼히 잰 값)")
axs[1].plot(xs[idx], hor, color="#2a7", lw=1.6, ls="--", label=f"수평선 방식 (GTAO 흉내), 오차 {R['ao_rmse_horizon']:.3f}")
axs[1].plot(xs[idx], rnd, color="#d55", lw=0.9, alpha=0.85, label=f"무작위 점 8개 (예전 SSAO 흉내), 오차 {R['ao_rmse_random8']:.3f}")
axs[1].set_ylabel("보이는 하늘 비율", fontsize=9.5); axs[1].set_ylim(-0.02, 1.05)
axs[1].legend(fontsize=9, loc="lower left"); axs[1].grid(alpha=0.25)
fig.suptitle("같은 지형에서 구석 그늘(AO)을 세 가지로 구해 봤습니다", fontsize=12.5, weight="bold")
fig.savefig(f"{OUT}/fig3_ao.png", dpi=130, bbox_inches="tight"); plt.close(fig)

# ---------- 그림 4: 표면 캐시 GI. 2D 방 단면 래디오시티 ----------
W, H = 10.0, 4.0; PS = 0.25
def wall(p0, p1, nrm, rho):
    p0, p1 = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(p1 - p0); n = int(round(L / PS))
    return [((p0 + (p1 - p0) * (k + 0.5) / n), np.array(nrm, float), L / n, rho) for k in range(n)]
patches = wall((0, 0), (W, 0), (0, 1), 0.6) + wall((W, 0), (W, H), (-1, 0), 0.7) + wall((W, H), (0, H), (0, -1), 0.75) + wall((0, H), (0, 0), (1, 0), 0.7)
P = np.array([p[0] for p in patches]); Nn = np.array([p[1] for p in patches]); Ln = np.array([p[2] for p in patches]); Rho = np.array([p[3] for p in patches])
M = len(patches)
F = np.zeros((M, M))
for i in range(M):
    d = P - P[i]; r = np.linalg.norm(d, axis=1); r[i] = 1
    ci = (d @ Nn[i]) / r; cj = -(np.sum(d * Nn, axis=1)) / r
    f = np.clip(ci, 0, None) * np.clip(cj, 0, None) / (2 * r) * Ln
    f[i] = 0; F[i] = f
F /= np.maximum(F.sum(1, keepdims=True), 1)  # 닫힌 방: 합이 1
SUN = np.array([-np.cos(np.radians(35)), -np.sin(np.radians(35))])  # 왼쪽 아래로 내리쬐는 햇빛
def direct(window):
    # 오른쪽 벽 위쪽 창문(y in window)으로 들어온 햇빛이 닿는 바닥 패치
    E = np.zeros(M)
    for i in range(M):
        if Nn[i][1] == 1:   # 바닥
            t = (W - P[i][0]) / -SUN[0]
            y = P[i][1] - SUN[1] * t
            if window[0] <= y <= window[1]: E[i] = 3.0 * (-SUN @ Nn[i])
    return E
def solve(E, iters=200):
    B = E.copy()
    for _ in range(iters): B = E + Rho * (F @ B)
    return B
win_small = (3.0, 3.5); win_big = (1.2, 3.6)
E1 = direct(win_small); B1 = solve(E1)
floor = Nn[:, 1] == 1
R["gi_floor_lit_fraction"] = float(np.mean(E1[floor] > 0))
R["gi_total_over_direct"] = float(B1.sum() / E1.sum())
# 실내 점마다 벽에서 들어오는 빛(2D: 각도 비율로 가중)
gx, gy = np.meshgrid(np.linspace(0.05, W - 0.05, 300), np.linspace(0.05, H - 0.05, 120))
def interior(B):
    img = np.zeros_like(gx)
    for j in range(M):
        d0 = P[j] - np.stack([gx, gy], -1); r = np.linalg.norm(d0, axis=-1)
        cosj = np.clip(-(d0 @ Nn[j]) / r, 0, None)
        img += B[j] * cosj * Ln[j] / (2 * np.pi * r)
    return img
def draw_room(ax, B, show_indirect, title, vmax):
    t = (W - gx) / -SUN[0]; yy = gy - SUN[1] * t
    beam = ((yy >= win_small[0]) & (yy <= win_small[1])).astype(float)
    img = 0.35 * vmax * beam + (interior(B) if show_indirect else 0)
    ax.imshow(np.clip(img / vmax, 0, 1) ** (1 / 2.2), origin="lower", extent=(0, W, 0, H), cmap="inferno", vmin=0, vmax=1)
    from matplotlib.patches import Rectangle
    T = 0.22
    for i in range(M):
        c = plt.cm.inferno(float(min(1.0, (B[i] / vmax) ** (1 / 2.2))))
        cx_, cy_ = P[i]; n = Nn[i]; L = Ln[i]
        if n[1] != 0:   # 바닥/천장
            y0 = -T if n[1] > 0 else H
            ax.add_patch(Rectangle((cx_ - L / 2, y0), L, T, fc=c, ec="none"))
        else:
            x0 = -T if n[0] > 0 else W
            ax.add_patch(Rectangle((x0, cy_ - L / 2), T, L, fc=c, ec="none"))
    ax.add_patch(Rectangle((W, win_small[0]), T, win_small[1] - win_small[0], fc="#9cf", ec="none"))
    ax.set_xlim(-0.4, W + 0.4); ax.set_ylim(-0.4, H + 0.4); ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=10.5)
Bdir = E1.copy()
vmax = np.percentile(interior(B1), 99.5)
fig, axs = plt.subplots(1, 2, figsize=(12, 2.9))
draw_room(axs[0], Bdir, False, "① 직접광만: 햇빛이 닿은 바닥 한 줄만 밝습니다", vmax)
draw_room(axs[1], B1, True, "② 튕긴 빛까지: 바닥에서 튕긴 빛이 벽과 천장, 방 안을 채웁니다", vmax)
fig.suptitle("2D 방 단면으로 만든 장난감 GI입니다 (오른쪽 벽 위쪽에 창문이 있습니다)", fontsize=11.5, weight="bold")
fig.savefig(f"{OUT}/fig4_gi_room.png", dpi=130, bbox_inches="tight"); plt.close(fig)

# 캐시를 프레임마다 조금씩만 고치는 경우: 창문이 커지는 순간(프레임 60)부터 따라잡는 모습
def cache_run(K, frames=260, change=60):
    E_a, E_b = E1, direct(win_big)
    I_a, I_b = solve(E_a) - E_a, solve(E_b) - E_b   # 정답 간접광
    I = I_a.copy(); ptr = 0; errs = []
    for f in range(frames):
        E, Iref = (E_a, I_a) if f < change else (E_b, I_b)
        sel = (ptr + np.arange(K)) % M; ptr = (ptr + K) % M
        I[sel] = Rho[sel] * (F[sel] @ (E + I))   # 고른 조각만 한 번 더 튕겨서 갱신
        errs.append(np.abs(I - Iref).sum() / Iref.sum())
    return np.array(errs)
fig, ax = plt.subplots(figsize=(9, 3.4))
for K, col in [(M, "#222"), (M // 4, "#2a7"), (M // 8, "#d80"), (M // 16, "#c33")]:
    e = cache_run(K)
    lab = "매 프레임 전부" if K == M else f"매 프레임 {K}조각 ({K / M * 100:.0f}%)"
    ax.plot(e * 100, color=col, lw=1.8, label=lab)
    # 오차가 5% 아래로 내려오는 프레임
    below = np.where(e[60:] < 0.05)[0]
    R[f"gi_frames_to_5pct_K{K}"] = int(below[0]) if len(below) else None
ax.axvline(60, color="#888", ls=":"); ax.text(63, 92, "창문을 활짝 엽니다", fontsize=9.5, color="#555")
ax.set_xlabel("프레임"); ax.set_ylabel("튕긴 빛의 오차 (%)"); ax.set_ylim(0, 100); ax.grid(alpha=0.25); ax.legend(fontsize=9)
ax.set_title("캐시를 한 프레임에 조금씩만 고치면, 튕긴 빛은 몇 프레임에 걸쳐 따라잡습니다", fontsize=11)
fig.savefig(f"{OUT}/fig5_cache_catchup.png", dpi=130, bbox_inches="tight"); plt.close(fig)
R["gi_patches"] = M

# ---------- 그림 6: 뉴럴 텍스처 압축 흐름 ----------
fig, ax = plt.subplots(figsize=(11, 4.2)); ax.set_xlim(0, 11); ax.set_ylim(-0.4, 4); ax.axis("off")
ins = [("컬러 맵", "RGB 3채널", "#f7d9c4"), ("노멀 맵", "XY 2채널", "#c9d7f7"), ("마스크 맵", "금속·AO·매끈함", "#d7efc9")]
for k, (a, b, c) in enumerate(ins):
    box(ax, 0.2, 2.9 - k * 1.2, 2.2, 0.95, c, "#888", a, b, fs=10, sfs=8.5)
ax.annotate("", xy=(3.4, 1.85), xytext=(2.6, 1.85), arrowprops=dict(arrowstyle="-|>", lw=2, color="#555"))
box(ax, 3.5, 1.1, 2.4, 1.5, "#eee6fb", "#7a5fc1", "미리 학습", "세 장을 한 묶음으로\n작은 신경망에 외웁니다", fs=10.5)
ax.annotate("", xy=(6.9, 1.85), xytext=(6.1, 1.85), arrowprops=dict(arrowstyle="-|>", lw=2, color="#555"))
box(ax, 7.0, 1.1, 1.7, 1.5, "#fff6dc", "#d6a72c", "압축 데이터", "메모리는 따로\n저장할 때의 절반\n(영상 설명 기준)", fs=10, sfs=8)
ax.annotate("", xy=(9.2, 1.85), xytext=(8.85, 1.85), arrowprops=dict(arrowstyle="-|>", lw=2, color="#555"))
box(ax, 9.25, 1.1, 1.6, 1.5, "#e6f0fb", "#4a7fc1", "게임 실행 중", "픽셀마다 신경망이\n컬러·노멀·금속·\n매끈함·AO 복원", fs=10, sfs=7.8)
ax.text(5.5, -0.15, "따로따로 압축하던 걸 묶어서 압축합니다. 대신 읽을 때마다 작은 계산이 붙습니다", ha="center", fontsize=9.5, color="#2d5d99")
ax.set_title("뉴럴 텍스처 압축은 이렇게 돌아갑니다", fontsize=12.5, weight="bold")
fig.savefig(f"{OUT}/fig6_ntc.png", dpi=130, bbox_inches="tight"); plt.close(fig)

json.dump(R, open(f"{OUT}/result.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False, indent=1))
