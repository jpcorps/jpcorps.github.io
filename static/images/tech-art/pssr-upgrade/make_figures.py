"""
'PSSR 업그레이드' 글(2026-12-07) 그림 4장. python make_figures.py 로 실행 (수 초).
원문(SIGGRAPH 2026 Advances, Daniel Craig 'Upgrading PSSR on PlayStation 5 Pro')의 그림이 아니라,
개념 설명용으로 직접 만든 장난감 그림이다. 실제 PSSR 의 값이 아니다.
슬라이드에 나온 값은 두 가지뿐이다: 3x3 커널(출력 9개) → 타원 가우시안(출력 3개), 업스케일 3배.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.patches import FancyBboxPatch, Rectangle

names = {f.name for f in fm.fontManager.ttflist}
for cand in ("Malgun Gothic", "NanumSquareRound", "Noto Sans CJK KR"):
    if cand in names:
        plt.rcParams["font.family"] = cand
        break
plt.rcParams.update({"font.size": 11, "axes.unicode_minus": False})
print("font:", plt.rcParams["font.family"])
BG, FG = "#1a1a2e", "white"
BLUE, RED, GREEN, GRAY = "#4a6fa5", "#c0504d", "#4f9d69", "#555577"


def box(ax, x, y, w, h, text, color, fs=10):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03", fc=color, ec="none"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=FG, fontsize=fs)


def arrow(ax, x0, y0, x1, y1):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="->", color=FG, lw=1.4))


# ------------------------------------------------------------ 1. 일을 나눠 맡긴 그림
def fig_pipeline():
    fig, ax = plt.subplots(figsize=(12, 5.2), facecolor=BG)
    ax.set_facecolor(BG); ax.set_xlim(0, 12); ax.set_ylim(0, 5.2); ax.axis("off")
    ax.text(6, 4.95, "같은 일을 누가 하느냐가 달라졌다 (개념도, 직접 그림)", ha="center",
            color=FG, fontsize=13)
    rows = [
        (3.9, "전통 TAA", [("이전 프레임\n끌어오기", GRAY), ("쓸 만한 과거인지\n판단하기", RED),
                          ("섞기", GRAY)]),
        (2.45, "출시 때 PSSR", [("이전 프레임\n끌어오기", GRAY),
                               ("신경망 하나가 판단 + 섞기 + 색 만들기\n전부 맡음", RED)]),
        (1.0, "업그레이드 PSSR", [("이전 프레임\n끌어오기", GRAY), ("신경망: 판단만\n(섞는 비율을 내놓음)", RED),
                                 ("섞기", GRAY)]),
    ]
    for y, label, items in rows:
        ax.text(0.15, y + 0.4, label, color=FG, fontsize=11, weight="bold", va="center")
        x = 2.4
        for i, (t, c) in enumerate(items):
            w = 2.1 if len(items) == 3 else (2.1 if i == 0 else 4.4)
            if len(items) == 3 and i == 2:
                w = 1.4
            box(ax, x, y, w, 0.8, t, c, 9.5)
            if i < len(items) - 1:
                arrow(ax, x + w + 0.02, y + 0.4, x + w + 0.3, y + 0.4)
            x += w + 0.32
    ax.text(6, 0.35, "회색: 정해진 계산으로 푸는 일    빨간색: 신경망이 하는 일", ha="center",
            color="#cccccc", fontsize=10)
    fig.savefig("fig1_pipeline.png", dpi=130, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


# ------------------------------------------------------------ 2. 먼 과거로 배움이 전해지는가
def fig_gradient():
    frames = np.arange(1, 31)
    through_net = 0.6 ** frames          # 매 프레임 신경망을 거칠 때마다 0.6배로 줄어든다고 가정
    via_blend = (1 - 0.1) ** frames      # 섞는 비율 0.1 일 때, 과거 쪽으로는 0.9배만 줄어든다
    fig, ax = plt.subplots(figsize=(8, 4.6), facecolor=BG)
    ax.set_facecolor(BG)
    ax.semilogy(frames, through_net, color=RED, lw=2.5, label="신경망을 줄줄이 통과 (프레임마다 ×0.6)")
    ax.semilogy(frames, via_blend, color=GREEN, lw=2.5, label="섞기 식을 따라 곧장 (프레임마다 ×0.9)")
    ax.axhline(1e-3, color="#888", lw=1, ls="--")
    ax.text(30, 1.4e-3, "거의 안 들림", color="#aaa", ha="right", fontsize=9)
    k_net = int(np.argmax(through_net < 1e-3)) + 1
    k_bl = None
    ax.scatter([k_net], [through_net[k_net - 1]], color="white", zorder=5)
    ax.text(k_net + 0.5, 3e-4, f"{k_net}프레임 만에 1000분의 1 아래", color="white", fontsize=9)
    ax.text(29.5, via_blend[-1] * 1.5, f"30프레임 뒤에도 {via_blend[-1]:.0%}", color="white", fontsize=9, ha="right")
    ax.set_xlabel("얼마나 먼 과거인가 (프레임 수)", color=FG)
    ax.set_ylabel("학습 신호의 크기 (처음을 1로)", color=FG)
    ax.set_title("장난감 계산: 먼 과거의 실수가 학습에 얼마나 전해지나", color=FG, fontsize=12)
    ax.tick_params(colors=FG)
    for s in ax.spines.values():
        s.set_color("#888")
    ax.set_ylim(1e-6, 2)
    ticks = [1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1]
    ax.set_yticks(ticks)
    ax.set_yticklabels(["0.000001", "0.00001", "0.0001", "0.001", "0.01", "0.1", "1"])
    ax.minorticks_off()
    ax.legend(facecolor=BG, edgecolor="#888", labelcolor=FG, loc="lower left", fontsize=9)
    fig.savefig("fig2_gradient.png", dpi=130, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    return k_net, k_bl


# ------------------------------------------------------------ 3. 3x3 커널이 닿는 범위
def fig_reach():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), facecolor=BG)
    for ax, s in zip(axes, (1, 2, 3)):
        ax.set_facecolor(BG)
        n = 7
        for i in range(n):
            for j in range(n):
                ax.add_patch(Rectangle((i, j), 1, 1, fc="#2c2c4a", ec="#666688", lw=0.8))
        c = n / 2
        reach = 3 / s                     # 출력 해상도의 3x3 이 입력 픽셀로는 몇 칸인가
        ax.add_patch(Rectangle((c - reach / 2, c - reach / 2), reach, reach, fc="none",
                               ec=RED, lw=3))
        ax.add_patch(Rectangle((c - 1.5, c - 1.5), 3, 3, fc="none", ec=GREEN, lw=3, ls="--"))
        ax.set_xlim(-0.2, n + 0.2); ax.set_ylim(-0.2, n + 0.2); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(f"업스케일 {s}배\n출력 3×3이 닿는 범위 = 입력 {reach:g}칸",
                     color=FG, fontsize=10)
    fig.text(0.5, 0.02, "격자 한 칸 = 입력 픽셀 한 개.  빨간 실선: 출력 해상도에서 3×3,  초록 점선: 입력 해상도에서 3×3 (늘 입력 3칸)",
             ha="center", color="#cccccc", fontsize=10)
    fig.savefig("fig3_kernel_reach.png", dpi=130, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


# ------------------------------------------------------------ 4. 둥근 필터 vs 납작한 필터
def fig_elliptical():
    # 대각선 경계를 가진 이미지. 왼쪽 위는 어둡고(0) 오른쪽 아래는 밝다(1).
    ys, xs = np.mgrid[-1:2, -1:2]                 # 3x3 샘플 위치
    img = (xs + ys > 0).astype(float)             # 0 / 1
    px, py = 0.0, 0.0                             # 구하려는 점: 경계 위 (살짝 밝은 쪽)
    # 이 점은 경계(x+y=0) 위에 있고, 경계 방향은 (1,-1)/sqrt2
    d2 = (xs - px) ** 2 + (ys - py) ** 2
    w_iso = np.exp(-d2 / (2 * 0.9 ** 2))
    t = np.array([1, -1]) / np.sqrt(2)            # 경계를 따르는 방향
    nrm = np.array([1, 1]) / np.sqrt(2)           # 경계를 가로지르는 방향
    a = (xs - px) * t[0] + (ys - py) * t[1]
    b = (xs - px) * nrm[0] + (ys - py) * nrm[1]
    w_an = np.exp(-(a ** 2) / (2 * 1.4 ** 2) - (b ** 2) / (2 * 0.35 ** 2))
    w_iso /= w_iso.sum(); w_an /= w_an.sum()
    img = (xs + ys >= 0).astype(float)            # 경계선 위 칸까지 밝은 쪽. 가운데 칸(구할 점)은 밝다 = 정답 1.0
    r_iso, r_an = (w_iso * img).sum(), (w_an * img).sum()
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), facecolor=BG)
    for ax in axes:
        ax.set_facecolor(BG); ax.set_aspect("equal"); ax.axis("off")
    ax = axes[0]
    ax.imshow(img, cmap="gray", vmin=0, vmax=1, extent=(-1.5, 1.5, 1.5, -1.5))
    ax.set_title("입력 3×3: 대각선 경계가 있다", color=FG, fontsize=10)
    for ax, w, title in ((axes[1], w_iso, f"둥근 필터\n섞은 결과 {r_iso:.2f}"),
                         (axes[2], w_an, f"경계를 따라 납작한 필터\n섞은 결과 {r_an:.2f}")):
        ax.imshow(w, cmap="magma", extent=(-1.5, 1.5, 1.5, -1.5))
        for i in range(3):
            for j in range(3):
                ax.text(j - 1, i - 1, f"{w[i, j]:.2f}", ha="center", va="center",
                        color="black" if w[i, j] > 0.15 and ax is axes[1] or w[i, j] > 0.3 else "white",
                        fontsize=10)
        ax.set_title(title, color=FG, fontsize=10)
    fig.text(0.5, 0.02, "칸 안의 숫자 = 그 칸을 섞을 때 얼마나 쓰는가 (합은 1).  정답은 가운데 칸의 값 1.00 (밝은 쪽)",
             ha="center", color="#cccccc", fontsize=10)
    fig.savefig("fig4_elliptical.png", dpi=130, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    return r_iso, r_an, w_iso, w_an


if __name__ == "__main__":
    fig_pipeline()
    print("gradient frames to 1e-3:", fig_gradient())
    fig_reach()
    r = fig_elliptical()
    print("elliptical:", r[0], r[1])
    print(np.round(r[2], 2)); print(np.round(r[3], 2))
