"""Horizon culling for grass: reimplementation + ground-truth check.
terrain: 512x512 heightmap, 1 m cells. camera eye = ground + EYE.
horizon table: K azimuth bins x S distance steps (running max of slope).
blade hidden if tip slope < running max slope of terrain before it.
ground truth: per-blade ray march (0.5 m steps) eye -> tip against bilinear heightmap.
"""
import numpy as np, time, json, sys

N = 512
rng = np.random.default_rng(7)

def fbm(seed, amp, wl):
    r = np.random.default_rng(seed)
    k = np.fft.fftfreq(N)
    kx, ky = np.meshgrid(k, k)
    kk = np.sqrt(kx**2 + ky**2); kk[0, 0] = 1
    spec = (r.normal(size=(N, N)) + 1j * r.normal(size=(N, N))) * kk**-2.0
    spec *= np.exp(-(kk * wl / 6) ** 2 * 0)  # keep shape
    spec[kk < 1.0 / wl / 4] *= 0.3
    spec[0, 0] = 0
    h = np.real(np.fft.ifft2(spec))
    h = (h - h.mean()) / h.std()
    return h * amp

def bilinear(H, x, y):
    x = np.clip(x, 0, N - 1.001); y = np.clip(y, 0, N - 1.001)
    x0 = x.astype(np.int32); y0 = y.astype(np.int32)
    fx = x - x0; fy = y - y0
    a = H[y0, x0]; b = H[y0, x0 + 1]; c = H[y0 + 1, x0]; d = H[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

def make_grass(n, seed=3):
    r = np.random.default_rng(seed)
    m = fbm(seed + 100, 1, 64)
    pts = []
    while sum(len(p) for p in pts) < n:
        x = r.uniform(0, N - 1, n); y = r.uniform(0, N - 1, n)
        keep = bilinear(m, x, y) > 0.35
        pts.append(np.stack([x[keep], y[keep]], 1))
    p = np.concatenate(pts)[:n]
    return p[:, 0], p[:, 1]

BLADE = 0.7

def horizon_table(H, cx, cy, ez, K, S, step=1.0):
    az = (np.arange(K) + 0.5) / K * 2 * np.pi
    d = (np.arange(S) + 1) * step
    X = cx + np.cos(az)[:, None] * d[None]
    Y = cy + np.sin(az)[:, None] * d[None]
    inside = (X >= 0) & (X <= N - 1) & (Y >= 0) & (Y <= N - 1)
    h = bilinear(H, X, Y)
    slope = np.where(inside, (h - ez) / d[None], -np.inf)
    return np.maximum.accumulate(slope, axis=1)  # K x S

def cull(H, cx, cy, ez, bx, by, K, S=760, step=1.0, conservative=False):
    tab = horizon_table(H, cx, cy, ez, K, S, step)
    dx = bx - cx; dy = by - cy
    dist = np.hypot(dx, dy)
    tipz = bilinear(H, bx, by) + BLADE
    tslope = (tipz - ez) / np.maximum(dist, 1e-3)
    a = np.mod(np.arctan2(dy, dx), 2 * np.pi)
    ki = np.minimum((a / (2 * np.pi) * K).astype(int), K - 1)
    si = np.floor(dist / step).astype(int) - 2  # terrain strictly before the blade (1 m margin)
    ok = si >= 0
    si = np.clip(si, 0, S - 1)
    hm = tab[ki, si]
    if conservative:  # blade must be hidden in both neighbouring bins too
        hm = np.minimum(hm, np.minimum(tab[(ki - 1) % K, si], tab[(ki + 1) % K, si]))
    return ok & (tslope < hm)

def truth(H, cx, cy, ez, bx, by, step=0.5, chunk=40000):
    hidden = np.zeros(len(bx), bool)
    tipz = bilinear(H, bx, by) + BLADE
    for s in range(0, len(bx), chunk):
        x1 = bx[s:s+chunk]; y1 = by[s:s+chunk]; z1 = tipz[s:s+chunk]
        dist = np.hypot(x1 - cx, y1 - cy)
        nst = int(dist.max() / step) + 1
        hid = np.zeros(len(x1), bool)
        for i in range(1, nst):
            t = i * step / np.maximum(dist, 1e-3)
            act = t < 1 - 1.0 / np.maximum(dist, 1e-3)  # stop 1 m before blade
            if not act.any():
                break
            px = cx + (x1 - cx) * t; py = cy + (y1 - cy) * t
            pz = ez + (z1 - ez) * t
            hid |= act & (bilinear(H, px, py) > pz)
        hidden[s:s+chunk] = hid
    return hidden

if __name__ == "__main__":
    out = {}
    bx, by = make_grass(400_000)
    terrains = {"flat": np.zeros((N, N)), "gentle": fbm(11, 3, 128), "hilly": fbm(11, 12, 128)}
    np.save("terrain_hilly.npy", terrains["hilly"]); np.save("blades.npy", np.stack([bx, by]))
    cx, cy = 256.0, 256.0
    for tn, H in terrains.items():
        for eye in [1.7, 5, 20, 80]:
            ez = bilinear(H, np.array([cx]), np.array([cy]))[0] + eye
            t0 = time.perf_counter(); gt = truth(H, cx, cy, ez, bx, by); tg = time.perf_counter() - t0
            row = {"truth_hidden": int(gt.sum()), "truth_ms": round(tg * 1000)}
            for K in [64, 256, 1024]:
                for cons in [False, True]:
                    t0 = time.perf_counter(); c = cull(H, cx, cy, ez, bx, by, K, conservative=cons); tc = time.perf_counter() - t0
                    t0 = time.perf_counter(); horizon_table(H, cx, cy, ez, K, 760); th = time.perf_counter() - t0
                    row[f"K{K}{'c' if cons else ''}"] = {
                        "culled": int(c.sum()),
                        "false_cull": int((c & ~gt).sum()),
                        "missed": int((~c & gt).sum()),
                        "table_ms": round(th * 1000, 2), "total_ms": round(tc * 1000, 1)}
            out[f"{tn}_eye{eye}"] = row
            print(tn, eye, row["truth_hidden"], row["K256"], row["K256c"], flush=True)
    json.dump(out, open("results.json", "w"), indent=1)
