import json, math, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'); plt.rcParams['font.family']='WenQuanYi Zen Hei'
import logging; logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)
names={'xbot':'X Bot','vrm':'VRoid','monster':'괴물 흉내'}; cn={'Walk':'걷기','Run':'뛰기'}
rows=[]
for lab in ['xbot','vrm','monster']:
    d=json.load(open(f'out2_{lab}.json'))
    for clip in ['Walk','Run']:
        c=d['clips'][clip]; vals=[]
        for m in ['base','raa']:
            feet=c[m]['feet']; mx=0
            for si,s in enumerate(['left','right']):
                for seg in c['contacts'][s]:
                    st=0
                    for f in range(seg['start']+1,min(seg['end'],c['N']-2)+1):
                        a=feet[f-1][si]; b=feet[f][si]; st+=math.hypot(b[0]-a[0],b[2]-a[2])
                    mx=max(mx,st)
            vals.append(mx*100)
        rows.append((f"{names[lab]}\n{cn[clip]}",*vals))
fig,ax=plt.subplots(figsize=(10,4.6))
x=np.arange(len(rows)); w=0.38
b1=ax.bar(x-w/2,[r[1] for r in rows],w,color='#d98b80',label='단순 회전 복사')
b2=ax.bar(x+w/2,[r[2] for r in rows],w,color='#7f9fd4',label='RAA')
for b in list(b1)+list(b2): ax.text(b.get_x()+b.get_width()/2,b.get_height()+0.8,f"{b.get_height():.0f}" if b.get_height()>=1.5 else f"{b.get_height():.1f}",ha='center',fontsize=10)
ax.set_xticks(x); ax.set_xticklabels([r[0] for r in rows],fontsize=11)
ax.set_ylabel('한 번 딛는 동안 발이 미끄러진 거리 (cm, 최대)')
ax.spines[['top','right']].set_visible(False); ax.legend(frameon=False,fontsize=11)
ax.set_title('발 미끄러짐: 낮을수록 좋음 (0이면 발이 땅에 딱 붙음)',fontsize=13)
plt.tight_layout(); plt.savefig('fig/slide_bar.png',dpi=110); print(rows)
