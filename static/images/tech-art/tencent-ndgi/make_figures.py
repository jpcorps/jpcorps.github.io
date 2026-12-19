# 글 그림 만들기 (ndgi_toy.py 결과를 읽어서)
import json, os, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
D = os.path.dirname(os.path.abspath(__file__))
GT = np.load(f'{D}/_gt.npy'); R = np.load(f'{D}/_recs.npz'); res = json.load(open(f'{D}/_results.json'))
TIMES = list(R['times']); ti = lambda t: TIMES.index(t)
plt.rcParams.update({'font.size': 11, 'figure.dpi': 110})
def psnr(a, b): return 10*np.log10(1/np.mean((a-b)**2))

# 1) 하루 라이트맵
ts = [0, 6, 8, 10, 12, 14, 16, 18, 18.5, 21]
fig, ax = plt.subplots(1, len(ts), figsize=(16, 2.3))
for a, t in zip(ax, ts):
    a.imshow(GT[ti(t)]); a.set_title(f'{int(t):02d}:{"30" if t % 1 else "00"}'); a.axis('off')
fig.suptitle('One lightmap, 26 bakes per day (24 hourly + 05:30 and 18:30 when the lamps switch)', y=1.02)
plt.savefig(f'{D}/fig1_day.png', bbox_inches='tight'); plt.close()

# 2) 구조도
fig = plt.figure(figsize=(13, 5.2)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 13); ax.set_ylim(0, 5.7); ax.axis('off')
uv = R['uv']; uvt = R['uvt']
def show(img, x, y, w, h):
    ax.imshow(np.clip(img, 0, 1), extent=[x, x+w, y, y+h], interpolation='nearest'); ax.add_patch(Rectangle((x, y), w, h, fill=False, lw=1))
show(uv[..., :3], 0.3, 2.9, 1.9, 1.9); ax.text(1.25, 2.65, 'F_uv  128x128x4\n(spatial detail)', ha='center', va='top', fontsize=10)
for i, k in enumerate([0, 4, 8]):
    show(uvt[k][..., :3], 2.6+i*0.28, 2.9+i*0.28, 1.3, 1.3)
ax.text(3.55, 2.65, 'F_uvt  32x32x12x4\n(coarse light over time)', ha='center', va='top', fontsize=10)
ax.add_patch(Rectangle((0.3, 0.5), 1.9, 0.55, color='#9ecae1')); ax.text(1.25, 0.25, 'F_ut  64x24x2', ha='center', fontsize=10)
ax.add_patch(Rectangle((2.6, 0.5), 1.9, 0.55, color='#fdae6b')); ax.text(3.55, 0.25, 'F_vt  64x24x2', ha='center', fontsize=10)
ax.text(2.4, 1.45, 'all four are sampled at (u, v, t)', ha='center', fontsize=10, style='italic')
ax.add_patch(FancyBboxPatch((5.3, 1.9), 1.7, 1.2, boxstyle='round,pad=0.05', fc='#eeeeee')); ax.text(6.15, 2.5, 'concat\n4+4+2+2\n+ time code 4\n= 16 numbers', ha='center', va='center', fontsize=10)
ax.add_patch(FancyBboxPatch((7.6, 1.9), 2.3, 1.2, boxstyle='round,pad=0.05', fc='#c7e9c0')); ax.text(8.75, 2.5, 'tiny MLP\n16 -> 16 -> 16 -> 3\n(~600 numbers)', ha='center', va='center', fontsize=10)
show(GT[ti(19)], 10.6, 1.6, 1.8, 1.8); ax.text(11.5, 1.35, 'lightmap texel\nat time t', ha='center', va='top', fontsize=10)
for (x0, y0), (x1, y1) in [((4.6, 3.6), (5.3, 2.8)), ((4.6, 0.8), (5.3, 2.2)), ((7.05, 2.5), (7.6, 2.5)), ((9.95, 2.5), (10.55, 2.5))]:
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='->', mutation_scale=18, lw=1.5))
ax.text(6.5, 5.45, 'Inside one 128x128 tile (my small re-build of the NDGI layout)', ha='center', fontsize=13, weight='bold')
plt.savefig(f'{D}/fig2_structure.png', bbox_inches='tight'); plt.close()

# 3) BC 블록 그림
fig, ax = plt.subplots(1, 2, figsize=(10, 4), gridspec_kw={'width_ratios': [1.3, 1]})
e1, e2 = np.array([0.15, 0.25, 0.6]), np.array([0.95, 0.8, 0.4])
w = np.array([0, 1, 3, 5, 2, 4, 6, 9, 4, 7, 10, 13, 6, 9, 13, 15])/15
blk = (1-w)[:, None]*e1+w[:, None]*e2
a = ax[0]; a.set_xlim(0, 10); a.set_ylim(-1.2, 6); a.axis('off')
a.add_patch(Rectangle((0.3, 3.5), 1.3, 1.3, color=e1)); a.text(0.95, 3.2, 'endpoint A', ha='center', va='top')
a.add_patch(Rectangle((0.3, 0.8), 1.3, 1.3, color=e2)); a.text(0.95, 0.5, 'endpoint B', ha='center', va='top')
for i in range(16):
    r, c = divmod(i, 4); a.add_patch(Rectangle((4+c*1.4, 4.4-r*1.3), 1.3, 1.2, color=blk[i]))
    a.text(4.65+c*1.4, 5.0-r*1.3, f'{int(w[i]*15)}', ha='center', va='center', fontsize=9, color='w' if w[i] < .5 else 'k')
a.text(6.7, -0.4, '16 texels = mix of A and B\n(number = 4-bit weight 0..15)', ha='center', fontsize=10)
a.add_patch(FancyArrowPatch((1.8, 2.5), (3.8, 2.5), arrowstyle='->', mutation_scale=18))
a.set_title('One BC7-style 4x4 block: 2 colours + 16 weights')
zoom = lambda m: m[40:72, 40:72, :3]
uv_free = R['uv']
ax[1].imshow(zoom(uv_free), interpolation='nearest'); ax[1].set_title('a learned feature map, zoomed:\nyou can see the 4x4 blocks'); ax[1].axis('off')
plt.savefig(f'{D}/fig3_bc_block.png', bbox_inches='tight'); plt.close()

# 4) 결과 비교
cols = [('Reference\n(26 bakes, 1.28 MB)', GT), ('4 keyframes + lerp\n(64 KB)', R['rec_key']),
        ('Network, compressed AFTER\ntraining (36 KB)', R['rec_post']), ('Network, trained WITH\nblock simulation (36 KB)', R['rec_sim'])]
rows = [8, 15, 20]
fig, ax = plt.subplots(len(rows), 4, figsize=(12, 9.4))
for r, t in enumerate(rows):
    for c, (name, arr) in enumerate(cols):
        img = arr[ti(t)]; a = ax[r, c]; a.imshow(np.clip(img, 0, 1)); a.set_xticks([]); a.set_yticks([])
        if r == 0: a.set_title(name, fontsize=11)
        if c == 0: a.set_ylabel(f'{t:02d}:00', fontsize=12)
        else: a.text(3, 122, f'{psnr(img, GT[ti(t)]):.1f} dB', color='w', fontsize=11, weight='bold', bbox=dict(fc='k', alpha=.5, lw=0))
plt.tight_layout(); plt.savefig(f'{D}/fig4_compare.png', bbox_inches='tight'); plt.close()

# 5) 용량 대 화질: 내 실험 / 논문 표
fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
pts = [('26 bakes, BC7', res['bc26_bytes'], res['p_bc26']), ('4 keyframes', res['key_bytes'], res['p_key']),
       ('net, BC after', res['ndgi_bytes'], res['p_post']), ('net, BC-aware', res['ndgi_bytes'], res['p_sim'])]
cc = ['#888', '#d62728', '#ff7f0e', '#2ca02c']
for (n, b, p), c in zip(pts, cc):
    ax[0].scatter(b/1024, p, s=90, c=c, zorder=3); ax[0].annotate(n, (b/1024, p), textcoords='offset points', xytext=(8, -4))
ax[0].axhline(res['p_free'], ls=':', c='#2ca02c'); ax[0].text(40, res['p_free']+0.5, 'net before any compression', color='#2ca02c', fontsize=9)
ax[0].set_xscale('log'); ax[0].set_xlabel('storage (KB, log)'); ax[0].set_ylabel('PSNR vs reference (dB)'); ax[0].set_title('My toy scene (one 128x128 tile, 26 times)')
ax[0].set_xlim(20, 1600); ax[0].grid(alpha=.3)
from matplotlib.ticker import NullFormatter
ax[0].set_xticks([25, 50, 100, 200, 400, 800]); ax[0].set_xticklabels(['25', '50', '100', '200', '400', '800']); ax[0].xaxis.set_minor_formatter(NullFormatter())
tab = {'NDGI': [(0.50, 45.96), (0.68, 46.69), (0.86, 47.42), (1.39, 48.68)], 'NTC': [(0.78, 43.61), (1.10, 44.26), (1.78, 45.77)],
       'ASTC': [(0.89, 32.50), (1.28, 34.52)], 'BC6H': [(8, 44.31)], 'BC7': [(8, 42.27)]}
for (k, v), c in zip(tab.items(), ['#2ca02c', '#1f77b4', '#d62728', '#9467bd', '#888']):
    x, y = zip(*v); ax[1].plot(x, y, 'o-', c=c, label=k)
ax[1].set_xscale('log'); ax[1].set_xlabel('bits per texel (log)'); ax[1].set_ylabel('PSNR (dB)'); ax[1].legend(); ax[1].grid(alpha=.3)
ax[1].set_xticks([0.5, 1, 2, 4, 8]); ax[1].set_xticklabels(['0.5', '1', '2', '4', '8']); ax[1].xaxis.set_minor_formatter(NullFormatter())
ax[1].set_title('Paper, Table 4 (numbers re-plotted by me)')
plt.tight_layout(); plt.savefig(f'{D}/fig5_size_quality.png', bbox_inches='tight'); plt.close()

# 6) 저장 안 한 시각(13:30)
gm, mn, ml = R['gt_mid'], R['mid_ndgi'], R['mid_lerp']
fig, ax = plt.subplots(1, 5, figsize=(16, 3.4))
for a, (n, img) in zip(ax, [('Reference 13:30', gm), ('lerp(13:00, 14:00)', ml), ('network at t=13:30', mn)]):
    a.imshow(np.clip(img, 0, 1)); a.axis('off'); a.set_title(n + ('' if n.startswith('Ref') else f'\n{psnr(img, gm):.1f} dB'))
for a, (n, img) in zip(ax[3:], [('error x8: lerp', ml), ('error x8: network', mn)]):
    a.imshow(np.clip(np.abs(img-gm).mean(-1)*8, 0, 1), cmap='inferno'); a.axis('off'); a.set_title(n)
plt.tight_layout(); plt.savefig(f'{D}/fig6_between.png', bbox_inches='tight'); plt.close()
print('done')
