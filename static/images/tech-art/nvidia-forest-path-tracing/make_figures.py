# 엔비디아 숲 패스 트레이싱 데모 소개글의 설명 그림 (직접 만든 장난감 모형)
# 실행: python3 make_figures.py  (numpy, matplotlib 필요)
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import Polygon, Rectangle
import os, json
plt.rcParams["font.family"] = ["WenQuanYi Zen Hei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.dirname(os.path.abspath(__file__))
R = {}

# ---------------- 공통: 화면 픽셀 크기 ----------------
FOV = np.radians(60.0); H = 1440
def px_size(d):  # 거리 d(m)에서 한 픽셀이 덮는 길이(m)
    return 2 * d * np.tan(FOV / 2) / H

# ---------------- 그림 1: 휘는 가지를 딱딱한 조각으로 ----------------
L = 3.0; TIP = 0.4          # 가지 길이 3m, 바람에 끝이 40cm 휨
s = np.linspace(0, 1, 2001)
def bent(s):  # 외팔보처럼 끝으로 갈수록 많이 휨
    x = L * s; y = TIP * (3 * s**2 - s**3) / 2
    return x, y
cx, cy = bent(s)
def chain_err(k):
    ks = np.linspace(0, 1, k + 1)
    jx, jy = bent(ks)
    px = np.interp(s, ks, jx); py = np.interp(s, ks, jy)
    return np.max(np.hypot(cx - px, cy - py)), jx, jy
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
a = ax[0]
a.plot(cx, cy, color="#2e7d32", lw=5, alpha=0.35, label="실제로 휘는 가지")
cols = {1: "#c62828", 2: "#ef6c00", 4: "#1565c0"}
errs = {}
for k in (1, 2, 4, 8):
    e, jx, jy = chain_err(k); errs[k] = e
    if k in cols:
        a.plot(jx, jy, "-o", color=cols[k], lw=1.8, ms=4, label=f"딱딱한 조각 {k}개 (최대 오차 {e*100:.1f}cm)")
a.plot([0, L], [0, 0], color="gray", ls=":", lw=1)
a.set_title("가지 하나를 딱딱한 조각 몇 개로 흉내 내기")
a.set_xlabel("가지 길이 방향 (m)"); a.set_ylabel("휜 양 (m)"); a.set_ylim(-0.05, 0.75)
a.legend(fontsize=9, loc="upper left")
R["chain_err_cm"] = {k: round(v * 100, 2) for k, v in errs.items()}
# 오른쪽: 거리마다 1픽셀 안에 들어오려면 조각이 몇 개 필요한가
d = np.geomspace(2, 5000, 400)
need = []
for di in d:
    p = px_size(di)
    if TIP < 0.5 * p: need.append(0); continue   # 흔들림 자체가 반 픽셀도 안 됨
    k = 1
    while chain_err(k)[0] > p and k < 64: k += 1
    need.append(k)
need = np.array(need)
b = ax[1]
b.step(d, np.maximum(need, 0.6), where="post", color="#1565c0", lw=2)
b.set_xscale("log"); b.set_yscale("log")
b.set_yticks([0.6, 1, 2, 4, 8, 16, 32]); b.set_yticklabels(["흔들 필요 없음", "1", "2", "4", "8", "16", "32"])
b.set_xticks([2, 10, 50, 200, 1000, 5000]); b.set_xticklabels(["2", "10", "50", "200", "1000", "5000"])
b.set_xlabel("카메라와의 거리 (m)"); b.set_ylabel("필요한 조각 수")
b.set_title("오차를 1픽셀 아래로 두려면 (1440p, 세로 시야 60도)")
cut = d[np.argmax(need == 0)]
b.axvline(cut, color="gray", ls="--"); b.text(cut * 0.93, 12, f"약 {round(cut, -2):.0f}m부터\n흔들림이 반 픽셀 미만", ha="right", fontsize=9)
b.grid(alpha=0.3, which="both")
R["anim_cutoff_m"] = round(float(cut), 0)
for di in (5, 20, 100, 500):
    R[f"need_at_{di}m"] = int(need[np.argmin(abs(d - di))])
fig.tight_layout(); fig.savefig(f"{OUT}/fig1_rigid_parts.png", dpi=130); plt.close(fig)

# ---------------- 그림 2: 6천만 그루가 레이 트레이싱 인스턴스 몇 개가 되나 ----------------
SIDE = 5000.0; N_PLANTS = 60e6; RHO = N_PLANTS / SIDE**2
BR = 34; SEG = 8                    # 나무 한 그루 = 가지 34개 x 조각 8개 = 272 조각 (원문: 6천만 그루면 약 160억)
GROUP = 128.0                        # 원본 코드처럼 128m 칸 단위로 먼 나무를 하나로 굽는다고 가정
def parts_at(di):
    # 제 장난감 규칙: 가지 끝 흔들림이 반 픽셀 미만이면 정지(묶어서 굽기),
    # 2픽셀 미만이면 가지 모양 차이는 안 보이니 나무 전체를 한 덩어리로 흔든다.
    p = px_size(di)
    if TIP < 0.5 * p: return 0
    if TIP < 2 * p: return 1
    k = 1
    while chain_err(k)[0] > p and k < SEG: k += 1
    return BR * k
# 카메라가 숲 한가운데 있을 때, 거리별 나무 수 (정사각형 안 넓이로 계산)
edges = np.concatenate([[0], np.geomspace(1, SIDE / np.sqrt(2), 600)])
def area_in_square(r):  # 반지름 r 원과 한 변 SIDE 정사각형(중심 같음)의 겹친 넓이, 수치 적분
    h = SIDE / 2
    t = np.linspace(0, np.pi / 4, 2000)
    rr = np.minimum(r, h / np.cos(t))
    return 8 * np.trapezoid(rr**2 / 2, t)
A = np.array([area_in_square(r) for r in edges])
plants = RHO * np.diff(A); mid = (edges[:-1] + edges[1:]) / 2
k_mid = np.array([parts_at(m) for m in mid])
inst_plant = plants * k_mid
static_plants = plants[k_mid == 0].sum()
static_area = static_plants / RHO
inst_static = static_area / GROUP**2
naive = N_PLANTS * BR * SEG
one_per_plant = N_PLANTS
lod = inst_plant.sum() + inst_static
R["naive_instances"] = naive; R["lod_instances"] = int(lod)
R["animated_plants"] = int(plants[k_mid > 0].sum()); R["static_plants"] = int(static_plants)
R["full_detail_plants"] = int(plants[k_mid == BR * SEG].sum())
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw={"width_ratios": [1.15, 1]})
a = ax[0]
a.loglog(mid, np.maximum(k_mid, 0.5), color="#1565c0", lw=2)
a.set_xlabel("카메라와의 거리 (m)"); a.set_ylabel("나무 한 그루의 인스턴스 수")
a.set_yticks([0.5, 1, 34, 272]); a.set_yticklabels(["0 (굽기)", "1", "34", "272"])
a.set_title("거리마다 나무 한 그루를 몇 조각으로 움직일까\n(0 = 흔들기를 멈추고 128m 칸끼리 하나로 굽기)")
a.grid(alpha=0.3, which="both")
b = ax[1]
labels = ["모든 나무를\n272조각으로", "한 그루에\n인스턴스 하나", "거리에 따라\n줄이고 굽기"]
vals = [naive, one_per_plant, lod]
bars = b.bar(labels, vals, color=["#c62828", "#9e9e9e", "#2e7d32"])
b.set_yscale("log"); b.set_ylim(1e5, 1e11)
for br, v in zip(bars, vals):
    t = f"{v/1e8:.0f}억" if v >= 1e8 else f"{v/1e4:.0f}만"
    b.text(br.get_x() + br.get_width() / 2, v * 1.4, t, ha="center", fontsize=11)
b.set_ylabel("레이 트레이싱 인스턴스 수")
b.set_title("6천만 그루, 25km² 장난감 숲 (카메라는 한가운데)")
fig.tight_layout(); fig.savefig(f"{OUT}/fig2_instances.png", dpi=130); plt.close(fig)

# ---------------- 그림 3: 오패시티 마이크로맵 ----------------
rng = np.random.default_rng(7)
leaves = []
stem = [(0.10, 0.08), (0.62, 0.70)]
for i in range(34):
    t = rng.uniform(0.08, 0.95)
    bx = stem[0][0] + t * (stem[1][0] - stem[0][0]); by = stem[0][1] + t * (stem[1][1] - stem[0][1])
    ang = np.arctan2(0.62, 0.52) + rng.choice([-1, 1]) * rng.uniform(0.6, 1.3)
    ln = rng.uniform(0.08, 0.15); wd = ln * 0.32
    u = np.linspace(0, 1, 9)
    side = wd * np.sin(np.pi * u)
    xs = np.concatenate([u * ln, (u * ln)[::-1]]); ys = np.concatenate([side, -side[::-1]]) / 2
    ca, sa = np.cos(ang), np.sin(ang)
    leaves.append(np.c_[bx + ca * xs - sa * ys, by + sa * xs + ca * ys])
LEAF_TRIS = len(leaves) * (2 * 9 - 2)
# 기준 마스크
G = 1200
gx, gy = np.meshgrid((np.arange(G) + .5) / G, (np.arange(G) + .5) / G)
pts = np.c_[gx.ravel(), gy.ravel()]
mask = np.zeros(G * G, bool)
for lf in leaves: mask |= Path(lf).contains_points(pts)
sx = np.linspace(0, 1, 400)
stem_d = np.abs((pts[:, 0] - 0.10) * 0.62 - (pts[:, 1] - 0.08) * 0.52) / np.hypot(0.52, 0.62)
tpar = ((pts[:, 0] - 0.10) * 0.52 + (pts[:, 1] - 0.08) * 0.62) / (0.52**2 + 0.62**2)
mask |= (stem_d < 0.006) & (tpar > 0) & (tpar < 1)
mask = mask.reshape(G, G)
TRI = np.array([[0.0, 0.0], [1.0, 0.0], [0.42, 1.0]])   # 잔가지를 덮는 대리 삼각형 하나
TRI = np.array([[0.02, 0.02], [0.98, 0.10], [0.50, 0.98]])
def micro_tris(level):
    n = 2 ** level; out = []
    def P(i, j):
        u, v = i / n, j / n; w = 1 - u - v
        return w * TRI[0] + u * TRI[1] + v * TRI[2]
    for j in range(n):
        for i in range(n - j):
            out.append([P(i, j), P(i + 1, j), P(i, j + 1)])
            if i + j + 1 < n: out.append([P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)])
    return np.array(out)
def classify(tris):
    res = []
    # 각 작은 삼각형 안 점 36개로 덮임 정도를 본다
    m = 8; bc = [(a_, b_) for a_ in range(m) for b_ in range(m - a_)]
    for t in tris:
        cov = []
        for a_, b_ in bc:
            u = (a_ + 1 / 3) / m; v = (b_ + 1 / 3) / m
            if u + v > 1: continue
            p = (1 - u - v) * t[0] + u * t[1] + v * t[2]
            ix = min(G - 1, int(p[0] * G)); iy = min(G - 1, int(p[1] * G))
            cov.append(mask[iy, ix])
        c = np.mean(cov)
        res.append(2 if c == 1 else (0 if c == 0 else 1))
    return np.array(res)
in_tri = Path(TRI).contains_points(pts).reshape(G, G)
fig, ax = plt.subplots(1, 4, figsize=(15, 4.4))
ax[0].imshow(np.where(mask, 0.15, 1.0), cmap="gray", vmin=0, vmax=1, origin="lower", extent=[0, 1, 0, 1])
for lf in leaves: ax[0].add_patch(Polygon(lf, closed=True, fill=False, lw=0.3, ec="#2e7d32"))
ax[0].set_title(f"원래 잎: 삼각형 {LEAF_TRIS}개")
stats = {}
for a_, lev in zip(ax[1:], (2, 4, 6)):
    tr = micro_tris(lev); c = classify(tr)
    colors = {0: "#ffffff", 1: "#ffb300", 2: "#2e7d32"}
    for t, ci in zip(tr, c):
        a_.add_patch(Polygon(t, closed=True, fc=colors[ci], ec="#bbbbbb" if lev < 6 else "none", lw=0.3))
    a_.add_patch(Polygon(TRI, closed=True, fill=False, ec="black", lw=1.2))
    unk = np.mean(c == 1) * 100; opq = np.mean(c == 2) * 100
    bits = len(tr) * 2
    stats[lev] = dict(micro=len(tr), unknown_pct=round(unk, 1), opaque_pct=round(opq, 1), bytes=bits // 8)
    a_.set_title(f"마이크로맵 {lev}단계: 작은 삼각형 {len(tr)}개\n애매한 칸 {unk:.0f}%, {bits//8}바이트")
for a_ in ax:
    a_.set_xlim(0, 1); a_.set_ylim(0, 1); a_.set_aspect("equal"); a_.set_xticks([]); a_.set_yticks([])
from matplotlib.patches import Patch
ax[3].legend(handles=[Patch(fc="#2e7d32", label="불투명 (그냥 맞음)"), Patch(fc="#ffb300", label="애매함 (셰이더가 텍스처 확인)"),
                      Patch(fc="#ffffff", ec="gray", label="투명 (그냥 통과)")], loc="lower right", fontsize=8.5)
fig.tight_layout(); fig.savefig(f"{OUT}/fig3_omm.png", dpi=130); plt.close(fig)
R["omm"] = stats; R["leaf_tris"] = LEAF_TRIS
R["leaf_bytes_fp32"] = LEAF_TRIS * 3 * 12  # 삼각형마다 꼭짓점 3개 x float3 (인덱스 공유 안 한 단순 계산)

# ---------------- 그림 4: 바뀐 칸만 다시 짓기 (PTLAS) ----------------
W = 2048.0; NC = 256; CELL = W / NC
cxs = (np.arange(NC) + .5) * CELL - W / 2
X, Y = np.meshgrid(cxs, cxs)
cam = np.array([-300.0, -200.0])
D = np.hypot(X - cam[0], Y - cam[1])
plants_cell = RHO * CELL**2
inst = np.zeros_like(D); anim = np.zeros_like(D, bool)
for i in range(NC):
    for j in range(NC):
        dd = max(D[i, j], 2.0)
        k = parts_at(dd)
        if k == 0: inst[i, j] = (CELL / GROUP)**2      # 굽은 묶음 (칸 일부)
        else:
            ang = np.degrees(np.arctan2(X[i, j] - cam[0], Y[i, j] - cam[1]))   # 카메라는 +y(북쪽)를 봄
            in_view = abs(ang) < 45 or dd < 30
            if in_view:
                inst[i, j] = plants_cell * k; anim[i, j] = True
            else:
                inst[i, j] = plants_cell * max(1, k // SEG)  # 화면 밖은 멈춰 두고, 거칠게 한두 덩어리만

# 원래 코드처럼: 부모가 1024를 넘고 자기는 1024 이하인 칸이 파티션 하나
TARGET = 1024
parts_list = []
def split(x0, y0, size):
    sub = inst[y0:y0 + size, x0:x0 + size]
    if sub.sum() <= TARGET or size == 1:
        parts_list.append((x0, y0, size, sub.sum(), anim[y0:y0 + size, x0:x0 + size].any()))
        return
    h = size // 2
    for dx in (0, h):
        for dy in (0, h): split(x0 + dx, y0 + dy, h)
split(0, 0, NC)
tot = inst.sum()
rebuilt = sum(p[3] for p in parts_list if p[4])
n_reb = sum(1 for p in parts_list if p[4])
R["ptlas"] = dict(total_instances=int(tot), partitions=len(parts_list), rebuilt_partitions=n_reb,
                  rebuilt_instances=int(rebuilt), rebuilt_pct=round(100 * rebuilt / tot, 1),
                  over_target_leaves=sum(1 for p in parts_list if p[3] > TARGET))
fig, ax = plt.subplots(1, 2, figsize=(12.5, 5.6))
a = ax[0]
im = a.imshow(np.log10(inst + 1e-3), origin="lower", extent=[-W/2, W/2, -W/2, W/2], cmap="viridis")
a.plot(*cam, marker="*", color="red", ms=14)
a.set_title("8m 칸마다 인스턴스 수 (log10)\n빨간 별 = 카메라, 위쪽(북쪽)을 90도 시야로 봄")
plt.colorbar(im, ax=a, fraction=0.046)
b = ax[1]
b.imshow(np.ones((2, 2)), extent=[-W/2, W/2, -W/2, W/2], cmap="gray", vmin=0, vmax=1, origin="lower")
for x0, y0, sz, cnt, an in parts_list:
    b.add_patch(Rectangle((x0 * CELL - W/2, y0 * CELL - W/2), sz * CELL, sz * CELL,
                          fc="#ef6c00" if an else "#90caf9", ec="black", lw=0.4, alpha=0.85))
b.plot(*cam, marker="*", color="red", ms=14)
b.set_xlim(-W/2, W/2); b.set_ylim(-W/2, W/2); b.set_aspect("equal")
b.set_title(f"파티션 {len(parts_list)}개: 주황 = 매 프레임 다시 짓기 ({n_reb}개)\n하늘색 = 지난 프레임 것 그대로 ({len(parts_list)-n_reb}개)")
for a_ in ax: a_.set_xlabel("m"); a_.set_ylabel("m")
fig.tight_layout(); fig.savefig(f"{OUT}/fig4_ptlas.png", dpi=130); plt.close(fig)

json.dump(R, open(f"{OUT}/result.json", "w"), ensure_ascii=False, indent=1, default=float)
print(json.dumps(R, ensure_ascii=False, indent=1, default=float))
