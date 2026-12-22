# GPC 2026 킵퍼 Essence(SDF 모프) 글 설명 그림. python3 make_figures.py
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, FancyBboxPatch, Circle
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"] = False
OUT = __file__.rsplit("/", 1)[0] + "/"
C = ["#2f7fb5", "#3a9a5b", "#e39b2d", "#d1495b", "#8a63b5", "#5aa6a6", "#a0522d", "#777777"]

def save(fig, name):
    fig.savefig(OUT + name, dpi=110, bbox_inches="tight", facecolor="white"); plt.close(fig)

def arrow(ax, a, b, c="k", lw=1.6, ms=14):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=ms, color=c, lw=lw))

N = 400
xs = np.linspace(-1.6, 1.6, N); X, Y = np.meshgrid(xs, xs)
def sd_circle(x, y, r, cx=0, cy=0): return np.hypot(x-cx, y-cy) - r
def sd_box(x, y, hx, hy, cx=0, cy=0):
    qx = np.abs(x-cx)-hx; qy = np.abs(y-cy)-hy
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0)
def sd_ring(x, y): return np.abs(np.hypot(x, y) - 0.8) - 0.25

def show(ax, d, title, col=C[0]):
    ax.contourf(X, Y, d, levels=[-10, 0], colors=[col], alpha=0.55)
    ax.contour(X, Y, d, levels=[0], colors=[col], linewidths=2)
    ax.set_title(title, fontsize=12); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.6, 1.6)

# 1. 위상이 다른 두 모양: 정점 옮기기 vs 거리장 섞기
def fig_topology():
    a = sd_box(X, Y, 0.9, 0.9); b = sd_ring(X, Y)
    fig, axs = plt.subplots(1, 5, figsize=(15, 3.4))
    for ax, t in zip(axs, [0, 0.25, 0.5, 0.75, 1]):
        show(ax, (1-t)*a + t*b, f"섞는 비율 {int(t*100)}%", col=C[0] if t < 0.5 else C[3])
    fig.suptitle("구멍 없는 상자 → 구멍 난 고리: 정점을 옮겨서는 못 하지만, 거리장을 섞으면 구멍이 저절로 생깁니다 (직접 계산)", fontsize=12)
    save(fig, "topology_blend.png")

# 2. 스피어 트레이싱
def fig_sphere_trace():
    d = np.minimum(sd_circle(X, Y, 0.45, 0.7, 0.25), sd_box(X, Y, 0.35, 0.5, -0.4, -0.7))
    fig, ax = plt.subplots(figsize=(7.5, 6))
    show(ax, d, "")
    o = np.array([-1.5, 0.05]); dirv = np.array([1, 0.05]); dirv /= np.linalg.norm(dirv)
    def sdf(p): return min(np.hypot(p[0]-0.7, p[1]-0.25)-0.45,
                           float(sd_box(np.array(p[0]), np.array(p[1]), 0.35, 0.5, -0.4, -0.7)))
    p = o.copy(); pts = [p.copy()]
    for i in range(12):
        r = sdf(p)
        ax.add_patch(Circle(p, r, fill=False, ls="--", color=C[2], lw=1.2))
        if r < 0.01: break
        p = p + dirv*r; pts.append(p.copy())
    pts = np.array(pts)
    ax.plot(pts[:, 0], pts[:, 1], "-o", color=C[3], ms=5)
    ax.text(o[0], o[1]+0.12, "눈(카메라)", fontsize=11)
    ax.text(pts[-1][0]-0.25, pts[-1][1]+0.2, "표면 도착", fontsize=11, color=C[3])
    ax.set_title(f"스피어 트레이싱: 매번 '가장 가까운 표면까지 거리' 만큼 성큼 걷기 ({len(pts)-1}걸음)", fontsize=12)
    save(fig, "sphere_tracing.png")

# 3. 캡처 큐브에서 색 가져오기
def fig_capture():
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.4), gridspec_kw=dict(width_ratios=[1, 1.15]))
    ax = axs[0]
    ax.add_patch(Rectangle((-1.3, -1.3), 2.6, 2.6, fill=False, lw=2, color="k"))
    ax.add_patch(Circle((0, 0), 0.75, color=C[1], alpha=0.35))
    p = np.array([0.75*np.cos(0.32), 0.75*np.sin(0.32)]); n = p/np.linalg.norm(p)
    ax.plot(*p, "ko")
    ax.plot([p[0], 1.3], [p[1], p[1]], color=C[3], lw=2); ax.plot([1.3], [p[1]], "s", color=C[3], ms=10)
    ax.plot([p[0], p[0]], [p[1], 1.3], color=C[4], lw=2); ax.plot([p[0]], [1.3], "s", color=C[4], ms=10)
    arrow(ax, p, p+n*0.45, c=C[0])
    ax.text(p[0]+0.42, p[1]+0.3, "노멀", color=C[0], fontsize=11)
    ax.text(1.4, p[1], "오른쪽 면 사진\n약 75% 반영", color=C[3], fontsize=11, va="center")
    ax.text(p[0], 1.4, "위쪽 면 사진, 약 25% 반영", color=C[4], fontsize=11, ha="center")
    ax.text(0, -1.55, "물체를 6방향에서 찍어 둔 '캡처 큐브'(2D로 줄여 그림)", ha="center", fontsize=11)
    ax.set_xlim(-1.7, 2.6); ax.set_ylim(-1.8, 1.75); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("표면 점을 바깥 면으로 투사하고, 노멀 방향만큼 섞기", fontsize=12)
    ax = axs[1]; ax.axis("off")
    rows = [("PackedA 큐브맵", ["베이스 R", "베이스 G", "베이스 B", "노멀 X"], C[0]),
            ("PackedB 큐브맵", ["메탈", "러프니스", "AO", "노멀 Y"], C[2])]
    for i, (name, ch, col) in enumerate(rows):
        y = 0.68 - i*0.38
        ax.text(0.0, y+0.06, name, fontsize=12, weight="bold", va="center")
        for j, c in enumerate(ch):
            ax.add_patch(Rectangle((0.32+j*0.17, y-0.02), 0.16, 0.16, color=col, alpha=0.25+0.15*j))
            ax.text(0.40+j*0.17, y+0.06, c, ha="center", va="center", fontsize=10)
    ax.text(0.0, 0.05, "노멀 Z 는 X, Y 로 셰이더에서 다시 계산 (√(1-x²-y²))\n이렇게 '모양'은 거리장, '겉모습'은 큐브맵 두 장이 맡습니다.", fontsize=11)
    ax.set_xlim(0, 1.05); ax.set_ylim(0, 1)
    ax.set_title("Essence 자산 하나에 들어 있는 겉모습 정보 (발표 슬라이드 기준)", fontsize=12)
    save(fig, "capture_cube.png")

# 4. 거리장 연산
def fig_ops():
    a = sd_box(X, Y, 0.6, 0.6, -0.3, -0.1); b = sd_circle(X, Y, 0.65, 0.35, 0.25)
    fig, axs = plt.subplots(1, 4, figsize=(15, 3.9))
    show(axs[0], np.minimum(a, b), "합치기 (min)", C[0])
    show(axs[1], np.maximum(a, b), "겹친 곳만 (max)", C[1])
    show(axs[2], np.maximum(a, -b), "파내기 max(A, -B)", C[2])
    cdist = sd_circle(X, Y, 0.85, 0.1, -0.1)
    show(axs[3], 0.5*np.maximum(a, -b) + 0.5*cdist, "크로스페이드: 파낸 모양 → 원, 50%", C[4])
    axs[3].contour(X, Y, np.maximum(a, -b), levels=[0], colors="k", linewidths=0.8, linestyles="--")
    axs[3].contour(X, Y, cdist, levels=[0], colors="k", linewidths=0.8, linestyles=":")
    for ax in axs[:3]:
        ax.contour(X, Y, a, levels=[0], colors="k", linewidths=0.8, linestyles="--")
        ax.contour(X, Y, b, levels=[0], colors="k", linewidths=0.8, linestyles=":")
    fig.suptitle("거리장 연산 네 가지. 결과도 다시 거리장(크로스페이드는 엄밀히는 아님)이라 계속 쌓을 수 있습니다 (직접 계산)", fontsize=12)
    save(fig, "sdf_ops.png")

# 5. 씬 그래프를 아래부터 한 줄로
def fig_graph():
    fig, ax = plt.subplots(figsize=(13, 5.2)); ax.axis("off")
    def node(x, y, t, col, w=1.5):
        ax.add_patch(FancyBboxPatch((x-w/2, y-0.28), w, 0.56, boxstyle="round,pad=0.05", color=col, alpha=0.22, ec=col, lw=1.6))
        ax.text(x, y, t, ha="center", va="center", fontsize=11)
    node(2.3, 3.4, "크로스페이드 α", C[4], 1.9)
    node(1.2, 2.2, "파내기", C[2]); node(3.4, 2.2, "토끼", C[1])
    node(0.4, 1.0, "상자", C[0]); node(2.0, 1.0, "공", C[0])
    for a, b in [((2.3, 3.1), (1.2, 2.5)), ((2.3, 3.1), (3.4, 2.5)), ((1.2, 1.9), (0.4, 1.3)), ((1.2, 1.9), (2.0, 1.3))]:
        ax.plot(*zip(a, b), color="#999")
    ax.text(1.9, 0.2, "아티스트가 언리얼 컴포넌트로 만드는 트리", ha="center", fontsize=11)
    arrow(ax, (4.6, 2.2), (5.6, 2.2), lw=2.2)
    ax.text(5.1, 2.45, "아래부터", ha="center", fontsize=10)
    mem = ["상자", "공", "토끼", "파내기 결과", "최종"]
    ax.text(6.0, 3.85, "① 기본 거리장을 먼저 전부 샘플 → 임시 메모리", fontsize=11)
    for i, m in enumerate(mem):
        ax.add_patch(Rectangle((6.0+i*1.25, 3.0), 1.2, 0.55, color=C[0] if i < 3 else C[2] if i == 3 else C[4], alpha=0.25))
        ax.text(6.6+i*1.25, 3.27, f"[{i}] {m}", ha="center", va="center", fontsize=9.5)
    ax.text(6.0, 2.3, "② 연산 목록을 순서대로 실행", fontsize=11)
    ops = ["파내기( [0], [1] ) → [3]", "크로스페이드( [3], [2], α ) → [4]"]
    for i, o in enumerate(ops):
        ax.add_patch(Rectangle((6.0, 1.55-i*0.7), 6.2, 0.55, color=C[2] if i == 0 else C[4], alpha=0.18))
        ax.text(6.15, 1.82-i*0.7, f"{i+1}. {o}", va="center", fontsize=11)
    ax.text(6.0, 0.2, "③ 마지막 칸이 '이 점에서 가장 가까운 표면까지 거리'", fontsize=11)
    ax.set_xlim(-0.6, 12.6); ax.set_ylim(0, 4.2)
    ax.set_title("트리를 '두 개 받아 하나 내는 연산'의 한 줄 목록으로 펴서 머티리얼 파라미터에 담고, 셰이더가 작은 가상 머신처럼 돌림", fontsize=12)
    save(fig, "scene_graph_vm.png")

# 6. 비유클리드 워프
def fig_warps():
    def shape(x, y): return np.minimum(sd_box(x, y, 0.75, 0.22, 0, 0.35), sd_circle(x, y, 0.32, 0.4, -0.5))
    fig, axs = plt.subplots(1, 4, figsize=(15, 3.9))
    show(axs[0], shape(X, Y), "원래 모양", C[7])
    r = np.hypot(X, Y); ang = 1.6*r
    tx = X*np.cos(ang) - Y*np.sin(ang); ty = X*np.sin(ang) + Y*np.cos(ang)
    show(axs[1], shape(tx, ty), "비틀기: 중심에서 멀수록 더 돌림", C[0])
    a = np.arctan2(Y, X); seg = 2*np.pi/6
    a2 = np.abs(np.mod(a + seg/2, seg) - seg/2)
    show(axs[2], shape(r*np.cos(a2), r*np.sin(a2)), "방사 대칭: 각도를 6조각으로 접기", C[3])
    px, py = X.copy(), Y.copy()
    for k in range(4):
        f = 3.0*2**k; amp = 0.09/2**k
        px, py = px + amp*np.sin(f*py + 1.3*k), py + amp*np.sin(f*px + 0.7*k)
    show(axs[3], shape(px, py), "잡음 워프: 여러 겹 흔들어 울퉁불퉁하게", C[4])
    fig.suptitle("샘플하기 전에 '공간'을 먼저 비틀면, 폴리곤으로는 어려운 모양이 나옵니다 (2D 로 직접 계산, 발표는 3D)", fontsize=12)
    save(fig, "warps.png")

# 7. 프록시 메시
def fig_proxy():
    d = np.minimum(sd_box(X, Y, 1.0, 0.18, 0, -1.0), np.minimum(sd_box(X, Y, 0.18, 0.8, -0.8, -0.2), sd_box(X, Y, 0.18, 0.8, 0.8, -0.2)))
    d = np.minimum(d, sd_box(X, Y, 0.98, 0.16, 0, 0.62))
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.4))
    inside = d < 0
    proxies = [("경계 상자 하나", sd_box(X, Y, 1.25, 1.25, 0, -0.2)),
               ("거칠게 감싼 저폴리 (OpenVDB)", d - 0.22),
               ("상태별 전용 저폴리", d - 0.08)]
    for ax, (t, pd) in zip(axs, proxies):
        cover = pd < 0
        miss = cover & ~inside
        ax.imshow(np.where(inside, 2, np.where(miss, 1, 0)), extent=(-1.6, 1.6, -1.6, 1.6), origin="lower",
                  cmap=matplotlib.colors.ListedColormap(["white", "#9cc3e6", "#3a9a5b"]), vmin=0, vmax=2)
        ax.contour(X, Y, pd, levels=[0], colors="k", linewidths=1.5)
        frac = miss.sum()/cover.sum()
        ax.set_title(f"{t}\n헛걸음 픽셀 {frac*100:.0f}%", fontsize=12)
        ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect("equal")
    fig.suptitle("파란 칸 = 광선이 아무것도 못 맞히고 헛돈 픽셀. 발표에선 저폴리 프록시로 13%, 상태별 프록시로 25% 빨라짐 (그림의 %는 설명용)", fontsize=12, y=1.06)
    save(fig, "proxy_mesh.png")

for f in [fig_topology, fig_sphere_trace, fig_capture, fig_ops, fig_graph, fig_warps, fig_proxy]: f()
print("ok")
