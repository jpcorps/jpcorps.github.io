"""
'러프니스는 대체 뭘까' 글(2026-12-09) 그림 4장. python make_figures.py 로 실행 (수 초).
원문(gpfault.net 'What is Roughness Really?')의 그림이 아니라 설명용으로 직접 만든 그림이다.
GGX(Trowbridge-Reitz) NDF: D(m) = a^2 / (pi * (1 + cos^2(t) * (a^2 - 1))^2)
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

names = {f.name for f in fm.fontManager.ttflist}
for cand in ("Malgun Gothic", "NanumSquareRound", "Noto Sans CJK KR", "Noto Sans CJK JP"):
    if cand in names:
        plt.rcParams["font.family"] = cand
        break
plt.rcParams.update({"font.size": 11, "axes.unicode_minus": False})
print("font:", plt.rcParams["font.family"])
BG, FG = "#1a1a2e", "white"
COLS = ["#7fb3ff", "#4f9d69", "#e0b04a", "#c0504d"]


def style(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values():
        s.set_color("#888")
    ax.tick_params(colors=FG)
    ax.xaxis.label.set_color(FG); ax.yaxis.label.set_color(FG); ax.title.set_color(FG)


def D(cos_t, a):
    a2 = a * a
    return a2 / (np.pi * (1 + cos_t ** 2 * (a2 - 1)) ** 2)


# ---------------------------------------------------------------- 1. 찌그러뜨린 공(타원체) 단면과 법선
def fig_ellipsoids():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), facecolor=BG)
    for ax, a in zip(axes, (0.15, 0.5, 1.0)):
        style(ax); ax.set_aspect("equal"); ax.axis("off")
        # 단면: x = a*cos(u) (가로 반지름 a 가 아니라, 높이:너비 = a:1 이 되도록 너비 1, 높이 a)
        u = np.linspace(0, np.pi, 200)
        x, y = np.cos(u), a * np.sin(u)
        ax.plot(x, y, color=FG, lw=2)
        ax.plot([-1.1, 1.1], [0, 0], color="#666", lw=1)
        for uu in np.linspace(0.12, np.pi - 0.12, 13):
            px, py = np.cos(uu), a * np.sin(uu)
            # 타원 (x/1)^2 + (y/a)^2 = 1 의 법선 ~ (x, y/a^2)
            nx, ny = px, py / (a * a)
            l = np.hypot(nx, ny); nx, ny = nx / l * 0.35, ny / l * 0.35
            ax.annotate("", (px + nx, py + ny), (px, py),
                        arrowprops=dict(arrowstyle="->", color="#e0b04a", lw=1.3))
        ax.set_xlim(-1.5, 1.5); ax.set_ylim(-0.2, 1.5)
        ax.set_title(f"α = {a}  (높이 : 너비 = {a} : 1)", fontsize=12)
    fig.suptitle("찌그러뜨린 반쪽 공의 법선(노란 화살표). 납작할수록 다들 위를 본다 (직접 그림)",
                 color=FG, fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig("ellipsoid-normals.png", dpi=110, facecolor=BG); plt.close(fig)


# ---------------------------------------------------------------- 2. 미세면이 얼마나 기울었나(각도 분포)
def fig_tilt():
    fig, ax = plt.subplots(figsize=(9, 5), facecolor=BG); style(ax)
    t = np.linspace(0, np.pi / 2, 600)
    for a, c in zip((0.1, 0.3, 0.6, 1.0), COLS):
        pdf = D(np.cos(t), a) * np.cos(t) * np.sin(t) * 2 * np.pi  # 기울기 각도 θ 의 확률밀도
        print(f"alpha {a}: integral = {np.trapezoid(pdf, t):.4f}")      # 1 이 나와야 함
        ax.plot(np.degrees(t), pdf / pdf.max(), color=c, lw=2.2, label=f"α = {a}")
    ax.set_xlabel("미세면이 기울어진 각도 (도)"); ax.set_ylabel("그 각도의 미세면이 얼마나 많나 (최댓값=1)")
    ax.set_xlim(0, 90)
    ax.set_title("GGX: α 가 커질수록 많이 기운 미세면이 늘어난다 (직접 그림)")
    leg = ax.legend(facecolor=BG, edgecolor="#888")
    for tx in leg.get_texts(): tx.set_color(FG)
    fig.tight_layout(); fig.savefig("ggx-tilt.png", dpi=110, facecolor=BG); plt.close(fig)


# ---------------------------------------------------------------- 3. 타원체에서 직접 뽑아 본 법선 vs GGX 식
def fig_verify(a=0.4, n=2_000_000, seed=1):
    rng = np.random.default_rng(seed)
    # 위에서 내려다본 원판(반지름 1)에 균일하게 점을 찍는다 = 바닥 면적 기준으로 고르게 고르기
    r = np.sqrt(rng.random(n)); ph = 2 * np.pi * rng.random(n)
    x, y = r * np.cos(ph), r * np.sin(ph)
    z = a * np.sqrt(np.clip(1 - x * x - y * y, 1e-12, None))   # 타원체 윗면 높이 (너비 1, 높이 a)
    nx, ny, nz = x, y, z / (a * a)                               # 법선 (정규화 전)
    cos_t = nz / np.sqrt(nx * nx + ny * ny + nz * nz)
    t = np.arccos(cos_t)
    bins = np.linspace(0, np.pi / 2, 61)
    hist, edges = np.histogram(t, bins=bins, density=True)
    mid = 0.5 * (edges[1:] + edges[:-1])
    tt = np.linspace(0, np.pi / 2, 600)
    pdf = D(np.cos(tt), a) * np.cos(tt) * np.sin(tt) * 2 * np.pi
    pdf_mid = D(np.cos(mid), a) * np.cos(mid) * np.sin(mid) * 2 * np.pi
    print("max rel diff (where pdf>0.05):",
          np.max(np.abs(hist - pdf_mid)[pdf_mid > 0.05] / pdf_mid[pdf_mid > 0.05]))
    fig, ax = plt.subplots(figsize=(9, 5), facecolor=BG); style(ax)
    ax.bar(np.degrees(mid), hist, width=np.degrees(edges[1] - edges[0]) * 0.9, color="#4a6fa5",
           label="타원체 위 점 200만 개에서 잰 법선 각도")
    ax.plot(np.degrees(tt), pdf, color="#e0b04a", lw=2.5, label="GGX 식으로 계산한 값")
    ax.set_xlabel("법선이 기울어진 각도 (도)"); ax.set_ylabel("확률밀도")
    ax.set_xlim(0, 90)
    ax.set_title(f"α = {a} 타원체 하나의 법선 분포 = GGX 식 (직접 계산)")
    leg = ax.legend(facecolor=BG, edgecolor="#888")
    for tx in leg.get_texts(): tx.set_color(FG)
    fig.tight_layout(); fig.savefig("ellipsoid-vs-ggx.png", dpi=110, facecolor=BG); plt.close(fig)


# ---------------------------------------------------------------- 4. 슬라이더: 제곱을 하냐 마냐
def fig_slider():
    s = np.linspace(0.0, 1.0, 400)

    def half_width(a):
        # 하이라이트 중심에서 D 가 절반으로 떨어지는 각도(도). 하이라이트 크기의 대략적인 잣대
        # D(θ)/D(0) = 1/2  ->  1 + cos^2 θ (a^2-1) = sqrt(2) * a^2
        a2 = np.maximum(a * a, 1e-8)
        c2 = (np.sqrt(2) * a2 - 1) / (a2 - 1 + 1e-12)
        out = np.degrees(np.arccos(np.sqrt(np.clip(c2, 0, 1))))
        # a^4 > 1/2 이면 90도까지 가도 절반으로 안 떨어진다 = 하이라이트라 부를 게 없다
        return np.where(a ** 4 > 0.5, np.nan, out)

    fig, ax = plt.subplots(figsize=(9, 5), facecolor=BG); style(ax)
    ax.plot(s, half_width(s ** 2), color="#4f9d69", lw=2.5, label="α = 슬라이더² (보통 엔진들)")
    ax.plot(s, half_width(s), color="#c0504d", lw=2.5, label="α = 슬라이더 (제곱 안 함)")
    ax.set_xlabel("머티리얼 창의 러프니스 슬라이더 값"); ax.set_ylabel("하이라이트 반폭 (도)")
    ax.set_xlim(0, 1); ax.set_ylim(0, 92)
    ax.axvline(0.5 ** 0.25, color="#c0504d", ls=":", lw=1)
    ax.axvline(0.5 ** 0.125, color="#4f9d69", ls=":", lw=1)
    ax.text(0.5, 75, "점선 오른쪽: 밝기가 어디서도 절반으로\n안 떨어짐 = 하이라이트가 사실상 없음",
            color=FG, fontsize=10, ha="center")
    ax.set_title("제곱을 안 하면 하이라이트가 슬라이더 앞쪽에서 다 퍼져 버린다 (직접 그림)")
    leg = ax.legend(facecolor=BG, edgecolor="#888", loc="lower right")
    for tx in leg.get_texts(): tx.set_color(FG)
    for v in (0.3, 0.5):
        print(f"slider {v}: squared {half_width(np.array(v*v)):.1f} deg, linear {half_width(np.array(v)):.1f} deg")
    fig.tight_layout(); fig.savefig("slider-squared.png", dpi=110, facecolor=BG); plt.close(fig)


fig_ellipsoids(); fig_tilt(); fig_verify(); fig_slider()
