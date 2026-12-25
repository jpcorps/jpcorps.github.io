# 1시간 GPU 최적화 강좌 글 그림. numpy + matplotlib, 몇 초.
import os, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Polygon
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)
C = ["#4C78A8", "#F58518", "#54A24B", "#E45756", "#72B7B2", "#B279A2", "#FF9DA6", "#9D755D"]

def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=130, bbox_inches="tight", facecolor="white")
    plt.close(fig)

STAGES = ["정점 가져오기", "정점 셰이더", "자르기·컬링", "일감 나누기", "래스터화", "프래그먼트\n셰이더", "깊이 테스트\n(late)", "색 블렌딩"]

# ---------- 그림 1: 공장처럼 보는 파이프라인 ----------
def fig_pipeline():
    fig, ax = plt.subplots(figsize=(13, 4.6))
    ax.set_xlim(0, 13); ax.set_ylim(0, 4.6); ax.axis("off")
    xs = np.linspace(0.3, 11.4, 8)
    for i, (x, s) in enumerate(zip(xs, STAGES)):
        col = "#F58518" if i in (1, 5) else "#4C78A8"
        ax.add_patch(FancyBboxPatch((x, 2.3), 1.25, 1.2, boxstyle="round,pad=0.04", fc=col, ec="none", alpha=0.9))
        ax.text(x + 0.625, 2.9, s, ha="center", va="center", color="white", fontsize=10.5)
        if i < 7:
            x0, x1 = x + 1.3, xs[i + 1] - 0.05
            ax.add_patch(FancyArrowPatch((x0, 2.9), (x1, 2.9), arrowstyle="-|>", mutation_scale=14, color="#555"))
            # 버퍼 칸
            for k in range(3):
                ax.add_patch(Rectangle((x0 + 0.04 + k * 0.08, 3.12), 0.065, 0.16, fc="#bbb" if k < 2 else "white", ec="#777", lw=0.6))
    ax.text(xs[1] + 0.62, 3.75, "정점 위치 계산", ha="center", fontsize=9, color="#F58518")
    ax.text(xs[5] + 0.62, 3.75, "픽셀 색 계산", ha="center", fontsize=9, color="#F58518")
    ax.text(xs[4] + 0.62, 3.75, "early 깊이 테스트", ha="center", fontsize=9, color="#4C78A8")
    # 메모리 띠
    ax.add_patch(FancyBboxPatch((0.3, 0.35), 12.35, 0.75, boxstyle="round,pad=0.04", fc="#E8E8E8", ec="#999"))
    ax.text(6.47, 0.72, "VRAM  ↔  L2 캐시   (텍스처, 정점, 렌더 타깃이 다 여기 산다)", ha="center", va="center", fontsize=11)
    for i in (0, 5, 7):
        ax.add_patch(FancyArrowPatch((xs[i] + 0.62, 1.15), (xs[i] + 0.62, 2.25), arrowstyle="<|-|>", mutation_scale=12, color="#888"))
    ax.text(xs[0] + 0.75, 1.65, "정점 읽기", fontsize=9, color="#555")
    ax.text(xs[5] + 0.75, 1.65, "텍스처 읽기", fontsize=9, color="#555")
    ax.text(xs[7] + 0.75, 1.65, "색 쓰기", fontsize=9, color="#555")
    ax.text(0.3, 4.35, "화살표 위 작은 칸 = 단계 사이 버퍼. 입력이 있고 출력 칸이 비어 있어야 그 단계가 일한다.", fontsize=10.5, color="#333")
    save(fig, "pipeline_factory.png")

# ---------- 그림 2: 장난감 파이프라인 시뮬레이션 ----------
def simulate(rates, draws, switch_cost=0, buf=8, ticks=None):
    """rates: 단계별 한 틱 처리량(작업 단위). draws: 드로우콜마다 작업량 리스트.
    상태 전환이면 파이프라인이 다 빌 때까지 기다린 뒤 switch_cost 틱 쉼."""
    n = len(rates)
    q = [0.0] * (n + 1)  # q[i] = i 단계 입력 대기
    done = np.zeros(n); cap = 0
    queue = list(draws); src = 0.0; wait = 0; t = 0
    while True:
        if src <= 1e-9 and sum(q[:n]) <= 1e-9:
            if not queue: break
            if t > 0 and switch_cost:
                if wait < switch_cost:
                    wait += 1; t += 1; cap += 1; continue
            wait = 0; src = queue.pop(0)
        # 뒤 단계부터 처리
        for i in reversed(range(n)):
            inp = src if i == 0 else q[i]
            space = 1e9 if i == n - 1 else max(0.0, buf - q[i + 1])
            w = min(rates[i], inp, space)
            if i == 0: src -= w
            else: q[i] -= w
            if i < n - 1: q[i + 1] += w
            done[i] += w
        t += 1; cap += 1
    util = done / (np.array(rates) * cap)
    return util * 100, t

def fig_sim():
    base = [1.0] * 8
    A = base.copy(); A[5] = 0.30           # 느린 프래그먼트 셰이더
    B = base.copy(); B[7] = 0.45; B[5] = 0.8  # 블렌딩이 가장 느림
    uA, _ = simulate(A, [6000])
    uB, _ = simulate(B, [6000])
    uC, _ = simulate(base, [30] * 200, switch_cost=40)  # 작은 드로우 200개 + 상태 전환
    uD, tD = simulate(base, [6000], switch_cost=40)
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.6), sharey=True)
    labels = [s.replace("\n", " ") for s in STAGES]
    for ax, u, title, hi in [(axes[0], uA, "가: 프래그먼트 셰이더가 무거울 때", 5),
                              (axes[1], uB, "나: 색 블렌딩이 한계일 때", 7),
                              (axes[2], uC, "다: 작은 드로우콜 200개 + 매번 상태 전환", None)]:
        cols = ["#E45756" if i == hi else "#4C78A8" for i in range(8)]
        ax.barh(range(8), u, color=cols)
        for i, v in enumerate(u):
            ax.text(v + 1.5, i, f"{v:.0f}%", va="center", fontsize=9)
        ax.set_yticks(range(8)); ax.set_yticklabels(labels, fontsize=9.5)
        ax.invert_yaxis(); ax.set_xlim(0, 115); ax.set_title(title, fontsize=11)
        ax.set_xlabel("처리율(일한 시간 비율)")
    fig.suptitle("장난감 파이프라인 모형: 처리율이 가장 높은 단계가 병목, 다 낮으면 GPU 가 놀고 있다", fontsize=12)
    fig.tight_layout()
    save(fig, "throughput_sim.png")
    return uA, uB, uC, uD

# ---------- 그림 3: 2x2 쿼드와 작은 삼각형 ----------
def raster(tri, W):
    ys, xs = np.mgrid[0:W, 0:W] + 0.5
    (x0, y0), (x1, y1), (x2, y2) = tri
    def e(ax_, ay, bx, by):
        return (bx - ax_) * (ys - ay) - (by - ay) * (xs - ax_)
    w0, w1, w2 = e(x1, y1, x2, y2), e(x2, y2, x0, y0), e(x0, y0, x1, y1)
    return ((w0 >= 0) & (w1 >= 0) & (w2 >= 0)) | ((w0 <= 0) & (w1 <= 0) & (w2 <= 0))

def quad_eff(cov):
    W = cov.shape[0]
    q = cov.reshape(W // 2, 2, W // 2, 2).any(axis=(1, 3)).sum()
    return cov.sum(), 4 * q

def fig_quads():
    sizes = np.array([1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64])
    eff_c, eff_t = [], []
    for s in sizes:
        pc = pt = qc = qt = 0
        for _ in range(300):
            off = rng.uniform(0, 2, 2) + 4
            ang = rng.uniform(0, 2 * np.pi)
            R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
            W = int(np.ceil(s * 8 + 16)); W += W % 2
            cen = np.array([W / 2, W / 2]) + off - 4
            comp = np.array([[0, 0], [s, 0], [0, s]], float)           # 직각 이등변, 넓이 s^2/2
            thin = np.array([[0, 0], [s * 8, 0], [0, s / 8]], float)   # 같은 넓이, 8배 길쭉
            for tri, acc in ((comp, "c"), (thin, "t")):
                t2 = (tri - tri.mean(0)) @ R.T + cen
                cov = raster(t2, W)
                p, l = quad_eff(cov)
                if acc == "c": pc += p; qc += l
                else: pt += p; qt += l
        eff_c.append(pc / max(qc, 1) * 100); eff_t.append(pt / max(qt, 1) * 100)
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw={"width_ratios": [1, 1.4]})
    # 왼쪽: 그림 예시
    ax = axes[0]; W = 16
    tri = np.array([[3.3, 2.6], [9.2, 4.1], [4.6, 7.4]])
    cov = raster(tri, W)
    qm = cov.reshape(W // 2, 2, W // 2, 2).any(axis=(1, 3))
    for yy in range(W):
        for xx in range(W):
            inq = qm[yy // 2, xx // 2]
            fc = "#4C78A8" if cov[yy, xx] else ("#F58518" if inq else "white")
            ax.add_patch(Rectangle((xx, yy), 1, 1, fc=fc, ec="#ccc", lw=0.5, alpha=0.85 if fc != "white" else 1))
    for k in range(0, W + 1, 2):
        ax.plot([k, k], [0, W], color="#333", lw=1.1); ax.plot([0, W], [k, k], color="#333", lw=1.1)
    ax.add_patch(Polygon(tri, closed=True, fill=False, ec="#E45756", lw=2))
    ax.set_xlim(0, 11); ax.set_ylim(0, 9); ax.set_aspect("equal"); ax.axis("off")
    p, l = quad_eff(cov)
    ax.set_title(f"파랑: 삼각형 안 픽셀 {p}개, 주황: 같은 2x2 묶음이라 덤으로 도는 픽셀 {l - p}개", fontsize=10)
    ax = axes[1]
    ax.plot(sizes, eff_c, "o-", color="#4C78A8", label="보통 모양 삼각형")
    ax.plot(sizes, eff_t, "s-", color="#E45756", label="같은 넓이, 8배 길쭉한 삼각형")
    ax.set_xscale("log"); ax.set_xticks(sizes); ax.set_xticklabels([str(s) for s in sizes])
    ax.set_xlabel("삼각형 크기(짧은 변 길이, 픽셀)"); ax.set_ylabel("셰이더가 돈 픽셀 중 쓸모 있는 비율(%)")
    ax.set_ylim(0, 100); ax.grid(alpha=0.3); ax.legend()
    ax.set_title("작고 길쭉할수록 버리는 계산이 많다 (무작위 위치·각도 300번 평균)", fontsize=10.5)
    fig.tight_layout(); save(fig, "quad_efficiency.png")
    return dict(zip(sizes.tolist(), zip(np.round(eff_c, 1), np.round(eff_t, 1))))

# ---------- 그림 4: 화면 타일과 일감 나누기 ----------
def fig_tiles():
    W, T, NC = 256, 16, 4  # 16px 타일, 클러스터 4개
    tile_owner = lambda tx, ty: (tx + 2 * ty) % NC  # 타일을 돌아가며 맡김
    def load(cov):
        L = np.zeros(NC)
        ys, xs = np.nonzero(cov)
        for x, y in zip(xs, ys):
            L[tile_owner(x // T, y // T)] += 1
        return L
    compact = raster(np.array([[40, 40], [200, 60], [90, 210]], float), W)
    thin = raster(np.array([[6, 20], [250, 236], [16, 18]], float), W)
    stack = np.zeros((W, W), bool)
    small = raster(np.array([[100, 100], [114, 102], [104, 113]], float), W)
    stack_load = load(small) * 60   # 같은 자리에 60번
    loads = [load(compact), load(thin), stack_load]
    fig, axes = plt.subplots(2, 3, figsize=(13, 7.4), gridspec_kw={"height_ratios": [1.5, 1]})
    owner = np.fromfunction(lambda y, x: (x // T + 2 * (y // T)) % NC, (W, W), dtype=int)
    titles = ["보통 삼각형", "가늘고 긴 삼각형", "작은 삼각형 60장이 한자리에"]
    covs = [compact, thin, small]
    stats = []
    for k in range(3):
        ax = axes[0, k]
        img = np.ones((W, W, 3))
        cols = np.array([[0.30, 0.47, 0.66], [0.96, 0.52, 0.09], [0.33, 0.64, 0.29], [0.89, 0.34, 0.34]])
        img = 0.85 + 0.15 * cols[owner]
        img[covs[k]] = cols[owner[covs[k]]]
        ax.imshow(img, origin="lower", interpolation="nearest")
        for g in range(0, W + 1, T):
            ax.axhline(g - 0.5, color="white", lw=0.4); ax.axvline(g - 0.5, color="white", lw=0.4)
        ax.set_title(titles[k], fontsize=11); ax.axis("off")
        ax = axes[1, k]; L = loads[k]
        ax.bar(range(NC), L / L.sum() * 100, color=cols)
        ax.axhline(25, color="#333", ls="--", lw=1)
        ax.set_xticks(range(NC)); ax.set_xticklabels([f"클러스터 {i + 1}" for i in range(NC)], fontsize=9)
        ax.set_ylim(0, 100); ax.set_ylabel("일감 비율(%)")
        nt = len({(x // T, y // T) for y, x in zip(*np.nonzero(covs[k]))})
        ppt = covs[k].sum() / nt
        ax.set_title(f"가장 바쁜 곳 / 평균 = {L.max() / L.mean():.2f},  닿은 타일 {nt}개, 타일당 픽셀 {ppt:.0f}개", fontsize=9.5)
        stats.append((round(L.max() / L.mean(), 2), nt, round(ppt, 1)))
    fig.suptitle("화면을 타일로 나눠 클러스터에 맡기는 모형 (타일 16픽셀, 클러스터 4개, 점선 = 고르게 나뉜 경우)", fontsize=11.5)
    fig.tight_layout(); save(fig, "tile_distribution.png")
    return stats

# ---------- 그림 5: 셰이더 안의 여러 계산 줄 ----------
def fig_pipes():
    # 한 클록에 처리하는 양(상대값). SFU 는 FP 의 1/8 쯤으로 둔 단순화 모형.
    rate = {"실수(FP)": 1.0, "정수(INT)": 0.5, "특수 함수(SFU)": 1 / 8, "텍스처": 1 / 4}
    shaders = {
        "가: sin 으로 만든 해시 노이즈": {"실수(FP)": 40, "정수(INT)": 0, "특수 함수(SFU)": 12, "텍스처": 0},
        "나: 정수 해시로 바꿈": {"실수(FP)": 30, "정수(INT)": 24, "특수 함수(SFU)": 0, "텍스처": 0},
        "다: 노이즈 한 겹을 텍스처로 구움": {"실수(FP)": 22, "정수(INT)": 12, "특수 함수(SFU)": 0, "텍스처": 1},
    }
    fig, ax = plt.subplots(figsize=(12, 4.6))
    names = list(shaders); pipes = list(rate)
    res = {}
    for i, n in enumerate(names):
        cyc = {p: shaders[n][p] / rate[p] for p in pipes}
        total = max(cyc.values()); res[n] = total
        for j, p in enumerate(pipes):
            ax.barh(i * 5 + j, cyc[p], color=C[j], label=p if i == 0 else None)
        ax.text(total + 1, i * 5 + 1.5, f"이 셰이더 시간 ≈ {total:.0f}클록\n(가장 긴 줄이 정함)", va="center", fontsize=9.5)
    ax.set_yticks([i * 5 + 1.5 for i in range(3)]); ax.set_yticklabels(names, fontsize=10.5)
    ax.invert_yaxis(); ax.set_xlabel("각 계산 줄이 이 일을 끝내는 데 걸리는 클록(상대값)")
    ax.set_xlim(0, 135); ax.legend(loc="lower right", fontsize=9)
    ax.set_title("계산 줄들은 동시에 돈다: 한 줄에 몰리면 그 줄이 시간을 정한다 (단순화 모형)", fontsize=11)
    fig.tight_layout(); save(fig, "shader_pipes.png")
    return res

# ---------- 그림 6: 메모리 대역폭과 덧그리기 예산 ----------
def fig_bandwidth():
    def budget(gbs, w, h, fps, bpp, eff=0.7):
        return gbs * 1e9 * eff / (w * h * fps * bpp * 2)  # 블렌딩은 읽고 쓰기 = 2번
    pc = budget(360, 1920, 1080, 30, 4)
    q3 = budget(360 / 7, 1920, 1080 * 2, 60, 4)  # 연사 설명: 대역폭 7배 적고, 픽셀 2배 넘고, fps 더 높음
    rows = [("PC (RTX 3060)\n8비트 RGBA", pc), ("PC\n16비트 실수 RGBA", budget(360, 1920, 1080, 30, 8)),
            ("PC\n32비트 실수 RGBA", budget(360, 1920, 1080, 30, 16)), ("퀘스트 3 급 8비트 RGBA\n(대역폭 1/7, 픽셀 2배, 60fps 가정)", q3)]
    fig, ax = plt.subplots(figsize=(11, 4.4))
    vals = [r[1] for r in rows]
    bars = ax.bar(range(4), vals, color=["#4C78A8", "#72B7B2", "#E45756", "#F58518"])
    for i, v in enumerate(vals):
        ax.text(i, v + 8, f"약 {v:.0f}번", ha="center", fontsize=11)
    ax.set_xticks(range(4)); ax.set_xticklabels([r[0] for r in rows], fontsize=10)
    ax.set_ylabel("한 프레임에 화면 픽셀 하나를\n덧그릴 수 있는 횟수(메모리만 따진 이론값)")
    ax.set_ylim(0, 620)
    ax.set_title("메모리 대역폭 x 효율 70% / (픽셀 수 x fps x 픽셀 크기 x 읽기·쓰기 2)  -  PC 1080p 30fps 기준", fontsize=10.5)
    fig.tight_layout(); save(fig, "overdraw_budget.png")
    return [round(v, 1) for v in vals]

# ---------- 그림 7: 최적화 순서 ----------
def fig_routine():
    steps = ["대상 기기 중\n가장 약한 것", "늘 똑같은 장면\n(결정적 벤치마크)", "다른 프로그램 끄고\n클럭·온도 고정", "패스마다\n병목 찾기", "찾은 병목만\n손대기", "같은 벤치로\n다시 재기"]
    fig, ax = plt.subplots(figsize=(13, 2.6)); ax.axis("off")
    ax.set_xlim(0, 13); ax.set_ylim(0, 2.6)
    for i, s in enumerate(steps):
        x = 0.2 + i * 2.15
        ax.add_patch(FancyBboxPatch((x, 0.7), 1.75, 1.2, boxstyle="round,pad=0.05", fc=C[i % len(C)], ec="none", alpha=0.9))
        ax.text(x + 0.875, 1.3, s, ha="center", va="center", color="white", fontsize=10.5)
        if i < len(steps) - 1:
            ax.add_patch(FancyArrowPatch((x + 1.82, 1.3), (x + 2.13, 1.3), arrowstyle="-|>", mutation_scale=14, color="#555"))
    ax.add_patch(FancyArrowPatch((0.2 + 5 * 2.15 + 0.875, 0.62), (0.2 + 3 * 2.15 + 0.875, 0.62), connectionstyle="arc3,rad=-0.35", arrowstyle="-|>", mutation_scale=14, color="#E45756"))
    ax.text(0.2 + 4 * 2.15 + 0.875, 0.05, "병목이 옮겨 가면 다시", ha="center", fontsize=9.5, color="#E45756")
    save(fig, "routine.png")

if __name__ == "__main__":
    fig_pipeline()
    print("sim A/B/C/D", [np.round(u, 0).tolist() for u in fig_sim()])
    print("quads", fig_quads())
    print("tiles", fig_tiles())
    print("pipes", fig_pipes())
    print("bandwidth", fig_bandwidth())
    fig_routine()
