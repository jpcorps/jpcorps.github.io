import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'); plt.rcParams['font.family']='WenQuanYi Zen Hei'
import logging; logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)
steps=[("1. 뼈 이름 짝짓기","원본 Bip001 Pelvis ↔ 대상 Hips 같은\n이름표 프리셋 5종 (Mixamo, UE5, VRM…)"),
("2. 기본 자세 차이 재기","T자 원본과 A자 대상의 팔·다리 방향\n차이를 미리 계산해 둠"),
("3. 회전 옮기기","공통 방향 기준에서 부모 뼈부터\n'기본 자세에서 얼마나 돌았나'를 복사"),
("4. 몸 크기 맞추기","다리 길이 비율로 골반 높이와\n앞으로 가는 속도(보폭)를 줄이거나 늘림"),
("5. 발 붙이기","원본에서 발 닿는 구간을 찾아\n다리 IK로 발을 고정, 바닥 밑으로 못 꺼지게"),
("6. 굽고 내보내기","30/60fps 키로 굽고\nGLB 파일로 저장")]
fig,ax=plt.subplots(figsize=(13,5.4)); ax.axis('off'); ax.set_xlim(0,13); ax.set_ylim(0,5.4)
for i,(t,s) in enumerate(steps):
    r,cidx=divmod(i,3); x=0.3+cidx*4.3; y=3.0-r*2.3
    hl = i in (3,4)
    ax.add_patch(FancyBboxPatch((x,y),3.8,1.7,boxstyle='round,pad=0.05',fc='#e8eefa' if hl else '#f2f2f2',ec='#7f9fd4' if hl else '#aaa',lw=1.5))
    ax.text(x+0.15,y+1.35,t,fontsize=13,weight='bold',va='center')
    ax.text(x+0.15,y+0.6,s,fontsize=10.5,va='center',color='#333')
    if cidx<2: ax.annotate('',xy=(x+4.25,y+0.85),xytext=(x+3.9,y+0.85),arrowprops=dict(arrowstyle='->',lw=1.5,color='#666'))
ax.annotate('',xy=(0.9,2.75),xytext=(11.6,3.0),arrowprops=dict(arrowstyle='->',lw=1.2,color='#666',connectionstyle='arc3,rad=-0.08'))
ax.text(6.5,0.2,"1~3은 보통의 리타깃팅과 같고, 4~5(파란 칸)가 이 시험에서 차이를 만든 부분",ha='center',fontsize=11,color='#3b5c9a')
plt.tight_layout(); plt.savefig('fig/raa_pipeline.png',dpi=110); print('ok')
