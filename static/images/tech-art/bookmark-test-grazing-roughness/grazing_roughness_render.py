# GGX sphere under a procedural environment: constant roughness vs roughness lowered at grazing angles
import numpy as np, json
from PIL import Image
rng = np.random.default_rng(1)

def env(d):
    """procedural lat-long environment like the tweet: bright sky top-left, dark tree trunk right, green ground"""
    x, y, z = d[..., 0], d[..., 1], d[..., 2]          # y up, camera looks along -z
    phi = np.arctan2(x, -z)                              # 0 = behind camera... we look at -z so reflections near rim see sides/back
    sky = np.stack([0.85 + 0.15 * y, 0.9 + 0.1 * y, 1.0 + 0 * y], -1) * (1.2 + 0.6 * np.clip(-x, 0, 1))[..., None]
    ground = np.stack([0.25 + 0 * y, 0.32 + 0 * y, 0.18 + 0 * y], -1)
    c = np.where((y > 0)[..., None], sky, ground)
    trunk = (phi > 0.08) & (phi < 2.0) & (y > -0.5)       # dark trunk on the right side (and behind-right)
    c = np.where(trunk[..., None], np.array([0.10, 0.08, 0.07]), c)
    hor = np.exp(-(y / 0.08) ** 2)[..., None]
    return c * (1 - 0.3 * hor) + 0.3 * hor * np.array([0.8, 0.85, 0.9])

def ggx_sample(N, alpha, u1, u2):
    """GGX half-vectors around N. N: (...,3), alpha (...,1), u: (...,S)"""
    a = alpha
    th = np.arctan(a * np.sqrt(u1 / (1 - u1)))
    ph = 2 * np.pi * u2
    hl = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], -1)
    up = np.where(np.abs(N[..., 2:3]) < 0.999, np.array([0, 0, 1.0]), np.array([1.0, 0, 0]))
    T = np.cross(up, N); T /= np.linalg.norm(T, axis=-1, keepdims=True)
    B = np.cross(N, T)
    return hl[..., 0:1] * T[..., None, :].squeeze(-2)[..., None, :] if False else \
        hl[..., 0, None] * T[..., None, :] + hl[..., 1, None] * B[..., None, :] + hl[..., 2, None] * N[..., None, :]

def schlick(c, f0):
    return f0 + (1 - f0) * (1 - c) ** 5

def smith_g1(c, a):
    c = np.clip(c, 1e-4, 1)
    return 2 * c / (c + np.sqrt(a * a + (1 - a * a) * c * c))

def shade(R=220, S=256, rough=0.5, edge=None, albedo=(0.50, 0.10, 0.04), f0=0.04, seed=1):
    rng = np.random.default_rng(seed)
    ys, xs = np.mgrid[0:R, 0:R]
    px = (xs + 0.5) / R * 2 - 1; py = 1 - (ys + 0.5) / R * 2
    r2 = px ** 2 + py ** 2; inside = r2 < 1
    N = np.zeros((R, R, 3)); N[..., 0] = px; N[..., 1] = py; N[..., 2] = np.sqrt(np.clip(1 - r2, 0, 1))
    V = np.array([0, 0, 1.0])
    NoV = np.clip(N[..., 2], 1e-3, 1)
    # Blender "Fresnel" node (IOR 1.45) -> map range -> roughness
    fnode = schlick(NoV, 0.0337)
    r = np.full((R, R), rough) if edge is None else rough + (edge - rough) * fnode
    alpha = (r * r)[..., None]
    Ni = N[inside]; ai = alpha[inside]; nv = NoV[inside]
    u1 = rng.random((len(Ni), S)); u2 = rng.random((len(Ni), S))
    H = ggx_sample(Ni, ai, u1, u2)                       # (P,S,3)
    VoH = H[..., 2]
    L = 2 * VoH[..., None] * H - V
    NoL = np.einsum('psk,pk->ps', L, Ni); NoH = np.einsum('psk,pk->ps', H, Ni)
    ok = (NoL > 0) & (VoH > 0)
    a1 = ai[:, 0:1]
    # pdf-weighted estimator: F * G2 * VoH / (NoV * NoH)
    w = schlick(np.clip(VoH, 0, 1), f0) * smith_g1(NoL, a1) * smith_g1(nv[:, None], a1) * np.clip(VoH, 0, 1) / (nv[:, None] * np.clip(NoH, 1e-4, 1))
    w = np.where(ok, w, 0)
    spec = (env(L) * w[..., None]).mean(1)
    # diffuse: cosine-weighted env samples
    u3 = rng.random((len(Ni), 64)); u4 = rng.random((len(Ni), 64))
    th = np.arccos(np.sqrt(1 - u3)); ph = 2 * np.pi * u4
    up = np.where(np.abs(Ni[:, 2:3]) < 0.999, np.array([0, 0, 1.0]), np.array([1.0, 0, 0]))
    T = np.cross(up, Ni); T /= np.linalg.norm(T, axis=-1, keepdims=True); B = np.cross(Ni, T)
    Ld = np.sin(th)[..., None] * (np.cos(ph)[..., None] * T[:, None] + np.sin(ph)[..., None] * B[:, None]) + np.cos(th)[..., None] * Ni[:, None]
    diff = env(Ld).mean(1) * np.array(albedo) * (1 - schlick(nv, f0))[:, None]
    img = np.zeros((R, R, 3))
    # background: what the camera sees behind the sphere (looking -z)
    bg = env(np.stack([px * 0.35, py * 0.35 + 0.05, -np.ones_like(px)], -1) / np.sqrt(1 + 0.1225 * r2)[..., None])
    img[:] = bg
    img[inside] = diff + spec
    return img, inside, NoV, r

def tonemap(img):
    x = img / (1 + img) * 1.25
    return (np.clip(x, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)

if __name__ == '__main__':
    out = {}
    A, ins, nov, rA = shade(rough=0.5)
    B, _, _, rB = shade(rough=0.5, edge=0.1)
    Image.fromarray(tonemap(A)).save('sphere_default.png')
    Image.fromarray(tonemap(B)).save('sphere_edge.png')
    np.save('A.npy', A); np.save('B.npy', B); np.save('nov.npy', nov); np.save('ins.npy', ins); np.save('rB.npy', rB)
    ta, tb = tonemap(A).astype(float), tonemap(B).astype(float)
    d = np.abs(ta - tb).mean(2)
    out['mean_diff_sphere'] = float(d[ins].mean())
    for lo, hi in ((0.0, 0.2), (0.2, 0.4), (0.4, 0.7), (0.7, 1.01)):
        m = ins & (nov >= lo) & (nov < hi)
        out[f'diff_nov_{lo}-{hi}'] = float(d[m].mean()); out[f'area_nov_{lo}-{hi}'] = float(m.sum() / ins.sum())
    out['changed_px_frac_gt8'] = float((d[ins] > 8).mean())
    json.dump(out, open('stats.json', 'w'), indent=1); print(json.dumps(out, indent=1))
