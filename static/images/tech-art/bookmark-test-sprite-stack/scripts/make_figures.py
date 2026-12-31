"""그림·숫자 만들기. python3 make_figures.py  (numpy+matplotlib, 1분 남짓)"""
import json, time, numpy as np, sim, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'WenQuanYi Zen Hei'; plt.rcParams['axes.unicode_minus'] = False
OUT = '../'; R = {}
W, H = 960, 540

def img(T): return np.clip(T.col, 0, 255).astype(np.uint8)

# 1) 개념 그림: 나무 한 그루를 층으로 자르고 쌓기
sim.rng = np.random.default_rng(3)
V, M = sim.tree()
fig = plt.figure(figsize=(12, 3.6))
zs = [1, 4, 6, 8, 10, 12]
for k, z in enumerate(zs):
    a = fig.add_subplot(1, len(zs)+2, k+1)
    t = np.where(M[:, :, z][..., None], V[:, :, z], 40).astype(np.uint8)
    a.imshow(np.transpose(t, (1, 0, 2)), interpolation='nearest'); a.set_title(f'{z+1}층', fontsize=11); a.axis('off')
a = fig.add_subplot(1, len(zs)+2, (len(zs)+1, len(zs)+2))
cam = sim.fit_cam([(0, 0, V, M)], 30, 50, 360, 300, 30)
T, _ = sim.render([(0, 0, V, M)], cam, 'stack'); a.imshow(img(T)); a.set_title('14장을 위로 조금씩 밀어 쌓은 결과', fontsize=11); a.axis('off')
plt.savefig(OUT+'fig1_concept.png', dpi=110, bbox_inches='tight'); plt.close()

# 2) 같은 장면, 세 가지 카메라 각도
objs, _ = sim.make_scene(max_h=24)
fig, ax = plt.subplots(3, 2, figsize=(13, 11.2))
for r, p in enumerate([55, 30, 12]):
    cam = sim.fit_cam(objs, 30, p, W, H)
    for c, m in enumerate(['stack', 'voxel']):
        T, _ = sim.render(objs, cam, m); ax[r, c].imshow(img(T)); ax[r, c].axis('off')
        ax[r, c].set_title(f"{'스프라이트 스택' if m=='stack' else '복셀 메시'} · 카메라 {p}도", fontsize=13)
plt.tight_layout(); plt.savefig(OUT+'fig2_views.png', dpi=80); plt.close()

# 3) 가까이서: 건물 하나, 카메라를 눕힐수록
sim.rng = np.random.default_rng(11)
bV, bM = sim.building(12, 12, 20)
one = [(0, 0, bV, bM)]
fig, ax = plt.subplots(2, 3, figsize=(13, 8.4))
for c, p in enumerate([50, 18, 6]):
    cam = sim.fit_cam(one, 25, p, 420, 420, 30)
    for r, m in enumerate(['stack', 'voxel']):
        T, _ = sim.render(one, cam, m); ax[r, c].imshow(img(T), interpolation='nearest'); ax[r, c].axis('off')
        ax[r, c].set_title(f"{'스프라이트 스택' if m=='stack' else '복셀 메시'} · {p}도", fontsize=13)
plt.tight_layout(); plt.savefig(OUT+'fig3_paper.png', dpi=85); plt.close()

# 4) 기본 장면 숫자 + 겹쳐 그리기 지도
cam = sim.fit_cam(objs, 30, 55, W, H)
res = {}
for m in ['stack', 'voxel']:
    for order in ['front', 'back']:
        t0 = time.time(); T, n = sim.render(objs, cam, m, order)
        res[f'{m}_{order}'] = dict(quads=n, raster=int(T.raster.sum()), alpha=int(T.alpha.sum()),
                                  early=int(T.early.sum()), covered=int((T.z > -1e8).sum()))
        if order == 'front': res[m+'_map'] = T.raster.copy()
T, n = sim.render(objs, cam, 'stack', 'front', trim=True)
res['stack_trim'] = dict(quads=n, raster=int(T.raster.sum()), alpha=int(T.alpha.sum()), early=int(T.early.sum()))
tot, greedy = sim.count_faces(objs)
nslices = sum(int(M.any((0, 1)).sum()) for _, _, _, M in objs)
texels = sum(M.shape[0]*M.shape[1]*int(M.any((0, 1)).sum()) for _, _, _, M in objs)
R['base'] = {k: v for k, v in res.items() if not k.endswith('_map')}
R['base'].update(dict(screen=W*H, faces_all=tot, faces_greedy=greedy, slices=nslices,
                     slice_tex_bytes=texels*4, greedy_mesh_bytes=greedy*4*16 + greedy*6*4,
                     voxels=int(sum(M.sum() for *_, M in objs)), scale=cam.s))
fig, ax = plt.subplots(1, 2, figsize=(14, 4.6))
vmax = max(res['stack_map'].max(), 1)
for a, m, t in [(ax[0], 'stack_map', '스프라이트 스택'), (ax[1], 'voxel_map', '복셀 메시')]:
    im = a.imshow(res[m], cmap='magma', vmin=0, vmax=vmax); a.axis('off')
    a.set_title(f'{t}: 한 픽셀에 셰이더가 몇 번 도나 (최대 {res[m].max()}번)', fontsize=13)
fig.colorbar(im, ax=ax, fraction=0.025)
plt.savefig(OUT+'fig4_overdraw.png', dpi=80, bbox_inches='tight'); plt.close()

# 5) 건물을 높일수록
sweep = []
for mh in [8, 16, 32, 64]:
    o, _ = sim.make_scene(max_h=mh)
    c = sim.fit_cam(o, 30, 55, W, H)
    row = dict(max_h=mh)
    for m in ['stack', 'voxel']:
        for order in ['front', 'back']:
            T, n = sim.render(o, c, m, order)
            cov = int((T.z > -1e8).sum())
            row[f'{m}_{order}'] = dict(quads=n, raster=int(T.raster.sum()), early=int(T.early.sum()), covered=cov)
    T, n = sim.render(o, c, 'stack', 'front', trim=True)
    row['stack_trim'] = dict(quads=n, raster=int(T.raster.sum()))
    sweep.append(row); print(mh, 'done')
R['sweep'] = sweep
hs = [r['max_h'] for r in sweep]
def f(key, fld): return [r[key][fld]/r['stack_front']['covered'] for r in sweep]
fig, ax = plt.subplots(figsize=(8.5, 5))
ax.plot(hs, f('stack_front', 'raster'), 'o-', c='#d9534f', lw=2.5, label='스택: 사각형 전체에 셰이더 (정렬 안 함, 한 번에 그림)')
ax.plot(hs, f('stack_trim', 'raster'), 's--', c='#f0ad4e', lw=2, label='스택: 층마다 빈칸 잘라 낸 사각형')
ax.plot(hs, f('stack_front', 'early'), '^:', c='#a05cc0', lw=2, label='스택: 앞에서 뒤로 정렬 + 깊이 먼저 검사')
ax.plot(hs, f('voxel_back', 'raster'), 'd-', c='#5bc0de', lw=2, label='복셀 메시: 뒤에서 앞으로(최악)')
ax.plot(hs, f('voxel_front', 'early'), 'o-', c='#337ab7', lw=2.5, label='복셀 메시: 앞에서 뒤로(최선)')
ax.set_xscale('log', base=2); ax.set_xticks(hs); ax.set_xticklabels([f'{h}층' for h in hs])
ax.set_xlabel('가장 높은 건물의 층(복셀) 수'); ax.set_ylabel('화면에 보이는 픽셀 1개당 셰이더 실행 수')
ax.grid(alpha=.3); ax.legend(fontsize=9.5); ax.set_ylim(0, None)
plt.tight_layout(); plt.savefig(OUT+'fig5_sweep.png', dpi=100); plt.close()
json.dump(R, open(OUT+'result.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps(R['base'], indent=1))
for r in sweep: print(r)
