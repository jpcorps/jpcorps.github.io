import numpy as np, colorsys
from PIL import Image, ImageDraw, ImageFont

def s2l(c): c=np.asarray(c,float); return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def l2s(c): c=np.clip(np.asarray(c,float),0,1); return np.where(c<=0.0031308,c*12.92,1.055*c**(1/2.4)-0.055)
def lin2oklab(c):
    M1=np.array([[0.4122214708,0.5363325363,0.0514459929],[0.2119034982,0.6806995451,0.1073969566],[0.0883024619,0.2817188376,0.6299787005]])
    M2=np.array([[0.2104542553,0.7936177850,-0.0040720468],[1.9779984951,-2.4285922050,0.4505937099],[0.0259040371,0.7827717662,-0.8086757660]])
    return M2@np.cbrt(M1@c)
def oklab2lin(L):
    M2i=np.linalg.inv(np.array([[0.2104542553,0.7936177850,-0.0040720468],[1.9779984951,-2.4285922050,0.4505937099],[0.0259040371,0.7827717662,-0.8086757660]]))
    M1i=np.linalg.inv(np.array([[0.4122214708,0.5363325363,0.0514459929],[0.2119034982,0.6806995451,0.1073969566],[0.0883024619,0.2817188376,0.6299787005]]))
    return M1i@((M2i@L)**3)

def grad(a,b,mode,n):
    a=np.array(a)/255; b=np.array(b)/255; out=[]
    for t in np.linspace(0,1,n):
        if mode=='sRGB lerp': c=a+(b-a)*t
        elif mode=='linear lerp': c=l2s(s2l(a)+(s2l(b)-s2l(a))*t)
        elif mode=='HSV lerp (UE tip)':
            ha=np.array(colorsys.rgb_to_hsv(*a)); hb=np.array(colorsys.rgb_to_hsv(*b))
            h=ha+(hb-ha)*t  # plain lerp, like wiring RGBtoHSV->Lerp->HSVtoRGB
            c=np.array(colorsys.hsv_to_rgb(h[0]%1,h[1],h[2]))
        elif mode=='HSV, shortest hue':
            ha=np.array(colorsys.rgb_to_hsv(*a)); hb=np.array(colorsys.rgb_to_hsv(*b))
            dh=((hb[0]-ha[0]+0.5)%1)-0.5
            h=ha+(hb-ha)*t; h[0]=ha[0]+dh*t
            c=np.array(colorsys.hsv_to_rgb(h[0]%1,h[1],h[2]))
        elif mode=='OKLab lerp':
            la=lin2oklab(s2l(a)); lb=lin2oklab(s2l(b)); c=l2s(oklab2lin(la+(lb-la)*t))
        out.append(np.clip(c,0,1))
    return np.array(out)

def metrics(g):
    lin=s2l(g); lum=lin@np.array([0.2126,0.7152,0.0722])
    sat=(g.max(1)-g.min(1))/np.maximum(g.max(1),1e-6)
    ok=np.array([lin2oklab(x) for x in lin]); L=ok[:,0]
    return sat.min(), np.abs(np.diff(L)).max()*len(L), L.min(), L.max()

pairs=[('Red to Green',(230,30,30),(30,200,60)),('Blue to Yellow',(40,60,230),(240,220,40)),
       ('Red to Blue',(230,30,30),(40,60,230)),('Grey to Orange',(128,128,128),(255,140,0)),('Magenta to Red',(220,40,200),(230,30,30))]
modes=['sRGB lerp','HSV lerp (UE tip)','HSV, shortest hue','OKLab lerp']
W,BH,LW=720,46,190; n=W
img=Image.new('RGB',(LW+W,30+len(pairs)*(len(modes)*BH+34)),(24,24,24)); d=ImageDraw.Draw(img)
try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15); fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',17)
except: f=fb=ImageFont.load_default()
y=10; rows=[]
for name,a,b in pairs:
    d.text((10,y),name,fill=(255,255,255),font=fb); y+=28
    for m in modes:
        g=grad(a,b,m,n); arr=(np.repeat(g[None],BH-6,0)*255).astype(np.uint8)
        img.paste(Image.fromarray(arr),(LW,y)); d.text((10,y+12),m,fill=(200,200,200),font=f)
        smin,jump,Lmin,Lmax=metrics(grad(a,b,m,256)); rows.append((name,m,smin,Lmin,Lmax,jump))
        y+=BH
    y+=6
img.save('/home/user/work/out/gradient_compare.png')
print(f"{'pair':16}{'mode':20}{'minSat':>8}{'minL':>7}{'maxL':>7}{'Lslope':>8}")
for r in rows: print(f"{r[0]:16}{r[1]:20}{r[2]:8.2f}{r[3]:7.2f}{r[4]:7.2f}{r[5]:8.2f}")
