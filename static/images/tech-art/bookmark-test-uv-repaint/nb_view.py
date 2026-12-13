import sys; sys.path.insert(0,'/home/user/work/scripts')
from nb_lib import *; from PIL import Image
name=sys.argv[1]
V,VT,F,FT=load_obj('/home/user/work/meshes/spot.obj')
t=Image.open(f'/home/user/work/nb/{name}_tex.png')
views=[(2.4,1.0,-2.4),(-2.6,1.2,2.6),(0.3,0.6,-3.2),(3.2,0.3,0.2)]
ims=[render(V,VT,F,FT,t,e,W=520,H=520) for e in views]
c=Image.new('RGB',(2080,520),'white')
for i,im in enumerate(ims): c.paste(im,(520*i,0))
c.save(f'/home/user/work/nb/{name}_views.png')
