import numpy as np
from PIL import Image, ImageDraw, ImageFont
rng = np.random.default_rng(1)
OUT = '/home/user/work/out/'
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)

# ---------- smooth value noise ----------
def vnoise(shape, cells, seed):
    r = np.random.default_rng(seed).random((cells[0]+2, cells[1]+2))
    ys = np.linspace(0, cells[0], shape[0]); xs = np.linspace(0, cells[1], shape[1])
    y0 = ys.astype(int); x0 = xs.astype(int); fy = ys - y0; fx = xs - x0
    fy = fy*fy*(3-2*fy); fx = fx*fx*(3-2*fx)
    a = r[y0][:, x0]; b = r[y0][:, x0+1]; c = r[y0+1][:, x0]; d = r[y0+1][:, x0+1]
    return (a*(1-fx) + b*fx)*(1-fy)[:, None] + (c*(1-fx) + d*fx)*fy[:, None]

# ---------- 1. line boil ----------
def character_paths():
    t = np.linspace(0, 2*np.pi, 200)
    head = np.stack([100+38*np.cos(t), 70+40*np.sin(t)], 1)
    body = np.array([[70, 110], [60, 190], [140, 190], [130, 110]])
    eyeL = np.stack([86+5*np.cos(t), 64+7*np.sin(t)], 1); eyeR = eyeL + [28, 0]
    smile = np.stack([100+16*np.cos(np.linspace(0.3, np.pi-0.3, 40)), 82+10*np.sin(np.linspace(0.3, np.pi-0.3, 40))], 1)
    return [head, body, eyeL, eyeR, smile]

def resample(p, step=3):
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg)])
    s = np.arange(0, L[-1], step); return np.stack([np.interp(s, L, p[:, 0]), np.interp(s, L, p[:, 1])], 1)

def boil_frame(seed, amp):
    img = Image.new('L', (200, 210), 245); d = ImageDraw.Draw(img)
    r = np.random.default_rng(seed)
    for p in character_paths():
        q = resample(p)
        # low-frequency wobble: random offsets at a few control points, smoothly interpolated
        k = max(4, len(q)//12); ctrl = r.normal(0, amp, (k, 2))
        idx = np.linspace(0, k-1, len(q))
        off = np.stack([np.interp(idx, np.arange(k), ctrl[:, 0]), np.interp(idx, np.arange(k), ctrl[:, 1])], 1)
        q = q + off
        w = 2 + r.random()  # slight width change too
        d.line([tuple(x) for x in q], fill=20, width=int(round(w)), joint='curve')
    return img

def lineboil_gif():
    variants = [('static', 0, 1), ('boil amp 0.8, on twos', 0.8, 2), ('boil amp 3, on ones', 3.0, 1)]
    frames = []
    for f in range(24):
        canvas = Image.new('RGB', (620, 240), (245, 245, 245)); d = ImageDraw.Draw(canvas)
        for i, (name, amp, hold) in enumerate(variants):
            key = f // hold
            im = boil_frame(1000*i + key if amp > 0 else 0, amp)
            canvas.paste(im.convert('RGB'), (10 + i*205, 25))
            d.text((14 + i*205, 5), name, fill=(40, 40, 40), font=FONT)
        frames.append(canvas)
    frames[0].save(OUT+'lineboil.gif', save_all=True, append_images=frames[1:], duration=1000//24, loop=0)

# ---------- 2. stylised fire: horizontal offset noise with height-dependent delay ----------
H, W = 160, 90
yy, xx = np.mgrid[0:H, 0:W]
height = 1 - yy/(H-1)                       # 0 at base, 1 at top
N = vnoise((400, 1), (30, 1), 7)[:, 0]*2-1  # 1D noise over time for sway
DETAIL = [vnoise((H*3, W), (24, 8), s) for s in (3, 4)]

def fire_frame(t, delay):
    # sway sampled at time (t - delay*height): upper flame repeats the base motion later
    ti = (t + 100 - delay*height*40)
    sway = np.interp(ti, np.arange(len(N)), N)*14*height**1.3
    scroll = int(t*3) % (H*2)
    det = DETAIL[0][scroll:scroll+H]*0.6 + DETAIL[1][(scroll*2) % (H*2):(scroll*2) % (H*2)+H]*0.4
    xc = (xx - W/2 - sway)/(W*0.32*(1-height*0.75)+1e-3)
    shape = 1 - xc**2 - height*1.05 + (det-0.5)*0.9*height
    v = np.clip(shape*2.2, 0, 1)
    col = np.stack([np.clip(v*1.6, 0, 1), np.clip(v*1.2-0.25, 0, 1), np.clip(v*1.5-1.0, 0, 1)], -1)
    return (col*255).astype(np.uint8)

def fire_gif():
    frames = []
    for t in range(90):
        canvas = Image.new('RGB', (2*W+60, H+30), (12, 12, 16)); d = ImageDraw.Draw(canvas)
        for i, (name, dl) in enumerate([('no delay', 0.0), ('Y delay', 1.0)]):
            canvas.paste(Image.fromarray(fire_frame(t, dl)), (15 + i*(W+30), 25))
            d.text((15 + i*(W+30), 5), name, fill=(220, 220, 220), font=FONT)
        frames.append(canvas.resize((canvas.width*2, canvas.height*2), Image.NEAREST))
    frames[0].save(OUT+'fire_ydelay.gif', save_all=True, append_images=frames[1:], duration=40, loop=0)

lineboil_gif(); fire_gif(); print('ok')
