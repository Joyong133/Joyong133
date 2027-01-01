"""Trees and plants of the later lands, in the manner of flora.py. Importing this module makes them known to the baker."""
import flora as F
from flora import *


def _pal(**k):
    return k


def camellia(seed=0, q=0):
    """dense dark evergreen with red flowers"""
    K = Kit()
    r = np.random.default_rng(seed * 91 + 11)
    j = lambda a: (r.random() - .5) * 2 * a
    n = (13, 9, 5)[q]
    H = 4.6 + j(.5)
    bl = [(np.array([np.cos(i * GA) * 1.35 * ((i + .5) / n) ** .5, H - 2.7 * ((i + .6) / n) ** 1.1 + j(.18), np.sin(i * GA) * 1.35 * ((i + .5) / n) ** .5]), np.array([1, .86, 1]) * ((.98, 1.16, 1.5)[q] + j(.10))) for i in range(n)]
    a = r.random() * 6.28
    w = [(0, -.3, 0), (.18 * np.cos(a), .8, .18 * np.sin(a)), (-.12, 1.7, .1), (.05, 2.9, 0)]
    trunk(K, spline(w, 4 if q == 0 else 2), .17, .06, (7, 5, 3)[q], '#b9b0a6')
    if q < 2:
        branches(K, np.array(w[1], float), bl, .09, 4, (5, 3)[q], '#b9b0a6')
    pal = ['#38854f', '#50a263', '#2d734a']
    foliage(K, bl, (1.02, 1.38)[min(q, 1)], 0, pal, '#174334', seed=seed, wind=.34, cs=1 - min(q, 1), csc=(.76, .86)[min(q, 1)], layer=LEAF, card='camellia', cd=(2.6, 2.1)[min(q, 1)], top=.28)
    m = (84, 38, 8)[q]
    d = nz(r.normal(size=(m, 3)) * [1, .7, 1] + [0, .25, 0])
    i = np.arange(m) % n
    C_, R_ = np.array([b[0] for b in bl])[i], np.array([b[1] for b in bl])[i]
    out = nz(C_ - [0, 2.4, 0] + d)
    keep = (out * d).sum(1) > .15
    for c, rr, e in zip(C_[keep], R_[keep], d[keep]):                 # a cup of five petals around a gold heart
        p = c + e * (rr * 1.02 + (.40, .50, .30)[q])
        col = ['#d8283c', '#e8404e', '#c41f38', '#f4b9c4'][int(r.integers(0, 4)) if r.random() < .5 else 0]
        t = nz(np.cross(e, [.2, 1, .1]))
        u = np.cross(t, e)
        k = 10 if q == 0 else 5
        b = np.arange(k) / k * 2 * np.pi + r.random()
        s = (.19, .25, .34)[q]
        s_ = s * np.where(np.arange(k) % 2 == 0, 1., .70 if q == 0 else 1.)[:, None]                    # five broad petals
        rim = p + (t[None] * np.cos(b)[:, None] + u[None] * np.sin(b)[:, None]) * s_ + e * np.where(np.arange(k) % 2 == 0, .075, .02)[:, None]
        v = np.vstack([p[None] - e * .03, rim])
        f = np.array([(0, 1 + x, 1 + (x + 1) % k) for x in range(k)])
        if np.dot(np.cross(v[f[0, 1]] - v[0], v[f[0, 2]] - v[0]), e) < 0:
            f = f[:, ::-1]
        K.add((v, f), WHITE, np.vstack([hexc(col)[None] * .62, np.repeat(hexc(col)[None], k, 0) * np.where(np.arange(k) % 2 == 0, 1.1, .86)[:, None]]), 180, uv=np.zeros((k + 1, 2)), n=np.repeat(e[None], k + 1, 0), wind=.34, coll=False)
        if q == 0:
            h_ = p + e * .075
            v = np.vstack([h_[None] + e * .02, h_ + (t[None] * np.cos(b[:5, None] * 1.2) + u[None] * np.sin(b[:5, None] * 1.2)) * .062 - e * .03])
            g_ = np.array([(0, 1 + x, 1 + (x + 1) % 5) for x in range(5)])
            g_ = g_[:, ::-1] if np.dot(np.cross(v[g_[0, 1]] - v[0], v[g_[0, 2]] - v[0]), e) < 0 else g_
            K.add((v, g_), WHITE, '#ffd24a', 180, uv=np.zeros((6, 2)), n=np.repeat(e[None], 6, 0), wind=.34, coll=False)
    return K


def tangerine(seed=0, q=0):
    """low round tree full of small oranges"""
    K = Kit()
    r = np.random.default_rng(seed * 57 + 21)
    j = lambda a: (r.random() - .5) * 2 * a
    n = (10, 7, 4)[q]
    bl = [(np.array([np.cos(i * GA) * 1.05 * ((i + .5) / n) ** .5, 2.35 - 1.15 * ((i + .6) / n) + j(.12), np.sin(i * GA) * 1.05 * ((i + .5) / n) ** .5]), np.array([1, .84, 1]) * ((.76, .92, 1.2)[q] + j(.07))) for i in range(n)]
    trunk(K, spline([(0, -.2, 0), (.05, .6, .02), (-.03, 1.5, 0)], 3 if q == 0 else 2), .12, .05, (6, 4, 3)[q], '#b6a695')
    pal = ['#4f9a44', '#6cb350', '#3f8541']
    foliage(K, bl, (1.10, 1.45)[min(q, 1)], 0, pal, '#1f4f2e', seed=seed, wind=.30, cs=1 - min(q, 1), csc=(.76, .86)[min(q, 1)], layer=LEAF, card='leaf', cd=(2.6, 2.1)[min(q, 1)], top=.26)
    for i in range((38, 15, 7)[q]):
        c, rd = bl[i % n]
        d = nz(r.normal(size=3) * [1, .8, 1] - [0, .10, 0])
        K.add(sphere(np.asarray(c) + d * (rd * 1.0 + (.32, .40, .24)[q]), (.10, .13, .19)[q], (7, 5, 4)[q], (5, 4, 3)[q], scale=(1, .86, 1)), WHITE, ['#ff9a2a', '#ffae38', '#f78a1e'][i % 3], 60, coll=False, wind=.30)
    return K


def palm(seed=0, q=0):
    """a slender trunk that leans to the sea, a fountain of fronds"""
    K = Kit()
    r = np.random.default_rng(seed * 33 + 5)
    a = r.random() * 6.28
    H = 6.4 + r.random() * 2.2
    o = np.array([np.cos(a), 0, np.sin(a)])
    w = np.array([(0, -.3, 0), *[o * 1.5 * t ** 1.8 + [0, H * t, 0] for t in (.25, .5, .75, 1.)]])
    P = spline(w, 5 if q == 0 else 2)
    trunk(K, P, .24, .15, (8, 5, 3)[q], '#c9b295', flare=1.5)
    if q == 0:
        for k in np.linspace(.08, .95, 15):
            p = P[int(k * (len(P) - 1))]
            K.add(cyl(.20 - .05 * k, .235 - .05 * k, .09, 8, *p, cap=False), BARK, '#a89074', 30, coll=False)
    c = P[-1]
    n = (13, 10, 6)[q]
    for i in range(n):
        b = i * GA
        el = .95 - 1.05 * (i / n)
        d = np.array([np.cos(b) * np.cos(el), np.sin(el), np.sin(b) * np.cos(el)])
        L = (2.9 + r.random() * .6)
        m = (6, 4, 3)[q]
        t = np.linspace(0, 1, m)
        Q = c + np.outer(t, d) * L + np.outer(t ** 2, [0, -1, 0]) * (1.5 + .5 * np.cos(el))
        side = nz(np.cross(d, [0, 1, 0]))
        rib = np.interp(t, (0, .25, .5, .75, 1), (.625, .545, .52, .56, .655))               # where the painted rib runs in the picture
        dn = nz(np.cross(side, np.gradient(Q, axis=0)))
        dn = dn * -np.sign(dn[:, 1:2] + 1e-9)
        col = hexc(['#6aa84a', '#86bd58', '#4f9448'][i % 3]) / .74 * np.repeat(lerp(.84, 1.12, t), 2)[:, None]
        nn = nz(np.repeat(d[None] * .45 + [0, .9, 0], 2 * m, 0))
        for s_, e in ((-1, .30), (1, -.28)):                                                  # leaflets hang down on both sides of the rib
            w_ = np.linalg.norm([e]) * L * .95
            E_ = Q + side * s_ * w_ * .80 + dn * w_ * .52
            v = np.stack([Q, E_], 1).reshape(-1, 3)
            uv = np.stack([np.repeat(t, 2), np.stack([rib, rib - e], 1).ravel()], 1)
            f = np.array([x for k in range(m - 1) for x in ((2 * k, 2 * k + 1, 2 * k + 3), (2 * k, 2 * k + 3, 2 * k + 2))])
            _card_strip(K, v, f, uv, col * (1.06 if s_ < 0 else .92), nz(nn + side * s_ * .35), np.repeat(t ** 1.5, 2) * .5)
    if q < 2:
        for i in range(5 if q == 0 else 3):
            b = i * 1.3
            K.add(sphere(c + [np.cos(b) * .22, -.22, np.sin(b) * .22], .13, 7, 5), WHITE, '#d98a34', 60, coll=False)
    return K


def _card_strip(K, v, f, uv, col, nn, wind):
    """a frond: pairs of triangles kept as whole quads so that the baker can treat them as cards"""
    m = len(f) // 2
    V, U, C_, N_, W_, F_ = [], [], [], [], [], []
    for k in range(m):
        q = [2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2]
        b = len(V) * 4
        V.append(v[q]), U.append(uv[q]), C_.append(col[q]), N_.append(nn[q]), W_.append(wind[q])
        F_ += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    V, U, C_, N_, W_ = (np.concatenate(x) for x in (V, U, C_, N_, W_))
    K.add((V, np.array(F_)), CARD['palm'], C_, 180, uv=U, n=N_, wind=W_, coll=False, scale=1.)


def canola(seed=0, q=0):
    """a knee-high drift of yellow flowers"""
    K = Kit()
    r = np.random.default_rng(seed + 700)
    n = (17, 9, 4)[q]
    for i in range(n):
        a, d = i * GA, 1.10 * ((i + .3) / n) ** .5
        x, z = np.cos(a) * d, np.sin(a) * d
        h = .60 + r.random() * .30
        if q == 0 or (q == 1 and i % 2 == 0):
            leaves(K, np.array([[x, 0, z]] * 2), nz(np.array([(r.normal() * .4, .9, r.normal() * .4), (r.normal() * .4, .9, r.normal() * .4)])), np.array([(0, 1, 0)] * 2, float), h * .95, ['#7fae48', '#95bd52'], 'thin', seed * 7 + i, wind=.3)
        up_ = lambda v: (nz(np.c_[v[:, 0] * .25, np.ones(len(v)), v[:, 2] * .25]), np.full(len(v), 1.06))
        cards(K, np.array([[x, h, z]]), np.array([[0, 1., 0.]]), (.58, .84, 1.35)[q], ['#ffd92e', '#ffe65a', '#f6c81e'], 'canola', seed * 13 + i, wind=.42, tilt=.16, dome=.0, field=up_)
        if i % 2 == 0:
            cards(K, np.array([[x * .8, h * .42, z * .8]]), np.array([[0, 1., 0.]]), (.72, .98, 1.3)[q], ['#8fb246', '#a9c450'], 'leaf', seed * 17 + i, wind=.25, tilt=.1, dome=0., field=lambda v: (nz(np.c_[v[:, 0] * .25, np.ones(len(v)), v[:, 2] * .25]), np.full(len(v), .84)))
    return K


def hackberry(q=0):
    """the old tree of the harbour village: bent by three hundred years of wind, all its branches point to the lee side"""
    K = Kit()
    r = np.random.default_rng(31)
    lee = np.array([.80, 0, .60])
    w = [(0, -.6, 0), (-.25, 1.6, .1), (.1, 3.2, .35), (1.1, 5.0, 1.0), (2.9, 6.6, 2.2)]
    trunk(K, spline(w, 6 if q == 0 else 3), 1.25, .42, (16, 9, 5)[q], '#c9c2b6', flare=1.6)
    for i in range((9, 6, 0)[q]):
        a = i / 9 * 2 * np.pi + .2
        d = np.array([np.cos(a), 0, np.sin(a)])
        trunk(K, spline([d * .9 + [0, .9, 0], d * 2.0 + [0, .30, 0], d * (3.0 + r.random() * 1.2) + [0, -.25, 0]], 4), .32, .09, 6, '#c9c2b6', flare=1.)
    bl, N_ = [], (46, 30, 13)[q]
    for i in range(N_):
        u = (i + .5) / N_
        a = i * GA
        R = 8.4 * u ** .55
        x, z = np.cos(a) * R, np.sin(a) * R
        k = (x * lee[0] + z * lee[2])
        c = np.array([x * 1.05, 0, z * 1.05]) + lee * (3.0 + .22 * k)
        y = 8.9 - 2.4 * u ** 1.6 + .10 * k + r.random() * .5
        s = (1.95, 2.35, 3.4)[q] * (.88 + .25 * r.random()) * (1 - .16 * u)
        bl.append((c + [0, y, 0], np.array([s, s * .58, s])))
    for i in range(0, N_, (3, 4, 99)[q]):
        c = bl[i][0]
        b = np.array(spline(w, 24)[int(np.clip(10 + i * .5, 8, 23))])
        trunk(K, spline([b, lerp(b, c, .5) + [0, -.7, 0], c], 5), .36 * (1 - i / N_ * .55), .10, (7, 4, 3)[q], '#c9c2b6', flare=1.)
    pal = ['#5da345', '#7dbd52', '#478c42']
    foliage(K, bl, (.84, 1.16)[min(q, 1)], 0, pal, '#234f2c', seed=9, centre=(2.4, 4.5, 1.8), wind=.38, cs=1 if q < 2 else 0, csc=(.80, .88)[min(q, 1)], layer=LEAF, card='leaf', cd=(2.6, 2.1)[min(q, 1)], top=.28)
    a = np.linspace(0, 2 * np.pi, 25)
    if q < 2:                                                   # rope and wish cloths
        K.add(tube(np.stack([np.cos(a) * 1.40 - .12, 2.0 + .08 * np.sin(a * 6), np.sin(a) * 1.40 + .15], 1), .08, 6, up=(0, 1, 0), cap=False), THATCH, '#ffffff', 60, coll=False)
        for i in range(16):
            b = i / 16 * 2 * np.pi
            c = ['#f7f4ea', '#d8432f', '#3f9a78', '#f2c23c', '#3b62b8'][i % 5]
            for fl in (0, 1):
                m = quad((-.10, -.95, 0), (.10, -.95, 0), (.10, 0, 0), (-.10, 0, 0))
                K.add((m[0], m[1][:, ::-1] if fl else m[1]), CLOTH, c, 0, xf=T(np.cos(b) * 1.50 - .12, 1.98, np.sin(b) * 1.50 + .15, 90 - np.degrees(b)), wind=np.array([1, 1, 0, 0.]) * .8, coll=False)
    return K


def cherry(seed=0, q=0):
    """king cherry: wide crown of pale pink, dark trunk"""
    K = Kit()
    r = np.random.default_rng(seed * 71 + 3)
    j = lambda a: (r.random() - .5) * 2 * a
    n = (17, 11, 6)[q]
    bl = [(np.array([np.cos(i * GA) * 2.75 * ((i + .5) / n) ** .5, 5.2 - 2.0 * ((i + .6) / n) ** 1.3 + j(.22), np.sin(i * GA) * 2.75 * ((i + .5) / n) ** .5]), np.array([1, .66, 1]) * ((1.28, 1.5, 1.95)[q] + j(.14))) for i in range(n)]
    a = r.random() * 6.28
    w = [(0, -.3, 0), (.22 * np.cos(a), 1.0, .22 * np.sin(a)), (-.15, 2.2, .1), (.1, 3.9, 0)]
    trunk(K, spline(w, 9 if q == 0 else 5), .27, .09, (8, 5, 3)[q], '#8a6f68')
    if q < 2:
        branches(K, np.array(w[2], float), bl, .14, 5 if q == 0 else 3, (9, 5)[q], '#8a6f68')
    pal = ['#fbd3df', '#fde6ec', '#f6b6cb']
    foliage(K, bl, (1.04, 1.40)[min(q, 1)], 0, pal, '#c9839c', seed=seed, wind=.45, cs=1 - min(q, 1), csc=(.74, .84)[min(q, 1)], layer=LEAF, card='blossom', cd=(2.6, 2.1)[min(q, 1)], top=.22)
    return K


def windy(seed=0, q=0):
    """a tree of the coast: everything that grew against the wind is gone"""
    K = Kit()
    r = np.random.default_rng(seed * 43 + 17)
    j = lambda a: (r.random() - .5) * 2 * a
    lee = np.array([.80, 0, .60])
    sd = np.array([-.60, 0, .80])
    n = (14, 9, 5)[q]
    bl = []
    for i in range(n):
        u, a = (i + .5) / n, i * GA
        R = 2.3 * u ** .5
        x, z = np.cos(a) * R, np.sin(a) * R
        c = lee * (1.5 + x * 1.25) + sd * z * .95
        y = 4.1 + .26 * x - 1.1 * u ** 1.5 + j(.16)
        bl.append((c + [0, y, 0], np.array([1, .58, 1]) * ((1.18, 1.38, 1.8)[q] + j(.12))))
    w = [(0, -.3, 0), lee * -.15 + [0, .9, 0], lee * .25 + [0, 2.1, 0], lee * 1.3 + [0, 3.3, 0]]
    trunk(K, spline(w, 9 if q == 0 else 5), .25, .09, (8, 5, 3)[q], '#c4bbb0')
    if q < 2:
        branches(K, np.array(w[2], float), bl, .13, 5 if q == 0 else 3, (8, 5)[q], '#c4bbb0')
    pal = [['#5fa548', '#83bf56', '#4a8f45'], ['#4f9a4c', '#74b452', '#3f8246'], ['#78ad48', '#9cc55c', '#5f9644']][seed % 3]
    foliage(K, bl, (1.02, 1.38)[min(q, 1)], 0, pal, '#28552f', seed=seed, wind=.45, cs=1 - min(q, 1), csc=(.76, .86)[min(q, 1)], layer=LEAF, card='leaf', cd=(2.6, 2.1)[min(q, 1)], top=.26)
    return K


F.GIANT.update(hackberry=hackberry)
F.MAKE.update(cherry=cherry, windy=windy, camellia=camellia, tangerine=tangerine, palm=palm, low_canola=canola)
F.TRUNK.update(cherry=.27, windy=.25, camellia=.17, tangerine=.13, palm=.22)
