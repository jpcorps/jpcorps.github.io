# 글 그림 만들기: python3 figs.py <원본 png 폴더> <출력 폴더>
import sys, os, glob
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle, FancyArrowPatch
from PIL import Image, ImageDraw, ImageFont
S, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 11})
FONT = ImageFont.truetype(glob.glob("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")[0], 30)

def src(name):
    p = glob.glob(f"{S}/{name}.*")[0]; return Image.open(p).convert("RGB")

def crop(im, box=(380, 160, 1540, 940)): return im.crop(box)

def row(names, labels, out, box=(380, 160, 1540, 940), w=640):
    ims = [crop(src(n), box) for n in names]
    h = int(ims[0].height * w / ims[0].width)
    sheet = Image.new("RGB", (w * len(ims) + 8 * (len(ims) - 1), h + 50), "white")
    d = ImageDraw.Draw(sheet)
    for i, (im, lb) in enumerate(zip(ims, labels)):
        x = i * (w + 8); sheet.paste(im.resize((w, h), Image.LANCZOS), (x, 50))
        tw = d.textlength(lb, font=FONT); d.text((x + (w - tw) / 2, 6), lb, fill="black", font=FONT)
    sheet.save(f"{O}/{out}", quality=88)

row(["01_no_hole", "02_hard_cut", "03_dither_cut"], ["구멍 없음", "하드 컷", "디더 컷"], "cuts.jpg")
row(["04_radius_small", "02_hard_cut", "05_radius_large"], ["반경 0.09", "반경 0.17 (기본)", "반경 0.32"], "radius.jpg")
row(["06a_sidewall_depthtest_on", "06b_sidewall_depthtest_off"], ["깊이 비교 켬", "깊이 비교 끔"], "depth.jpg", w=800)
row(["07c_shadow_naive_no_hole_ref", "02_hard_cut", "07a_shadow_fix_hard"], ["구멍 없을 때 그림자", "그냥 뚫었을 때", "그림자 패스는 안 뚫기"], "shadow.jpg")
row(["10_translucent", "07b_shadow_fix_dither"], ["반투명으로 흐리기", "디더 + 그림자 고정"], "translucent.jpg", w=800)

# 디더 확대 비교
z = src("11_dither_zoom_game-TSR_vs_HighResShot_vs_AAoff"); W = z.width // 3
sheet = Image.new("RGB", (z.width, z.height + 50), "white"); sheet.paste(z, (0, 50)); d = ImageDraw.Draw(sheet)
for i, lb in enumerate(["게임 화면 (TSR 켬)", "고해상도 캡처 한 장", "안티에일리어싱 끔"]):
    tw = d.textlength(lb, font=FONT); d.text((i * W + (W - tw) / 2, 6), lb, fill="black", font=FONT)
sheet.resize((1440, int((z.height + 50) * 1440 / z.width)), Image.LANCZOS).save(f"{O}/dither_zoom.jpg", quality=88)

# 머티리얼 그래프
g = src("12_graph_DitherShadowFix"); g.resize((1400, int(g.height * 1400 / g.width)), Image.LANCZOS).save(f"{O}/graph.jpg", quality=88)

# 원본 트윗 vs 재현
t = Image.open("orig_tweet.jpg").convert("RGB"); r = crop(src("13_game_window_Dither"), (380, 120, 1540, 900))
H = 560; t = t.resize((int(t.width * H / t.height), H), Image.LANCZOS); r = r.resize((int(r.width * H / r.height), H), Image.LANCZOS)
sheet = Image.new("RGB", (t.width + r.width + 10, H + 50), "white"); sheet.paste(t, (0, 50)); sheet.paste(r, (t.width + 10, 50)); d = ImageDraw.Draw(sheet)
for x0, w, lb in [(0, t.width, "원본 트윗 (@VFX_Therapy)"), (t.width + 10, r.width, "내 재현 (UE 5.2, 게임 화면)")]:
    tw = d.textlength(lb, font=FONT); d.text((x0 + (w - tw) / 2, 6), lb, fill="black", font=FONT)
sheet.save(f"{O}/tweet_vs_test.jpg", quality=88)

# 원리 도식: 옆에서 본 장면 / 화면 마스크 / 원작 방식
fig, axs = plt.subplots(1, 3, figsize=(15, 4.6))
ax = axs[0]; ax.set_title("① 옆에서 본 장면")
cam = np.array([0, 6.5]); ch = np.array([9, 0.9])
ax.add_patch(Rectangle((-0.5, 0), 13, -0.3, color="0.75"))
for x, h, c, n in [(4.2, 3.0, "#5a7f99", "앞벽"), (6.3, 2.6, "#c08a50", "앞벽"), (11.2, 3.4, "#b85c50", "뒷벽")]:
    ax.add_patch(Rectangle((x, 0), 0.35, h, color=c)); ax.text(x + 0.17, h + 0.25, n, ha="center", fontsize=10)
ax.add_patch(Rectangle((ch[0] - 0.25, 0), 0.5, 1.8, color="0.15")); ax.text(ch[0] + 0.45, 1.0, "캐릭터", ha="left", fontsize=10)
ax.add_patch(Polygon([[0.3, 6.7], [-0.4, 6.7], [-0.4, 6.2], [0.3, 6.2]], color="0.3")); ax.text(0, 7.0, "카메라", ha="center", fontsize=10)
v = ch - cam; v /= np.linalg.norm(v); n = np.array([-v[1], v[0]])
for s in (1, -1):
    e = ch + s * n * 1.3 + v * 0.5; ax.plot([cam[0], e[0]], [cam[1], e[1]], color="tab:orange", lw=1.2)
dp = cam + v * (np.linalg.norm(ch - cam) - 0.9)
ax.plot([dp[0] - n[0] * 2.5, dp[0] + n[0] * 2.5], [dp[1] - n[1] * 2.5, dp[1] + n[1] * 2.5], "--", color="tab:red")
ax.text(6.6, 4.4, "캐릭터 깊이 − 60cm", color="tab:red", fontsize=9)
ax.text(2.0, -1.2, "주황 원뿔 = 화면 위 원 / 빨간 선보다 카메라 쪽만 뚫음", fontsize=9)
ax.set_xlim(-1, 12.5); ax.set_ylim(-1.6, 7.6); ax.set_aspect("equal"); ax.axis("off")

ax = axs[1]; ax.set_title("② 픽셀마다 하는 계산")
yy, xx = np.mgrid[0:90, 0:160]; dist = np.hypot((xx - 80) / 90, (yy - 45) / 90)
soft = np.clip((dist - 0.17 * 0.55) / (0.17 * 0.45), 0, 1)
ax.imshow(soft, cmap="gray", extent=(0, 16, 0, 9)); ax.add_patch(Circle((8, 4.5), 1.53, fill=False, ec="tab:orange", lw=2))
ax.text(8, -0.9, "화면에서 캐릭터까지 거리 → 0(뚫음)~1(남김)\n× 깊이 조건 → 디더로 Opacity Mask", ha="center", fontsize=9.5)
ax.set_xlim(0, 16); ax.set_ylim(-2.2, 9); ax.axis("off")

ax = axs[2]; ax.set_title("③ 원작(@artofsully) 방식")
ax.add_patch(Rectangle((-0.5, 0), 13, -0.3, color="0.75"))
ax.add_patch(Rectangle((5.2, 0), 0.35, 3.2, color="#c08a50")); ax.add_patch(Rectangle((ch[0] - 0.25, 0), 0.5, 1.8, color="0.15"))
ax.add_patch(Polygon([[0.3, 6.7], [-0.4, 6.7], [-0.4, 6.2], [0.3, 6.2]], color="0.3"))
hit = ch + (cam - ch) * 0.42
ax.annotate("", xy=cam + v * 0.6, xytext=ch, arrowprops=dict(arrowstyle="->", color="tab:blue", lw=1.5))
ax.add_patch(Circle(hit, 1.4, color="tab:blue", alpha=0.25)); ax.plot(*hit, "o", color="tab:blue")
ax.text(hit[0] + 0.6, hit[1] + 1.6, "부딪힌 점에 구(스피어 마스크)\n위치는 Lerp로 부드럽게", fontsize=9, color="tab:blue")
ax.text(2.0, -1.2, "캐릭터 → 카메라로 구를 쏴서 벽을 찾음", fontsize=9)
ax.set_xlim(-1, 12.5); ax.set_ylim(-1.6, 7.6); ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig(f"{O}/how.png", dpi=110); plt.close(fig)

# 성능
fig, ax = plt.subplots(figsize=(7, 3))
names = ["불투명 벽", "하드 컷", "디더 컷"]; ms = [6.57, 6.87, 6.93]; fps = [152.3, 145.5, 144.3]
b = ax.barh(names[::-1], ms[::-1], color=["tab:orange", "tab:blue", "0.6"])
for i, (m, f) in enumerate(zip(ms[::-1], fps[::-1])): ax.text(m + 0.03, i, f"{m:.2f} ms ({f} fps)", va="center", fontsize=10)
ax.set_xlim(6.0, 7.4); ax.set_xlabel("한 프레임 시간 (ms, 낮을수록 좋음)  ·  RTX 3080, 1920×1080, 단순 장면")
ax.spines[["top", "right"]].set_visible(False); fig.tight_layout(); fig.savefig(f"{O}/perf.png", dpi=110); plt.close(fig)
print("ok")
