"""Mesh primitives used to tailor clothes, hair and props. Space: glTF / Godot (Y up, character faces -Z, its left is -X)."""
import numpy as np
import bpy  # noqa: F401  (provides mathutils)
from mathutils.bvhtree import BVHTree
from mathutils import Vector


def nz(a, axis=-1):
    return a / np.maximum(np.linalg.norm(a, axis=axis, keepdims=True), 1e-12)


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def interp(x, pts):
    """piecewise smooth interpolation through (x, y...) control points (monotone cubic-ish / catmull-rom)"""
    pts = np.array(pts, float)
    xs, ys = pts[:, 0], pts[:, 1:]
    x = np.atleast_1d(np.asarray(x, float))
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
    h = np.diff(xs)[:, None]
    d = np.diff(ys, axis=0) / h
    m = np.zeros_like(ys)
    m[0], m[-1] = d[0], d[-1]
    if len(xs) > 2:
        m[1:-1] = np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(d[:-1] + d[1:] == 0, 1, d[:-1] + d[1:]), 0)
    t = np.clip((x - xs[i]) / h[i, 0], 0, 1)[:, None]
    h00, h10, h01, h11 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2, t**3 - t**2
    out = h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]
    return out[:, 0] if out.shape[1] == 1 else out


def spline(ctrl, n, closed=False):
    """centripetal-ish catmull-rom through control points, resampled to n points by arc length"""
    P = np.array(ctrl, float)
    if len(P) == 2:
        return P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]
    if closed:
        Q = np.vstack([P[-1], P, P[0], P[1]])
        segs = len(P)
    else:
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
        segs = len(P) - 1
    out = []
    for i in range(segs):
        p0, p1, p2, p3 = Q[i:i + 4]
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]
        out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t**3))
    out.append((P[0] if closed else P[-1])[None])
    C = np.vstack(out)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    s = np.linspace(0, L[-1], n)
    return np.stack([np.interp(s, L, C[:, k]) for k in range(C.shape[1])], 1)


def tangents(P):
    return nz(np.gradient(P, axis=0))


class M:
    """A mesh part. st = parametric coords for painting, W = dense bone weights, paint = painter name."""

    def __init__(self, v, f, st=None, W=None, paint='', **kw):
        self.v = np.asarray(v, float)
        self.f = np.asarray(f, int).reshape(-1, 3)
        self.st = np.zeros((len(self.v), 2)) if st is None else np.asarray(st, float)
        self.W = W
        self.paint = paint
        self.n = None
        self.uv = None
        self.outline = np.ones(len(self.v))
        self.ao = None
        self.over = False      # hangs over the legs: never drawn behind its real depth (see build.py)
        self.push = None       # how much deeper it is drawn (see layers)
        self.front = False     # glass in a frame and the like: stays at its real depth (see layers)
        self.tucked = None     # shoulders under a sleeve (see tuck)
        self.loose = False     # swings on its own chain: leaves no baked shade on what is behind it
        self.kw = kw           # painter arguments
        self.size = kw.pop('size', None)   # texel size of its atlas rectangle (w,h)
        self.share = kw.pop('share', None)  # parts with the same key share the atlas rectangle
        self.unwrap = kw.pop('unwrap', False)
        self.group = kw.pop('group', 'body')

    def copy(self):
        import copy
        return copy.deepcopy(self)

    def mirror(self):
        m = self.copy()
        m.v[:, 0] *= -1
        m.f = m.f[:, ::-1]
        if m.n is not None:
            m.n = m.n * [-1, 1, 1]
        return m

    def flip(self):
        self.f = self.f[:, ::-1]
        if self.n is not None:
            self.n = -self.n
        return self

    def xform(self, R=None, t=None, s=None):
        if s is not None:
            self.v = self.v * s
        if R is not None:
            self.v = self.v @ np.asarray(R).T
            if self.n is not None:
                self.n = self.n @ np.asarray(R).T
        if t is not None:
            self.v = self.v + t
        return self

    def normals(self, weld=1e-5):
        self.n = vnormals(self.v, self.f, weld)
        return self.n


def vnormals(v, f, weld=1e-5):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    fn = np.cross(b - a, c - a)
    if weld:
        _, inv = np.unique(np.round(v / weld).astype(np.int64), axis=0, return_inverse=True)
        inv = inv.ravel()
    else:
        inv = np.arange(len(v))
    acc = np.zeros((inv.max() + 1, 3))
    # angle weighting
    for i, (p, q, r) in enumerate(((a, b, c), (b, c, a), (c, a, b))):
        ang = np.arccos(np.clip((nz(q - p) * nz(r - p)).sum(1), -1, 1))
        np.add.at(acc, inv[f[:, i]], nz(fn) * ang[:, None])
    return nz(acc)[inv]


def concat(parts):
    v, f, st, n0 = [], [], [], 0
    for p in parts:
        v.append(p.v)
        st.append(p.st)
        f.append(p.f + n0)
        n0 += len(p.v)
    m = parts[0].copy()
    m.v, m.f, m.st = np.vstack(v), np.vstack(f), np.vstack(st)
    m.outline = np.concatenate([p.outline for p in parts])
    m.W = np.vstack([p.W for p in parts]) if all(p.W is not None for p in parts) else None
    m.n = np.vstack([p.n for p in parts]) if all(p.n is not None for p in parts) else None
    return m


def grid_faces(R, S, flip=False):
    i = np.arange(R - 1)[:, None] * S + np.arange(S - 1)[None]
    i = i.ravel()
    q = np.stack([i, i + 1, i + S + 1, i + S], 1)
    f = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    return f[:, ::-1] if flip else f


def loft(rings, closed=True, paint='', flip=False, s_range=(0, 1), t_range=(0, 1), arc=True, **kw):
    """rings: (R,S,3). Winding: rings going 'down' with S counter-clockwise seen from above give outward normals (flip otherwise)."""
    rings = np.asarray(rings, float)
    if closed:
        rings = np.concatenate([rings, rings[:, :1]], 1)
    R, S, _ = rings.shape
    if arc:
        d = np.linalg.norm(np.diff(rings, axis=0), axis=2).mean(1)
        t = np.concatenate([[0], np.cumsum(d)])
        t = t / max(t[-1], 1e-9)
    else:
        t = np.linspace(0, 1, R)
    s = np.linspace(0, 1, S)
    st = np.stack(np.broadcast_arrays(s[None], t[:, None]), -1).reshape(-1, 2).copy()
    st[:, 0] = lerp(s_range[0], s_range[1], st[:, 0])
    st[:, 1] = lerp(t_range[0], t_range[1], st[:, 1])
    return M(rings.reshape(-1, 3), grid_faces(R, S, flip), st, paint=paint, **kw)


def frames(P, up):
    """per-point frame for a path: tangent, side, normal. up = (n,3) or (3,) preferred normal"""
    T = tangents(P)
    U = np.broadcast_to(np.asarray(up, float), P.shape)
    B = nz(np.cross(T, U))
    N = nz(np.cross(B, T))
    return T, B, N


def tube(P, rad, seg=8, up=(0, 0, 1), paint='', flat=1.0, cap=True, **kw):
    """round tube along P. rad scalar or (n,)"""
    P = np.asarray(P, float)
    T, B, N = frames(P, up)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    r = np.broadcast_to(np.asarray(rad, float), (len(P),))[:, None, None]
    rings = P[:, None] + r * (B[:, None] * np.cos(a)[None, :, None] + flat * N[:, None] * np.sin(a)[None, :, None])
    if cap:
        rings = np.concatenate([np.repeat(P[:1, None], seg, 1), rings, np.repeat(P[-1:, None], seg, 1)], 0)
    m = loft(rings, True, paint, **kw)
    return orient_out(m, P)


def orient_out(m, P):
    """flip faces if the majority point towards the axis P"""
    from scipy.spatial import cKDTree
    c = m.v[m.f].mean(1)
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    _, i = cKDTree(P).query(c)
    if ((c - P[i]) * fn).sum() < 0:
        m.f = m.f[:, ::-1]
    return m


def ribbon(P, up, width, thick=0.0022, paint='', cross=3, bulge=0.0, **kw):
    """flat strap with thickness along P; width scalar or (n,), up = surface normals. Outer face st: s across, t along."""
    P = np.asarray(P, float)
    T, B, N = frames(P, up)
    w = np.broadcast_to(np.asarray(width, float), (len(P),))[:, None, None] / 2
    x = np.linspace(-1, 1, cross)
    h = bulge * (1 - x**2)
    top = P[:, None] + w * B[:, None] * x[None, :, None] + N[:, None] * (thick + h)[None, :, None]
    bot = P[:, None] + w * B[:, None] * x[None, ::-1, None]
    rings = np.concatenate([top, bot], 1)
    m = loft(rings, True, paint, **kw)
    S = 2 * cross + 1
    s = np.concatenate([np.linspace(0, 1, cross), np.linspace(1, 0, cross), [0]])
    m.st[:, 0] = np.tile(s, len(P))[:len(m.st)]
    assert len(m.st) == len(P) * S
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    k = np.isin(m.f % S, np.arange(cross)).all(1)
    ref = N[np.clip(m.f[:, 0] // S, 0, len(P) - 1)]
    if (fn[k] * ref[k]).sum() < 0:
        m.f = m.f[:, ::-1]
    # end caps
    n0 = 0
    caps = []
    for r, fl in ((0, False), (len(P) - 1, True)):
        b = r * S
        for c in range(cross - 1):
            q = [b + c, b + c + 1, b + 2 * cross - 2 - c, b + 2 * cross - 1 - c]
            t = [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
            caps += [x[::-1] for x in t] if fl else t
    m.f = np.vstack([m.f, caps])
    return m


def disc(center, normal, r, seg=16, thick=0.004, paint='', up=(0, 1, 0), dome=0.3, **kw):
    """button / medallion"""
    n = nz(np.asarray(normal, float))
    B = nz(np.cross(np.asarray(up, float), n))
    U = np.cross(n, B)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    c = np.asarray(center, float)
    circ = B[None] * np.cos(a)[:, None] + U[None] * np.sin(a)[:, None]
    prof = [(1.0, 0.0), (1.0, .7), (.92, 1.0), (.55, 1.0 + dome * .8), (0.0, 1.0 + dome)]
    rings = np.stack([c + r * k * circ + n * thick * h for k, h in prof])
    m = loft(rings, True, paint, **kw)
    a2 = np.linspace(0, 2 * np.pi, seg + 1)
    k = np.array([p[0] for p in prof])
    m.st = np.stack([.5 + .5 * k[:, None] * np.cos(a2)[None], .5 - .5 * k[:, None] * np.sin(a2)[None]], -1).reshape(-1, 2)
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    if (fn @ n).sum() < 0:
        m.f = m.f[:, ::-1]
    return m


def sphere(c, r, seg=12, rings=8, paint='', scale=(1, 1, 1), **kw):
    th = np.linspace(0, np.pi, rings + 1)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    R = np.stack([np.stack([np.sin(t) * np.sin(a), np.full(seg, np.cos(t)), np.sin(t) * np.cos(a)], 1) for t in th])
    m = loft(np.asarray(c) + R * r * np.asarray(scale), True, paint, arc=False, **kw)
    return orient_out(m, np.asarray(c, float)[None])


def lathe(profile, seg=20, paint='', axis_pos=(0, 0, 0), **kw):
    """profile: list of (radius, y), top to bottom"""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    R = np.stack([np.stack([r * np.sin(a), np.full(seg, y), r * np.cos(a)], 1) for r, y in profile])
    m = loft(R + np.asarray(axis_pos), True, paint, **kw)
    return m


def extrude_poly(poly, thick, bevel=0.0, paint='', **kw):
    """2D polygon (n,2) in XY extruded symmetric along Z with a bevelled rim (for blades, fans, plates). Convex-ish polygons only."""
    P = np.asarray(poly, float)
    c = P.mean(0)
    if np.cross(np.append(P[1] - P[0], 0), np.append(P[2] - P[1], 0))[2] < 0:
        P = P[::-1]
    inner = c + (P - c) * (1 - bevel)
    z = thick / 2
    n = len(P)
    v = np.vstack([np.c_[inner, np.full(n, z)], np.c_[P, np.zeros(n)], np.c_[inner, np.full(n, -z)], [[*c, z]], [[*c, -z]]])
    f = []
    for i in range(n):
        k = (i + 1) % n
        f += [[i, n + i, n + k], [i, n + k, k], [n + i, 2 * n + i, 2 * n + k], [n + i, 2 * n + k, n + k], [3 * n, i, k], [3 * n + 1, 2 * n + k, 2 * n + i]]
    lo, hi = P.min(0), P.max(0)
    st = (v[:, :2] - lo) / np.maximum(hi - lo, 1e-9)
    return M(v, f, st, paint=paint, **kw)


def clip(m, field):
    """keep the part of the mesh where field(v) > 0, splitting triangles on the zero level"""
    d = field(m.v)
    v, st, out = list(m.v), list(m.st), []
    W = list(m.W) if m.W is not None else None
    ol = list(m.outline)
    cache = {}

    def cut(i, k):
        key = (min(i, k), max(i, k))
        if key not in cache:
            t = d[i] / (d[i] - d[k])
            cache[key] = len(v)
            v.append(m.v[i] + (m.v[k] - m.v[i]) * t)
            st.append(m.st[i] + (m.st[k] - m.st[i]) * t)
            ol.append(m.outline[i])
            if W is not None:
                W.append(m.W[i] + (m.W[k] - m.W[i]) * t)
        return cache[key]
    for t in m.f:
        s = d[t] > 0
        n = s.sum()
        if n == 3:
            out.append(t)
        elif n == 0:
            continue
        elif n == 1:
            i = int(np.argmax(s))
            a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]
            out.append([a, cut(a, b), cut(a, c)])
        else:
            i = int(np.argmin(s))
            a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]
            ab, ac = cut(a, b), cut(a, c)
            out += [[ab, b, c], [ab, c, ac]]
    r = m.copy()
    r.v, r.st, r.f, r.outline = np.array(v), np.array(st), np.array(out, int), np.array(ol)
    if W is not None:
        r.W = np.array(W)
    r.n = None
    return compact(r)


def compact(m):
    used, inv = np.unique(m.f, return_inverse=True)
    m.f = inv.reshape(-1, 3)
    m.v, m.st, m.outline = m.v[used], m.st[used], m.outline[used]
    if m.W is not None:
        m.W = m.W[used]
    if m.n is not None:
        m.n = m.n[used]
    if m.uv is not None:
        m.uv = m.uv[used]
    return m


def same_place(v, eps=1e-5):
    """index of the distinct position every vertex has (both sides of a seam share one)"""
    return np.unique(np.round(v / eps).astype(np.int64), axis=0, return_inverse=True)[1].ravel()


def weld_w(v, W):
    """one weight per place: a seam must not open when the limb moves"""
    i = same_place(v)
    o = np.zeros((i.max() + 1, W.shape[1]))
    np.add.at(o, i, W)
    return (o / np.bincount(i)[:, None])[i]


def weld(m, eps=1e-5):
    _, idx, inv = np.unique(np.round(m.v / eps).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    r = m.copy()
    r.v, r.st, r.outline = m.v[idx], m.st[idx], m.outline[idx]
    if m.W is not None:
        r.W = m.W[idx]
    f = inv[m.f]
    r.f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    r.n = None
    return r


def boundary_loops(f):
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    s = set(map(tuple, e))
    nxt = {a: b for a, b in s if (b, a) not in s}
    loops = []
    while nxt:
        a, b = next(iter(nxt.items()))
        lp = [a]
        del nxt[a]
        while b in nxt:
            lp.append(b)
            b = nxt.pop(b)
        loops.append(lp)
    return loops


def adjacency(f, n):
    from scipy.sparse import coo_matrix
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    e = np.vstack([e, e[:, ::-1]])
    A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr()
    A.data[:] = 1
    return A


def laplacian(v, f, it=5, lam=.5, fixed=None):
    A = adjacency(f, len(v))
    deg = np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]
    v = v.copy()
    for _ in range(it):
        w = v + lam * (A @ v / deg - v)
        if fixed is not None:
            w[fixed] = v[fixed]
        v = w
    return v


def layers(parts, reach=.03, step=.15, grow=.03):
    """cloth that lies under other cloth is drawn a little deeper (vertex colour b, 1 = 13 cm), one step for each layer above it:
    with the few triangles used at a distance the layers would cut through each other otherwise.
    ribbons, cords and fur stay where they are: their two sides must not change places"""
    from scipy.spatial import cKDTree
    top = [m for m in parts if not (m.outline < -.5).any()]
    o = np.cumsum([0] + [len(m.v) for m in top])
    own = np.concatenate([np.full(len(m.f), i) for i, m in enumerate(top)])
    t = Bvh(np.vstack([m.v for m in top]), np.vstack([m.f + k for m, k in zip(top, o)])).t
    for i, m in enumerate(top):
        r, k = np.zeros(len(m.v)), cKDTree(m.v)
        if m.front:
            m.push = r
            continue
        d, q = k.query(m.v, min(14, len(m.v)))
        if (((m.n[q] * m.n[:, None]).sum(-1) < -.5) & (d < .022)).any(1).mean() > .3:
            m.push = r
            continue
        for j, (p, n) in enumerate(zip(m.v, m.n)):
            n, left, seen = Vector(n), reach, set()
            p = Vector(p) + n * .0006
            while left > 0:
                h = t.ray_cast(p, n, left)
                if h[0] is None:
                    break
                if own[h[2]] != i and h[1].dot(n) > .2:
                    seen.add(own[h[2]])
                p, left = h[0] + n * .0004, left - h[3] - .0004
            r[j] = len(seen)
        if r.any():
            r = np.array([r[q].max() for q in k.query_ball_point(m.v, grow)])
        m.push = np.minimum(r, 3) * step
    k, pu = cKDTree(np.vstack([m.v for m in top])), np.concatenate([m.push for m in top])
    for m in parts:
        if m.push is None:                     # a lining goes with its cloth
            m.push = pu[k.query(m.v)[1]]


class Bvh:
    def __init__(self, v, f):
        self.v, self.f = np.asarray(v, float), np.asarray(f, int)
        self.t = BVHTree.FromPolygons([tuple(p) for p in self.v], [tuple(int(i) for i in q) for q in self.f])

    def near(self, p):
        """nearest point, normal, triangle, distance (vectorised by loop)"""
        P, N, I, D = [], [], [], []
        for q in p:
            a, n, i, d = self.t.find_nearest(Vector(q))
            P.append(a)
            N.append(n)
            I.append(i)
            D.append(d)
        return np.array(P), np.array(N), np.array(I), np.array(D)

    def ray(self, o, d, maxd=10.0):
        """distance to first hit or nan"""
        out = np.full(len(o), np.nan)
        for k, (a, b) in enumerate(zip(o, d)):
            r = self.t.ray_cast(Vector(a), Vector(b), maxd)
            if r[0] is not None:
                out[k] = r[3]
        return out

    def bary(self, p):
        P, N, I, D = self.near(p)
        t = self.f[I]
        a, b, c = self.v[t[:, 0]], self.v[t[:, 1]], self.v[t[:, 2]]
        v0, v1, v2 = b - a, c - a, P - a
        d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
        d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
        den = np.maximum(d00 * d11 - d01 * d01, 1e-18)
        y, z = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        B = np.clip(np.stack([1 - y - z, y, z], 1), 0, 1)
        return t, B / B.sum(1, keepdims=True), P, N, D


def fill_nan_circ(r):
    ok = ~np.isnan(r)
    if ok.all() or not ok.any():
        return r
    n = len(r)
    i = np.arange(n)
    ii = np.concatenate([i[ok] - n, i[ok], i[ok] + n])
    rr = np.tile(r[ok], 3)
    return np.interp(i, ii, rr)


def rot(axis, deg):
    a = np.radians(deg)
    x, y, z = nz(np.asarray(axis, float))
    c, s, C = np.cos(a), np.sin(a), 1 - np.cos(a)
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
