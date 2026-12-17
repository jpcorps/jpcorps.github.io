"""Mini re-implementation of a TSNC-style neural texture set compressor vs BCn.
Latents: 4 RGB surfaces stored as BC1 (like Intel TSNC file format), MLP decoder.
"""
import json, lzma, sys, time, os
import numpy as np
from PIL import Image
import etcpak, texture2ddecoder as t2d
import jax, jax.numpy as jnp

SRC = sys.argv[1]
OUT = sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
ITERS = int(sys.argv[4]) if len(sys.argv) > 4 else 4000
NOISE = float(sys.argv[5]) if len(sys.argv) > 5 else 1/32
os.makedirs(OUT, exist_ok=True)
log = {}

def load(name, mode="RGB"):
    im = Image.open(os.path.join(SRC, name)).convert(mode).resize((N, N), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255.0

alb = load("Default_albedo.jpg")
nor = load("Default_normal.jpg")
mr = load("Default_metalRoughness.jpg")
ao = load("Default_AO.jpg")
arm = np.stack([ao[..., 0], mr[..., 1], mr[..., 2]], -1)  # AO, rough, metal
REF = np.concatenate([alb, nor, arm], -1)  # N,N,9
for nm, im in [("albedo", alb), ("normal", nor), ("arm", arm)]:
    Image.fromarray((im * 255 + 0.5).astype(np.uint8)).save(f"{OUT}/ref_{nm}.png")

# ---------- BCn baseline (BC7 albedo, BC5 normal, BC1 ARM) ----------
def rgba(x):
    a = np.ones((N, N, 4), np.uint8) * 255
    a[..., :3] = (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)
    return a.tobytes()

def bgra2rgb(b):
    d = np.frombuffer(b, np.uint8).reshape(N, N, 4).astype(np.float32) / 255
    return d[..., [2, 1, 0]]

t0 = time.time()
c_alb = etcpak.compress_bc7(rgba(alb), N, N, None)
c_nor = etcpak.compress_bc5(rgba(nor), N, N)
c_arm = etcpak.compress_bc1(rgba(arm), N, N)
bc_alb = bgra2rgb(t2d.decode_bc7(c_alb, N, N))
bc_nor_rg = bgra2rgb(t2d.decode_bc5(c_nor, N, N))[..., :2]
# rebuild normal B from RG like a shader would
xy = bc_nor_rg * 2 - 1
z = np.sqrt(np.clip(1 - (xy ** 2).sum(-1), 0, 1))
bc_nor = np.concatenate([bc_nor_rg, (z * 0.5 + 0.5)[..., None]], -1)
bc_arm = bgra2rgb(t2d.decode_bc1(c_arm, N, N))
BC = np.concatenate([bc_alb, bc_nor, bc_arm], -1)
bc_bytes = len(c_alb) + len(c_nor) + len(c_arm)
log["bc"] = {"bytes": bc_bytes, "encode_s": round(time.time() - t0, 2),
             "lzma": len(lzma.compress(c_alb + c_nor + c_arm))}
raw_bytes = N * N * 4 * 3
log["raw_bytes"] = raw_bytes
log["raw_lzma"] = len(lzma.compress(rgba(alb) + rgba(nor) + rgba(arm)))

# ---------- TSNC-style model ----------
HID = 32
def init(key, factors):
    ks = jax.random.split(key, 8)
    lat = []
    for i, f in enumerate(factors):
        h = N // f
        k1, k2, k3 = jax.random.split(ks[i], 3)
        lat.append({"e0": jax.random.uniform(k1, (h // 4, h // 4, 3), minval=0.3, maxval=0.5),
                    "e1": jax.random.uniform(k2, (h // 4, h // 4, 3), minval=0.5, maxval=0.7),
                    "t": jax.random.uniform(k3, (h, h, 1))})
    dims = [12, HID, HID, 9]
    mlp = []
    for i in range(3):
        w = jax.random.normal(ks[4 + i], (dims[i], dims[i + 1])) * np.sqrt(2 / dims[i])
        mlp.append((w, jnp.zeros(dims[i + 1])))
    return {"lat": lat, "mlp": mlp}

def bilinear(img, u, v):
    h, w = img.shape[:2]
    x = u * w - 0.5; y = v * h - 0.5
    x0 = jnp.floor(x); y0 = jnp.floor(y)
    fx = (x - x0)[:, None]; fy = (y - y0)[:, None]
    x0 = x0.astype(jnp.int32); y0 = y0.astype(jnp.int32)
    x1 = jnp.clip(x0 + 1, 0, w - 1); y1 = jnp.clip(y0 + 1, 0, h - 1)
    x0 = jnp.clip(x0, 0, w - 1); y0 = jnp.clip(y0, 0, h - 1)
    a = img[y0, x0]; b = img[y0, x1]; c = img[y1, x0]; d = img[y1, x1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

def ste(x, q):
    return x + jax.lax.stop_gradient(q - x)

Q565 = jnp.array([31.0, 63.0, 31.0])
def bc1_texels(L, hard=True):
    e0, e1, t = L["e0"], L["e1"], L["t"]
    if hard:
        e0 = ste(e0, jnp.round(e0 * Q565) / Q565)
        e1 = ste(e1, jnp.round(e1 * Q565) / Q565)
        t = ste(t, jnp.round(t * 3) / 3)
    E0 = jnp.repeat(jnp.repeat(e0, 4, 0), 4, 1)
    E1 = jnp.repeat(jnp.repeat(e1, 4, 0), 4, 1)
    return E0 + t * (E1 - E0)

def decode(p, u, v, lat=None, hard=True):
    lat = [bc1_texels(L, hard) for L in p["lat"]] if lat is None else lat
    h = jnp.concatenate([bilinear(l, u, v) for l in lat], -1) * 2 - 1
    for i, (w, b) in enumerate(p["mlp"]):
        h = h @ w + b
        if i < 2:
            h = jax.nn.relu(h)
    return h

REFj = jnp.asarray(REF)
def loss_fn(p, key, u, v, iy, ix, noise):
    pred = decode(p, u, v, None, hard=noise)
    return jnp.mean((pred - REFj[iy, ix]) ** 2)

def adam_step(p, g, m, s, it, lr):
    b1, b2 = 0.9, 0.999
    m = jax.tree_util.tree_map(lambda m, g: b1 * m + (1 - b1) * g, m, g)
    s = jax.tree_util.tree_map(lambda s, g: b2 * s + (1 - b2) * g * g, s, g)
    mh = jax.tree_util.tree_map(lambda m: m / (1 - b1 ** it), m)
    sh = jax.tree_util.tree_map(lambda s: s / (1 - b2 ** it), s)
    p = jax.tree_util.tree_map(lambda p, a, b: p - lr * a / (jnp.sqrt(b) + 1e-8), p, mh, sh)
    p["lat"] = [jax.tree_util.tree_map(lambda x: jnp.clip(x, 0, 1), L) for L in p["lat"]]
    return p, m, s

BATCH = 1 << 15
def make_step(noise, train_lat):
    def step(p, m, s, it, lr, key):
        k1, k2 = jax.random.split(key)
        iy = jax.random.randint(k1, (BATCH,), 0, N)
        ix = jax.random.randint(k2, (BATCH,), 0, N)
        u = (ix + 0.5) / N; v = (iy + 0.5) / N
        l, g = jax.value_and_grad(loss_fn)(p, key, u, v, iy, ix, noise)
        if not train_lat:
            g["lat"] = jax.tree_util.tree_map(jnp.zeros_like, g["lat"])
        p2, m, s = adam_step(p, g, m, s, it, lr)
        if not train_lat:
            p2["lat"] = p["lat"]
        return p2, m, s, l
    return jax.jit(step)

def full_decode(p):
    out = np.zeros((N, N, 9), np.float32)
    ys, xs = np.mgrid[0:N, 0:N]
    u = ((xs + 0.5) / N).ravel(); v = ((ys + 0.5) / N).ravel()
    dec = jax.jit(lambda p, u, v: decode(p, u, v))
    for i in range(0, N * N, 1 << 18):
        out.reshape(-1, 9)[i:i + (1 << 18)] = np.asarray(dec(p, u[i:i + (1 << 18)], v[i:i + (1 << 18)]))
    return np.clip(out, 0, 1)

def pack_bc1(p):
    blobs, nbytes = [], 0
    for L in p["lat"]:
        e0 = np.rint(np.asarray(L["e0"]) * np.asarray(Q565)).astype(np.uint16)
        e1 = np.rint(np.asarray(L["e1"]) * np.asarray(Q565)).astype(np.uint16)
        t = np.rint(np.asarray(L["t"])[..., 0] * 3).astype(np.uint32)  # 0..3 along e0->e1
        c0 = (e0[..., 0] << 11) | (e0[..., 1] << 5) | e0[..., 2]
        c1 = (e1[..., 0] << 11) | (e1[..., 1] << 5) | e1[..., 2]
        # 4-colour mode needs c0 > c1; swap endpoints (and invert weights) where needed
        swap = c0 < c1
        eq = c0 == c1
        C0 = np.where(swap, c1, c0); C1 = np.where(swap, c0, c1)
        hb, wb = c0.shape
        tt = t.reshape(hb, 4, wb, 4).transpose(0, 2, 1, 3)  # hb,wb,4,4
        tt = np.where(swap[..., None, None], 3 - tt, tt)
        # BC1 index: 0=c0, 1=c1, 2=2/3c0+1/3c1, 3=1/3c0+2/3c1
        idx = np.array([0, 2, 3, 1], np.uint32)[tt]
        idx = np.where(eq[..., None, None], 0, idx)
        bits = np.zeros((hb, wb), np.uint32)
        for yy in range(4):
            for xx in range(4):
                bits |= idx[:, :, yy, xx] << (2 * (yy * 4 + xx))
        blk = np.zeros((hb, wb, 8), np.uint8)
        blk[..., 0] = C0 & 255; blk[..., 1] = C0 >> 8
        blk[..., 2] = C1 & 255; blk[..., 3] = C1 >> 8
        for k in range(4):
            blk[..., 4 + k] = (bits >> (8 * k)) & 255
        b = blk.tobytes()
        h = hb * 4
        d = np.frombuffer(t2d.decode_bc1(b, h, h), np.uint8).reshape(h, h, 4)[..., [2, 1, 0]].astype(np.float32) / 255
        ref = np.asarray(bc1_texels(L, True))
        print("bc1 pack check max err", float(np.abs(d - ref).max()), flush=True)
        blobs.append(b); nbytes += len(b)
    return blobs, nbytes

def bc1_latents(p):
    q, nbytes = [], 0
    for l in p["lat"]:
        h, w = l.shape[:2]
        a = np.ones((h, w, 4), np.uint8) * 255
        a[..., :3] = (np.asarray(l) * 255 + 0.5).astype(np.uint8)
        c = etcpak.compress_bc1(a.tobytes(), w, h)
        nbytes += len(c)
        d = np.frombuffer(t2d.decode_bc1(c, w, h), np.uint8).reshape(h, w, 4)[..., [2, 1, 0]]
        q.append((c, jnp.asarray(d.astype(np.float32) / 255)))
    return q, nbytes

def run(name, factors):
    t0 = time.time()
    p = init(jax.random.PRNGKey(0), factors)
    m = jax.tree_util.tree_map(jnp.zeros_like, p); s = jax.tree_util.tree_map(jnp.zeros_like, p)
    st_soft = make_step(False, True)
    st_hard = make_step(True, True)
    key = jax.random.PRNGKey(1)
    curve = []
    for it in range(1, ITERS + 1):
        key, sk = jax.random.split(key)
        lr = 0.01 * (0.05 ** (it / ITERS))
        st = st_soft if it < ITERS * 0.3 else st_hard
        p, m, s, l = st(p, m, s, it, lr, sk)
        if it % 200 == 0:
            curve.append([it, float(l)])
            print(name, it, float(l), flush=True)
    # pack to real BC1 blocks (4-colour mode); verify with a standard decoder
    q, lat_bytes = pack_bc1(p)
    mlp_params = sum(w.size + b.size for w, b in p["mlp"])
    mlp_bytes = mlp_params * 2  # float16
    rec = full_decode(p)
    blob = b"".join(q)
    np.savez(f"{OUT}/{name}_latents.npz", *[np.asarray(bc1_texels(L, True)) for L in p["lat"]])
    secs = time.time() - t0
    log[name] = {"factors": factors, "latent_bytes": lat_bytes, "mlp_bytes": mlp_bytes,
                 "bytes": lat_bytes + mlp_bytes, "lzma": len(lzma.compress(blob)) + mlp_bytes,
                 "train_s": round(secs, 1), "curve": curve,
                 "macs_per_px": 12 * HID + HID * HID + HID * 9}
    return rec

def psnr(a, b):
    return float(10 * np.log10(1 / np.mean((a - b) ** 2)))

def nangle(a, b):
    na = a * 2 - 1; nb = b * 2 - 1
    na /= np.linalg.norm(na, axis=-1, keepdims=True) + 1e-6
    nb /= np.linalg.norm(nb, axis=-1, keepdims=True) + 1e-6
    ang = np.degrees(np.arccos(np.clip((na * nb).sum(-1), -1, 1)))
    return float(ang.mean()), float(np.percentile(ang, 99))

def metrics(rec):
    return {"albedo_psnr": psnr(rec[..., 0:3], REF[..., 0:3]),
            "normal_deg_mean_p99": nangle(rec[..., 3:6], REF[..., 3:6]),
            "ao_psnr": psnr(rec[..., 6], REF[..., 6]),
            "rough_psnr": psnr(rec[..., 7], REF[..., 7]),
            "metal_psnr": psnr(rec[..., 8], REF[..., 8])}

log["bc"]["metrics"] = metrics(BC)
np.save(f"{OUT}/bc.npy", BC.astype(np.float16))
for name, f in [("tsnc_high", [1, 1, 2, 2]), ("tsnc_low", [1, 2, 4, 8])]:
    rec = run(name, f)
    log[name]["metrics"] = metrics(rec)
    np.save(f"{OUT}/{name}.npy", rec.astype(np.float16))
    json.dump(log, open(f"{OUT}/result.json", "w"), indent=1)
np.save(f"{OUT}/ref.npy", REF.astype(np.float16))
json.dump(log, open(f"{OUT}/result.json", "w"), indent=1)
print(json.dumps({k: v for k, v in log.items()}, indent=1, default=str)[:3000])
