# 2D 장난감: 사면체 우리(tetrahedral cage)를 2D 삼각형 우리로 줄여서 흉내 낸다.
# numpy + matplotlib. 실행 수 초. 결과 숫자는 result.json.
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.dirname(os.path.abspath(__file__))
H = 1.0          # 풀 한 포기 높이 1m
BEND = 1.1       # 끝이 꺾이는 각도(라디안)

# ---------- 원래 모양: 촘촘한 지그재그 잎 (선분 수천 개) ----------
def make_plant(n=3000):
    y = np.linspace(0.0, H, n)
    w = 0.09 * (1 - y / H) + 0.01
    x = w * np.sin(y * 90.0)                 # 잎맥처럼 촘촘히 흔들림
    return np.stack([x, y], 1)

# ---------- 진짜 변형: 휘는 줄기 (정답) ----------
_s = np.linspace(0, H * 1.3, 4001)
_a = BEND * np.clip(_s / H, 0, None) ** 2
_cx = np.concatenate([[0], np.cumsum(np.sin(_a[:-1]) * np.diff(_s))])
_cy = np.concatenate([[0], np.cumsum(np.cos(_a[:-1]) * np.diff(_s))])
def bend(p, k=1.0):
    x, y = p[..., 0], p[..., 1]
    yy = np.clip(y, 0, _s[-1])
    a = np.interp(yy, _s, _a) * k
    cx = np.interp(yy, _s, _cx * 0) # 자리만
    # k 배 각도에 맞게 다시 적분
    ak = _a * k
    cxk = np.concatenate([[0], np.cumsum(np.sin(ak[:-1]) * np.diff(_s))])
    cyk = np.concatenate([[0], np.cumsum(np.cos(ak[:-1]) * np.diff(_s))])
    cx = np.interp(yy, _s, cxk); cy = np.interp(yy, _s, cyk)
    return np.stack([cx + x * np.cos(a), cy - x * np.sin(a)], -1)

# ---------- 우리 만들기: 격자 칸을 삼각형 둘로 쪼개고 빈 칸은 버림 ----------
def make_cage(pts, h):
    x0, x1 = -0.12, 0.12
    nx = int(np.ceil((x1 - x0) / h)); ny = int(np.ceil((H + 1e-9) / h))
    gx = x0 + np.arange(nx + 1) * h; gy = np.arange(ny + 1) * h
    vid = {}; verts = []; tris = []
    def v(i, j):
        if (i, j) not in vid:
            vid[(i, j)] = len(verts); verts.append((gx[i], gy[j]))
        return vid[(i, j)]
    ci = np.clip(((pts[:, 0] - x0) / h).astype(int), 0, nx - 1)
    cj = np.clip((pts[:, 1] / h).astype(int), 0, ny - 1)
    used = set(zip(ci, cj))
    # 선분이 지나가는 칸도 포함(촘촘해서 점으로 충분)
    for i, j in sorted(used):
        a, b, c, d = v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j + 1)
        tris.append((a, b, c)); tris.append((a, c, d))
    return np.array(verts), np.array(tris)

def bary(p, t):
    a, b, c = t
    m = np.array([[b[0] - a[0], c[0] - a[0]], [b[1] - a[1], c[1] - a[1]]])
    l = np.linalg.solve(m, p - a)
    return np.array([1 - l.sum(), l[0], l[1]])

# ---------- 선분을 삼각형마다 잘라 '작은 조각'으로 ----------
def clip_segments(pts, V, T):
    pieces = []   # (tri, p, q) rest-space
    tri_pts = V[T]
    # 삼각형 경계 반평면
    def inside_range(p, q, tp):
        lo, hi = 0.0, 1.0
        for k in range(3):
            a = tp[k]; b = tp[(k + 1) % 3]; c = tp[(k + 2) % 3]
            e = b - a; n = np.array([-e[1], e[0]])
            if np.dot(n, c - a) < 0: n = -n
            fp = np.dot(n, p - a); fq = np.dot(n, q - a)
            if fp < 0 and fq < 0: return None
            if fp < 0: lo = max(lo, fp / (fp - fq))
            elif fq < 0: hi = min(hi, fp / (fp - fq))
        return (lo, hi) if hi - lo > 1e-12 else None
    mins = tri_pts.min(1); maxs = tri_pts.max(1)
    for s in range(len(pts) - 1):
        p, q = pts[s], pts[s + 1]
        bmin = np.minimum(p, q); bmax = np.maximum(p, q)
        cand = np.where(np.all(mins <= bmax + 1e-9, 1) & np.all(maxs >= bmin - 1e-9, 1))[0]
        for ti in cand:
            r = inside_range(p, q, tri_pts[ti])
            if r: pieces.append((ti, p + (q - p) * r[0], p + (q - p) * r[1]))
    return pieces

def affine(rest, anim):
    # 2D 판 A·M^-1 : rest 삼각형 -> anim 삼각형
    M = np.array([rest[1] - rest[0], rest[2] - rest[0]]).T
    A = np.array([anim[1] - anim[0], anim[2] - anim[0]]).T
    L = A @ np.linalg.inv(M)
    t = anim[0] - L @ rest[0]
    return L, t

def deform_pieces(pieces, V, Va, T):
    out = []
    mats = [affine(V[t], Va[t]) for t in T]
    for ti, p, q in pieces:
        L, t = mats[ti]
        out.append((ti, L @ p + t, L @ q + t))
    return out, mats

res = {}
plant = make_plant()
# ---------- 그림 1: 원래 모양 + 우리, 움직인 우리 + 결과 ----------
h = 0.05
V, T = make_cage(plant, h)
Va = bend(V)
pieces = clip_segments(plant, V, T)
dp, mats = deform_pieces(pieces, V, Va, T)
truth = bend(plant)
res["fig1"] = dict(segments=len(plant) - 1, pieces=len(pieces), cage_tris=len(T), cage_verts=len(V),
                   plant_verts=len(plant))
fig, ax = plt.subplots(1, 3, figsize=(12, 5.2))
for k, (title) in enumerate(["① 원래 자세(쉬는 자세)와 우리", "② 우리 꼭짓점만 움직이면", "③ 정답(모든 점을 움직인 것)과 겹쳐 보기"]):
    a = ax[k]; a.set_aspect("equal"); a.set_title(title, fontsize=12); a.set_xticks([]); a.set_yticks([])
cv = V; ax[0].triplot(V[:, 0], V[:, 1], T, color="#9aa7b8", lw=0.6)
ax[0].plot(plant[:, 0], plant[:, 1], color="#2e7d32", lw=0.7)
ax[1].triplot(Va[:, 0], Va[:, 1], T, color="#9aa7b8", lw=0.6)
for _, p, q in dp: ax[1].plot([p[0], q[0]], [p[1], q[1]], color="#2e7d32", lw=0.7)
ax[2].plot(truth[:, 0], truth[:, 1], color="#c62828", lw=2.2, alpha=0.35, label="정답")
for i, (_, p, q) in enumerate(dp): ax[2].plot([p[0], q[0]], [p[1], q[1]], color="#2e7d32", lw=0.6, label="우리로 움직인 것" if i == 0 else None)
ax[2].legend(loc="lower right", fontsize=10)
for a in ax: a.set_xlim(-0.25, 0.85); a.set_ylim(-0.05, 1.05)
fig.text(0.5, 0.02, f"선분 {len(plant)-1:,}개짜리 잎을 삼각형 {len(T)}개짜리 우리(꼭짓점 {len(V)}개)로 움직임. 매 프레임 움직이는 점: {len(plant):,}개 → {len(V)}개",
         ha="center", fontsize=11)
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(f"{OUT}/cage_deform.png", dpi=130); plt.close(fig)

# ---------- 그림 2: 광선을 '원래 자세 공간'으로 옮겨서 맞히기 ----------
o = np.array([-0.2, 0.83]); d = np.array([1.0, -0.12])   # 일부러 정규화 안 함
def seg_hit(o, d, p, q):
    e = q - p; m = np.array([[d[0], -e[0]], [d[1], -e[1]]])
    if abs(np.linalg.det(m)) < 1e-14: return None
    t, u = np.linalg.solve(m, p - o)
    return t if (t > 0 and -1e-12 <= u <= 1 + 1e-12) else None
# A: 변형된 조각과 월드에서 직접
tA = min([t for t in (seg_hit(o, d, p, q) for _, p, q in dp) if t is not None])
# B: 광선이 지나는 움직인 삼각형마다, 광선을 쉬는 자세로 되돌려 쉬는 조각과 교차
by_tri = {}
for ti, p, q in pieces: by_tri.setdefault(ti, []).append((p, q))
tB = None; rest_rays = []; hitB = None
def tri_range(o, d, tp):
    lo, hi = -np.inf, np.inf
    for k in range(3):
        a = tp[k]; b = tp[(k + 1) % 3]; c = tp[(k + 2) % 3]
        e = b - a; n = np.array([-e[1], e[0]])
        if np.dot(n, c - a) < 0: n = -n
        fo = np.dot(n, o - a); fd = np.dot(n, d)
        if abs(fd) < 1e-15:
            if fo < 0: return None
            continue
        tt = -fo / fd
        if fd > 0: lo = max(lo, tt)
        else: hi = min(hi, tt)
    return (lo, hi) if hi > lo else None
for ti, tri in enumerate(T):
    r = tri_range(o, d, Va[tri])
    if r is None or r[1] < 0: continue
    L, t = mats[ti]; Li = np.linalg.inv(L)
    o_r = Li @ (o - t); d_r = Li @ d                     # 방향도 그냥 곱함(정규화 X)
    rest_rays.append((ti, o_r + d_r * max(r[0], 0), o_r + d_r * r[1]))
    for p, q in by_tri.get(ti, []):
        th = seg_hit(o_r, d_r, p, q)
        if th is not None and max(r[0], 0) - 1e-9 <= th <= r[1] + 1e-9:
            if tB is None or th < tB: tB = th; hitB = o_r + d_r * th
res["fig2"] = dict(tA=tA, tB=tB, diff=abs(tA - tB), tris_crossed=len(rest_rays))
fig, ax = plt.subplots(1, 2, figsize=(11, 5.4))
ax[0].set_title("월드: 곧은 광선이 움직인 우리를 지나간다", fontsize=12)
ax[0].triplot(Va[:, 0], Va[:, 1], T, color="#c8d0da", lw=0.5)
for _, p, q in dp: ax[0].plot([p[0], q[0]], [p[1], q[1]], color="#2e7d32", lw=0.6)
hit = o + d * tA
ax[0].plot([o[0], o[0] + d[0] * 1.05], [o[1], o[1] + d[1] * 1.05], color="#e65100", lw=1.6)
ax[0].plot(*hit, "o", ms=9, mfc="none", mec="#b71c1c", mew=2)
ax[1].set_title("쉬는 자세 공간: 같은 광선이 칸마다 꺾인 선이 된다", fontsize=12)
ax[1].triplot(V[:, 0], V[:, 1], T, color="#c8d0da", lw=0.5)
ax[1].plot(plant[:, 0], plant[:, 1], color="#2e7d32", lw=0.6)
cols = ["#ffe0b2", "#bbdefb", "#c8e6c9", "#f8bbd0", "#d1c4e9", "#fff9c4"]
for k, (ti, p, q) in enumerate(rest_rays):
    ax[0].fill(*Va[T[ti]].T, color=cols[k % len(cols)], zorder=0)
    ax[1].fill(*V[T[ti]].T, color=cols[k % len(cols)], zorder=0)
    ax[1].plot([p[0], q[0]], [p[1], q[1]], color="#e65100", lw=1.6)
ax[1].plot(*hitB, "o", ms=9, mfc="none", mec="#b71c1c", mew=2)
for a in ax: a.set_aspect("equal"); a.set_xticks([]); a.set_yticks([])
ax[0].set_xlim(-0.25, 0.85); ax[0].set_ylim(0.3, 1.05)
ax[1].set_xlim(-0.2, 0.2); ax[1].set_ylim(0.6, 1.02)
fig.text(0.5, 0.02, f"두 방법으로 구한 맞은 거리 t 차이: {abs(tA-tB):.1e} (사실상 같음). 광선이 지난 삼각형 {len(rest_rays)}개", ha="center", fontsize=11)
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(f"{OUT}/ray_rest_space.png", dpi=130); plt.close(fig)

# ---------- 그림 3: 우리 칸 크기 vs 오차, 조각 수 ----------
rows = []
for h in [0.25, 0.2, 0.125, 0.1, 0.0625, 0.05, 0.04, 0.03125, 0.025]:
    V, T = make_cage(plant, h); Va = bend(V)
    pcs = clip_segments(plant, V, T)
    dp2, _ = deform_pieces(pcs, V, Va, T)
    err = []
    for (ti, p, q), (_, pa, qa) in zip(pcs, dp2):
        err.append(np.linalg.norm(bend(p) - pa)); err.append(np.linalg.norm(bend(q) - qa))
    err = np.array(err) * 100  # cm
    rows.append(dict(h_cm=h * 100, cage_verts=len(V), cage_tris=len(T), pieces=len(pcs), max_err_cm=float(err.max()),
                     mean_err_cm=float(err.mean())))
# 거친 잎(선분 150개)에서는 잘림이 얼마나 늘어나나
coarse = make_plant(151)
grow = []
for h in [0.25, 0.2, 0.125, 0.1, 0.0625, 0.05, 0.04, 0.03125, 0.025]:
    V, T = make_cage(coarse, h)
    grow.append(len(clip_segments(coarse, V, T)) / (len(coarse) - 1))
for r, g in zip(rows, grow): r["coarse_growth"] = g
res["fig3"] = rows
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
fig, ax = plt.subplots(1, 2, figsize=(11, 4.4))
hh = [r["h_cm"] for r in rows]
xs = [r["cage_verts"] for r in rows]
ax[0].plot(xs, [r["max_err_cm"] for r in rows], "o-", color="#c62828", label="가장 큰 어긋남")
ax[0].plot(xs, [r["mean_err_cm"] for r in rows], "s-", color="#1565c0", label="평균 어긋남")
ax[0].set_xscale("log"); ax[0].set_yscale("log")
for axis, ticks in ((ax[0].xaxis, [10, 20, 50, 100, 200]), (ax[0].yaxis, [0.01, 0.03, 0.1, 0.3, 1, 3])):
    axis.set_major_locator(FixedLocator(ticks)); axis.set_major_formatter(FixedFormatter([f"{t:g}" for t in ticks])); axis.set_minor_locator(NullLocator())
ax[0].set_xlabel("우리 꼭짓점 수 (매 프레임 움직이는 점)"); ax[0].set_ylabel("정답과 어긋난 거리 (cm, 높이 1m 풀)")
ax[0].set_title("우리가 촘촘할수록 정답에 가깝다", fontsize=12); ax[0].legend(); ax[0].grid(alpha=0.3)
ax[1].plot(hh, [r["pieces"] / (len(plant) - 1) for r in rows], "o-", color="#2e7d32", label="촘촘한 잎 (선분 2,999개)")
ax[1].plot(hh, grow, "s-", color="#6d4c41", label="거친 잎 (선분 150개)")
ax[1].invert_xaxis(); ax[1].set_xlabel("우리 칸 크기 (cm)"); ax[1].set_ylabel("잘린 뒤 조각 수 / 원래 선분 수")
ax[1].set_title("칸이 잘수록, 원래 면이 클수록 조각이 늘어난다", fontsize=12); ax[1].grid(alpha=0.3); ax[1].legend()
fig.tight_layout(); fig.savefig(f"{OUT}/cage_resolution.png", dpi=130); plt.close(fig)

json.dump(res, open(f"{OUT}/result.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
