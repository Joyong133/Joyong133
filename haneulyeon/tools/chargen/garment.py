"""Tailoring on top of the base body: shells, sleeves, skirts, coats, boots, straps and their skin weights."""
import numpy as np
from mesh import (M, Bvh, clip, compact, weld, laplacian, loft, ribbon, tube, vnormals, nz, lerp, smooth, interp, spline, fill_nan_circ,
                  tangents, boundary_loops, concat)


class Rig:
    """skeleton + spring chains"""

    def __init__(self, base):
        self.names = list(base.bones)
        self.parent = list(base.parent)
        self.head = [h.copy() for h in base.head]
        self.springs = []

    def id(self, n):
        return self.names.index(n)

    def chain(self, name, parent, pts, **spring):
        p = self.id(parent)
        ids = []
        for i, q in enumerate(pts):
            self.names.append(f'{name}_{i}')
            self.parent.append(p)
            self.head.append(np.asarray(q, float))
            p = len(self.names) - 1
            ids.append(p)
        self.springs.append(dict(name=name, root=f'{name}_0', end=f'{name}_{len(pts) - 1}', **spring))
        return ids

    def pad(self, W):
        n = len(self.names)
        return W if W.shape[1] == n else np.pad(W, ((0, 0), (0, n - W.shape[1])))


def chain_w(rig, ids, t, parent):
    """weights along a chain for param t (0 root .. 1 end); the first half segment blends from the parent bone"""
    n = len(ids) - 1
    x = np.clip(np.asarray(t, float), 0, 1) * n - .5
    i = np.floor(x).astype(int)
    fr = x - i
    W = np.zeros((len(x), len(rig.names)))
    par = rig.id(parent)
    a = np.where(i < 0, par, np.array(ids)[np.clip(i, 0, n - 1)])
    b = np.array(ids)[np.clip(i + 1, 0, n - 1)]
    r = np.arange(len(x))
    np.add.at(W, (r, a), 1 - fr)
    np.add.at(W, (r, b), fr)
    return W


def b_head_y(base):
    return base.head[base.idx['Head']][1] - .06


class Body:
    def __init__(self, base):
        self.b = base
        ks = [k for k in base.body if k.startswith('Body_SKIN')]
        off = np.cumsum([0] + [len(base.body[k]['v']) for k in ks])
        sk = {a: np.concatenate([base.body[k][a] for k in ks]) for a in ('v', 'n', 'uv', 'W')}
        sk['f'] = np.concatenate([base.body[k]['f'] + o for k, o in zip(ks, off)])
        m = M(sk['v'], sk['f'], sk['uv'], sk['W'])
        m.n = sk['n']
        self.skin = m
        lab = self._islands(sk['f'], len(sk['v']))
        self.lab = lab
        isl = {}
        for k in np.unique(lab):
            i = np.where(lab == k)[0]
            isl[k] = (len(i), sk['v'][i].min(0), sk['v'][i].max(0))
        self.isl = isl
        names = {}
        for k, (n, lo, hi) in isl.items():
            c = (lo + hi) / 2
            side = 'L' if c[0] < 0 else 'R'
            if hi[0] - lo[0] > .25 and hi[1] - lo[1] > .3:
                nm = 'torso'
            elif hi[1] - lo[1] > .5:
                nm = side + 'leg'
            elif hi[0] - lo[0] > .35:
                nm = side + 'arm'
            elif lo[1] > b_head_y(base):
                nm = 'skull'
            elif hi[1] < .2:
                nm = side + 'foot'
            else:
                nm = side + 'hand'
            names[k] = nm
        self.part = np.array([names[k] for k in lab])
        self.bvh = {}

    @staticmethod
    def _islands(f, n):
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        e = np.vstack([f[:, [0, 1]], f[:, [1, 2]]])
        return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1]

    def tree(self, *parts):
        key = tuple(sorted(parts))
        if key not in self.bvh:
            if not parts:
                f = self.skin.f
            else:
                f = self.skin.f[np.isin(self.part[self.skin.f[:, 0]], parts)]
            self.bvh[key] = Bvh(self.skin.v, f)
        return self.bvh[key]

    def region(self, *parts):
        f = self.skin.f[np.isin(self.part[self.skin.f[:, 0]], parts)]
        m = self.skin.copy()
        m.f = f
        return weld(compact(m), 1e-4)

    # ---- weights
    def skin_to(self, m, *parts, smooth_it=0):
        t = self.tree(*parts)
        tri, B, *_ = t.bary(m.v)
        W = (self.skin.W[tri] * B[..., None]).sum(1)
        if smooth_it:
            from mesh import adjacency, weld_w
            A = adjacency(m.f, len(m.v))
            d = np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]
            for _ in range(smooth_it):
                W = weld_w(m.v, .5 * W + .5 * (A @ W) / d)
        m.W = W / W.sum(1, keepdims=True)
        return m

    # ---- cross sections
    def ring_y(self, y, seg, off, *parts, center=None, convex=.0, maxr=.5):
        """horizontal ring. s=0 back(+Z), .25 +X, .5 front(-Z), .75 -X"""
        t = self.tree(*(parts or ('torso',)))
        if center is None:
            o = np.array([[0, y, 0], [0, y, 0.]])
            d = t.ray(o, np.array([[0, 0, 1.], [0, 0, -1.]]))
            d = np.nan_to_num(d, nan=.06)
            center = (0, (d[0] - d[1]) / 2)
        a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        D = np.stack([np.sin(a), np.zeros(seg), np.cos(a)], 1)
        O = np.tile([center[0], y, center[1]], (seg, 1))
        r = t.ray(O, D, maxr)
        r = fill_nan_circ(r)
        if convex:
            r = lerp(r, self._hull_r(r, a), convex)
        return O + D * (r + off)[:, None]

    @staticmethod
    def _hull_r(r, a):
        """radius of the convex hull of a star-shaped ring in the same directions"""
        from scipy.spatial import ConvexHull
        p = np.stack([r * np.sin(a), r * np.cos(a)], 1)
        h = p[ConvexHull(p).vertices]
        out = np.zeros_like(r)
        q = np.roll(h, -1, 0)
        for i, (sx, cx) in enumerate(zip(np.sin(a), np.cos(a))):
            d = np.array([sx, cx])
            e = q - h
            den = d[0] * e[:, 1] - d[1] * e[:, 0]
            with np.errstate(divide='ignore', invalid='ignore'):
                u = (h[:, 0] * e[:, 1] - h[:, 1] * e[:, 0]) / den
                w = (h[:, 0] * d[1] - h[:, 1] * d[0]) / den
            ok = (u > 0) & (w >= -1e-6) & (w <= 1 + 1e-6)
            out[i] = u[ok].max() if ok.any() else r[i]
        return out

    def ring_x(self, x, seg, off, part, down=0., wide=1.):
        """ring around an arm at |x|. s=0 top, .25 front(-Z), .5 bottom, .75 back"""
        t = self.tree(part)
        sg = -1 if part[0] == 'L' else 1
        a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        c = self.arm_axis(abs(x), part)
        D = np.stack([np.zeros(seg), np.cos(a), -np.sin(a)], 1)
        O = np.tile([sg * abs(x), c[1], c[2]], (seg, 1))
        r = fill_nan_circ(t.ray(O, D, .3))
        r = np.nan_to_num(r, nan=.03)
        return O + D * (r + off)[:, None]

    def arm_axis(self, x, part):
        S = 'Left' if part[0] == 'L' else 'Right'
        b = self.b
        P = np.array([b.head[b.idx[S + k]] for k in ('UpperArm', 'LowerArm', 'Hand')])
        P[:, 0] = np.abs(P[:, 0])
        xx = np.concatenate([[0], P[:, 0], [P[2, 0] + .1]])
        yy = np.concatenate([[P[0, 1]], P[:, 1], [P[2, 1]]])
        zz = np.concatenate([[P[0, 2]], P[:, 2], [P[2, 2]]])
        sg = -1 if part[0] == 'L' else 1
        return np.array([sg * x, np.interp(x, xx, yy), np.interp(x, xx, zz)])

    def leg_axis(self, y, part):
        S = 'Left' if part[0] == 'L' else 'Right'
        b = self.b
        P = np.array([b.head[b.idx[S + k]] for k in ('Foot', 'LowerLeg', 'UpperLeg')])
        return np.array([np.interp(y, P[:, 1], P[:, 0]), y, np.interp(y, P[:, 1], P[:, 2])])

    def ring_leg(self, y, seg, off, part):
        t = self.tree(part, part[0] + 'foot')
        c = self.leg_axis(y, part)
        a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        D = np.stack([np.sin(a), np.zeros(seg), np.cos(a)], 1)
        O = np.tile(c, (seg, 1))
        r = fill_nan_circ(t.ray(O, D, .3))
        return O + D * (np.nan_to_num(r, nan=.05) + off)[:, None]

    # ---- garments
    def shell(self, parts, field=None, off=.006, it=4, lam=.5, fat=None, paint='', **kw):
        """cloth following the body surface; `fat(v)` adds extra thickness per vertex"""
        m = self.region(*parts)
        n = vnormals(m.v, m.f)
        base_v = m.v.copy()
        o = off if fat is None else off + fat(m.v)
        o = np.broadcast_to(np.asarray(o, float), (len(m.v),))[:, None]
        v = base_v + n * o
        for _ in range(it):
            v = laplacian(v, m.f, 1, lam)
            t = self.tree(*parts)
            P, N, _, _ = t.near(v)
            d = ((v - P) * N).sum(1)
            push = np.clip(o[:, 0] * .8 - d, 0, None)
            v = v + N * push[:, None]
        m.v = v
        if field is not None:
            m = clip(m, field)
        m.paint, m.kw = paint, dict(kw)
        m.size, m.share, m.unwrap, m.group = m.kw.pop('size', None), m.kw.pop('share', None), m.kw.pop('unwrap', True), m.kw.pop('group', 'body')
        m.n = vnormals(m.v, m.f)
        return m

    def sleeve(self, side, xs, off, seg=20, drop=None, paint='', wr=0.0, wn=9, **kw):
        """xs: |x| stations, off: thickness per station, drop: extra hang below the arm (wide sleeves)"""
        part = side + 'arm'
        xs = np.asarray(xs, float)
        off = np.broadcast_to(np.asarray(off, float), xs.shape)
        a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        R = []
        for i, x in enumerate(xs):
            r = self.ring_x(x, seg, off[i], part)
            if drop is not None:
                under = np.clip(-np.cos(a), 0, 1) ** 1.2
                r[:, 1] -= under * drop[i]
                r[:, 2] = lerp(r[:, 2], self.arm_axis(x, part)[2], under * np.clip(drop[i] * 3.0, 0, .55))
            if wr:
                w = wr * np.sin(i * 2 * np.pi / len(xs) * wn + 1.8 * np.sin(a)) * (.35 + .65 * np.clip(-np.cos(a) * .6 + .5, 0, 1))
                c = self.arm_axis(x, part)
                r = r + nz(r - c) * w[:, None]
            R.append(r)
        m = loft(np.array(R), True, paint, **kw)
        P = np.array([self.arm_axis(x, part) for x in np.linspace(xs[0], xs[-1], 40)])
        from mesh import orient_out
        return orient_out(m, P)

    def leg_tube(self, side, ys, off, seg=20, paint='', **kw):
        part = side + 'leg'
        off = np.broadcast_to(np.asarray(off, float), np.shape(ys))
        R = np.array([self.ring_leg(y, seg, o, part) for y, o in zip(ys, off)])
        m = loft(R, True, paint, **kw)
        if side == 'R':     # mirrored so that both legs can share one texture
            m.st[:, 0] = 1 - m.st[:, 0]
        P = np.array([self.leg_axis(y, part) for y in np.linspace(min(ys), max(ys), 40)])
        from mesh import orient_out
        return orient_out(m, P)


TOP = ('torso', 'Larm', 'Rarm')


def under(field, x=.120):
    """a jacket body reaches into its sleeves"""
    return lambda v: np.minimum(field(v), x - np.abs(v[:, 0]))


def tuck(m, y0=1.22, x0=.074, x1=.094, d=.004):
    """the shoulders of a jacket, which lie under the sleeves: closer to the body and without ink, so no movement brings them out"""
    k = smooth(x0, x1, np.abs(m.v[:, 0])) * smooth(y0, y0 + .05, m.v[:, 1])
    m.outline = m.outline * (1 - k)
    m.v = m.v - m.n * (d * k)[:, None]
    m.tucked = lambda v: smooth(x0, x1, np.abs(v[:, 0])) * smooth(y0, y0 + .05, v[:, 1])
    return m


def lining(m, off=.0025, paint=None, **kw):
    """inner side of an open garment"""
    r = m.copy()
    n = vnormals(m.v, m.f) if m.n is None else m.n
    r.v = m.v - n * off
    r.f = m.f[:, ::-1]
    r.n = -n
    r.outline = np.full(len(r.v), -1.)          # no ink hull at all: with fewer triangles it would show through the cloth
    if paint is not None:
        r.paint = paint
        r.kw = dict(kw)
        r.size = r.kw.pop('size', (64, 64))
        r.share = r.kw.pop('share', None)
    return r


def surf_ribbon(path, tree, width, off=.002, n=40, thick=.0025, paint='', closed=False, bulge=0., smooth_n=2, resample=True, cross=3, **kw):
    """strap lying on a surface; path points are snapped on `tree`"""
    P = spline(path, n, closed) if resample else np.asarray(path, float)
    Q, N, _, _ = tree.near(P)
    s = np.sign(((P - Q) * N).sum(1) + 1e-9)
    for _ in range(smooth_n):
        N[1:-1] = nz(N[:-2] + 2 * N[1:-1] + N[2:])
    P2 = Q + N * off
    for _ in range(smooth_n):
        P2[1:-1] = .25 * P2[:-2] + .5 * P2[1:-1] + .25 * P2[2:]
    del s
    m = ribbon(P2, N, width, thick, paint, cross=cross, bulge=bulge, **kw)
    m.path, m.pn = P2, N
    return m


def skirt(top_ring, ys, flare, seg=None, pleats=0, depth=.0, center=None, open_front=0., paint='', wave=0., front=None, squash=1., clear=None, **kw):
    """top_ring (S,3) at the waist; ys descending heights; flare: radius added at each height.
    pleats: number of knife pleats. `front(s)` optional length multiplier around the ring (asymmetric hems)."""
    S = len(top_ring)
    c = np.array([0, 0, top_ring[:, 2].mean()]) if center is None else np.array([center[0], 0, center[1]])
    d = top_ring - c
    d[:, 1] = 0
    r0 = np.linalg.norm(d, axis=1)
    u = d / r0[:, None]
    s = np.arange(S) / S
    y0 = top_ring[:, 1].mean()
    k = (y0 - np.asarray(ys)) / (y0 - ys[-1])
    R = []
    ln = np.ones(S) if front is None else front(s)
    for i, y in enumerate(ys):
        rr = r0 + flare[i]
        if pleats:
            ph = (s * pleats) % 1
            saw = np.where(ph < .72, ph / .72, 1 - (ph - .72) / .28)
            rr = rr + depth * (saw - .5) * smooth(0, .35, k[i])
        if wave:
            rr = rr + wave * k[i] * np.sin(s * 2 * np.pi * 7 + 1.3) * .5 + wave * k[i] * np.sin(s * 2 * np.pi * 11 + .4) * .3
        yy = y0 + (y - y0) * ln + (top_ring[:, 1] - y0) * (1 - k[i])
        if clear is not None and i:
            q = clear(y0 + (y - y0) * float(np.median(ln)))
            if q is not None:
                rr = np.maximum(rr, np.linalg.norm((q - c)[:, [0, 2]], axis=1))
        p = c + u * rr[:, None] * [1, 1, squash if i else 1]
        p[:, 1] = yy
        R.append(p)
    m = loft(np.array(R), True, paint, **kw)
    # outward orientation
    fc = m.v[m.f].mean(1) - c
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    fc[:, 1] = 0
    if (fc * fn).sum() < 0:
        m.f = m.f[:, ::-1]
    m.grid = (len(ys), S + 1)
    m.axis = c
    if pleats:                            # no ink inside the folds, only along the ridges and the hem
        ph = (np.r_[s, 0] * pleats) % 1
        ridge = np.where(ph < .72, ph / .72, 1 - (ph - .72) / .28)
        m.outline = np.concatenate([np.maximum(.9 * ridge ** 1.5, .7 * (i == len(ys) - 1)) for i in range(len(ys))])
    return m


def overskirt(sk, s0, s1, t1=None, off=.006, span=5, paint='', y1=None, **kw):
    """a smooth panel that lies on the ridges of a skirt and moves with it: its columns and rows are those of the skirt,
    with the same weights (s: 0 back, .5 front; the hem at the share t1 of the length or at the height y1)"""
    from scipy import ndimage as ndi
    R, S = sk.grid
    G, W, T = sk.v.reshape(R, S, 3), sk.W.reshape(R, S, -1), sk.st[:, 1].reshape(R, S)[:, 0]
    d = G - sk.axis
    rad = np.hypot(d[..., 0], d[..., 2])
    ang = d / rad[..., None]
    env = np.array([ndi.gaussian_filter1d(ndi.maximum_filter1d(r[:-1], span, mode='wrap'), span * .5, mode='wrap') for r in rad])
    env = np.maximum(np.hstack([env, env[:, :1]]), rad) + off
    P = np.dstack([sk.axis[0] + ang[..., 0] * env, G[..., 1], sk.axis[2] + ang[..., 2] * env])
    j = 1 + (np.abs(T - t1).argmin() if y1 is None else np.abs(G[..., 1].mean(1) - y1).argmin())
    c0, c1 = round(s0 * (S - 1)), round(s1 * (S - 1))
    i = np.arange(c0, c1 + np.sign(c1 - c0), np.sign(c1 - c0)) % (S - 1)
    m = loft(P[:j][:, i], False, paint, **kw)
    m.W = W[:j][:, i].reshape(-1, W.shape[2])
    m.over = True
    fc = m.v[m.f].mean(1) - sk.axis
    fc[:, 1] = 0
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    if (fc * fn).sum() < 0:
        m.f = m.f[:, ::-1]
    return m


def ring_chains(rig, name, parent, m, count, joints, legs=.0, phase=0., top=.12, calf=.0, span=.0, **spring):
    """spring chains hanging around a skirt / coat grid mesh (m.st: s around, t down) and its weights"""
    R, S = m.grid
    G = m.v.reshape(R, S, 3)
    tt = np.linspace(top, 1, joints)
    cs, W = [], None
    ids_all = []
    for c in range(count):
        s = (c / count + phase) % 1
        x = s * (S - 1)
        i, fr = int(x), x - int(x)
        col = G[:, i] * (1 - fr) + G[:, min(i + 1, S - 1)] * fr
        rt = np.linspace(0, 1, R)
        t_of = m.st[:, 1].reshape(R, S)[:, i]
        del rt
        pts = np.stack([np.interp(tt, t_of, col[:, k]) for k in range(3)], 1)
        ids_all.append(rig.chain(f'{name}{c}', parent, pts, **spring))
        cs.append(s)
    n = len(rig.names)
    s, t = m.st[:, 0], m.st[:, 1]
    W = np.zeros((len(m.v), n))
    x = ((s - phase) * count) % count
    i = np.floor(x).astype(int) % count
    fr = x - np.floor(x)
    fr = smooth(0, 1, fr)
    tt2 = np.clip((t - top) / (1 - top), 0, 1)
    for c in range(count):
        w = chain_w(rig, ids_all[c], tt2, parent)
        W += w * ((i == c) * (1 - fr) + ((i + 1) % count == c) * fr)[:, None]
    hard = 1 - smooth(top * .3, top, t)
    P = np.zeros_like(W)
    P[:, rig.id(parent)] = 1
    W = W * (1 - hard[:, None]) + P * hard[:, None]
    if legs:
        # upper part follows the thighs so knees do not poke through
        xk = m.v[:, 0]
        k = legs * smooth(.05, .5, t)
        L = np.zeros_like(W)
        wl = np.clip(.5 - xk / (.12 + span * t), 0, 1)      # towards the hem of a long robe the cloth spans from leg to leg
        lo = 0.
        if calf:                              # a heel that swings back takes the back of the hem along
            kn = rig.head[rig.id('LeftLowerLeg')][1]
            lo = calf * smooth(-.03, .10, m.v[:, 2]) * smooth(kn + .04, kn - .22, m.v[:, 1])
        for q, w in (('Left', wl), ('Right', 1 - wl)):
            L[:, rig.id(q + 'UpperLeg')] = w * (1 - lo)
            L[:, rig.id(q + 'LowerLeg')] = w * lo
        W = W * (1 - k[:, None]) + L * k[:, None]
    m.W = W / W.sum(1, keepdims=True)
    m.over = True
    return ids_all


def hang(rig, name, parent, path, width, joints=4, up=(0, 0, -1), paint='', thick=.002, n=14, cross=3, bulge=0., **kw):
    """free hanging ribbon (knots, daenggi, tassels) with its own spring chain"""
    spring = kw.pop('spring', {})
    P = spline(path, n)
    m = ribbon(P, up, width, thick, paint, cross=cross, bulge=bulge, **kw)
    ids = rig.chain(name, parent, spline(path, joints), **spring)
    m.W = chain_w(rig, ids, m.st[:, 1], parent)
    m.loose = True
    return m


def bow(c, right, fwd, size=.09, width=.05, paint='plain', droop=.0, tilt=.0, depth=.30, sides=(-1, 1), **kw):
    """two wide loops seen from `fwd`, returns a list of meshes"""
    c, right, fwd = np.asarray(c, float), nz(np.asarray(right, float)), nz(np.asarray(fwd, float))
    up = nz(np.cross(fwd, right))
    if up[1] < 0:
        up = -up
    out = []
    for sg in sides:
        t = np.linspace(0, 1, 19)
        a = t * 2 * np.pi
        x = size * (1 - np.cos(a)) * .5
        z = size * depth * np.sin(a) * (.35 + .65 * (1 - np.cos(a)) * .5)
        P = c + right * (sg * x)[:, None] + fwd * z[:, None] + up * (x / size * tilt * size - (x / size) ** 2 * droop)[:, None]
        cen = c + right * (sg * size * .55) + up * (tilt * size * .55)
        N = nz(P - cen + 1e-9)
        N = nz(N - up * (N @ up)[:, None])
        w = width * interp(t, [(0, .30), (.18, .70), (.42, 1.), (.58, 1.), (.82, .70), (1, .30)])
        out.append(ribbon(P, N, w, .002, paint, cross=5, bulge=.003, **kw))
    return out


def rigid(rig, m, bone):
    W = np.zeros((len(m.v), len(rig.names)))
    W[:, rig.id(bone)] = 1
    m.W = W
    return m
