import sys, time, subprocess, json, numpy as np, xatlas
from PIL import Image, ImageDraw
FOIL = '/home/user/work/ext/foil/target/release/foil'
MESH = '/home/user/work/meshes/'; OUT = '/home/user/work/out/'

def load_obj(path):
    V, VT, F, FT = [], [], [], []
    for line in open(path, errors='ignore'):
        p = line.split()
        if not p: continue
        if p[0] == 'v': V.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt': VT.append([float(x) for x in p[1:3]])
        elif p[0] == 'f':
            ids = [q.split('/') for q in p[1:]]
            vi = [int(i[0]) - 1 for i in ids]
            ti = [int(i[1]) - 1 if len(i) > 1 and i[1] else -1 for i in ids]
            for k in range(1, len(vi) - 1):
                F.append([vi[0], vi[k], vi[k+1]]); FT.append([ti[0], ti[k], ti[k+1]])
    return np.array(V), np.array(VT) if VT else None, np.array(F), np.array(FT)

def charts(FT, n_uv):
    parent = np.arange(n_uv)
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for t in FT:
        a = find(t[0])
        for b in t[1:]:
            b = find(b)
            if a != b: parent[b] = a
    return len({find(i) for i in np.unique(FT)})

def metrics(V, F, UV, FT):
    p = V[F]; u = UV[FT]
    a3 = 0.5*np.linalg.norm(np.cross(p[:,1]-p[:,0], p[:,2]-p[:,0]), axis=1)
    a2s = 0.5*((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1]) - (u[:,2,0]-u[:,0,0])*(u[:,1,1]-u[:,0,1]))
    a2 = np.abs(a2s)
    flips = int(np.sum(a2s < 0)) if np.sum(a2s < 0) < len(a2s)/2 else int(np.sum(a2s > 0))
    util = a2.sum()  # UVs live in [0,1]^2
    # symmetric Dirichlet per triangle, after one global scale so total areas match
    s = np.sqrt(a3.sum()/a2.sum())
    e1 = p[:,1]-p[:,0]; e2 = p[:,2]-p[:,0]
    x = e1/np.linalg.norm(e1, axis=1)[:,None]; nrm = np.cross(e1, e2); y = np.cross(nrm/np.linalg.norm(nrm,axis=1)[:,None], x)
    P = np.stack([np.stack([np.sum(e1*x,1), np.sum(e1*y,1)],1), np.stack([np.sum(e2*x,1), np.sum(e2*y,1)],1)], 2)
    Q = np.stack([(u[:,1]-u[:,0])*s, (u[:,2]-u[:,0])*s], 2)
    ok = (a2 > 1e-14) & (a3 > 1e-14)
    J = Q[ok] @ np.linalg.inv(P[ok])
    sv = np.linalg.svd(J, compute_uv=False)
    sd = 0.5*(sv[:,0]**2 + sv[:,1]**2 + sv[:,0]**-2 + sv[:,1]**-2)
    w = a3[ok]/a3[ok].sum(); order = np.argsort(sd); cw = np.cumsum(w[order])
    return dict(util=util, sd_mean=float((sd*w).sum()), sd_p95=float(sd[order][np.searchsorted(cw, 0.95)]), flips=flips)

def draw(UV, FT, path, title):
    S = 600; im = Image.new('RGB', (S, S+24), (250, 250, 250)); d = ImageDraw.Draw(im)
    for t in FT:
        pts = [(UV[i,0]*S, 24 + (1-UV[i,1])*S) for i in t]
        d.polygon(pts, fill=(120, 170, 230), outline=(40, 70, 120))
    d.text((6, 4), title, fill=(0, 0, 0)); im.save(path)

rows = []
for name in sys.argv[1:]:
    V, _, F, _ = load_obj(MESH + name + '.obj')
    # foil
    t0 = time.time()
    subprocess.run([FOIL, '--input', MESH+name+'.obj', '--output', f'/tmp/{name}_foil.obj', '--stats', f'/tmp/{name}_foil.json'], check=True, capture_output=True)
    tf = time.time() - t0
    Vf, UVf, Ff, FTf = load_obj(f'/tmp/{name}_foil.obj')
    mf = metrics(Vf, Ff, UVf, FTf); mf['charts'] = charts(FTf, len(UVf)); mf['ms'] = tf*1000
    # xatlas (default settings, same 1024 res and 4 px padding as foil defaults)
    t0 = time.time()
    atlas = xatlas.Atlas(); atlas.add_mesh(V.astype(np.float32), F.astype(np.uint32))
    po = xatlas.PackOptions(); po.resolution = 1024; po.padding = 4
    atlas.generate(pack_options=po)
    vmap, idx, uvs = atlas[0]; tx = time.time() - t0
    mx = metrics(V[vmap], idx, uvs, idx); mx['charts'] = atlas.chart_count; mx['ms'] = tx*1000
    rows.append((name, mx, mf))
    if name == 'spot':
        draw(uvs, idx, OUT+'spot_uv_xatlas.png', f'xatlas: {mx["charts"]} charts, {mx["util"]*100:.1f}% used')
        draw(UVf, FTf, OUT+'spot_uv_foil.png', f'foil: {mf["charts"]} charts, {mf["util"]*100:.1f}% used')
print(f'{"mesh":11}{"tool":8}{"charts":>7}{"used%":>7}{"sdMean":>8}{"sdP95":>8}{"flips":>6}{"ms":>8}')
for n, mx, mf in rows:
    for tool, m in (('xatlas', mx), ('foil', mf)):
        print(f'{n:11}{tool:8}{m["charts"]:7d}{m["util"]*100:7.1f}{m["sd_mean"]:8.3f}{m["sd_p95"]:8.3f}{m["flips"]:6d}{m["ms"]:8.0f}')
json.dump([(n, mx, mf) for n, mx, mf in rows], open(OUT+'uv_compare.json', 'w'), indent=1, default=float)
