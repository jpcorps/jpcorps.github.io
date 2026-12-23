# 천 애니메이션을 영상 코덱으로 압축해 보는 실험 (jpcorps.com 2026-12-23 글)
# 1) numpy 로 64x64 수건을 상자 위에 떨어뜨리는 간단한 PBD 천 시뮬 (90 프레임, 30fps)
# 2) 정점 위치 (x,y,z) 를 영상 픽셀로 바꿔 여러 방식으로 ffmpeg 인코딩
# 3) 다시 디코딩해서 원래 위치와 몇 mm 차이 나는지, 파일이 몇 KB 인지 잰다
import numpy as np, subprocess, time, json, os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
N = 64                      # 64x64 정점
SIZE = 1.3                  # 수건 한 변 1.3 m
FRAMES, FPS, SUB, ITER = 90, 30, 10, 12
BOX_C = np.array([0.0, 0.25, 0.0]); BOX_H = 0.25     # 0.5 m 상자
G = np.array([0.0, -9.8, 0.0])

u = np.linspace(-SIZE / 2, SIZE / 2, N)
X, Z = np.meshgrid(u, u)
x = np.stack([X + 0.18, np.full_like(X, 0.75), Z + 0.05], -1).reshape(-1, 3)
x[:, 1] += 0.03 * np.sin(X.ravel() * 7) * np.cos(Z.ravel() * 5)   # 살짝 흔들어 대칭 깨기
v = np.zeros_like(x)
idx = np.arange(N * N).reshape(N, N)
pairs = []
for di, dj in [(0, 1), (1, 0), (1, 1), (1, -1), (0, 2), (2, 0)]:   # 구조, 전단, 굽힘
    a = idx[0:N - di, max(0, -dj):N - max(0, dj)]
    b = idx[di:N, max(0, dj):N + min(0, dj)]
    pairs.append(np.stack([a.ravel(), b.ravel()], 1))
P = np.concatenate(pairs)
rest = np.linalg.norm(x[P[:, 0]] - x[P[:, 1]], axis=1)
deg = np.bincount(P.ravel(), minlength=N * N)[:, None].astype(float)

def collide(p):
    p[:, 1] = np.maximum(p[:, 1], 0.003)                       # 바닥
    d = p - BOX_C
    inside = np.all(np.abs(d) < BOX_H + 0.008, axis=1)
    if inside.any():
        q = d[inside]
        pen = BOX_H + 0.008 - np.abs(q)
        k = np.argmin(pen, axis=1)
        q[np.arange(len(q)), k] = np.sign(q[np.arange(len(q)), k]) * (BOX_H + 0.008)
        p[inside] = BOX_C + q
    return p

dt = 1.0 / FPS / SUB
frames = []
t0 = time.perf_counter()
for f in range(FRAMES):
    for s in range(SUB):
        v += G * dt
        v *= 0.995
        p = x + v * dt
        for it in range(ITER):
            d = p[P[:, 1]] - p[P[:, 0]]
            L = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
            c = (L - rest[:, None]) / L * d * 0.5
            corr = np.zeros_like(p)
            np.add.at(corr, P[:, 0], c)
            np.add.at(corr, P[:, 1], -c)
            p += corr / deg * 1.6
            p = collide(p)
        v = (p - x) / dt
        x = p
    frames.append(x.reshape(N, N, 3).copy())
sim_s = time.perf_counter() - t0
F = np.stack(frames).astype(np.float32)          # (90, 64, 64, 3)
np.save(f"{OUT}/frames.npy", F)
bmin = F.reshape(-1, 3).min(0); bspan = F.reshape(-1, 3).max(0) - bmin
print("sim", round(sim_s, 2), "s", "bspan m", bspan.round(3))

def ff(args, inp=None):
    return subprocess.run(["ffmpeg", "-v", "error", "-y"] + args, input=inp, capture_output=True, check=True).stdout

def enc_dec(name, img, pix_in, w, h, codec_args, pix_dec, dtype):
    path = f"{OUT}/{name}.mp4"
    ff(["-f", "rawvideo", "-pix_fmt", pix_in, "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-"] + codec_args + [path], img.tobytes())
    t = time.perf_counter()
    raw = ff(["-i", path, "-f", "rawvideo", "-pix_fmt", pix_dec, "-"])
    dec_s = time.perf_counter() - t
    out = np.frombuffer(raw, dtype=dtype)
    return path, os.path.getsize(path), out, dec_s

norm = (F - bmin) / bspan                          # 0..1
res = {}

def score(name, rec, size, dec_s):
    pos = rec * bspan + bmin
    e = np.linalg.norm(pos - F, axis=-1) * 1000       # mm
    res[name] = dict(kb=round(size / 1024, 1), rmse_mm=round(float(np.sqrt((e ** 2).mean())), 2),
                     p99_mm=round(float(np.percentile(e, 99)), 2), max_mm=round(float(e.max()), 2),
                     dec_ms_per_frame=round(dec_s / FRAMES * 1000, 3))
    np.save(f"{OUT}/rec_{name}.npy", pos.astype(np.float32))
    print(name, res[name])

# A. 생각 없이: (x,y,z) -> (R,G,B) 8비트, 보통 H.264 (yuv420p)
q8 = np.round(norm * 255).astype(np.uint8)
_, sz, out, ds = enc_dec("A_rgb420_8bit", q8, "rgb24", N, N, ["-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", "-preset", "slow"], "rgb24", np.uint8)
score("A_rgb420_8bit", out.reshape(FRAMES, N, N, 3) / 255.0, sz, ds)

# B. 같은 8비트지만 4:4:4 RGB 그대로 (크로마 안 줄임)
_, sz, out, ds = enc_dec("B_rgb444_8bit", q8, "rgb24", N, N, ["-c:v", "libx264rgb", "-crf", "8", "-preset", "slow"], "rgb24", np.uint8)
score("B_rgb444_8bit", out.reshape(FRAMES, N, N, 3) / 255.0, sz, ds)

# C. x, y, z 를 옆으로 나란히 회색 영상 (밝기만) 8비트
tile = np.concatenate([q8[..., 0], q8[..., 1], q8[..., 2]], axis=2)     # (90, 64, 192)
_, sz, out, ds = enc_dec("C_gray_tiles_8bit", tile, "gray", 3 * N, N, ["-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", "-preset", "slow"], "gray", np.uint8)
o = out.reshape(FRAMES, N, 3 * N) / 255.0
score("C_gray_tiles_8bit", np.stack([o[..., :N], o[..., N:2 * N], o[..., 2 * N:]], -1), sz, ds)

# D. 같은 배치, 10비트 HEVC
q10 = np.round(norm * 1023).astype(np.uint16)
tile10 = np.concatenate([q10[..., 0], q10[..., 1], q10[..., 2]], axis=2)
_, sz, out, ds = enc_dec("D_gray_tiles_10bit_hevc", tile10, "gray10le", 3 * N, N, ["-c:v", "libx265", "-crf", "8", "-pix_fmt", "yuv420p10le", "-preset", "slow", "-x265-params", "log-level=error"], "gray10le", np.uint16)
o = out.reshape(FRAMES, N, 3 * N) / 1023.0
score("D_gray_tiles_10bit_hevc", np.stack([o[..., :N], o[..., N:2 * N], o[..., 2 * N:]], -1), sz, ds)

# E. First Final Studio 식 '위상' 트릭: 8비트 그대로, 거친 값 + cos/sin(2*pi*K*값) 3줄
K = 6
ph = 2 * np.pi * K * norm
rows = [norm, 0.5 + 0.5 * np.cos(ph), 0.5 + 0.5 * np.sin(ph)]
img = np.concatenate([np.concatenate([r[..., 0], r[..., 1], r[..., 2]], axis=2) for r in rows], axis=1)   # (90, 192, 192)
qe = np.round(img * 255).astype(np.uint8)
np.save(f"{OUT}/phase_frame.npy", qe[45])
_, sz, out, ds = enc_dec("E_phase_8bit", qe, "gray", 3 * N, 3 * N, ["-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", "-preset", "slow"], "gray", np.uint8)
o = out.reshape(FRAMES, 3 * N, 3 * N) / 255.0
def split(row):
    r = o[:, row * N:(row + 1) * N]
    return np.stack([r[..., :N], r[..., N:2 * N], r[..., 2 * N:]], -1)
coarse, c, s = split(0), split(1) * 2 - 1, split(2) * 2 - 1
frac = (np.arctan2(s, c) / (2 * np.pi)) % 1.0               # 한 주기 안의 위치
kk = np.round(coarse * K - frac)                             # 몇 번째 주기인지는 거친 값으로
score("E_phase_8bit", (kk + frac) / K, sz, ds)

raw_kb = F.nbytes / 1024
for k in res:
    res[k]["ratio_vs_float32"] = round(raw_kb / res[k]["kb"], 1)
res["_meta"] = dict(grid=N, frames=FRAMES, raw_float32_kb=round(raw_kb, 1), sim_s=round(sim_s, 2),
                    sim_ms_per_frame=round(sim_s / FRAMES * 1000, 1), bspan_m=[round(float(a), 3) for a in bspan])
json.dump(res, open(f"{OUT}/result.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(res["_meta"]))
