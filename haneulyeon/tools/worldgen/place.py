"""Putting things on the ground of a land: height queries, blue noise scatter, small shared pieces."""
import numpy as np
from scipy.ndimage import map_coordinates
from mapbase import *
import arch as A
from kit import *

AX0 = -SIZE / 2 + SIZE / N / 2


class World:
    def __init__(self, path):
        g = np.load(path)
        self.g = {k: g[k] for k in g.files}
        self.h = self.g['h'].astype(float)

    def at(self, a, x, z):
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
        r = map_coordinates(self.g[a] if isinstance(a, str) else a, [(np.atleast_1d(z) - AX0) / (SIZE / N), (np.atleast_1d(x) - AX0) / (SIZE / N)], order=1, mode='nearest')
        return r.reshape(x.shape)

    def y(self, x, z):
        r = self.at(self.h, x, z)
        return float(r) if np.ndim(x) == 0 else r

    def h_(self, x, z):
        return self.at(self.h, x, z)

    def g_rd(self, x, z):
        return self.at('rd', x, z)

    def dry(self, x, z):
        """no water here. a land with water puts its own function in"""
        return np.ones(np.broadcast(x, z).shape, bool)


def face(x, z, tx, tz):
    return float(np.degrees(np.arctan2(tx - x, tz - z)))


def bxk(w, h, d, layer, c):
    return Kit().add(bx(w, h, d), layer, c, 0)


def cylk(r_, h):
    return Kit().add(cyl(r_, r_, h, 7), PILLAR, '#8a6244', 50)


def column(h, seed):
    """broken carved pillar"""
    K = Kit()
    K.add(bx(1.5, .35, 1.5, bev=.05), GRANITE, '#d9cdb8', 20)
    K.add(cyl(.55, .50, h, 12, 0, .35), GRANITE, '#e9dfcb', 40, uv='st', scale=(3, h / 1.2))
    g = np.random.default_rng(seed)
    K.add(A.rock(seed + 70, .52, .5), GRANITE, '#d9cdb8', 25, xf=T(0, h + .3, 0))
    K.add(cyl(.52, .52, 1.3, 12), GRANITE, '#d9cdb8', 40, xf=T(1.5, .4, 1.2, g.random() * 360, 1, 90))
    return K


def scatter(W, n, rmin, dens, seed, free=(), slope=.62, rim=7., wet=False):
    """blue noise points where dens(x,z) (0..1) allows"""
    r = np.random.default_rng(seed)
    p = (r.random((n, 2)) - .5) * SIZE
    x, z = p[:, 0], p[:, 1]
    ok = (W.at('rim', x, z) > rim) & (W.at('slope', x, z) < slope)
    if not wet:
        ok &= W.dry(x, z)
    ok &= r.random(n) < dens(x, z)
    p = p[ok]
    if len(free):
        f = np.array(free)
        d = np.hypot(p[:, None, 0] - f[None, :, 0], p[:, None, 1] - f[None, :, 1])
        p = p[(d > f[None, :, 2] + min(rmin, 3) * .5).all(1)]
    cell, out = {}, []
    rr = rmin * rmin
    for q in p:
        a, b = int(q[0] // rmin), int(q[1] // rmin)
        if any((q[0] - o[0]) ** 2 + (q[1] - o[1]) ** 2 < rr for i in (-1, 0, 1) for j in (-1, 0, 1) for o in cell.get((a + i, b + j), ())):
            continue
        cell.setdefault((a, b), []).append(q)
        out.append(q)
    return np.array(out).reshape(-1, 2)


def thin(p, rmin):
    cell, out = {}, []
    for q in p:
        a, b = int(q[0] // rmin), int(q[1] // rmin)
        if any((q[0] - o[0]) ** 2 + (q[1] - o[1]) ** 2 < rmin ** 2 for i in (-1, 0, 1) for j in (-1, 0, 1) for o in cell.get((a + i, b + j), ())):
            continue
        cell.setdefault((a, b), []).append(q)
        out.append(q)
    return np.array(out).reshape(-1, 2)


class Stage:
    """collects what stands where"""
    def __init__(self, W, seed=12):
        self.W, self.S, self.dyn, self.free, self.r = W, [], {}, [], np.random.default_rng(seed)
        self.mk = dict(npc={}, chest=[], camp=[], seed=[], wind=[], sotdae={}, spot={}, lantern=[], water=[])

    def put(self, K, x, z, ry=0., s=1., y=None, clear=0., dy=0.):
        yy = self.W.y(x, z) if y is None else y
        self.S.append((K, T(x, yy + dy, z, ry, s)))
        if clear:
            self.free.append((x, z, clear))

    def look(self, K, x, z, tx, tz, **k):
        self.put(K, x, z, face(x, z, tx, tz), **k)

    def at(self, K, m=None):
        self.S.append((K, np.eye(4) if m is None else m))

    def P(self, x, z, ry=0.):
        return [round(float(x), 2), round(float(self.W.y(x, z)), 2), round(float(z), 2), round(float(ry), 1)]

    def f(self, x, z, t):
        return self.P(x, z, face(x, z, *t))


def hoards(W, mk, camps, seed0, turn):
    """the chest next to every lair moves before its heap of gold"""
    from lair import chest_at
    for i, (x, z, _) in enumerate(camps):
        d = [np.hypot(c[0] - x, c[2] - z) for c in mk['chest']]
        j = int(np.argmin(d))
        assert d[j] < 14, (i, d[j])
        px, pz = chest_at(i + seed0, x, z, i * turn)
        mk['chest'][j] = [round(float(px), 2), round(float(W.y(px, pz)), 2), round(float(pz), 2), round(face(px, pz, x, z), 1)]


def lamps(W, S, mk, dyn=None):
    """light after dark: every glowing part of the scenery becomes one soft sprite. And the places where a fire burns"""
    mk['fire'] = [[round(float(x), 2) for x in (*(M_ @ [*q[:3], 1.])[:3], q[3] * np.cbrt(abs(np.linalg.det(M_[:3, :3]))))] for K, M_ in S for q in K.fires]
    P = []
    for K, M_ in S + [v for k, v in (dyn or {}).items() if k == 'ship']:
        for q in K.p:
            g = q['l'] % 1 > .25
            if not g.any():
                continue
            v = q['v'][g] @ M_[:3, :3].T + M_[:3, 3]
            c, d = (v.max(0) + v.min(0)) / 2, float(np.linalg.norm(v.max(0) - v.min(0)))
            if d < 2.6:
                t = q['c'][g].mean(0)
                P.append([*c, min(.8 + d * 1.5, 2.6) if d > .42 else 2.2 * d] + (['%02x%02x%02x' % tuple(int(255 * min(a, 1)) for a in t / t.max())] if q['l'][g][0] < 1 and t[0] < .9 * t.max() else []))          # cold fire shines in its own colour
    P.sort(key=lambda p: -p[3])
    out = []
    for p in P:                             # one sprite where several small glowing parts sit together
        if all(sum((a - b) ** 2 for a, b in zip(p[:3], o[:3])) > .5 for o in out):
            out.append(p)
    mk['glow'] = [[round(float(x), 2) for x in p[:4]] + p[4:] for p in out]
