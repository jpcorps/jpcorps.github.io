# Hy3D PolyGen 3.0 test figures (jpcorps.com 2026-12-26)
# Inputs: src/ (cropped site screenshots, my renders). Output: *.jpg / *.png in this folder.
# python3 make_figures.py   (needs pillow, matplotlib, numpy)
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
FONT = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
BG = (30, 31, 36)


def font(sz):
    return ImageFont.truetype(FONT, sz)


def load(name, h=None, w=None):
    im = Image.open(os.path.join(SRC, name)).convert('RGB')
    if h:
        im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    if w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    return im


def row(panels, labels, out, h=420, pad=14, top=54, bottom=0, note=None):
    ims = [load(p, h=h) for p in panels]
    W = sum(i.width for i in ims) + pad * (len(ims) + 1)
    H = h + top + pad + (34 if note else 0)
    c = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(c)
    x = pad
    for im, lab in zip(ims, labels):
        c.paste(im, (x, top))
        d.text((x + 4, 12), lab, fill=(235, 235, 240), font=font(24))
        x += im.width + pad
    if note:
        d.text((pad, top + h + 8), note, fill=(170, 170, 178), font=font(18))
    c.save(os.path.join(HERE, out), quality=88)


# 1. original tweet vs my test
row(['orig_tweet.jpg', 'polygen_crate_v30_4000.jpg'],
    ['원글 트윗 (탱크 예시)', '내 시험: 상자 → 4,000면 쿼드 (V3.0)'],
    'tweet_vs_test.jpg', h=430)

# 2. test inputs
row(['crate_input_front_back.png', 'armadillo_input_back.png', 'crate_photo_input.png'],
    ['① 상자 고폴리 179,012 삼각형 (앞/뒤)', '② 아르마딜로 99,976 삼각형', '③ 상자 사진 1장'],
    'inputs.jpg', h=360)

# 3. crate: Pro / flash / slot side
row(['polygen_crate_v30_4000.jpg', 'polygen_crate_flash_4000.jpg', 'polygen_crate_v30_back_zoom.png'],
    ['V3.0 (22초)', 'V3.0 flash (13초)', 'V3.0 홈 있는 면 확대'],
    'crate_polygen.jpg', h=330)

# 4. crate: PolyGen vs plain triangle decimation (same budget)
row(['polygen_crate_v30_4000.jpg', 'crate_qem_front.png'],
    ['PolyGen V3.0: 3,726 삼각형 분량', '일반 삼각형 줄이기(QEM): 3,700 삼각형'],
    'crate_vs_qem.jpg', h=400)

# 5. armadillo
row(['armadillo_input_back.png', 'polygen_armadillo_v30_back.jpg', 'armadillo_qem_back.png', 'polygen_armadillo_v30_side.jpg'],
    ['원본 99,976', 'PolyGen V3.0 4,000', 'QEM 4,348 삼각형', 'PolyGen 옆모습'],
    'armadillo.jpg', h=380)

# 6. image -> low poly
row(['crate_photo_input.png', 'polygen_crate_img2low.jpg', 'polygen_crate_img2low_zoom.png'],
    ['넣은 사진', 'PolyGen 이미지→로우폴리 (24초)', '구멍 부분 확대'],
    'img2low.jpg', h=330)

# 7. numbers chart (static PNG, light surface)
font_manager.fontManager.addfont(FONT)
plt.rcParams['font.family'] = 'WenQuanYi Zen Hei'
plt.rcParams['axes.unicode_minus'] = False
BLUE, ORANGE, GRAY = '#257de0', '#f47230', '#9a9a9a'
INK, INK2 = '#191919', '#666666'

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), dpi=130)
fig.patch.set_facecolor('white')

# left: quad share and valence-4 share per run
runs = ['상자 V3.0', '상자 flash', '이미지→상자', '아르마딜로']
quad = [87.7, 94.5, 90.1, 74.5]
v4 = [83.2, None, 84.9, 47.4]   # share of vertices with 4 edges (flash: not measured)
ax = axes[0]
x = np.arange(len(runs))
ax.bar(x - 0.19, quad, 0.36, color=BLUE, label='쿼드 비율')
ax.bar([i + 0.19 for i, v in zip(x, v4) if v is not None], [v for v in v4 if v is not None], 0.36, color=ORANGE, label='모서리 4개짜리 점 비율')
ax.axhline(88.6, color=GRAY, lw=1.5, ls='--')
ax.text(3.55, 89.8, '발표 평균 88.6%', ha='right', va='bottom', color=INK2, fontsize=10)
for i, q in enumerate(quad):
    ax.text(i - 0.19, q + 1, f'{q:.0f}', ha='center', va='bottom', color=INK, fontsize=10)
for i, v in enumerate(v4):
    if v is not None:
        ax.text(i + 0.19, v + 1, f'{v:.0f}', ha='center', va='bottom', color=INK, fontsize=10)
ax.set_xticks(x, runs, color=INK)
ax.set_ylim(0, 120)
ax.set_ylabel('%', color=INK2)
ax.set_title('얼마나 쿼드인가 (4,000면 설정)', color=INK, fontsize=13)
ax.legend(frameon=False, loc='upper left', ncol=2, fontsize=10)

# right: mean error vs plain decimation, % of model size
ax = axes[1]
labels = ['상자\n(크기 2m 기준)', '아르마딜로\n(키 기준)']
pg = [0.045, 0.20]    # PolyGen V3.0 mean GT->result distance, % of size
qem = [0.025, 0.10]   # QEM decimation same budget
x = np.arange(2)
ax.bar(x - 0.19, pg, 0.36, color=BLUE, label='PolyGen V3.0')
ax.bar(x + 0.19, qem, 0.36, color=GRAY, label='일반 삼각형 줄이기(QEM)')
for i in range(2):
    ax.text(i - 0.19, pg[i] + 0.004, f'{pg[i]:.3g}%', ha='center', va='bottom', color=INK, fontsize=10)
    ax.text(i + 0.19, qem[i] + 0.004, f'{qem[i]:.3g}%', ha='center', va='bottom', color=INK, fontsize=10)
ax.set_xticks(x, labels, color=INK)
ax.set_ylim(0, 0.25)
ax.set_ylabel('평균 거리 오차 (모델 크기 대비 %)', color=INK2)
ax.set_title('원본 모양에서 얼마나 벗어났나 (낮을수록 좋음)', color=INK, fontsize=13)
ax.legend(frameon=False, loc='upper left', fontsize=10)

for ax in axes:
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.spines['left'].set_color('#cccccc')
    ax.spines['bottom'].set_color('#cccccc')
    ax.tick_params(colors=INK2)
    ax.grid(axis='y', color='#eeeeee')
    ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(os.path.join(HERE, 'numbers.png'), facecolor='white')
print('done')
