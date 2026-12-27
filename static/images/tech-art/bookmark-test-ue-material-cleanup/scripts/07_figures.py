"""Labelled web figures (jpg) from the full-size captures."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
O='../Out/'; W=sys.argv[1]; os.makedirs(W,exist_ok=True); F=lambda z:ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',z)
def lab(im,t):
    c=Image.new('RGB',(im.width,im.height+54),(20,20,22)); c.paste(im,(0,54)); ImageDraw.Draw(c).text((16,9),t,fill=(240,240,240),font=F(26)); return c
def fitw(im,w): return im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
def stack(ims,name,horizontal=False,q=86):
    if horizontal: c=Image.new('RGB',(sum(i.width for i in ims)+12*(len(ims)-1),max(i.height for i in ims)),(20,20,22)); x=0
    else: c=Image.new('RGB',(max(i.width for i in ims),sum(i.height for i in ims)+12*(len(ims)-1)),(20,20,22)); x=0
    for i in ims: c.paste(i,(x,0) if horizontal else (0,x)); x+=(i.width if horizontal else i.height)+12
    c.save(W+'/'+name,quality=q,optimize=True); print(name,c.size,os.path.getsize(W+'/'+name)//1024,'KB')
op=lambda n:Image.open(O+n+'.png').convert('RGB'); G=(516,105,2520,1360)
stack([lab(fitw(op('ed_messy_fit').crop((880,330,1940,1150)),1500),'정리 전 (UE 5.2 머티리얼 에디터)'),lab(fitw(op('ed_clean_fit').crop((880,360,2340,1100)),1500),'정리 후')],'01_editor_before_after.jpg')
stack([lab(fitw(op('ed_messy_zoom').crop(G),1500),'정리 전 확대'),lab(fitw(op('ed_clean_zoom').crop(G),1500),'정리 후 확대')],'02_editor_zoom_before_after.jpg')
stack([lab(fitw(op('t3d_before'),1500),'정리 전: 노드 260, 보라 = 고아 58, 빨강 = 1200 넘는 선 54'),lab(fitw(op('t3d_after'),1500),'정리 후: 노드 202, 고아 0, 겹침 0, 빨강 선은 아직 40')],'03_t3d_before_after.jpg')
stack([lab(fitw(op('t3d_after_planned_boxes'),1500),'계획한 구역 7개 (상자는 직접 그린 것. 5.2 에디터에는 만들 수 없었음)')],'04_t3d_planned_boxes.jpg')
stack([lab(fitw(op('t3d_builtin'),1500),'비교: 엔진 기본 자동 정렬. 고아 58 그대로, 1200 넘는 선 41, 겹친 노드 68')],'05_t3d_builtin_layout.jpg')
stack([lab(fitw(op('render_A2'),1200),'왼쪽 원본 / 오른쪽 정리본'),lab(fitw(op('render_swap1'),1200),'머티리얼을 서로 바꿈: 왼쪽 정리본 / 오른쪽 원본')],'06_render_swap.jpg')
z=op('ed_comment_zoom').crop((1420,470,2020,870)).resize((1200,800),Image.LANCZOS); d=ImageDraw.Draw(z); d.ellipse((180,241,230,291),outline=(255,210,0),width=4); d.text((240,250),'<- 제목·색을 넣은 코멘트 (5. NORMAL)',fill=(255,210,0),font=F(24))
stack([lab(z,'5.2에서 파이썬으로 만든 코멘트: 크기가 0이라 상자 대신 점만 찍힘 (노란 표시는 설명용)')],'07_comment_zero_size.jpg')
