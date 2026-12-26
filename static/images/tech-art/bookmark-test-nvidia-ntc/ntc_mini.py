"""Mini re-implementation of an NVIDIA NTC-style neural material compressor vs BCn.

Structure follows the NTC paper (Vaidyanathan et al. 2023, "Random-Access Neural
Compression of Material Textures") and the RTXNTC SDK docs:
  - one pair of latent grids: high-res G0 and low-res G1, features quantized (QAT)
  - G0 read as an un-interpolated 2x2 neighbourhood (4 corners concatenated),
    G1 read with bilinear filtering, plus a small positional encoding
  - tiny MLP (2 hidden layers of 64, ReLU) decodes ALL channels of the material
Only the top mip level is coded (like the SDK README's size table).
usage: ntc_mini.py TEXDIR OUTDIR N ITERS
"""
import json, sys, time, os
import numpy as np
from PIL import Image
import etcpak, texture2ddecoder as t2d
import jax, jax.numpy as jnp

SRC, OUT = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 2048
ITERS = int(sys.argv[4]) if len(sys.argv) > 4 else 6000
ONLY = sys.argv[5].split(",") if len(sys.argv) > 5 else None
os.makedirs(OUT, exist_ok=True)
logp = f"{OUT}/result.json"
log = json.load(open(logp)) if os.path.exists(logp) else {}

def load(name, n=N):
    im = Image.open(os.path.join(SRC, name)).convert("RGB")
    if im.size[0] != n:
        im = im.resize((n, n), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255.0

def material(n):
    alb = load("Default_albedo.jpg", n); nor = load("Default_normal.jpg", n)
    mr = load("Default_metalRoughness.jpg", n); ao = load("Default_AO.jpg", n)
    arm = np.stack([ao[..., 0], mr[..., 1], mr[..., 2]], -1)  # AO, rough, metal
    return np.concatenate([alb, nor, arm], -1)

REF = material(N)

# ---------- BCn baseline: BC7 albedo + BC5 normal + BC7 ARM (24 bits/texel, 12 MB at 2K) ----------
def rgba(x):
    n = x.shape[0]
    a = np.ones((n, n, 4), np.uint8) * 255
    a[..., :3] = (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)
    return a.tobytes()

def bgra2rgb(b, n):
    return np.frombuffer(b, np.uint8).reshape(n, n, 4).astype(np.float32)[..., [2, 1, 0]] / 255

def bcn(mat):
    n = mat.shape[0]
    t0 = time.time()
    c_alb = etcpak.compress_bc7(rgba(mat[..., 0:3]), n, n, None)
    c_nor = etcpak.compress_bc5(rgba(mat[..., 3:6]), n, n)
    c_arm = etcpak.compress_bc7(rgba(mat[..., 6:9]), n, n, None)
    alb = bgra2rgb(t2d.decode_bc7(c_alb, n, n), n)
    rg = bgra2rgb(t2d.decode_bc5(c_nor, n, n), n)[..., :2]
    xy = rg * 2 - 1
    z = np.sqrt(np.clip(1 - (xy ** 2).sum(-1), 0, 1))
    nor = np.concatenate([rg, (z * 0.5 + 0.5)[..., None]], -1)
    arm = bgra2rgb(t2d.decode_bc7(c_arm, n, n), n)
    return np.concatenate([alb, nor, arm], -1), len(c_alb) + len(c_nor) + len(c_arm), time.time() - t0

def upsample(x, n):
    return np.stack([np.asarray(Image.fromarray(x[..., c]).resize((n, n), Image.BILINEAR)) for c in range(x.shape[-1])], -1)

# ---------- NTC-style model ----------
HID = 64
NPE = 12

def tri(x):
    return jnp.abs(2 * (x - jnp.floor(x + 0.5)))

def gather_g0(g, gx, gy):
    h = g.shape[0]
    x0 = jnp.floor(gx).astype(jnp.int32); y0 = jnp.floor(gy).astype(jnp.int32)
    xs = [jnp.clip(x0, 0, h - 1), jnp.clip(x0 + 1, 0, h - 1)]
    ys = [jnp.clip(y0, 0, h - 1), jnp.clip(y0 + 1, 0, h - 1)]
    return jnp.concatenate([g[ys[j], xs[i]] for j in range(2) for i in range(2)], -1)

def bilinear(g, gx, gy):
    h = g.shape[0]
    x0 = jnp.floor(gx); y0 = jnp.floor(gy)
    fx = (gx - x0)[:, None]; fy = (gy - y0)[:, None]
    x0 = x0.astype(jnp.int32); y0 = y0.astype(jnp.int32)
    x1 = jnp.clip(x0 + 1, 0, h - 1); y1 = jnp.clip(y0 + 1, 0, h - 1)
    x0 = jnp.clip(x0, 0, h - 1); y0 = jnp.clip(y0, 0, h - 1)
    return (g[y0, x0] * (1 - fx) + g[y0, x1] * fx) * (1 - fy) + (g[y1, x0] * (1 - fx) + g[y1, x1] * fx) * fy

def quant(g, bits, mode, key):
    L = 2 ** bits - 1
    if mode == "noise":   # soft phase: uniform noise of one step (QAT warm-up)
        return g + (jax.random.uniform(key, g.shape) - 0.5) / L
    if mode == "hard":    # straight-through rounding
        return g + jax.lax.stop_gradient(jnp.round(g * L) / L - g)
    return g

def decode(p, cfg, ix, iy, mode="hard", key=None):
    r0, r1 = cfg["r0"], cfg["r1"]
    k0, k1 = (jax.random.split(key) if key is not None else (None, None))
    g0 = quant(p["g0"], cfg["b0"], mode, k0)
    g1 = quant(p["g1"], cfg["b1"], mode, k1)
    gx0 = (ix + 0.5) / r0 - 0.5; gy0 = (iy + 0.5) / r0 - 0.5
    gx1 = (ix + 0.5) / r1 - 0.5; gy1 = (iy + 0.5) / r1 - 0.5
    f0 = gather_g0(g0, gx0, gy0)
    f1 = bilinear(g1, gx1, gy1)
    fx = gx0 - jnp.floor(gx0); fy = gy0 - jnp.floor(gy0)
    pe = [fx, fy] + [tri((ix + 0.5) / 2 ** k) for k in range(1, 6)] + [tri((iy + 0.5) / 2 ** k) for k in range(1, 6)]
    h = jnp.concatenate([f0 * 2 - 1, f1 * 2 - 1, jnp.stack(pe, -1)], -1)
    for i, (w, b) in enumerate(p["mlp"]):
        h = h @ w + b
        if i < len(p["mlp"]) - 1:
            h = jax.nn.relu(h)
    return h

def pca_init(r, c, which):
    """Encoder-style start: PCA of the r x r block-averaged material (all 9 channels), mapped to [0,1].
    G0 gets the leading components, G1 the next ones (it is bilinear-filtered, coarse)."""
    n = N // r
    x = REF.reshape(n, r, n, r, 9).mean((1, 3)).reshape(-1, 9)
    if r > 1:  # include local variation so 9 < c works
        x = np.concatenate([x, REF.reshape(n, r, n, r, 9).std((1, 3)).reshape(-1, 9)], -1)
    x = x - x.mean(0)
    u, sv, vt = np.linalg.svd(x[::7], full_matrices=False)
    comp = vt[which * 0: which * 0 + c] if which == 0 else vt[:c]
    z = x @ comp.T
    lo, hi = np.percentile(z, 1, 0), np.percentile(z, 99, 0)
    z = np.clip((z - lo) / (hi - lo + 1e-6), 0, 1)
    return jnp.asarray(z.reshape(n, n, c).astype(np.float32))

def init(key, cfg):
    ks = jax.random.split(key, 6)
    p = {"g0": pca_init(cfg["r0"], cfg["c0"], 0), "g1": pca_init(cfg["r1"], cfg["c1"], 1)}
    dims = [4 * cfg["c0"] + cfg["c1"] + NPE, HID, HID, 9]
    p["mlp"] = [(jax.random.normal(ks[2 + i], (dims[i], dims[i + 1])) * np.sqrt(2 / dims[i]), jnp.zeros(dims[i + 1]))
                for i in range(3)]
    return p, dims

def bpp(cfg, dims):
    lat = cfg["c0"] * cfg["b0"] / cfg["r0"] ** 2 + cfg["c1"] * cfg["b1"] / cfg["r1"] ** 2
    mlp_params = sum(dims[i] * dims[i + 1] + dims[i + 1] for i in range(3))
    return lat, mlp_params

REFj = jnp.asarray(REF)
BATCH = 1 << 16
QON = os.environ.get("QON", "1") == "1"; QSWITCH = float(os.environ.get("QSWITCH", 0.7))
LR0 = float(os.environ.get("LR0", 0.005)); LATM = float(os.environ.get("LATM", 2))

def run(name, cfg):
    t0 = time.time()
    p, dims = init(jax.random.PRNGKey(0), cfg)
    lat_bpp, mlp_params = bpp(cfg, dims)

    def loss_fn(p, ix, iy, mode, key):
        return jnp.mean((decode(p, cfg, ix, iy, mode, key) - REFj[iy, ix]) ** 2)

    def make(mode):
        def step(p, m, s, it, lr, key):
            k1, k2, k3 = jax.random.split(key, 3)
            iy = jax.random.randint(k1, (BATCH,), 0, N)
            ix = jax.random.randint(k2, (BATCH,), 0, N)
            l, g = jax.value_and_grad(loss_fn)(p, ix, iy, mode, k3)
            m = jax.tree_util.tree_map(lambda m, g: 0.9 * m + 0.1 * g, m, g)
            s = jax.tree_util.tree_map(lambda s, g: 0.999 * s + 0.001 * g * g, s, g)
            c1 = 1 - 0.9 ** it; c2 = 1 - 0.999 ** it
            def upd(path_lr):
                return lambda p, m, s: p - path_lr * (m / c1) / (jnp.sqrt(s / c2) + 1e-8)
            q = {"g0": jnp.clip(upd(lr * LATM)(p["g0"], m["g0"], s["g0"]), 0, 1),
                 "g1": jnp.clip(upd(lr * LATM)(p["g1"], m["g1"], s["g1"]), 0, 1),
                 "mlp": jax.tree_util.tree_map(upd(lr), p["mlp"], m["mlp"], s["mlp"])}
            return q, m, s, l
        return jax.jit(step)

    m = jax.tree_util.tree_map(jnp.zeros_like, p); s = jax.tree_util.tree_map(jnp.zeros_like, p)
    st_noise, st_hard, st_none = make("noise"), make("hard"), make("none")
    key = jax.random.PRNGKey(1); curve = []
    for it in range(1, ITERS + 1):
        key, sk = jax.random.split(key)
        lr = LR0 * (0.03 ** (it / ITERS))
        stp = (st_noise if it < ITERS * QSWITCH else st_hard) if QON else st_none
        p, m, s, l = stp(p, m, s, it, lr, sk)
        if it % 250 == 0:
            curve.append([it, float(l)]); print(name, it, round(float(l), 6), round(time.time() - t0), flush=True)
    # final: hard-quantize latents to integers (what would be stored)
    L0, L1 = 2 ** cfg["b0"] - 1, 2 ** cfg["b1"] - 1
    p["g0"] = jnp.round(p["g0"] * L0) / L0; p["g1"] = jnp.round(p["g1"] * L1) / L1
    dec = jax.jit(lambda p, ix, iy: decode(p, cfg, ix, iy, "none"))
    ys, xs = np.mgrid[0:N, 0:N]; xs = xs.ravel(); ys = ys.ravel()
    out = np.zeros((N * N, 9), np.float32)
    for i in range(0, N * N, 1 << 18):
        out[i:i + (1 << 18)] = np.asarray(dec(p, xs[i:i + (1 << 18)], ys[i:i + (1 << 18)]))
    rec = np.clip(out.reshape(N, N, 9), 0, 1)
    np.savez_compressed(f"{OUT}/{name}_latents.npz", g0=np.asarray(p["g0"]), g1=np.asarray(p["g1"]))
    macs = sum(dims[i] * dims[i + 1] for i in range(3))
    log[name] = {"cfg": cfg, "latent_bpp": lat_bpp, "mlp_params": mlp_params,
                 "bytes": N * N * lat_bpp / 8 + mlp_params * 2,
                 "bpp_total": lat_bpp + mlp_params * 16 / (N * N),
                 "macs_per_px": macs, "train_s": round(time.time() - t0, 1), "curve": curve}
    return rec

def psnr(a, b):
    return float(10 * np.log10(1 / np.mean((a - b) ** 2)))

def nangle(a, b):
    na = a * 2 - 1; nb = b * 2 - 1
    na /= np.linalg.norm(na, axis=-1, keepdims=True) + 1e-6
    nb /= np.linalg.norm(nb, axis=-1, keepdims=True) + 1e-6
    ang = np.degrees(np.arccos(np.clip((na * nb).sum(-1), -1, 1)))
    return float(ang.mean()), float(np.percentile(ang, 99))

def metrics(rec, ref=REF):
    return {"all_psnr": psnr(rec, ref),
            "albedo_psnr": psnr(rec[..., 0:3], ref[..., 0:3]),
            "normal_deg_mean_p99": nangle(rec[..., 3:6], ref[..., 3:6]),
            "ao_psnr": psnr(rec[..., 6], ref[..., 6]),
            "rough_psnr": psnr(rec[..., 7], ref[..., 7]),
            "metal_psnr": psnr(rec[..., 8], ref[..., 8])}

if not ONLY or "bc" in ONLY:
    BC, nb, secs = bcn(REF)
    log["bc"] = {"bytes": nb, "bpp": nb * 8 / (N * N), "encode_s": round(secs, 1), "metrics": metrics(BC)}
    np.save(f"{OUT}/bc.npy", BC.astype(np.float16))
    # "16x texels" scenario: BC at 1/4 resolution (1/16 texels), shown on the full-res surface
    n4 = N // 4
    BCs, nb4, _ = bcn(material(n4))
    BCup = upsample(BCs, N)
    log["bc_quarter"] = {"bytes": nb4, "bpp_vs_full": nb4 * 8 / (N * N), "metrics": metrics(BCup)}
    np.save(f"{OUT}/bc_quarter.npy", BCup.astype(np.float16))
    np.save(f"{OUT}/ref.npy", REF.astype(np.float16))
    json.dump(log, open(logp, "w"), indent=1)

CFGS = {
    "ntc_5bpp": {"r0": 2, "c0": 8, "b0": 2, "r1": 4, "c1": 4, "b1": 4},
    "ntc_2bpp": {"r0": 2, "c0": 4, "b0": 2, "r1": 4, "c1": 4, "b1": 2},
    "ntc_1bpp": {"r0": 4, "c0": 6, "b0": 2, "r1": 8, "c1": 4, "b1": 4},
}
for name, cfg in CFGS.items():
    if ONLY and name not in ONLY:
        continue
    rec = run(name, cfg)
    log[name]["metrics"] = metrics(rec)
    np.save(f"{OUT}/{name}.npy", rec.astype(np.float16))
    json.dump(log, open(logp, "w"), indent=1)
    print(name, json.dumps(log[name]["metrics"]), flush=True)
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "curve"} for k, v in log.items()}, indent=1))
