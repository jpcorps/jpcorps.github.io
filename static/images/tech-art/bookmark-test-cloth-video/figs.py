# 글 그림 만들기: python3 figs.py out <그림 폴더>
import numpy as np, json, sys, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from PIL import Image

OUT, D = sys.argv[1], sys.argv[2]
os.makedirs(D, exist_ok=True)
F = np.load(f"{OUT}/frames.npy"); R = json.load(open(f"{OUT}/result.json"))
N = F.shape[1]; fr = 45
plt.rcParams.update({"font.size": 11, "axes.titlesize": 12})

def tris(P):
    i = np.arange(N - 1)
    a = (i[:, None] * N + i[None, :]).ravel()
    q = np.stack([P.reshape(-1, 3)[k] for k in (a, a + 1, a + N + 1, a + N)], 1)
    return q

def draw(ax, P, col=None, cmap=None, vmax=None, title=""):
    q = tris(P)
    n = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    shade = 0.35 + 0.65 * np.clip(n @ np.array([0.4, 0.8, 0.45]) / 1.0, 0, 1)
    if col is None:
        fc = np.stack([0.85 * shade, 0.55 * shade, 0.35 * shade, np.ones_like(shade)], 1)
    else:
        fc = plt.get_cmap(cmap)(np.clip(col / vmax, 0, 1)); fc[:, :3] *= shade[:, None] ** 0.4
    pc = Poly3DCollection(q[:, :, [0, 2, 1]], facecolors=fc, edgecolors=fc, linewidths=0.3)
    ax.add_collection3d(pc)
    ax.set_xlim(-0.6, 0.8); ax.set_ylim(-0.65, 0.75); ax.set_zlim(0, 0.8)
    ax.view_init(22, -55); ax.set_box_aspect((1.4, 1.4, 0.8), zoom=1.8); ax.set_axis_off(); ax.set_title(title)

# 1. 천 -> 이미지 -> 회색 타일
bmin = F.reshape(-1, 3).min(0); bspan = F.reshape(-1, 3).max(0) - bmin
nrm = (F[fr] - bmin) / bspan
fig = plt.figure(figsize=(13, 4.3))
ax = fig.add_subplot(1, 3, 1, projection="3d"); draw(ax, F[fr], title="1) towel mesh, frame 45\n(64 x 64 vertices)")
ax = fig.add_subplot(1, 3, 2); ax.imshow(nrm, interpolation="nearest"); ax.set_title("2) store (x, y, z) as (R, G, B)\none pixel = one vertex"); ax.axis("off")
ax = fig.add_subplot(1, 3, 3); ax.imshow(np.concatenate([nrm[..., 0], nrm[..., 1], nrm[..., 2]], 1), cmap="gray", interpolation="nearest")
ax.set_title("3) or x | y | z side by side\nas a gray (luma only) image"); ax.axis("off")
plt.tight_layout(); plt.savefig(f"{D}/how_it_works.png", dpi=110); plt.close()

# 2. 방식별 오차 지도
names = [("A_rgb420_8bit", "A) RGB, normal H.264 4:2:0, 8-bit"), ("B_rgb444_8bit", "B) RGB 4:4:4, 8-bit"),
         ("D_gray_tiles_10bit_hevc", "D) gray tiles, 10-bit HEVC"), ("E_phase_8bit", "E) phase trick, 8-bit H.264")]
fig = plt.figure(figsize=(14, 4.2))
for k, (nm, t) in enumerate(names):
    rec = np.load(f"{OUT}/rec_{nm}.npy")[fr]
    e = np.linalg.norm(rec - F[fr], axis=-1) * 1000
    ef = tris(e[..., None].repeat(3, -1))[:, :, 0].mean(1)
    ax = fig.add_subplot(1, 4, k + 1, projection="3d")
    draw(ax, rec, col=ef, cmap="inferno", vmax=20, title=f"{t}\n{R[nm]['kb']} KB, RMSE {R[nm]['rmse_mm']} mm")
sm = plt.cm.ScalarMappable(cmap="inferno", norm=plt.Normalize(0, 20))
cb = fig.colorbar(sm, ax=fig.axes, shrink=0.6, pad=0.02); cb.set_label("position error (mm)")
plt.savefig(f"{D}/error_maps.png", dpi=105, bbox_inches="tight"); plt.close()

# 3. 크기 vs 오차 (내 실험 + 원작자 표)
mine = [(R[k]["kb"], R[k]["rmse_mm"], lab) for k, lab in [("A_rgb420_8bit", "A RGB 4:2:0"), ("B_rgb444_8bit", "B RGB 4:4:4"),
        ("C_gray_tiles_8bit", "C gray 8-bit"), ("D_gray_tiles_10bit_hevc", "D gray 10-bit HEVC"), ("E_phase_8bit", "E phase 8-bit")]]
lz = [(152.6, 2.24, "8-bit + LZMA (no video)"), (460.5, 0.14, "12-bit + LZMA (no video)")]
theirs = [(419.1, 1.98, "Phase-12b H.264 (live)"), (105, 5.42, "plain 8-bit H.264"), (57.2, 3.98, "10-bit AV1"),
          (59.3, 3.89, "10-bit HEVC"), (99.9, 3.16, "10-bit NVENC HEVC")]
fig, axs = plt.subplots(1, 2, figsize=(13, 4.6))
ax = axs[0]
for kb, e, l in mine: ax.scatter(kb, e, s=60, c="tab:blue"); ax.annotate(l, (kb, e), xytext=(6, -12 if l.startswith("C") else 4), textcoords="offset points", fontsize=9)
for kb, e, l in lz: ax.scatter(kb, e, s=60, c="tab:gray", marker="s"); ax.annotate(l, (kb, e), xytext=(6, 4), textcoords="offset points", fontsize=9, color="dimgray")
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("file size (KB), 90 frames"); ax.set_ylabel("RMSE (mm)")
ax.set_xticks([20, 50, 100, 200, 500]); ax.set_xticklabels(["20", "50", "100", "200", "500"]); ax.set_yticks([0.2, 0.5, 1, 2, 5, 10, 20]); ax.set_yticklabels(["0.2", "0.5", "1", "2", "5", "10", "20"]); ax.minorticks_off()
ax.set_title(f"my towel: 64x64, 90 frames (raw float32 = {R['_meta']['raw_float32_kb']:.0f} KB)"); ax.grid(alpha=.3, which="both")
ax = axs[1]
for kb, e, l in theirs: ax.scatter(kb, e, s=60, c="tab:green"); ax.annotate(l, (kb, e), xytext=(6, 4), textcoords="offset points", fontsize=9)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("file size (KB), 180 frames"); ax.set_ylabel("RMSE (mm)")
ax.set_xticks([50, 100, 200, 400]); ax.set_xticklabels(["50", "100", "200", "400"]); ax.set_yticks([2, 3, 4, 5]); ax.set_yticklabels(["2", "3", "4", "5"]); ax.minorticks_off()
ax.set_title("First Final Studio's own table (gown, 96x72, 180 frames)"); ax.grid(alpha=.3, which="both")
plt.tight_layout(); plt.savefig(f"{D}/size_vs_error.png", dpi=105); plt.close()

# 4. 시뮬 vs 디코딩 시간
m = R["_meta"]
fig, ax = plt.subplots(figsize=(8, 3.2))
vals = [m["sim_ms_per_frame"], R["E_phase_8bit"]["dec_ms_per_frame"], R["B_rgb444_8bit"]["dec_ms_per_frame"]]
labs = ["simulate (my numpy PBD, CPU)", "decode phase video (ffmpeg, CPU)", "decode RGB 4:4:4 video (ffmpeg, CPU)"]
ax.barh(labs, vals, color=["tab:red", "tab:blue", "tab:blue"]); ax.set_xscale("log"); ax.set_xlabel("ms per frame (log)")
for i, v in enumerate(vals): ax.text(v * 1.1, i, f"{v:g} ms", va="center")
ax.set_title("video only replays a cloth that was already simulated"); ax.invert_yaxis(); ax.set_xlim(0.3, 3000)
plt.tight_layout(); plt.savefig(f"{D}/sim_vs_decode.png", dpi=110); plt.close()

# 5. 8비트 계단
x = np.linspace(0, 1, 2000); s = 1.30
fig, ax = plt.subplots(figsize=(8, 3.2))
for bits, c in [(8, "tab:red"), (10, "tab:blue")]:
    ax.plot(x * s * 1000, (np.round(x * (2 ** bits - 1)) / (2 ** bits - 1) - x) * s * 1000, c=c, lw=1, label=f"{bits}-bit: step {s / (2 ** bits - 1) * 1000:.1f} mm")
ax.set_xlim(0, 60); ax.set_xlabel("true position along a 1.3 m towel (mm, first 60 mm)"); ax.set_ylabel("stored - true (mm)")
ax.legend(); ax.set_title("8 bits = 256 steps: a 1.3 m towel snaps to 5 mm steps"); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(f"{D}/bit_steps.png", dpi=110); plt.close()

# 6. 원작 영상 프레임 vs 내 위상 프레임
geo = Image.open(f"{OUT}/../geom_frame.png").convert("L")
ph = np.load(f"{OUT}/phase_frame.npy")
fig, axs = plt.subplots(1, 2, figsize=(12, 4.6))
axs[0].imshow(geo, cmap="gray"); axs[0].set_title("First Final Studio: dress_geom_12b_hilo.mp4\n(288x216, H.264 8-bit, one frame)"); axs[0].axis("off")
axs[1].imshow(ph, cmap="gray", interpolation="nearest"); axs[1].set_title("my towel, same layout (192x192)\nrows: coarse / cos(2pi*6*v) / sin(2pi*6*v), cols: x | y | z"); axs[1].axis("off")
plt.tight_layout(); plt.savefig(f"{D}/phase_layout.png", dpi=105); plt.close()

# 7. 위상 트릭 원리
v = np.linspace(0, 1, 1000); K = 6
fig, axs = plt.subplots(1, 2, figsize=(12, 3.4))
axs[0].plot(v, v, label="coarse = value", c="k"); axs[0].plot(v, 0.5 + 0.5 * np.cos(2 * np.pi * K * v), label="cos(2pi*6*value)")
axs[0].plot(v, 0.5 + 0.5 * np.sin(2 * np.pi * K * v), label="sin(2pi*6*value)"); axs[0].legend(fontsize=9, loc="upper left")
axs[0].set_xlabel("true value (0..1 across the box)"); axs[0].set_title("store three 8-bit numbers instead of one")
t = np.linspace(0, 2 * np.pi, 200); axs[1].plot(np.cos(t), np.sin(t), c="lightgray")
for a in np.linspace(0, 2 * np.pi, 13)[:-1]: axs[1].plot([0, np.cos(a)], [0, np.sin(a)], c="lightgray", lw=.5)
a0 = 2 * np.pi * 0.37; axs[1].annotate("", (np.cos(a0), np.sin(a0)), (0, 0), arrowprops=dict(arrowstyle="->", lw=2, color="tab:blue"))
axs[1].text(-1.2, -1.75, "angle = where we are inside one period (fine)\ncoarse value = which of the 6 periods\n=> 6x finer than plain 8 bits", fontsize=9); axs[1].set_ylim(-2.4, 1.2)
axs[1].set_aspect("equal"); axs[1].axis("off"); axs[1].set_title("cos + sin = a point on a circle (complex rotation)")
plt.tight_layout(); plt.savefig(f"{D}/phase_idea.png", dpi=110); plt.close()
print("ok")
