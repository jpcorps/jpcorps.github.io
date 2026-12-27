import json, numpy as np, matplotlib, sys
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'); plt.rcParams['font.family']='WenQuanYi Zen Hei'
import logging; logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)
from render import draw
lab, clip = sys.argv[1], sys.argv[2]
d=json.load(open(f'out2_{lab}.json')); c=d['clips'][clip]; L=d['legLen']; floor=d['restMin']
keys=[k for k in sorted(c['raa']['renders'],key=int)]
seg=max(c['contacts']['left'],key=lambda s:s['end']-s['start'])
inside=[k for k in keys if seg['start']<=int(k)<=min(seg['end'],c['N']-2)][:3]
fig,axs=plt.subplots(1,2,figsize=(13,6.2))
titles={'base':'단순 회전 복사','raa':'RAA'}
cols={'base':(0.85,0.55,0.5),'raa':(0.55,0.68,0.88)}
alphas=[0.35,0.6,1.0]
for ax,m in zip(axs,['base','raa']):
    feet=np.array(c[m]['feet'])
    zs=[]
    for a,k in zip(alphas,inside):
        x0,x1,_,_=draw(ax,c[m]['renders'][k]['tris'],'side',cols[m],alpha=a); zs+=[x0,x1]
    f0=feet[int(inside[0]),0]; 
    ax.axvline(f0[2],color='#c0392b',ls='--',lw=1.2)
    for k in inside:
        f=feet[int(k),0]; ax.plot(f[2],f[1],'o',color='#c0392b',ms=7,mec='white')
    slide=(feet[int(inside[-1]),0,2]-f0[2])*100
    ax.axhline(floor,color='#888',lw=1)
    ax.set_xlim(min(zs)-0.15,max(zs)+0.15); ax.set_ylim(floor-0.1,floor+1.75); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(f"{titles[m]}: 왼발이 {abs(slide):.0f}cm 밀림",fontsize=14)
fig.suptitle(f"왼발이 땅을 딛고 있는 동안의 3프레임 (흐림→진함 순). 빨간 점 = 왼발, 점선 = 딛기 시작한 자리",fontsize=12)
plt.tight_layout(); plt.savefig(f'fig/strip_{lab}_{clip}.png',dpi=110); print('ok',inside)
