"""Small things of the land of snow: fire cart, fishing stick and fish, a mitten, what a tiger leaves before a door, flowers that come through the snow."""
import sys
import numpy as np
from kit import *
import arch as A
sys.path.append(__file__.rsplit('/', 1)[0] + '/lands/l3' if '/' in __file__ else 'lands/l3')
import north_kit as B  # noqa: E402

both = lambda m: (m, flip(m))


def body(K, P, tints, n=12, layer=WHITE, ang=180, top=None):
    """a round body along z: [(z, half width, half height, y)], tints along z; top = colour of the back"""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    m = A.orient(loft(np.array([np.stack([np.cos(a) * w, y + np.sin(a) * h, np.full(n, z)], 1) for z, w, h, y in P]), True))
    v = m.v if hasattr(m, 'v') else m[0]
    zs = np.array([q[0] for q in P])
    c = np.stack([np.interp(v[:, 2], zs, [hexc(t)[i] for t in tints]) for i in range(3)], 1)
    if top is not None:
        mid, hh = np.interp(v[:, 2], zs, [q[3] for q in P]), np.interp(v[:, 2], zs, [q[2] for q in P])
        k = np.clip((v[:, 1] - mid) / np.maximum(hh, 1e-3) * 1.4 - .1, 0, 1)[:, None]
        c = c * (1 - k) + hexc(top) * k
    K.add(m, layer, c, ang)
    return K


def rod():
    """견지대: a short paddle of bamboo with the line wound round it; held like a weapon, long axis +y"""
    K = Kit()
    K.add(cyl(.013, .011, .20, 7, 0, -.10, 0), WHITE, '#7c5232', 50)
    for s in (-1, 1):
        K.add(bx(.012, .36, .010, s * .026, .10, 0, .003), WHITE, '#c99a5c', 20)
    for y in (.12, .27, .44):
        K.add(bx(.066, .014, .012, 0, y, 0, .003), WHITE, '#a87642', 20)
    for i in range(7):
        K.add(bx(.070, .006, .018, 0, .15 + i * .016, 0, .002), WHITE, ('#f4f0e4', '#e4dccb')[i % 2], 20)
    K.add(cyl(.016, .016, .026, 7, 0, .10, 0), WHITE, '#d8432f', 50)
    return K


def fish(L=.20, back='#7fa6b8', belly='#f4fbff', spots=None, fin='#cfe4ec'):
    K = Kit()
    P = [(-.50, .02, .03, 0), (-.44, .07, .10, 0), (-.32, .11, .17, 0), (-.10, .13, .21, 0), (.14, .10, .17, 0), (.32, .05, .09, .0), (.42, .025, .05, 0)]
    body(K, [(z * L, w * L, h * L, y) for z, w, h, y in P], [belly] * 7, 10, top=back)
    tri = lambda p, c: [K.add((np.array(p, float) * L, f), WHITE, c, 0) for f in (np.array([(0, 1, 2)]), np.array([(0, 2, 1)]))]
    tri([(0, .0, .40), (0, .20, .62), (0, .03, .52)], fin), tri([(0, .0, .40), (0, .03, .52), (0, -.17, .60)], fin)
    tri([(0, .19, -.08), (0, .34, .08), (0, .17, .12)], fin), tri([(0, -.17, .06), (0, -.28, .18), (0, -.12, .20)], fin)
    for s in (-1, 1):
        tri([(s * .10, -.04, -.24), (s * .24, -.14, -.06), (s * .11, -.08, -.10)], fin)
        K.add(sphere((s * .075 * L, .035 * L, -.40 * L), .030 * L, 6, 4), WHITE, '#1c2430', 60)
        if spots:
            r = np.random.default_rng(3 + s)
            for i in range(9):
                z, q = -.26 + i * .062, .10 * (r.random() - .25)
                w = np.interp(z, [p[0] for p in P], [p[1] for p in P]) * np.sqrt(max(1 - (q / .21) ** 2, .1))
                K.add(sphere((s * w * L * .98, q * L, z * L), .020 * L, 5, 3, scale=(.35, 1, 1)), WHITE, spots[i % len(spots)], 60)
    return K


def mitten():
    """knitted by a child: the thumb is too long and the stripes wander"""
    K = Kit()
    p = [(0, 0), (.050, 0), (.056, .035), (.050, .040), (.062, .085), (.064, .125), (.050, .160), (.022, .178), (0, .181)][::-1]
    m = lath(p, 14)
    v = m.v
    v[:, 2] *= .62
    c = np.where((np.sin(v[:, 1] * 92 + v[:, 0] * 30) > .15)[:, None], hexc('#d8432f'), hexc('#f7e9c8'))
    c = np.where((v[:, 1] < .037)[:, None], hexc('#f4f7ff'), c)
    K.add(m, WHITE, c, 60)
    K.add(tube(np.array([(.045, .070, 0), (.080, .092, 0), (.098, .125, 0), (.100, .150, 0)]), np.array([.022, .024, .021, .010]), 9, up=(0, 0, 1)), WHITE, '#3f9a78', 60)
    K.add(sphere((0, .020, .045), .024, 8, 6), WHITE, '#f4f7ff', 60)
    return K


def feather(K, o, d, up_, L, W, cols, bend=.0, tip=.35, n=5, edge=None, curl=0.):
    """one feather: a narrow blade with a ridge, painted across (edge pale) and along (bars)"""
    d, up_ = np.asarray(d, float), np.asarray(up_, float)
    d = d / np.linalg.norm(d)
    s = np.cross(d, up_)
    s /= np.linalg.norm(s)
    u = np.cross(s, d)
    t = np.linspace(0, 1, n)
    w = W * np.minimum(1, .45 + t * 2.2) * np.where(t > 1 - tip, np.sqrt(np.clip(1 - ((t - 1 + tip) / tip) ** 2, 0, 1)), 1.)
    mid = np.asarray(o) + np.outer(t * L, d) + np.outer(-bend * t * t * L, u) + np.outer(curl * t * t * L, s)
    P = np.stack([mid - np.outer(w, s), mid + np.outer(.16 * w + .0015, u), mid + np.outer(w, s)], 1)
    c = np.array([hexc(cols[int(k * (len(cols) - 1) / max(n - 1, 1) + .5)]) for k in range(n)])
    e = hexc(edge) if edge else None
    C_ = np.stack([c if e is None else c * .25 + e * .75, c, c if e is None else c * .25 + e * .75], 1).reshape(-1, 3)
    for m in both(sheet(P)):
        K.add(m, WHITE, C_, 80, coll=False)


def pheasant():
    """장끼: a cock pheasant laid down carefully, not a feather out of place"""
    from scipy.interpolate import PchipInterpolator
    K = Kit()
    r = np.random.default_rng(8)
    Z = np.array([-.262, -.245, -.215, -.18, -.14, -.09, -.02, .06, .14, .21, .27, .315])            # from the nape to the root of the tail: half width, half height, height of the middle
    RX = np.array([.030, .038, .044, .050, .066, .090, .109, .112, .096, .068, .042, .020])
    RY = np.array([.034, .042, .046, .050, .062, .078, .088, .086, .072, .052, .034, .016])
    Y = np.array([.088, .086, .080, .074, .078, .086, .092, .090, .088, .088, .090, .092])
    n, sg = 34, 24
    z = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(Z)), Z)
    rx, ry, y = (PchipInterpolator(Z, q)(z) for q in (RX, RY, Y))
    a = np.arange(sg) / sg * 2 * np.pi
    V = np.stack([np.stack([np.sin(a) * rx[i], y[i] + np.cos(a) * ry[i], np.full(sg, z[i])], 1) for i in range(n)])
    pal = PchipInterpolator([-.27, -.225, -.20, -.186, -.174, -.160, -.10, 0., .12, .22, .32], np.array([hexc(c) for c in ('#1d6b5c', '#1a5a6e', '#3a4a86', '#f6f2e8', '#f6f2e8', '#9c4430', '#c95a34', '#d9793a', '#eeb25c', '#d6a870', '#a6b39c')]))
    C_ = np.zeros((n, sg, 3))
    for i in range(n):
        for k in range(sg):
            c = np.clip(pal(z[i]), 0, 1)
            if z[i] > -.15:                                          # scales: every second corner dark, in steps
                c = c * (.66 if (k + 2 * (i // 2)) % 4 == 0 and i % 2 == 0 else 1.10 if (k + i) % 2 else 1.)
                c = lerp(c, hexc('#3c2620'), np.clip(-np.cos(a[k]) - .35, 0, 1) * .8)          # the belly
            C_[i, k] = c
    m = loft(V, True, cap=True)
    K.add(m, WHITE, C_.reshape(-1, 3)[((m.v[:, None] - V.reshape(-1, 3)[None]) ** 2).sum(-1).argmin(1)], 80)
    # the head rests on its cheek
    h = np.array([.004, .088, -.286])
    b = sphere(h, .041, 14, 10, scale=(.84, .92, 1.10))
    K.add(b, WHITE, lerp(hexc('#175a52'), hexc('#2f9a78'), np.clip((b.v[:, 1:2] - h[1] + .03) / .07, 0, 1)), 80)
    for s in (-1, 1):
        K.add(sphere(h + [s * .0300, .002, -.010], .020, 10, 7, scale=(.34, .95, 1.10)), WHITE, '#c62a36', 70, coll=False)              # bare red skin round the eye
        K.add(tube(spline([h + [s * .0372, .006, -.019], h + [s * .0392, .001, -.010], h + [s * .0376, .005, -.001]], 7), .0015, 4), WHITE, '#2a1418', 60, coll=False)    # shut
        for q in range(3):
            feather(K, h + [s * .018, .026, .018 + q * .006], [s * .30, .42, 1.], [0, 1, 0], .040 - q * .006, .0045, ['#1d6b5c', '#123f52'], .1)           # the tufts behind the ears
    K.add(tube(spline([h + [0, .002, -.036], h + [0, -.001, -.052], h + [0, -.010, -.066]], 6), np.array([.0120, .0108, .0086, .0060, .0036, .0012]), 8), WHITE, '#dcc793', 50, coll=False)
    K.add(tube(np.array([h + [0, -.010, -.036], h + [0, -.012, -.056]]), np.array([.0075, .0025]), 6), WHITE, '#b79f6c', 50, coll=False)
    # folded wings: three rows of feathers that lie over one another
    at = lambda zz, an: np.array([np.sin(an) * np.interp(zz, z, rx), np.interp(zz, z, y) + np.cos(an) * np.interp(zz, z, ry), zz])
    for s in (-1, 1):
        for row, (z0, a0, a1, m_, L, W, cs, e) in enumerate(((.035, .98, 1.72, 8, .205, .0165, ['#6a4a36', '#8a6444', '#5a3c2c'], '#d8bc8c'), (-.035, .84, 1.66, 8, .125, .0175, ['#8f4a2c', '#b9703a', '#8a5230'], '#e6c48a'), (-.098, .74, 1.60, 7, .095, .0170, ['#9a4128', '#b8562c', '#6a3322'], '#dba35c'))):
            for i in range(m_):
                an = lerp(a0, a1, i / (m_ - 1))
                o = at(z0 + .016 * np.sin(i * 1.7), s * an) * [1, 1, 1]
                up_ = nz(np.array([[np.sin(s * an) / .11, np.cos(an) / .088, 0]]))[0]
                feather(K, o + up_ * (.011 - row * .0015 + .004 * (2 - row)), np.array([-s * .10, .05 - .05 * i / m_, 1.]), up_, L * (1 - .05 * abs(i - 3)), W, cs, .05, n=5, edge=e)
    # the long tail, barred
    bars = lambda k: ['#caa068' if (j % 3) else '#3f2c26' for j in range(k)]
    for i, q in enumerate((-4, 4, -3, 3, -2, 2, -1, 1, 0)):
        L = .68 - .075 * abs(q)
        feather(K, [q * .0045, .100 + .004 * (4 - abs(q)), .262], [q * .050, .015, 1.], [0, 1, 0], L, .0155 - .0008 * abs(q), bars(22), .085, tip=.6, n=22, edge='#9a6a48' if q % 2 else None)
    for i in range(7):                                                  # the rump: soft grey-green ones over the roots
        q = (i - 3) / 3
        feather(K, [q * .030, .117 - .020 * abs(q), .205], [q * .16, .02, 1.], [q * .5, 1, 0], .115, .0130, ['#8f9c88', '#a9b49a', '#77866f'], .10, edge='#c8cfb4')
    for s in (-1, 1):                                                   # feet drawn up, tied with a twist of straw
        f0 = np.array([s * .020, .030, .175])
        K.add(tube(spline([f0, f0 + [s * .004, -.010, .060], f0 + [s * .002, -.016, .105]], 6), .0052, 6), WHITE, '#a08d74', 50, coll=False)
        for q in (-.5, 0, .5):
            K.add(tube(np.array([f0 + [s * .002, -.016, .105], f0 + [s * .002 + q * .034, -.020, .148]]), np.array([.0042, .0012]), 5), WHITE, '#a08d74', 50, coll=False)
    K.add(tube(np.array([[np.cos(t) * .030, .018 + np.sin(t) * .011, .232 + .004 * np.sin(3 * t)] for t in np.linspace(0, 6.283, 13)]), .0050, 5), WHITE, '#e2c67e', 50, coll=False)
    return K


def quilt(seed=0):
    """a straw mat and a patchwork quilt over somebody who lies on the back, feet to -Z (the clip "sleep")"""
    K = Kit()
    r = np.random.default_rng(seed + 31)
    K.add(bx(1.04, .034, 2.06, 0, 0, -.13, .012), WEAVE, '#f3dca4', 30, scale=.9, coll=False)          # the mat, bound in red
    for q in (-1, 1):
        K.add(bx(1.08, .042, .05, 0, -.002, -.13 + q * 1.03, .01), CLOTH, '#a8443a', 30, coll=False)
    X = np.linspace(-.60, .60, 25)
    Z_ = np.linspace(-1.12, .24, 29)
    x, z = np.meshgrid(X, Z_)
    w = np.interp(z, [-1.12, -.98, -.86, -.4, -.05, .24], [.17, .19, .17, .16, .19, .21])            # half width of the body below
    h = np.interp(z, [-1.12, -1.04, -.94, -.80, -.45, -.15, .05, .24], [.10, .26, .31, .20, .19, .24, .25, .27])
    k = np.clip((np.abs(x) - w) / .20, 0, 1)
    y = h * (1 - k * k * (3 - 2 * k)) + .055 + .012 * np.sin(x * 21 + 3 * np.sin(z * 5)) * k + .010 * np.sin(z * 17 + x * 9) - .018 * (np.abs(x) > .57)
    y -= .028 * np.exp(-(x / .06) ** 2) * (z > -.98) * (z < -.35)                                    # it sinks between the legs
    x = x + .018 * np.sin(z * 9) * k
    V = np.stack([x, y, z], -1)
    gx, gz = np.gradient(y, axis=1) / np.gradient(x, axis=1), np.gradient(y, axis=0) / np.gradient(z, axis=0)
    nn = nz(np.stack([-gx, np.ones_like(y), -gz], -1))
    pal = ['#b8484a', '#e8c86a', '#4f7f8c', '#f2e6cf', '#7c9a68', '#d98a6a', '#5a5f92', '#e9b9b0', '#a8643c']
    last = -1
    for i in range(7):
        for j in range(6):
            q = int(r.integers(0, len(pal)))
            q = (q + 1) % len(pal) if q == last else q
            last = q
            a, b = slice(i * 4, i * 4 + 5), slice(j * 4, j * 4 + 5)
            m = up(sheet(V[a, b]))
            e = np.minimum.outer([0, 1, 1, 1, 0], [0, 1, 1, 1, 0]).ravel()[:, None]                 # stitched down at the seams
            K.add(m, CLOTH, hexc(pal[q]) * (.80 + .22 * e), 180, uv='box', scale=.5, n=nn[a, b].reshape(-1, 3), coll=False)
    P = np.array([(V[-1, j] + [0, .012, -.005]) for j in range(25)])                                  # the white collar turned back over it
    c = np.stack([P + [0, -.030, .030], P + [0, .020, .020], P + [0, .024, -.020], V[-5] + [0, .024, .010], V[-5] + [0, .002, -.004]])
    K.add(up(sheet(c)), CLOTH, '#fbf5e8', 180, uv='box', scale=.5, coll=False)
    return K


def adonis(seed=0):
    """복수초: gold that melts its own hole in the snow"""
    K = Kit()
    r = np.random.default_rng(seed + 5)
    for k, (x, z, h, s) in enumerate(((0, 0, .13, 1.), (.10, .05, .09, .78), (-.07, .09, .07, .62))):
        t = r.uniform(-.22, .22, 2)
        o = np.array([x + t[0] * h, h, z + t[1] * h])
        K.add(tube(np.array([(x, -.03, z), (x + t[0] * h * .4, h * .5, z + t[1] * h * .4), o]), np.array([.010, .009, .011]) * s, 5, up=(0, 0, 1)), WHITE, '#6f8a3c', 60, wind=np.array(.0))
        for ring, (n, L, up_, c) in enumerate(((9, .062, .34, '#ffc81e'), (8, .050, .72, '#ffdf4a'))):
            for i in range(n):
                a = (i + .5 * ring) / n * 2 * np.pi + k
                d, e = np.array([np.cos(a), 0, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)])
                P = np.array([[o + d * L * s * u * np.cos(up_ * (.5 + u)) + [0, L * s * u * np.sin(up_ * (.4 + u)), 0] + e * w * s * .017 * np.sin(np.pi * min(u * .82 + .12, 1)) for w in (-1, 1)] for u in (.05, .55, 1.)])
                for m in both(sheet(P)):
                    K.add(m, WHITE, np.repeat(np.array([hexc('#f2a81c'), hexc(c), hexc('#fff08a')]), 2, 0), 60, n=np.tile([[0., 1., 0.]], (6, 1)))
        K.add(sphere(o + [0, .010 * s, 0], .017 * s, 8, 5, scale=(1, .6, 1)), WHITE, '#c8a81e', 60)
    for i in range(11):                                               # leaves like green smoke
        a, L = i * 2.4, .075 + .045 * r.random()
        d, e = np.array([np.cos(a), 0, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)])
        for b in (-.5, 0, .5):
            q = d * np.cos(b) + e * np.sin(b)
            tip = d * .03 + q * L + np.array([0, .045 + .02 * r.random(), 0])
            v = np.array([d * .03 + e * .006, d * .03 - e * .006, tip])
            for f in (np.array([(0, 1, 2)]), np.array([(0, 2, 1)])):
                K.add((v, f), WHITE, ('#4f7a3a', '#6b9a44', '#3f6a3c')[i % 3], 0, n=np.tile([[0., 1., 0.]], (3, 1)))
    for i in range(6):                                                # crumbs of snow round the hole
        a = i * 1.05 + .3
        K.add(sphere((np.cos(a) * .17, .004, np.sin(a) * .17), .026 + .016 * r.random(), 7, 4, scale=(1.3, .6, 1)), WHITE, '#eef4ff', 60)
    return K


def bowl():
    """a brass bowl heaped with rice, a spoon stuck beside it"""
    K = Kit()
    K.add(lath([(.030, .0), (.045, .012), (.088, .050), (.100, .085), (.096, .087), (.082, .060)][::-1], 18), WHITE, '#e8b84a', 50)
    K.add(sphere((0, .082, 0), .086, 14, 7, scale=(1, .62, 1)), WHITE, '#fdfaf2', 70)
    for i in range(14):
        a, q = i * 2.4, .020 + .0045 * i
        K.add(sphere((np.cos(a) * q, .082 + .053 * np.sqrt(max(1 - (q / .086) ** 2, 0)), np.sin(a) * q), .009, 5, 3, scale=(1.7, .8, 1)), WHITE, ('#ffffff', '#f2ecdc', '#c23a3a')[i % 3 if i % 5 == 0 else i % 2], 50)
    K.add(lath([(.15, 0), (.155, .012), (.0, .010)][::-1], 18), WHITE, '#8a5a3a', 40)
    K.add(bx(.010, .006, .16, .125, .016, 0, .002), WHITE, '#f0c864', 20)
    K.add(sphere((.125, .018, -.095), .020, 8, 4, scale=(1, .25, 1.3)), WHITE, '#f0c864', 60)
    return K


def hwaro():
    """a small brass brazier with living coals: one carries a hearth in two hands"""
    K = Kit()
    K.add(lath([(.055, 0), (.060, .018), (.040, .040), (.060, .065), (.140, .115), (.155, .150), (.185, .158), (.185, .168), (.145, .166), (.120, .140), (0, .132)][::-1], 20), WHITE, '#d9a544', 45)
    r = np.random.default_rng(4)
    for i in range(13):
        a, q = i * 2.4, .030 * np.sqrt(i)
        K.add(sphere((np.cos(a) * q, .142 + .016 * r.random(), np.sin(a) * q), .026 + .010 * r.random(), 6, 4, scale=(1, .8, 1)), WHITE, ('#ff8a2a', '#ffc04a', '#3a2a2a')[i % 3], 30, glow=i % 3 != 2)
    for s in (-1, 1):
        t = np.linspace(0, np.pi, 8)
        K.add(tube(np.stack([s * (.185 + np.sin(t) * .035), .150 - np.cos(t) * -.0 - np.sin(t) * .012, np.cos(t) * .045], 1), .008, 6, up=(0, 1, 0)), WHITE, '#f2c86a', 50)
    return K


def perch(h=.50):
    """a sawn trunk with snow on its shoulder, as high as a small one needs to be looked in the face"""
    K = Kit()
    for x, z, r, y, s in ((0, 0, .27, h, 0), (.43, .14, .17, h * .50, 1), (-.20, .40, .13, h * .30, 2)):
        K.add(cyl(r * 1.10, r, y + .25, 11, x, -.25, z, False), BARK, ('#b08a62', '#a27c58', '#b8936a')[s], 50, uv='box', scale=1.3)
        for k, (q, c) in enumerate(((1., '#a87a4c'), (.86, '#e2bd86'), (.60, '#cf9f66'), (.52, '#e6c48e'), (.26, '#c9985e'), (.18, '#e2bd86'))):
            K.add(cyl(r * q, r * q, .010, 11, x, y - .004 + .003 * k, z), WHITE, c, 30)
    w = hexc('#f5f8ff')
    for x, y, z, r, q in ((.43, h * .50 + .02, .14, .175, .55), (-.20, h * .30 + .015, .40, .14, .6), (.10, -.03, .30, .36, .42), (-.34, -.04, .04, .30, .40), (.30, -.04, -.20, .32, .42), (-.16, h + .008, .17, .11, .32)):
        K.add(sphere((x, y, z), r, 12, 6, scale=(1, q, 1)), WHITE, w, 70, wind=np.array(.0))
    return K


ITEMS = dict(perch=perch, hwacha=B.hwacha, rod=rod, fish=fish, trout=lambda: fish(.34, '#4f7f74', '#f6e9cf', ('#e8743a', '#3f5f6a', '#f2b04a'), '#e8a070'), goldfish=lambda: fish(.38, '#e89a2a', '#ffe9a0', ('#fff4c0', '#d8742a'), '#ffc85a'),
             mitten=mitten, pheasant=pheasant, quilt=quilt, adonis=adonis, bowl=bowl, hwaro=hwaro, sledge=lambda: B.sledge(0, False))
