"""Render diff on the sphere discs: control (same setup, two captures) vs swap. Then draws the T3D graphs."""
import matlib as M, json, numpy as np
from PIL import Image
O='../Out/'; I={n:np.asarray(Image.open(O+'render_%s.png'%n).convert('RGB')).astype(float) for n in ('A1','A2','swap1','swap2')}
yy,xx=np.mgrid[:900,:1600]; R={}
for s,u in (('left',429),('right',1171)):
    m=(xx-u)**2+(yy-450)**2<313**2
    for k,a,b in (('control_A1_A2','A1','A2'),('control_swap1_swap2','swap1','swap2'),('swapped_A2_swap1','A2','swap1'),('swapped_A1_swap2','A1','swap2')):
        e=np.abs(I[a]-I[b])[m]; R[s+' '+k]=dict(mean=round(float(e.mean()),3),max=float(e.max()))
print(json.dumps(R,indent=0)); json.dump(R,open(O+'render_diff.json','w'),indent=1)
Image.fromarray(np.clip(np.abs(I['A2']-I['swap1'])*20,0,255).astype('uint8')).save(O+'render_diff_x20.png')
b=json.load(open(O+'plan.json'))['bands']
M.draw(M.parse(O+'messy.t3d'),O+'t3d_before.png'); M.draw(M.parse(O+'clean_positions.t3d'),O+'t3d_after.png'); M.draw(M.parse(O+'clean_positions.t3d'),O+'t3d_after_planned_boxes.png',bands=b); M.draw(M.parse(O+'builtin_layout.t3d'),O+'t3d_builtin.png')
