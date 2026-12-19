"""Figures for 2026-12-19 crosslight hull post. Run: python3 make_figures.py (numpy, matplotlib, pillow)"""
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from xl import *
OUT = os.path.dirname(os.path.abspath(__file__))
COL = {'right': '#e4572e', 'left': '#29335c', 'top': '#f3a712', 'bottom': '#669bbc', 'far': '#8a8a8a'}

# ---------------- fig 1: exit faces on a slice + atlas ----------------
def fig_exit():
    L = sun(60, 25); d = w2c_dir(L); xl = Crosslight(d)
    zs = np.linspace(0.5, FAR, 700); xs = np.linspace(-FAR*TX, FAR*TX, 900)
    Z, X = np.meshgrid(zs, xs, indexing='ij')
    inside = np.abs(X) <= Z*TX
    P = np.stack([X.ravel(), np.zeros(X.size), Z.ravel()], 1)
    fi = xl.exit(P)[0].reshape(Z.shape)
    img = np.ones(Z.shape+(3,))
    for i, n in enumerate(xl.lit):
        img[(fi == i) & inside] = matplotlib.colors.to_rgb(COL[n])
    fig, ax = plt.subplots(1, 2, figsize=(12, 5.2), gridspec_kw={'width_ratios': [1.15, 1]})
    ax[0].imshow(img, origin='lower', extent=[xs[0], xs[-1], zs[0], zs[-1]], aspect='auto')
    ax[0].plot([0, -FAR*TX], [0, FAR], 'k', lw=1); ax[0].plot([0, FAR*TX], [0, FAR], 'k', lw=1)
    ax[0].plot([-FAR*TX, FAR*TX], [FAR, FAR], 'k', lw=1)
    dd = d[[0, 2]]/np.linalg.norm(d[[0, 2]])
    for p0 in ([-40, 60], [10, 30], [-80, 120], [30, 110]):
        p0 = np.array(p0, float); t = 400
        P1 = np.array([[p0[0], 0, p0[1]]]); f, Q, _ = xl.exit(P1)
        ax[0].annotate('', xy=(Q[0, 0], Q[0, 2]), xytext=p0, arrowprops=dict(arrowstyle='->', lw=1.5))
        ax[0].plot(*p0, 'ko', ms=4)
    ax[0].set_xlabel('x (m)'); ax[0].set_ylabel('distance from camera (m)')
    ax[0].set_title('Camera frustum seen from above\ncolour = face a ray toward the sun leaves through')
    for n in xl.lit: ax[0].plot([], [], 's', color=COL[n], ms=10, label=n + ' face')
    ax[0].legend(loc='upper left', fontsize=9)
    # atlas
    a = ax[1]; tw = xl.tw
    for i, n in enumerate(xl.lit):
        a.add_patch(plt.Rectangle((i*tw, 0), tw, 1024, color=COL[n], alpha=0.85))
        # grid lines showing where 10 m steps of depth land (warp)
        if n != 'far':
            for z in (5, 10, 20, 40, 80, 150):
                u = warp(z, xl.k)*tw + i*tw
                a.plot([u, u], [0, 1024], 'w', lw=0.8)
                a.text(u+4, 30, '%dm' % z, color='w', fontsize=8, rotation=90)
        a.text(i*tw+tw/2, 512, n, ha='center', va='center', color='w', fontsize=14, weight='bold')
    a.set_xlim(0, 2048); a.set_ylim(0, 1024); a.set_aspect('equal')
    a.set_title('One 2048 x 1024 atlas: one tile per sun-facing face\n(white lines: depth along the face)')
    a.set_xticks([0, 1024, 2048]); a.set_yticks([0, 1024])
    fig.tight_layout(); fig.savefig(f'{OUT}/exit-faces.png', dpi=110); plt.close(fig)
    print('fig1 lit', xl.lit)

# ---------------- fig 2: texel size vs distance ----------------
CASES = [('Sun to the right, a bit behind (35 deg up)', 120, 35), ('Sun behind camera (35 deg up)', 180, 35), ('Sun ahead, a bit right, low (10 deg up)', 25, 10)]
def ground_line(dists, x=0.0):
    Pw = np.stack([np.full_like(dists, x), np.zeros_like(dists), dists], 1)
    return (Pw - CPOS) @ R_wc.T
def fig_texel():
    dists = np.linspace(1.5, 140, 400)
    fig, ax = plt.subplots(1, 3, figsize=(14, 4.4), sharey=True)
    rows = []
    for a, (title, az, el) in zip(ax, CASES):
        d = w2c_dir(sun(az, el)); P = ground_line(dists)
        cs1 = CSM(d, 1024); cs2 = CSM(d, 724); xl = Crosslight(d)
        t1, t2, t3 = texel_size(cs1, P), texel_size(cs2, P), texel_size(xl, P)
        a.plot(dists, t1*100, label='CSM 4 x 1024^2 (4.2M px)', color='#29335c')
        a.plot(dists, t2*100, '--', label='CSM 4 x 724^2 (2.1M px)', color='#29335c')
        a.plot(dists, t3*100, label='Crosslight 2048x1024 (2.1M px)', color='#e4572e', lw=2)
        a.set_yscale('log'); a.set_title(title); a.set_xlabel('distance on the ground (m)'); a.grid(alpha=.3, which='both')
        for dd in (3, 10, 50, 100):
            i = np.argmin(abs(dists-dd)); rows.append((title, dd, t1[i]*100, t2[i]*100, t3[i]*100))
    ax[0].set_ylabel('shadow texel size (cm, lower = sharper)'); ax[0].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(f'{OUT}/texel-size.png', dpi=110); plt.close(fig)
    for r in rows: print('%-32s %4dm  csm1024 %6.2f  csm724 %6.2f  xl %6.2f cm' % r)

# ---------------- render ----------------
W, H = 1600, 900
def primary():
    j, i = np.meshgrid(np.arange(W), np.arange(H))
    x = ((j+0.5)/W*2-1)*TX; y = (1-(i+0.5)/H*2)*TY
    dirc = np.stack([x, y, np.ones_like(x)], -1).reshape(-1, 3); dirc /= np.linalg.norm(dirc, axis=1, keepdims=True)
    dw = dirc @ R_wc
    tg = np.where(dw[:, 1] < -1e-6, -CPOS[1]/dw[:, 1], np.inf)
    inv = 1/np.where(np.abs(dw) < 1e-12, 1e-12, dw)
    tb = np.full(len(dw), np.inf)
    for k in range(len(BMIN)):
        t1 = (BMIN[k]-CPOS)*inv; t2 = (BMAX[k]-CPOS)*inv
        tn = np.minimum(t1, t2).max(1); tf = np.maximum(t1, t2).min(1)
        ok = (tn <= tf) & (tn > 0); tb = np.where(ok & (tn < tb), tn, tb)
    ground = (tg < tb) & (tg < FAR/np.maximum(dirc[:, 2], 1e-6)) & np.isfinite(tg)
    Pw = CPOS + tg[:, None]*dw
    return ground, Pw, np.isfinite(tb) & (tb < tg)
GROUND, PW, BOX = primary()
def render(az, el, method):
    L = sun(az, el); d = w2c_dir(L)
    lit = np.ones(W*H); g = np.where(GROUND)[0]; Pw = PW[g]
    if method == 'truth':
        top = line_top(Pw + 1e-4*L, L); sh = top > 0
    else:
        P = (Pw - CPOS) @ R_wc.T
        sm = CSM(d, 1024) if method == 'csm' else Crosslight(d)
        tx, ty, _, sP = sm.texel(P)
        Qc = sm.texel_line(tx, ty); Qw = c2w_pt(Qc)
        top = line_top(Qw, L)
        if method == 'csm': sh = (Qc @ sm.d + top) > (P @ sm.d) + 0.02
        else:               sh = top > sP + 0.02
    lit[g[sh]] = 0.35
    img = np.full((W*H, 3), (0.62, 0.78, 0.95))          # sky
    img[GROUND] = (lit[GROUND, None]*np.array([0.93, 0.90, 0.82]))
    img[BOX] = (0.45, 0.42, 0.40)
    return (img.reshape(H, W, 3)*255).astype(np.uint8), sh.mean()

def crop(img, cx, cy, w, h, scale):
    c = Image.fromarray(img[cy:cy+h, cx:cx+w]); return np.array(c.resize((w*scale, h*scale), Image.NEAREST))

def project(pw):
    p = (np.array(pw, float) - CPOS) @ R_wc.T
    return int((p[0]/p[2]/TX+1)/2*W), int((1-p[1]/p[2]/TY)/2*H)

def fig_render(az, el, name, crops):
    imgs = {m: render(az, el, m)[0] for m in ('truth', 'csm', 'xl')}
    Image.fromarray(imgs['truth']).save(f'{OUT}/{name}-full.png')
    labels = {'truth': 'Ray traced (reference)', 'csm': 'CSM 4 x 1024^2', 'xl': 'Crosslight 2048x1024'}
    fig, ax = plt.subplots(3, len(crops), figsize=(5.2*len(crops), 10))
    ax = np.atleast_2d(ax).reshape(3, len(crops))
    for r, m in enumerate(('truth', 'csm', 'xl')):
        for c, (title, pw, w, h, s) in enumerate(crops):
            cx, cy = pw; cx -= w//2; cy -= h//2
            ax[r, c].imshow(crop(imgs[m], cx, cy, w, h, s)); ax[r, c].set_xticks([]); ax[r, c].set_yticks([])
            if r == 0: ax[r, c].set_title(title)
            if c == 0: ax[r, c].set_ylabel(labels[m], fontsize=12)
    fig.tight_layout(); fig.savefig(f'{OUT}/{name}.png', dpi=90); plt.close(fig)

# ---------------- utilisation ----------------
def utilisation(az, el):
    d = w2c_dir(sun(az, el)); g = np.where(GROUND)[0]
    P = (PW[g] - CPOS) @ R_wc.T
    out = {}
    for nm, sm in (('csm', CSM(d, 1024)), ('xl', Crosslight(d))):
        tx, ty, _, _ = sm.texel(P)
        used = np.unique(np.floor(tx).astype(np.int64)*4096 + np.floor(ty).astype(np.int64)).size
        out[nm] = used/(sm.w*sm.h)
    # CSM: share of each cascade square covered by its slice (light-space projection)
    cs = CSM(d, 1024); cov = []
    for (z0, z1), C, R in zip(zip(cs.splits[:-1], cs.splits[1:]), cs.c, cs.R):
        u = np.random.default_rng(0).uniform(-R, R, (200000, 2))
        pts = C + u[:, :1]*cs.a + u[:, 1:]*cs.b
        # does the light line through pts hit the slice? sample along line
        hit = np.zeros(len(pts), bool)
        for t in np.linspace(-3*R, 3*R, 241):
            X = pts + t*cs.d
            hit |= (X[:, 2] >= z0) & (X[:, 2] <= z1) & (np.abs(X[:, 0]) <= X[:, 2]*TX) & (np.abs(X[:, 1]) <= X[:, 2]*TY)
        cov.append(hit.mean())
    out['csm_cover'] = np.mean(cov); out['csm_cover_each'] = cov
    return out

if __name__ == '__main__':
    fig_exit()
    fig_texel()
    fig_render(120, 35, 'render-side', [
        ('Near (crate and posts, 3-7 m), 2x zoom', (470, 500), 400, 200, 2),
        ('Far (posts, 20-40 m), 4x zoom', (720, 335), 200, 100, 4)])
    fig_render(25, 10, 'render-ahead', [
        ('Near (post shadow, 2-3 m), 2x zoom', (1380, 780), 400, 200, 2),
        ('Far (posts, 10-30 m), 4x zoom', (560, 390), 200, 100, 4)])
    from util2 import ground_frac
    res = []
    for title, az, el in CASES:
        L = sun(az, el); d = w2c_dir(L); u = utilisation(az, el)
        u['csm_ground'] = ground_frac(CSM(d, 1024), d, L, True); u['xl_ground'] = ground_frac(Crosslight(d), d, L, False)
        res.append((title, u)); print(title, 'csm in-frustum %.3f  csm ground %.3f  xl ground %.3f' % (u['csm_cover'], u['csm_ground'], u['xl_ground']))
    fig, ax = plt.subplots(figsize=(10, 4.2))
    x = np.arange(len(res)); w = 0.2
    bars = [('CSM: texels inside the view frustum', 'csm_cover', '#9db4c0'),
            ('Crosslight: texels inside the view frustum', None, '#f2b5a0'),
            ('CSM: texels that land on visible ground', 'csm_ground', '#29335c'),
            ('Crosslight: texels that land on visible ground', 'xl_ground', '#e4572e')]
    for k, (lab, key, col) in enumerate(bars):
        vals = [1.0 if key is None else r[1][key] for r in res]
        xs = x + (k-1.5)*w
        ax.bar(xs, [v*100 for v in vals], w, label=lab, color=col)
        for xx, v in zip(xs, vals): ax.text(xx, v*100+1.5, '%.0f%%' % (v*100), ha='center', fontsize=8)
    ax.set_xticks(x); ax.set_xticklabels([r[0] for r in res], fontsize=9); ax.set_ylabel('% of shadow-map texels')
    ax.set_ylim(0, 140); ax.legend(fontsize=8, loc='upper center', ncol=2); fig.tight_layout(); fig.savefig(f'{OUT}/utilisation.png', dpi=110)
