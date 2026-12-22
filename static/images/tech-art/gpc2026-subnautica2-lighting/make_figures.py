# GPC 2026 서브노티카 2 물속 조명 글 설명 그림. python3 make_figures.py
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, Circle, FancyBboxPatch, Ellipse
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"] = False
OUT = __file__.rsplit("/", 1)[0] + "/"
SEA = "#2f7fb5"; SEA2 = "#cfe6f5"; DEEP = "#1d4e75"; RED = "#d1495b"; GRN = "#3a9a5b"; GRY = "#777"; ORG = "#e39b2d"

def save(fig, name):
    fig.savefig(OUT + name, dpi=110, bbox_inches="tight", facecolor="white"); plt.close(fig)

def arrow(ax, a, b, c="k", lw=1.8, ms=15, ls="-"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=ms, color=c, lw=lw, linestyle=ls))

# 1. 빛이 지나는 두 구간
def fig_two_paths():
    fig, axs = plt.subplots(1, 2, figsize=(12, 5))
    for ax, both, title in [(axs[0], False, "보통 안개: 물체→눈 구간만 흐려짐"),
                            (axs[1], True, "서브노티카 2: 해→물체 구간도 흐려짐")]:
        y = np.linspace(0, 10, 100)
        for i in range(60):
            ax.add_patch(Rectangle((0, 8 - (i+1)*8/60), 12, 8/60, color=plt.cm.Blues(0.25 + 0.6*i/60), lw=0))
        ax.plot([0, 12], [8, 8], color=SEA, lw=2); ax.text(0.2, 8.2, "수면", fontsize=11, color=SEA)
        ax.add_patch(Circle((10.8, 10.2), 0.6, color=ORG)); ax.text(10.8, 9.2, "해", ha="center", fontsize=11)
        obj = np.array([5.0, 1.6]); ax.add_patch(Rectangle((obj[0]-0.8, 0.4), 1.6, 1.2, color="#a0522d"))
        ax.text(obj[0], -0.35, "바위", ha="center", fontsize=11)
        eye = np.array([1.2, 5.0]); ax.plot(*eye, "o", color="k", ms=10); ax.text(eye[0], eye[1]+0.5, "눈(잠수 중)", ha="center", fontsize=11)
        hit = np.array([8.2, 8.0])
        arrow(ax, (10.3, 9.8), hit, c=ORG, lw=2)
        arrow(ax, hit, obj + [0.5, 0.05], c=(RED if both else ORG), lw=2.4, ls=("-" if both else "--"))
        arrow(ax, obj + [-0.4, 0.05], eye + [0.3, -0.2], c=RED, lw=2.4)
        ax.text(7.6, 4.6, "1구간\n해→바위", color=(RED if both else GRY), fontsize=11, ha="left")
        ax.text(0.4, 0.7, "2구간\n바위→눈", color=RED, fontsize=11)
        if not both:
            ax.text(6, -1.5, "1구간은 물이 없는 것처럼 계산 → 깊은 곳 바위도 해에 환하게", ha="center", fontsize=11, color=GRY)
        else:
            ax.text(6, -1.5, "1구간도 깊이만큼 색이 빠짐 → 깊을수록 어두워지고 파래짐", ha="center", fontsize=11, color=RED)
        ax.set_xlim(0, 12); ax.set_ylim(-2.1, 11); ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=13)
    save(fig, "two_paths.png")

# 2. 색·거리로 정하는 투과율 곡선
def fig_tint_distance():
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6))
    tint = np.array([0.15, 0.55, 0.75]); D = 10.0
    sigma = -np.log(tint) / D
    d = np.linspace(0, 40, 300)
    ax = axs[0]
    for k, c, n in [(0, RED, "빨강"), (1, GRN, "초록"), (2, SEA, "파랑")]:
        ax.plot(d, np.exp(-sigma[k]*d), color=c, lw=2.4, label=n)
    ax.axvline(D, color=GRY, ls="--"); ax.text(D+0.5, 0.92, "아티스트가 정한 거리 10m", fontsize=10, color=GRY)
    for k, c in [(0, RED), (1, GRN), (2, SEA)]:
        ax.plot(D, tint[k], "o", color=c, ms=7)
    ax.set_xlabel("빛이 물속을 지난 거리 (m)"); ax.set_ylabel("남은 빛 (투과율)"); ax.set_ylim(0, 1.05)
    ax.legend(); ax.set_title("'10m 가면 이 색' 하나로 RGB 곡선이 정해짐", fontsize=13)
    ax = axs[1]
    for i, dist in enumerate([0, 5, 10, 20, 30, 40]):
        col = np.clip(np.exp(-sigma*dist) * np.array([0.85, 0.55, 0.4]) / 0.85, 0, 1)
        ax.add_patch(Rectangle((i, 0), 0.9, 1, color=col)); ax.text(i+0.45, -0.18, f"{dist}m", ha="center", fontsize=11)
    ax.text(3, 1.2, "같은 붉은 바위를 거리별로 본 색", ha="center", fontsize=12)
    ax.set_xlim(-0.2, 6); ax.set_ylim(-0.4, 1.4); ax.axis("off")
    ax.set_title("빨강이 가장 먼저 빠진다", fontsize=13)
    save(fig, "tint_distance.png")

# 3. 해의 높이와 빛이 지나는 길이
def fig_sun_angle():
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6))
    ax = axs[0]
    depth = 15.0
    ax.add_patch(Rectangle((-30, 0), 56, depth, color=SEA2)); ax.plot([-30, 26], [depth, depth], color=SEA, lw=2)
    obj = (22, 0.6); ax.add_patch(Rectangle((obj[0]-0.8, 0), 1.6, 1.2, color="#a0522d"))
    for el, c, lab in [(80, ORG, "한낮"), (35, RED, "저녁"), (15, DEEP, "해 질 녘")]:
        r = np.radians(el); top = (obj[0] - (depth-1.2)/np.tan(r), depth)
        ax.plot([top[0], obj[0]], [top[1], 1.2], color=c, lw=2.2)
        L = (depth-1.2)/np.sin(r)
        ax.text(top[0]-0.4, depth+0.6, f"{lab} {L:.0f}m", color=c, fontsize=11, ha="center")
    ax.text(-2, -2.2, "같은 깊이 15m 라도 해가 낮으면 물속 길이가 훨씬 길다", ha="center", fontsize=11)
    ax.set_xlim(-31, 27); ax.set_ylim(-3.5, 19); ax.axis("off"); ax.set_aspect("equal")
    ax.set_title("빛이 물속을 지나는 길이 = 깊이 ÷ sin(해의 높이)", fontsize=13, pad=14)
    fig.subplots_adjust(wspace=0.3)
    ax = axs[1]
    el = np.linspace(2, 90, 300); r = np.radians(el)
    sig = 0.06
    raw = np.exp(-sig*depth/np.sin(r))
    bias = np.exp(-sig*depth/np.sin(np.radians(np.maximum(el, 30))))
    ax.plot(el, raw, color=GRY, lw=2.2, label="그대로 계산")
    ax.plot(el, bias, color=RED, lw=2.4, label="해 높이에 바이어스")
    ax.fill_between(el, raw, bias, where=el < 30, color=RED, alpha=0.12)
    ax.text(5, 0.05, "그대로면 새카맣다", fontsize=11, color=GRY)
    ax.set_xlabel("해의 높이 (도)"); ax.set_ylabel("깊이 15m 에 닿는 햇빛"); ax.legend(loc="lower right")
    ax.set_title("해 뜰 때·질 때 너무 캄캄해지지 않게", fontsize=13)
    save(fig, "sun_angle.png")

# 4. 안개 볼륨 섞기: 더하기 vs 알파 블렌딩, 공기 주머니
def fig_fog_blend():
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.2))
    x = np.linspace(0, 10, 400)
    wA = np.clip((6 - x)/2, 0, 1); wB = np.clip((x - 4)/2, 0, 1)
    dA, dB = 0.3, 0.9
    ax = axs[0]
    ax.plot(x, wA*dA, color=SEA, lw=2, label="바이옴 A 안개"); ax.plot(x, wB*dB, color=GRN, lw=2, label="바이옴 B 안개")
    ax.plot(x, wA*dA + wB*dB, color=RED, lw=2.6, label="더한 결과")
    ax.set_title("더하기: 겹친 곳이 엉뚱하게 진해짐", fontsize=12); ax.legend(fontsize=9); ax.set_ylim(0, 1.3); ax.set_xticks([]); ax.set_ylabel("안개 짙기")
    ax = axs[1]
    a = wB; res = dA*(1-a) + dB*a
    ax.plot(x, np.full_like(x, dA), color=SEA, lw=2, ls=":", label="A (밑에 깔림)"); ax.plot(x, np.full_like(x, dB), color=GRN, lw=2, ls=":", label="B (위에 덮음, 알파)")
    ax.plot(x, res, color=RED, lw=2.6, label="알파로 섞은 결과")
    ax.set_title("알파 블렌딩: A 에서 B 로 자연스럽게", fontsize=12); ax.legend(fontsize=9); ax.set_ylim(0, 1.3); ax.set_xticks([])
    ax = axs[2]
    ax.add_patch(Rectangle((0, 0), 10, 6, color=SEA2)); ax.text(0.3, 5.4, "물 (안개 볼륨)", fontsize=11, color=DEEP)
    ax.add_patch(FancyBboxPatch((2.6, 1.2), 4.8, 2.6, boxstyle="round,pad=0.3", color="white", ec=DEEP, lw=1.6))
    ax.text(5, 2.5, "기지 안 공기\n= 물을 지우는\n공기 볼륨", ha="center", va="center", fontsize=11)
    ax.text(5, -0.6, "공기 볼륨은 가장 나중에 칠해 물을 덮어씀", ha="center", fontsize=10, color=GRY)
    ax.set_xlim(0, 10); ax.set_ylim(-1, 6.2); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("공기 주머니는 거리장(SDF)으로", fontsize=12)
    save(fig, "fog_blend.png")

# 5. 로그 공간 평균
def fig_log_mean():
    vals = np.array([0.9, 0.85, 0.002, 0.001, 0.0015, 0.0008, 0.002, 0.001])
    w = np.ones_like(vals)
    lin = (vals*w).sum()/w.sum(); logm = np.exp((np.log(vals)*w).sum()/w.sum())
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.4))
    ax = axs[0]
    ax.bar(range(len(vals)), vals, color=[SEA if v > 0.1 else DEEP for v in vals])
    ax.axhline(lin, color=RED, lw=2.2, label=f"그냥 평균 = {lin:.2f}")
    ax.axhline(logm, color=GRN, lw=2.2, label=f"로그 공간 평균 = {logm:.3f}")
    ax.set_xticks(range(len(vals))); ax.set_xticklabels(["가까운\n샘플"]*2 + ["먼 샘플"]*6, fontsize=9)
    ax.set_ylabel("투과율"); ax.legend(); ax.set_title("주변 샘플 8개를 섞을 때 (보통 눈금)", fontsize=13)
    ax = axs[1]
    ax.bar(range(len(vals)), vals, color=[SEA if v > 0.1 else DEEP for v in vals]); ax.set_yscale("log")
    ax.axhline(lin, color=RED, lw=2.2); ax.axhline(logm, color=GRN, lw=2.2)
    ax.text(7.4, lin*1.2, "그냥 평균: 두 샘플에 끌려감", color=RED, ha="right", fontsize=10)
    ax.text(7.4, logm*1.25, "로그 평균: 대부분 쪽에 머묾", color=GRN, ha="right", fontsize=10)
    ax.set_yticks([1, 0.1, 0.01, 0.001]); ax.set_yticklabels(["1", "0.1", "0.01", "0.001"]); ax.minorticks_off(); ax.set_xticks([]); ax.set_title("같은 걸 로그 눈금으로", fontsize=13)
    fig.suptitle("부자 한 명과 직장인 열 명의 평균 월급 문제. 값은 설명용 예시입니다", fontsize=12)
    save(fig, "log_mean.png")

# 6. 처리 순서
def fig_pipeline():
    steps = [("복셀화", "안개 볼륨을\n3D 텍스처에 굽기"), ("반해상도 샘플", "블루 노이즈로 흔들고\n수면 경계는 위·아래로 밀기"),
             ("공간 디노이즈", "깊이로 샘플 거르기\n+ 국소 중앙값"), ("업스케일", "양방향(bilateral)\n샘플링"),
             ("시간 디노이즈", "TAA 식 이동 평균\n+ 두 번째 업스케일")]
    fig, ax = plt.subplots(figsize=(13, 3.4))
    for i, (h, s) in enumerate(steps):
        x = i*2.8
        ax.add_patch(FancyBboxPatch((x, 0), 2.4, 1.6, boxstyle="round,pad=0.08", color=SEA2, ec=SEA, lw=1.6))
        ax.text(x+1.2, 1.25, h, ha="center", fontsize=12, weight="bold"); ax.text(x+1.2, 0.55, s, ha="center", va="center", fontsize=9.5)
        if i < len(steps)-1: arrow(ax, (x+2.5, 0.8), (x+2.75, 0.8))
    ax.text(6.9, -0.55, "목표: Xbox Series X 에서 4K 60fps (PC 중간 옵션쯤). 조명 쪽 추가 비용은 약 0.1ms", ha="center", fontsize=11, color=GRY)
    ax.set_xlim(-0.2, 14); ax.set_ylim(-0.9, 1.9); ax.axis("off")
    save(fig, "pipeline.png")

for f in [fig_two_paths, fig_tint_distance, fig_sun_angle, fig_fog_blend, fig_log_mean, fig_pipeline]: f()
