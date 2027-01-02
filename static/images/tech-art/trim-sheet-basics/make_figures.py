# 트림 시트 소개글 그림 (numpy + matplotlib, 글꼴 WenQuanYi Zen Hei)
# 실행: python3 make_figures.py  (몇 초)
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Polygon

plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.dirname(os.path.abspath(__file__))
N = 512
LIGHT = np.array([-0.45, 0.55, 0.70]); LIGHT /= np.linalg.norm(LIGHT)

# ---------------------------------------------------------------- 트림 시트 만들기
# 띠: (이름, 위쪽 px, 아래쪽 px, 색)
STRIPS = [
    ("처마 몰딩", 0, 64, (0.78, 0.74, 0.66)),
    ("금속 띠(베벨)", 64, 96, (0.55, 0.58, 0.62)),
    ("벽돌 띠", 96, 160, (0.62, 0.33, 0.25)),
    ("창틀 나무(베벨)", 160, 192, (0.50, 0.34, 0.20)),
    ("얇은 베벨", 192, 208, (0.70, 0.70, 0.70)),
    ("리벳 띠", 208, 224, (0.45, 0.47, 0.50)),
    ("벽 패널", 224, 352, (0.80, 0.78, 0.72)),
    ("콘크리트", 352, 512, (0.62, 0.62, 0.60)),
]

def pnoise(u, v, seed, octaves=4):
    """u 방향으로 주기 N 인 잡음(정수 주파수 사인 합)."""
    rng = np.random.default_rng(seed)
    out = np.zeros_like(u, dtype=float)
    for o in range(octaves):
        for _ in range(3):
            fu = rng.integers(1, 6) * 2 ** o
            fv = rng.uniform(1, 6) * 2 ** o
            ph = rng.uniform(0, 2 * np.pi, 2)
            out += np.sin(2 * np.pi * fu * u / N + ph[0]) * np.sin(2 * np.pi * fv * v / N + ph[1]) / 2 ** o
    return out / 3

def bevel(t, w):
    """띠 안쪽 좌표 t(0~1) 에서 양끝 w 폭에 45도 경사 높이."""
    h = np.minimum(np.minimum(t, 1 - t) / w, 1.0)
    return h * w  # 높이 = 거리 → 45도

def build_sheet():
    v, u = np.mgrid[0:N, 0:N].astype(float)
    height = np.zeros((N, N)); alb = np.zeros((N, N, 3))
    for name, a, b, col in STRIPS:
        m = (v >= a) & (v < b)
        t = (v - a) / (b - a)
        H = b - a
        if name == "처마 몰딩":
            prof = 0.35 * np.exp(-((t - 0.2) / 0.08) ** 2) + 0.25 * (t > 0.45) * (t < 0.7) + 0.5 * np.exp(-((t - 0.85) / 0.06) ** 2)
            h = prof * H * 0.6 + bevel(t, 0.06) * H * 0.3
        elif name == "벽돌 띠":
            bw, bh = 64, 16
            row = ((v - a) // bh).astype(int)
            uu = (u + (row % 2) * bw / 2) % bw
            vv = (v - a) % bh
            mortar = (uu < 3) | (vv < 2.5)
            h = np.where(mortar, 0.0, 3.0) + 0.4 * pnoise(u, v, 3, 3)
            tone = 0.9 + 0.2 * np.sin(row * 1.7 + ((u + (row % 2) * bw / 2) // bw) * 2.3)
            c = np.where(mortar[..., None], np.array([0.72, 0.70, 0.66]), np.array(col) * tone[..., None])
            alb[m] = c[m]; height[m] = h[m]; continue
        elif name == "리벳 띠":
            du = (u % 32) - 16; dv = (v - a) - 8
            r = np.sqrt(du ** 2 + dv ** 2)
            h = np.clip(4.5 - r, 0, None) ** 0.8 + bevel(t, 0.15) * H * 0.5
        elif name == "벽 패널":
            pu = u % 128
            seam = np.minimum(pu, 128 - pu)
            h = np.minimum(seam / 4.0, 1.0) * 4 + bevel(t, 0.05) * H * 0.4 + 0.3 * pnoise(u, v, 5)
        elif name == "콘크리트":
            h = 0.8 * pnoise(u, v, 7, 5) + bevel(t, 0.03) * H * 0.3
        else:  # 베벨 띠들
            wood = name.startswith("창틀")
            h = bevel(t, 0.25 if H <= 16 else 0.2) * H + (0.3 * np.sin(u / 7 + 3 * np.sin(v / 9)) if wood else 0.15 * pnoise(u, v, 11))
        tint = 1 + 0.06 * pnoise(u, v, hash(name) % 97, 3)
        c = np.array(col) * tint[..., None]
        alb[m] = c[m]; height[m] = h[m]
    gy, gx = np.gradient(height)
    # 띠 경계는 잇지 않는다(띠마다 따로 계산한 것처럼)
    for _, a, b, _ in STRIPS:
        gy[a, :] = 0; gy[b - 1, :] = 0
    n = np.dstack([-gx, gy, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return np.clip(alb, 0, 1), n, height

ALB, NRM, HGT = build_sheet()

def shade(alb, nrm, light=LIGHT, amb=0.35):
    lam = np.clip((nrm * light).sum(-1), 0, 1)
    return np.clip(alb * (amb + (1 - amb) * lam)[..., None], 0, 1)

LIT = shade(ALB, NRM)

def sample(strip_idx, w, h, u_scale=1.0, rot=False):
    """띠 하나를 w×h 사각형에 UV 로 붙인다(가로 반복)."""
    _, a, b, _ = STRIPS[strip_idx]
    if rot:
        img = sample(strip_idx, h, w, u_scale)
        return np.rot90(img)
    vs = np.linspace(a, b - 1e-3, h).astype(int)
    us = (np.arange(w) * (b - a) / h * u_scale).astype(int) % N  # 텍셀 밀도 유지
    return LIT[vs][:, us]

# ---------------------------------------------------------------- 파사드 만들기
def facade(W=720, H=560, seed=0, windows=True):
    img = np.zeros((H, W, 3))
    y = 0
    def band(idx, hh):
        nonlocal y
        img[y:y + hh] = sample(idx, W, hh); y += hh
    band(0, 56); band(1, 20)
    floors = 3; fh = (H - 56 - 20 - 90) // floors
    for f in range(floors):
        top = y
        img[y:y + fh] = sample(6, W, fh); y += fh
        if windows:
            ww, wh = 110, int(fh * 0.62)
            for k in range(4):
                x0 = 40 + k * 170; y0 = top + int(fh * 0.16)
                img[y0:y0 + wh, x0:x0 + ww] = np.array([0.18, 0.24, 0.30]) + np.linspace(0.12, 0, wh)[:, None, None]
                fw = 12
                img[y0 - fw:y0, x0 - fw:x0 + ww + fw] = sample(3, ww + 2 * fw, fw)
                img[y0 + wh:y0 + wh + fw, x0 - fw:x0 + ww + fw] = sample(3, ww + 2 * fw, fw)
                img[y0:y0 + wh, x0 - fw:x0] = sample(3, fw, wh, rot=True)
                img[y0:y0 + wh, x0 + ww:x0 + ww + fw] = sample(3, fw, wh, rot=True)
                img[y0 + wh + fw:y0 + wh + fw + 8, x0 - fw - 6:x0 + ww + fw + 6] = sample(4, ww + 2 * fw + 12, 8)
        bh = 14 if f < floors - 1 else 0
        if bh:
            img[y - bh:y] = sample(5, W, bh)
    img[y:H] = sample(2, W, 40)[:, :, :][np.arange(H - y) % 40] if False else np.vstack([sample(2, W, 40), sample(7, W, H - y - 40)])
    return img

# ---------------------------------------------------------------- 그림 1: 개념도
def fig1():
    fig = plt.figure(figsize=(12, 6.2), dpi=110)
    ax1 = fig.add_axes([0.02, 0.08, 0.36, 0.82]); ax2 = fig.add_axes([0.50, 0.08, 0.48, 0.82])
    ax1.imshow(LIT, extent=[0, 1, 0, 1]); ax1.set_xticks([]); ax1.set_yticks([])
    ax1.set_title("텍스처 한 장 (트림 시트)", fontsize=14)
    for i, (name, a, b, _) in enumerate(STRIPS):
        yc = 1 - (a + b) / 2 / N
        ax1.axhline(1 - b / N, color="white", lw=0.8, alpha=0.8)
        ax1.text(1.02, yc, f"{i + 1} {name}", va="center", fontsize=9.5, transform=ax1.transData)
    F = facade()
    ax2.imshow(F); ax2.set_xticks([]); ax2.set_yticks([])
    ax2.set_title("그 한 장으로 만든 건물 정면", fontsize=14)
    # 번호표: 띠 번호 = 정면에서 쓰인 곳
    def badge(ax, x, y, k):
        ax.text(x, y, str(k), ha="center", va="center", fontsize=10, color="white", fontweight="bold",
                bbox=dict(boxstyle="circle,pad=0.25", fc="#d9534f", ec="white", lw=1))
    for i, (name, a_, b_, _) in enumerate(STRIPS):
        badge(ax1, 0.04, 1 - (a_ + b_) / 2 / N, i + 1)
    spots = {1: [(700, 28)], 2: [(700, 86)], 3: [(700, 470)], 4: [(40, 160), (226, 100)], 5: [(300, 443)],
             6: [(180, 200), (610, 331)], 7: [(180, 150), (700, 300)], 8: [(360, 530)]}
    for k, pts in spots.items():
        for (x, y) in pts:
            badge(ax2, x, y, k)
    fig.savefig(f"{OUT}/fig1_concept.png", bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- 그림 2: 배치
def fig2():
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.6), dpi=110, gridspec_kw=dict(width_ratios=[1, 1.9]))
    ax = axs[0]
    ax.imshow(LIT, extent=[0, N, N, 0])
    for name, a, b, _ in STRIPS:
        ax.axhline(b, color="yellow", lw=0.8)
        ax.text(N + 8, (a + b) / 2, f"{b - a}px  V {1 - b / N:.3f}~{1 - a / N:.3f}".replace("~", " - "), va="center", fontsize=8.5)
    for x in range(0, N + 1, 64):
        ax.axvline(x, color="white", lw=0.4, alpha=0.5)
    ax.set_xlim(0, N); ax.set_ylim(N, 0); ax.set_xticks([0, 256, 512]); ax.set_yticks([0, 256, 512])
    ax.set_title("띠 높이를 격자에 맞춰 나눕니다", fontsize=12)
    ax = axs[1]
    tiled = np.hstack([LIT, LIT])
    ax.imshow(tiled, extent=[0, 2 * N, N, 0])
    ax.axvline(N, color="#d9534f", lw=2, ls="--")
    ax.text(N + 10, N - 20, "이음매", color="#d9534f", fontsize=11, fontweight="bold")
    ax.set_xticks([0, 512, 1024]); ax.set_xticklabels(["U 0", "U 1", "U 2"]); ax.set_yticks([])
    ax.set_title("가로(U)로 두 번 이어 붙여도 이음매가 안 보입니다", fontsize=12)
    fig.tight_layout(); fig.savefig(f"{OUT}/fig2_layout.png", bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- 그림 3: UV 쌓기
def fig3():
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 5.2), dpi=110, gridspec_kw=dict(width_ratios=[1, 2.1]))
    ax = axs[0]
    # 처마 단면(로우폴리) 네 면
    pts = np.array([[0, 0], [0, 1.0], [0.5, 1.5], [1.6, 1.5], [1.6, 1.9]])
    ax.plot(pts[:, 0], pts[:, 1], "-o", color="#333", lw=2.5)
    labels = ["A", "B", "C", "D"]; cols = ["#e74c3c", "#3498db", "#2ecc71", "#f39c12"]
    for i in range(4):
        m = (pts[i] + pts[i + 1]) / 2
        ax.plot(pts[i:i + 2, 0], pts[i:i + 2, 1], color=cols[i], lw=5, alpha=0.7)
        ax.text(m[0] + 0.12, m[1] - 0.05, labels[i], fontsize=14, color=cols[i], fontweight="bold")
    ax.fill_between([-0.6, 0], 0, 1.9, color="#ccc")
    ax.text(-0.55, 0.9, "벽", fontsize=12)
    ax.set_aspect("equal"); ax.set_xlim(-0.7, 2.2); ax.set_ylim(-0.2, 2.2); ax.axis("off")
    ax.set_title("처마 단면: 면 네 개(A~D)".replace("~", "-"), fontsize=12)
    ax = axs[1]
    _, a, b, _ = STRIPS[0]
    reps = 4
    strip = np.hstack([LIT[a:b]] * reps)
    ax.imshow(LIT[0:224].repeat(1, 0).__array__()[:, :, :] if False else np.hstack([LIT[0:224]] * reps), extent=[0, reps, 1 - 224 / N, 1], aspect="auto")
    ax.axhspan(1 - 208 / N - 0.2, 1 - 224 / N, color="white")
    # 각 면 길이 비율로 V 구간을 나눔
    lens = np.linalg.norm(np.diff(pts, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(lens)]) / lens.sum()
    v_top, v_bot = 1 - a / N, 1 - b / N
    for i in range(4):
        y1 = v_top - cum[i] * (v_top - v_bot); y0 = v_top - cum[i + 1] * (v_top - v_bot)
        ax.add_patch(Rectangle((0, y0), 3.2, y1 - y0, fill=False, ec=cols[i], lw=2.2))
        ax.text(3.25, (y0 + y1) / 2, labels[i], color=cols[i], fontsize=11, va="center", fontweight="bold")
    # 다른 물체 두 개도 같은 띠에 겹쳐 쌓기
    _, a2, b2, _ = STRIPS[3]
    v2t, v2b = 1 - a2 / N, 1 - b2 / N
    ax.add_patch(Rectangle((0, v2b), 2.4, v2t - v2b, fill=False, ec="cyan", lw=2.0))
    ax.add_patch(Rectangle((0.02, v2b + 0.006), 1.1, v2t - v2b - 0.012, fill=False, ec="white", lw=2.2, ls="--"))
    ax.annotate("창틀 가로대(U 0 - 2.4)", (2.4, (v2t + v2b) / 2), (2.6, v2b - 0.085), color="#0a7f8f", fontsize=10,
                arrowprops=dict(arrowstyle="->", color="#0a7f8f"))
    ax.annotate("창틀 세로대(U 0 - 1.1)\n같은 띠에 겹쳐 놓음", (1.1, (v2t + v2b) / 2), (0.15, v2b - 0.085), color="black", fontsize=10,
                arrowprops=dict(arrowstyle="->", color="black"))
    for k in range(1, reps):
        ax.axvline(k, color="white", lw=0.6, alpha=0.6, ls=":")
    ax.set_xlim(0, reps); ax.set_ylim(v2b - 0.11, 1)
    ax.set_xticks(range(reps + 1)); ax.set_xticklabels([f"U {k}" for k in range(reps + 1)])
    ax.set_yticks([v_top, v_bot, v2t, v2b]); ax.set_yticklabels([f"V {x:.3f}" for x in [v_top, v_bot, v2t, v2b]], fontsize=8)
    ax.set_title("UV: 처마 3.2m 는 몰딩 띠에, 창틀 두 조각은 나무 띠에 겹쳐 놓습니다", fontsize=11.5)
    fig.tight_layout(); fig.savefig(f"{OUT}/fig3_uv_stack.png", bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- 그림 4: 베벨 노멀 (Ultimate Trim)
def render_cube(bevel_w, size=360, ang=45.0):
    """직교 카메라로 정육면체를 그린다. 모서리 bevel_w 폭 안에서 노멀을 모서리 쪽으로 기울인다."""
    th, ph = np.radians(35), np.radians(-40)
    Rx = np.array([[1, 0, 0], [0, np.cos(th), -np.sin(th)], [0, np.sin(th), np.cos(th)]])
    Ry = np.array([[np.cos(ph), 0, np.sin(ph)], [0, 1, 0], [-np.sin(ph), 0, np.cos(ph)]])
    R = Rx @ Ry  # 월드→카메라
    ys, xs = np.mgrid[0:size, 0:size]
    px = (xs / size - 0.5) * 3.4; py = -(ys / size - 0.53) * 3.4
    o_cam = np.stack([px, py, np.full_like(px, 5.0)], -1)
    d_cam = np.array([0, 0, -1.0])
    o = o_cam @ R; d = d_cam @ R  # 카메라→월드 (R 직교)
    tmin = np.full(px.shape, -np.inf); tmax = np.full(px.shape, np.inf)
    for k in range(3):
        t1 = (-1 - o[..., k]) / d[k]; t2 = (1 - o[..., k]) / d[k]
        tmin = np.maximum(tmin, np.minimum(t1, t2)); tmax = np.minimum(tmax, np.maximum(t1, t2))
    hit = tmax >= np.maximum(tmin, 0)
    p = o + tmin[..., None] * d
    ax_ = np.argmax(np.abs(p), -1)
    n = np.zeros_like(p)
    np.put_along_axis(n, ax_[..., None], np.sign(np.take_along_axis(p, ax_[..., None], -1)), -1)
    if bevel_w > 0:
        for k in range(3):  # 면 위 다른 두 축 방향 모서리
            for s in (-1, 1):
                other = (ax_ != k)
                dist = 1 - s * p[..., k]
                w = np.clip(1 - dist / bevel_w, 0, 1)
                w = np.where(other & (dist >= 0), w, 0)
                tilt = np.tan(np.radians(ang)) * (w > 0) * np.clip(w * 1.0 + 0.0, 0, 1) ** 0.5
                n[..., k] += s * tilt
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
    L = np.array([0.5, 0.8, 0.35]); L /= np.linalg.norm(L)
    lam = np.clip((n * L).sum(-1), 0, 1)
    col = np.array([0.62, 0.64, 0.68]) * (0.25 + 0.75 * lam)[..., None]
    img = np.where(hit[..., None], col, 1.0)
    return img

def fig4():
    fig = plt.figure(figsize=(13, 5.0), dpi=110)
    gs = fig.add_gridspec(1, 4, width_ratios=[1.15, 0.75, 1, 1])
    ax = fig.add_subplot(gs[0])
    # 단면 비교
    ax.plot([0, 0, 1.2], [-1.2, 0, 0], color="#333", lw=3, label="로우폴리 실제 모양(각진 모서리)")
    tt = np.linspace(0, np.pi / 2, 30); r = 0.25
    ax.plot(np.r_[0, -r + r * np.cos(tt[::-1]) * 0 + (r * np.sin(tt) - r) * 0 + (-r + r * np.cos(np.pi / 2 - tt)) * 0 + 0][:1], [0][:1])
    ax.plot(np.r_[np.zeros(1), r - r * np.cos(tt), [1.2]] - r * 0, np.r_[[-1.2], -r + r * np.sin(tt), [0]] , color="#3498db", lw=2, ls="--", label="눈에 보이길 원하는 모양(둥근 베벨)")
    for x, y, nx, ny in [(0, -0.9, -1, 0), (0, -0.12, -0.7, 0.7), (0.12, 0, -0.7, 0.7), (0.9, 0, 0, 1)]:
        ax.annotate("", (x + 0.3 * nx, y + 0.3 * ny), (x, y), arrowprops=dict(arrowstyle="-|>", color="#e74c3c", lw=2))
    ax.text(-0.9, 0.35, "모서리 근처 노멀을\n45도로 기울이면\n두 면이 같은 방향을\n가리킵니다", fontsize=10, color="#e74c3c")
    ax.set_aspect("equal"); ax.set_xlim(-1.0, 1.4); ax.set_ylim(-1.3, 1.0); ax.axis("off")
    ax.legend(loc="lower right", fontsize=8.5, frameon=False)
    ax.set_title("단면으로 본 속임수", fontsize=12)
    ax = fig.add_subplot(gs[1])
    _, a, b, _ = STRIPS[1]
    col = NRM[a:b, 100]
    ang = np.degrees(np.arctan2(col[:, 1], col[:, 2]))
    t = (np.arange(b - a) + 0.5) / (b - a)
    nm = NRM[a:b, 90:110] * 0.5 + 0.5
    ax.imshow(nm, extent=[-60, -40, 1, 0], aspect="auto")
    ax.plot(ang, t, color="#333", lw=2)
    ax.axvline(0, color="#aaa", lw=0.8)
    ax.set_ylim(1, 0); ax.set_xlim(-60, 60); ax.set_xticks([-45, 0, 45]); ax.set_yticks([0, 0.5, 1])
    ax.set_xlabel("노멀 기울기(도)"); ax.set_ylabel("띠 안 위치(V)")
    ax.set_title("베벨 띠 노멀맵\n(위아래 끝이 약 45도)", fontsize=10.5)
    for i, (w, t) in enumerate([(0, "베벨 없음: 모서리가 칼같이 각집니다"), (0.12, "베벨 띠를 쓴 로우폴리: 모서리가 빛을 받습니다")]):
        ax = fig.add_subplot(gs[2 + i]); ax.imshow(render_cube(w)); ax.axis("off"); ax.set_title(t, fontsize=10.5)
    fig.tight_layout(); fig.savefig(f"{OUT}/fig4_bevel_trim.png", bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- 그림 5: 반복 가리기
def fig5():
    rng = np.random.default_rng(4)
    base = [facade() for _ in range(3)]
    plain = np.hstack(base)
    varied = []
    tints = [np.array([1.0, 0.93, 0.85]), np.array([0.86, 0.92, 1.0]), np.array([1.0, 1.0, 1.0])]
    for i, f in enumerate(base):
        g = f.copy()
        H, W, _ = g.shape
        # 버텍스 컬러 흉내: 건물마다 색조 + 아래쪽 때
        g *= tints[i]
        grime = np.clip((np.arange(H)[:, None] / H - 0.55) / 0.45, 0, 1) ** 1.5
        g *= 1 - 0.35 * grime[..., None] * (0.7 + 0.3 * np.sin(np.arange(W)[None, :] / (23 + 7 * i)))[..., None]
        # 데칼: 얼룩 두세 개 + 포스터 하나
        yy, xx = np.mgrid[0:H, 0:W]
        for _ in range(3):
            cx, cy, r = rng.uniform(60, W - 60), rng.uniform(90, H - 120), rng.uniform(25, 55)
            m = np.clip(1 - np.hypot((xx - cx) / r, (yy - cy) / (r * 1.6)), 0, 1) ** 0.7
            g *= 1 - 0.3 * m[..., None]
        px, py = int(rng.uniform(80, W - 180)), H - 150
        g[py:py + 70, px:px + 50] = np.array([[0.85, 0.2, 0.2], [0.2, 0.5, 0.85], [0.95, 0.8, 0.2]])[i]
        g[py + 10:py + 16, px + 8:px + 42] = 1.0
        varied.append(np.clip(g, 0, 1))
    fig, axs = plt.subplots(2, 1, figsize=(12, 6.8), dpi=110)
    axs[0].imshow(plain); axs[0].set_title("그대로 세 채 붙이기: 똑같은 건물이 반복되는 게 바로 보입니다", fontsize=12)
    axs[1].imshow(np.hstack(varied)); axs[1].set_title("같은 시트 + 버텍스 컬러(색조, 아래쪽 때) + 데칼(얼룩, 포스터)", fontsize=12)
    for a in axs: a.axis("off")
    fig.tight_layout(); fig.savefig(f"{OUT}/fig5_variation.png", bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- 그림 6: 메모리 예시 계산
def fig6():
    # 가정: BC7 급 압축 1바이트/텍셀, 밉맵 포함 4/3, 맵 3장(색, 노멀, ORM)
    def mb(side, maps=3):
        return side * side * 1 * 4 / 3 * maps / 2 ** 20
    pieces = 20
    unique = pieces * mb(1024)
    trim = mb(2048) + mb(2048)  # 트림 시트 1장 + 타일 텍스처 1장
    res = dict(pieces=pieces, unique_MB=round(unique, 1), trim_MB=round(trim, 1), ratio=round(unique / trim, 2))
    fig, ax = plt.subplots(figsize=(8.5, 4.2), dpi=110)
    bars = ax.barh(["조각마다 고유 텍스처\n(1024, 20조각)", "트림 시트 2048 1장\n+ 타일 텍스처 2048 1장"], [unique, trim], color=["#95a5a6", "#2e86de"])
    for bar, v in zip(bars, [unique, trim]):
        ax.text(v + 1, bar.get_y() + bar.get_height() / 2, f"{v:.0f} MB", va="center", fontsize=12)
    ax.set_xlabel("텍스처 메모리 (MB, 예시 계산)"); ax.set_xlim(0, unique * 1.2)
    ax.set_title("모듈 20조각을 입힐 때 드는 텍스처 메모리 (BC7, 밉맵 포함, 맵 3장)", fontsize=11.5)
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(f"{OUT}/fig6_memory.png", bbox_inches="tight"); plt.close(fig)
    return res

if __name__ == "__main__":
    fig1(); fig2(); fig3(); fig4(); fig5(); r = fig6()
    json.dump(r, open(f"{OUT}/result.json", "w"), ensure_ascii=False, indent=1)
    print(r)
