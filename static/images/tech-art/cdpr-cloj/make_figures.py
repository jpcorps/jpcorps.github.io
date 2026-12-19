# Figures for the CDPR Cloj talk write-up (toy 2D experiments, numpy + matplotlib).
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle
import os
OUT = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 11, "axes.titlesize": 12})

def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)

# ---------- 1. orbit: update order and time step ----------
def accel(x):
    r = np.linalg.norm(x); return -x / r**3
def run(frames, mode, order):
    x = np.array([1.0, 0.0]); v = np.array([0.0, 1.0]); path = [x.copy()]; acc = 0.0; h = 1/60
    for dt in frames:
        if mode == "var": steps = [dt]
        else:
            acc += dt; n = int(acc / h); acc -= n * h; steps = [h] * n
        for s in steps:
            if order == "explicit":
                x, v = x + v * s, v + accel(x) * s
            else:
                v = v + accel(x) * s; x = x + v * s
            path.append(x.copy())
    return np.array(path)
T = 3 * 2 * np.pi
f60 = [1/60] * int(T * 60)
rng = np.random.default_rng(1)
f20 = []
t = 0
while t < T:
    dt = 1/20 if rng.random() > 0.03 else 0.35   # 20 fps with occasional hitches
    f20.append(dt); t += dt
fig, ax = plt.subplots(1, 3, figsize=(13, 4.4))
cases = [("Position first (60 fps)", run(f60, "var", "explicit"), "C3"),
         ("Velocity first, raw delta time\n(20 fps + hitches)", run(f20, "var", "semi"), "C1"),
         ("Velocity first, fixed 60 Hz steps\n(same 20 fps + hitches)", run(f20, "fixed", "semi"), "C2")]
for a, (title, p, c) in zip(ax, cases):
    a.add_patch(Circle((0, 0), 1, fill=False, ls="--", color="gray"))
    a.plot(p[:, 0], p[:, 1], color=c, lw=1)
    a.plot(0, 0, "ko")
    r = np.linalg.norm(p, axis=1)
    a.set_title(f"{title}\nradius {r.min():.2f} to {r.max():.2f}")
    a.set_aspect("equal"); a.set_xlim(-2.2, 2.2); a.set_ylim(-2.2, 2.2); a.set_xticks([]); a.set_yticks([])
fig.suptitle("A ball orbiting the centre for 3 laps (dashed = correct orbit)", y=1.06)
save(fig, "orbit.png")
print("orbit radii:", [(round(np.linalg.norm(p,axis=1).min(),3), round(np.linalg.norm(p,axis=1).max(),3)) for _,p,_ in cases])

# ---------- 2. constraint diagrams ----------
fig, ax = plt.subplots(1, 3, figsize=(13, 4.4))
a = ax[0]
p0, p1 = np.array([0, 2.0]), np.array([0, 0.2])
a.plot(*zip(p0, p1), color="gray", lw=2)
a.add_patch(Circle(p0, 0.12, color="C3")); a.add_patch(Circle(p1, 0.12, color="C0"))
a.annotate("", xy=(0, 0.8), xytext=(0, 0.25), arrowprops=dict(arrowstyle="->", lw=2, color="C0"))
a.plot([0.6, 0.6], [2.0, 0.8], color="C2", lw=2); a.text(0.7, 1.35, "rest length", color="C2")
a.text(0.2, 2.05, "fixed: w = 1/mass = 0\n(gets 0% of the fix)", fontsize=10)
a.text(0.2, 0.0, "free: w = 1\n(gets 100% of the fix)", fontsize=10)
a.set_title("(a) Distance constraint\nfix shared by inverse mass w")
a.set_xlim(-1, 2.5); a.set_ylim(-0.6, 2.6); a.set_aspect("equal"); a.axis("off")
a = ax[1]
c = np.array([0, 0])
a.add_patch(Circle(c, 0.6, color="C2", alpha=0.25)); a.add_patch(Circle(c, 1.4, fill=False, color="C1", lw=2)); a.add_patch(Circle(c, 2.0, fill=False, color="C3", lw=2))
a.plot(0, 0, "k+", ms=12); a.text(0.08, -0.25, "reference\n(skinned pose)", fontsize=9)
a.text(-0.5, 0.25, "free", color="C2"); a.text(-1.2, 1.25, "pulled back", color="C1"); a.text(-1.4, 1.95, "clamped", color="C3")
a.set_title("(b) Shape matching\nthree zones around the reference")
a.set_xlim(-2.3, 2.3); a.set_ylim(-2.3, 2.3); a.set_aspect("equal"); a.axis("off")
a = ax[2]
xs = np.linspace(-1, 1, 5); ys = np.linspace(0, -2, 6)
X, Y = np.meshgrid(xs, ys)
for i in range(len(ys)): a.plot(X[i], Y[i], color="lightgray")
for j in range(len(xs)): a.plot(X[:, j], Y[:, j], color="lightgray")
for i in range(1, len(ys)):
    for j in range(len(xs)):
        a.plot([X[i, j], X[0, j]], [Y[i, j], Y[0, j]] if True else None, color="C3", lw=0.6, alpha=0.6)
a.plot(X[0], Y[0], "o", color="C3", ms=9); a.plot(X[1:].ravel(), Y[1:].ravel(), "o", color="C0", ms=5)
a.set_title("(c) Long range attachment\nevery free particle tied to nearest fixed one")
a.set_aspect("equal"); a.axis("off")
save(fig, "constraints.png")

# ---------- 3. long range attachment: stretch test ----------
def hang(lra, iters=1, sub=4, secs=3.0, comp=1e-4):
    nx, ny, sp = 11, 21, 0.05     # 0.5 m wide, 1.0 m long curtain
    P = np.array([[i * sp, -j * sp] for j in range(ny) for i in range(nx)], float)
    W = np.ones(len(P)); W[:nx] = 0
    idx = lambda i, j: j * nx + i
    C = []
    for j in range(ny):
        for i in range(nx):
            if i + 1 < nx: C.append((idx(i, j), idx(i + 1, j)))
            if j + 1 < ny: C.append((idx(i, j), idx(i, j + 1)))
            if i + 1 < nx and j + 1 < ny: C.append((idx(i, j), idx(i + 1, j + 1))); C.append((idx(i + 1, j), idx(i, j + 1)))
    C = np.array(C); R = np.linalg.norm(P[C[:, 0]] - P[C[:, 1]], axis=1)
    anchor = np.array([k % nx for k in range(len(P))]); Ra = np.linalg.norm(P - P[anchor], axis=1)
    X = P.copy(); V = np.zeros_like(P); g = np.array([0, -9.8]); h = 1 / 60 / sub
    for _ in range(int(secs * 60 * sub)):
        Xp = X.copy(); V = V + g * h * (W[:, None] > 0); X = X + V * h
        for _ in range(iters):
            for (a_, b_), r in zip(C, R):
                d = X[a_] - X[b_]; L = np.linalg.norm(d); wsum = W[a_] + W[b_]
                if wsum == 0 or L == 0: continue
                lam = (L - r) / (wsum + comp / h**2); n = d / L
                X[a_] -= W[a_] * lam * n; X[b_] += W[b_] * lam * n
            if lra:
                d = X - X[anchor]; L = np.linalg.norm(d, axis=1); over = (L > Ra) & (W > 0)
                X[over] = X[anchor][over] + d[over] / L[over, None] * Ra[over, None]
        V = (X - Xp) / h * 0.995
    return X, nx, ny
fig, ax = plt.subplots(1, 2, figsize=(9, 5.2), sharey=True)
res = {}
for a, lra in zip(ax, [False, True]):
    X, nx, ny = hang(lra)
    G = X.reshape(ny, nx, 2)
    for j in range(ny): a.plot(G[j, :, 0], G[j, :, 1], color="C0", lw=0.6)
    for i in range(nx): a.plot(G[:, i, 0], G[:, i, 1], color="C0", lw=0.6)
    a.axhline(-1.0, color="C3", ls="--"); a.text(0.52, -0.98, "rest length 1.0 m", color="C3", fontsize=9)
    bottom = -G[-1, :, 1].mean(); res[lra] = bottom
    a.set_title(f"{'With' if lra else 'Without'} long range attachment\nlength after 3 s: {bottom:.2f} m")
    a.set_aspect("equal"); a.set_xlim(-0.1, 0.9); a.set_xticks([])
fig.suptitle("Soft cloth, 1 solver iteration, 4 substeps at 60 fps", y=1.03)
save(fig, "lra_stretch.png")
print("lra bottom:", res)

# ---------- 4. air mesh (2D): a sparse loop of cloth around a moving body ----------
def ring_test(airmesh, N=8, R=1.0, rc=0.3, speed=0.06, frames=60, iters=4):
    th = np.linspace(0, 2 * np.pi, N, endpoint=False) + np.pi / N
    X = np.c_[R * np.cos(th), R * np.sin(th)]          # counter-clockwise loop (e.g. a skirt hem)
    rest = np.linalg.norm(X - np.roll(X, -1, 0), axis=1); Xp = X.copy(); c = np.zeros(2); hist = []
    for f in range(frames):
        if f < 40: c = c + np.array([speed, 0])        # body (leg) moves right, then stops
        V = (X - Xp) * 0.9; Xp = X.copy(); X = X + V   # Verlet step with a little damping
        for _ in range(iters):
            for k in range(N):                         # distance constraints
                a_, b_ = k, (k + 1) % N; d = X[a_] - X[b_]; L = np.linalg.norm(d); g_ = 0.5 * (L - rest[k]) / L * d
                X[a_] -= g_; X[b_] += g_
            d = X - c; L = np.linalg.norm(d, axis=1); ins = L < rc   # particle collision (both cases)
            X[ins] = c + d[ins] / L[ins, None] * rc
            if airmesh:                                # sparse air mesh: one body point per cloth edge
                for k in range(N):
                    a_, b_ = k, (k + 1) % N; e = X[b_] - X[a_]; n = np.array([e[1], -e[0]]); n /= np.linalg.norm(n)
                    s = c + rc * n                     # furthest body point along the edge normal
                    viol = np.dot(s - X[a_], n)        # > 0 means the "triangle" flipped
                    if viol > 0: X[a_] += viol * n; X[b_] += viol * n
        hist.append((X.copy(), c.copy()))
    ang = np.arctan2(X[:, 1] - c[1], X[:, 0] - c[0]); wnd = np.sum(np.angle(np.exp(1j * (np.roll(ang, -1) - ang)))) / (2 * np.pi)
    return hist, round(wnd, 2)
fig, ax = plt.subplots(2, 3, figsize=(12, 5.6))
for r, am in enumerate([False, True]):
    hist, wnd = ring_test(am)
    print("airmesh" if am else "plain", "body still inside loop (winding):", wnd)
    for i, f in enumerate([12, 25, 59]):
        X, c = hist[f]; Z = np.vstack([X, X[:1]]); a = ax[r, i]
        a.plot(*Z.T, "-o", color="C0", ms=5); a.add_patch(Circle(c, 0.3, color="C3", alpha=0.45))
        a.set_aspect("equal"); a.set_xlim(-1.4, 3.6); a.set_ylim(-1.3, 1.3); a.set_xticks([]); a.set_yticks([])
        if i == 0: a.set_ylabel("Sparse air mesh" if am else "Collision only", fontsize=12)
        a.set_title(f"frame {f + 1}", fontsize=10)
fig.suptitle("8 cloth particles in a loop, a body (red) moving right then stopping")
save(fig, "airmesh_loop.png")

# ---------- 5. layered sparse air mesh (diagram) ----------
fig, a = plt.subplots(figsize=(7, 5.5))
a.add_patch(Circle((0, 0), 1.0, color="C2", alpha=0.3)); a.text(-0.25, -0.05, "body\n(spheres)")
t = np.linspace(0.15 * np.pi, 0.85 * np.pi, 9)
L1 = np.c_[1.35 * np.cos(t), 1.35 * np.sin(t)]; L2 = np.c_[1.75 * np.cos(t), 1.75 * np.sin(t) + 0.05]
a.plot(*L1.T, "-o", color="C0", ms=5, label="layer 1 (dress) particles")
a.plot(*L2.T, "-o", color="C1", ms=5, label="layer 2 (coat) particles")
e0, e1 = L2[4], L2[5]; n = np.array([e1[1] - e0[1], -(e1[0] - e0[0])]); n = -n / np.linalg.norm(n) if n[1] < 0 else n / np.linalg.norm(n)
cand = np.vstack([L1, n * 1.0])
best = cand[np.argmax(cand @ n)]
a.fill([e0[0], e1[0], best[0]], [e0[1], e1[1], best[1]], color="C3", alpha=0.35)
a.annotate("", xy=e0 / 2 + e1 / 2 + 0.35 * n, xytext=e0 / 2 + e1 / 2, arrowprops=dict(arrowstyle="->", color="C3", lw=2))
a.text(*(e0 / 2 + e1 / 2 + 0.38 * n + np.array([0.05, 0])), "coat edge normal", color="C3", fontsize=9)
a.annotate("picked: furthest point\nalong the normal\n(from layer 1 + body)", xy=best, xytext=(-2.3, 0.45), color="C3", fontsize=9, arrowprops=dict(arrowstyle="->", color="C3"))
a.set_aspect("equal"); a.axis("off"); a.legend(loc="lower right", fontsize=9); a.set_ylim(-1.1, 2.4)
a.set_title("Layered sparse air mesh: the coat sees everything below it as a point cloud")
save(fig, "layered_airmesh.png")

# ---------- 6. memory layout ----------
fig, ax = plt.subplots(3, 1, figsize=(11, 4.6))
cols = {"pos": "C0", "prev": "C1", "w": "C2", "col": "C4"}
def row(a, cells, title):
    x = 0
    for lab, col, wdt in cells:
        a.add_patch(Rectangle((x, 0), wdt, 1, facecolor=col, edgecolor="white", alpha=0.8)); a.text(x + wdt / 2, 0.5, lab, ha="center", va="center", fontsize=8, color="white"); x += wdt
    a.set_xlim(0, 24); a.set_ylim(0, 1); a.axis("off"); a.set_title(title, loc="left", fontsize=10)
row(ax[0], [(l, cols[k], 1.5) for _ in range(4) for l, k in [("pos", "pos"), ("prev", "prev"), ("w", "w"), ("col", "col")]], "AoS: one struct per particle, a distance constraint drags the whole struct into cache")
row(ax[1], [("pos%d" % i, cols["pos"], 1.5) for i in range(4)] + [("prev%d" % i, cols["prev"], 1.5) for i in range(4)] + [("w%d" % i, cols["w"], 1.5) for i in range(4)] + [("col%d" % i, cols["col"], 1.5) for i in range(4)], "SoA: one array per property, read only what the constraint needs")
row(ax[2], [("gather", "gray", 3)] + [("lane%d" % i, "C3", 1.2) for i in range(8)] + [("scatter", "gray", 3)] + [("", "white", 0.01)], "Hybrid (what they shipped): SoA storage, gather a batch into AVX registers, solve 8 at once, scatter back")
save(fig, "memory_layout.png")
print("done")
