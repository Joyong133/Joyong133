"""Trees of the cold land: firs with snow on every bough, trees white with rime, golden birches, berries. Importing this module makes them known to the baker."""
import flora as F
from flora import *

SN, SN2 = '#f6f9ff', '#e6eefb'                 # snow on leaves (layer WHITE; wind above .2 lets it go out of the way together with the crown)
WIND = .215


def half_dome(c, rad, seed=0, sub=1, skirt=-.12, rough=.10):
    """a cushion of snow"""
    r = np.random.default_rng(seed)
    v, f = ico(sub)
    f = f[(v[f][:, :, 1] > skirt - .25).all(1)]
    w = v.copy()
    low = w[:, 1] <= skirt
    w[:, 1] = np.maximum(w[:, 1], skirt)
    w[low, 1] += -.34 * r.random(low.sum()) + .02                       # the rim hangs over, here more, there less
    w[low] *= .86 + .22 * r.random((low.sum(), 1)) * [1, 0, 1] + [0, .14, 0]
    k = 1 + (r.random((len(v), 1)) - .5) * rough * 2
    return np.asarray(c) + w * rad * np.where(low[:, None], 1., k), f, nz(v * [1, 1.5, 1] + [0, .35, 0])


def cap(K, c, rad, seed=0, sub=1, col=SN, wind=WIND, **k):
    v, f, n = half_dome(c, rad, seed, sub, **k)
    lo, hi = v[:, 1].min(), v[:, 1].max()
    K.add((v, f), WHITE, hexc(SN2) + (hexc(col) - hexc(SN2)) * np.clip((v[:, 1:2] - lo) / max(hi - lo, .01) * 1.5, 0, 1), 180, uv=np.zeros((len(v), 2)), n=n, wind=wind, coll=False)


def bough(K, root, d, L, droop, w, h, q, pal, k, lift=.16):
    """one bough of a fir: two halves of a painted branch that hang from the rib, a paw of snow on top"""
    d = np.asarray(d, float)
    side = np.array([-d[2], 0, d[0]])
    path = lambda t: root + np.outer(t, d) * L + np.outer(lift * np.sin(np.pi * np.clip(t, 0, 1)) - t ** 1.6, [0, droop, 0])
    m = (3, 2)[q]
    t = np.linspace(0, 1, m)
    Q = path(t)
    col = hexc(pal[k % len(pal)]) / .74 * np.repeat(lerp(.66, 1.14, t), 2)[:, None]
    rib = np.full(m, .50)
    for s in (-1, 1):
        E_ = Q + side * s * L * .47 * np.array([.75, 1., .9])[[0, 1, 2] if m == 3 else [0, 2]][:, None] - [0, L * .20, 0]
        v = np.stack([Q - [0, .03, 0], E_], 1).reshape(-1, 3)
        uv = np.stack([np.repeat(t, 2), np.stack([rib, rib + s * .42], 1).ravel()], 1)
        nn = nz(np.repeat((d * .55 + side * s * .55 + [0, .62, 0])[None], 2 * m, 0))
        f = []
        V, U, C_, N_, W_ = [], [], [], [], []
        for i in range(m - 1):
            e = [2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2]
            b = len(V) * 4
            V.append(v[e]), U.append(uv[e]), C_.append(col[e]), N_.append(nn[e]), W_.append(.12 + .30 * np.repeat(t, 2)[e])
            f += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        V, U, C_, N_, W_ = (np.concatenate(x) for x in (V, U, C_, N_, W_))
        K.add((V, np.array(f)), CARD['fir'], C_, 180, uv=U, n=N_, wind=W_, coll=False, scale=1.)
    # the snow: a thick cushion, broad towards the tip, with a rounded edge that hangs over here and there
    ns, nx = ((.05, .26, .48, .68, .84, .95), (-1, -.80, -.25, .25, .80, 1)) if q == 0 else ((.15, .60, .94), (-1, 0, 1))
    ns, nx = np.array(ns), np.array(nx)
    c = path(ns)
    a, b = len(ns), len(nx)
    g = np.random.default_rng(k * 31 + int(abs(d[0]) * 997))
    ww = w * np.interp(ns, (0, .30, .55, .78, .92, 1), (.20, .68, .96, 1., .72, .3))
    lobe = np.stack([np.interp(np.arange(a), np.arange(0, a + 2, 2)[:(a + 3) // 2], 1 + (g.random((a + 3) // 2) - .5) * .42) for _ in (0, 1)], 1)          # the outline swells and narrows, left and right on their own
    un = np.where(nx[None] < 0, lobe[:, :1], lobe[:, 1:])
    hh = h * np.interp(ns, (0, .35, .7, .9, 1), (.50, .95, 1.15, 1.0, .6))[:, None]
    if q == 0:
        edge = np.abs(nx)[None] > .9
        up_ = np.where(edge, -.42 - .5 * g.random((a, b)), np.where(np.abs(nx)[None] > .5, .62, 1.10) * (1 + (g.random((a, b)) - .5) * .22))
        out = np.where(edge, .93, np.abs(nx)[None])
    else:
        up_, out = 1.10 - 1.30 * nx[None] ** 2, np.abs(nx)[None]
    v = (c[:, None] + side * (np.sign(nx)[None] * out * un * ww[:, None])[..., None] + np.array([0, 1., 0]) * (hh * up_)[..., None]).reshape(-1, 3)
    f = np.array([x for i in range(a - 1) for j in range(b - 1) for x in ((i * b + j, i * b + j + 1, (i + 1) * b + j + 1), (i * b + j, (i + 1) * b + j + 1, (i + 1) * b + j))])
    tip = len(v)
    v = np.vstack([v, c[-1] + d * L * .070 - [0, h * .55, 0]])
    f = np.vstack([f, [(tip - b + j, tip - b + j + 1, tip) for j in range(b - 1)]])
    nx_ = np.r_[np.tile(np.sign(nx) * np.abs(nx) ** 1.6, a), 0]
    n = nz(np.outer(nx_, side) * 1.05 + np.array([0, 1., 0]) * (1 - .75 * np.r_[np.tile(np.abs(nx) > .9, a), 0])[:, None] + d * (np.r_[np.repeat(ns, b), 1.25] ** 4)[:, None] * 1.0)
    e = np.r_[np.tile(np.abs(nx) ** 4, a), .8][:, None]
    K.add((v, f), WHITE, hexc(SN) * (1 - e) + hexc('#d3dff7') * e, 180, uv=np.zeros((len(v), 2)), n=n, wind=WIND + .05 * np.r_[np.repeat(ns, b), 1.], coll=False)


def fir(seed=0, q=0):
    """a slender fir, tier over tier, bent down by the snow"""
    K = Kit()
    r = np.random.default_rng(seed * 61 + 9)
    H, R0, N = ((9.6, 2.55, 9), (13.0, 3.0, 11), (6.6, 2.1, 7))[seed % 3]
    N = N if q == 0 else int(N * .72)
    trunk(K, np.array([(0, -.4, 0), (.05, H * .4, 0), (0, H * .97, 0)]), .25 if seed % 3 else .22, .04, (7, 5)[q], '#a98d7c', flare=1.5)
    pal = ['#3f8270', '#52987c', '#326c60']
    a = 0.
    prev = None
    v, f = [], []
    for i in range(N):
        t = (i + .15) / N
        y = H * (.15 + .80 * t ** .92)
        R = R0 * (1 - t) ** .80 + .22
        m = int(np.clip(round(R * (3.3, 2.5)[q]), 4, (9, 6)[q]))
        a += GA
        for j in range(m):
            b = a + (j + (r.random() - .5) * .25) / m * 2 * np.pi
            d = np.array([np.cos(b), 0, np.sin(b)])
            L = R * (.84 + .34 * r.random())
            u = .80 + .42 * r.random()                          # some boughs have shaken part of their snow off
            bough(K, np.array([0, y + (r.random() - .5) * H * .030, 0]) + d * .05, d, L, L * (.38 - .18 * t + .16 * r.random()) + .05, L * (.25, .31)[q] * min(1., 7.5 / m) * u, (.08 + .060 * L) * u, q, pal, int(r.integers(0, 9)))
        # the dark heart between the boughs
        k = (7, 5)[q]
        c = np.arange(k) / k * 2 * np.pi + a
        o = len(v)
        v += [(np.cos(x) * R * .50, y - R * .34, np.sin(x) * R * .50) for x in c] + [(0, y + H / N * .9, 0)]
        f += [(o + j, o + k, o + (j + 1) % k) for j in range(k)]
    v = np.array(v)
    K.add((v, np.array(f)), NEEDLE, hexc('#2c5f54') * TEXK, 180, n=nz(v * [1, 0, 1] + [1e-5, .5, 0]), wind=.10, coll=False)
    b = np.arange(5) / 5 * 2 * np.pi                                     # the tip under its cap
    v = np.vstack([[(np.cos(x) * .17, H * .955, np.sin(x) * .17) for x in b], [(0, H * .955 + .62, 0)]])
    K.add((v, np.array([(j, 5, (j + 1) % 5) for j in range(5)])), WHITE, SN, 180, uv=np.zeros((6, 2)), n=nz(v * [1, 0, 1] + [1e-5, .4, 0]), wind=WIND, coll=False)
    return K


def snowpine(seed=0, q=0):
    """a red pine whose clouds of needles carry white cushions"""
    K = Kit()
    r = np.random.default_rng(seed * 101 + 5)
    j = lambda a: (r.random() - .5) * 2 * a
    a = r.random() * 6.28
    w = [(0, -.3, 0), (.10, 1.4, .1), (.85 * np.cos(a), 2.9, .85 * np.sin(a)), (.25 * np.cos(a + 2), 4.5, .4 * np.sin(a + 2)), (1.0 * np.cos(a + .6), 6.0, .8 * np.sin(a + .6)), (.7 * np.cos(a), 7.0, .5 * np.sin(a))]
    S_ = spline(w, 30 if q == 0 else 12)
    trunk(K, S_, .29, .10, (8, 5)[q], '#d08a62')
    bl = []
    for i, (y, d, s) in enumerate(((3.1, 1.9, 1.2), (3.9, 2.1, 1.4), (4.7, 1.6, 1.25), (5.3, 1.8, 1.2), (6.0, 1.2, 1.15), (6.7, 1.0, 1.05), (7.3, .3, 1.25))):
        b = a + i * 2.3 + j(.3)
        c = np.array([np.cos(b) * d, y + j(.15), np.sin(b) * d]) + S_[np.abs(S_[:, 1] - y).argmin()] * [1, 0, 1]
        bl.append((c, np.array([s, s * .36, s]) * (1.05 + j(.12))))
        s0 = S_[np.abs(S_[:, 1] - y + .55).argmin()]
        trunk(K, spline([s0, lerp(s0, c, .55) + [0, -.05, 0], c - [0, .12, 0]], 5 if q == 0 else 3), .085, .035, 4, '#d08a62', flare=1.)
    foliage(K, bl, (1.05, 1.45)[q], 0, ['#3a7d5a', '#4f9366', '#2c6850'], '#1d4838', seed=seed, centre=(0, 2.0, 0), wind=.22, top=.26, cs=1 - q, csc=(.78, .88)[q], layer=NEEDLE, card='needle', cd=(2.6, 2.1)[q], bald=.34)
    for i, (c, rad) in enumerate(bl):
        cap(K, c + [0, rad[1] * .50, 0], rad * [.98, .98, .98], seed * 9 + i, 1 - q)
    return K


def birch(seed=0, q=0):
    """white stems, a light crown of small gold leaves"""
    K = Kit()
    r = np.random.default_rng(seed * 83 + 7)
    j = lambda a: (r.random() - .5) * 2 * a
    stems = ((0., 0., 9.6, 1.), (.75, .25, 7.9, .78), (-.45, .70, 6.9, .66))[:(2, 1, 3)[seed % 3]]
    pal = [['#f4c445', '#f9da72', '#e8ab38'], ['#f0b23a', '#f8cd5c', '#dd9430'], ['#f7d35e', '#fbe48e', '#ecb945']][seed % 3]
    for n_, (x, z, H, k) in enumerate(stems):
        o = np.array([x, 0, z])
        lean = nz(o + [1e-3, 0, 0]) * (.9 if n_ else .2) + [j(.3), 0, j(.3)]
        w = np.array([o * .45 + [0, -.3, 0], o * .7 + lean * .15 + [0, H * .30, 0], o + lean * .55 + [0, H * .62, 0], o + lean + [0, H * .97, 0]])
        trunk(K, spline(w, 12 if q == 0 else 6), .165 * k ** .5, .035, (8, 5)[q], '#ffffff', layer=BIRCH, flare=1.35)
        m = (int(13 * k + 1), int(8 * k + 1))[q]
        bl = []
        for i in range(m):
            t = (i + .5) / m
            y = H * (.36 + .62 * t)
            b = i * GA + seed
            d = (1.25 * np.sin(np.pi * (.20 + .74 * t)) ** .8 + .10) * k ** .5
            c = np.array([np.cos(b) * d, y + j(.16), np.sin(b) * d]) + o + lean * t ** 1.3
            s = (.80, 1.02)[q] * (1.02 - .42 * t) * k ** .35 * (.75 + .5 * r.random())
            bl.append((c, np.array([s, s * .62, s])))
            if i % (2, 3)[q] == 0:
                p = lerp(w[1], w[3], np.clip(t * .95 - .10, 0, 1))
                trunk(K, np.array([p, lerp(p, c, .6) + [0, .12, 0], c]), .045, .014, 3, '#efeaf0', layer=BIRCH, flare=1.)
        foliage(K, bl, (1.10, 1.46)[q], 0, pal, '#c08a2c', seed=seed * 5 + n_, centre=o + [0, H * .40, 0], wind=.50, cs=0, csc=(.46, .66)[q], layer=LEAF, card='birch', cd=(2.5, 2.1)[q], top=.30, puff=.42)
    return K


def rimed(seed=0, q=0):
    """a broad tree with a coat of frost: white filigree on dark wood"""
    K = Kit()
    r = np.random.default_rng(seed * 47 + 29)
    j = lambda a: (r.random() - .5) * 2 * a
    n = (19, 12)[q]
    H, W_ = (5.6, 6.6, 4.6)[seed % 3], (2.7, 2.5, 2.2)[seed % 3]
    bl = [(np.array([np.cos(i * GA) * W_ * ((i + .5) / n) ** .5, H - .40 * H * ((i + .6) / n) ** 1.4 + j(.25), np.sin(i * GA) * W_ * ((i + .5) / n) ** .5]), np.array([1, .76, 1]) * ((1.05, 1.28)[q] + j(.16))) for i in range(n)]
    a = r.random() * 6.28
    w = np.array([(0, -.3, 0), (.20 * np.cos(a), H * .18, .20 * np.sin(a)), (-.15, H * .38, .1), (.1, H * .72, 0)])
    trunk(K, spline(w, 9 if q == 0 else 5), .25, .09, (8, 5)[q], '#8f8796')
    for i in range(0, n, (1, 2)[q]):                                       # every branch is seen through the frost: dark below, white along the top
        c = bl[i][0]
        b = lerp(w[1], w[3], .30 + .55 * (1 - i / n))
        p = spline([b, lerp(b, c, .55) + [j(.2), .10, j(.2)], c + [0, .25, 0]], 4 if q == 0 else 3)
        trunk(K, p, .085 * (1 - .3 * i / n), .020, 4, '#a9a3b4', flare=1.)
        if q == 0:
            t = nz(np.gradient(p, axis=0))
            sd = nz(np.cross(t, [0, 1, 0]))
            e = np.linspace(.060, .030, len(p))[:, None]
            v = np.vstack([p + sd * e + [0, .030, 0], p + [0, .100, 0], p - sd * e + [0, .030, 0]])
            m = len(p)
            f = np.array([x for s in (0, 1) for k in range(m - 1) for x in ((s * m + k, (s + 1) * m + k, (s + 1) * m + k + 1), (s * m + k, (s + 1) * m + k + 1, s * m + k + 1))])
            K.add((v, f), WHITE, SN, 180, uv=np.zeros((len(v), 2)), n=np.tile([[0, 1., 0]], (len(v), 1)), wind=WIND, coll=False)
    pal = [['#cfe0ff', '#b6cefb', '#e6efff'], ['#c6dcff', '#b0cafa', '#deebff'], ['#d3daff', '#bcc8fb', '#e8ecff']][seed % 3]
    foliage(K, bl, (1.14, 1.50)[q], 0, pal, '#a9bde6', seed=seed, wind=.24, cs=0, csc=(.40, .62)[q], layer=WHITE, card='frost', cd=(2.5, 2.1)[q], top=.20, puff=.55)
    return K


def berries(seed=0, q=0):
    """a bare bush full of red berries that looks out of its snow"""
    K = Kit()
    r = np.random.default_rng(seed + 510)
    n = (17, 8)[q]
    d = nz(np.stack([np.cos(np.arange(n) * GA), .55 + 1.1 * (1 - np.arange(n) / n), np.sin(np.arange(n) * GA)], 1))
    P = d * np.array([.72, .86, .72]) * (.82 + .3 * r.random((n, 1))) + [0, .10, 0]
    for p in P[:(9, 4)[q]]:
        trunk(K, np.array([(0, -.1, 0), p * [.55, .6, .55], p]), .022, .008, 3, '#8a6a62', flare=1.)
    col = [['#d8282e', '#ec4a3c', '#a91f2c', '#c5222e'], ['#e0402e', '#f2683e', '#b02c28', '#cf3029']][seed % 2]
    cards(K, P, d, (.50, .76)[q], col, 'berry', seed + 5, wind=.28, tilt=.10, dome=0., field=lambda v: (nz(v - [0, -.25, 0]), lerp(.50, 1.14, np.clip(v[:, 1] * .9 + .25 * np.hypot(v[:, 0], v[:, 2]), 0, 1))))
    cap(K, (0, -.10, 0), np.array([.86, .42, .86]), seed, 1 - q, wind=0., rough=.16)
    for i in range((5, 2)[q]):
        cap(K, P[i * 2 + 1] + [0, .07, 0], np.array([.19, .15, .17]) * (1. + .5 * r.random()), seed * 7 + i, 1 - q, wind=.28, rough=.10)
    return K


def dwarf(seed=0, q=0):
    """creeping pine, half buried"""
    K = Kit()
    r = np.random.default_rng(seed + 620)
    bl = [(np.array([np.cos(i * 2.4 + seed) * .55 * (i > 0), .34 - .05 * (i > 0), np.sin(i * 2.4 + seed) * .55 * (i > 0)]), np.array([1, .58, 1]) * (.66 + .14 * r.random())) for i in range((4, 3)[q])]
    foliage(K, bl, (1.25, 1.6)[q], 0, ['#3f8466', '#549a72', '#327058'], '#1f4c40', seed=seed, centre=(0, -.3, 0), wind=.20, cs=1 - q, csc=.80, layer=NEEDLE, card='needle', cd=(2.6, 2.0)[q], top=.26, bald=.30)
    for i, (c, rad) in enumerate(bl):
        cap(K, c + [0, rad[1] * .30, 0], rad * [.98, .96, .98], seed * 5 + i, 1 - q)
    return K


def plumes(seed=0, q=0):
    """silver grass of last autumn, standing in the snow"""
    K = Kit()
    r = np.random.default_rng(seed + 730)
    n = (17, 9)[q]
    for i in range(n):
        x, z = r.normal(size=2) * .36
        h = .95 + r.random() * .75
        lean = np.array([.28 + r.normal() * .10, 0, .14 + r.normal() * .10])
        d = nz(np.array([0, 1, 0]) + lean * .6 + [r.normal() * .14, 0, r.normal() * .14])
        nn = nz(np.array([[x * .6 - .2, .9, z * .6 + .2]]))
        for k in range(1 if q else 2):                                              # blades: narrow, bent over
            g = nz(d + [r.normal() * .22, 0, r.normal() * .22])
            sd = nz(np.cross(g, [r.normal(), 0, r.normal()])) * (.055 if q else .032)
            t = np.array([0, .55, 1.])
            L = h * (1.0 - .25 * k) * (1.1 if k == 0 else .8)
            c = np.array([x, -.1, z]) + np.outer(t, g) * L + np.outer(t ** 2, lean * .8 - [0, .22, 0]) * L * .5
            v = np.vstack([c[0] - sd, c[0] + sd, c[1] - sd * .8, c[1] + sd * .8, c[2]])
            f = np.array([(0, 1, 3), (0, 3, 2), (2, 3, 4)])
            K.add((v, f), WHITE, hexc(['#dcc795', '#ead9ac', '#d0b67e'][i % 3]) * np.array([.86, .86, 1., 1., 1.10])[:, None], 180, uv=np.zeros((5, 2)), n=np.repeat(nn, 5, 0), wind=np.array([0, 0, .4, .4, .9]), coll=False)
        if i % 2 == 0:                                                              # the silky head leans over: two crossed strips of two pieces
            e = np.array([x, 0, z]) + d * h * .90
            L = (.62, .74)[q] * (.75 + .5 * r.random())
            g0, g1 = nz(d + lean * .5), nz(d * .8 + lean * 1.9 - [0, .30, 0])
            m = e + g0 * L * .45
            for k in range(1 if q else 2):
                sd = nz(np.cross(g0, [lean[2], 0, -lean[0]] if k == 0 else [lean[0], 0, lean[2]])) * L * .27
                P = [e, m, m + g1 * L * .55]
                v = np.array([p_ + s_ * sd for p_ in P for s_ in (-1, 1)])
                c = hexc(['#fff6e0', '#fdeed0', '#f6e6d8'][i // 2 % 3]) / .74
                K.add((v, np.array([(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)])), CARD['plume'], c * np.array([.86, .86, 1., 1., 1.12, 1.12])[:, None], 180, uv=np.array([(u_, w_) for u_ in (0, .45, 1) for w_ in (.24, .76)]), n=np.repeat(nn, 6, 0), wind=np.array([.45, .45, .75, .75, 1.15, 1.15]), coll=False, scale=1.)
    cap(K, (0, -.14, 0), np.array([.62, .26, .62]), seed, 0, wind=0., rough=.2)
    return K


def yew(q=0):
    """주목: a thousand years alive, a thousand years dead. Half of it is silver driftwood, half still green"""
    K = Kit()
    r = np.random.default_rng(404)
    w = np.array([(0, -.8, 0), (.35, 1.6, -.1), (-.25, 3.6, .35), (.55, 5.6, .9), (1.9, 7.6, 1.3), (2.6, 9.6, 1.0)])
    for i, (a, rr) in enumerate(((0, 1.0), (2.1, .74), (4.2, .80))):                         # three strands wound around each other
        t = np.linspace(0, 1, 26 if q == 0 else 9)
        c = spline(w, len(t))
        g = a + t * 4.4
        P = c + np.stack([np.cos(g), 0 * g, np.sin(g)], 1) * (.52 * (1 - .75 * t))[:, None]
        trunk(K, P, rr, .17, (10, 6)[q], ['#b98b76', '#c9a08a', '#d8d0d6'][i], flare=1.5, layer=(BARK, BARK, BIRCH)[i])
    for i in range((9, 6)[q]):
        a = i / 9 * 2 * np.pi + .3
        d = np.array([np.cos(a), 0, np.sin(a)])
        trunk(K, spline([d * .8 + [0, .9, 0], d * 1.9 + [0, .28, 0], d * (2.9 + r.random() * 1.1) + [0, -.25, 0]], 5), .30, .08, 6, '#b98b76', flare=1.)
    for a, y0, L, e, R_ in ((2.9, 4.2, 6.4, .62, .34), (3.8, 5.6, 6.6, .98, .32), (2.2, 7.0, 6.2, 1.15, .28), (4.9, 8.6, 5.8, 1.36, .24), (3.3, 2.6, 3.4, .25, .22)):   # the dead side: bare silver limbs
        c = spline(w, 40)
        b = c[np.abs(c[:, 1] - y0).argmin()]
        d = np.array([np.cos(a) * np.cos(e), np.sin(e), np.sin(a) * np.cos(e)])
        s = nz(np.cross(d, [0, 1, 0]))
        P = spline([b, b + d * L * .45 + s * .25, b + d * L * .80 - s * .15 + [0, .25, 0], b + d * L + [0, .70, 0]], 8 if q == 0 else 4)
        trunk(K, P, R_, .03, (7, 4)[q], '#dcd6dc', layer=BIRCH, flare=1.)
        for k in (.40, .58, .78):
            p = P[int(k * (len(P) - 1))]
            z = (1 if .5 < k < .7 else -1) * L * .16
            trunk(K, spline([p, p + d * L * .10 + s * z + [0, .35, 0], p + d * L * .17 + s * z * 1.9 + [0, L * .20, 0]], 5 if q == 0 else 3), R_ * .42, .012, (5, 3)[q], '#dcd6dc', layer=BIRCH, flare=1.)
    bl, N_ = [], (30, 19)[q]
    top = w[-1]
    for i in range(N_):
        u = (i + .5) / N_
        a = i * GA
        R = 5.4 * u ** .52
        x, z = np.cos(a) * R, np.sin(a) * R
        k = (x * .8 + z * .6)
        if k < -3.0:
            continue                                                                    # nothing green towards the storm
        y = 11.2 - 5.0 * u ** 1.25 + .10 * k + r.random() * .7
        s = (1.75, 2.15)[q] * (.85 + .30 * r.random())
        bl.append((np.array([top[0] * .85 + x * 1.05, y, top[2] * .9 + z]), np.array([s, s * .44, s])))
    c_ = spline(w, 40)
    for i in range(0, len(bl), (1, 2)[q]):
        c = bl[i][0]
        b = c_[np.abs(c_[:, 1] - max(c[1] - 2.2, 2.6)).argmin()]
        trunk(K, spline([b, lerp(b, c, .5) + [0, -.45, 0], c - [0, .2, 0]], 5 if q == 0 else 3), .21 * (1 - i / len(bl) * .5), .06, (5, 4)[q], '#c79c86', flare=1.)
    foliage(K, bl, (.86, 1.18)[q], 0, ['#3c7f56', '#549a62', '#2e6a4c'], '#1c4634', seed=9, centre=(2.0, 5.0, 1.2), wind=.22, cs=1, csc=(.80, .88)[q], layer=NEEDLE, card='needle', cd=(2.7, 2.2)[q], top=.28, bald=.36)
    for i, (c, rad) in enumerate(bl):
        cap(K, c + [0, rad[1] * .50, 0], rad * [.98, .98, .98], 70 + i, 1)
    for p, s in (((.35, 1.95, -1.15), .30), ((-.9, 2.6, .9), .26)):                         # snow in the folds of the trunk
        cap(K, p, np.array([s * 1.3, s * .7, s]), 3, 1, wind=0.)
    a = np.linspace(0, 2 * np.pi, 25)
    K.add(tube(np.stack([np.cos(a) * 1.62 + .15, 2.2 + .07 * np.sin(a * 5), np.sin(a) * 1.62 + .05], 1), .085, 6, up=(0, 1, 0), cap=False), THATCH, '#ffffff', 60, coll=False)
    for i in range(14):                                                                     # cloths of those who came to ask for something
        b = i / 14 * 2 * np.pi
        c = ['#f7f4ea', '#d8432f', '#3f9a78', '#f2c23c', '#3b62b8'][i % 5]
        for fl in (0, 1):
            m = quad((-.10, -.95, 0), (.10, -.95, 0), (.10, 0, 0), (-.10, 0, 0))
            K.add((m[0], m[1][:, ::-1] if fl else m[1]), CLOTH, c, 0, xf=T(np.cos(b) * 1.72 + .15, 2.18, np.sin(b) * 1.72 + .05, 90 - np.degrees(b)), wind=np.array([1, 1, 0, 0.]) * .8, coll=False)
    return K


F.GIANT.update(yew=yew)
F.MAKE.update(fir=fir, snowpine=snowpine, birch=birch, rimed=rimed, bush_berry=berries, bush_dwarf=dwarf, low_plume=plumes)
F.TRUNK.update(fir=.24, snowpine=.29, birch=.17, rimed=.25)
