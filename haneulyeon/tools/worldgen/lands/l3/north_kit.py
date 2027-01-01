"""Pieces of the third land: log houses under shingles and thick snow, a fortress, beacons, a hermitage on one pillar, ice."""
import numpy as np
from kit import *
import arch as A
import extra as E
from harbour import beam, rope
from ground import noise

LOG, LOG2, DARK, RAW = '#dcae86', '#bd8f6c', '#6d4c38', '#e6c79b'
SNOW_, BLUE = '#f5f8ff', '#d3e1f8'
STONE = '#dfe0e8'
FIVE = ['#f7f4ea', '#d8432f', '#3f9a78', '#f2c23c', '#3b62b8']


# ------------------------------------------------------------------ snow and ice
def snow(K, P, th=.28, seed=0, xf=None, edge=.62, var=.45):
    """a thick soft blanket over a grid of points (R, S, 3), round at its rim"""
    P = np.asarray(P, float)
    R, S, _ = P.shape
    r = np.random.default_rng(abs(int(seed)) + 5)
    i, j = np.meshgrid(np.arange(R), np.arange(S), indexing='ij')
    e = np.minimum(np.minimum(i, R - 1 - i), np.minimum(j, S - 1 - j))
    o = r.random(6) * 6.28
    w = np.sin(P[..., 0] * 1.15 + o[0]) * np.sin(P[..., 2] * 1.3 + o[1]) * .5 + np.sin(P[..., 0] * 2.5 + P[..., 2] * 1.7 + o[2]) * .3 + np.sin(P[..., 0] * .6 - P[..., 2] * 2.9 + o[3]) * .2
    Q = P + np.array([0, 1., 0]) * (th * np.where(e == 0, edge, 1.) * (1 + w * var))[..., None]
    B = np.zeros((R + 2, S + 2, 3))
    B[1:-1, 1:-1] = Q
    o = lambda a, b: a + nz(a - b) * .07 - [0, .03, 0]
    B[0, 1:-1], B[-1, 1:-1] = o(P[0], P[1]), o(P[-1], P[-2])
    B[1:-1, 0], B[1:-1, -1] = o(P[:, 0], P[:, 1]), o(P[:, -1], P[:, -2])
    for a, b, c, d in ((0, 0, 1, 1), (0, -1, 1, -2), (-1, 0, -2, 1), (-1, -1, -2, -2)):
        B[a, b] = (B[a, d] + B[c, b]) / 2
    m = up(sheet(B))
    i, j = np.meshgrid(np.arange(R + 2), np.arange(S + 2), indexing='ij')
    e = np.minimum(np.minimum(i, R + 1 - i), np.minimum(j, S + 1 - j)).ravel()
    c = np.array([hexc('#b9ccf0'), hexc('#dfe9fb'), hexc(SNOW_)])[np.minimum(e, 2)]
    K.add(m, WHITE, c, 120, uv=np.zeros((len(m.v), 2)), xf=xf, coll=False)
    return K


def heap(K, x, z, rx, rz, h, seed=0, y=0., ry=0.):
    """snow swept together"""
    r = np.random.default_rng(abs(int(seed)) + 77)
    n = 11
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    R = []
    for q, t in ((1.08, -.10), (.92, .30), (.58, .78), (.22, .98)):
        w = 1 + (r.random(n) - .5) * .22
        R.append(np.stack([np.cos(a) * rx * q * w, np.full(n, h * t) * (1 + (r.random(n) - .5) * .16), np.sin(a) * rz * q * w], 1))
    v = np.vstack(R + [[(0, h, 0)]])
    f = [t for k in range(3) for i in range(n) for t in ((k * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n), (k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n))] + [(3 * n + i, 4 * n, 3 * n + (i + 1) % n) for i in range(n)]
    c = np.vstack([np.repeat(hexc(q)[None], n, 0) for q in ('#b9ccf0', '#dfe9fb', '#eff4ff', SNOW_)] + [hexc(SNOW_)[None]])
    K.add((v, np.array(f)), WHITE, c, 120, uv=np.zeros((len(v), 2)), xf=T(x, y, z, ry), coll=False)
    return K


def icicles(K, a, b, n=9, seed=0, L=.5, r_=.035):
    """a row of icicles between two points"""
    r = np.random.default_rng(abs(int(seed)) + 31)
    a, b = np.asarray(a, float), np.asarray(b, float)
    for i in range(n):
        p = lerp(a, b, (i + .2 + .6 * r.random()) / n)
        l = L * (.35 + r.random() ** 1.6 * .9)
        q = r_ * (.6 + .6 * l / L)
        c = np.arange(4) / 4 * 2 * np.pi + r.random()
        v = np.vstack([np.stack([np.cos(c) * q, 0 * c, np.sin(c) * q], 1), [(0, -l, 0)]]) + p
        K.add((v, np.array([(j, (j + 1) % 4, 4) for j in range(4)])), WHITE, np.vstack([np.repeat(hexc('#eaf6ff')[None], 4, 0), hexc('#9ed3f4')[None]]), 60, uv=np.zeros((5, 2)), coll=False)


def crystal(K, p, h, w, tilt=0., az=0., seed=0, glass=False, n=6):
    """one blade of clear ice: six sides and a skewed point. uv = metres from the middle of the facet, metres above the foot; tint = number of the facet, its width there"""
    r = np.random.default_rng(abs(int(seed)) + 900)
    a = np.arange(n) / n * 2 * np.pi + r.random()
    q = 1 + (r.random(n) - .5) * .35
    top = np.array([(r.random() - .5) * w * .6, h, (r.random() - .5) * w * .6])
    ring = lambda a_, k, y: np.stack([np.cos(a_) * w * k, y * np.ones(n), np.sin(a_) * w * k], 1)
    if glass:                                               # a block that grew round somebody: wide at the foot, uneven, blunt
        R = [ring(a, 1.16 * q, -.3), ring(a + .10 * r.normal(size=n), 1.02 * q + .05 * r.normal(size=n), h * .42 + .10 * r.normal(size=n)), ring(a + .08 * r.normal(size=n), .80 * q + .04 * r.normal(size=n), h * (.80 + .06 * r.random(n)))]
        top = top * [1.2, 1, 1.2]
    else:
        R = [ring(a, .85 * q, -.3), ring(a, q, h * (.60 + .18 * r.random(n)))]
    v, f, uv, c = [], [], [], []
    for i in range(n):
        k = (i + 1) % n
        no = r.random()
        for lo, hi in zip(R[:-1], R[1:]):
            o = len(v)
            wl, wh = np.linalg.norm(lo[i] - lo[k]), np.linalg.norm(hi[i] - hi[k])
            v += [lo[i], lo[k], hi[k], hi[i]]
            uv += [(-wl / 2, lo[i][1]), (wl / 2, lo[k][1]), (wh / 2, hi[k][1]), (-wh / 2, hi[i][1])]
            c += [(no, wl, 1), (no, wl, 1), (no, wh, 1), (no, wh, 1)]
            f += [(o, o + 2, o + 1), (o, o + 3, o + 2)]
            no = (no + .23) % 1
        o = len(v)
        v += [hi[i], hi[k], top]
        uv += [(-wh / 2, hi[i][1]), (wh / 2, hi[k][1]), (0, h)]
        c += [(no, wh, 1), (no, wh, 1), (no, 0, 1)]
        f += [(o, o + 2, o + 1)]
    K.add((np.array(v), np.array(f)), CRYSTAL, np.array(c, float), 0, xf=T(*p, az, 1., tilt), uv=np.array(uv), glow=glass)


def thorns(seed=0, n=7, h=3.2, r_=1.5):
    """a bunch of ice blades that broke out of the ground"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 400)
    for i in range(n):
        a = i * 2.4 + r.random()
        d = r_ * (i / n) ** .6
        crystal(K, (np.cos(a) * d, -.2, np.sin(a) * d), h * (1 - .62 * i / n) * (.8 + .4 * r.random()), .20 + .30 * h / 3.2 * (1 - .5 * i / n), 8 + 34 * (i / n), 90 - np.degrees(a), seed * 13 + i)
    heap(K, 0, 0, r_ * 1.1, r_ * 1.0, .42, seed)
    return K


def ice_arch(span=9., h=6., w=1.5, seed=0):
    """a bridge of ice over the crack"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 410)
    t = np.linspace(0, 1, 15)
    c = np.stack([(t - .5) * span, h * np.sin(np.pi * t) ** .55 - .4, 0 * t], 1)
    th = w * (1.1 - .55 * np.sin(np.pi * t)) * (1 + (r.random(15) - .5) * .25)
    a = np.linspace(0, 2 * np.pi, 9)[:-1]
    tn = nz(np.gradient(c, axis=0))
    no = np.stack([-tn[:, 1], tn[:, 0], 0 * t], 1)
    P = np.array([p + np.outer(np.cos(a) * th_ * (1 + .2 * np.sin(a * 3 + i)), n) * .8 + np.outer(np.sin(a) * th_ * 1.15, [0, 0, 1]) for i, (p, n, th_) in enumerate(zip(c, no, th))])
    m = loft(P, True)
    A.orient(m)
    u = np.clip((m.v[:, 1]) / h, 0, 1)[:, None]
    K.add(m, ICE, hexc('#58a9dc') * (1 - u) + hexc('#dff5ff') * u, 50, scale=2.6)
    for i in range(3, 12):
        icicles(K, c[i] + no[i] * -th[i] * .7 + [0, 0, -.6], c[i] + no[i] * -th[i] * .7 + [0, 0, .6], 3, seed * 7 + i, 1.5, .09)
    return K


def frozen_fall(W_=15., H=29., seed=0):
    """a waterfall that stopped in mid air: hundreds of organ pipes of ice. Base at the origin, the rock behind it at -z"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 420)
    nx, ny = 46, 15
    x = np.linspace(-1, 1, nx)
    t = np.linspace(0, 1, ny)
    col = np.cumsum(r.random(nx) > .62)                                   # pipes of uneven width
    amp = r.random(col.max() + 1)
    X_, Y_ = np.meshgrid(x, t)
    pipe = np.array([amp[c] for c in col])
    wob = np.sin(np.arange(nx) * 1.9) * .35 + pipe * 1.1
    bulge = 1.0 + 2.6 * (1 - t) ** 2.2 + .9 * np.exp(-((t - .55) / .12) ** 2) + .7 * np.exp(-((t - .82) / .06) ** 2)
    wide = .62 + .30 * (1 - t) ** 1.3 + .06 * np.sin(t * 17)
    z = (bulge[:, None] * (1 - X_ ** 2) ** .6 + wob[None] * (.55 + .5 * (1 - t))[:, None] * (1 - .6 * np.abs(X_)))
    lip = (1 - t[:, None]) * 0 + np.where(t[:, None] > .93, -(t[:, None] - .93) * 26, 0)
    P = np.stack([X_ * W_ / 2 * wide[:, None] * 1.25, np.broadcast_to(t[:, None] * H, X_.shape) + .25 * r.normal(size=X_.shape) * (t[:, None] > .05), z + lip], -1)
    m = sheet(P)
    n = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    if n[:, 2].sum() < 0:
        m.f = m.f[:, ::-1]
    k = np.clip(.25 + .55 * (wob[None] + .4) / 1.4 + .25 * (Y_ - .3) + .1 * r.normal(size=X_.shape), 0, 1).ravel()[:, None]
    uv = np.stack([P[..., 0] / 3.2, P[..., 1] / -7.5], -1).reshape(-1, 2)
    K.add(m, ICE, hexc('#3f93d0') * (1 - k) + hexc('#eefaff') * k, 42, uv=uv)
    for i in range(40):                                                   # icicles in front of the pipes
        u, q = (r.random() - .5) * 1.5, (.60 if i % 2 else .88) + .06 * r.normal()
        zz = np.interp(q, t, bulge) * (1 - min(u * u, .95)) ** .6 + .55 * (.55 + .5 * (1 - q))
        l, w = 1.6 + 2.4 * r.random(), .16 + .14 * r.random()
        c = np.arange(5) / 5 * 2 * np.pi + r.random()
        v = np.vstack([np.stack([np.cos(c) * w * .6, 0 * c + .5, np.sin(c) * w * .6 - .25], 1), np.stack([np.cos(c) * w, 0 * c, np.sin(c) * w], 1), [(0, -l, .05)]]) + (u * W_ / 2 * np.interp(q, t, wide) * 1.25, q * H, zz)
        f = [x for k in range(5) for x in ((k, 5 + k, 5 + (k + 1) % 5), (k, 5 + (k + 1) % 5, (k + 1) % 5), (5 + k, 10, 5 + (k + 1) % 5))]
        K.add((v, np.array(f)[:, ::-1]), ICE, np.vstack([np.repeat(hexc('#7fc0ec')[None], 5, 0), np.repeat(hexc('#e6f6ff')[None], 5, 0), hexc('#a9dbf6')[None]]), 60, scale=2., coll=False)
    for i in range(9):
        heap(K, (i - 4) * W_ * .115, 2.6 + .8 * np.cos(i * 2.1), 1.7, 1.5, 1.1 + .5 * r.random(), i)
    for i in range(7):
        crystal(K, ((i - 3) * W_ * .14, 0, 4.2 + .5 * np.sin(i * 3.)), 1.5 + r.random(), .30, 14, 20 * (i - 3), i + 50)
    return K


# ------------------------------------------------------------------ logs and houses
def log(K, a, b, r_=.17, c=LOG, seg=7, ends=(1, 1), coll=True):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    u = (.13, 1, .07) if abs(b[1] - a[1]) < .9 * L else (1, .1, 0)
    K.add(tube(np.array([a, b]), r_, seg, up=u, cap=False), BARK, c, 60, uv='st', scale=(1., max(1., L / 1.2)), coll=coll)
    d = (b - a) / L
    for e, p, s in zip(ends, (a, b), (-1, 1)):
        if e:
            t = nz(np.cross(d, u))
            w = np.cross(t, d)
            q = np.arange(seg) / seg * 2 * np.pi
            v = np.vstack([p[None] + d * s * .012, p + r_ * (np.cos(q)[:, None] * t + np.sin(q)[:, None] * w)])
            f = np.array([(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)])
            if np.dot(np.cross(v[2] - v[0], v[1] - v[0]), d * s) > 0:
                f = f[:, ::-1]
            K.add((v, f), WHITE, np.vstack([hexc('#c99a66')[None], np.repeat(hexc('#efd3a4')[None], seg, 0)]), 0, uv=np.zeros((seg + 1, 2)), coll=False)


def shingles(K, W, D, y0, H, seed=0, rows=3, zc=0., tint='#b39a84'):
    """split pine boards on a gable roof, ridge along x"""
    r = np.random.default_rng(abs(int(seed)) + 60)
    for s in (-1, 1):
        q = lambda x, t, e=0.: (x, y0 + H * t + e, zc + s * D / 2 * (1 - t))
        m = up(sheet(np.array([[q(-W / 2, 0), q(W / 2, 0)], [q(-W / 2, 1), q(W / 2, 1)]])))
        L = np.hypot(D / 2, H)
        K.add(m, PLANK, '#8d7564', 0, uv=np.array([(0, 0), (0, W), (L, 0), (L, W)]) / 1.1)
        m = np.array([[q(-W / 2, 0, -.10), q(W / 2, 0, -.10)], [q(-W / 2, 1, -.10), q(W / 2, 1, -.10)]])
        K.add(flip(up(sheet(m))), PLANK, '#6d5241', 0, uv=np.array([(0, 0), (0, W), (L, 0), (L, W)]) / 1.1, coll=False)
        V, F, C_, U = [], [], [], []
        for k in range(rows):
            x = -W / 2 - .04
            while x < W / 2:
                w = min(.24 + .20 * r.random(), W / 2 + .06 - x)
                a = k * .155 - .035 + (r.random() - .5) * .030
                b = a + .235
                c = hexc(tint) * (.78 + .42 * r.random()) * [1, 1 - .03 * r.random(), 1 - .05 * r.random()]
                e0, e1 = .085 + .03 * r.random(), .035
                P = [q(x, a, e0), q(x + w - .02, a, e0), q(x + w - .02, b, e1), q(x, b, e1), q(x, a, e0 - .05), q(x + w - .02, a, e0 - .05)]
                n = len(V)
                V += P
                f = [(0, 1, 2), (0, 2, 3), (4, 5, 1), (4, 1, 0)]
                F += [tuple(n + i for i in (g if s > 0 else g[::-1])) for g in f]
                C_ += [c] * 4 + [c * .62] * 2
                o = r.random() * 3
                U += [(o, 0), (o, w / 1.0), (o + .9, w), (o + .9, 0), (o - .05, 0), (o - .05, w)]
                x += w
        K.add((np.array(V), np.array(F)), PLANK, np.array(C_), 0, uv=np.array(U), coll=False)


def wave(r, n, a):
    """a smooth uneven line of n values within +-a"""
    x = np.arange(n) / n
    return a * (np.sin(x * 7 + r.random() * 6.28) * .55 + np.sin(x * 15 + r.random() * 6.28) * .32 + np.sin(x * 27 + r.random() * 6.28) * .2)


def gable_snow(K, W, D, y0, H, seed=0, zc=0., t0=.34, th=.30, n=17):
    r = np.random.default_rng(abs(int(seed)) + 61)
    row = lambda s, t: np.array([(x, y0 + H * t_ + .07, zc + s * D / 2 * (1 - t_)) for x, t_ in zip(np.linspace(-W / 2 + .04, W / 2 - .04, n), t)])
    wav = lambda: np.clip(t0 + wave(r, n, .10), .05, .56)
    P = [row(1, wav()), row(1, np.full(n, .62)), row(1, np.full(n, .86)), row(1, np.full(n, 1.)), row(-1, np.full(n, .86)), row(-1, np.full(n, .62)), row(-1, wav())]
    snow(K, P, th, seed)


def firewood(K, x, y, z, w=2., h=1.1, ry=0., seed=0):
    """split logs stacked along a wall"""
    X_ = T(x, y, z, ry)
    r = np.random.default_rng(abs(int(seed)) + 62)
    K.add(bx(w, h, .42), BARK, '#7d6251', 0, xf=X_)
    V, F, C_ = [], [], []
    for j in range(int(h / .17)):
        for i in range(int(w / .19)):
            c = np.array([-w / 2 + .10 + i * .19 + (j % 2) * .07, .09 + j * .17, .215])
            if c[0] > w / 2 - .05:
                continue
            a = np.arange(5) / 5 * 2 * np.pi + r.random() * 3
            n = len(V)
            q = .088 * (.85 + .25 * r.random(5))
            V += [c + [0, 0, .03]] + [c + [np.cos(b) * k, np.sin(b) * k, .02] for b, k in zip(a, q)]
            F += [(n, n + 1 + k, n + 1 + (k + 1) % 5) for k in range(5)]
            o = hexc(['#e8c795', '#d9b27c', '#f2dbb2', '#c99c68'][int(r.integers(0, 4))])
            C_ += [o * 1.02] + [o * .74] * 5
    K.add((np.array(V), np.array(F)), WHITE, np.array(C_), 0, uv=np.zeros((len(V), 2)), xf=X_, coll=False)
    snow(K, np.array([[(-w / 2, h, -.2), (-w / 6, h, -.2), (w / 6, h, -.2), (w / 2, h, -.2)], [(-w / 2, h, .22), (-w / 6, h, .22), (w / 6, h, .22), (w / 2, h, .22)]]), .16, seed, xf=X_)


def persimmons(K, x, y, z, n=5, L=1.1, seed=0, ry=0.):
    """곶감: peeled persimmons drying on strings under the eaves"""
    r = np.random.default_rng(abs(int(seed)) + 63)
    for i in range(n):
        X_ = T(x, y, z, ry) @ T((i - (n - 1) / 2) * .17, 0, 0)
        K.add(bx(.012, L, .012, 0, -L, 0), WHITE, '#d9c8a0', 0, xf=X_, coll=False)
        for k in range(int(L / .17)):
            K.add(sphere((0, -.12 - k * .17 - .02 * (i % 2), 0), .062, 6, 4, scale=(1, .80, 1)), WHITE, ['#f2782c', '#e8622a', '#f79440'][int(r.integers(0, 3))], 60, xf=X_, coll=False, wind=.06)


def snowshoe(K, xf):
    """설피"""
    a = np.linspace(0, 2 * np.pi, 13)
    P = np.stack([np.cos(a) * .17, np.sin(a) * .30 + .04 * np.cos(2 * a), 0 * a], 1)
    K.add(tube(P, .018, 4, up=(0, 0, 1), cap=False), WHITE, '#b98a5a', 50, xf=xf, coll=False)
    for y in (-.12, 0, .12):
        K.add(bx(.30, .02, .015, 0, y, 0), WHITE, '#d9b98a', 0, xf=xf, coll=False)
    for x in (-.06, .06):
        K.add(bx(.02, .46, .015, x, -.23, .005), WHITE, '#d9b98a', 0, xf=xf, coll=False)


def log_house(w=7.4, d=4.6, seed=0, lit=True, goods=True):
    """너와집: walls of whole logs and clay, a roof of split boards held by stones and poles, snow on top"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 11)
    n, rl = 6, .175
    st = rl * 1.84
    y, h = .30, st * n + .06
    K.add(bx(w + 1.1, y, d + 1.9, 0, 0, .15, .05), STONES, STONE, 0, scale=1.5)
    o = w * (.36 + .06 * (seed % 3))                          # open middle with a porch
    cl = '#dcc3a0'
    for s in (-1, 1):
        a = (w - o) / 2
        K.add(bx(a - .10, h, d - .14, s * (o / 2 + a / 2), y, 0), PLASTER, cl, 0)
    K.add(bx(o + .1, h, d - 1.25, 0, y, -.58), PLASTER, cl, 0)
    for i in range(n):
        q = y + rl + i * st
        t = (LOG, LOG2, '#b18c6c')[int(r.integers(0, 3))]
        e = .26 + .08 * r.random()
        for s in (-1, 1):
            log(K, (s * (o / 2), q, d / 2), (s * (w / 2 + e), q, d / 2), rl, t, 7, (0, 1))
            log(K, (s * w / 2, q + st * .5 * (i < n - 1), -d / 2 - e), (s * w / 2, q + st * .5 * (i < n - 1), d / 2 + e), rl * .97, t, 7)
        log(K, (-w / 2 - e, q, -d / 2), (w / 2 + e, q, -d / 2), rl, t, 7)
    # porch: floor, door, paper window, posts
    zz = d / 2 - 1.18
    K.add(bx(o + .05, .34, 1.35, 0, y, d / 2 - .55, .03), PLANK, '#b48c6a', 20)
    K.add(bx(1.5, .17, .42, 0, y, d / 2 + .34, .03), GRANITE, STONE, 20)
    u = .25 if seed % 2 else -.25
    A.door(K, 1.02, 1.55, u * o, y + .36, zz + .06, glow=lit)
    K.add(bx(1.22, .09, .10, u * o, y + 1.92, zz + .05), PILLAR, DARK, 0, coll=False)
    for s in (-1, 1):
        K.add(bx(.10, 1.62, .10, u * o + s * .58, y + .34, zz + .05), PILLAR, DARK, 0, coll=False)
        log(K, (s * o / 2, y, d / 2 + .02), (s * o / 2, y + h + .05, d / 2 + .02), .115, LOG2, 6, (0, 0))
    A.door(K, .72, .62, -u * o * 1.05, y + 1.00, zz + .06, glow=lit)
    K.add(bx(.86, .07, .09, -u * o * 1.05, y + .93, zz + .05), PILLAR, DARK, 0, coll=False), K.add(bx(.86, .07, .09, -u * o * 1.05, y + 1.63, zz + .05), PILLAR, DARK, 0, coll=False)
    for s in (-1, 1):                                          # small windows in the log walls
        x = s * (o / 2 + (w - o) / 4)
        K.add(bx(.78, .70, .16, x, y + .92, d / 2 + .13), PILLAR, DARK, 0, coll=False)
        A.door(K, .62, .54, x, y + 1.0, d / 2 + .215, glow=lit)
    log(K, (-w / 2 - .5, y + h, d / 2 + .02), (w / 2 + .5, y + h, d / 2 + .02), .13, LOG2, 6), log(K, (-w / 2 - .5, y + h, -d / 2), (w / 2 + .5, y + h, -d / 2), .13, LOG2, 6)
    # roof
    W_, D_, H = w + 1.9, d + 2.3, 1.75 + .05 * (seed % 3)
    yr = y + h - .22
    for s in (-1, 1):                                          # gable: boards with the smoke hole of the magpie
        x = s * (w / 2 - .02)
        v = np.array([(x, yr + .30, -d / 2), (x, yr + .30, d / 2), (x, yr + H - .18, .16), (x, yr + H - .18, -.16)], float)
        K.add((v, np.array([(0, 2, 1), (0, 3, 2)]) if s > 0 else np.array([(0, 1, 2), (0, 2, 3)])), PLANK, '#a5876c', 0, uv=v[:, [1, 2]] / 1.1, coll=False)
        v = np.array([(x + s * .03, yr + H * .60, -.34), (x + s * .03, yr + H * .60, .34), (x + s * .03, yr + H * .86, 0)], float)
        K.add((v, np.array([(0, 2, 1)]) if s > 0 else np.array([(0, 1, 2)])), WHITE, '#2c211d', 0, uv=np.zeros((3, 2)), coll=False)
    shingles(K, W_, D_, yr, H, seed)
    for s in (-1, 1):
        for x in np.linspace(-W_ / 2 + .35, W_ / 2 - .35, 6):
            log(K, (x, yr - .13, s * (D_ / 2 - .06)), (x, yr - .13 + H * .42, s * D_ / 2 * .58), .06, LOG2, 5, (1, 0), coll=False)
        t = .24
        log(K, (-W_ / 2 - .15, yr + H * t + .16, s * D_ / 2 * (1 - t)), (W_ / 2 + .15, yr + H * t + .16, s * D_ / 2 * (1 - t)), .055, '#9b7a60', 5, coll=False)
        for i in range(5):
            x, t_ = (i - 2) * W_ * .19 + r.normal() * .2, .10 + .10 * r.random()
            K.add(A.rock(int(r.integers(0, 24)) + 300, .16 + .05 * r.random(), .7, 9), GRANITE, STONE, 20, xf=T(x, yr + H * t_ + .17, s * D_ / 2 * (1 - t_), r.random() * 360), coll=False)
    gable_snow(K, W_, D_, yr, H, seed, t0=.30 + .05 * (seed % 3), th=.30 + .05 * (seed % 2))
    for s in (-1, 1):
        icicles(K, (-W_ / 2 + .2, yr - .02, s * D_ / 2), (W_ / 2 - .2, yr - .02, s * D_ / 2), 17, seed * 3 + s, .46, .030)
    # hollow log for a chimney
    cx, cz = (w / 2 + .62) * (1 if seed % 2 else -1), -d / 2 + .9
    K.add(lath([(.20, 3.35), (.29, 3.35), (.31, 2.6), (.34, .9), (.44, .1), (.44, 0)], 9), BARK, '#8b6c57', 60, uv='st', scale=(2, 3), xf=T(cx, 0, cz))
    K.add(lath([(0, 3.18), (.20, 3.18)], 9), WHITE, '#2c2420', 0, xf=T(cx, 0, cz), coll=False)
    K.add(tube(np.stack([cx + np.cos(np.linspace(0, 6.283, 10)) * .26, np.full(10, 3.40), cz + np.sin(np.linspace(0, 6.283, 10)) * .26], 1), .07, 5, up=(0, 1, 0), cap=False), WHITE, SNOW_, 90, coll=False)
    if goods:
        side = 1 if seed % 2 == 0 else -1
        firewood(K, side * (w / 2 + .42), y * .4, .2, d * .62, 1.25, 90 * side, seed)
        k = seed % 4
        if k in (0, 2):
            persimmons(K, (o / 2 + (w - o) / 4) * side, y + h - .02, d / 2 + .78, 6, .95, seed)
        if k in (1, 3):
            for i in range(4):
                snowshoe(K, T((o / 2 + .42 + i * .40) * side, y + .58, d / 2 + .22, 0, 1., -8, 8 * (-1) ** i))
        if k in (0, 3):
            A.jar(K, -side * (w * .40), d / 2 + .95, .9, seed), A.jar(K, -side * (w * .40 - .62), d / 2 + 1.05, .66, seed + 1)
        A.lantern(K, u * o * -1.9, y + h - .62, d / 2 + .46, .85, '#e8542f', '#f2c23c')
    heap(K, -w * .36, -d / 2 - .95, 1.5, .8, .55, seed), heap(K, w * .30, -d / 2 - .9, 1.8, .7, .5, seed + 3)
    heap(K, (w / 2 + 1.1) * (-1 if seed % 2 else 1) * .98, d / 2 + .7, .8, .9, .45, seed + 5)
    return K


def hearth_hall(w=11.5, d=7.4, seed=3):
    """the house of the village fire: open to the front, the hearth stands in the middle"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)))
    n, rl = 7, .19
    st = rl * 1.84
    y, h = .36, st * n
    K.add(bx(w + 1.4, y, d + 2.2, 0, 0, .3, .05), STONES, STONE, 0, scale=1.5)
    for i in range(3):
        K.add(bx(4.2, y * (1 - i / 3.), .42, 0, 0, d / 2 + 1.55 + i * .40, .03), GRANITE, STONE, 20)
    K.add(bx(w - .1, h, .10, 0, y, -d / 2), PLASTER, '#d9bf9b', 0)
    for i in range(n):
        q = y + rl + i * st
        t = (LOG, LOG2, '#b18c6c')[int(r.integers(0, 3))]
        log(K, (-w / 2 - .35, q, -d / 2), (w / 2 + .35, q, -d / 2), rl, t, 7)
        for s in (-1, 1):
            log(K, (s * w / 2, q + st * .5 * (i < n - 1), -d / 2 - .35), (s * w / 2, q + st * .5 * (i < n - 1), d / 2 - (0. if i < 3 else 1.6) + .3), rl * .97, t, 7)
    for x in (-w / 2, -w * .21, w * .21, w / 2):
        log(K, (x, y, d / 2), (x, y + h + .15, d / 2), .20, '#a27c5e', 8, (0, 0))
        for s in (-1, 1):                                       # braces
            if abs(x + s * 1.) < w / 2:
                log(K, (x, y + h - .95, d / 2), (x + s * .85, y + h - .02, d / 2), .075, LOG2, 5, (0, 0), coll=False)
    for z in (d / 2, 0, -d / 2):
        log(K, (-w / 2 - .6, y + h + .12, z), (w / 2 + .6, y + h + .12, z), .19, '#9c775b', 7)
    for x in (-w * .21, w * .21):
        log(K, (x, y + h + .28, -d / 2 - .3), (x, y + h + .28, d / 2 + .5), .15, LOG2, 6)
        log(K, (x, y + h + .3, 0), (x, y + h + 2.2, 0), .12, LOG2, 6, (0, 0), coll=False)
    W_, D_, H = w + 2.4, d + 2.9, 2.75
    yr = y + h - .18
    for s in (-1, 1):
        x = s * (w / 2)
        v = np.array([(x, yr + .35, -d / 2), (x, yr + .35, d / 2), (x, yr + H - .2, .2), (x, yr + H - .2, -.2)], float)
        for fl in (0, 1):
            f = np.array([(0, 2, 1), (0, 3, 2)])
            K.add((v, f[:, ::-1] if fl else f), PLANK, '#a5876c', 0, uv=v[:, [1, 2]] / 1.1, coll=False)
    shingles(K, W_, D_, yr, H, seed, 3)
    gable_snow(K, W_, D_, yr, H, seed, t0=.36, th=.40, n=24)
    for s in (-1, 1):
        icicles(K, (-W_ / 2 + .2, yr - .02, s * D_ / 2), (W_ / 2 - .2, yr - .02, s * D_ / 2), 26, seed + s, .6, .038)
        for x in np.linspace(-W_ / 2 + .4, W_ / 2 - .4, 9):
            log(K, (x, yr - .15, s * (D_ / 2 - .06)), (x, yr - .15 + H * .40, s * D_ / 2 * .60), .07, LOG2, 5, (1, 0), coll=False)
    # the hearth: a ring of stones, a cauldron on a chain
    for i in range(13):
        a = i / 13 * 2 * np.pi
        K.add(A.rock(i + 320, .34, .8, 11), GRANITE, '#c9c4cc', 20, xf=T(np.cos(a) * 1.25, y + .10, np.sin(a) * 1.25 + .3, i * 40))
    K.add(cyl(1.2, 1.2, .06, 12, 0, y, .3), WHITE, '#3a2f2c', 0, coll=False)
    for i in range(5):
        a = i * 1.3
        log(K, (np.cos(a) * .85, y + .10, .3 + np.sin(a) * .85), (np.cos(a + 2.9) * .25, y + .42, .3 + np.sin(a + 2.9) * .25), .085, '#6b5040', 6, coll=False)
    for s in (-1, 1):
        log(K, (s * 1.75, y, -.55), (s * 1.55, y + 2.0, -.55), .07, DARK, 6)
    log(K, (-1.8, y + 1.92, -.55), (1.8, y + 1.92, -.55), .06, DARK, 6, coll=False)
    K.add(lath([(0, .06), (.20, .07), (.40, .22), (.46, .44), (.44, .60), (.52, .63), (.52, .67), (.40, .66), (.38, .56)], 13), WHITE, '#39373f', 50, xf=T(.95, y + .72, -.55), coll=False)
    K.add(lath([(0, .58), (.40, .58)], 13), WHITE, '#f3e0b4', 0, xf=T(.95, y + .72, -.55), coll=False)
    K.add(bx(.02, .62, .02, .95, y + 1.3, -.55), WHITE, '#39373f', 0, coll=False)
    for x, z, ry in ((-3.4, .6, 90), (3.6, .8, 90), (0, 2.9, 0)):    # benches with furs
        X_ = T(x, y, z, ry)
        log(K, (X_ @ [-1.1, .38, 0, 1])[:3], (X_ @ [1.1, .38, 0, 1])[:3], .20, LOG, 8)
        for s in (-1, 1):
            log(K, (X_ @ [s * .7, 0, -.2, 1])[:3], (X_ @ [s * .7, 0, .22, 1])[:3], .14, LOG2, 6)
        K.add(bx(1.1, .06, .62, 0, .55, 0, .02), WHITE, '#a89a8e', 30, xf=X_, coll=False)
    for k in range(2):                                          # shelf on the back wall
        K.add(bx(3.4, .07, .36, -2.9, y + 1.0 + k * .62, -d / 2 + .38), PLANK, '#a8805e', 0, coll=False)
        for i in range(6):
            A.pot(K, -4.3 + i * .55, y + 1.07 + k * .62, -d / 2 + .40, .9, i % 3, ['#e9e4da', '#8a5636', '#a9c9b8', '#d9c9a8'][i % 4])
    for i in range(3):
        A.jar(K, 2.3 + i * .85, -d / 2 + .75, 1.05 - .12 * i, i, y)
    persimmons(K, -w * .36, y + h - .1, d / 2 + .25, 8, 1.2, 1), persimmons(K, w * .36, y + h - .1, d / 2 + .25, 8, 1.2, 2)
    for x in (-w * .21, w * .21):
        A.lantern(K, x, y + h - .7, d / 2 + .45, 1.05, '#e8542f', '#f2c23c')
    firewood(K, -w / 2 - .46, .1, -.4, 4.2, 1.6, -90, 5)
    heap(K, w / 2 + 1.0, -1.5, 1.0, 2.2, .8, 1), heap(K, -2, -d / 2 - 1.1, 3.2, .9, .8, 2)
    return K


def stilt_store(seed=0):
    """부경: a store on legs, so that neither mice nor snow come in"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 12)
    w, d, y = 3.2, 2.6, 1.55
    for x in (-w / 2 + .1, 0, w / 2 - .1):
        for z in (-d / 2 + .1, d / 2 - .1):
            log(K, (x, -.1, z), (x, y, z), .12, LOG2, 6, (0, 0))
            K.add(cyl(.30, .26, .09, 8, x, y - .18, z), GRANITE, STONE, 20, coll=False)        # mouse guard
    K.add(bx(w + .4, .12, d + .9, 0, y, .15), PLANK, '#a8805e', 0)
    K.add(bx(w - .06, 1.5, d - .06, 0, y + .12, 0), PLASTER, '#cdb291', 0)
    for i in range(5):
        q = y + .27 + i * .30
        for s in (-1, 1):
            log(K, (-w / 2 - .25, q, s * d / 2), (w / 2 + .25, q, s * d / 2), .155, (LOG, LOG2)[i % 2], 6), log(K, (s * w / 2, q + .15, -d / 2 - .25), (s * w / 2, q + .15, d / 2 + .25), .15, (LOG, LOG2)[(i + 1) % 2], 6)
    K.add(bx(.95, 1.15, .10, 0, y + .22, d / 2 + .16), PLANK, '#8a6246', 0, coll=False), K.add(bx(.06, .30, .06, .28, y + .68, d / 2 + .24), WHITE, '#3a3a44', 0, coll=False)
    shingles(K, w + 1.5, d + 1.9, y + 1.62, 1.35, seed + 7, 3)
    gable_snow(K, w + 1.5, d + 1.9, y + 1.62, 1.35, seed + 7, t0=.28, th=.34, n=12)
    icicles(K, (-w / 2 - .6, y + 1.60, d / 2 + .95), (w / 2 + .6, y + 1.60, d / 2 + .95), 12, seed, .5)
    for s in (-.28, .28):                                       # ladder
        log(K, (-.2 + s, -.05, d / 2 + 1.35), (-.2 + s, y + .10, d / 2 + .55), .05, LOG, 5, coll=False)
    for i in range(5):
        t = (i + .6) / 5
        log(K, (-.52, t * y, d / 2 + 1.35 - .8 * t), (.12, t * y, d / 2 + 1.35 - .8 * t), .035, LOG2, 5, coll=False)
    for i in range(5):                                          # maize and garlic under the floor
        for k in range(3):
            K.add(sphere((-w / 2 + .5 + i * .5, y - .25 - k * .16, d / 2 + .40), .055, 5, 4, scale=(.8, 1.6, .8)), WHITE, ['#f0b93a', '#e8a42c', '#f4efe0'][(i + k) % 3], 60, coll=False)
    return K


def bark_hut(seed=0):
    """the shelter of the ginseng diggers: poles, bark and boughs"""
    K = Kit()
    for s in (-1, 1):
        for i in range(6):
            z = -1.6 + i * .64
            log(K, (s * 1.65, -.1, z), (-s * .12, 2.55 + .1 * (i % 2), z), .06, LOG2, 5, coll=False)
        P = np.array([[(s * 1.62, .02, -1.9), (s * 1.62, .02, 1.9)], [(s * .82, 1.28, -1.95), (s * .82, 1.28, 1.95)], [(s * .02, 2.5, -2.0), (s * .02, 2.5, 2.0)]])
        m = up(sheet(P))
        K.add(m, BARK, '#8a6b55', 30, uv=np.array([(a, b) for b in (0, 1.4, 2.8) for a in (0, 3)]))
        K.add(flip(up(sheet(P - [s * .05, .04, 0]))), BARK, '#5c4538', 30, coll=False)
    v = np.array([(-1.6, 0, -1.85), (1.6, 0, -1.85), (0, 2.45, -1.85)])
    K.add((v, np.array([(0, 2, 1)])), BARK, '#6b5242', 0), K.add((v, np.array([(0, 1, 2)])), BARK, '#4c3a30', 0, coll=False)
    r = np.random.default_rng(abs(int(seed)))
    row = lambda s, t, n=11: np.array([(s * 1.62 * (1 - t_), .05 + 2.5 * t_, zz) for zz, t_ in zip(np.linspace(-2.05, 2.05, n), np.broadcast_to(t, (n,)))])
    snow(K, [row(1, .38 + wave(r, 11, .12)), row(1, .68), row(1, .99), row(-1, .68), row(-1, .38 + wave(r, 11, .12))], .20, seed)
    heap(K, 1.9, 0, .7, 1.9, .55, 1), heap(K, -1.9, .2, .7, 1.8, .5, 2)
    K.merge(E.campfire(), T(0, 0, 3.6))
    for s in (-1, 1):
        log(K, (s * .7 - .5, .16, 5.0 - .3 * s), (s * .7 + .5, .16, 5.0 + .3 * s), .16, LOG, 7)
    return K


def pollack_rack(L=9., seed=0):
    """황태덕장: hundreds of pollack that freeze by night and thaw by day"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 13)
    n = int(L / 3) + 1
    xs = np.linspace(-L / 2, L / 2, n)
    for x in xs:
        for z in (-1.1, 1.1):
            log(K, (x, -.1, z), (x, 3.25, z), .085, LOG2, 6, (0, 1))
        for y in (1.95, 3.10):
            log(K, (x, y, -1.35), (x, y, 1.35), .06, LOG, 5, coll=False)
        log(K, (x, .1, -1.1), (x, 1.9, 1.1), .045, LOG2, 5, (0, 0), coll=False)
    V, F, C_, W_ = [], [], [], []
    for y in (1.95, 3.10):
        for z in (-1.0, -.35, .35, 1.0):
            log(K, (-L / 2 - .2, y + .09, z), (L / 2 + .2, y + .09, z), .035, '#b08c6c', 4, coll=False)
            for x in np.arange(-L / 2 + .15, L / 2 - .1, .30):
                x = x + r.normal() * .03
                l, a = .62 * (.85 + .3 * r.random()), r.normal() * .35
                c, s = np.cos(a) * .085, np.sin(a) * .085
                b = len(V)
                V += [(x, y + .02, z), (x - c, y - l * .30, z - s), (x + c, y - l * .30, z + s), (x, y - l, z), (x - s * .45, y - l * .32, z + c * .45), (x + s * .45, y - l * .32, z - c * .45)]
                F += [(b, b + 1, b + 4), (b, b + 4, b + 2), (b + 3, b + 4, b + 1), (b + 3, b + 2, b + 4), (b, b + 5, b + 1), (b, b + 2, b + 5), (b + 3, b + 1, b + 5), (b + 3, b + 5, b + 2)]
                o = hexc(['#d9b982', '#c9a56c', '#e6cb98', '#b9935c'][int(r.integers(0, 4))])
                C_ += [o * .8, o * .92, o * .92, o * .68, o * 1.1, o * .75]
                W_ += [0, .10, .10, .22, .10, .10]
    K.add((np.array(V), np.array(F)), WHITE, np.array(C_), 30, uv=np.zeros((len(V), 2)), wind=np.array(W_), coll=False)
    for z in (-1.0, -.35, .35, 1.0):
        snow(K, np.array([[(x, 3.22, z - .05) for x in np.linspace(-L / 2, L / 2, 8)], [(x, 3.22, z + .05) for x in np.linspace(-L / 2, L / 2, 8)]]), .10, seed + int(z * 3), var=1.2)
    return K


def sledge(seed=0, load=True):
    """발구: a sledge for wood"""
    K = Kit()
    for s in (-1, 1):
        K.add(tube(spline([(s * .55, .06, -1.5), (s * .55, .06, .9), (s * .53, .22, 1.5), (s * .50, .62, 1.95)], 9), .065, 6, up=(1, 0, 0)), PILLAR, '#b98a62', 50, coll=False)
        for z in (-1.1, -.2, .7):
            beam(K, (s * .55, .08, z), (s * .55, .42, z), .045, 5, coll=False)
    for z in (-1.1, -.2, .7):
        beam(K, (-.72, .42, z), (.72, .42, z), .05, 5, coll=False)
    K.add(bx(1.25, .06, 2.3, 0, .45, -.2), PLANK, '#b9906c', 0)
    if load:
        for i, (x, yy) in enumerate(((-.36, .66), (0, .66), (.36, .66), (-.18, .96), (.18, .96))):
            log(K, (x, yy, -1.45 + .1 * (i % 3)), (x, yy, 1.05 - .08 * (i % 2)), .165, (LOG, LOG2)[i % 2], 7, coll=i < 1)
        for z in (-.8, .5):
            K.add(tube(spline([(-.58, .48, z), (-.40, .98, z), (0, 1.17, z), (.40, .98, z), (.58, .48, z)], 9), .02, 4, up=(0, 0, 1)), WHITE, '#d9c090', 50, coll=False)
    return K


def snowman(seed=0, hat=True):
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 14)
    for y, q in ((.48, .58), (1.18, .40)):
        v, f = np.array(sphere((0, 0, 0), 1., 12, 8).v), sphere((0, 0, 0), 1., 12, 8).f
        K.add((v * q * (1 + .03 * r.normal(size=(len(v), 1))) + [0, y, 0], f), WHITE, SNOW_, 120, uv=np.zeros((len(v), 2)), coll=y < 1)
    for s in (-1, 1):
        K.add(sphere((s * .13, 1.27, .355), .038, 6, 4), WHITE, '#2c2a33', 60, coll=False)
        K.add(sphere((s * .24, 1.14, .315), .050, 6, 4, scale=(1, .6, .5)), WHITE, '#f2a0a8', 60, coll=False)
        log(K, (s * .42, .78, 0), (s * .98, 1.05 + .15 * (s > 0), .12), .025, LOG2, 4, coll=False)
    K.add(cyl(.045, .008, .30, 5), WHITE, '#f08a3a', 50, xf=T(0, 1.18, .36, 0, 1, 84), coll=False)
    K.add(tube(spline([(-.10, 1.08, .375), (0, 1.045, .39), (.10, 1.08, .375)], 5), .012, 4, up=(0, 1, 0)), WHITE, '#6b3a3a', 0, coll=False)
    c = ['#d8432f', '#3f8fb8', '#3f9a78'][seed % 3]
    a = np.linspace(0, 2 * np.pi, 11)
    K.add(tube(np.stack([np.cos(a) * .31, np.full(11, .90), np.sin(a) * .31], 1), .075, 6, up=(0, 1, 0), cap=False), CLOTH, c, 60, coll=False)
    K.add(bx(.15, .48, .05, .14, .42, .36), CLOTH, c, 0, xf=T(0, 0, .05, 12), coll=False)
    if hat:
        K.add(lath([(0, .36), (.17, .35), (.19, .03), (.52, .02), (.53, 0), (0, 0)], 14), WHITE, '#2b2a31', 40, xf=T(.02, 1.50, 0, 0, 1, -8, 6), coll=False)
    return K


def shrine_cairn(h=2.6, seed=0):
    """서낭당: stones laid by everyone who passed, a rope with cloths around them"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 15)
    n = int(h / .30)
    for i in range(n):
        R = lerp(1.50, .30, (i / max(n - 1, 1)) ** .8)
        m = max(int(R * 2 * np.pi / .50), 3)
        for j in range(m):
            a = (j + (i % 2) * .5 + r.normal() * .1) / m * 2 * np.pi
            s = .31 * (.8 + .4 * r.random())
            K.add(A.rock(int(r.integers(0, 24)) + 700, s, .9, 12), GRANITE, hexc('#d9dbe4') * (.80 + .3 * r.random()), 30, xf=T(np.cos(a) * (R - .14), i * .30 + .06, np.sin(a) * (R - .14), np.degrees(-a) + r.normal() * 15, (.85, 1., 1.15)), coll=False)
    K.add(cyl(1.18, .12, h, 8), GRANITE, '#8f93a4', 20)
    K.add(A.rock(711, .30, 1.3, 14), GRANITE, '#e3e5ee', 25, xf=T(0, h - .22, 0), coll=False)
    a = np.linspace(0, 2 * np.pi, 19)
    for y, R in ((h * .40, 1.16),):
        K.add(tube(np.stack([np.cos(a) * R, y + .05 * np.sin(a * 4), np.sin(a) * R], 1), .05, 5, up=(0, 1, 0), cap=False), THATCH, '#ffffff', 60, coll=False)
        for i in range(13):
            b = i / 13 * 2 * np.pi
            for fl in (0, 1):
                v, f = quad((-.085, -.66, 0), (.085, -.66, 0), (.085, 0, 0), (-.085, 0, 0))
                K.add((v, f[:, ::-1] if fl else f), CLOTH, FIVE[i % 5], 0, xf=T(np.cos(b) * (R + .06), y, np.sin(b) * (R + .06), 90 - np.degrees(b)), wind=np.array([1, 1, 0, 0.]) * .8, coll=False)
    return K


def brush_bridge(L=12., w=2.6, seed=0):
    """섶다리 along x: forked trunks, brushwood and earth, snow at both edges"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 16)
    x = np.linspace(-L / 2, L / 2, 9)
    yy = .70 * np.cos(x / L * np.pi) + .12
    for s in (-1, 1):
        P = np.stack([x, yy - .16, np.full(9, s * (w / 2 - .25))], 1)
        K.add(tube(P, .13, 7, up=(0, 1, 0)), BARK, LOG2, 60, uv='st', scale=(1, 9), coll=False)
    a = np.array([np.stack([x, yy + (.05 if abs(z) < .5 else 0), np.full(9, z * w / 2)], 1) for z in (-1, -.4, .4, 1)])
    m = up(sheet(a))
    K.add(m, MOSS, '#a8937c', 40, scale=2.)
    K.add(flip(up(sheet(a - [0, .16, 0]))), BARK, '#6d5344', 40, coll=False)
    for s in (-1, 1):
        for i in range(46):                                      # ends of the brushwood stick out
            q = (i + r.random()) / 46
            p = np.array([np.interp(q, np.linspace(0, 1, 9), x), np.interp(q, np.linspace(0, 1, 9), yy) - .08, s * w / 2])
            K.add(tube(np.array([p - [0, 0, s * .3], p + [r.normal() * .10, -.04 + r.normal() * .05, s * (.10 + .22 * r.random())]]), .022, 3, up=(0, 1, 0)), WHITE, ['#8a6a50', '#6f8a52', '#a07f60'][i % 3], 0, coll=False)
        g = np.array([np.stack([x, yy + .03, np.full(9, s * (w / 2 - o))], 1) for o in (.06, .26, .46)])
        snow(K, g, .16, seed + s)
    for q in (-.30, 0., .30):
        xx = q * L
        y = float(np.interp(xx, x, yy))
        for s in (-1, 1):
            log(K, (xx, -2.2, s * (w / 2 + .1)), (xx, y - .25, s * (w / 2 - .30)), .11, LOG2, 6, (0, 0))
        log(K, (xx, y - .30, -w / 2 - .25), (xx, y - .30, w / 2 + .25), .10, LOG2, 6, coll=False)
    return K


def ice_lantern(seed=0, q=1.):
    """a hollow block of ice with a candle in it, children make them in buckets"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 23)
    X_ = T(0, .05, 0, seed * 37, q)
    K.add(lath([(.20, .56), (.265, .58), (.285, .52), (.297, .30)], 12), ICE, '#eef9ff', 60, uv='st', scale=(1.2, .7), xf=X_, coll=False)
    m = lath([(.297, .30), (.30, .20), (.292, .10), (.285, .02), (.24, -.04)], 12)                # the light of the candle stands in the lower half
    K.add(m, WHITE, np.stack([np.interp(m.v[:, 1], (-.04, .02, .12, .20, .30), c) for c in zip(*(hexc(q_) for q_ in ('#ffc98a', '#ffd79a', '#fff0c8', '#ffe6bc', '#b9dcf2')))], 1), 60, glow=True, xf=X_, coll=False)
    K.add(flip(lath([(.0, .10), (.17, .14), (.20, .56)], 12)), WHITE, '#ffdf9c', 60, glow=True, xf=X_, coll=False)
    K.add(lath([(0, .47), (.03, .38), (.052, .30), (.03, .24), (0, .22)], 7), WHITE, '#fff0b0', 60, glow=True, xf=X_, coll=False)
    heap(K, .02, .02, .50 * q, .46 * q, .15 * q, seed)
    for i in range(3 + seed % 3):                                # snowballs left over
        a = i * 1.1 + seed
        v = sphere((np.cos(a) * .46 * q, .09 * q, np.sin(a) * .44 * q), .085 * q * (.8 + .4 * r.random()), 7, 5)
        K.add(v, WHITE, SNOW_, 120, uv=np.zeros((len(v.v), 2)), coll=False)
    return K


def log_fence(W, P, seed=0, h=.95):
    """split rails on posts along points (x, z) in world space, snow on the top rail"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 24)
    P = np.asarray(P, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(int(round(L[-1] / 2.3)), 1)
    t = np.linspace(0, L[-1], n + 1)
    Q = np.array([(x, W.y(x, z), z) for x, z in zip(np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1]))])
    for i, p in enumerate(Q):
        hh = h * (1.10 + .12 * r.random())
        log(K, p - [0, .3, 0], p + [r.normal() * .03, hh, r.normal() * .03], .075, LOG2, 6, (0, 1))
        heap(K, p[0], p[2], .15, .15, .13, seed + i, p[1] + hh - .015)
    for i in range(n):
        a, b = Q[i], Q[i + 1]
        d = nz(b - a)
        for k, y in enumerate((.34, .78)):
            e = [0, r.normal() * .03, 0]
            log(K, a - d * .18 + [0, h * y, 0] + e, b + d * .18 + [0, h * y, 0], .052, LOG, 5, coll=k == 1)
        s_ = np.linspace(.04, .96, 7)
        w = np.array([d[2], 0, -d[0]])
        g = np.array([[a + (b - a) * q + [0, h * .78 + .045, 0] + w * o for q in s_] for o in (-.045, .045)])
        if r.random() < .8:
            snow(K, g, .085, seed * 9 + i, var=.8)
    return K


def ice_hole(seed=0, tent=False):
    """a hole in the ice of the lake, dark water, a stool, a basket with smelts"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 25)
    a = np.linspace(0, 2 * np.pi, 15)[:-1]
    K.add((np.vstack([[(0, .012, 0)], np.stack([np.cos(a) * .44, 0 * a + .012, np.sin(a) * .44], 1)]), np.array([(0, 1 + (i + 1) % 14, 1 + i) for i in range(14)])), WHITE, '#143a5c', 0, uv=np.zeros((15, 2)), coll=False)
    for i in range(15):
        b = i / 15 * 2 * np.pi
        K.add(A.rock(i + 380, .13 + .05 * r.random(), .8, 9), WHITE, ['#e6f4ff', '#bfe0f6', SNOW_][i % 3], 20, xf=T(np.cos(b) * .56, .03, np.sin(b) * .56, i * 47), coll=False)
    X_ = T(0, 0, 1.25)
    K.add(cyl(.20, .18, .36, 9), BARK, LOG, 50, uv='st', scale=(2, .6), xf=X_, coll=False), K.add(lath([(0, .36), (.18, .36)], 9), WHITE, '#efd3a4', 0, xf=X_, coll=False), K.add(bx(.34, .05, .30, 0, .36, 0, .02), WHITE, '#a89a8e', 30, xf=X_, coll=False)
    K.add(tube(np.array([(.50, .05, .85), (.28, .55, .30), (.06, .92, -.02)]), [.020, .014, .007], 5, up=(1, 0, 0)), WHITE, '#a87c50', 50, coll=False)
    K.add(tube(np.array([(.06, .92, -.02), (.02, .03, 0)]), .004, 3, up=(1, 0, 0)), WHITE, '#f2f4f8', 0, coll=False)
    X_ = T(-.72, 0, .95, 30)
    K.add(lath([(.0, .03), (.17, .05), (.22, .28), (.24, .28), (.19, 0), (0, 0)], 11), WEAVE, '#d9b27c', 40, uv='st', scale=(4, 1), xf=X_, coll=False)
    for i in range(7):
        b = i * 2.4
        K.add(sphere((np.cos(b) * .09, .25 + .02 * (i % 3), np.sin(b) * .09), .085, 6, 4, scale=(.36, .30, 1.2)), WHITE, ['#dbe7f2', '#b9cfe2', '#f2f6fb'][i % 3], 60, xf=X_ @ T(0, 0, 0, i * 53), coll=False)
    if tent:
        K.merge(E.tent(seed), T(1.2, 0, 2.9, 205, .82))
    return K


def old_boat(seed=0, L=4.6):
    """a flat wooden boat that froze in where it lay"""
    K = Kit()
    t = np.linspace(-1, 1, 9)
    w = .78 * (1 - .42 * np.abs(t) ** 2.4)
    y = .10 + .34 * np.abs(t) ** 2.6
    prof = np.array([(-1, 1.), (-.82, .25), (-.55, 0), (.55, 0), (.82, .25), (1, 1.)])
    P = np.array([[(x * ww, yy + h * .52, tt * L / 2 * (1 + .03 * h)) for x, h in prof] for tt, ww, yy in zip(t, w, y)])
    for o, c, fl in ((0., '#a07a58', 0), (.05, '#7d5c44', 1)):
        Q = P.copy()
        Q[..., 0] *= 1 - o * 1.1
        Q[..., 1] += o
        m = sheet(Q)
        n = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
        if (n[:, 1].mean() > 0) != bool(fl):
            m.f = m.f[:, ::-1]
        K.add(m, PLANK, c, 30, uv=np.stack([Q[..., 2] / 1.1, np.broadcast_to(np.linspace(0, 1.6, 6), Q.shape[:2])], -1).reshape(-1, 2), coll=fl == 0)
        for e in (0, -1):                                          # boards that close both ends
            f = np.array([(0, i, i + 1) for i in range(1, 5)])
            n = np.cross(Q[e][f[:, 1]] - Q[e][f[:, 0]], Q[e][f[:, 2]] - Q[e][f[:, 0]])[:, 2].sum()
            if (n > 0) != ((e == -1) != bool(fl)):
                f = f[:, ::-1]
            K.add((Q[e], f), PLANK, c, 0, uv=Q[e][:, [0, 1]] / 1.1, coll=False)
    for s in (-1, 1):
        K.add(tube(P[:, 0 if s < 0 else 5], .035, 5, up=(0, 1, 0)), PILLAR, '#8a6244', 40, coll=False)
    for z in (-.9, .5):
        K.add(bx(1.38, .05, .26, 0, .44, z), PLANK, '#a8805e', 0, coll=False)
    K.add(bx(.06, .06, 2.9, .30, .52, -.1), PILLAR, '#b98a62', 0, xf=T(0, 0, 0, 7), coll=False)
    snow(K, np.array([[(x * .46 * (1 - .42 * abs(z / L * 2) ** 2.4), .17 + .06 * abs(x) + .34 * abs(z / L * 2) ** 2.6, z) for x in np.linspace(-1, 1, 5)] for z in np.linspace(-1.5, 1.6, 9)]), .11, seed)
    return K


def sleeper(seed=0, h=2.12):
    """someone who followed the voice: asleep in a block of clear ice (the game puts somebody inside), blades grown round its foot"""
    K = Kit()
    crystal(K, (0, 0, 0), h, .69, 2, seed * 77, seed * 11 + 2, True, 7)
    for i, (a, d, hh, w, t) in enumerate(((95, .92, .50, .22, 16), (150, .98, .80, .26, 12), (205, 1.0, .64, .24, 14), (262, .90, .42, .20, 18), (318, .96, .24, .15, 22), (40, .95, .28, .16, 20))):
        x, z = np.sin(np.radians(a)) * d * .84, np.cos(np.radians(a)) * d * .84
        crystal(K, (x, -.1, z), h * hh, w, t, 90 - np.degrees(np.arctan2(z, x)), seed * 11 + i + 3)
    heap(K, 0, 0, 1.0, .92, .14, seed)
    return K


# ------------------------------------------------------------------ fortress
def roof_snow(K, W, D, y0, H, kind='hip', lift=.42, th=.26, seed=0, t0=.10, xf=None):
    """blanket on a tiled roof made by arch.roof with the same numbers"""
    w, d = W / 2, D / 2
    tg = dict(gable=0., mix=.46, hip=1.)[kind]
    Rx = dict(gable=w, mix=w - d * tg * .92, hip=max(w - d, w * .28))[kind]
    hgt = lambda t: H * (.50 * t + .50 * t * t)
    halfw = lambda t: Rx if kind == 'gable' else np.where(t < tg, lerp(w, Rx, np.minimum(t / max(tg, .01), 1)), Rx)
    lf = lambda c, t: lift * np.abs(c) ** 3.2 * (1 - np.minimum(t * 1.4, 1)) ** 2
    r = np.random.default_rng(abs(int(seed)) + 17)
    g = np.linspace(-.97, .97, 17)

    def front(t, s):
        t = np.broadcast_to(t, g.shape)
        return np.stack([g * halfw(t), y0 + hgt(t) + lf(g, t) + .09, s * d * (1 - t)], -1)
    wav = lambda: np.clip(t0 + wave(r, 17, .07), .03, .30)
    snow(K, [front(wav(), 1), front(.34, 1), front(.66, 1), front(1., 1), front(.66, -1), front(.34, -1), front(wav(), -1)], th, seed, xf=xf)
    if kind != 'gable':
        g2 = np.linspace(-.95, .95, 11)
        for s in (-1, 1):
            def side(t):
                t = np.broadcast_to(t, g2.shape)
                e = d * (1 - t)
                return np.stack([s * halfw(t), y0 + hgt(t) + lf(g2, t) + .09, g2 * e], -1)
            snow(K, [side(np.clip(t0 + wave(r, 11, .06), .03, .3)), side(tg * .55), side(tg * .96)], th, seed + 3 + s, xf=xf)


def stone_block(K, v, f, tint=STONE, scale=1.7, coll=True, xf=None):
    K.add((v, f), STONES, tint, 0, scale=scale, coll=coll, xf=xf)


def rampart(W, P, h=3.4, th=2.3, seed=0, out=1, merlon=True, sink=1.2, step=2.9):
    """a fortress wall along points (x, z) in world space. out = +1: the enemy is on the left of the line"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 18)
    P = np.asarray(P, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(int(round(L[-1] / step)), 1)
    t = np.linspace(0, L[-1], n + 1)
    Q = np.stack([np.interp(t, L, P[:, i]) for i in (0, 1)], 1)
    d = nz(np.gradient(Q, axis=0))
    s = np.stack([d[:, 1], -d[:, 0]], 1) * out                      # towards the enemy
    g = np.array([max(W.y(*(q + e * o)) for o in (-th / 2, 0, th / 2)) for q, e in zip(Q, s)])
    lo = np.array([min(W.y(*(q + e * o)) for o in (-th / 2 - .3, 0, th / 2 + .3)) for q, e in zip(Q, s)])
    top = np.array([g[max(i - 1, 0):i + 2].mean() for i in range(n + 1)]) + h
    top = np.maximum(top, g + 1.2)
    a = Q + s * (th / 2 + .22)
    b, c, e = Q + s * th / 2 * .92, Q - s * th / 2 * .92, Q - s * (th / 2 + .12)
    V = np.stack([np.stack([p[:, 0], y, p[:, 1]], 1) for p, y in ((a, lo - sink), (b, top), (c, top), (e, lo - sink))], 1)
    f = []
    for i in range(n):
        for k in range(3):
            p, q = i * 4 + k, (i + 1) * 4 + k
            f += [(p, q, q + 1), (p, q + 1, p + 1)]
    f = np.array(f)
    v = V.reshape(-1, 3)
    cen = np.repeat((V[:-1].mean(1) + V[1:].mean(1)) / 2 - [0, 1., 0], 6, 0)
    bad = (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * (v[f].mean(1) - cen)).sum(1) < 0
    f[bad] = f[bad][:, ::-1]
    stone_block(K, v, f)
    for i in range(n):
        m, y = (Q[i] + Q[i + 1]) / 2, (top[i] + top[i + 1]) / 2
        ry = float(np.degrees(np.arctan2(s[i][0] + s[i + 1][0], s[i][1] + s[i + 1][1])))
        l = np.linalg.norm(Q[i + 1] - Q[i])
        rx = float(np.degrees(np.arctan2(top[i + 1] - top[i], l)))
        X_ = T(m[0], y, m[1], ry)
        sg = np.sign((X_[:3, 0] @ np.array([d[i][0], 0, d[i][1]])) or 1)
        X_ = X_ @ T(0, 0, 0, 0, 1, 0, rx * sg)
        K.add(bx(l + .06, .14, .22, 0, -.06, th / 2 - .02), GRANITE, STONE, 0, xf=X_, coll=False)           # string course
        if merlon:
            w = l * .76
            K.add(bx(w, 1.12, .46, 0, 0, th / 2 - .28), STONES, hexc(STONE) * (.95 + .1 * r.random()), 0, xf=X_, scale=1.5)
            v_ = np.array([(-w / 2 - .06, 1.12, th / 2 - .58), (w / 2 + .06, 1.12, th / 2 - .58), (w / 2 + .06, 1.12, th / 2 + .02), (-w / 2 - .06, 1.12, th / 2 + .02), (-w / 2 - .06, 1.36, th / 2 - .28), (w / 2 + .06, 1.36, th / 2 - .28)])
            K.add((v_, np.array([(3, 2, 5), (3, 5, 4), (1, 0, 4), (1, 4, 5), (0, 3, 4), (2, 1, 5)])), TILE, '#d9dde6', 0, xf=X_, coll=False)
            snow(K, np.array([[(x, 1.24 + .12 * (k == 1), th / 2 - .28 + z) for x in np.linspace(-w / 2, w / 2, 4)] for k, z in enumerate((-.24, 0, .24))]), .15, seed * 31 + i, xf=X_)
            K.add(bx(.16, .30, .03, 0, .42, th / 2 - .04), WHITE, '#2c2f3c', 0, xf=X_, coll=False), K.add(bx(.16, .30, .03, 0, .42, th / 2 - .525), WHITE, '#2c2f3c', 0, xf=X_, coll=False)
        if r.random() < .7:
            heap(K, 0, -th / 2 + .55, l * .42, .5, .22, seed + i, 0)
            K.p[-1]['v'] = K.p[-1]['v'] @ X_[:3, :3].T + X_[:3, 3]
            K.p[-1]['n'] = K.p[-1]['n'] @ X_[:3, :3].T
    return K


def fort_gate(w=10., d=5.4, h=4.6, aw=3.3, ah=3.5):
    """a gate through the wall with a tower on top; the front looks to +z"""
    K = Kit()
    n = 11
    t = np.linspace(0, np.pi, n)
    arc = np.stack([np.cos(t) * aw / 2, ah - aw / 2 + np.sin(t) * aw / 2], 1)
    arc = np.vstack([[(aw / 2, 0)], arc, [(-aw / 2, 0)]])
    out = np.stack([np.interp(np.linspace(0, 1, len(arc)), (0, .22, .78, 1), (w / 2, w / 2, -w / 2, -w / 2)), np.interp(np.linspace(0, 1, len(arc)), (0, .22, .78, 1), (0, h, h, 0))], 1)
    for s in (-1, 1):
        zf = lambda y: s * (d / 2 + .30 * (1 - y / h))
        sk = lambda y: y - .6 * (y == 0)
        a = np.array([(x, sk(y), zf(sk(y))) for x, y in arc])
        b = np.array([(x * (1 + .03 * (1 - y / h)), sk(y), zf(sk(y))) for x, y in out])
        m = sheet(np.array([a, b]))
        nn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
        if nn[:, 2].sum() * s < 0:
            m.f = m.f[:, ::-1]
        stone_block(K, m.v, m.f)
        for i in range(len(arc) - 3):                            # voussoirs
            p, q = arc[i + 1], arc[i + 2]
            c, dr = (p + q) / 2, nz((p + q) / 2 - [0, ah - aw / 2])
            K.add(bx(np.linalg.norm(q - p) * 1.12, .50, .16, 0, 0, 0, .02), GRANITE, hexc(STONE) * (.93 + .12 * ((i * 7) % 5) / 5), 0, xf=T(c[0], c[1], zf(c[1]) + s * .03, 0, 1, 0, float(np.degrees(np.arctan2(-dr[0], dr[1])))), coll=False)
    m = sheet(np.array([[(x, y, -d / 2 - .3) for x, y in arc], [(x, y, d / 2 + .3) for x, y in arc]]))
    nn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    c_ = m.v[m.f].mean(1) - [0, ah * .5, 0]
    if (nn[:, :2] * c_[:, :2]).sum() > 0:
        m.f = m.f[:, ::-1]
    K.add(m, STONES, '#a9abba', 30, scale=1.5)
    for s in (-1, 1):                                            # flanks
        v = np.array([(s * w / 2 * 1.03, -.6, -d / 2 - .3), (s * w / 2 * 1.03, -.6, d / 2 + .3), (s * w / 2, h, d / 2), (s * w / 2, h, -d / 2)])
        stone_block(K, v, np.array([(0, 2, 1), (0, 3, 2)]) if s > 0 else np.array([(0, 1, 2), (0, 2, 3)]))
        # open wings of the gate, studded
        X_ = T(s * (aw / 2 - .04), 0, -d / 2 + .6, s * 76)
        K.add(bx(aw / 2, ah - .55, .13, -s * aw / 4, 0, 0), PLANK, '#8a5a40', 0, xf=X_)
        for i in range(4):
            K.add(bx(aw / 2, .11, .17, -s * aw / 4, .35 + i * .72, 0), WHITE, '#3b3c48', 0, xf=X_, coll=False)
    K.add(bx(w + .1, .16, d + .1, 0, h - .05, 0), GRANITE, STONE, 0)
    for s in (-1, 1):                                            # parapet
        for i in range(5):
            x = (i - 2) * w / 5
            K.add(bx(w / 5 * .66, .95, .36, x, h + .1, s * (d / 2 - .2)), STONES, STONE, 0, scale=1.4)
            K.add(bx(w / 5 * .36, .30, .30, x + w / 10, h + .1, s * (d / 2 - .2)), STONES, STONE, 0, scale=1.4) if i < 4 else None      # a low sill in the gap
            snow(K, np.array([[(x + a * w * .064, h + 1.05, s * (d / 2 - .2) + z) for a in (-1, -.3, .3, 1)] for z in (-.18, 0, .18)]), .14, i + s)
    # the tower: three bays, open, red posts, tiled roof with its snow
    bw, bd, y, H = w * .76, d * .58, h + .1, 2.5
    K.add(bx(bw + .5, .22, bd + .5, 0, y, 0, .03), PLANK, '#a8805e', 20)
    for i in range(4):
        for s in (-1, 1):
            x = (i / 3 - .5) * bw
            K.add(cyl(.14, .13, H, 8, x, y + .2, s * bd / 2), WHITE, '#b04a34', 50)
            K.add(bx(.36, .16, .36, x, y + .2, s * bd / 2), GRANITE, STONE, 0, coll=False)
            K.add(bx(.34, .30, .34, x, y + H - .05, s * bd / 2), DANCHEONG, '#ffffff', 0, coll=False)
    for s in (-1, 1):
        K.add(bx(bw + .6, .26, .20, 0, y + H + .02, s * bd / 2), DANCHEONG, '#ffffff', 0, coll=False)
        K.add(bx(.20, .26, bd + .4, s * bw / 2, y + H + .02, 0), DANCHEONG, '#ffffff', 0, coll=False)
        K.add(bx(bw, .08, .08, 0, y + .95, s * bd / 2), WHITE, '#3f8f7c', 0, coll=False), K.add(bx(bw, .06, .06, 0, y + .60, s * bd / 2), WHITE, '#3f8f7c', 0, coll=False)
        K.add(bx(.08, .08, bd, s * bw / 2, y + .95, 0), WHITE, '#3f8f7c', 0, coll=False)
        for i in range(13):
            K.add(bx(.05, .55, .05, (i / 12 - .5) * bw, y + .42, s * bd / 2), WHITE, '#3f8f7c', 0, coll=False)
    A.roof(K, bw + 2.8, bd + 2.8, y + H + .30, 1.95, 'mix', fancy=True, dan=True, sp=.34)
    roof_snow(K, bw + 2.8, bd + 2.8, y + H + .30, 1.95, 'mix', th=.28, t0=.20)
    K.add(bx(1.9, .62, .08, 0, y + H - .10, bd / 2 + .55, .02), WHITE, '#2f2a33', 0, coll=False), K.add(bx(1.72, .46, .04, 0, y + H - .02, bd / 2 + .60), WHITE, '#f2ddae', 0, coll=False)
    for s in (-1, 1):
        A.lantern(K, s * bw * .36, y + H - .72, bd / 2 + .45, 1.1, '#d8412f', '#3b62b8')
        icicles(K, (-bw / 2 - 1., y + H + .24, s * (bd / 2 + 1.32)), (bw / 2 + 1., y + H + .24, s * (bd / 2 + 1.32)), 20, s + 2, .55)
    return K


def watchtower(h=5.2):
    """a log tower with a roof and a bell of bronze"""
    K = Kit()
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        log(K, (a * 1.65, -.2, b * 1.65), (a * 1.2, h + 2.35, b * 1.2), .15, LOG2, 7, (0, 0))
    for k, y in enumerate((.9, 2.7, 4.4)):
        q = lambda y: 1.65 - .45 * y / (h + 2.35)
        for i in range(4):
            c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            (a, b), (e, f) = c[i], c[(i + 1) % 4]
            log(K, (a * q(y) * 1.06, y, b * q(y) * 1.06), (e * q(y) * 1.06, y, f * q(y) * 1.06), .08, LOG, 5, coll=False)
            if k < 2:
                log(K, (a * q(y), y, b * q(y)), (e * q(y + 1.7), y + 1.7, f * q(y + 1.7)), .055, LOG2, 5, (0, 0), coll=False)
    K.add(bx(3.5, .14, 3.5, 0, h, 0), PLANK, '#a8805e', 0)
    for i in range(4):
        X_ = T(0, h + .14, 0, i * 90)
        K.add(bx(3.3, .62, .09, 0, 0, 1.62), PLANK, '#8f6b50', 0, xf=X_), log(K, (X_ @ [-1.75, .70, 1.62, 1])[:3], (X_ @ [1.75, .70, 1.62, 1])[:3], .065, LOG, 5, coll=False)
    shingles(K, 4.6, 4.8, h + 2.25, 1.25, 4, 3)
    gable_snow(K, 4.6, 4.8, h + 2.25, 1.25, 4, t0=.28, th=.32, n=13)
    for s in (-1, 1):
        v = np.array([(s * 1.3, h + 2.4, -1.5), (s * 1.3, h + 2.4, 1.5), (s * 1.3, h + 3.3, 0)])
        K.add((v, np.array([(0, 2, 1)])), PLANK, '#a5876c', 0, uv=v[:, [1, 2]], coll=False), K.add((v, np.array([(0, 1, 2)])), PLANK, '#a5876c', 0, uv=v[:, [1, 2]], coll=False)
    icicles(K, (-2.1, h + 2.22, 2.4), (2.1, h + 2.22, 2.4), 12, 3, .5), icicles(K, (-2.1, h + 2.22, -2.4), (2.1, h + 2.22, -2.4), 12, 4, .5)
    K.add(lath([(0, .52), (.10, .50), (.19, .40), (.22, .14), (.25, 0), (.20, 0), (.17, .2)], 11), WHITE, '#8f7a3e', 50, xf=T(0, h + 1.55, 0), coll=False)
    for s in (-.3, .3):
        log(K, (s, -.1, 2.9), (s, h + .2, 1.75), .05, LOG, 5, coll=False)
    for i in range(12):
        t = (i + .5) / 12
        log(K, (-.34, t * h, 2.9 - 1.15 * t), (.34, t * h, 2.9 - 1.15 * t), .032, LOG2, 4, coll=False)
    return K


def hwacha():
    """화차: a cart full of fire arrows"""
    K = Kit()
    for s in (-1, 1):
        a = np.linspace(0, 2 * np.pi, 17)
        K.add(tube(np.stack([np.full(17, s * .78), .62 + np.cos(a) * .58, np.sin(a) * .58], 1), .055, 6, up=(1, 0, 0), cap=False), PILLAR, '#9c7452', 50)
        K.add(cyl(.11, .11, .22, 8), PILLAR, '#7d5a3e', 40, xf=T(s * .78 + .11, .62, 0, 0, 1, 0, 90), coll=False)
        for i in range(8):
            b = i / 8 * 2 * np.pi
            beam(K, (s * .78, .62, 0), (s * .78, .62 + np.cos(b) * .55, np.sin(b) * .55), .028, 4, coll=False)
        beam(K, (s * .42, .72, 1.0), (s * .36, .62, -2.1), .05, 5)
    K.add(bx(1.05, .10, 1.9, 0, .78, .05), PLANK, '#a8805e', 0)
    X_ = T(0, .90, .25, 0, 1, -24)
    K.add(bx(1.25, .82, 1.0, 0, 0, 0, .02), PLANK, '#8a5a40', 20, xf=X_)
    K.add(bx(1.30, .07, 1.05, 0, .28, 0), WHITE, '#3b3c48', 0, xf=X_, coll=False), K.add(bx(1.30, .07, 1.05, 0, .60, 0), WHITE, '#3b3c48', 0, xf=X_, coll=False)
    for j in range(5):
        for i in range(9):
            c = X_ @ T(-.50 + i * .125, .10 + j * .155, .50)
            K.add(cyl(.018, .018, .34, 4), WHITE, '#e6c79b', 0, xf=c @ T(0, 0, 0, 0, 1, 90), coll=False)
            K.add(cyl(.034, .0, .12, 4), WHITE, '#c9ced9', 0, xf=c @ T(0, 0, .34, 0, 1, 90), coll=False)
            if (i + j) % 2 == 0:
                K.add(cyl(.036, .036, .12, 5), WHITE, '#d8432f', 0, xf=c @ T(0, 0, .18, 0, 1, 90), coll=False)
    return K


def spear_rack(seed=0):
    K = Kit()
    for s in (-1, 1):
        log(K, (s * 1.1, 0, -.35), (s * 1.1, 1.5, 0), .05, LOG2, 5), log(K, (s * 1.1, 0, .35), (s * 1.1, 1.5, 0), .05, LOG2, 5)
    log(K, (-1.3, 1.42, 0), (1.3, 1.42, 0), .05, LOG2, 5)
    for i in range(7):
        x = -.95 + i * .31
        beam(K, (x, .02, .45), (x, 2.25, -.12), .020, 5, WHITE, '#a8744c', coll=False)
        K.add((np.array([(-.05, 0, 0), (.05, 0, 0), (0, .36, 0), (0, .05, .02), (0, .05, -.02)]), np.array([(0, 3, 2), (3, 1, 2), (0, 2, 4), (4, 2, 1)])), WHITE, '#d9dfe9', 0, xf=T(x, 2.22, -.115, 0, 1, -14), coll=False)
        K.add(cyl(.07, .02, .16, 6), WHITE, '#d8432f', 40, xf=T(x, 2.08, -.08, 0, 1, -14), coll=False, wind=.3)
    for i in range(3):                                            # round shields leaning against it
        K.add(lath([(0, .10), (.16, .09), (.42, .02), (.43, 0), (0, 0)], 14), WHITE, ['#b8432e', '#3b62b8', '#3f8f7c'][i], 40, xf=T(-.7 + i * .72, .42, .52, 0, 1, 72), coll=False)
        K.add(sphere((0, .09, 0), .10, 8, 5), WHITE, '#f2c24a', 60, xf=T(-.7 + i * .72, .42, .52, 0, 1, 72), coll=False)
    return K


def smithy(seed=0):
    """an open shed where the captain forges"""
    K = Kit()
    for x in (-2.4, 2.4):
        for z in (-1.7, 1.7):
            log(K, (x, -.1, z), (x, 2.55, z), .13, LOG2, 7, (0, 0))
    for z in (-1.7, 1.7):
        log(K, (-2.9, 2.5, z), (2.9, 2.5, z), .12, LOG, 6)
    for i in range(6):
        log(K, (-2.5, .17 + i * .31, -1.7), (2.5, .17 + i * .31, -1.7), .165, (LOG, LOG2)[i % 2], 6)
    shingles(K, 6.3, 5.0, 2.42, 1.45, seed + 9, 3)
    gable_snow(K, 6.3, 5.0, 2.42, 1.45, seed + 9, t0=.34, th=.32, n=14)
    icicles(K, (-2.9, 2.4, 2.5), (2.9, 2.4, 2.5), 14, seed, .5)
    K.merge(A.anvil_forge(), T(-.2, 0, -.2, 0, .95))
    return K


def beacon(seed=0):
    """봉수대: a round terrace with five chimneys; the one in the middle carries the fire"""
    K = Kit()
    K.add(lath([(0, 1.55), (4.3, 1.55), (4.75, 0), (4.85, -1.2)], 22), STONES, STONE, 25, scale=1.6)
    K.add(lath([(4.15, 1.50), (4.15, 1.98), (4.48, 1.98), (4.50, 1.45)], 22), STONES, hexc(STONE) * .96, 25, scale=1.5)
    for i in range(6):                                            # way up
        K.add(bx(1.7, 1.55 - i * .26, .40, 0, 0, 4.35 + i * .40, .02), GRANITE, STONE, 0)
    K.add(bx(1.75, 1.0, .9, 0, 1.53, 4.32), STONES, STONE, 0, coll=False)
    K.p.pop()
    for i, a in enumerate((-64, -32, 0, 32, 64)):
        b = np.radians(a + 180)
        x, z, q = np.sin(b) * 2.55, np.cos(b) * 2.55, 1. if i != 2 else 1.22
        X_ = T(x, 1.5, z, a, q)
        K.add(lath([(.25, 1.95), (.40, 2.02), (.44, 1.85), (.52, 1.2), (.66, .45), (.72, 0)], 10), BRICK, '#c9b9b4', 30, uv='st', scale=(4, 2.2), xf=X_)
        K.add(lath([(0, 1.80), (.25, 1.80), (.25, 1.95)], 10), WHITE, '#2a2426', 0, xf=X_, coll=False)
        K.add(bx(.44, .46, .10, 0, .12, .62), WHITE, '#241c1c', 0, xf=X_, coll=False)
        K.add(bx(.64, .12, .22, 0, .58, .60), GRANITE, STONE, 0, xf=X_, coll=False)
        if i != 2:
            a_ = np.linspace(0, 2 * np.pi, 10)
            K.add(tube(np.stack([np.cos(a_) * .33, np.full(10, 2.03), np.sin(a_) * .33], 1), .085, 5, up=(0, 1, 0), cap=False), WHITE, SNOW_, 90, xf=X_, coll=False)
    firewood(K, 2.6, 1.5, 1.6, 1.7, .9, -60, seed)
    for s in (-1, 1):
        heap(K, s * 4.6, 1.2, .9, 1.6, .7, seed + s)
    return K


BEACON_TOP = (0., 1.5 + 1.90 * 1.22, -2.55)                       # where the fire of a beacon burns (local)


# ------------------------------------------------------------------ hermitage and shrines
def hermitage():
    """a hall of three roofs that hangs out over the abyss on one long pillar. Front to +z, the cliff edge runs along x at z = 0"""
    K = Kit()
    w, d = 5.2, 3.6
    K.add(bx(w + 2.5, .22, d + 1.7, 0, -.05, .85, .03), PLANK, '#a8805e', 20)
    for i in range(7):                                            # beams that reach back into the rock
        log(K, (-w / 2 + i * w / 6, -.20, -2.4), (-w / 2 + i * w / 6, -.20, d / 2 + 1.9), .12, LOG2, 6)
    for z in (2.0, .8):
        log(K, (-w / 2 - 1.1, -.42, z), (w / 2 + 1.1, -.42, z), .14, LOG, 7)
    K.add(lath([(.30, 0), (.24, -.5), (.21, -3.), (.21, -22.), (.24, -24.)], 11, 0, -.42, 1.75), WHITE, '#a87f4e', 50)         # the bronze pillar
    for k in range(13):
        K.add(cyl(.255, .255, .16, 11, 0, -2.0 - k * 1.5, 1.75), WHITE, '#c9a05e', 30, coll=False)
    for s in (-1, 1):
        for q in (.55, 1.):
            log(K, (0, -2.9 * q, 1.75), (s * w * .46 * q, -.48, 1.75), .085, LOG2, 6, (0, 0), coll=False)
    y, H = .17, 2.3
    wd = '#b04a34'
    K.add(bx(w - .3, H, d - 1.0, 0, y, -.05), PLASTER, '#f2e6cf', 0)
    for i in range(4):
        x = (i / 3 - .5) * w
        for z in (d / 2 - .1, -d / 2 + .3):
            K.add(cyl(.13, .12, H, 8, x, y, z), WHITE, wd, 50)
        if i < 3:
            xc = x + w / 6
            for k in (-1, 1):
                A.door(K, w / 6 - .10, 1.72, xc + k * (w / 12 - .02), y + .30, d / 2 - .52)
            K.add(bx(w / 3 - .2, .30, .10, xc, y, d / 2 - .55), PLANK, '#8a5a40', 0, coll=False), K.add(bx(w / 3 - .2, .26, .12, xc, y + H - .28, d / 2 - .55), DANCHEONG, '#ffffff', 0, coll=False)
    for s in (-1, 1):
        K.add(bx(w + .5, .24, .18, 0, y + H - .02, s * (d / 2 - .1)), DANCHEONG, '#ffffff', 0, coll=False), K.add(bx(.18, .24, d, s * w / 2, y + H - .02, 0), DANCHEONG, '#ffffff', 0, coll=False)
    rl = '#3f8f7c'
    for a, b in (((-w / 2 - 1.1, d / 2 + 1.45), (w / 2 + 1.1, d / 2 + 1.45)), ((-w / 2 - 1.1, -.6), (-w / 2 - 1.1, d / 2 + 1.45)), ((w / 2 + 1.1, -.6), (w / 2 + 1.1, d / 2 + 1.45))):       # railing over the abyss
        L = np.hypot(b[0] - a[0], b[1] - a[1])
        X_ = T((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2, float(np.degrees(np.arctan2(b[0] - a[0], b[1] - a[1]))) - 90)
        for yy, q in ((.92, .05), (.62, .035), (.12, .035)):
            K.add(bx(L + .1, q * 2, q * 2, 0, yy, 0), WHITE, rl, 0, xf=X_, coll=yy > .9)
        for i in range(int(L / .42) + 1):
            K.add(bx(.06, .95, .06, -L / 2 + i * L / int(L / .42), 0, 0), WHITE, rl, 0, xf=X_, coll=False)
    yr = y + H + .24
    A.roof(K, w + 2.1, d + 1.9, yr, 1.55, 'mix', fancy=False, dan=True, sp=.32)
    roof_snow(K, w + 2.1, d + 1.9, yr, 1.55, 'mix', th=.24, t0=.18, seed=2)
    K.add(bx(2.3, 1.5, 1.7, 0, yr + .7, 0), PLASTER, '#f2e6cf', 0)                          # the upper room
    for s in (-1, 1):
        for z in (-.85, .85):
            K.add(cyl(.10, .10, 1.75, 7, s * 1.15, yr + .7, z), WHITE, wd, 50, coll=False)
        A.door(K, .72, .92, s * .40, yr + 1.25, .86)
        K.add(bx(2.6, .2, .14, 0, yr + 2.20, s * .85), DANCHEONG, '#ffffff', 0, coll=False)
    A.roof(K, 4.3, 3.5, yr + 2.38, 1.35, 'hip', dan=True, sp=.32)
    roof_snow(K, 4.3, 3.5, yr + 2.38, 1.35, 'hip', th=.22, t0=.16, seed=4)
    for s in (-1, 1):
        icicles(K, (-w / 2 - .9, yr - .04, s * (d / 2 + .9)), (w / 2 + .9, yr - .04, s * (d / 2 + .9)), 18, s, .6)
        A.lantern(K, s * (w / 2 + .35), y + H - .6, d / 2 + .5, .9, '#f2c23c', '#3f8f7c')
        K.add(cyl(.07, .05, .16, 7, s * (w / 2 + .98), yr + .02, d / 2 + .85), WHITE, '#c9a05e', 40, coll=False, wind=.3)     # wind bells
    return K


def bell_house():
    """종각"""
    K = Kit()
    K.add(bx(4.4, .55, 4.4, 0, 0, 0, .05), STONES, STONE, 0, scale=1.5), A.steps(K, 1.5, .55, 2.2, 2)
    for a in (-1, 1):
        for b in (-1, 1):
            K.add(cyl(.17, .15, 2.9, 9, a * 1.55, .5, b * 1.55), WHITE, '#b04a34', 50)
        K.add(bx(3.7, .26, .22, 0, 3.3, a * 1.55), DANCHEONG, '#ffffff', 0, coll=False), K.add(bx(.22, .26, 3.7, a * 1.55, 3.3, 0), DANCHEONG, '#ffffff', 0, coll=False)
    K.add(bx(3.4, .28, .28, 0, 3.10, 0), PILLAR, '#8a5a40', 0, coll=False)
    K.add(lath([(0, 1.72), (.30, 1.70), (.56, 1.50), (.66, 1.05), (.72, .45), (.82, .06), (.84, 0), (.70, 0), (.60, .5)], 18), WHITE, '#6f7f5c', 55, xf=T(0, 1.15, 0))
    for y, q in ((.16, .80), (1.28, .63)):
        K.add(lath([(q + .02, y + .10), (q + .05, y + .05), (q + .02, y - .05)], 18), WHITE, '#a8a05e', 40, xf=T(0, 1.15, 0), coll=False)
    for i in range(4):
        a = i * np.pi / 2 + .785
        K.add(lath([(0, .04), (.10, .03), (.13, 0)], 9), WHITE, '#c9b96a', 40, xf=T(np.sin(a) * .735, 1.15 + .62, np.cos(a) * .735, np.degrees(a), 1, 84), coll=False)
    K.add(tube(spline([(-.16, 2.85, 0), (0, 3.08, 0), (.16, 2.85, 0)], 5), .05, 5, up=(0, 0, 1)), WHITE, '#a8a05e', 50, coll=False)
    log(K, (0, 1.75, 1.05), (0, 1.75, 2.35), .11, LOG, 7, coll=False)                       # the swinging beam
    for z in (1.25, 2.15):
        K.add(bx(.02, 1.5, .02, 0, 1.8, z), WHITE, '#d9c090', 0, coll=False)
    A.roof(K, 5.6, 5.6, 3.55, 1.75, 'hip', dan=True, sp=.34)
    roof_snow(K, 5.6, 5.6, 3.55, 1.75, 'hip', th=.26, t0=.18, seed=6)
    for s in (-1, 1):
        icicles(K, (-2.5, 3.5, s * 2.75), (2.5, 3.5, s * 2.75), 14, s + 8, .5)
    return K


def stone_tiger(h=1.5, seed=0, side=1):
    """a stone tiger who sits and smiles, as in the old paintings with the magpie"""
    K = Kit()
    k = h / 1.62
    X_ = T(0, 0, 0, 0, k)
    g = hexc('#dddde6')

    def add(m, c=1., a=60, **q):
        v, f = (m.v, m.f) if hasattr(m, 'v') else m
        v = v * [side, 1., 1.]
        K.add((v, f[:, ::-1] if side < 0 else f), WHITE, np.clip(g * c, 0, 1), a, xf=X_, uv=np.zeros((len(v), 2)), **q)
    K.add(bx(1.30, .26, 1.9, 0, -.10, -.02, .04), GRANITE, '#c9cad6', 20, xf=X_)
    y = .16
    add(tube(spline([(0, y + .36, -.62), (0, y + .56, -.46), (0, y + .76, -.14), (0, y + .96, .14), (0, y + 1.08, .30)], 10), [.26, .38, .43, .45, .45, .43, .40, .37, .34, .30], 13, up=(1, 0, 0)))
    for s in (-1, 1):
        add(sphere((s * .33, y + .30, -.40), .32, 11, 8, scale=(.62, .95, 1.12)))                       # haunch
        add(sphere((s * .36, y + .07, -.02), .145, 9, 6, scale=(.95, .55, 1.75)), 1.04, coll=False)
        add(tube(spline([(s * .25, y + .88, .22), (s * .27, y + .50, .46), (s * .25, y + .08, .52)], 6), [.17, .165, .15, .14, .135, .13], 9, up=(1, 0, 0)))
        add(sphere((s * .25, y + .08, .62), .165, 9, 6, scale=(1, .62, 1.25)), 1.05, coll=False)
        for i in (-1, 0, 1):                                                                            # toes
            add(tube(np.array([(s * .25 + i * .055, y + .13, .76), (s * .25 + i * .055, y + .03, .83)]), .010, 4, up=(1, 0, 0)), .55, coll=False)
        add(sphere((s * .29, y + 1.58, .20), .125, 9, 6, scale=(1, 1, .5)), 1., coll=False), add(sphere((s * .29, y + 1.57, .245), .075, 8, 5, scale=(1, 1, .4)), .66, coll=False)
        add(sphere((s * .155, y + 1.30, .565), .105, 11, 8, scale=(1, 1, .62)), 1.16, coll=False)       # round eyes, a little astonished
        add(sphere((s * .140, y + 1.295, .622), .055, 9, 6, scale=(1, 1, .5)), .30, coll=False)
        add(tube(spline([(s * .06, y + 1.40, .60), (s * .17, y + 1.455, .575), (s * .285, y + 1.38, .48)], 6), [.018, .03, .034, .032, .024, .010], 5, up=(0, 1, 0)), .50, coll=False)
        add(sphere((s * .11, y + 1.08, .60), .135, 10, 7, scale=(1.05, .80, .8)), 1.10, coll=False)     # cheeks with their whiskers
        for i in range(3):
            add(sphere((s * (.09 + .045 * i), y + 1.09 - .028 * (i % 2), .70 - .012 * i), .013, 5, 3), .4, coll=False)
        add(tube(spline([(0, y + .995, .695), (s * .075, y + .955, .695), (s * .19, y + 1.01, .61), (s * .245, y + 1.09, .53)], 8), .014, 4, up=(0, 1, 0)), .34, coll=False)
        add(tube(np.array([(s * .085, y + .965, .69), (s * .083, y + .895, .68)]), [.024, .004], 5, up=(1, 0, 0)), 1.18, coll=False)
        for i, (yy, zz, L) in enumerate(((1.30, .30, .13), (1.18, .28, .12), (1.07, .25, .10))):        # stripes on the cheeks and flanks
            add(tube(spline([(s * .415, y + yy, zz - .10), (s * .405, y + yy - .015, zz + .02), (s * .345, y + yy - .03, zz + .15)], 5), [.004, .022, .028, .020, .004], 4, up=(0, 1, 0)), .44, coll=False)
        for i in range(4):
            q = .18 + i * .20
            c = np.array([0, y + .52 + .52 * q, -.52 + .74 * q])
            add(tube(spline([c + [s * .12, .40, -.10], c + [s * .37, .22, -.05], c + [s * .455, -.02, .02]], 6), [.006, .026, .034, .032, .022, .004], 4, up=(0, 0, 1)), .44, coll=False)
    add(sphere((0, y + 1.26, .24), .425, 16, 11, scale=(1.03, .90, .90)))                               # a head almost too large
    add(sphere((0, y + 1.17, .66), .070, 8, 6, scale=(1.35, .78, .7)), .48, coll=False)
    add(tube(np.array([(0, y + 1.13, .70), (0, y + .995, .70)]), .012, 4, up=(1, 0, 0)), .34, coll=False)
    add(sphere((0, y + .93, .55), .13, 9, 6, scale=(1.1, .6, .9)), 1.06, coll=False)
    for yy, zz, w in ((1.575, .47, .085), (1.52, .515, .07), (1.465, .55, .095)):                       # 王
        add(tube(np.array([(-w, y + yy, zz), (0, y + yy + .006, zz + .012), (w, y + yy, zz)]), .015, 4, up=(0, 1, 0)), .36, coll=False)
    add(tube(np.array([(0, y + 1.58, .475), (0, y + 1.46, .565)]), .015, 4, up=(1, 0, 0)), .36, coll=False)
    P = spline([(.05, y + .30, -.72), (.34, y + .20, -.88), (.60, y + .42, -.72), (.60, y + .86, -.58), (.44, y + 1.10, -.52), (.50, y + 1.30, -.50)], 15)
    add(tube(P, np.r_[np.linspace(.09, .075, 12), .085, .08, .03], 8, up=(0, 0, 1)), 1., coll=False)
    for i in (3, 6, 9, 12):
        add(tube(P[i:i + 2], .088, 8, up=(0, 0, 1), cap=False), .46, coll=False)
    return K


def spirit_hall():
    """산신각: the small house of the mountain lord"""
    K = Kit()
    w, d, y, H = 3.4, 2.7, .55, 2.2
    K.add(bx(w + 1.3, y, d + 1.6, 0, 0, .1, .05), STONES, STONE, 0, scale=1.5), A.steps(K, 1.5, y, d / 2 + .9, 2)
    K.add(bx(w - .1, H, d - .1, 0, y, 0), PLASTER, '#f2e6cf', 0)
    for a in (-1, 1):
        for z in (-d / 2, d / 2):
            K.add(cyl(.14, .13, H, 8, a * w / 2, y, z), WHITE, '#b04a34', 50)
        A.door(K, .78, 1.62, a * .40, y + .32, d / 2 + .02)
        K.add(bx(.07, 1.66, .09, a * .82, y + .30, d / 2), WHITE, '#3f8f7c', 0, coll=False)
        K.add(bx(w + .4, .24, .18, 0, y + H - .02, a * d / 2), DANCHEONG, '#ffffff', 0, coll=False), K.add(bx(.18, .24, d, a * w / 2, y + H - .02, 0), DANCHEONG, '#ffffff', 0, coll=False)
    K.add(bx(1.75, .08, .10, 0, y + 1.94, d / 2), WHITE, '#3f8f7c', 0, coll=False)
    A.roof(K, w + 2.0, d + 2.0, y + H + .24, 1.45, 'mix', dan=True, sp=.32)
    roof_snow(K, w + 2.0, d + 2.0, y + H + .24, 1.45, 'mix', th=.24, t0=.18, seed=9)
    for s in (-1, 1):
        icicles(K, (-w / 2 - .8, y + H + .20, s * (d / 2 + .95)), (w / 2 + .8, y + H + .20, s * (d / 2 + .95)), 12, s + 20, .45)
    K.add(bx(1.5, .48, .62, 0, 0, d / 2 + 2.25, .03), GRANITE, STONE, 20)                 # offering stone
    for i in range(3):
        A.pot(K, -.4 + i * .4, .48, d / 2 + 2.25, .8, 2, '#f0ece2')
    return K


def grave(seed=0):
    """a hunter's grave: a round mound under snow, a stone table, his hat and the stock of his gun"""
    K = Kit()
    n = 15
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    R = [np.stack([np.cos(a) * q * (1 + .04 * np.sin(a * 3)), np.full(n, y), np.sin(a) * q], 1) for q, y in ((2.05, -.2), (2.0, .35), (1.65, .95), (1.0, 1.38), (.35, 1.52))]
    v = np.vstack(R + [[(0, 1.54, 0)]])
    f = [t for k in range(4) for i in range(n) for t in ((k * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n), (k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n))] + [(4 * n + i, 5 * n, 4 * n + (i + 1) % n) for i in range(n)]
    K.add((v, np.array(f)), WHITE, SNOW_, 120, uv=np.zeros((len(v), 2)))
    for i in range(13):
        b = i / 13 * 2 * np.pi
        K.add(A.rock(i + 340, .26, .8, 10), GRANITE, '#c9ccd8', 20, xf=T(np.cos(b) * 2.1, .02, np.sin(b) * 2.1, i * 50), coll=False)
    K.add(bx(1.25, .14, .72, 0, .34, 2.95, .02), GRANITE, STONE, 20), K.add(bx(.22, .36, .5, -.42, 0, 2.95), GRANITE, STONE, 0, coll=False), K.add(bx(.22, .36, .5, .42, 0, 2.95), GRANITE, STONE, 0, coll=False)
    K.add(bx(.42, 1.35, .16, -2.0, 0, 2.5, .03), GRANITE, STONE, 20)
    for i in range(4):
        K.add(bx(.05, .14, .02, -2.0, .32 + i * .22, 2.585), WHITE, '#5b5f70', 0, coll=False)
    K.add(bx(.06, 1.25, .06, 1.95, 0, 2.55), PILLAR, '#7d5338', 0, coll=False)            # the old gun, barrel in the ground, his hat on it
    K.add(tube(np.array([(1.95, 1.18, 2.55), (1.97, 1.42, 2.56), (2.06, 1.62, 2.58)]), [.045, .055, .075], 6, up=(0, 0, 1)), PILLAR, '#8a5a3c', 50, coll=False)
    K.add(lath([(0, .22), (.13, .20), (.17, .06), (.36, .03), (.37, 0), (0, 0)], 13), WHITE, '#3d3740', 45, xf=T(2.06, 1.62, 2.58, 0, 1, 6, -9), coll=False)
    K.add(tube(np.array([(2.06, 1.80, 2.58), (2.20, 1.74, 2.62), (2.30, 1.56, 2.66)]), [.02, .035, .012], 5, up=(0, 0, 1)), WHITE, '#c93a2e', 50, coll=False, wind=.3)
    return K


def pool_stones(R, seed=0, n=None):
    """boulders around a warm pool"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 19)
    n = n or int(R * 3.4)
    for i in range(n):
        a = (i + r.random() * .5) / n * 2 * np.pi
        if 1.1 < a % (2 * np.pi) < 1.75 and seed % 2 == 0:
            continue                                             # a way in
        q = R * (1 + .09 * np.sin(a * 3) * 0) + 1.15 + .3 * r.normal()
        s = .42 + .55 * r.random() ** 2
        K.add(A.rock(int(r.integers(0, 24)) + 350, s, .62, 14), GRANITE, hexc('#d5cfd0') * (.85 + .2 * r.random()), 25, xf=T(np.cos(a) * q, -.10, np.sin(a) * q, r.random() * 360), coll=s > .6)
    return K


def bath_hut():
    """a roof over the steps into the water, towels, tubs"""
    K = Kit()
    for x in (-1.9, 1.9):
        for z in (-1.3, 1.3):
            log(K, (x, -.1, z), (x, 2.5, z), .11, LOG2, 7, (0, 0))
    for z in (-1.3, 1.3):
        log(K, (-2.4, 2.45, z), (2.4, 2.45, z), .10, LOG, 6)
    K.add(bx(4.4, .30, 3.2, 0, 0, 0, .03), PLANK, '#b9906c', 20)
    K.add(bx(3.8, 1.7, .08, 0, .3, -1.3), PLANK, '#a8805e', 0)
    shingles(K, 5.4, 4.3, 2.35, 1.25, 21, 3), gable_snow(K, 5.4, 4.3, 2.35, 1.25, 21, t0=.36, th=.26, n=13)
    for i, (x, z, q) in enumerate(((-1.2, .3, .34), (-.35, -.6, .28), (1.3, .5, .30))):
        K.add(lath([(q * .86, .05), (q * .92, .42), (q, .42), (q * .95, 0), (0, 0)], 12), PLANK, '#d9b48c', 30, uv='st', scale=(3, .5), xf=T(x, .30, z), coll=False)
        K.add(lath([(0, .36), (q * .9, .36)], 12), WHITE, '#9fe0e4', 0, xf=T(x, .30, z), coll=False)
    for i in range(4):
        v, f = quad((-.24, -.62, 0), (.24, -.62, 0), (.24, 0, 0), (-.24, 0, 0))
        for fl in (0, 1):
            K.add((v, f[:, ::-1] if fl else f), CLOTH, ['#f7f4ea', '#8fc4d8', '#f2b8a8', '#f7f4ea'][i], 0, xf=T(-1.3 + i * .85, 2.05, -1.05), wind=np.array([1, 1, 0, 0.]) * .4, coll=False)
    log(K, (-1.9, 2.05, -1.05), (1.9, 2.05, -1.05), .03, LOG, 4, coll=False)
    A.lantern(K, 1.6, 1.75, 1.45, .9, '#f4f0e4', '#e8542f')
    return K


def frozen_post(h=3.4, seed=0):
    """a guardian post half swallowed by ice"""
    K = Kit()
    K.merge(A.jangseung(seed % 2 == 1), T(0, 0, 0, 0, h / 3.4))
    r = np.random.default_rng(abs(int(seed)) + 20)
    for i in range(5):
        a = i * 1.3 + seed
        crystal(K, (np.cos(a) * .42, -.1, np.sin(a) * .42), .7 + .6 * r.random(), .14, 10, 90 - np.degrees(a), seed * 5 + i)
    heap(K, 0, 0, .95, .9, .34, seed)
    return K


def court_floor(R=23.):
    """the floor of the mountain lord: slabs in rings around a claw mark"""
    K = Kit()
    r = np.random.default_rng(21)
    for k, (a, b, n) in enumerate(((2.6, 5.6, 14), (6.2, 9.4, 22), (13.6, 16.6, 38), (19.2, 22.0, 52))):
        for i in range(n):
            if r.random() < .13:
                continue
            t0, t1 = i / n * 2 * np.pi, (i + 1) / n * 2 * np.pi
            g = .05 / a
            q = [(np.cos(t) * s, np.sin(t) * s) for t, s in ((t0 + g, a), (t1 - g, a), (t1 - g, b), (t0 + g, b))]
            h = .055 + .035 * r.random()
            v = np.array([(x, h, z) for x, z in q] + [(x, -.15, z) for x, z in q])
            f = np.array([(0, 2, 1), (0, 3, 2)] + [x for j in range(4) for x in ((j, (j + 1) % 4, 4 + (j + 1) % 4), (j, 4 + (j + 1) % 4, 4 + j))])
            n_ = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
            o = v[f].mean(1) - v.mean(0)
            bad = (n_ * o).sum(1) < 0
            f[bad] = f[bad][:, ::-1]
            K.add((v, f), GRANITE, hexc('#b9c4de') * (.80 + .26 * r.random()), 0, coll=False, scale=2.2, wind=.004)          # swept by the wind: no snow
    return K


def standing_stone(h=5.5, seed=0):
    """a tall stone with tiger stripes carved into it, ice at its foot"""
    K = Kit()
    r = np.random.default_rng(abs(int(seed)) + 22)
    n = 7
    a = np.arange(n) / n * 2 * np.pi
    q = .75 + .20 * r.random(n)
    R = [np.stack([np.cos(a) * q * s * 1.15 + o, np.full(n, y) + (r.random(n) - .5) * .5 * (y > h * .9), np.sin(a) * q * s * .75], 1) for y, s, o in ((-.6, 1.12, 0), (h * .35, 1., .05), (h * .75, .86, .12), (h, .58, .20))]
    m = loft(np.array(R), True)
    A.orient(m)
    K.add(m, GRANITE, '#aeb6cc', 25, scale=2.4)
    for i in range(5):
        y = h * (.28 + .13 * i)
        w = .62 - .04 * i
        for s in (-1, 1):
            K.add(tube(spline([(s * w * 1.05, y + .16, .10), (s * w * .62, y, .60 - .03 * i), (s * .10, y - .18, .70 - .03 * i)], 7), np.array([.02, .05, .065, .07, .06, .045, .015]), 5, up=(0, 1, 0)), WHITE, '#5f79b8', 60, coll=False, glow=False)
    for i in range(6):
        b = i * 1.1 + seed
        crystal(K, (np.cos(b) * 1.0, -.2, np.sin(b) * .9), .9 + 1.1 * r.random(), .22, 16, 90 - np.degrees(b), seed * 7 + i)
    return K


def ginseng_rack():
    """roots and herbs drying"""
    K = Kit()
    for s in (-1, 1):
        log(K, (s * 1.3, 0, 0), (s * 1.3, 1.9, 0), .05, LOG2, 5)
    for y in (1.15, 1.8):
        log(K, (-1.45, y, 0), (1.45, y, 0), .03, LOG, 4, coll=False)
        for i in range(8):
            x = -1.1 + i * .31
            if (i + int(y)) % 2:
                K.add(tube(spline([(x, y, 0), (x + .02, y - .18, .01), (x - .02, y - .36, 0)], 5), [.02, .05, .045, .03, .006], 5, up=(0, 0, 1)), WHITE, '#e9cf98', 50, coll=False)
                for s in (-1, 1):
                    K.add(tube(np.array([(x, y - .22, 0), (x + s * .09, y - .42, .01)]), [.022, .004], 4, up=(0, 0, 1)), WHITE, '#e9cf98', 50, coll=False)
            else:
                for j in range(3):
                    v, f = quad((-.05, -.34, 0), (.05, -.34, 0), (.03, 0, 0), (-.03, 0, 0))
                    for fl in (0, 1):
                        K.add((v, f[:, ::-1] if fl else f), WHITE, ['#7f9a52', '#94a860', '#6b8548'][j], 0, xf=T(x + (j - 1) * .05, y, 0, j * 50, 1, 0, (j - 1) * 14), coll=False, wind=.15)
    return K
