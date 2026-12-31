"""Signed distance modelling for creatures: smooth unions, marching cubes, decimation, painted by position."""
import numpy as np
from mesh import *


def sph(p, c, r, s=(1, 1, 1)):
    s = np.asarray(s, float)
    q = (p - np.asarray(c, float)) / s
    return (np.linalg.norm(q, axis=-1) - r) * s.min()


def cap(p, a, b, ra, rb=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    rb = ra if rb is None else rb
    ba = b - a
    t = np.clip(((p - a) @ ba) / (ba @ ba), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * ba, axis=-1) - (ra + (rb - ra) * t)


def box(p, c, h, r=0., R=None):
    q = p - np.asarray(c, float)
    if R is not None:
        q = q @ np.asarray(R)
    d = np.abs(q) - (np.asarray(h, float) - r)
    return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - r


def curve(p, pts, rad):
    """tapered tube through points"""
    pts = np.asarray(pts, float)
    d = None
    for i in range(len(pts) - 1):
        q = cap(p, pts[i], pts[i + 1], rad[i], rad[i + 1])
        d = q if d is None else np.minimum(d, q)
    return d


def su(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def ss(a, b, k):
    """smooth subtraction a - b"""
    return -su(-a, b, k)


def mesh_sdf(fn, lo, hi, step, target=None, paint='plain', smooth_it=0, **kw):
    from skimage.measure import marching_cubes
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    ax = [np.arange(a, b + step, step) for a, b in zip(lo, hi)]
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    D = fn(G.reshape(-1, 3)).reshape(G.shape[:3])
    v, f, _, _ = marching_cubes(D, 0., spacing=(step,) * 3)
    v = v + lo
    f = f[:, ::-1].astype(int)
    if target and len(f) > target:
        import fast_simplification
        v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), 1 - target / len(f), agg=5)
        v, f = np.asarray(v, float), np.asarray(f, int)
    m = M(v, f, None, paint=paint, unwrap=True, **kw)
    # outward winding from the field gradient
    c = v[f].mean(1)
    fn_ = nz(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]))
    if (fn(c + fn_ * step * .5) - fn(c - fn_ * step * .5)).sum() < 0:
        m.f = m.f[:, ::-1]
    # normals straight from the field are smoother than the decimated mesh
    e = step * .6
    g = np.stack([fn(m.v + e * d) - fn(m.v - e * d) for d in np.eye(3)], 1)
    m.n = nz(g)
    return m


def seg_weights(rig, v, bones, power=6., rigid_=False):
    """weights by distance to bone segments. bones: {name: (a, b, radius)}"""
    names = list(bones)
    D = np.stack([np.maximum(cap(v, a, b, 0.) / r, 1e-3) for a, b, r in bones.values()], 1)
    if rigid_:
        w = (D == D.min(1, keepdims=True)).astype(float)
    else:
        w = (D.min(1, keepdims=True) / D) ** power
        w[w < .03] = 0
    W = np.zeros((len(v), len(rig.names)))
    for i, n in enumerate(names):
        W[:, rig.id(n)] += w[:, i]
    return W / W.sum(1, keepdims=True)
