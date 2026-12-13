"""2D fluid billboard vs 3D fluid volume: cost + view-angle test.

Stable-fluids style solver (semi-Lagrangian advection, buoyancy,
vorticity-free, Jacobi pressure). Same code path for 2D and 3D.
"""
import sys, time, json
import numpy as np
from PIL import Image

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
rng = np.random.default_rng(7)


def interp(f, coords):
    """N-linear sample of f at fractional coords (list of arrays), clamped."""
    nd = f.ndim
    idx0, w = [], []
    for a in range(nd):
        c = np.clip(coords[a], 0, f.shape[a] - 1.001)
        i0 = np.floor(c).astype(np.int32)
        idx0.append(i0)
        w.append(c - i0)
    out = np.zeros(coords[0].shape, np.float32)
    for corner in range(1 << nd):
        idx, wt = [], 1.0
        for a in range(nd):
            b = (corner >> a) & 1
            idx.append(idx0[a] + b)
            wt = wt * (w[a] if b else (1 - w[a]))
        out += wt * f[tuple(idx)]
    return out


def advect(f, vel, grid):
    coords = [grid[a] - vel[a] for a in range(len(vel))]
    return interp(f, coords)


def divergence(vel):
    d = np.zeros_like(vel[0])
    for a, v in enumerate(vel):
        d += (np.roll(v, -1, a) - np.roll(v, 1, a)) * 0.5
    return d


def project(vel, iters=30):
    div = divergence(vel)
    p = np.zeros_like(div)
    nd = len(vel)
    for _ in range(iters):
        s = np.zeros_like(p)
        for a in range(nd):
            s += np.roll(p, 1, a) + np.roll(p, -1, a)
        p = (s - div) / (2 * nd)
    for a in range(nd):
        vel[a] = vel[a] - (np.roll(p, -1, a) - np.roll(p, 1, a)) * 0.5
        # closed box
        sl = [slice(None)] * nd
        sl[a] = 0; vel[a][tuple(sl)] = 0
        sl[a] = -1; vel[a][tuple(sl)] = 0
    return vel


class Fluid:
    """axis 0 = up (y). 2D: (y, x). 3D: (y, x, z)."""

    def __init__(self, shape):
        self.shape = shape
        self.nd = len(shape)
        self.grid = np.meshgrid(*[np.arange(n, dtype=np.float32) for n in shape], indexing="ij")
        self.vel = [np.zeros(shape, np.float32) for _ in shape]
        self.den = np.zeros(shape, np.float32)
        self.tmp = np.zeros(shape, np.float32)

    def emit(self, center, radius, push):
        d2 = sum((self.grid[a] - center[a]) ** 2 for a in range(self.nd))
        m = np.exp(-d2 / (radius ** 2)).astype(np.float32)
        self.den += m * 0.6
        self.tmp += m * 1.0
        for a in range(self.nd):
            self.vel[a] += m * push[a]

    def step(self):
        # buoyancy along axis 0
        self.vel[0] += 0.08 * self.tmp
        self.vel = [advect(v, self.vel, self.grid) for v in self.vel]
        self.vel = project(self.vel)
        self.den = advect(self.den, self.vel, self.grid) * 0.985
        self.tmp = advect(self.tmp, self.vel, self.grid) * 0.96


def time_steps(shape, n):
    f = Fluid(shape)
    c = [shape[0] * 0.15] + [s / 2 for s in shape[1:]]
    for _ in range(3):
        f.emit(c, shape[0] * 0.05, [0.3] + [0] * (len(shape) - 1)); f.step()
    t = time.perf_counter()
    for _ in range(n):
        f.emit(c, shape[0] * 0.05, [0.3] + [0] * (len(shape) - 1)); f.step()
    return (time.perf_counter() - t) / n * 1000


def to_img(a, gain=1.0):
    """fire-ish colormap, y axis up."""
    v = np.clip(a * gain, 0, 1)
    r = np.clip(v * 2.2, 0, 1); g = np.clip(v * 2.2 - 0.7, 0, 1); b = np.clip(v * 2.2 - 1.5, 0, 1)
    rgb = (np.stack([r, g, b], -1) * 255).astype(np.uint8)
    return rgb[::-1]


def render_vol(den, axis):
    """emission-absorption integral along axis (toward viewer at +end)."""
    d = np.moveaxis(den, axis, -1)
    trans = np.exp(-0.06 * np.cumsum(d[..., ::-1], -1))  # from viewer inward
    return (d[..., ::-1] * trans).sum(-1) * 0.06


def iou(a, b, th):
    A, B = a > th, b > th
    return (A & B).sum() / max((A | B).sum(), 1)


def main():
    res = {}
    # ---- A. cost ----
    cost = {}
    for n in (() if __import__('os').environ.get('SKIP_COST') else (64, 128)):
        t2 = time_steps((n, n), 20)
        t3 = time_steps((n, n, n), 3 if n == 64 else 1)
        cost[n] = dict(cells2d=n * n, cells3d=n ** 3, ms2d=round(t2, 2), ms3d=round(t3, 1),
                       ratio=round(t3 / t2, 1),
                       mem2d_kb=round(n * n * 5 * 4 / 1024, 1),
                       mem3d_mb=round(n ** 3 * 6 * 4 / 1024 / 1024, 1))
        print("cost", n, cost[n], flush=True)
    res["cost"] = cost

    # ---- B. same flame, 3D sim, seen from front / side / top ----
    N = 64
    f3 = Fluid((N, N, N))
    swirl_t = 0
    for i in range(140):
        # emitter wobbles in x and z so the plume has a real 3D shape
        cx = N / 2 + 6 * np.sin(i * 0.11)
        cz = N / 2 + 6 * np.sin(i * 0.07 + 1.3)
        f3.emit([6, cx, cz], 3.0, [0.4, 0.15 * np.cos(i * 0.11), 0.12 * np.cos(i * 0.07 + 1.3)])
        f3.step()
    front = render_vol(f3.den, 2)   # look along z -> image (y, x)
    side = render_vol(f3.den, 1)    # look along x -> image (y, z)
    top = render_vol(f3.den, 0)     # look down y  -> image (x, z)
    th = 0.25 * front.max()
    res["view3d"] = dict(iou_front_side=round(float(iou(front, side, th)), 2))

    # ---- 2D sim (billboard) with the same emitter, x motion only ----
    f2 = Fluid((N, N))
    frames = []
    for i in range(140):
        cx = N / 2 + 6 * np.sin(i * 0.11)
        f2.emit([6, cx], 3.0, [0.4, 0.15 * np.cos(i * 0.11)])
        f2.step()
        if i % 2 == 0:
            frames.append(f2.den.copy())
    bb = f2.den * 0.6
    res["view2d"] = dict(iou_front_side=1.0, note="spherical billboard shows the same image from every angle")

    # ---- figure ----
    from PIL import ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 22)
    fsm = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 18)
    S = 4
    g3 = max(front.max(), side.max()); g2 = bb.max(); g = g2
    def up(a):
        im = Image.fromarray(a); return im.resize((im.width * S, im.height * S), Image.BILINEAR)
    edge = np.zeros((N, N), np.float32)
    edge[N // 2 - 1:N // 2 + 1, :] = bb.max(0)[None, :]
    k3 = 1.3 / g3; k2 = 1.3 / g2
    row3d = [to_img(front, k3), to_img(side, k3), to_img(top.T[::-1], 1.3 / top.max())]
    row_sph = [to_img(bb, k2)] * 3
    row_cyl = [to_img(bb, k2), to_img(bb, k2), to_img(edge, k2)[::-1]]
    W = N * S; pad = 8; lw = 190; th_ = 40
    canvas = Image.new("RGB", (lw + 3 * W + 4 * pad, th_ + 3 * W + 4 * pad), (20, 20, 24))
    d = ImageDraw.Draw(canvas)
    for c, t in enumerate(["정면", "옆(90도)", "위에서"]):
        d.text((lw + pad + c * (W + pad) + W // 2, 22), t, font=font, fill=(235, 235, 235), anchor="mm")
    labels = [("3D 유체", "(진짜 부피)"), ("2D 유체", "(항상 카메라를 봄)"), ("2D 유체", "(세로축만 돌림)")]
    for r, row in enumerate([row3d, row_sph, row_cyl]):
        y0 = th_ + pad + r * (W + pad)
        d.text((lw // 2, y0 + W // 2 - 14), labels[r][0], font=font, fill=(235, 235, 235), anchor="mm")
        d.text((lw // 2, y0 + W // 2 + 16), labels[r][1], font=fsm, fill=(170, 170, 170), anchor="mm")
        for c, img in enumerate(row):
            canvas.paste(up(img), (lw + pad + c * (W + pad), y0))
    canvas.save(f"{OUT}/fluid_views.png")

    # 2D animation (what the technique looks like when it works)
    imgs = [Image.fromarray(to_img(fr * 0.6, 1 / g * 1.6)).resize((N * 5, N * 5), Image.BILINEAR) for fr in frames]
    imgs[0].save(f"{OUT}/fluid2d_anim.gif", save_all=True, append_images=imgs[1:], duration=50, loop=0)

    json.dump(res, open(f"{OUT}/fluid_result.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
