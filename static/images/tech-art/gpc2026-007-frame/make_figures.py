# GPC 2026 007 퍼스트 라이트 프레임 분석 글 설명 그림. python3 make_figures.py
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, FancyBboxPatch, Circle
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"] = False
OUT = __file__.rsplit("/", 1)[0] + "/"
C = ["#2f7fb5", "#3a9a5b", "#e39b2d", "#d1495b", "#8a63b5", "#5aa6a6", "#a0522d", "#777777"]
GRY = "#777"

def save(fig, name):
    fig.savefig(OUT + name, dpi=110, bbox_inches="tight", facecolor="white"); plt.close(fig)

def arrow(ax, a, b, c="k", lw=1.6, ms=14):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=ms, color=c, lw=lw))

# 1. 한 프레임의 패스 순서
def fig_passes():
    steps = [("그림자", "해·전역·로컬 라이트"), ("깊이·G버퍼", "표면 정보 6장"), ("HZB", "반해상도 깊이 피라미드"),
             ("GI", "SDF·복셀·프로브"), ("라이트 분류", "타일·클러스터"), ("조명", "재질별 셰이더"),
             ("SSR·SSGI", "화면 공간 반사·간접광"), ("안개·반투명", "볼류메트릭, OIT"), ("업스케일", "DLSS·FSR·PSSR"),
             ("후처리·UI", "블룸, 톤매핑")]
    fig, ax = plt.subplots(figsize=(13, 4.2))
    for i, (h, s) in enumerate(steps):
        r, c = divmod(i, 5)
        x = c*2.7; y = 1.9 - r*1.9
        ax.add_patch(FancyBboxPatch((x, y), 2.2, 1.3, boxstyle="round,pad=0.06", color=C[i % 8], alpha=0.18, ec=C[i % 8], lw=1.6))
        ax.text(x+1.1, y+0.88, f"{i+1}. {h}", ha="center", fontsize=12, weight="bold")
        ax.text(x+1.1, y+0.38, s, ha="center", fontsize=10)
        if c < 4: arrow(ax, (x+2.28, y+0.65), (x+2.62, y+0.65))
    arrow(ax, (4*2.7+1.1, 1.85), (1.1, 1.3+0.05), c=GRY)
    ax.set_xlim(-0.2, 13.4); ax.set_ylim(-0.2, 3.4); ax.axis("off")
    ax.set_title("007 퍼스트 라이트 한 프레임, 큰 줄기만 (슬라이드 순서를 줄여서 정리)", fontsize=13)
    save(fig, "pass_order.png")

# 2. 스레드 파이프라인
def fig_threads():
    fig, ax = plt.subplots(figsize=(12, 3.6))
    rows = [("메인 스레드\n(게임 시뮬레이션)", 0), ("렌더 스레드\n(GPU 명령 작성)", 1), ("GPU", 2)]
    for name, r in rows:
        ax.text(-0.2, 2.5 - r, name, ha="right", va="center", fontsize=11)
    for f in range(5):
        for name, r in rows:
            fr = f - r
            if fr < 0: continue
            ax.add_patch(Rectangle((f*2, 2.1 - r), 1.9, 0.8, color=C[fr % 4], alpha=0.75))
            ax.text(f*2+0.95, 2.5 - r, f"프레임 {fr+1}", ha="center", va="center", fontsize=10, color="white", weight="bold")
    ax.annotate("같은 시간에 세 프레임이\n각자 다른 단계에 있음", xy=(4*2+0.95, 0.5), xytext=(10.2, 0.4), fontsize=11, color=C[3],
                arrowprops=dict(arrowstyle="->", color=C[3]))
    ax.set_xlim(-2.6, 12.8); ax.set_ylim(0, 3); ax.axis("off")
    ax.set_xlabel("시간 →")
    ax.set_title("일을 컨베이어 벨트처럼 나눠서 동시에: 빨라지는 대신 입력이 화면에 늦게 반영됨", fontsize=12)
    save(fig, "thread_pipeline.png")

# 3. G버퍼 배치
def fig_gbuffer():
    rts = [("RT0", "R16G16", ["노멀 (8면체 압축 2채널)"]),
           ("RT1", "RGBA8 sRGB", ["베이스 컬러 R", "G", "B", "피부 SSS 번호 + 플래그"]),
           ("RT2", "RGBA8", ["메탈", "스페큘러", "투과 세기", "(재질별 재해석)"]),
           ("RT3", "RGBA8", ["거칠기", "√AO", "라이트 리그", "라이트 모델 ID 3비트"]),
           ("RT4", "R16G16F", ["모션 벡터 (화면 공간)"]),
           ("RT5", "RGBA8", ["머리카락 방향", "", "앞면 비트", "√그림자"]),
           ("깊이", "D32S8", ["깊이 + 스텐실"])]
    fig, ax = plt.subplots(figsize=(12, 5.2))
    for i, (n, fmt, ch) in enumerate(rts):
        y = 6 - i
        ax.text(-0.15, y+0.4, n, ha="right", va="center", fontsize=12, weight="bold")
        ax.text(8.15, y+0.4, fmt, ha="left", va="center", fontsize=10, color=GRY)
        w = 8/len(ch)
        for k, t in enumerate(ch):
            ax.add_patch(Rectangle((k*w, y), w-0.05, 0.8, color=C[i % 8], alpha=0.25 if t else 0.08, ec=C[i % 8]))
            ax.text(k*w + w/2, y+0.4, t, ha="center", va="center", fontsize=9.5)
    ax.set_xlim(-1.2, 10); ax.set_ylim(-0.2, 7); ax.axis("off")
    ax.set_title("G버퍼: 화면 픽셀마다 '표면 정보' 를 6장 + 깊이에 나눠 적어 둠", fontsize=13)
    save(fig, "gbuffer_layout.png")

# 4. 전역 그림자 맵 타일 갱신
def fig_shadow_tiles():
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.2))
    rng = np.random.default_rng(3)
    for ax, done, title in zip(axs, [1, 60, 256], ["1프레임째", "60프레임째 (약 1초)", "256프레임째 (약 4초)"]):
        g = np.zeros((16, 16))
        g.flat[:done] = 1
        g.flat[done-1] = 2
        ax.imshow(g, cmap=matplotlib.colors.ListedColormap(["#e8eef3", C[0], C[3]]), vmin=0, vmax=2)
        ax.set_xticks([]); ax.set_yticks([]); ax.set_title(title, fontsize=12)
    fig.suptitle("4096×4096 전역 그림자 맵을 256×256 조각(빨강)으로 나눠 한 프레임에 하나씩 다시 그림", fontsize=12)
    save(fig, "shadow_tiles.png")

# 5. GI: SDF 클립맵과 프로브
def fig_gi():
    fig, axs = plt.subplots(1, 2, figsize=(12, 5))
    ax = axs[0]
    for k in range(4):
        s = 1.0 * 2**k
        ax.add_patch(Rectangle((-s, -s), 2*s, 2*s, fill=False, ec=C[k], lw=2))
        ax.plot([], [], color=C[k], lw=2, label=f"{k+1}단: 128³ 칸, 한 변 {2*s:.0f} 단위")
    ax.plot(0, 0, "o", color="k", ms=8); ax.text(0, -0.9, "카메라", fontsize=10, ha="center")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize=9, frameon=False)
    ax.set_xlim(-8.6, 8.6); ax.set_ylim(-8.6, 8.6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("SDF 클립맵: 칸 수는 같고 범위만 두 배씩\n가까운 곳은 촘촘, 먼 곳은 듬성", fontsize=12)
    ax = axs[1]
    for k, (sp, lab) in enumerate([(0.6, "0.6m"), (1.2, "1.2m"), (2.4, "2.4m")]):
        xs = np.arange(0, 10.01, sp)
        y0 = 7.0 - k*3.2
        ax.plot(xs, np.full_like(xs, y0), "o", color=C[k], ms=6 - k)
        ax.text(10.4, y0, f"{k+1}단 간격 {lab}", va="center", fontsize=11, color=C[k])
    ax.add_patch(Rectangle((3.0, -0.6), 0.25, 8.4, color=C[6]))
    ax.text(3.4, -0.3, "벽: 방 번호가 다른 프로브는\n빛을 빌려오지 않음", fontsize=10, color=C[6])
    ax.set_xlim(-0.5, 14); ax.set_ylim(-1, 8.2); ax.axis("off")
    ax.set_title("간접광 프로브 3단 (각 64×64×16 개)", fontsize=12)
    save(fig, "gi_clipmap_probes.png")

# 6. 재질 분류 타일
def fig_classify():
    rng = np.random.default_rng(7)
    H, W = 9, 16
    m = np.zeros((H, W), int)
    m[2:8, 6:9] = 1           # 피부(얼굴)
    m[1:3, 6:9] = 2           # 머리카락
    m[6:9, 0:5] = 3           # 천
    m[0:4, 11:16] = 4         # 나뭇잎
    mixed = np.zeros_like(m, bool)
    for y in range(H):
        for x in range(W):
            nb = {m[yy, xx] for yy in range(max(0, y-1), min(H, y+2)) for xx in range(max(0, x-1), min(W, x+2))}
            mixed[y, x] = len(nb) > 1 and m[y, x] != 0
    names = ["기본", "피부", "머리카락", "천", "나뭇잎"]
    cols = ["#dfe7ee", C[3], C[6], C[4], C[1]]
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.4), gridspec_kw=dict(width_ratios=[1.5, 1]))
    ax = axs[0]
    for y in range(H):
        for x in range(W):
            ax.add_patch(Rectangle((x, H-1-y), 0.95, 0.95, color=cols[m[y, x]], alpha=0.85))
            if mixed[y, x]: ax.add_patch(Rectangle((x, H-1-y), 0.95, 0.95, fill=False, ec="k", lw=1.5, hatch="//"))
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("화면을 8×8 픽셀 타일로 나누고 무슨 재질이 있는지 표시\n(빗금 = 여러 재질이 섞인 타일)", fontsize=12)
    ax = axs[1]
    counts = [(m == k).sum() for k in range(5)]
    for k in range(5):
        ax.add_patch(Rectangle((0, 5-k), 0.5, 0.7, color=cols[k]))
        ax.text(0.7, 5.35-k, f"{names[k]} 목록 → {names[k]} 셰이더", va="center", fontsize=11)
    ax.add_patch(Rectangle((0, -0.2), 0.5, 0.7, fill=False, ec="k", hatch="//"))
    ax.text(0.7, 0.15, "섞인 타일 → 전부 다 하는 무거운 셰이더", va="center", fontsize=11)
    ax.set_xlim(0, 6); ax.set_ylim(-0.5, 6); ax.axis("off")
    ax.set_title("목록마다 맞춤 셰이더를 한 번에 실행", fontsize=12)
    save(fig, "material_classification.png")

# 7. 콘솔별 내부 해상도
def fig_resolutions():
    modes = [("PS5 퀄리티 30fps", 900, 1440, 2160, "FSR 3.1"), ("PS5 퍼포먼스 60fps", 720, 1080, 2160, "FSR 3.1"),
             ("PS5 Pro 60fps", 900, 1440, 2160, "PSSR 2"), ("Xbox Series X 퀄리티 30fps", 936, 1440, 2160, ""),
             ("Xbox Series X 퍼포먼스 60fps", 720, 1080, 2160, ""), ("Xbox Series S 퀄리티 30fps", 720, 1080, 1080, ""),
             ("Xbox Series S 퍼포먼스 60fps", 540, 1080, None, "")]
    fig, ax = plt.subplots(figsize=(11, 4.6))
    for i, (n, lo, hi, out, up) in enumerate(modes):
        y = len(modes) - 1 - i
        ax.barh(y, hi - lo, left=lo, color=C[0], alpha=0.7, height=0.55)
        if out: ax.plot(out, y, "D", color=C[3], ms=8)
        ax.text(lo - 15, y, f"{lo}p", ha="right", va="center", fontsize=9)
        ax.text(hi + 15, y, f"{hi}p" + (f"  ({up})" if up else ""), ha="left", va="center", fontsize=9)
    ax.set_yticks(range(len(modes))); ax.set_yticklabels([m[0] for m in modes][::-1], fontsize=10)
    ax.set_xlim(350, 2300); ax.set_xlabel("세로 해상도 (p)")
    ax.plot([], [], "s", color=C[0], alpha=0.7, label="실제로 그리는 해상도 (상황 따라 오르내림)")
    ax.plot([], [], "D", color=C[3], label="최종 출력 해상도")
    ax.legend(loc="lower right", fontsize=9)
    ax.set_title("4K 로 보이지만 실제로는 720p부터 1440p 사이에서 그린다", fontsize=13)
    save(fig, "console_resolutions.png")

for f in [fig_passes, fig_threads, fig_gbuffer, fig_shadow_tiles, fig_gi, fig_classify, fig_resolutions]: f()
