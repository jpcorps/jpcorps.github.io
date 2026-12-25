"""CPU replacement for the Triton spatial-hash contact queries (jpcorps CPU port).

Same outputs as hash_kernels.query_contacts / query_cross_edges / pack:
  VT  : for each vertex, faces within `radius` (point-triangle distance), not containing the vertex,
        not in the vertex-triangle filter.
  EE  : unordered edge pairs within `radius` (segment distance), no shared vertex, not filtered,
        each pair stored once at the smaller edge id.
Broad phase uses scipy cKDTree on primitive centers with a bounding-sphere margin.
"""
import numpy as np
import torch
from scipy.spatial import cKDTree


def _dot(a, b):
    return np.einsum("ij,ij->i", a, b)


def point_triangle_distance(p, a, b, c):
    """Vectorised exact distance (Ericson, Real-Time Collision Detection 5.1.5)."""
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = _dot(ab, ap), _dot(ac, ap)
    bp = p - b
    d3, d4 = _dot(ab, bp), _dot(ac, bp)
    cp = p - c
    d5, d6 = _dot(ab, cp), _dot(ac, cp)
    va = d3 * d6 - d5 * d4
    vb = d5 * d2 - d1 * d6
    vc = d1 * d4 - d3 * d2
    denom = va + vb + vc
    denom = np.where(np.abs(denom) < 1e-30, 1e-30, denom)
    v = vb / denom
    w = vc / denom
    q = a + ab * v[:, None] + ac * w[:, None]  # interior
    # edge regions
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    t = d1 / np.where(np.abs(d1 - d3) < 1e-30, 1e-30, d1 - d3)
    q = np.where(m[:, None], a + ab * t[:, None], q)
    m2 = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    t = d2 / np.where(np.abs(d2 - d6) < 1e-30, 1e-30, d2 - d6)
    q = np.where(m2[:, None], a + ac * t[:, None], q)
    m3 = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    den = (d4 - d3) + (d5 - d6)
    t = (d4 - d3) / np.where(np.abs(den) < 1e-30, 1e-30, den)
    q = np.where(m3[:, None], b + (c - b) * t[:, None], q)
    # vertex regions
    q = np.where(((d1 <= 0) & (d2 <= 0))[:, None], a, q)
    q = np.where(((d3 >= 0) & (d4 <= d3))[:, None], b, q)
    q = np.where(((d6 >= 0) & (d5 <= d6))[:, None], c, q)
    return np.linalg.norm(p - q, axis=1)


def segment_distance(p1, q1, p2, q2, eps=1e-12):
    """Vectorised segment-segment distance, same branches as hash_kernels.segment_distance
    (denominator tested against 0; eps only guards degenerate edge lengths)."""
    u, v, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = _dot(u, u), _dot(v, v), _dot(v, r)
    c, b = _dot(u, r), _dot(u, v)
    denom = a * e - b * b
    with np.errstate(divide="ignore", invalid="ignore"):
        s = np.where(denom > 0, np.clip((b * f - c * e) / np.where(denom > 0, denom, 1), 0, 1), 0.0)
        t = (b * s + f) / np.where(e != 0, e, 1e-300)
        a_safe = np.where(a != 0, a, 1e-300)
        s = np.where(t < 0, np.clip(-c / a_safe, 0, 1), np.where(t > 1, np.clip((b - c) / a_safe, 0, 1), s))
        t = np.clip(t, 0, 1)
        s = np.where(e <= eps, np.clip(-c / a_safe, 0, 1), s)
        s = np.where(a <= eps, 0.0, s)
        t = np.where(a <= eps, np.clip(f / np.where(e != 0, e, 1e-300), 0, 1), t)
        t = np.where(e <= eps, 0.0, t)
    w = v * t[:, None] - u * s[:, None] - r
    return np.sqrt(_dot(w, w))


def _candidates(src_pts, src_half, dst_centers, dst_half, radius):
    """Pairs (i, j) whose bounding spheres are within radius."""
    tree = cKDTree(dst_centers)
    reach = float(radius + src_half.max(initial=0) + dst_half.max(initial=0)) * 1.001 + 1e-9
    lists = tree.query_ball_point(src_pts, reach)
    lens = np.fromiter((len(x) for x in lists), dtype=np.int64, count=len(lists))
    if lens.sum() == 0:
        return np.empty(0, np.int64), np.empty(0, np.int64)
    i = np.repeat(np.arange(len(lists)), lens)
    j = np.concatenate([np.asarray(x, dtype=np.int64) for x in lists if len(x)])
    return i, j


def _filter_mask(src, dst, filters, n_dst):
    if filters is None or filters.numel() == 0:
        return np.ones(len(src), bool)
    keys = filters.cpu().numpy().astype(np.int64)
    q = src.astype(np.int64) * n_dst + dst
    pos = np.searchsorted(keys, q)
    pos = np.clip(pos, 0, len(keys) - 1)
    return keys[pos] != q


def query_vt(X, faces, radius, filters=None):
    X = X.detach().cpu().numpy().astype(np.float64)
    F = faces.cpu().numpy().astype(np.int64)
    if len(F) == 0:
        return np.empty(0, np.int64), np.empty(0, np.int64)
    tri = X[F]
    center = tri.mean(1)
    half = np.linalg.norm(tri - center[:, None], axis=2).max(1)
    i, j = _candidates(X, np.zeros(len(X)), center, half, radius)
    keep = (F[j] != i[:, None]).all(1)
    i, j = i[keep], j[keep]
    d = point_triangle_distance(X[i], tri[j, 0], tri[j, 1], tri[j, 2])
    keep = d < radius
    i, j = i[keep], j[keep]
    keep = _filter_mask(i, j, filters, len(F))
    return i[keep], j[keep]


def query_ee(X, edges, radius, epsilon=1e-12, filters=None, src_edges=None):
    X = X.detach().cpu().numpy().astype(np.float64)
    E = edges.cpu().numpy().astype(np.int64)
    S = E if src_edges is None else src_edges.cpu().numpy().astype(np.int64)
    if len(E) == 0 or len(S) == 0:
        return np.empty(0, np.int64), np.empty(0, np.int64)
    ec = 0.5 * (X[E[:, 0]] + X[E[:, 1]])
    eh = 0.5 * np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1)
    sc = 0.5 * (X[S[:, 0]] + X[S[:, 1]])
    sh = 0.5 * np.linalg.norm(X[S[:, 0]] - X[S[:, 1]], axis=1)
    i, j = _candidates(sc, sh, ec, eh, radius)
    if src_edges is None:
        keep = j > i
        i, j = i[keep], j[keep]
    a, b = S[i, 0], S[i, 1]
    c, d = E[j, 0], E[j, 1]
    keep = (a != c) & (a != d) & (b != c) & (b != d)
    i, j = i[keep], j[keep]
    dist = segment_distance(X[S[i, 0]], X[S[i, 1]], X[E[j, 0]], X[E[j, 1]], max(epsilon, 1e-12))
    keep = dist < radius
    i, j = i[keep], j[keep]
    if src_edges is None:
        keep = _filter_mask(i, j, filters, len(E))
        i, j = i[keep], j[keep]
    return i, j


def fill_slot(slot, src, dst, rows):
    """Write per-row target lists into slot.targets/slot.counts like the Triton kernel."""
    order = np.lexsort((dst, src))
    src, dst = src[order], dst[order]
    counts = np.bincount(src, minlength=rows).astype(np.int32)
    slot.counts.copy_(torch.from_numpy(counts))
    cap = slot.targets.shape[1]
    starts = np.concatenate(([0], np.cumsum(counts)[:-1]))
    rank = np.arange(len(src)) - starts[src]
    ok = rank < cap
    tg = slot.targets.numpy()
    tg[src[ok], rank[ok]] = dst[ok]
    slot._cpu_pairs = (src, dst)


def pack_slot(slot, size, canonical):
    """CPU version of the Triton pack kernel (kept counts only)."""
    kept = slot.kept.cpu().numpy()
    cap = slot.targets.shape[1]
    rows = np.repeat(np.arange(len(kept)), kept)
    starts = np.concatenate(([0], np.cumsum(kept)[:-1]))
    rank = np.arange(len(rows)) - starts[rows]
    tgt = slot.targets.numpy()[rows, np.minimum(rank, cap - 1)]
    src = rows.astype(np.int32)
    tgt = tgt.astype(np.int32)
    if canonical:
        src, tgt = np.minimum(src, tgt), np.maximum(src, tgt)
    return torch.from_numpy(src[:size].copy()), torch.from_numpy(tgt[:size].copy())
