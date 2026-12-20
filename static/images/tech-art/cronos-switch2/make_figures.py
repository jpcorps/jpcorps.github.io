# Cronos 스위치 2 이식 글의 설명 그림 (직접 계산한 장난감 모형)
# 실행: python3 make_figures.py  (numpy, matplotlib, 글꼴 WenQuanYi Zen Hei)
import os, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, Wedge

plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.dirname(os.path.abspath(__file__))
RES = {}

# ---------- 2D 가시성 도구 ----------
def seg_intersect(p, q, a, b):
    """선분 pq 와 ab 가 만나는가"""
    def cross(o, u, v):
        return (u[0]-o[0])*(v[1]-o[1]) - (u[1]-o[1])*(v[0]-o[0])
    d1, d2 = cross(a, b, p), cross(a, b, q)
    d3, d4 = cross(p, q, a), cross(p, q, b)
    return (d1*d2 < 0) and (d3*d4 < 0)

def in_frustum(pt, cam, fwd_deg, fov_deg, far):
    v = np.array(pt) - cam
    d = np.hypot(*v)
    if d < 1e-6 or d > far:
        return False
    ang = np.degrees(np.arctan2(v[1], v[0])) - fwd_deg
    ang = (ang + 180) % 360 - 180
    return abs(ang) <= fov_deg/2

def box_points(x0, y0, x1, y1, n=8):
    t = np.linspace(0, 1, n)
    pts = []
    for s in t:
        pts += [(x0+(x1-x0)*s, y0), (x0+(x1-x0)*s, y1), (x0, y0+(y1-y0)*s), (x1, y0+(y1-y0)*s)]
    return pts

def box_visible(box, cam, occluders, fwd, fov, far):
    """상자 테두리 위의 점 하나라도 시야 안에 있고 가리개에 안 막히면 보인다(보수적 판정)"""
    for pt in box_points(*box):
        if not in_frustum(pt, cam, fwd, fov, far):
            continue
        if not any(seg_intersect(cam, np.array(pt), np.array(a), np.array(b)) for a, b in occluders):
            return True
    return False

def occluder_edges(x0, y0, x1, y1):
    return [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]

# ---------- 그림 1: 묶음(ISM) 경계 vs 낱개 경계 ----------
cam = np.array([0.0, 0.0]); FWD, FOV, FAR = 90.0, 90.0, 130.0
occ_box = (-14, 18, 14, 30)           # 앞을 막는 큰 건물
occ = occluder_edges(*occ_box)
houses = []
for gx in np.arange(-75, 76, 10):
    for gy in np.arange(40, 121, 10):
        houses.append((gx-2, gy-2, gx+2, gy+2))
houses = [h for h in houses if not (occ_box[0] <= (h[0]+h[2])/2 <= occ_box[2] and occ_box[1] <= (h[1]+h[3])/2 <= occ_box[3])]
CL = 40.0                             # 묶음 부피 한 변
clusters = {}
for i, h in enumerate(houses):
    cx, cy = (h[0]+h[2])/2, (h[1]+h[3])/2
    key = (int(np.floor((cx+80)/CL)), int(np.floor((cy-35)/CL)))
    clusters.setdefault(key, []).append(i)
cl_boxes = {}
for k, idx in clusters.items():
    hs = np.array([houses[i] for i in idx])
    cl_boxes[k] = (hs[:, 0].min(), hs[:, 1].min(), hs[:, 2].max(), hs[:, 3].max())

vis_inst = [box_visible(h, cam, occ, FWD, FOV, FAR) for h in houses]
inst_in_fr = [any(in_frustum(p, cam, FWD, FOV, FAR) for p in box_points(*h)) for h in houses]
vis_cl = {k: box_visible(b, cam, occ, FWD, FOV, FAR) for k, b in cl_boxes.items()}
cl_in_fr = {k: any(in_frustum(p, cam, FWD, FOV, FAR) for p in box_points(*b)) for k, b in cl_boxes.items()}

drawn_cluster = sum(len(clusters[k]) for k in clusters if vis_cl[k])
drawn_inst = sum(vis_inst)
RES["ism"] = dict(houses=len(houses), clusters=len(clusters),
                  queries_cluster=sum(cl_in_fr.values()), drawn_cluster=drawn_cluster,
                  queries_instance=sum(inst_in_fr), drawn_instance=drawn_inst)

fig, axes = plt.subplots(1, 2, figsize=(12, 6.2))
for ax, mode in zip(axes, ["cluster", "inst"]):
    # 시야
    ax.add_patch(Wedge(tuple(cam), FAR, FWD - FOV/2, FWD + FOV/2, color="#fff3c4", zorder=0))
    ax.add_patch(Rectangle(occ_box[:2], occ_box[2]-occ_box[0], occ_box[3]-occ_box[1], color="#555", zorder=3))
    ax.text((occ_box[0]+occ_box[2])/2, (occ_box[1]+occ_box[3])/2, "큰 건물", color="w", ha="center", va="center", fontsize=11, zorder=4)
    for i, h in enumerate(houses):
        if mode == "cluster":
            k = [k for k, v in clusters.items() if i in v][0]
            col = "#e4572e" if vis_cl[k] else "#c8c8c8"
        else:
            col = "#e4572e" if vis_inst[i] else "#c8c8c8"
        ax.add_patch(Rectangle(h[:2], 4, 4, color=col, zorder=2))
    if mode == "cluster":
        for k, b in cl_boxes.items():
            ax.add_patch(Rectangle(b[:2], b[2]-b[0], b[3]-b[1], fill=False, ec="#1f5aa6", lw=1.6, ls="--", zorder=5))
        ax.set_title(f"묶음 경계 {len(clusters)}개로 검사 → 그리는 집 {drawn_cluster}채", fontsize=13)
    else:
        ax.set_title(f"집마다 따로 검사({sum(inst_in_fr)}번) → 그리는 집 {drawn_inst}채", fontsize=13)
    ax.plot(*cam, "k^", ms=12, zorder=6); ax.text(cam[0]+3, cam[1]-4, "카메라", fontsize=11)
    ax.set_xlim(-85, 85); ax.set_ylim(-10, 128); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
fig.suptitle("빨강 = GPU 로 보내는 집, 회색 = 가림 컬링으로 빠진 집 (위에서 본 장난감 모형)", fontsize=13)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "ism_bounds.png"), dpi=110); plt.close(fig)

# ---------- 그림 2: 벽 너머 조명 ----------
camL = np.array([4.0, 5.0]); fwdL, fovL, farL = 0.0, 80.0, 40.0
wall = (10, 0, 10.6, 10)              # 방 A 와 방 B 사이 벽 (문 없음)
roomA = (0, 0, 10, 10); roomB = (10.6, 0, 20.6, 10)
light = np.array([13.0, 6.0]); radius = 6.0
occL = occluder_edges(*wall)
# 빛의 영향 구(원)를 시야 검사만 하면?
circ_pts = [tuple(light + radius*np.array([np.cos(t), np.sin(t)])) for t in np.linspace(0, 2*np.pi, 64, endpoint=False)]
sphere_in_view = any(in_frustum(p, camL, fwdL, fovL, farL) for p in circ_pts)
sphere_occl_test = any(in_frustum(p, camL, fwdL, fovL, farL) and not any(seg_intersect(camL, np.array(p), np.array(a), np.array(b)) for a, b in occL) for p in circ_pts)
roombox_vis = box_visible(roomB, camL, occL, fwdL, fovL, farL)
RES["light"] = dict(sphere_in_frustum=bool(sphere_in_view), sphere_survives_occlusion=bool(sphere_occl_test), room_box_visible=bool(roombox_vis))

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, mode in zip(axes, ["sphere", "room"]):
    a0, a1 = np.radians(fwdL - fovL/2), np.radians(fwdL + fovL/2)
    ax.add_patch(Polygon([camL, camL + 7.8*np.array([np.cos(a0), np.sin(a0)]), camL + 7.8*np.array([np.cos(a1), np.sin(a1)])],
                         closed=True, color="#fff3c4", zorder=0))
    ax.add_patch(Rectangle(roomA[:2], 10, 10, fill=False, ec="k", lw=1)); ax.text(1, 9, "방 A (플레이어)", fontsize=11)
    ax.add_patch(Rectangle(roomB[:2], 10, 10, fill=False, ec="k", lw=1)); ax.text(14, 9, "방 B", fontsize=11)
    ax.add_patch(Rectangle(wall[:2], 0.6, 10, color="#555", zorder=3))
    ax.plot(*camL, "k^", ms=12, zorder=6)
    ax.plot(*light, "o", color="#f2a900", ms=14, zorder=6)
    if mode == "sphere":
        ax.add_patch(Circle(light, radius, fill=True, color="#f2a900", alpha=0.18, zorder=1))
        ax.add_patch(Circle(light, radius, fill=False, ec="#f2a900", lw=2, zorder=1))
        ax.set_title("빛이 닿는 구가 벽을 넘어 시야에 걸친다\n→ 엔진은 '보인다'고 보고 화면 픽셀 단계까지 끌고 감", fontsize=12)
    else:
        ax.add_patch(Rectangle(roomB[:2], 10, 10, color="#1f5aa6", alpha=0.18, zorder=1))
        ax.add_patch(Rectangle(roomB[:2], 10, 10, fill=False, ec="#1f5aa6", lw=2, ls="--", zorder=1))
        ax.set_title("미리 구워 둔 '방 상자'로 가림 검사\n→ 상자가 벽에 완전히 가려 이 조명은 일찍 빠짐", fontsize=12)
    ax.set_xlim(-1, 21.6); ax.set_ylim(-1, 11.5); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
fig.tight_layout(); fig.savefig(os.path.join(OUT, "light_room_box.png"), dpi=110); plt.close(fig)

# ---------- 그림 3: 월드 파티션, 경계가 크면 늘 로드 ----------
levels = [("작은 칸", 32), ("중간 칸", 64), ("큰 칸", 128)]
def pick_level(size):
    for name, c in levels:
        if size <= c:
            return name
    return "항상 로드"
cases = [("레버 액터\n(1m)", 1), ("레버 + 반지름 20m\n근접 트리거 구", 40), ("레버 + 반지름 80m\n근접 트리거 구", 160)]
RES["wp"] = {lab.replace("\n", " "): pick_level(s) for lab, s in cases}
fig, ax = plt.subplots(figsize=(11, 4.2))
names = [n for n, _ in levels] + ["항상 로드"]
ys = {n: i for i, n in enumerate(names)}
for n, c in levels:
    ax.barh(ys[n], c, color="#d9e3f0", ec="#1f5aa6")
    ax.text(c + 3, ys[n], f"한 칸 {c}m", va="center", fontsize=11)
ax.barh(ys["항상 로드"], 200, color="#f6d1c8", ec="#e4572e")
ax.text(203, ys["항상 로드"], "칸보다 큰 것은 맨 위층(늘 메모리에)", va="center", fontsize=11)
for j, (lab, s) in enumerate(cases):
    lv = pick_level(s)
    ax.plot([s], [ys[lv]], "o", ms=12, color=["#2a9d8f", "#f2a900", "#e4572e"][j], zorder=5)
    ax.annotate(lab, (s, ys[lv]), xytext=(s + 8, ys[lv] + 0.38), fontsize=10,
                arrowprops=dict(arrowstyle="-", color="gray"))
ax.set_yticks(range(len(names))); ax.set_yticklabels(names, fontsize=11)
ax.set_xlabel("액터 경계 크기 (m, 예시 숫자)", fontsize=11); ax.set_xlim(0, 330); ax.set_ylim(-0.6, 3.9)
ax.set_title("트리거 구 하나가 경계를 키워, 작은 레버를 늘 로드되는 층으로 올려 보낸다", fontsize=13)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "wp_bounds.png"), dpi=110); plt.close(fig)

# ---------- 그림 4: 후처리 위치, 동적 해상도 vs 고정 해상도 ----------
FULL = 0.55        # 강연: 휴대 모드 전체 화면 패스 하나 약 0.55ms
npass = 4
before = FULL * npass
after = FULL * 0.25 * npass   # 가로세로 50% 면 픽셀 1/4 (픽셀 수에 비례한다고 가정)
RES["post"] = dict(per_pass_full=FULL, passes=npass, at_final_res_ms=round(before, 3), before_upscale_ms=round(after, 3))

BUDGET = 33.3
T = 120
load = np.ones(T); load[50:] = 1.9      # 50번째 프레임에 복잡한 쪽으로 고개를 돌림
base_full = 40.0                         # 해상도 100% 일 때 load=1 의 GPU 시간
def run_drs(lat=3, gain=0.35):
    scale = np.zeros(T); ft = np.zeros(T); s = 0.82
    hist = []
    for t in range(T):
        scale[t] = s
        ft[t] = base_full * load[t] * s       # s = 픽셀 비율
        hist.append(ft[t])
        if t >= lat:                          # 몇 프레임 늦게 측정값을 본다
            meas = hist[t - lat]
            want = s * (BUDGET * 0.95 / meas)
            s = np.clip(s + gain * (want - s), 0.25, 1.0)
    return scale, ft
sc, ft = run_drs()
fixed_s = BUDGET * 0.95 / (base_full * load.max())
ft_fixed = base_full * load * fixed_s
over = int((ft > BUDGET).sum())
RES["drs"] = dict(frames_over_budget_drs=over, worst_drs_ms=round(float(ft.max()), 1),
                  fixed_pixel_ratio=round(float(fixed_s), 3), worst_fixed_ms=round(float(ft_fixed.max()), 1))

fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw=dict(width_ratios=[1, 1.6]))
ax = axes[0]
ax.bar(["업스케일 뒤\n(최종 해상도)", "업스케일 앞\n(가로세로 50%)"], [before, after], color=["#e4572e", "#2a9d8f"])
for x, v in enumerate([before, after]):
    ax.text(x, v + 0.04, f"{v:.2f}ms", ha="center", fontsize=12)
ax.set_ylabel("후처리 4개 합계 (ms)", fontsize=11); ax.set_ylim(0, before * 1.25)
ax.set_title("패스당 0.55ms 를 픽셀 수에 비례한다고 보면", fontsize=12)
ax = axes[1]
ax.plot(ft, color="#e4572e", label="동적 해상도 (3프레임 늦게 반응)")
ax.plot(ft_fixed, color="#1f5aa6", label="고정 해상도 (복잡한 장면에 맞춤)")
ax.axhline(BUDGET, color="k", ls="--", lw=1); ax.text(2, BUDGET + 1, "30fps 예산 33.3ms", fontsize=10)
ax.axvline(50, color="gray", lw=0.8); ax.text(51, 12, "복잡한 쪽으로\n고개를 돌림", fontsize=10, color="gray")
ax.set_xlabel("프레임", fontsize=11); ax.set_ylabel("GPU 시간 (ms)", fontsize=11); ax.set_ylim(0, 70)
ax.legend(fontsize=10, loc="upper right")
ax.set_title(f"장난감 모형: 동적 해상도는 {over}프레임 예산 초과(최대 {ft.max():.0f}ms)", fontsize=12)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "post_and_resolution.png"), dpi=110); plt.close(fig)

print(json.dumps(RES, ensure_ascii=False, indent=1))
