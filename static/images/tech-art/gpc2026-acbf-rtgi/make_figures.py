# GPC 2026 어쌔신 크리드 블랙 플래그 리싱크드 RTGI 글 설명 그림. python3 make_figures.py
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, FancyBboxPatch, Polygon
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"] = False
OUT = __file__.rsplit("/", 1)[0] + "/"
C = ["#2f7fb5", "#3a9a5b", "#e39b2d", "#d1495b", "#8a63b5", "#5aa6a6", "#a0522d", "#777777"]
def save(fig, name):
    fig.savefig(OUT + name, dpi=110, bbox_inches="tight", facecolor="white"); plt.close(fig)
def arrow(ax, a, b, c="k", lw=1.6, ms=14):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=ms, color=c, lw=lw))
def box(ax, x, y, w, h, t, col, fs=11, alpha=0.2, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04", color=col, alpha=alpha, ec=col, lw=1.6))
    ax.text(x+w/2, y+h/2, t, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")

# 1. 모드별 GI 비교
def fig_modes():
    cols = ["퍼포먼스", "밸런스", "피델리티"]
    rows = ["PS5 / Xbox Series X", "PS5 Pro"]
    sh = [["구운 GI", "확산 RTGI", "확산 RTGI"], ["확산 RTGI", "확산+반사", "확산+반사"]]
    bf = [["확산 RTGI", "확산+반사", "확산+반사"], ["확산+반사", "확산+반사", "확산+반사"]]
    colmap = {"구운 GI": "#bbbbbb", "확산 RTGI": C[0], "확산+반사": C[1]}
    fig, axs = plt.subplots(1, 2, figsize=(13, 3.6))
    for ax, data, title in zip(axs, [sh, bf], ["어쌔신 크리드 섀도우스 (2025)", "블랙 플래그 리싱크드 (1년 뒤)"]):
        for r, row in enumerate(data):
            for c, v in enumerate(row):
                ax.add_patch(Rectangle((c, 1-r), 0.95, 0.9, color=colmap[v], alpha=0.35 if v != "구운 GI" else 0.6))
                ax.text(c+0.475, 1.45-r, v, ha="center", va="center", fontsize=12)
        for c, n in enumerate(cols): ax.text(c+0.475, 2.05, n, ha="center", fontsize=11)
        for r, n in enumerate(rows): ax.text(-0.08, 1.45-r, n, ha="right", va="center", fontsize=11)
        ax.set_xlim(-1.9, 3); ax.set_ylim(-0.1, 2.35); ax.axis("off"); ax.set_title(title, fontsize=13)
    fig.suptitle("모드별 전역 조명. 섀도우스 Series S 는 구운 GI, 블랙 플래그는 모든 기기·모든 모드에 확산 RTGI (발표 내용을 제가 정리)", fontsize=11.5, y=1.02)
    save(fig, "modes.png")

# 2. RTGI 파이프라인
def fig_pipeline():
    fig, ax = plt.subplots(figsize=(14, 5.2)); ax.axis("off")
    box(ax, 0, 3.3, 2.3, 1.1, "광선 쏘기\n픽셀당 1개, 낮은 해상도", C[7])
    box(ax, 3.0, 4.0, 2.4, 0.8, "화면 공간 추적\n(깊이 버퍼 위 행진)", C[0], fs=10)
    box(ax, 3.0, 2.8, 2.4, 0.8, "월드 공간 추적\n(BVH, 인라인 RT)", C[4], fs=10)
    arrow(ax, (2.35, 3.85), (2.95, 4.4)); arrow(ax, (2.35, 3.85), (2.95, 3.2))
    box(ax, 6.1, 4.3, 2.9, 0.7, "화면 안: G버퍼 재질", C[0], fs=10)
    box(ax, 6.1, 3.45, 2.9, 0.7, "반사: 지난 프레임 조명 재사용 ★", C[3], fs=10)
    box(ax, 6.1, 2.6, 2.9, 0.7, "화면 밖: 구워 둔 간단 재질", C[4], fs=10)
    box(ax, 6.1, 1.75, 2.9, 0.7, "빗나감: 프로브 / 큐브맵", C[7], fs=10)
    for y in [4.65, 3.8, 2.95, 2.1]: arrow(ax, (5.45, 3.6), (6.05, y), c="#999", lw=1.2)
    box(ax, 9.7, 3.0, 2.0, 1.4, "맞은 곳 조명\n날씨(젖음)·해·로컬\n프로브 간접광·안개", C[2], fs=10)
    for y in [4.65, 3.8, 2.95, 2.1]: arrow(ax, (9.05, y), (9.65, 3.7), c="#999", lw=1.2)
    box(ax, 12.3, 3.9, 1.9, 0.8, "노이즈 제거\n(MSD, SH)", C[5], fs=10)
    box(ax, 12.3, 2.7, 1.9, 0.9, "업스케일\n양방향 / 시간 ★", C[1], fs=10)
    arrow(ax, (11.75, 3.7), (12.25, 4.3)); arrow(ax, (13.25, 3.85), (13.25, 3.65))
    ax.text(0, 0.9, "확산 GI: 1/4 또는 1/16 ★ 해상도, 코사인 가중 반구 방향, 광선 길이 = 그 자리 프로브 간격의 2배", fontsize=11)
    ax.text(0, 0.4, "반사 GI: 1/2 또는 1/4 ★ 해상도, GGX 방향, 거친 곳·기여 작은 방향은 추적 안 하고 확산 결과 재사용", fontsize=11)
    ax.text(0, -0.1, "★ = 블랙 플래그에서 새로 넣은 것", fontsize=11, color=C[3])
    ax.set_xlim(-0.2, 14.4); ax.set_ylim(-0.3, 5.2)
    ax.set_title("블랙 플래그 RTGI 한 바퀴 (발표 슬라이드를 보고 제가 다시 그림)", fontsize=13)
    save(fig, "pipeline.png")

# 3. 해상도 옵션 + 확산 비용
def fig_res():
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.6), gridspec_kw=dict(width_ratios=[1, 1, 1.5]))
    for ax, step, t in [(axs[0], 2, "1/4 해상도\n(가로세로 절반, 4픽셀에 광선 1개)"), (axs[1], 4, "1/16 해상도 ★\n(가로세로 1/4, 16픽셀에 광선 1개)")]:
        for i in range(9):
            ax.plot([i, i], [0, 8], color="#ccc", lw=0.8); ax.plot([0, 8], [i, i], color="#ccc", lw=0.8)
        for x in range(0, 8, step):
            for y in range(0, 8, step):
                ax.add_patch(Rectangle((x, y), step, step, fill=False, ec=C[0], lw=1.6))
                ax.plot(x+step/2, y+step/2, "o", color=C[3], ms=7)
        ax.set_xlim(-0.2, 8.2); ax.set_ylim(-0.2, 8.2); ax.set_aspect("equal"); ax.axis("off"); ax.set_title(t, fontsize=12)
    ax = axs[2]
    lab = ["1080p\n(퍼포먼스)", "1440p\n(피델리티)"]
    q = [2.6, 5.0]; s = [1.3, 2.5]; x = np.arange(2)
    ax.bar(x-0.18, q, 0.34, color=C[0], label="1/4 해상도")
    ax.bar(x+0.18, s, 0.34, color=C[3], label="1/16 해상도")
    for xi, a, b in zip(x, q, s):
        ax.text(xi-0.18, a+0.08, f"{a}ms", ha="center"); ax.text(xi+0.18, b+0.08, f"{b}ms", ha="center")
    ax.set_xticks(x); ax.set_xticklabels(lab); ax.set_ylabel("PS5 확산 GI 비용 (ms)"); ax.set_ylim(0, 5.8)
    ax.legend(); ax.set_title("광선을 1/4 로 줄이니 비용이 딱 절반 (슬라이드 수치)", fontsize=12)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "res_options.png")

# 4. 시간 업스케일
def fig_temporal():
    fig, ax = plt.subplots(figsize=(13, 4.4)); ax.axis("off")
    box(ax, 0, 2.6, 3.2, 1.2, "이번 프레임\n1/16 해상도 SH 간접광", C[0])
    box(ax, 0, 0.6, 3.2, 1.2, "지난 프레임 기록 (원래 해상도)\nSH·깊이·누적 횟수", C[4])
    box(ax, 4.2, 2.6, 3.2, 1.2, "3×3 가우시안\n(깊이·노멀로 가중)", C[0], fs=10)
    box(ax, 4.2, 0.6, 3.2, 1.2, "3×3 박스\n(깊이로 가중)", C[4], fs=10)
    arrow(ax, (3.25, 3.2), (4.15, 3.2)); arrow(ax, (3.25, 1.2), (4.15, 1.2))
    box(ax, 8.4, 1.5, 2.3, 1.4, "믿을 만한 쪽을\n더 섞기\n(신뢰도 규칙)", C[2], fs=10)
    arrow(ax, (7.45, 3.2), (8.35, 2.5)); arrow(ax, (7.45, 1.2), (8.35, 1.9))
    box(ax, 11.4, 1.5, 1.8, 1.4, "원래 해상도\n간접광", C[1], bold=True)
    arrow(ax, (10.75, 2.2), (11.35, 2.2))
    arrow(ax, (12.3, 1.45), (1.6, 0.55), c=C[7], lw=1.2)
    ax.text(7.0, 0.05, "다음 프레임의 기록이 됨", fontsize=10, color=C[7], ha="center")
    ax.set_xlim(-0.2, 13.4); ax.set_ylim(-0.2, 4.2)
    ax.set_title("1/16 해상도 확산 GI 를 위한 새 시간 업스케일: 목표는 '흔들리지 않는 조명' (발표 내용을 제가 다시 그림)", fontsize=12)
    save(fig, "temporal_upscale.png")

# 5. 화면 공간 행진에서 밧줄 건너뛰기
def fig_ss_skip():
    fig, ax = plt.subplots(figsize=(13, 5))
    xs = np.linspace(0, 10, 200)
    depth = np.where(xs < 7.5, 1.0 + 0.1*np.sin(xs*1.3), 3.6)
    ax.fill_between(xs, 0, depth, color="#ddd")
    ax.plot(xs, depth, color="#888")
    ax.add_patch(Rectangle((4.2, 2.6), 0.18, 3.0, color=C[6]))
    ax.text(4.5, 5.0, "밧줄(가는 물체)\n깊이 버퍼엔 '벽'처럼 보임", fontsize=10, color=C[6])
    ax.add_patch(Polygon([[7.7, 3.6], [9.6, 3.6], [9.6, 6.0], [8.2, 6.4]], color=C[0], alpha=0.35))
    ax.text(8.6, 4.8, "반사돼야\n할 돛", ha="center", fontsize=10)
    p0 = np.array([0.5, 1.1]); d = np.array([1.0, 0.33]); d /= np.linalg.norm(d)
    pts = [p0 + d*t for t in np.arange(0, 9.6, 0.8)]
    pts = np.array(pts)
    ax.plot(pts[:, 0], pts[:, 1], "o-", color=C[3], ms=4)
    ax.annotate("예전: 여기서 '맞았다'고 멈춤\n→ 반사에 밧줄 자국", xy=(4.2, 2.45), xytext=(0.6, 4.6), fontsize=10,
                arrowprops=dict(arrowstyle="->", color=C[3]), color=C[3])
    ax.annotate("새로: 앞뒤 깊이 차이가 20m 넘으면\n가짜 벽으로 보고 건너뜀", xy=(4.4, 2.5), xytext=(4.9, 0.3), fontsize=10,
                arrowprops=dict(arrowstyle="->", color=C[1]), color=C[1])
    ax.annotate("건너뛴 뒤 맞은 곳은\n월드 공간 광선으로 한 번 더 확인", xy=(pts[-2][0], pts[-2][1]), xytext=(6.2, 6.3), fontsize=10,
                arrowprops=dict(arrowstyle="->", color=C[4]), color=C[4])
    ax.set_xlim(0, 10.2); ax.set_ylim(0, 7.2); ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlabel("화면 가로 방향 →"); ax.set_ylabel("깊이 (멀수록 위)")
    ax.set_title("화면 공간 반사의 밧줄 문제: 깊이 버퍼는 앞에 있는 것 하나만 기억하니까요 (제가 직접 그려 봤습니다)", fontsize=12)
    save(fig, "ss_rope_skip.png")

# 6. 지형 BVH
def fig_terrain():
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.6))
    ax = axs[0]
    ax.add_patch(Rectangle((-256, -256), 512, 512, fill=False, ec=C[0], lw=2))
    for v in np.arange(-256, 257, 64):
        ax.plot([v, v], [-256, 256], color=C[0], lw=0.6, alpha=0.6); ax.plot([-256, 256], [v, v], color=C[0], lw=0.6, alpha=0.6)
    ax.add_patch(Rectangle((-1024, -1024), 2048, 2048, fill=False, ls="--", ec="#aaa"))
    ax.text(0, 600, "256m 너머는 BVH 에 지형 없음\n→ 동적 큐브맵으로 때움 (PS5 에서 최대 0.5ms)", ha="center", fontsize=10.5)
    ax.set_title("섀도우스: 고정 LOD 지형, 256m 까지", fontsize=12)
    ax = axs[1]
    def quad(x, y, s, depth):
        d = max(abs(x+s/2), abs(y+s/2)) - s
        if depth < 5 and d < s*0.6 and s > 64:
            h = s/2
            for dx in (0, h):
                for dy in (0, h): quad(x+dx, y+dy, h, depth+1)
        else:
            ax.add_patch(Rectangle((x, y), s, s, fill=False, ec=C[1], lw=0.8))
    for x0 in (-1024, 0):
        for y0 in (-1024, 0): quad(x0, y0, 1024, 0)
    ax.plot(0, 0, "*", color=C[3], ms=14); ax.text(30, 30, "플레이어", fontsize=10, color=C[3])
    ax.set_title("블랙 플래그: 쿼드트리 LOD 지형, 1024m 까지 → 큐브맵 제거", fontsize=12)
    for a in axs:
        a.set_xlim(-1100, 1100); a.set_ylim(-1100, 1100); a.set_aspect("equal"); a.set_xticks([]); a.set_yticks([])
    fig.suptitle("멀리 있는 산과 바위도 반사에 비치게: 가까운 곳은 촘촘히, 먼 곳은 큼직하게 (제가 직접 그려 봤습니다)", fontsize=12)
    save(fig, "terrain_bvh.png")

# 7. 갈라짐과 스레드 압축 + 반사 비용
def fig_compaction():
    fig, axs = plt.subplots(1, 2, figsize=(15, 5), gridspec_kw=dict(width_ratios=[1.25, 1]))
    ax = axs[0]; ax.axis("off")
    rng = np.random.default_rng(3)
    kinds = rng.choice(4, 32, p=[0.35, 0.3, 0.2, 0.15])
    kc = [C[0], C[4], C[2], C[7]]; kn = ["화면 공간", "월드 공간", "빠른 조명", "빗나감"]
    ax.text(0, 4.3, "전: 셰이더 하나가 모든 경로를 처리 → 한 묶음(웨이브) 안에서 '내 차례 아닌' 스레드는 놀고 있음", fontsize=10.5)
    for i, k in enumerate(kinds):
        ax.add_patch(Rectangle((i*0.4, 3.4), 0.36, 0.6, color=kc[k], alpha=0.9 if k == 0 else 0.18))
    ax.text(13.0, 3.7, "← 화면 공간 경로를 도는 순간", fontsize=9.5)
    ax.text(0, 2.5, "후: 픽셀을 종류별 목록으로 나눠 셰이더를 따로 실행 (간접 디스패치)", fontsize=10.5)
    order = np.argsort(kinds, kind="stable")
    for i, k in enumerate(kinds[order]):
        ax.add_patch(Rectangle((i*0.4, 1.6), 0.36, 0.6, color=kc[k], alpha=0.9))
    for j, n in enumerate(kn):
        ax.add_patch(Rectangle((j*3.3, 0.6), 0.4, 0.4, color=kc[j])); ax.text(j*3.3+0.55, 0.8, n, va="center", fontsize=10)
    ax.text(0, 0.0, "결과: 추적 비용 최대 25% 감소(기기마다 다름), 조명 비용 절반", fontsize=11, color=C[3])
    ax.set_xlim(-0.2, 17); ax.set_ylim(-0.3, 4.6)
    ax = axs[1]
    lab = ["1080p\n1/4 해상도", "1080p\n1/2 해상도", "1440p\n1/4 해상도", "1440p\n1/2 해상도"]
    lo = [2.7, 4.6, 4.1, 7.7]; hi = [3.8, 6.4, 6.0, 11.1]
    x = np.arange(4)
    ax.bar(x, hi, 0.55, color=C[3], alpha=0.35, label="장면에 따라 오르내리는 범위")
    ax.bar(x, lo, 0.55, color=C[3])
    for xi, a, b in zip(x, lo, hi): ax.text(xi, b+0.2, f"{a}~{b}ms", ha="center", fontsize=10)
     
    ax.set_xticks(x); ax.set_xticklabels(lab); ax.set_ylabel("PS5 반사 GI 비용 (ms)"); ax.set_ylim(0, 13)
    ax.legend(loc="upper left"); ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("그래도 반사 GI 는 비싸서 60fps 모드엔 못 넣음 (슬라이드 수치)", fontsize=12)
    save(fig, "compaction_specular.png")

for f in [fig_modes, fig_pipeline, fig_res, fig_temporal, fig_ss_skip, fig_terrain, fig_compaction]: f()
print("ok")
