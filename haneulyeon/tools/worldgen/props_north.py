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


def pheasant():
    """장끼: laid down carefully, not a feather out of place"""
    K = Kit()
    P = [(-.30, .030, .034, .135), (-.25, .050, .052, .135), (-.19, .042, .046, .120), (-.15, .046, .050, .105), (-.13, .060, .062, .098), (-.05, .105, .090, .095), (.07, .120, .095, .096), (.18, .095, .075, .090), (.28, .050, .042, .085), (.36, .022, .018, .085)]
    T_ = ['#2f7f66', '#1f6a5c', '#235f74', '#f7f3ea', '#b8532a', '#a8442a', '#c77a35', '#d9a04c', '#c98e48', '#b47c42']
    body(K, P, T_, 14)
    for s in (-1, 1):
        K.add(sphere((s * .037, .146, -.262), .024, 8, 5, scale=(.5, 1, 1)), WHITE, '#d8263a', 60)
        K.add(sphere((s * .047, .150, -.262), .0075, 5, 4), WHITE, '#1c1620', 60)
        W = np.array([[(s * (.098 + .030 * np.sin(u * 3.1)), .125 - q * .075, -.07 + u * .30 + q * .03) for q in np.linspace(0, 1, 4)] for u in np.linspace(0, 1, 6)])
        col = np.array([hexc(('#c9843c', '#8a5a34', '#dfae62')[(i + j) % 3]) for i in range(6) for j in range(4)])
        for m in both(sheet(W)):
            K.add(m, WHITE, col, 60)
    K.add(cyl(.012, .001, .048, 6), WHITE, '#e8d6a4', 40, xf=T(0, .136, -.298, 0, 1, -96))
    for i, a in enumerate((-.16, -.05, .05, .16)):                    # the long tail, barred
        n, L = 9, .62 - .10 * abs(i - 1.5)
        q = np.linspace(0, 1, n)
        S_ = np.array([[(np.sin(a) * L * t + w * .022 * (1 - t * .8), .088 + .012 * i * (i - 3) * -.3 - .055 * t * t, .30 + np.cos(a) * L * t) for w in (-1, 1)] for t in q])
        col = np.repeat([hexc('#c9924c') if k % 2 else hexc('#5d4030') for k in range(n)], 2, 0)
        for m in both(sheet(S_)):
            K.add(m, WHITE, col, 60)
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
             mitten=mitten, pheasant=pheasant, adonis=adonis, bowl=bowl, hwaro=hwaro, sledge=lambda: B.sledge(0, False))
