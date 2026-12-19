import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xl import *
def ground_frac(sm, d, L, is_csm):
    tot = sm.w*sm.h; used = 0
    for y0 in range(0, sm.h, 128):
        ty, tx = np.meshgrid(np.arange(y0, y0+128)+0.0, np.arange(sm.w)+0.0, indexing='ij')
        tx = tx.ravel(); ty = ty.ravel()
        Qc = sm.texel_line(tx, ty)
        # intersect line Qc + s d with ground (world y=0)
        Qw = c2w_pt(Qc); s = -Qw[:, 1]/L[1]; G = Qw + s[:, None]*L
        Gc = (G - CPOS) @ R_wc.T
        inf = (Gc[:, 2] > 0) & (np.abs(Gc[:, 0]) <= Gc[:, 2]*TX) & (np.abs(Gc[:, 1]) <= Gc[:, 2]*TY) & (Gc[:, 2] <= FAR) & (Gc[:, 2] >= NEAR)
        if is_csm:
            ci = (tx // sm.res).astype(int); inf &= (sm.cascade(Gc) == ci)
        else:
            fi = (tx // sm.tw).astype(int); f2 = sm.exit(Gc)[0]; inf &= (f2 == fi)
        used += inf.sum()
    return used/tot
if __name__ == '__main__':
    for title, az, el in (('side', 90, 35), ('behind', 180, 35), ('ahead-low', 0, 10)):
        L = sun(az, el); d = w2c_dir(L)
        print(title, 'csm %.3f xl %.3f' % (ground_frac(CSM(d, 1024), d, L, True), ground_frac(Crosslight(d), d, L, False)))
