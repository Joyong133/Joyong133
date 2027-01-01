"""Mesh accumulator for world props: every piece carries texture layer, tint, wind weight and a collision flag."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'chargen'))
from mesh import nz, lerp, smooth, spline, loft, tube, lathe, extrude_poly, sphere, rot, M, grid_faces, frames, weld, compact, vnormals   # noqa

WHITE, PLANK, PILLAR, PLASTER, TILE, THATCH, STONES, GRANITE, ROCK, DOOR, CLOTH, BARK, MOSS, DANCHEONG, BRICK, WEAVE = range(16)
LEAF, FAN, STAR, NEEDLE = 18, 19, 20, 21
BASALT, SAND, SNOW, ICE, BIRCH, GOLD, LOTUS, LAVA_, CINDER, NIGHT = range(22, 32)
CRYSTAL = 32                                       # clear ice: no picture but a shader of its own (crystal.gdshader). tint = (number of the facet, its width here, -), uv = (side, height from the tip). Glowing = thin enough to see through
SCALE = {WHITE: 1, PLANK: 1.0, PILLAR: 1.2, PLASTER: 2.5, TILE: 1.2, THATCH: 1.6, STONES: 1.5, GRANITE: 1.2, ROCK: 4.0, DOOR: 1, CLOTH: 1, BARK: 1.0, MOSS: 3., DANCHEONG: .5, BRICK: 1.1, WEAVE: .7, LEAF: 1.9, FAN: 2.1, STAR: 2.0, NEEDLE: 1.5,
         BASALT: 2.2, SAND: 3., SNOW: 3., ICE: 3., BIRCH: 1.6, GOLD: 1.0, LOTUS: 1.6, LAVA_: 3.2, CINDER: 1.6, NIGHT: 3., CRYSTAL: 1.}


def hexc(s):
    return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255. if isinstance(s, str) else np.asarray(s, float)


def facet(v, f, angle):
    """split corners at edges sharper than angle; returns per-corner normals (3F,3)"""
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    ar = np.linalg.norm(fn, axis=1, keepdims=True)
    un = fn / np.maximum(ar, 1e-12)
    if angle <= 0:
        return np.repeat(un, 3, 0)
    _, inv = np.unique(np.round(v * 2e3).astype(np.int64), axis=0, return_inverse=True)
    c = inv.ravel()[f].ravel()
    order = np.argsort(c, kind='stable')
    cs = c[order]
    start = np.flatnonzero(np.r_[True, cs[1:] != cs[:-1]])
    cnt = np.diff(np.r_[start, len(cs)])
    face = np.repeat(np.arange(len(f)), 3)
    out = np.zeros((len(c), 3))
    cosa = np.cos(np.radians(angle))
    for k in np.unique(cnt):
        g = start[cnt == k][:, None] + np.arange(k)[None]
        idx = order[g]                      # (G,k) corners sharing one position
        n, w = un[face[idx]], fn[face[idx]]
        ok = (np.einsum('gki,gli->gkl', n, n) > cosa)[..., None]
        out[idx.ravel()] = (ok * w[:, None]).sum(2).reshape(-1, 3)
    return nz(out + np.repeat(un, 3, 0) * 1e-9)


class Kit:
    def __init__(self):
        self.p = []
        self.fires = []                                     # where a flame burns: x, y, z, size. The game lights them

    def add(self, m, layer=WHITE, tint='#ffffff', angle=38, xf=None, uv='box', wind=0., coll=True, glow=False, var=0., scale=None, shade=None, n=None):
        """m: M or (v, f). uv: 'box' | 'st' (st * scale) | array. xf: 4x4. shade: per-vertex multiplier"""
        v, f = (m.v, m.f) if isinstance(m, M) else m
        v, f = np.asarray(v, float), np.asarray(f, int).reshape(-1, 3)
        k = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 1e-10
        f = f[k]
        if len(f) == 0:
            return self
        cn = facet(v, f, angle) if n is None else np.asarray(n)[f.ravel()]
        cv = v[f.ravel()]
        sc = scale or SCALE[layer]
        if isinstance(uv, str) and uv == 'box':
            un = np.repeat(nz(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])), 3, 0)
            a = np.abs(un)
            ax = a.argmax(1)
            cu = np.where((ax == 0)[:, None], np.c_[cv[:, 2] * -np.sign(un[:, 0]), -cv[:, 1]], np.where((ax == 1)[:, None], np.c_[cv[:, 0], cv[:, 2]], np.c_[cv[:, 0] * np.sign(un[:, 2]), -cv[:, 1]])) / sc
        elif isinstance(uv, str):
            cu = m.st[f.ravel()] * np.broadcast_to(np.asarray(sc if np.ndim(sc) else (1, 1), float), (2,))
        else:
            cu = np.asarray(uv, float)[f.ravel()]
        t = hexc(tint)
        if layer in (PLANK, PILLAR, BARK, BRICK, THATCH, WEAVE, STONES, TILE, BASALT, ICE, BIRCH, GOLD, LOTUS, LAVA_, NIGHT) and t.max() <= 1:      # these textures already carry their colour
            t = 1 - (1 - t) * .55
        if t.ndim == 1:
            t = np.broadcast_to(t, (len(v), 3))
        ct = t[f.ravel()].copy()
        if shade is not None:
            ct *= np.broadcast_to(np.asarray(shade, float), (len(v),))[f.ravel()][:, None]
        if var:
            r = np.random.default_rng(len(self.p) * 7 + 3)
            ct *= 1 + (r.random() - .5) * var
        cw = np.broadcast_to(np.asarray(wind, float), (len(v),))[f.ravel()]
        q = dict(v=cv, n=cn, uv=cu, c=ct, w=cw.copy(), l=np.full(len(cv), layer + (.5 if glow else 0.)), k=np.full(len(cv), bool(coll)))
        if xf is not None:
            q['v'] = q['v'] @ xf[:3, :3].T + xf[:3, 3]
            q['n'] = nz(q['n'] @ np.linalg.inv(xf[:3, :3]))
            if np.linalg.det(xf[:3, :3]) < 0:
                for a in q:
                    q[a] = q[a].reshape(-1, 3, *q[a].shape[1:])[:, ::-1].reshape(q[a].shape)
        e = q['v']
        q['r'] = np.full(len(e), np.linalg.norm(e.max(0) - e.min(0)) / 2)          # piece size, decides how far away it is drawn
        self.p.append(q)
        return self

    def merge(self, o, xf=None, tint=None):
        for q in o.p:
            q = {a: b.copy() for a, b in q.items()}
            if xf is not None:
                q['v'] = q['v'] @ xf[:3, :3].T + xf[:3, 3]
                q['n'] = nz(q['n'] @ np.linalg.inv(xf[:3, :3]))
                q['r'] = q['r'] * np.cbrt(abs(np.linalg.det(xf[:3, :3])))
            if tint is not None:
                q['c'] = q['c'] * hexc(tint)
            self.p.append(q)
        for x, y, z, s in o.fires:
            m = np.eye(4) if xf is None else xf
            self.fires.append((*(m @ [x, y, z, 1.])[:3], s * np.cbrt(abs(np.linalg.det(m[:3, :3])))))
        return self

    def soup(self):
        """concatenated triangle corners"""
        return {a: np.concatenate([q[a] for q in self.p]) for a in self.p[0]}

    def tris(self):
        return sum(len(q['v']) for q in self.p) // 3


def T(x=0, y=0, z=0, ry=0., s=1., rx=0., rz=0.):
    m = np.eye(4)
    m[:3, :3] = rot([0, 1, 0], ry) @ rot([1, 0, 0], rx) @ rot([0, 0, 1], rz) * (np.asarray(s, float) if np.ndim(s) else s)
    m[:3, 3] = x, y, z
    return m


def bx(w, h, d, x=0, y=0, z=0, bev=0.):
    """box with its base centre at x,y,z"""
    w, d = w / 2, d / 2
    if bev <= 0:
        v = np.array([(sx * w, sy * h, sz * d) for sx in (-1, 1) for sy in (0, 1) for sz in (-1, 1)], float) + [x, y, z]
        q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        return v, np.array([t for a, b, c, e in q for t in ((a, b, c), (a, c, e))])
    b = min(bev, w * .45, d * .45, h * .45)
    R = [[(sx * a, yy, sz * c) for sx, sz, a, c in ((-1, -1, w - i, d - i), (1, -1, w - i, d - i), (1, 1, w - i, d - i), (-1, 1, w - i, d - i))] for yy, i in ((h, b), (h - b, 0), (b * .0, 0))]
    R = np.array([[(-(w - i), y_, -(d - i + 0)), ((w - i), y_, -(d - i)), ((w - i), y_, (d - i)), (-(w - i), y_, (d - i))] for y_, i in ((h, b), (h - b, 0), (0, 0))])
    v = R.reshape(-1, 3) + [x, y, z]
    f = [(0, 3, 2), (0, 2, 1)]
    for r in range(2):
        for i in range(4):
            a, c = r * 4 + i, r * 4 + (i + 1) % 4
            f += [(a, c, c + 4), (a, c + 4, a + 4)]
    f += [(8, 9, 10), (8, 10, 11)]
    v = np.asarray(v)
    f = np.array(f)
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    c = v[f].mean(1) - [x, y + h / 2, z]
    fl = (n * c).sum(1) < 0
    f[fl] = f[fl][:, ::-1]
    return v, f


def cyl(r0, r1, h, seg=8, x=0, y=0, z=0, cap=True):
    """r0 bottom, r1 top"""
    p = [(r1, h), (r0, 0)]
    if cap:
        p = [(0, h)] + p + [(0, 0)]
    m = lathe(p, seg)
    m.v = m.v + [x, y, z]
    c = m.v[m.f].mean(1) - [x, y + h / 2, z]
    n = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    if (c * n).sum() < 0:
        m.f = m.f[:, ::-1]
    return m


def lath(profile, seg=16, x=0, y=0, z=0):
    m = lathe(profile, seg)
    m.v = m.v + [x, y, z]
    n = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    c = m.v[m.f].mean(1) - [x, y, z]
    if (c[:, [0, 2]] * n[:, [0, 2]]).sum() < 0:
        m.f = m.f[:, ::-1]
    return m


def quad(a, b, c, d):
    """counter-clockwise seen from the front"""
    return np.array([a, b, c, d], float), np.array([(0, 1, 2), (0, 2, 3)])


def sheet(P, thick=0.):
    """grid of points (R,S,3) to a one sided surface"""
    P = np.asarray(P, float)
    R, S, _ = P.shape
    s, t = np.meshgrid(np.linspace(0, 1, S), np.linspace(0, 1, R))
    return M(P.reshape(-1, 3), grid_faces(R, S), np.stack([s, t], -1).reshape(-1, 2))


def up(m):
    """turn faces so that most look upwards"""
    n = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    if n[:, 1].sum() < 0:
        m.f = m.f[:, ::-1]
    return m


def flip(m):
    m = m.copy()
    m.f = m.f[:, ::-1]
    return m
