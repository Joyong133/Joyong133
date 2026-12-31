"""Kit soup -> indexed GLB meshes, plus sun visibility and occlusion baking with embree."""
import numpy as np
from kit import *      # noqa
from glbio import Writer
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
from plan import SUN

AOT = np.array([.66, .63, .76])          # occluded tint


def dirs(n, seed=0):
    k = np.arange(n) + .5
    y = np.sqrt(1 - k / n)               # cosine weighted
    a = k * np.pi * (3 - 5 ** .5) + seed
    r = np.sqrt(1 - y * y)
    return np.stack([r * np.cos(a), r * np.sin(a), y], 1)


class Scene:
    """occluders"""
    def __init__(self, tris):
        t = np.asarray(tris, np.float64).reshape(-1, 3)
        self.i = RayMeshIntersector(trimesh.Trimesh(t, np.arange(len(t)).reshape(-1, 3), process=False))

    def hit(self, o, d, chunk=2_000_000):
        out = np.zeros(len(o), bool)
        for a in range(0, len(o), chunk):
            out[a:a + chunk] = self.i.intersects_any(o[a:a + chunk], d[a:a + chunk])
        return out


def unique_pts(v, n):
    k = np.round(np.c_[v * 200, n * 8]).astype(np.int32)
    _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    return i, inv.ravel()


def light(v, n, scene, ao_rays=20, ao_dist=2.5, sun_rays=4, bias=.02, spread=.035):
    """per-corner sun visibility and occlusion"""
    i, inv = unique_pts(v, n)
    p, nn = v[i], n[i]
    o = p + nn * bias
    r = np.random.default_rng(1)
    vis = np.zeros(len(p))
    for k in range(sun_rays):
        d = nz(SUN + r.normal(size=(len(p), 3)) * spread)
        vis += ~scene.hit(o, d)
    vis /= sun_rays
    a = np.where(np.abs(nn[:, 1:2]) < .9, [[0, 1, 0]], [[1, 0, 0]])
    tx = nz(np.cross(nn, a))
    ty = np.cross(nn, tx)
    occ = np.zeros(len(p))
    D = dirs(ao_rays)
    rot_ = r.random(len(p)) * 6.283
    c, s = np.cos(rot_), np.sin(rot_)
    if ao_rays:
        locs = scene.i
        for q in D:
            x, y = q[0] * c - q[1] * s, q[0] * s + q[1] * c
            d = tx * x[:, None] + ty * y[:, None] + nn * q[2]
            tri, ray, hp = locs.intersects_id(o, d, multiple_hits=False, return_locations=True)
            w = np.zeros(len(p))
            w[ray] = np.clip(1 - np.linalg.norm(hp - o[ray], axis=1) / ao_dist, 0, 1)
            occ += w
        occ /= ao_rays
    return vis[inv], (1 - occ)[inv]


def finish(s, vis=None, ao=None):
    """soup dict -> attribute arrays, indexed"""
    k = s['c'][:, 0] >= 0
    s = {a: b[k] for a, b in s.items()}
    c = np.clip(s['c'], 0, 1.6)
    if ao is not None:
        a = np.clip(ao[k], 0, 1)[:, None]
        c = c * (AOT * (1 - a) + a)
    v_ = np.ones(len(c)) if vis is None else vis[k]
    col = np.clip(np.c_[c / 1.25, v_], 0, 1)
    d = dict(v=s['v'], n=s['n'], uv=s['uv'], uv2=np.c_[s['l'], s['w']], c=col)
    key = np.concatenate([np.round(d['v'] * 2000), np.round(d['n'] * 60), np.round(d['uv'] * 1000), np.round(d['uv2'] * 100), np.round(d['c'] * 255)], 1).astype(np.int64)
    h = np.random.default_rng(0).integers(1, 2 ** 62, key.shape[1], dtype=np.int64)
    with np.errstate(over='ignore'):
        hs = (key * h).sum(1)
    _, i, inv = np.unique(hs, return_index=True, return_inverse=True)
    out = {a: b[i] for a, b in d.items()}
    f = inv.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    out['f'] = f
    return out


def save(path, meshes):
    """meshes: {name: finished dict}"""
    w = Writer()
    mat = w.material('world')
    w.j['scenes'][0]['nodes'] = [w.node(name=k, mesh=w.mesh(k, [w.primitive(d, mat)])) for k, d in meshes.items()]
    w.save(path)
