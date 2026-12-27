import json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from render import *
fm.fontManager.addfont("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"); plt.rcParams["font.family"]="WenQuanYi Zen Hei"
items=[("원본: Soldier\n(Mixamo 뼈, 걷기·뛰기 클립)",json.load(open('src_rest.json')),(0.55,0.6,0.5)),
       ("대상 1: X Bot\n(Mixamo 뼈, 사람 비율)",json.load(open('out2_xbot.json'))['rest'],(0.62,0.70,0.85)),
       ("대상 2: VRoid 캐릭터\n(VRM 뼈, 작고 A자 자세)",json.load(open('out2_vrm.json'))['rest'],(0.85,0.65,0.7)),
       ("대상 3: '괴물' 흉내\n(X Bot 다리 55%, 팔 145%)",json.load(open('out2_monster.json'))['rest'],(0.7,0.62,0.85))]
fig,axs=plt.subplots(1,4,figsize=(13,5.2))
for ax,(t,tr,c) in zip(axs,items):
    x0,x1,y0,y1=draw(ax,tr,'front',c); cx=(x0+x1)/2
    setup(ax,(cx-1.05,cx+1.05),(-0.05,2.0)); ax.axhline(y0,color='0.6',lw=1); ax.set_title(t,fontsize=12)
fig.suptitle("시험에 쓴 캐릭터 (전부 공개 샘플). 같은 걷기·뛰기를 셋에게 옮긴다",fontsize=14)
plt.tight_layout(); plt.savefig('fig/raa_characters.png',dpi=110); print('ok')
