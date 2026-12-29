# 2D 장난감: 평면 세계(flatland)의 작은 방에서 신경망 빛 캐시(NRC)를 흉내 낸다.
# numpy + matplotlib. 실행 1~2분. 결과 숫자는 result.json.
import json, os, time
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)
EPS = 1e-5

WHITE = np.array([0.75, 0.75, 0.75])
RED = np.array([0.75, 0.15, 0.10])
GREEN = np.array([0.12, 0.60, 0.15])
BLOCK = np.array([0.70, 0.70, 0.70])
LE = np.array([1.0, 0.9, 0.75]) * 6.0   # 조명 밝기

# ---------- 장면: 선분(벽) 목록 ----------
def make_scene(lx):
    """lx = 천장 조명의 가운데 x. 조명 폭 0.16."""
    segs = []  # (A, B, 안쪽 법선, 반사율, 방출)
    def add(a, b, n, alb, le=None):
        segs.append((np.array(a, float), np.array(b, float), np.array(n, float), alb,
                     np.zeros(3) if le is None else le))
    add((0, 0), (0.6, 0), (0, 1), WHITE)            # 바닥 왼쪽
    add((0.8, 0), (1, 0), (0, 1), WHITE)            # 바닥 오른쪽
    add((1, 0), (1, 1), (-1, 0), GREEN)             # 오른쪽 벽
    l0, l1 = lx - 0.08, lx + 0.08
    add((1, 1), (l1, 1), (0, -1), WHITE)            # 천장
    add((l1, 1), (l0, 1), (0, -1), np.zeros(3), LE) # 조명
    add((l0, 1), (0, 1), (0, -1), WHITE)            # 천장
    add((0, 1), (0, 0), (1, 0), RED)                # 왼쪽 벽
    add((0.6, 0), (0.6, 0.4), (-1, 0), BLOCK)       # 상자 왼쪽 면
    add((0.6, 0.4), (0.8, 0.4), (0, 1), BLOCK)      # 상자 윗면
    add((0.8, 0.4), (0.8, 0), (1, 0), BLOCK)        # 상자 오른쪽 면
    A = np.stack([s[0] for s in segs]); B = np.stack([s[1] for s in segs])
    N = np.stack([s[2] for s in segs]); ALB = np.stack([s[3] for s in segs])
    EM = np.stack([s[4] for s in segs])
    return dict(A=A, B=B, N=N, ALB=ALB, EM=EM)

def intersect(sc, O, D):
    """광선 O+tD 가 처음 닿는 선분 번호와 거리. 못 닿으면 -1."""
    A, B = sc["A"], sc["B"]
    E = B - A                                   # (M,2)
    den = D[:, None, 0] * E[None, :, 1] - D[:, None, 1] * E[None, :, 0]
    AO = A[None, :, :] - O[:, None, :]
    t = (AO[..., 0] * E[None, :, 1] - AO[..., 1] * E[None, :, 0]) / np.where(np.abs(den) < 1e-12, 1e-12, den)
    u = (AO[..., 0] * D[:, None, 1] - AO[..., 1] * D[:, None, 0]) / np.where(np.abs(den) < 1e-12, 1e-12, den)
    ok = (t > EPS) & (u >= 0) & (u <= 1) & (np.abs(den) > 1e-12)
    t = np.where(ok, t, np.inf)
    idx = np.argmin(t, 1)
    tt = t[np.arange(len(O)), idx]
    idx = np.where(np.isfinite(tt), idx, -1)
    return idx, tt

def cos_dir(n):
    """법선 n 기준 코사인 가중 방향 (평면 세계: pdf = cos/2)."""
    th = np.arcsin(2 * rng.random(len(n)) - 1)
    c, s = np.cos(th), np.sin(th)
    return np.stack([n[:, 0] * c - n[:, 1] * s, n[:, 0] * s + n[:, 1] * c], 1)

def hit_info(sc, O, D):
    idx, t = intersect(sc, O, D)
    good = idx >= 0
    idx2 = np.where(good, idx, 0)
    P = np.where(good[:, None], O + D * np.where(good, t, 0)[:, None], O)
    n = sc["N"][idx2]
    front = (n * D).sum(1) < 0                 # 안쪽 면에서 봤을 때만 빛을 냄
    le = sc["EM"][idx2] * (front & good)[:, None]
    alb = sc["ALB"][idx2] * good[:, None]
    return P, n, alb, le, good

def direct(sc, P, n, alb):
    """조명을 직접 겨냥해 그림자 광선 한 개로 구한 직접광 (넥스트 이벤트 추정)."""
    li = int(np.argmax(sc["EM"].sum(1)))
    a, b = sc["A"][li], sc["B"][li]; ln = np.linalg.norm(b - a)
    Q = a + (b - a) * rng.random(len(P))[:, None]
    d = Q - P; r = np.linalg.norm(d, axis=1); w = d / r[:, None]
    cos_p = (w * n).sum(1); cos_l = -(w * sc["N"][li]).sum(1)
    idx, t = intersect(sc, P + n * 1e-6, w)
    vis = (idx == li) & (cos_p > 0) & (cos_l > 0)
    g = np.where(vis, cos_p * cos_l / r * ln, 0.0)
    return alb * 0.5 * sc["EM"][li][None] * g[:, None]

def path_trace(sc, P, n, alb, bounces, cache=None):
    """점 P(법선 n, 반사율 alb)에서 반사되어 나가는 빛 추정 (방출 제외).
    직접광은 매 꼭짓점에서 조명을 겨냥해 따로 더하고, 튕긴 광선은 간접광만 모은다.
    cache 가 있으면 bounces 번째로 닿은 점에서 경로를 끊고 캐시에 묻는다."""
    L = np.zeros((len(P), 3)); thr = np.ones((len(P), 3))
    for b in range(bounces):
        L += thr * direct(sc, P, n, alb)
        D = cos_dir(n)
        P2, n2, alb2, le2, good = hit_info(sc, P + n * 1e-6, D)
        live = good & (alb2.sum(1) > 0)        # 조명에 바로 닿은 건 직접광에서 이미 셈
        thr = thr * alb * live[:, None]
        if cache is not None and b == bounces - 1:
            L += thr * cache(P2, n2, alb2)
            break
        P, n, alb = P2, n2, alb2
    return L

# ---------- 신경망 캐시: 작은 MLP (numpy, Adam) ----------
NF = 6
def encode(P, n, alb):
    f = []
    for k in range(NF):
        w = (2 ** k) * np.pi
        f += [np.sin(w * P), np.cos(w * P)]
    return np.concatenate(f + [P * 2 - 1, n, alb], 1)

class MLP:
    def __init__(self, din, width=32, depth=4, dout=3):
        dims = [din] + [width] * depth + [dout]
        self.W = [rng.normal(0, np.sqrt(2 / a), (a, b)) for a, b in zip(dims[:-1], dims[1:])]
        self.b = [np.zeros(b) for b in dims[1:]]
        self.m = [np.zeros_like(w) for w in self.W + self.b]
        self.v = [np.zeros_like(w) for w in self.W + self.b]
        self.t = 0
    def forward(self, x):
        hs = [x]
        for i, (W, b) in enumerate(zip(self.W, self.b)):
            x = x @ W + b
            if i < len(self.W) - 1:
                x = np.maximum(x, 0)
            hs.append(x)
        return x, hs
    def step(self, x, y, lr):
        out, hs = self.forward(x)
        # 상대 L2 손실: 어두운 곳과 밝은 곳을 고르게 배운다 (분모의 예측값은 상수 취급)
        w = 1.0 / (out.clip(0) ** 2 + 0.01)
        g = 2 * (out - y) * w / len(x)
        gW, gb = [], []
        for i in reversed(range(len(self.W))):
            gW.append(hs[i].T @ g); gb.append(g.sum(0))
            if i > 0:
                g = (g @ self.W[i].T) * (hs[i] > 0)
        gW.reverse(); gb.reverse()
        self.t += 1
        for j, (p, gr) in enumerate(zip(self.W + self.b, gW + gb)):
            self.m[j] = 0.9 * self.m[j] + 0.1 * gr
            self.v[j] = 0.999 * self.v[j] + 0.001 * gr * gr
            mh = self.m[j] / (1 - 0.9 ** self.t); vh = self.v[j] / (1 - 0.999 ** self.t)
            p -= lr * mh / (np.sqrt(vh) + 1e-8)
        return float(((out - y) ** 2).mean())

def make_cache(net):
    def cache(P, n, alb):
        y, _ = net.forward(encode(P, n, alb))
        return np.maximum(y, 0)
    return cache

# ---------- 표면 위 점 뽑기 ----------
def sample_surface(sc, m, reflective_only=True):
    L = np.linalg.norm(sc["B"] - sc["A"], axis=1)
    w = L * (sc["ALB"].sum(1) > 0) if reflective_only else L
    seg = rng.choice(len(L), m, p=w / w.sum())
    u = rng.random(m)
    P = sc["A"][seg] + (sc["B"][seg] - sc["A"][seg]) * u[:, None]
    return P, sc["N"][seg], sc["ALB"][seg]

def probe_points(sc, per=60):
    """그림용: 바닥 → 상자 → 오른쪽 벽 → 천장 → 왼쪽 벽 순서로 펼친 점들."""
    order = [0, 7, 8, 9, 1, 2, 3, 5, 6]
    Ps, Ns, As, X, labels = [], [], [], [], []
    s0 = 0.0
    for k in order:
        a, b = sc["A"][k], sc["B"][k]
        ln = np.linalg.norm(b - a)
        cnt = max(8, int(per * ln / 0.5))
        u = (np.arange(cnt) + 0.5) / cnt
        Ps.append(a + (b - a) * u[:, None]); Ns.append(np.repeat(sc["N"][k][None], cnt, 0))
        As.append(np.repeat(sc["ALB"][k][None], cnt, 0)); X.append(s0 + u * ln)
        labels.append((s0, s0 + ln, k)); s0 += ln
    return np.concatenate(Ps), np.concatenate(Ns), np.concatenate(As), np.concatenate(X), labels

def reference(sc, P, n, alb, spp=3000, bounces=14, chunk=60):
    out = np.zeros((len(P), 3))
    for i in range(0, len(P), chunk):
        p = np.repeat(P[i:i + chunk], spp, 0); nn = np.repeat(n[i:i + chunk], spp, 0)
        aa = np.repeat(alb[i:i + chunk], spp, 0)
        L = path_trace(sc, p, nn, aa, bounces)
        out[i:i + chunk] = L.reshape(-1, spp, 3).mean(1)
    return out

def lum(c):
    return c @ np.array([0.2126, 0.7152, 0.0722])

def floor_points(m=160):
    x = np.concatenate([np.linspace(0.005, 0.595, int(m * 0.75)), np.linspace(0.805, 0.995, m - int(m * 0.75))])
    P = np.stack([x, np.zeros_like(x)], 1)
    return P, np.repeat([[0.0, 1.0]], len(x), 0), np.repeat(WHITE[None], len(x), 0)

def rel_rms(a, ref):
    return float(np.sqrt(((lum(a) - lum(ref)) ** 2).mean()) / lum(ref).mean())

def repeat_est(fn, P, n, alb, k):
    acc = np.zeros((len(P), 3))
    for _ in range(k):
        acc += fn(P, n, alb)
    return acc / k

if __name__ == "__main__":
    t0 = time.time()
    res = {}
    scA, scB = make_scene(0.30), make_scene(0.72)   # 조명이 프레임 250 에 옮겨 간다
    PP, PN, PA, PX, PL = probe_points(scA)
    refA = reference(scA, PP, PN, PA); refB = reference(scB, PP, PN, PA)
    FP, FN, FA = floor_points()
    refF = reference(scA, FP, FN, FA, spp=6000)
    print("ref", time.time() - t0)

    net = MLP(encode(PP[:1], PN[:1], PA[:1]).shape[1])
    cache = make_cache(net)
    FRAMES, MOVE, BATCH, STEPS, LR = 500, 250, 4096, 2, 3e-3
    res.update(frames=FRAMES, light_move_frame=MOVE, batch=BATCH, steps_per_frame=STEPS,
               mlp="32 wide x 4 hidden, ReLU, relative L2, Adam lr 3e-3")
    err_hist, snaps = [], {}
    for f in range(FRAMES):
        sc = scA if f < MOVE else scB
        for _ in range(STEPS):
            P, n, alb = sample_surface(sc, BATCH)
            tgt = path_trace(sc, P, n, alb, 1, cache=cache)     # 한 번 튕기고 캐시에 묻기 = 셀프 트레이닝
            net.step(encode(P, n, alb), tgt, LR)
        ref = refA if f < MOVE else refB
        pred = cache(PP, PN, PA)
        err_hist.append(rel_rms(pred, ref))
        if f in (0, 9, 49, MOVE - 1, MOVE + 9, MOVE + 49, FRAMES - 1):
            snaps[f] = pred.copy()
        if f == MOVE - 1:
            # ---- 카메라가 바닥을 본다고 치고, 바닥 빛을 네 가지로 추정 ----
            pt = lambda P, n, a: path_trace(scA, P, n, a, 8)
            nrc = lambda P, n, a: path_trace(scA, P, n, a, 1, cache=cache)
            est = dict(pt1=pt(FP, FN, FA), nrc1=nrc(FP, FN, FA), direct=cache(FP, FN, FA))
            est["nrc_mean"] = repeat_est(nrc, FP, FN, FA, 1024)
            est["pt_mean"] = repeat_est(pt, FP, FN, FA, 64)
            floor = {k: v.copy() for k, v in est.items()}
            res["floor_rel_rms"] = {k: rel_rms(v, refF) for k, v in est.items()}
            res["floor_rays_per_point"] = dict(pt1=16, nrc1=2, direct=0)
    res["probe_rel_rms"] = {str(k): err_hist[k] for k in (0, 9, 49, 99, MOVE - 1, MOVE, MOVE + 9, MOVE + 49, FRAMES - 1)}
    res["mean_err_last50_before_move"] = float(np.mean(err_hist[MOVE - 50:MOVE]))
    res["mean_err_last50"] = float(np.mean(err_hist[-50:]))
    print("train", time.time() - t0)

    # ---------- 그림 1: 경로를 어디서 끊나 ----------
    def draw_room(ax, sc):
        for a, b, alb, em in zip(sc["A"], sc["B"], sc["ALB"], sc["EM"]):
            col = np.clip(alb / 0.75, 0, 1) * (0.55 if np.allclose(alb, alb[0]) else 1.0)
            ax.plot([a[0], b[0]], [a[1], b[1]], color=col if em.sum() == 0 else "#ffcc33",
                    lw=8 if em.sum() > 0 else 5, solid_capstyle="butt")
        ax.add_patch(plt.Rectangle((0.6, 0), 0.2, 0.4, color="#bbbbbb", zorder=0))
        ax.set_xlim(-0.05, 1.05); ax.set_ylim(-0.14, 1.08); ax.set_aspect("equal"); ax.axis("off")
    rng2 = np.random.default_rng(3)
    def trace_poly(sc, start, nb):
        pts = [start]; P = start[None]; n = np.array([[0.0, 1.0]])
        for _ in range(nb):
            th = np.arcsin(2 * rng2.random() - 1)
            D = np.array([[n[0, 0] * np.cos(th) - n[0, 1] * np.sin(th), n[0, 0] * np.sin(th) + n[0, 1] * np.cos(th)]])
            P2, n2, alb2, le2, good = hit_info(sc, P + n * 1e-6, D)
            pts.append(P2[0]); P, n = P2, n2
            if le2.sum() > 0:
                break
        return np.array(pts)
    eye = np.array([0.08, 0.9]); p1 = np.array([0.32, 0.0])
    full = None
    for _ in range(200):
        cand = trace_poly(scA, p1, 6)
        if len(cand) >= 5:
            full = cand; break
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.2))
    for ax, title in zip(axs, ["보통 패스 트레이싱: 끝까지 튕긴다", "신경망 빛 캐시: 두 번째 점에서 묻고 멈춘다"]):
        draw_room(ax, scA)
        ax.plot(*eye, "ko", ms=9); ax.annotate("카메라", eye, (eye[0] + 0.03, eye[1] + 0.04), fontsize=11)
        ax.plot([eye[0], p1[0]], [eye[1], p1[1]], "k-", lw=2)
        ax.plot(*p1, "o", color="#1f77b4", ms=9)
        ax.set_title(title, fontsize=13)
    a = axs[0]
    a.plot(full[:, 0], full[:, 1], "--", color="#444", lw=1.6)
    for k, q in enumerate(full[1:], 1):
        a.plot(*q, "o", color="#888", ms=6)
    a.text(0.5, -0.1, f"바닥 점 하나에 튕기는 광선 {len(full) - 1}개 (더 갈 수도)", ha="center", fontsize=10)
    a = axs[1]
    q = full[1]
    a.plot([p1[0], q[0]], [p1[1], q[1]], "--", color="#444", lw=1.6)
    a.plot(*q, "*", color="#d62728", ms=20)
    a.annotate("여기서 신경망에\n\"이 점에서 나오는 빛?\" 묻기", q, (0.42, 0.62), fontsize=11,
               color="#d62728", ha="center", arrowprops=dict(arrowstyle="->", color="#d62728"))
    a.text(0.5, -0.1, "바닥 점 하나에 튕기는 광선 1개 + 신경망 한 번", ha="center", fontsize=10)
    for ax in axs:
        ax.annotate("첫 번째 점\n(화면에 보이는 곳)", p1, (p1[0] - 0.27, p1[1] + 0.12), fontsize=10, color="#1f77b4",
                    arrowprops=dict(arrowstyle="->", color="#1f77b4"))
    plt.tight_layout(); plt.savefig(os.path.join(OUT, "fig1_where_to_stop.png"), dpi=110); plt.close()

    # ---------- 그림 2: 매 프레임 조금씩 배운다 ----------
    fig, axs = plt.subplots(2, 1, figsize=(11, 7.6), gridspec_kw=dict(height_ratios=[1.25, 1]))
    ax = axs[0]
    ax.plot(PX, lum(refA), "k-", lw=2.5, label="정답(경로 3천 개씩 평균)")
    for f, c in zip((9, 49, MOVE - 1), ("#fdbe85", "#e6550d", "#1f77b4")):
        ax.plot(PX, lum(snaps[f]), color=c, lw=1.6, label=f"캐시, {f + 1}번째 프레임 뒤")
    names = {0: "바닥", 7: "상자 왼쪽", 8: "상자 위", 9: "상자 오른쪽", 1: "바닥", 2: "오른쪽 벽(초록)",
             3: "천장", 5: "천장", 6: "왼쪽 벽(빨강)"}
    for s0, s1, k in PL:
        ax.axvline(s0, color="#ddd", lw=0.8)
        ax.text((s0 + s1) / 2, ax.get_ylim()[1] if False else 1.02, names[k], transform=ax.get_xaxis_transform(),
                ha="center", fontsize=8.5, rotation=0)
    ax.set_ylabel("나가는 빛(밝기)"); ax.set_xlabel("방 둘레를 한 줄로 펼친 위치")
    ax.set_ylim(0, max(lum(refA).max(), lum(snaps[MOVE - 1]).max()) * 1.25)
    ax.legend(fontsize=9, loc="upper right", ncol=2)
    ax = axs[1]
    ax.plot(np.arange(1, FRAMES + 1), np.array(err_hist) * 100, color="#1f77b4")
    ax.axvline(MOVE + 0.5, color="#d62728", ls="--")
    ax.text(MOVE + 5, 70, "조명을 오른쪽으로 옮김", color="#d62728", fontsize=10)
    ax.set_ylim(0, 100); ax.set_xlim(1, FRAMES)
    ax.set_xlabel("프레임"); ax.set_ylabel("캐시 오차 (%)")
    plt.tight_layout(); plt.savefig(os.path.join(OUT, "fig2_online_training.png"), dpi=110); plt.close()

    # ---------- 그림 3: 바닥을 네 가지로 그려 보면 ----------
    x = FP[:, 0]
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.6), gridspec_kw=dict(width_ratios=[1.7, 1]))
    ax = axs[0]
    ax.plot(x, lum(floor["pt1"]), ".", color="#aaa", ms=4, label="패스 트레이싱, 1번 (광선 16개)")
    ax.plot(x, lum(floor["nrc1"]), ".", color="#1f77b4", ms=5, label="광선 2개 + 캐시")
    ax.plot(x, lum(floor["direct"]), "-", color="#ff7f0e", lw=2, label="첫 점에서 바로 캐시")
    ax.plot(x, lum(refF), "k-", lw=2, label="정답")
    ax.axvspan(0.6, 0.8, color="#eee"); ax.text(0.7, 0.02, "상자", ha="center", transform=ax.get_xaxis_transform())
    ax.set_ylim(0, np.percentile(lum(floor["pt1"]), 97) * 1.1)
    ax.set_xlabel("바닥 위치 x"); ax.set_ylabel("바닥에서 나오는 빛"); ax.legend(fontsize=9, loc="upper right")
    ax = axs[1]
    r = res["floor_rel_rms"]
    labs = ["패스 트레이싱\n1번", "광선 2개\n+ 캐시", "첫 점에서\n바로 캐시", "광선 2개+캐시\n1024번 평균"]
    vals = [r["pt1"], r["nrc1"], r["direct"], r["nrc_mean"]]
    bars = ax.bar(labs, np.array(vals) * 100, color=["#aaa", "#1f77b4", "#ff7f0e", "#9ecae1"])
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v * 100 + 2, f"{v * 100:.0f}%", ha="center", fontsize=10)
    ax.set_ylabel("정답과의 차이 (%)"); ax.tick_params(axis="x", labelsize=8.5)
    ax.set_ylim(0, max(vals) * 115)
    plt.tight_layout(); plt.savefig(os.path.join(OUT, "fig3_floor_compare.png"), dpi=110); plt.close()

    # ---------- 그림 4: 원문 표 숫자로 다시 그린 속도 차이 ----------
    gpus = ["RTX 4090", "RTX 5070 Ti", "RX 9070 XT", "Arc B390"]
    valu = [1.240, 2.306, 1.546, 17.066]
    best = [0.163, 0.240, 0.379, 2.421]       # 원문 표에서 가장 빠른 칸
    fig, ax = plt.subplots(figsize=(9, 4.2))
    xx = np.arange(len(gpus))
    ax.bar(xx - 0.2, valu, 0.4, color="#bbb", label="일반 셰이더 연산(VALU)")
    ax.bar(xx + 0.2, best, 0.4, color="#2ca02c", label="행렬 하드웨어(LinAlg) 가장 빠른 방식")
    for i in range(len(gpus)):
        ax.text(xx[i] + 0.2, best[i] * 1.15, f"{valu[i] / best[i]:.1f}배", ha="center", fontsize=11, color="#2ca02c")
    ax.set_yscale("log"); ax.set_xticks(xx); ax.set_xticklabels(gpus)
    ax.set_yticks([0.1, 0.3, 1, 3, 10, 30]); ax.set_yticklabels(["0.1", "0.3", "1", "3", "10", "30"])
    ax.set_ylabel("프레임당 추론 시간 (ms, 로그 눈금)"); ax.legend(fontsize=9, loc="upper left")
    plt.tight_layout(); plt.savefig(os.path.join(OUT, "fig4_linalg_speedup.png"), dpi=110); plt.close()
    res["speedup"] = {g: round(v / b, 2) for g, v, b in zip(gpus, valu, best)}

    res["seconds"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(OUT, "result.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))
