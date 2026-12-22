# GPC 2026 NMS 물 글 설명 그림. python3 make_figures.py
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, Polygon, FancyBboxPatch
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"] = False
OUT = __file__.rsplit("/", 1)[0] + "/"
SEA = "#2f7fb5"; SEA2 = "#9ccbe8"; LAND = "#8a6f4d"; RED = "#d1495b"; GRN = "#3a9a5b"; GRY = "#777"

def save(fig, name):
    fig.savefig(OUT + name, dpi=110, bbox_inches="tight", facecolor="white"); plt.close(fig)

def arrow(ax, a, b, c="k", lw=1.6, ms=14, ls="-"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=ms, color=c, lw=lw, linestyle=ls))

# 1. 예전 물: 레이마칭
def fig_old_raymarch():
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.6))
    for ax, n, title in [(axs[0], 10, "가까운 곳: 여러 번 전진해서 정확하게"), (axs[1], 4, "먼 곳: 몇 번만 전진해서 싸게")]:
        th = np.linspace(np.pi*0.15, np.pi*0.85, 300)
        R = 10
        r = R + 0.35*np.sin(th*40)
        ax.fill_between(r*np.cos(th), r*np.sin(th), 0, color=SEA2)
        ax.plot(r*np.cos(th), r*np.sin(th), color=SEA, lw=2)
        eye = np.array([-6.5, 13.2]); ax.plot(*eye, "o", color="k", ms=9); ax.text(eye[0]-0.3, eye[1]+0.5, "눈", fontsize=12)
        tgt = np.array([4.0 if n == 10 else 7.0, 9.3 if n == 10 else 6.9]) 
        d = tgt - eye
        ts = np.linspace(0, 1, n+1)
        pts = eye + np.outer(ts, d)
        ax.plot(pts[:, 0], pts[:, 1], "--", color=GRY)
        ax.plot(pts[1:, 0], pts[1:, 1], "o", color=RED, ms=5)
        ax.text(*(pts[-1] + [0.3, 0.3]), "닿았다!", color=RED, fontsize=11)
        ax.set_title(title, fontsize=13); ax.set_aspect("equal"); ax.axis("off")
        ax.set_xlim(-9, 10); ax.set_ylim(4, 15)
    fig.suptitle("예전 NMS 물: 화면 픽셀마다 '반지름 R + 물결' 표면을 향해 광선을 조금씩 전진", fontsize=13)
    save(fig, "old_raymarch.png")

# 2. 털 난 공 문제
def fig_hairy_ball():
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.8))
    ax = axs[0]
    for i in range(9):
        ax.plot([i, i], [0, 8], color=SEA, lw=1); ax.plot([0, 8], [i, i], color=SEA, lw=1)
    ax.set_title("평평한 격자: 칸이 모두 같은 크기", fontsize=13); ax.set_aspect("equal"); ax.axis("off")
    ax = axs[1]
    ax.add_patch(Circle((0, 0), 1, color=SEA2, zorder=0))
    tilt = 0.35
    for lon in np.linspace(0, np.pi, 9):
        t = np.linspace(-np.pi/2, np.pi/2, 100)
        x = np.cos(t)*np.cos(lon); z = np.cos(t)*np.sin(lon); y = np.sin(t)
        yy = y*np.cos(tilt) - z*np.sin(tilt)
        ax.plot(x, yy, color=SEA, lw=1)
    for lat in np.linspace(-np.pi/2, np.pi/2, 9)[1:-1]:
        lo = np.linspace(0, 2*np.pi, 200)
        x = np.cos(lat)*np.cos(lo); z = np.cos(lat)*np.sin(lo); y = np.sin(lat)*np.ones_like(lo)
        yy = y*np.cos(tilt) - z*np.sin(tilt); front = (y*np.sin(tilt)+z*np.cos(tilt)) < 0.05
        ax.plot(np.where(front, x, np.nan), np.where(front, yy, np.nan), color=SEA, lw=1)
    ax.annotate("여기서 칸이 한 점으로\n오그라든다 (극점)", xy=(0, np.cos(tilt)*0.98), xytext=(0.55, 1.18), fontsize=11,
                color=RED, arrowprops=dict(arrowstyle="->", color=RED))
    ax.set_xlim(-1.3, 1.7); ax.set_ylim(-1.2, 1.45)
    ax.set_title("공에 씌우면: 어딘가는 반드시 찌그러짐", fontsize=13); ax.set_aspect("equal"); ax.axis("off")
    save(fig, "hairy_ball.png")

# 3. 노멀 앵커링: 플레이어 따라 움직이는 평평한 격자
def fig_anchor():
    fig, ax = plt.subplots(figsize=(11, 5.2))
    R = 5
    th = np.linspace(np.pi*0.18, np.pi*0.82, 300)
    ax.fill_between(R*np.cos(th), R*np.sin(th), 0, color=SEA2); ax.plot(R*np.cos(th), R*np.sin(th), color=SEA, lw=2)
    for k, a in enumerate([np.pi*0.70, np.pi*0.5, np.pi*0.30]):
        p = R*np.array([np.cos(a), np.sin(a)]); n = np.array([np.cos(a), np.sin(a)]); t = np.array([np.sin(a), -np.cos(a)])
        ax.plot(*p, "o", color="k", ms=8)
        arrow(ax, p, p + 1.2*n, c=GRN); arrow(ax, p, p + 1.2*t, c=RED)
        g = [p + s*t for s in np.linspace(-1.6, 1.6, 9)]
        for q in g: ax.plot(*zip(q - 0.08*n, q + 0.08*n), color="k", lw=1)
        ax.plot(*zip(g[0], g[-1]), color="k", lw=1.2)
        ax.text(*(p + 1.45*n + [-0.2, 0]), f"y = 행성 법선", color=GRN, fontsize=10, ha="center")
        ax.text(*(p - 0.75*n + [0, -0.1]), f"{k+1}", fontsize=13, ha="center", weight="bold")
    arrow(ax, (-3.4, 5.6), (3.4, 5.6), c=GRY, ls="--"); ax.text(0, 6.95, "플레이어 이동 →", ha="center", fontsize=11, color=GRY)
    ax.text(0, -0.4, "검은 선: 그 순간 플레이어 발밑에 까는 평평한 물 격자\n"
            "빨강: x = (직전 z × y) 정규화, z = x × y 로 매 프레임 다시 맞춘 축", ha="center", va="top", fontsize=11)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-6.5, 6.5); ax.set_ylim(-2.2, 7.6)
    ax.set_title("노멀 앵커링: 격자를 행성에 고정하지 않고 플레이어 발밑에 계속 다시 붙인다", fontsize=13)
    save(fig, "normal_anchoring.png")

# 4. 평면 → 구: 정점 셰이더에서 휘기
def fig_bend():
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.4))
    R = 4
    for ax, bend in [(axs[0], False), (axs[1], True)]:
        th = np.linspace(np.pi*0.2, np.pi*0.8, 300)
        ax.fill_between(R*np.cos(th), R*np.sin(th), 0, color="#e8e0d2"); ax.plot(R*np.cos(th), R*np.sin(th), color=LAND, lw=1.5)
        xs = np.linspace(-2.8, 2.8, 15)
        if not bend:
            P = np.stack([xs, np.full_like(xs, R)], 1)
            ax.set_title("1단계: 발밑에 평평한 격자 (CPU, 아주 단순)", fontsize=12)
        else:
            a = np.pi/2 - xs/R
            P = np.stack([R*np.cos(a), R*np.sin(a)], 1)
            for x, q in zip(xs, P): arrow(ax, (x, R+0.02), q, c=GRY, lw=0.8, ms=8)
            ax.set_title("2단계: 정점 셰이더에서 행성 곡면으로 휘기", fontsize=12)
        ax.plot(P[:, 0], P[:, 1], "-", color=SEA, lw=2.4); ax.plot(P[:, 0], P[:, 1], "o", color=SEA, ms=4)
        ax.plot(0, R, "o", color="k", ms=7); ax.text(0, R+0.25, "플레이어", ha="center", fontsize=10)
        ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-3.6, 3.6); ax.set_ylim(2.2, 4.7)
    fig.text(0.5, 0.06, "발표에서는 이 휘는 단계에 입체 사영(stereographic projection)을 씁니다. 그림은 모양만 보이려고 단순화했습니다.", ha="center", fontsize=10, color=GRY)
    save(fig, "flat_to_sphere.png")

# 5. 3D 파도 벡터를 접평면에 투영
def fig_wave_proj():
    fig, ax = plt.subplots(figsize=(10, 5.4))
    R = 4
    ax.add_patch(Circle((0, 0), R, color=SEA2, alpha=0.6))
    k3 = np.array([1.0, 0.25]); k3 = k3/np.linalg.norm(k3)*2.0
    arrow(ax, (-5.6, -3.6), (-5.6, -3.6) + k3, c=RED, lw=2.5); ax.text(-6.4, -4.5, "3D로 정의한 파도 방향 k\n(행성 어디서나 같은 값)", color=RED, fontsize=10)
    for a in [np.pi*0.85, np.pi*0.6, np.pi*0.35]:
        n = np.array([np.cos(a), np.sin(a)]); t = np.array([-np.sin(a), np.cos(a)]); p = R*n
        ax.plot(*zip(p - 1.8*t, p + 1.8*t), color=GRY, lw=1)
        kt = k3 - np.dot(k3, n)*n
        arrow(ax, p, p + k3, c=RED, lw=1.2, ls="--"); arrow(ax, p, p + kt, c=GRN, lw=2.5)
        ax.plot(*p, "o", color="k", ms=6)
    ax.text(3.3, 4.3, "초록: 그 자리 접평면에 눌러 담은 2D 파도 방향\n→ 평면용 Gerstner 계산에 그대로 넣는다", color=GRN, fontsize=10)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-6.6, 8); ax.set_ylim(-5.0, 6.4)
    ax.set_title("파도를 3D로 정의하고 플레이어 자리의 접평면에 투영 (CPU에서 몇 번 계산)", fontsize=13)
    save(fig, "wave_projection.png")

# 6. Gerstner 파도 합
def gerstner(x, A, L, ph, steep=0.8):
    k = 2*np.pi/L; t = np.linspace(0, 2*np.pi*x.max()/L*1.02, 4000)
    X = t/k - steep*A*np.sin(t + ph); Y = A*np.cos(t + ph)
    return np.interp(x, X, Y)
def fig_gerstner():
    x = np.linspace(0, 40, 2000)
    W = [(1.0, 18, 0.0), (0.45, 7.3, 1.2), (0.22, 3.1, 2.4), (0.1, 1.3, 0.7)]
    fig, axs = plt.subplots(len(W)+1, 1, figsize=(10, 6.6), sharex=True)
    tot = np.zeros_like(x)
    for ax, (A, L, ph) in zip(axs, W):
        y = gerstner(x, A, L, ph); tot += y
        ax.plot(x, y, color=SEA, lw=1.5); ax.set_ylim(-1.1, 1.1); ax.set_yticks([]); ax.text(40.5, 0, f"파장 {L}m", va="center", fontsize=10)
        for s in ax.spines.values(): s.set_visible(False)
    axs[-1].fill_between(x, tot, -2.5, color=SEA2); axs[-1].plot(x, tot, color=SEA, lw=2); axs[-1].set_ylim(-2, 2); axs[-1].set_yticks([])
    axs[-1].text(40.5, 0, "합친 바다", va="center", fontsize=11, weight="bold", color=SEA)
    axs[-1].set_xlabel("거리 (m)")
    fig.suptitle("Gerstner 파도 여러 개를 더한다: 마루는 뾰족, 골은 넓게 (아티스트가 하나씩 조절)", fontsize=13)
    save(fig, "gerstner_sum.png")

# 7. 기지 안 물 지우기: 2패스
def fig_base_passes():
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.4))
    for i, ax in enumerate(axs):
        ax.add_patch(Rectangle((0, 0), 10, 4, color=SEA2 if i < 2 else SEA2))
        ax.plot([0, 10], [4, 4], color=SEA, lw=2)
        base = Rectangle((3, 2.2), 4, 3.2, fill=(i != 0), facecolor="#f2efe8", edgecolor="k", lw=2, zorder=3)
        ax.add_patch(base)
        ax.set_xlim(0, 10); ax.set_ylim(0, 6.5); ax.set_aspect("equal"); ax.axis("off")
    axs[0].add_patch(Rectangle((3, 2.2), 4, 1.8, color="#7fb3d5")); axs[0].add_patch(Rectangle((3, 2.2), 4, 3.2, fill=False, edgecolor="k", lw=2))
    axs[0].set_title("문제: 기지 안까지 물이 차 보인다", fontsize=12)
    axs[1].add_patch(Rectangle((3, 2.2), 4, 3.2, facecolor="#ffd98a", edgecolor="k", lw=2, zorder=3))
    axs[1].text(5, 3.8, "패스 1\n'이 픽셀은\n기지 안인가?'", ha="center", va="center", fontsize=11, zorder=4)
    axs[1].set_title("물 없는 공간을 닫힌 저폴리 메시로 표시", fontsize=12)
    axs[2].text(5, 3.8, "패스 2\n표시된 곳의\n물을 지운다", ha="center", va="center", fontsize=11, zorder=4)
    axs[2].set_title("결과: 기지 안은 말라 있다", fontsize=12)
    for a, b in [(axs[0], axs[1]), (axs[1], axs[2])]:
        pass
    fig.text(0.355, 0.5, "→", fontsize=30, ha="center"); fig.text(0.655, 0.5, "→", fontsize=30, ha="center")
    save(fig, "base_exclusion.png")

# 8. 조각 이음매 문제
def fig_seams():
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, ok in [(axs[0], False), (axs[1], True)]:
        ax.add_patch(Rectangle((0, 0), 12, 3, color=SEA2)); ax.plot([0, 12], [3, 3], color=SEA, lw=2)
        for x0 in [1.5, 7.5]:
            ax.add_patch(Rectangle((x0, 1.2), 3, 2.8, facecolor="#f2efe8", edgecolor="k", lw=2))
        ax.add_patch(Rectangle((4.5, 1.8), 3, 1.6, facecolor="#f2efe8", edgecolor=("k" if ok else GRY), lw=2, ls=("-" if ok else "--")))
        if not ok:
            ax.add_patch(Rectangle((4.5, 1.8), 3, 1.2, color="#7fb3d5", alpha=0.8))
            ax.text(6, -0.15, "조각을 이어 붙인 곳이\n완전히 막히지 않아 물이 샌다", ha="center", va="top", fontsize=11, color=RED)
            ax.set_title("처음: 기지 전체를 한 덩어리 닫힌 메시로 가정", fontsize=12)
        else:
            ax.text(6, -0.15, "조각마다 따로 닫고, 연결 통로는\n깊이를 쓰지 않게 (작은 틈은 감수)", ha="center", va="top", fontsize=11, color=GRN)
            ax.set_title("고친 뒤: 조각별로 막는다", fontsize=12)
        ax.set_xlim(0, 12); ax.set_ylim(-1.4, 4.6); ax.set_aspect("equal"); ax.axis("off")
    save(fig, "base_seams.png")

# 9. 듬성듬성 SSR 걸음
def fig_ssr_steps():
    i = np.arange(1, 9); t = 1000*(i/8)**4
    fig, ax = plt.subplots(figsize=(11, 3.4))
    ax.plot([0, 1000], [0, 0], color=GRY, lw=1)
    ax.plot(t, np.zeros_like(t), "o", color=RED, ms=9)
    for k, v in zip(i, t):
        if k >= 5: ax.text(v, 0.12, f"{k}번째\n{v:.0f}m", ha="center", fontsize=10)
    ax.text(40, -0.42, "1~4번째: 0.2m, 3.9m, 20m, 62m (수면 근처에 몰려 있음)", fontsize=10)
    ax.plot(0, 0, "s", color="k", ms=9); ax.text(0, -0.2, "수면", ha="center", fontsize=10)
    ax.set_ylim(-0.6, 0.5); ax.set_xlim(-30, 1040); ax.set_yticks([]); ax.set_xlabel("반사 광선을 따라간 거리 (m)")
    for s in ["left", "right", "top"]: ax.spines[s].set_visible(False)
    ax.set_title("반사 광선을 1km까지 8걸음만: 거리 = 1000 × (i/8)⁴, 앞은 촘촘하고 뒤로 갈수록 성큼", fontsize=12)
    save(fig, "ssr_steps.png")

# 10. 반사 폴백 순서
def fig_fallback():
    fig, ax = plt.subplots(figsize=(11, 3.6)); ax.axis("off"); ax.set_xlim(0, 11); ax.set_ylim(0, 3.6)
    boxes = [(0.2, "1. 화면 공간 반사(SSR)\n출렁이는 실제 수면에서", SEA2),
             (3.9, "2. 평평한 가짜 수면에서\nSSR 한 번 더\n(파도 법선만큼 살짝 비틂)", "#cfe3f1"),
             (7.6, "3. 그래도 없으면\n예전 평면 반사 재사용\n(지형 + 하늘만)", "#eee")]
    for x, s, c in boxes:
        ax.add_patch(FancyBboxPatch((x, 1.0), 3.1, 1.9, boxstyle="round,pad=0.08", facecolor=c, edgecolor="k"))
        ax.text(x+1.55, 1.95, s, ha="center", va="center", fontsize=11)
    for x in [3.35, 7.05]:
        arrow(ax, (x, 1.95), (x+0.5, 1.95)); ax.text(x+0.25, 3.15, "못 찾으면", ha="center", fontsize=10, color=RED)
    ax.text(5.5, 0.35, "화면 밖으로 나가거나 광선이 뒤로 꺾이면 1단계가 실패합니다. 평평한 면에서는 뒤로 꺾이는 일이 없어서 2단계가 받쳐 줍니다.", ha="center", fontsize=10, color=GRY)
    save(fig, "reflection_fallback.png")

# 11. 픽셀보다 작은 파도 → 거칠기
def fig_variance():
    lam = np.logspace(-1.5, 2.5, 400)
    spec = lam**1.5/(1+(lam/60)**4)
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.4))
    for ax, lc, title in [(axs[0], 0.25, "가까운 픽셀: 픽셀 하나가 땅 몇 cm"), (axs[1], 8, "먼 픽셀: 픽셀 하나가 땅 몇 m")]:
        ax.plot(lam, spec, color=SEA, lw=2)
        m = lam < lc
        ax.fill_between(lam[m], spec[m], color=RED, alpha=0.45, label="픽셀보다 작은 파도 → 거칠기로")
        ax.fill_between(lam[~m], spec[~m], color=SEA2, alpha=0.8, label="그려지는 파도 → 법선으로")
        ax.axvline(lc, color="k", ls="--"); ax.text(lc*1.15, spec.max()*0.55, "λc", fontsize=13)
        ax.set_xscale("log"); ax.set_xticks([0.1, 1, 10, 100]); ax.set_xticklabels(["0.1", "1", "10", "100"]); ax.set_xlabel("파장 (m, 로그)"); ax.set_yticks([]); ax.set_title(title, fontsize=12); ax.legend(fontsize=9, loc="upper left")
    fig.suptitle("픽셀이 담지 못하는 짧은 파도들의 분산(출렁임의 크기)을 더해서, 그만큼 반사를 뿌옇게", fontsize=13)
    save(fig, "subpixel_variance.png")

# 12. 거울 vs 로브
def fig_lobe():
    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    for ax, rough in [(axs[0], False), (axs[1], True)]:
        ax.plot([-3, 3], [0, 0], color=SEA, lw=3)
        arrow(ax, (-2.5, 2.2), (0, 0.02), c="k"); ax.text(-2.6, 2.4, "눈", fontsize=11)
        if not rough:
            arrow(ax, (0, 0.02), (2.5, 2.2), c=RED, lw=2.5); ax.set_title("예전: 모든 게 거울 (광선 한 줄)", fontsize=12)
        else:
            for a in np.linspace(-0.35, 0.35, 9):
                ang = np.arctan2(2.2, 2.5) + a; L = 2.9*np.exp(-(a/0.22)**2)
                arrow(ax, (0, 0.02), (L*np.cos(ang), L*np.sin(ang)), c=RED, lw=1.2, ms=8)
            ax.set_title("새 방식: 거칠기만큼 퍼진 '로브'를 통째로 추적", fontsize=12)
        ax.set_xlim(-3.2, 3.2); ax.set_ylim(-0.3, 3); ax.set_aspect("equal"); ax.axis("off")
    save(fig, "mirror_vs_lobe.png")

# 13. 물속 흡수: 빨강부터 사라진다
def fig_absorb():
    d = np.linspace(0, 40, 300)
    sa = {"R": 0.30, "G": 0.06, "B": 0.03}
    cols = {"R": "#d1495b", "G": "#3a9a5b", "B": "#2f6fb5"}
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axs[0]
    for c in "RGB": ax.plot(d, np.exp(-sa[c]*d), color=cols[c], lw=2.5, label=f"{c} 채널 (흡수 {sa[c]}/m)")
    ax.set_xlabel("빛이 물속을 지나온 거리 (m)"); ax.set_ylabel("남은 빛의 비율"); ax.legend(); ax.grid(alpha=0.3)
    ax.set_title("투과율 = exp(-흡수계수 × 거리), 색마다 따로", fontsize=12)
    ax = axs[1]
    rock = np.array([0.75, 0.55, 0.45])
    for k, dd in enumerate([0, 3, 8, 15, 25, 40]):
        T = np.exp(-np.array([sa[c] for c in "RGB"])*dd)
        ax.add_patch(Rectangle((k, 0), 0.9, 1, color=np.clip(rock*T, 0, 1)))
        ax.text(k+0.45, -0.2, f"{dd}m", ha="center", fontsize=10)
    ax.set_xlim(-0.1, 6); ax.set_ylim(-0.4, 1.2); ax.axis("off")
    ax.set_title("같은 붉은 바위가 멀어질수록 푸르게 (값은 예시)", fontsize=12)
    save(fig, "underwater_rgb.png")

# 14. 아티스트용: 색 + 거리 → 흡수계수
def fig_color_to_sigma():
    fig, ax = plt.subplots(figsize=(11, 3.4)); ax.axis("off"); ax.set_xlim(0, 11); ax.set_ylim(0, 3.4)
    c = np.array([0.25, 0.65, 0.75]); dd = 10
    sig = -np.log(c)/dd
    ax.add_patch(Rectangle((0.3, 0.8), 1.8, 1.8, color=c)); ax.text(1.2, 0.4, "아티스트가 고른 색", ha="center", fontsize=11)
    ax.text(3.3, 1.7, "+  거리 10m", fontsize=14, va="center")
    arrow(ax, (5.2, 1.7), (6.2, 1.7))
    ax.text(6.4, 2.55, "σa = -log(색) / 거리", fontsize=13)
    for k, (n, v) in enumerate(zip("RGB", sig)):
        ax.text(6.4, 1.85 - k*0.5, f"{n}: -log({c[k]:.2f}) / 10 = {v:.3f} /m", fontsize=11)
    ax.text(5.5, 0.05, "'10m 지나면 빛이 이 색이 된다'로 고르면 물리 값이 나옵니다. 발표가 인용한 [Burley 2015] 방식.", ha="center", fontsize=10, color=GRY)
    save(fig, "color_to_absorption.png")

for f in [fig_old_raymarch, fig_hairy_ball, fig_anchor, fig_bend, fig_wave_proj, fig_gerstner, fig_base_passes,
          fig_seams, fig_ssr_steps, fig_fallback, fig_variance, fig_lobe, fig_absorb, fig_color_to_sigma]:
    f()
print("ok")
