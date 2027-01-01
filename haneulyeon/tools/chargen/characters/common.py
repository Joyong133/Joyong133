"""Pieces shared by several costumes: baggy trousers, coat panels, crossed collars, rope, tassels, fur, spiky hair."""
import numpy as np
from mesh import *
from garment import *
from paint import painter, C, cloth, over, band, gold, shade_ao, edge_lines, strokes, gild, vnoise, fbm, ridge, aa, hexc


# ---------------------------------------------------------------- painters
@painter
def jade_gem(c, col='#8fe3c0', dark='#2c8f76'):
    n = c.n[:, 1] * .5 + .5
    r = lerp(C(dark), C(col), smooth(.1, .8, n)[:, None])
    r = over(r, '#f4fff8', smooth(.72, .8, n) * .8)
    return r, .25


@painter
def ember_gem(c, col='#ffb347', dark='#c22d12'):
    n = c.n[:, 1] * .5 + .5
    r = lerp(C(dark), C(col), smooth(.0, .8, n)[:, None])
    r = over(r, '#fff6d8', smooth(.72, .82, n) * .9)
    return r, .75


@painter
def tassel(c, col='#cf4250', deep='#8f2340'):
    r = np.tile(C(col), (len(c.s), 1)) * (1 - .35 * smooth(.3, .8, np.abs(((c.s * 13) % 1) - .5) * 2))[:, None]
    return lerp(r, C(deep), (smooth(.3, 1.1, c.t) * .6)[:, None]), 0.


@painter
def rope(c, col='#d8b06a', dark='#8a5a2c', turns=60, slant=1.):
    ph = (c.t * turns + c.s * 2 * slant) % 1
    r = lerp(C(col), C(dark), (smooth(.55, 1., np.abs(ph - .5) * 2) * .85)[:, None])
    r = r * (.94 + .12 * vnoise(c.x * 900, c.y * 900, 2))[:, None]
    return shade_ao(c, r, .45), .15


@painter
def fur(c, col='#fbf8f4', deep='#c3c9da', scale=1.):
    q = ridge(c.s * 46 * scale + .8 * vnoise(c.s * 20, c.t * 6, 2), c.t * 5, 3, 4)
    r = lerp(C(col), C(deep), (smooth(.72, .98, q) * .55)[:, None])
    r = r * (.96 + .08 * vnoise(c.s * 220 * scale, c.t * 20, 6))[:, None]
    return shade_ao(c, r, .35), 0.


@painter
def wrap_cloth(c, col='#efe6d8', turns=7, slant=.6, line='#a98f78'):
    """bandage / puttee wrapped around a limb"""
    r = cloth(c, col, folds=.05, ao=.5, seed=3)
    ph = (c.t * turns + c.s * slant + .10 * np.sin(c.s * 2 * np.pi)) % 1
    r = r * (1 - .20 * smooth(.80, .98, ph))[:, None]
    r = over(r, line, band(ph, .955, .995, .01) * .75)
    r = over(r, '#ffffff', band(ph, .03, .16, .03) * .35)
    return r


@painter
def lamellar(c, col='#3a3230', trim='#d9a24e', cord='#c23a2c', nx=9, ny=3, dark='#1f1a1c'):
    """small overlapping plates laced with cord, bronze rim"""
    u, v = c.s * nx, c.t * ny
    j = np.floor(v)
    fu = ((u + .5 * (j % 2)) % 1) - .5
    fv = v - j
    r = lerp(C(dark), C(col), smooth(0, .8, fv)[:, None])
    d = np.maximum(np.abs(fu) - .44, 0)
    r = r * (1 - .55 * smooth(.40, .48, np.abs(fu)) * (fv > .05))[:, None]
    r = over(r, '#8f8078', band(fv, .80, .90, .03) * .6)
    r = over(r, cord, aa(np.maximum(np.abs(fu) - .07, np.abs(fv - .28) - .16), .03))
    e = np.minimum(np.minimum(c.y, c.dim[1] - c.y), np.minimum(c.x, c.dim[0] - c.x))
    g = smooth(.0052, .0046, e)
    del d
    return lerp(shade_ao(c, r, .45), gold(c) * C(trim) / C('#f3cf7a'), g[:, None]), np.maximum(g, .3)


# ---------------------------------------------------------------- garments
def baggy(ch, side, ys, off, seg=22, wr=.004, wn=6, seed=0, paint='plain', **kw):
    """loose trouser leg with cloth folds"""
    B = ch.body
    part = side + 'leg'
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    R = []
    for i, (y, o) in enumerate(zip(ys, off)):
        r = B.ring_leg(y, seg, 0, part)
        c = B.leg_axis(y, part)
        a = np.linspace(0, 2 * np.pi, seg, endpoint=False) * (-1 if side == 'R' else 1)
        rad = np.linalg.norm((r - c)[:, [0, 2]], axis=1)
        k = np.clip(o / .03, 0, 1) * .55
        rad = lerp(rad, rad.mean(), k) + o
        rad = rad + wr * np.clip(o / .02, 0, 1) * np.sin(wn * a * .5 + i * 1.9 + seed) + wr * .7 * np.sin(i * 2.6 + 2 * a + seed) * np.clip(o / .02, 0, 1)
        d = nz((r - c) * [1, 0, 1])
        q = c + d * rad[:, None]
        q[:, 1] = y
        R.append(q)
    m = loft(np.array(R), True, paint, **kw)
    if side == 'R':
        m.st[:, 0] = 1 - m.st[:, 0]
    P = np.array([B.leg_axis(y, part) for y in np.linspace(min(ys), max(ys), 40)])
    return orient_out(m, P)


def panel(ch, name, parent, y0, s0, s1, ys, flare, off=.014, seg=9, count=2, joints=4, paint="plain", cut=None, line=None, lin='#8f2340', convex=1., curl=0., legs=.0, top=.0, spring=None, lining_kw=None, clear=0., **kw):
    """hanging coat panel covering the arc s0..s1 around the waist (s: 0 back, .25 +X, .5 front, .75 -X)"""
    B, rig = ch.body, ch.rig
    ring = B.ring_y(y0, 96, off, convex=convex)
    sr = np.arange(97) / 96
    ringc = np.vstack([ring, ring[:1]])
    s = np.linspace(s0, s1, seg)
    P = np.stack([np.interp(s % 1, sr, ringc[:, k]) for k in range(3)], 1)
    c = np.array([0, 0, ring[:, 2].mean()])
    d = P - c
    d[:, 1] = 0
    r0 = np.linalg.norm(d, axis=1)
    u = d / r0[:, None]
    q = np.linspace(-1, 1, seg)
    H = np.ones(seg) if cut is None else cut(np.linspace(0, 1, seg))
    R = []
    for i, y in enumerate(ys):
        k = (y0 - y) / (y0 - ys[-1])
        rr = r0 + flare[i] + curl * k * q ** 2
        if clear and y0 - .22 < y < y0:                  # never closer to the hips than this
            g = B.ring_y(y, 96, clear, convex=1.)
            g = np.linalg.norm((g - c)[:, [0, 2]], axis=1)
            rr = np.maximum(rr, np.interp(s % 1, sr, np.append(g, g[0])))
        p = c + u * rr[:, None]
        p[:, 1] = y0 + (y - y0) * H
        R.append(p)
    m = loft(np.array(R), False, paint, **kw)
    fc = m.v[m.f].mean(1) - c
    fc[:, 1] = 0
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    if (fc * fn).sum() < 0:
        m.f = m.f[:, ::-1]
    G = m.v.reshape(len(ys), seg, 3)
    t = m.st[:, 1].reshape(len(ys), seg)[:, 0]
    tt = np.linspace(top, 1, joints)
    ids = []
    for c_i in range(count):
        x = (c_i + .5) / count * (seg - 1)
        i, fr = int(x), x - int(x)
        col = G[:, i] * (1 - fr) + G[:, min(i + 1, seg - 1)] * fr
        ids.append(rig.chain(f'{name}{c_i}', parent, np.stack([np.interp(tt, t, col[:, k]) for k in range(3)], 1), **(spring or dict(stiffness=.8, drag=.45, gravity=.7, collide='legs', radius=.05))))
    W = np.zeros((len(m.v), len(rig.names)))
    x = np.clip(m.st[:, 0] * count - .5, 0, count - 1)
    i = np.minimum(np.floor(x).astype(int), count - 1)
    fr = smooth(0, 1, x - i)
    tq = np.clip((m.st[:, 1] - top) / (1 - top), 0, 1)
    for c_i in range(count):
        w = chain_w(rig, ids[c_i], tq, parent)
        W += w * ((i == c_i) * (1 - fr) + (i + 1 == c_i) * fr)[:, None]
    if legs:
        k = legs * smooth(.05, .5, m.st[:, 1])
        L = np.zeros_like(W)
        wl = np.clip(.5 - m.v[:, 0] / .12, 0, 1)
        L[:, rig.id('LeftUpperLeg')] = wl
        L[:, rig.id('RightUpperLeg')] = 1 - wl
        W = W * (1 - k[:, None]) + L * k[:, None]
    m.W = W / W.sum(1, keepdims=True)
    m.over = True
    ch.add(m)
    if lin is not None:
        lk = dict(paint='plain', col=lin, size=(64, 64))
        lk.update(lining_kw or {})
        ch.add(lining(m, .003, lk.pop('paint'), **lk))
    return m


def put_chain(ch, ids, m, p, L, parent):
    t = np.clip((p[1] - m.v[:, 1]) / L, 0, 1)
    m.W = chain_w(ch.rig, ids, t, parent)
    m.loose = True
    ch.add(m)
    return m


def pendant(ch, name, parent, p, L=.16, col='#cf4250', deep='#8f2340', gem='jade_gem', cord=None, plate=True, knots=1, r=1., collide=None):
    """knotted pendant: plate, knot and tassel, on its own spring chain"""
    p = np.asarray(p, float)
    T = L + .04
    sp = dict(stiffness=.6, drag=.4, gravity=1.)
    if collide:
        sp['collide'] = collide
    ids = ch.rig.chain(name, parent, [p, p + [0, -T * .25, 0], p + [0, -T * .5, 0], p + [0, -T, 0]], **sp)
    put = lambda m: put_chain(ch, ids, m, p, T, parent)
    put(tube([p + [0, .01, 0], p + [0, -.045, 0]], .0024, 6, paint='plain', col=cord or col))
    out = nz(np.array([p[0], 0, p[2]]) + 1e-9)
    y = -.045
    if plate:
        k = extrude_poly(np.array([(0, .024), (.018, 0), (0, -.024), (-.018, 0)]) * r, .009, .28, paint=gem)
        R = np.stack([np.cross([0, 1, 0], out), [0, 1, 0], out], 1)
        k.xform(R=R, t=p + [0, -.062, 0])
        put(k)
        y = -.088
    for i in range(knots):
        put(sphere(p + [0, y - .008 - i * .015, 0], .0085 * r, 10, 6, 'metal' if i % 2 == 0 else gem))
    y = y - knots * .015
    ys = np.array([0, .010, .03, .06, max(L + y, .07)])
    rr = np.array([.004, .0095, .0105, .0125, .0145]) * r
    a = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    R = np.stack([np.stack([q * np.cos(a), np.full(10, -yy), q * np.sin(a)], 1) for q, yy in zip(rr, ys)]) + p + [0, y, 0]
    put(orient_out(loft(R, True, 'tassel', col=col, deep=deep), np.array([p + [0, y, 0], p + [0, y - .2, 0]])))
    return ids


def fur_trim(path, r, out, n=64, seg=8, spike=1., closed=True, seed=1, lean=.35, paint='fur', **kw):
    """fur that stands out in points. out = direction away from the body: a vector, (len, 3) or a function of the points"""
    P = spline(path, n + (1 if closed else 0), closed)
    if closed:
        P = P[:-1]
        T = nz(np.roll(P, -1, 0) - np.roll(P, 1, 0))
    else:
        T = tangents(P)
    O = out(P) if callable(out) else np.asarray(out, float)
    if O.ndim == 2 and len(O) != len(P):
        O = np.stack([np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(O)), O[:, k]) for k in range(3)], 1)
    O = np.broadcast_to(O, P.shape)
    O = nz(O - (O * T).sum(1, keepdims=True) * T)
    U = nz(np.cross(T, O))
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    rng = np.random.RandomState(seed)
    r = np.asarray(r, float)
    rr = np.full(len(P), float(r)) if r.ndim == 0 else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r)
    i = np.arange(len(P))
    R = []
    for j, q in enumerate(a):
        w = max(np.cos(q) * .92 + .08, 0) ** 1.8
        z = (i + j) % 2
        k = rr * (1 + w * (spike * z * (.25 + 1.45 * rng.rand(len(P)) ** 1.4) - .16 * (1 - z)) + .12 * (rng.rand(len(P)) - .5))
        R.append(P + (O * np.cos(q) + U * np.sin(q)) * k[:, None] + T * (rr * lean * z * w * (2.2 * rng.rand(len(P)) - .5))[:, None])
    R = np.stack(R, 1)
    if closed:
        R = np.concatenate([R, R[:1]], 0)
    m = loft(R, True, paint, **kw)
    m.st[:, [0, 1]] = m.st[:, [1, 0]]
    c = m.v[m.f].mean(1)
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    from scipy.spatial import cKDTree
    _, k = cKDTree(P).query(c)
    if ((c - P[k]) * fn).sum() < 0:
        m.f = m.f[:, ::-1]
    near = cKDTree(P).query(m.v)[1]
    g = m.v - P[near]
    g = g - (g * T[near]).sum(1, keepdims=True) * T[near]
    m.n = nz(g + nz(g) * 1e-6)                                          # the light runs evenly over the roll, the points show in its outline
    return m


def copy_weights(rig, m, src):
    """m moves with the nearest points of src"""
    from scipy.spatial import cKDTree
    _, k = cKDTree(src.v).query(m.v)
    m.W = rig.pad(src.W)[k].copy()
    return m


def fur_ring(path, r, seg=9, n=44, closed=True, bump=.18, seed=1, paint='fur', **kw):
    """plump fur trim along a path"""
    P = spline(path, n + (1 if closed else 0), closed)
    T = tangents(P)
    if closed:
        P = P[:-1]
        T = nz(np.roll(P, -1, 0) - np.roll(P, 1, 0))
    up = np.array([0, 1., 0])
    B = nz(np.cross(T, up))
    N = nz(np.cross(B, T))
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    rng = np.random.RandomState(seed)
    j = 1 + bump * (rng.rand(len(P), seg) - .5) * 2
    rr = np.broadcast_to(np.asarray(r, float), (len(P),))[:, None] * j
    R = P[:, None] + (B[:, None] * np.cos(a)[None, :, None] + N[:, None] * np.sin(a)[None, :, None]) * rr[..., None]
    if closed:
        R = np.concatenate([R, R[:1]], 0)
        m = loft(R, True, paint, **kw)
    else:
        m = loft(R, True, paint, **kw)
    m.st[:, [0, 1]] = m.st[:, [1, 0]]
    c = m.v[m.f].mean(1)
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    from scipy.spatial import cKDTree
    _, i = cKDTree(P).query(c)
    if ((c - P[i]) * fn).sum() < 0:
        m.f = m.f[:, ::-1]
    return m


def spikes(h, specs, th=.36, prof='spike', n=9, nblend=.5, up=None, **kw):
    """locks that leave the skull: (root phi, root th, tip phi, tip th, tip height, half width[, mid height])"""
    H = h.h
    for s in specs:
        p0, t0, p1, t1, hh, w = s[:6]
        mh = s[6] if len(s) > 6 else hh * .50 + .008
        da, db = H.dir(p0, t0)[0], H.dir(p1, t1)[0]
        ang = np.arccos(np.clip(da @ db, -1, 1)) + 1e-6
        t = np.array([0, .3, .62, .85, 1.])
        D = nz((np.sin((1 - t) * ang)[:, None] * da + np.sin(t * ang)[:, None] * db) / np.sin(ang))
        hgt = np.array([.006, mh * .8, mh, lerp(mh, hh, .6), hh])
        h.lock(H.c + D * (H.rad_of(D) + hgt)[:, None], w, th, prof, n, nblend=nblend, up=up, **kw)


def head_band(ch, line, width, off=.012, samples=56, paint='plain', bone='Head', thick=.003, **kw):
    """band around the head through (phi, th) control points"""
    H = ch.head
    ph = np.linspace(-180, 180, samples, endpoint=False)
    L = np.array(line, float)
    L = np.vstack([L, L[0] + [360, 0]])
    th = np.interp(ph, L[:, 0], L[:, 1])
    if callable(off):
        off = off(ph)
    D = H.dir(ph, th)
    P = H.c + D * (H.rad_of(D) + off)[:, None]
    m = ribbon(np.vstack([P, P[:1], P[1:2]]), np.vstack([nz(P - H.c), nz(P[:1] - H.c), nz(P[1:2] - H.c)]), width, thick, paint, cross=3, **kw)
    return ch.add(m, bone=bone)
