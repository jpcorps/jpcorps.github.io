"""Independent penetration check for a NeDO rollout (jpcorps test).
Counts cloth edges that pierce a cloth triangle (other layer or same layer,
not sharing a vertex), and cloth vertices inside the body sphere.
usage: python intersect_check.py rollout.npz out.json"""
import json, sys
import numpy as np
from scipy.spatial import cKDTree

def edges_of(faces):
    e = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    e = np.sort(e, axis=1)
    return np.unique(e, axis=0)

def seg_tri_hits(p, q, a, b, c, eps=1e-12):
    # Moller-Trumbore, segment p->q vs triangle abc, vectorized
    d = q - p
    e1 = b - a; e2 = c - a
    h = np.cross(d, e2)
    det = np.einsum('ij,ij->i', e1, h)
    ok = np.abs(det) > eps
    inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
    s = p - a
    u = inv * np.einsum('ij,ij->i', s, h)
    qv = np.cross(s, e1)
    v = inv * np.einsum('ij,ij->i', d, qv)
    t = inv * np.einsum('ij,ij->i', e2, qv)
    return ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t >= 0) & (t <= 1)

def check_frame(x, faces, edges, comp):
    cent = x[faces].mean(1)
    rad = np.linalg.norm(x[faces] - cent[:, None], axis=2).max(1)
    mid = 0.5 * (x[edges[:, 0]] + x[edges[:, 1]])
    half = 0.5 * np.linalg.norm(x[edges[:, 0]] - x[edges[:, 1]], axis=1)
    tree = cKDTree(cent)
    reach = rad.max() + half.max()
    pairs = tree.query_ball_point(mid, reach)
    ei = np.repeat(np.arange(len(edges)), [len(p) for p in pairs])
    fi = np.concatenate([np.asarray(p, dtype=np.int64) for p in pairs])
    fv = faces[fi]; ev = edges[ei]
    share = (fv[:, :, None] == ev[:, None, :]).any(axis=(1, 2))
    ei, fi = ei[~share], fi[~share]
    hit = seg_tri_hits(x[edges[ei, 0]], x[edges[ei, 1]], x[faces[fi, 0]], x[faces[fi, 1]], x[faces[fi, 2]])
    ei, fi = ei[hit], fi[hit]
    ce = comp[edges[ei, 0]]; cf = comp[faces[fi, 0]]
    return int((ce != cf).sum()), int((ce == cf).sum())

def main():
    d = np.load(sys.argv[1], allow_pickle=True)
    X = d['positions'].astype(np.float64); faces = d['faces']; comp = d['component_id']
    B = d['body_positions'].astype(np.float64)
    edges = edges_of(faces)
    rows = []
    for k in range(len(X)):
        inter, selfi = check_frame(X[k], faces, edges, comp)
        c = B[k].mean(0); r = np.linalg.norm(B[k] - c, axis=1)
        # body is a polygonal sphere: inscribed radius is safest; count verts deeper than 1 mm inside
        inner = r.min()
        depth = inner - np.linalg.norm(X[k] - c, axis=1)
        rows.append(dict(step=int(d['saved_steps'][k]), time=float(d['times'][k]),
                         inter_layer_hits=inter, self_hits=selfi,
                         body_inside_verts=int((depth > 1e-3).sum()),
                         body_max_depth_mm=float(max(depth.max(), 0) * 1000)))
        print(rows[-1], flush=True)
    json.dump(rows, open(sys.argv[2], 'w'), indent=1)

if __name__ == '__main__':
    main()

def hit_faces(x, faces, edges, comp, inter_only=True):
    """Faces involved in crossings (the pierced face and the faces around the piercing edge)."""
    cent = x[faces].mean(1)
    rad = np.linalg.norm(x[faces] - cent[:, None], axis=2).max(1)
    mid = 0.5 * (x[edges[:, 0]] + x[edges[:, 1]])
    half = 0.5 * np.linalg.norm(x[edges[:, 0]] - x[edges[:, 1]], axis=1)
    pairs = cKDTree(cent).query_ball_point(mid, rad.max() + half.max())
    ei = np.repeat(np.arange(len(edges)), [len(p) for p in pairs])
    fi = np.concatenate([np.asarray(p, dtype=np.int64) for p in pairs])
    share = (faces[fi][:, :, None] == edges[ei][:, None, :]).any(axis=(1, 2))
    ei, fi = ei[~share], fi[~share]
    hit = seg_tri_hits(x[edges[ei, 0]], x[edges[ei, 1]], x[faces[fi, 0]], x[faces[fi, 1]], x[faces[fi, 2]])
    ei, fi = ei[hit], fi[hit]
    if inter_only:
        m = comp[edges[ei, 0]] != comp[faces[fi, 0]]
        ei, fi = ei[m], fi[m]
    out = set(fi.tolist())
    ev = set(edges[ei].ravel().tolist())
    out |= set(np.nonzero(np.isin(faces, list(ev)).sum(1) >= 2)[0].tolist())
    return np.array(sorted(out), dtype=np.int64)
