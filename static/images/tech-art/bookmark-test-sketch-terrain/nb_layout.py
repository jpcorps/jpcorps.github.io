import numpy as np
from PIL import Image, ImageDraw, ImageFilter
N=1024; rng=np.random.default_rng(7)
y,x=np.mgrid[0:N,0:N]/N
def noise(s,seed):
    r=np.random.default_rng(seed); g=r.random((s,s)); im=Image.fromarray((g*255).astype(np.uint8)).resize((N,N),Image.BICUBIC); return np.asarray(im)/255-.5
n=noise(8,1)*.35+noise(16,2)*.15
# mountain field: two peaks on upper right
m=np.exp(-((x-.68)**2+(y-.30)**2)/.045)+.8*np.exp(-((x-.40)**2+(y-.22)**2)/.03)+n*.5
pal={'snow':'#F4F7FB','rock':'#8D8F94','meadow':'#A9B87A','forest':'#2F6B3A','grass':'#7FB24D','sand':'#E2C487','water':'#2F78C4','river':'#57B4E6'}
rgb=lambda h:[int(h[i:i+2],16) for i in (1,3,5)]
img=np.zeros((N,N,3),np.uint8); img[:]=rgb(pal['grass'])
img[m>.30]=rgb(pal['forest']); img[m>.52]=rgb(pal['meadow']); img[m>.66]=rgb(pal['rock']); img[m>.90]=rgb(pal['snow'])
lake=((x-.24)**2/.03+(y-.78)**2/.018+n*1.2)<1
shore=((x-.24)**2/.03+(y-.78)**2/.018+n*1.2)<1.35
img[shore&~lake]=rgb(pal['sand']); img[lake]=rgb(pal['water'])
im=Image.fromarray(img); d=ImageDraw.Draw(im)
pts=[(560,380),(540,470),(500,540),(470,600),(400,660),(330,720)]
d.line(pts,fill=tuple(rgb(pal['river'])),width=22,joint='curve')
im.save('/home/user/work/nb/terrain/layout.png')
