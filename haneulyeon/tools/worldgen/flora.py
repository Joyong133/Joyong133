"""Trees and plants made of opaque leaf shapes around dark cores: crisp anime foliage without alpha testing. q = detail 0 (near), 1 (mid), 2 (far)."""
from kit import *
from arch import rock   # noqa

GA = np.pi * (3 - 5 ** .5)
_ico = None


def ico(sub=0):
    p = (1 + 5 ** .5) / 2
    v = nz(np.array([(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)], float))
    f = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    for _ in range(sub):
        e = {}
        nf = []
        v = list(v)

        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in e:
                e[k] = len(v)
                v.append(nz((v[a] + v[b]) / 2))
            return e[k]
        for a, b, c in f:
            x, y, z = mid(a, b), mid(b, c), mid(c, a)
            nf += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
        v, f = np.array(v), np.array(nf)
    return np.asarray(v), f


# leaf outlines: x along the leaf (0 root .. 1 tip), y across
SHAPES = {
    'leaf': ([(0, 0), (.42, -.36), (1, 0), (.42, .36)], [(0, 1, 2), (0, 2, 3)]),
    'fan': ([(0, 0), (.78, -.52), (1, -.10), (.86, 0), (1, .10), (.78, .52)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]),
    'star': ([(0, 0), (.18, -.55), (.42, -.22), (1, 0), (.42, .22), (.18, .55)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]),
    'sprig': ([(0, 0), (.50, -.60), (.52, -.20), (1, 0), (.52, .20), (.50, .60)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]),
    'spray': ([(0, -.05), (.62, -.70), (.05, -.02), (.90, -.34), (.07, 0), (1, 0), (.07, .01), (.90, .34), (.05, .03), (.62, .70), (0, .06)], [(0, 1, 2), (2, 3, 4), (4, 5, 6), (6, 7, 8), (8, 9, 10)]),
    'thin': ([(0, 0), (.35, -.13), (1, 0), (.35, .13)], [(0, 1, 2), (0, 2, 3)]),
}


TEXK = 1 / .74         # painted leaf layers have a mean brightness of .72


def leaves(K, P, D, Nn, size, pal, shape, seed, wind=.5, shade=None, tip=.16, root=-.22, layer=WHITE):
    """P roots, D leaf directions, Nn shading normals"""
    r = np.random.default_rng(seed)
    q, tri = SHAPES[shape]
    q, tri = np.array(q, float), np.array(tri)
    n = len(P)
    D = nz(D)
    side = nz(np.cross(D, Nn + r.normal(size=(n, 3)) * .55))
    s = size * (.75 + .5 * r.random(n))
    v = P[:, None] + D[:, None] * (q[None, :, :1] * s[:, None, None]) + side[:, None] * (q[None, :, 1:] * s[:, None, None])
    face = np.cross(D, side)
    v = v + face[:, None] * ((q[None, :, :1] ** 2) * -.12 * s[:, None, None])
    c = np.array([hexc(p) for p in pal])[r.integers(0, len(pal), n)]
    c = c * (1 + (r.random((n, 1)) - .5) * .14)
    if shade is not None:
        c = c * shade[:, None]
    c = c[:, None] * (1 + lerp(root, tip, q[None, :, :1])) * (1 if layer == WHITE else TEXK)
    uv = (r.random((n, 1, 2)) * 7 + q[None] * (s / SCALE[layer])[:, None, None]).reshape(-1, 2) if layer != WHITE else np.zeros((n * len(q), 2))
    k = len(q)
    f = (tri[None] + (np.arange(n) * k)[:, None, None]).reshape(-1, 3)
    fn = np.cross(v.reshape(-1, 3)[f[:, 1]] - v.reshape(-1, 3)[f[:, 0]], v.reshape(-1, 3)[f[:, 2]] - v.reshape(-1, 3)[f[:, 0]])
    out = np.repeat(Nn, len(tri), 0)
    b = (fn * out).sum(1) < 0
    f[b] = f[b][:, ::-1]
    nn = np.repeat(nz(Nn), k, 0)
    K.add((v.reshape(-1, 3), f), layer, c.reshape(-1, 3), 180, uv=uv, n=nn, wind=np.repeat(np.broadcast_to(np.asarray(wind, float), (n,)), k) * np.tile(.6 + .4 * q[:, 0], n), coll=False)


def area(shape):
    q, tri = SHAPES[shape]
    q = np.array(q, float)
    x = lambda u, v: abs(u[0] * v[1] - u[1] * v[0]) / 2
    return sum(x(q[b] - q[a], q[c] - q[a]) for a, b, c in tri)


def foliage(K, blobs, size, cov, pal, core, shape='sprig', seed=0, centre=None, wind=.5, top=.20, cs=0, up_=.25, csc=.80, cull=True, layer=WHITE):
    """blobs: (centre, radii). dark core plus a shell of leaf clumps with the given coverage"""
    r = np.random.default_rng(seed)
    C = np.array([b[0] for b in blobs], float)
    RR = np.array([np.broadcast_to(np.asarray(b[1], float), (3,)) for b in blobs])
    lo, hi = C[:, 1].min() - 1, C[:, 1].max() + 1
    cen = np.asarray(centre if centre is not None else C.mean(0) - [0, 1.0, 0], float)
    iv, jf = ico(cs)
    core = hexc(core) * .62 + hexc(pal[0]) * .38
    la = area(shape) * size ** 2 * 1.02

    def inside(p, i, k):
        q = ((p[:, None] - C[None]) / (RR[None] * k)) ** 2
        d = q.sum(2)
        d[:, i] = 9
        return (d < 1).any(1)
    for i, (c, rad) in enumerate(zip(C, RR)):
        hh = np.clip((c[1] - lo) / (hi - lo), 0, 1)
        v = c + iv * rad * csc * (1 + (r.random((len(iv), 1)) - .5) * .14)
        nn = nz(nz(iv / rad) * .6 + nz(v - cen) * .6)
        cc = core * (lerp(.84, 1.10, hh) * lerp(.80, 1.04, iv[:, 1:2] * .5 + .5))
        if cull:
            hid = inside(v, i, .80)
            jj = jf[~hid[jf].all(1)]
        else:
            jj = jf
        if layer == WHITE:
            K.add((v, jj), WHITE, cc, 180, uv=np.zeros((len(v), 2)), n=nn, wind=wind * .6, coll=False)
        else:
            K.add((v, jj), layer, cc * TEXK, 180, uv='box', n=nn, wind=wind * .6, coll=False)
        if cov <= 0:
            continue
        n = max(int(cov * 4 * np.pi * np.mean(rad) ** 2 * .9 / la), 3)
        k = np.arange(n) + .5
        y = 1 - 2 * k / n * .96
        a = k * GA + r.random() * 6
        d = np.stack([np.sqrt(np.maximum(1 - y * y, 0)) * np.cos(a), y, np.sqrt(np.maximum(1 - y * y, 0)) * np.sin(a)], 1)
        d = nz(d + r.normal(size=d.shape) * .12)
        P = c + d * rad * (csc - .02 + .10 * r.random((n, 1)))
        if cull:
            ok = ~inside(P + d * size * .25, i, .88)
            d, P, n = d[ok], P[ok], int(ok.sum())
            if n == 0:
                continue
        tg = nz(np.cross(d, r.normal(size=d.shape)))
        D = nz(tg * .9 + d * (.28 + .42 * r.random((n, 1))) + np.array([0, up_, 0]))
        nn = nz(nz(d / rad) * .62 + nz(P - cen) * .55)
        sh = lerp(1 - top, 1 + top * .5, np.clip((P[:, 1] - lo) / (hi - lo) * .55 + (d[:, 1] * .5 + .5) * .45, 0, 1))
        leaves(K, P - D * size * .35, D, nn, size, pal, shape, seed * 31 + i, wind, sh, layer=layer)


def trunk(K, P, r0, r1, seg=7, tint='#ffffff', layer=BARK, flare=1.5, wind=0.):
    P = np.asarray(P, float)
    t = np.linspace(0, 1, len(P))
    rr = lerp(r0, r1, t ** .8) * (1 + (flare - 1) * np.exp(-t * 9))
    L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    m = tube(P, rr, seg, up=(0, 0, 1))
    K.add(m, layer, tint, 75, uv='st', scale=(max(round(2 * np.pi * r0 / SCALE[layer]), 1), L / SCALE[layer]), wind=wind)


def egg(n, h, rad, seed, yb=.0, pw=1., jit=.25, br=1.2):
    """blob centres filling an egg of half height h"""
    r = np.random.default_rng(seed)
    out = []
    for i in range(n):
        y = 1 - 2 * (i + .5) / n
        a = i * GA + r.random() * .5
        s = np.sqrt(max(1 - abs(y) ** (2.2 if y > 0 else 3.5), 0)) * (.70 + .30 * r.random())
        out.append(((np.cos(a) * s * rad + (r.random() - .5) * jit, yb + (y + 1) * h, np.sin(a) * s * rad + (r.random() - .5) * jit), br * (.85 + .35 * r.random()) * np.array([1, .82, 1])))
    return out


def branches(K, base, blobs, r, seg=5, k=6, tint='#ffffff'):
    idx = np.linspace(0, len(blobs) - 1, min(k, len(blobs))).astype(int)
    for i in idx:
        c = np.asarray(blobs[i][0])
        m = lerp(base, c, .5) + [0, -.35, 0]
        trunk(K, spline([base, m, c], 4), r, r * .35, seg, tint, flare=1.)


def tree(kind, seed=0, q=0):
    K = Kit()
    LY = WHITE if q == 2 else dict(ginkgo=FAN, maple=STAR, maple2=STAR, pine=NEEDLE).get(kind, LEAF)
    r = np.random.default_rng(seed * 101 + 5)
    j = lambda a: (r.random() - .5) * 2 * a
    P = dict(ginkgo=(['#f6cf45', '#f2bd34', '#fbe07a'], '#c98a24', 'fan', 7.4, .28), maple=(['#dd4530', '#ec6a34', '#c9322c'], '#8e2424', 'star', 5.2, .24), maple2=(['#f08a34', '#f6ab45', '#e56a2c'], '#a5481f', 'star', 5.4, .24),
             zelk=(['#74b348', '#93c653', '#5c9f45'], '#35683a', 'sprig', 6.4, .30), pine=(['#3f8454', '#56995c', '#2f6f4d'], '#1f4a3a', 'needle', 7.2, .24), plum=(['#f7a9bf', '#fbc9d6', '#ef8bab'], '#b85a80', 'sprig', 4.0, .16),
             poplar=(['#d7dc7a', '#eef0b0', '#b9c768'], '#8a9a4c', 'sprig', 8.2, .13), willow=(['#a9cf6a', '#c5de84', '#8fbd5c'], '#5c8a48', 'sprig', 5.2, .28), persimmon=(['#d98a3a', '#e8a64a', '#b9b04a'], '#8a5a2c', 'sprig', 4.6, .17))[kind]
    pal, core, shape, H, r0 = P
    seg = (8, 5, 3)[q]
    if kind == 'pine':
        a = r.random() * 6.28
        w = [(0, -.3, 0), (.10, 1.4, .1), (.75 * np.cos(a), 2.9, .75 * np.sin(a)), (.25 * np.cos(a + 2), 4.5, .4 * np.sin(a + 2)), (.9 * np.cos(a + .6), 6.0, .7 * np.sin(a + .6)), (.7 * np.cos(a), 7.0, .5 * np.sin(a))]
        S_ = spline(w, 5 if q == 0 else 2)
        trunk(K, S_ if q < 2 else np.array(w)[[0, 3, 5]], r0 * 1.15, .10, seg, '#d08a62')
        bl = []
        for i, (y, d, s) in enumerate(((3.1, 1.7, 1.15), (3.9, 1.9, 1.35), (4.6, 1.5, 1.25), (5.2, 1.7, 1.2), (5.9, 1.2, 1.15), (6.6, 1.0, 1.05), (7.2, .3, 1.25), (4.3, .4, 1.0))):
            b = a + i * 2.3 + j(.3)
            c = np.array([np.cos(b) * d, y + j(.15), np.sin(b) * d]) + S_[np.abs(S_[:, 1] - y).argmin()] * [1, 0, 1]
            bl.append((c, np.array([s, s * .36, s]) * (1.05 + j(.12))))
            if q < 2:
                s0 = S_[np.abs(S_[:, 1] - y + .55).argmin()]
                trunk(K, spline([s0, lerp(s0, c, .55) + [0, -.05, 0], c - [0, .12, 0]], 3), .085, .035, 4, '#d08a62', flare=1.)
        if q == 0:
            foliage(K, bl, .80, .62, pal + ['#6aa862'], core, 'spray', seed, centre=(0, 2.5, 0), wind=.22, top=.24, cs=1, up_=.55, csc=.90, layer=LY)
        else:
            foliage(K, bl, (0, .92, 1.6)[q], (0, .34, .14)[q], pal, '#3b7a50', 'sprig', seed, centre=(0, 2.5, 0), wind=.2, cs=0, up_=.45, csc=.95, layer=LY)
        return K
    lean = np.array([j(.35), 0, j(.35)])
    top_ = np.array([0, H * .55, 0]) + lean
    if kind == 'ginkgo':
        bl = egg((22, 13, 6)[q], 3.6, 2.15, seed, 2.7, br=(1.32, 1.58, 2.05)[q])
        w = [(0, -.3, 0), lean * .3 + [0, 2.0, 0], lean + [0, 4.4, 0], lean + [0, 8.2, 0]]
    elif kind in ('maple', 'maple2'):
        bl = [(np.array([np.cos(a) * d, y + j(.2), np.sin(a) * d]), np.array([s, s * .58, s])) for a, d, y, s in [(i * 2.4 + r.random() * .3, 2.35 - .32 * (i // 4) + j(.2), 3.0 + .62 * (i // 4) + .35 * (i % 2), 1.38 + j(.14)) for i in range((15, 10, 6)[q])]]
        bl += [((0, (5.3, 5.2, 4.3)[q], 0), np.array([1.5, .9, 1.5]) * (1, 1.1, 1.5)[q])]
        bl = [(c, b * (1, 1.05, 1.25)[q]) for c, b in bl]
        w = [(0, -.3, 0), lean * .4 + [0, 1.3, 0], lean + [0, 2.7, 0], lean + [0, 4.6, 0]]
    elif kind == 'zelk':
        bl = [(np.array([np.cos(a) * d, y + j(.25), np.sin(a) * d]), np.array([s, s * .72, s])) for a, d, y, s in [(i * GA, 2.75 * ((i + .6) / (17, 11, 6)[q]) ** .5, 6.7 - 2.7 * ((i + .6) / (17, 11, 6)[q]) ** 1.2, (1.5, 1.7, 2.1)[q] + j(.15)) for i in range((17, 11, 6)[q])]]
        w = [(0, -.3, 0), lean * .3 + [0, 1.5, 0], lean + [0, 3.2, 0], lean + [0, 5.2, 0]]
    elif kind == 'plum':
        bl = [(np.array([np.cos(a) * d, y + j(.2), np.sin(a) * d]), np.array([s, s * .68, s])) for a, d, y, s in [(i * GA, 1.95 * ((i + .6) / (14, 9, 5)[q]) ** .5, 4.3 - 1.5 * ((i + .6) / (14, 9, 5)[q]), (1.06, 1.2, 1.55)[q] + j(.12)) for i in range((14, 9, 5)[q])]]
        a = r.random() * 6.28
        w = [(0, -.3, 0), (.25 * np.cos(a), .9, .25 * np.sin(a)), (-.15, 2.0, .1), (.1, 3.3, 0)]
    elif kind == 'poplar':
        bl = egg((17, 10, 5)[q], 3.7, 1.15, seed, 1.9, br=(.98, 1.2, 1.6)[q])
        w = [(0, -.3, 0), lean * .3 + [0, 2.0, 0], lean * .8 + [0, 5, 0], lean + [0, 8.6, 0]]
    elif kind == 'persimmon':
        bl = [(np.array([np.cos(a) * d, y + j(.2), np.sin(a) * d]), np.array([s, s * .7, s])) for a, d, y, s in [(i * GA, 1.9 * ((i + .6) / 13) ** .5, 4.4 - 1.5 * ((i + .6) / 13), .82 + j(.12)) for i in range((13, 9, 5)[q])]]
        w = [(0, -.3, 0), lean * .3 + [0, 1.2, 0], lean + [0, 2.4, 0], lean + [0, 4., 0]]
    elif kind == 'willow':
        bl = [(np.array([np.cos(a) * d, y + j(.2), np.sin(a) * d]), np.array([s, s * .62, s])) for a, d, y, s in [(i * GA, 2.0 * ((i + .6) / 13) ** .5, 5.3 - 1.0 * ((i + .6) / 13), 1.25 + j(.12)) for i in range((12, 8, 5)[q])]]
        w = [(0, -.3, 0), lean * .4 + [0, 1.5, 0], lean + [0, 3.0, 0], lean + [0, 5.0, 0]]
        n = (64, 30, 12)[q]
        for i in range(n):
            a, d = i * GA, 1.3 + 1.6 * r.random()
            y0, L = 5.2 - .28 * d ** 1.6 + j(.2), 2.0 + r.random() * 1.5
            m = (11, 5, 2)[q]
            t = (np.arange(m) + .3) / m
            pp = np.stack([np.cos(a) * (d + .38 * np.sqrt(t)), y0 - t * L, np.sin(a) * (d + .38 * np.sqrt(t))], 1)
            nn = nz(np.array([np.cos(a), .35, np.sin(a)]))[None].repeat(m, 0)
            dd = nz(np.array([0, -1, 0]) + nn * .12 + r.normal(size=(m, 3)) * .22)
            leaves(K, pp, dd, nn, (.42, .75, 1.7)[q], pal, 'thin' if q < 2 else 'leaf', seed * 77 + i, wind=.45 + t * .55, shade=lerp(1.0, .86, t))
    trunk(K, spline(w, 4 if q == 0 else 2) if q < 2 else np.array(w)[[0, 2, 3]], r0, r0 * .30, seg, dict(poplar='#efe9dc', plum='#8f7466', maple='#b79a86', maple2='#b79a86', persimmon='#9b8474').get(kind, '#ffffff'))
    if q < 2:
        branches(K, np.array(w[2], float), bl, r0 * .5, 5 if q == 0 else 3, (9, 5)[q], '#d9c4b2')
    base = dict(ginkgo=.62, maple=.60, maple2=.60, zelk=.66, plum=.44, poplar=.50, persimmon=.54, willow=.62)[kind]
    foliage(K, bl, base * (1, 1.55, 2.3)[q], (.62, .34, .13)[q], pal, core, shape, seed, wind=.5, cs=1 if q == 0 else 0, csc=(.86, .94, 1.0)[q], layer=LY)
    if kind == 'persimmon' and q < 2:
        for i in range(26 if q == 0 else 9):
            c, rd = bl[i % len(bl)]
            d = nz(r.normal(size=3) * [1, .5, 1] - [0, .55, 0])
            K.add(sphere(np.asarray(c) + d * rd * .98, .115, 7, 5, scale=(1, .8, 1)), WHITE, '#f2742c', 60, coll=False, wind=.4)
    return K


def bamboo(seed=0, q=0):
    """clump of canes"""
    K = Kit()
    r = np.random.default_rng(seed + 900)
    n = (7, 6, 4)[q]
    for i in range(n):
        a, d = i * GA, .25 + 1.15 * (i / n) ** .5
        x, z = np.cos(a) * d, np.sin(a) * d
        h = 9.5 + r.random() * 4
        b = r.random() * 6.28
        lean = np.array([np.cos(b), 0, np.sin(b)]) * (.8 + r.random() * 1.1)
        t = np.linspace(0, 1, (9, 5, 3)[q])
        P = np.array([x, -.2, z]) + np.outer(t, [0, h, 0]) + np.outer(t ** 2.6, lean) - np.outer(t ** 5, [0, .7, 0])
        c = ['#6fae52', '#86bb58', '#5c9f55', '#a3b85a'][r.integers(0, 4)]
        rr = .065 * (.8 + .4 * r.random())
        m = tube(P, lerp(rr, rr * .35, t), (6, 4, 3)[q], up=(0, 0, 1), cap=False)
        K.add(m, WHITE, c, 90, wind=np.repeat(t ** 2, len(m.v) // len(t)) * .55, shade=np.repeat(lerp(.72, 1.1, t), len(m.v) // len(t)), coll=True)
        if q == 0:
            for k in range(1, 13):
                u = k / 14
                p = np.array([np.interp(u, t, P[:, w]) for w in range(3)])
                K.add(cyl(rr * 1.18 * (1 - .6 * u), rr * 1.18 * (1 - .6 * u), .028, 6, *p, cap=False), WHITE, '#cfe0a0', 60, wind=u * u * .55, coll=False)
        m_ = (15, 8, 3)[q]
        for k in range(m_):
            u = .40 + .60 * (k + r.random()) / m_
            p = np.array([np.interp(u, t, P[:, w]) for w in range(3)])
            a2 = r.random() * 6.28
            out = np.array([np.cos(a2), .12, np.sin(a2)])
            L = (.55 + .8 * r.random()) * (1.25 - u * .5)
            nl = (9, 5, 3)[q]
            s = r.random(nl)
            pp = p + out * (L * (.25 + .75 * s))[:, None] + r.normal(size=(nl, 3)) * .10
            dd = nz(out * .8 + np.array([0, -.45, 0]) + r.normal(size=(nl, 3)) * .45)
            nn = nz(np.array([x, 0, z]) * .15 + out * .8 + [0, .75, 0])[None].repeat(nl, 0)
            leaves(K, pp, dd, nn, (.50, .82, 2.0)[q], ['#5fae5a', '#7cc064', '#4a9a58', '#a8cf6a'], 'thin' if q < 2 else 'leaf', seed * 57 + i * 20 + k, wind=.35 + .45 * u, shade=np.full(nl, lerp(.80, 1.12, u)))
    return K


def bush(kind='green', seed=0, q=0):
    K = Kit()
    r = np.random.default_rng(seed + 300)
    pal, core = dict(green=(['#6fb04a', '#8cc255', '#589c48'], '#2f6238'), azalea=(['#7fb04a', '#639c46'], '#39683a'), red=(['#d9562f', '#ec8138', '#b93f2a'], '#7d2c22'), blue=(['#5f9a6a', '#78ad72'], '#30594a'), dry=(['#cdbf74', '#e2d694', '#b5a55c'], '#8a7a40'))[kind]
    bl = [(np.array([np.cos(i * 2.4) * .45 * (i > 0), .42 - .10 * (i > 0), np.sin(i * 2.4) * .45 * (i > 0)]), np.array([1, .78, 1]) * (.62 + .10 * r.random())) for i in range((4, 3, 2)[q])]
    foliage(K, bl, (.36, .52, .75)[q], (.75, .4, .4)[q], pal, core, 'sprig', seed, centre=(0, -.3, 0), wind=.28, cs=1 if q == 0 else 0, csc=.90, layer=LEAF)
    if kind in ('azalea', 'blue') and q < 2:
        c = ['#f28ab4', '#fbb8cf', '#e86a9e'] if kind == 'azalea' else ['#8aa9f0', '#b9cbfa', '#c9b0f2']
        n = (26, 8)[q]
        d = nz(r.normal(size=(n, 3)) * [1, .6, 1] + [0, .55, 0])
        for i in range(n):
            b = bl[i % len(bl)]
            p = b[0] + d[i] * b[1] * 1.0
            u = nz(np.cross(d[i], r.normal(size=3)))
            w = np.cross(d[i], u)
            a = np.linspace(0, 2 * np.pi, 6)[:-1]
            leaves(K, np.repeat(p[None], 5, 0), np.cos(a)[:, None] * u + np.sin(a)[:, None] * w + d[i] * .25, np.repeat(d[i][None], 5, 0), .12, [c[i % 3]], 'leaf', i, wind=.28, tip=.12, root=-.05)
    return K


def giant_ginkgo(q=0):
    K = Kit()
    r = np.random.default_rng(77)
    w = [(0, -.6, 0), (.15, 2.5, .1), (-.2, 6, .2), (.1, 9.5, 0), (0, 15, 0)]
    trunk(K, spline(w, 6 if q == 0 else 3), 1.35, .45, (16, 9, 5)[q], flare=1.55)
    for i in range((9, 6, 0)[q]):          # roots
        a = i / 9 * 2 * np.pi + .2
        d = np.array([np.cos(a), 0, np.sin(a)])
        trunk(K, spline([d * 1.0 + [0, 1.0, 0], d * 2.1 + [0, .32, 0], d * (3.2 + r.random()) + [0, -.25, 0]], 4), .34, .10, 6, flare=1.)
    bl = []
    N_ = (54, 34, 14)[q]
    for i in range(N_):
        u = (i + .5) / N_
        y = 8.2 + 13.5 * u
        R = 8.2 * np.sqrt(max(1 - (u * 1.02) ** 2.2, 0)) * (.55 + .45 * r.random()) + .5
        a = i * GA
        s = (2.35, 2.75, 4.0)[q] * (.9 + .25 * r.random()) * (1 - .25 * u)
        bl.append((np.array([np.cos(a) * R, y, np.sin(a) * R]), np.array([s, s * .72, s])))
    for i in range(0, N_, (3, 5, 99)[q]):
        c = bl[i][0]
        b = np.array([0, max(c[1] * .62, 5.), 0])
        trunk(K, spline([b, lerp(b, c, .5) + [0, -.5, 0], c], 5), .46 * (1 - i / N_ * .6), .12, (7, 4, 3)[q], flare=1.)
    foliage(K, bl, (1.05, 1.7, 2.6)[q], (.62, .36, .16)[q], ['#f8d24a', '#f3bf36', '#fde283'], '#cf9226', 'fan', 7, centre=(0, 9, 0), wind=.35, cs=1 if q < 2 else 0, csc=.86 if q == 0 else .94, layer=FAN if q < 2 else WHITE)
    # sacred rope with paper strips
    a = np.linspace(0, 2 * np.pi, 25)
    if q < 2:
        K.add(tube(np.stack([np.cos(a) * 1.52, 2.4 + .08 * np.sin(a * 6), np.sin(a) * 1.52], 1), .09, 6, up=(0, 1, 0), cap=False), THATCH, '#ffffff', 60, coll=False)
        for i in range(14):
            b = i / 14 * 2 * np.pi
            c = ['#f7f4ea', '#d8432f', '#3f9a78', '#f2c23c', '#3b62b8'][i % 5]
            for fl in (0, 1):
                m = quad((-.11, -.75, 0), (.11, -.75, 0), (.11, 0, 0), (-.11, 0, 0))
                K.add((m[0], m[1][:, ::-1] if fl else m[1]), CLOTH, c, 0, xf=T(np.cos(b) * 1.62, 2.38, np.sin(b) * 1.62, 90 - np.degrees(b)), wind=np.array([1, 1, 0, 0.]) * .8, coll=False)
    return K


def reeds(seed=0, q=0):
    K = Kit()
    r = np.random.default_rng(seed + 40)
    n = (16, 8, 4)[q]
    for i in range(n):
        x, z = r.normal(size=2) * .35
        h = 1.3 + r.random() * .9
        d = nz(np.array([r.normal() * .22, 1, r.normal() * .22]))
        nn = nz(np.array([[x * .5, 1., z * .5]]))
        leaves(K, np.array([[x, -.1, z]]), d[None], nn, h, ['#86b060', '#a8c070', '#6f9f5a'], 'thin' if q else 'thin', seed * 9 + i, wind=.8)
        if i % 3 == 0 and q < 2:
            K.add(tube(np.array([(x, 0, z), (x, h * 1.02, z)]) + 0., .012, 3, up=(0, 0, 1)), WHITE, '#9db56a', 60, wind=.5, coll=False)
            K.add(cyl(.045, .045, .26, 5, x, h * 1.0, z), WHITE, '#8a5a34', 60, wind=.6, coll=False)
    return K


def lotus(seed=0, q=0):
    K = Kit()
    r = np.random.default_rng(seed + 60)
    for i in range((9, 6, 4)[q]):
        a, d = i * GA, .5 * (i + .4) ** .5
        x, z, s = np.cos(a) * d * 1.3, np.sin(a) * d * 1.3, .42 + r.random() * .25
        b = np.linspace(.18, 2 * np.pi - .18, (12, 8, 6)[q]) + r.random() * 6
        v = np.vstack([[(x, .03, z)], np.stack([x + np.cos(b) * s, np.full(len(b), .045 + .02 * (i % 3)), z + np.sin(b) * s], 1)])
        f = np.array([(0, k + 2, k + 1) for k in range(len(b) - 1)])
        K.add((v, f), WHITE, ['#5fae6a', '#7bbf70', '#4d9c66'][i % 3], 0, coll=False, shade=np.r_[.78, np.ones(len(b))])
    if q < 2:
        for i in range(3 if q == 0 else 2):
            a = i * 2.1 + r.random()
            p = np.array([np.cos(a) * .8, .42 + .12 * i, np.sin(a) * .8])
            K.add(tube(np.array([p * [1, -.3, 1], p]), .015, 3, up=(0, 0, 1)), WHITE, '#6fae62', 60, coll=False, wind=.1)
            for ring, (nn_, el, s) in enumerate(((8, .35, .24), (7, .85, .21), (5, 1.25, .16))):
                b = np.arange(nn_) / nn_ * 2 * np.pi + ring * .4
                dd = np.stack([np.cos(b) * np.cos(el), np.full(nn_, np.sin(el)), np.sin(b) * np.cos(el)], 1)
                leaves(K, np.repeat(p[None], nn_, 0), dd, nz(dd * .6 + [0, .6, 0]), s, ['#fbd0de', '#f7a9c4', '#fde6ee'], 'leaf', seed + ring + i * 5, wind=.1, tip=-.10, root=.10)
            K.add(cyl(.03, .045, .06, 7, *p), WHITE, '#f2d04a', 40, coll=False, wind=.1)
    return K


def mushrooms(seed=0, q=0):
    K = Kit()
    r = np.random.default_rng(seed + 80)
    for i in range((6, 4, 2)[q]):
        a, d = i * GA, .10 + .13 * i ** .7
        s = .8 + r.random() * .8
        xf = T(np.cos(a) * d, 0, np.sin(a) * d, r.random() * 360, s, r.normal() * 6)
        K.add(cyl(.030, .022, .16, 6), WHITE, '#f7ecd6', 60, xf=xf, coll=False)
        K.add(lath([(0, .245), (.05, .235), (.095, .195), (.105, .15), (0, .165)], 9 if q == 0 else 6), WHITE, ['#e0563a', '#f0a13c', '#7fb8d8'][seed % 3], 60, xf=xf, coll=False)
    return K


def flower(kind=0):
    """single low flower for the scattered field"""
    K = Kit()
    c = [('#fdf6e8', '#f4c33a'), ('#f6b73c', '#c96a24'), ('#c49af0', '#f6e27a'), ('#f38aa8', '#f7e6a0')][kind]
    h = .30
    leaves(K, np.zeros((3, 3)), np.array([(.35, 1, 0), (-.3, 1, .25), (0, 1, -.4)]), np.array([(0, 1, 0)] * 3, float), .22, ['#6fae4c'], 'thin', kind, wind=.4)
    K.add(tube(np.array([(0, -.05, 0), (.01, h, 0)]), .008, 3, up=(0, 0, 1), cap=False), WHITE, '#7fb35a', 60, wind=np.r_[0, 0, 0, 1, 1, 1] * 1. if False else .5, coll=False)
    n = 6
    a = np.arange(n) / n * 2 * np.pi
    leaves(K, np.repeat([[.01, h, 0]], n, 0), np.stack([np.cos(a), np.full(n, .35), np.sin(a)], 1), np.repeat([[0, 1., 0]], n, 0), .10, [c[0]], 'leaf', kind + 9, wind=.6, tip=.05, root=-.12)
    K.add(cyl(.020, .012, .022, 5, .01, h, 0), WHITE, c[1], 40, wind=.6, coll=False)
    return K
