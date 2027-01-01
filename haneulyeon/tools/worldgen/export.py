"""Kit soup -> indexed GLB meshes, plus sun visibility and occlusion baking with embree."""
import numpy as np
from kit import *      # noqa
from glbio import Writer
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
from mapbase import SUN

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


def sky(v, n, scene, rays=6, spread=.30):
    """per corner: how much of the sky straight above is open (1) or roofed (0)"""
    i, inv = unique_pts(v, n)
    p, nn = v[i], n[i]
    k = np.flatnonzero(nn[:, 1] > .15)
    out = np.zeros(len(p))
    o = p[k] + nn[k] * .03 + [0, .03, 0]
    r = np.random.default_rng(3)
    for _ in range(rays):
        out[k] += ~scene.hit(o, nz(np.array([0., 1., 0.]) + r.normal(size=o.shape) * spread * [1, 0, 1]))
    return (out / rays)[inv]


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


def finish_clear(s, vis, ao):
    """clear ice: number of the facet, its width, how deep in a corner it lies"""
    s = dict(s, c=np.c_[s['c'][:, 0], s['c'][:, 1], np.clip(ao, 0, 1)], l=np.zeros(len(vis)))
    return finish(s, vis)


TURN = {100, 101, 102, 103, 104, 107, 108, 109, 111, 113, 114}          # leaf cards that turn towards the viewer (layers as in flora.CARD): the vertex holds the middle, the shader opens the quad


def finish_cards(s, vis, ao):
    """leaf cards: four corners each, in order. A turning card stores its middle in all four and its size in the fraction of the layer (x 8 m)"""
    i = np.arange(len(s['v']) // 6)[:, None] * 6 + np.array([0, 1, 2, 5])
    v, n, uv, w, l = s['v'][i], s['n'][i], s['uv'][i], s['w'][i], s['l'][i]
    a = np.clip(ao[i], 0, 1)[..., None]
    col = np.concatenate([np.clip(s['c'][i], 0, 1.6) * (AOT * (1 - a) + a) / 1.25, vis[i][..., None]], -1)
    t = np.isin(np.floor(l[:, 0]), list(TURN))
    size = np.linalg.norm(v[:, 1] - v[:, 0], axis=1)
    v = np.where(t[:, None, None], v.mean(1, keepdims=True), v)
    n = np.where(t[:, None, None], nz(n.mean(1))[:, None], n)
    col = np.where(t[:, None, None], col.mean(1, keepdims=True), col)
    l = np.where(t[:, None], l - 100 + np.clip(size, .02, 3.9)[:, None] / 8, l - 100)
    f = (np.array([[(0, 1, 2), (0, 2, 3)]]) + (np.arange(len(i)) * 4)[:, None, None]).reshape(-1, 3)
    r = lambda x, k: np.ascontiguousarray(x).reshape(-1, k)
    return dict(v=r(v, 3), n=r(n, 3), uv=r(uv, 2), uv2=np.c_[l.ravel(), w.ravel()], c=np.clip(r(col, 4), 0, 1), f=f)


def save(path, meshes):
    """meshes: {name: finished dict}"""
    w = Writer()
    mat = w.material('world')
    w.j['scenes'][0]['nodes'] = [w.node(name=k, mesh=w.mesh(k, [w.primitive(d, mat)])) for k, d in meshes.items()]
    w.save(path)
