"""영등섬 사람들: 상군 할망 덕이, 돌챙이 석돌, 심방 연화, 감귤밭 삼춘, 바닷가 할망 - 그리고 바람의 신 영등할망."""
import sys
import numpy as np
from build import Char
from mesh import *
from garment import *
from paint import painter, C, cloth, over, band, shade_ao, strokes, gild, pat_wave, pat_flower, pat_dots, pat_star, pat_cloud, pat_rhomb, vnoise, fbm, ridge, aa, tile
from face import iris
from characters.common import *
from characters.npc import jeogori, chima, baji, shoes, hair_bun, topknot, side_locks, beard, iris_of, box_, RISE
from characters.yeoul import facing, fan_shell, cowrie, seastar3, sole, lambda_w
from embroidery import Sheet, blossom, leaf, bough, breaker, fishy, scallop, cloudlet

GAL, GAL_D, INDIGO, CREAM, BRASS = '#b9683a', '#7c3f22', '#2c4472', '#f6efe0', dict(col='#f0cf8a', dark='#9a6a34')


# ================================================================ cloth and things
@painter
def is_quilt(c, seed=3):
    """a jacket sewn from every cloth the house ever had: patches, running stitches, a little pattern here and there"""
    w = .047
    r = np.tile(C('#e9dcc0'), (len(c.s), 1))
    pal = ['#b9683a', '#8a4a2c', '#2c4472', '#eadfc6', '#d7a25c', '#6f8f74', '#3f7288', '#c98a6a']
    row = np.floor(c.y / w)
    x = c.x + .37 * w * (row % 3)
    wide = w * (1 + .5 * ((row * 7) % 2))
    i = np.floor(x / wide)
    u, v = x - (i + .5) * wide, c.y - (row + .5) * w
    k = (np.floor(vnoise(i * 3.71 + .5, row * 5.33 + .5, seed) * 997) % len(pal)).astype(int)
    r = np.array([C(q) for q in pal])[k]
    r = over(r, '#fff6e2', pat_dots(u, v, .0135, .0017) * (k == 2) * .9)
    r = over(r, '#f2d9a8', pat_flower(u, v, .024, .0068, 5) * (k == 1) * .8)
    r = over(r, '#2c4472', (aa(np.abs(((u / .0075) % 1) - .5) * .0075 - .0010, .0004)) * (k == 3) * .7)
    r = over(r, '#e9fbf7', pat_wave(u, v, .018) * (k == 6) * .75)
    r = over(r, '#fff0d0', pat_rhomb(u, v, .014, .0006) * (k == 0) * .5)
    d = np.minimum(wide / 2 - np.abs(u), w / 2 - np.abs(v))
    r = r * (1 - .34 * smooth(.0030, .0, d))[:, None]
    st = band(d, .0042, .0056, .0004) * ((np.where(wide / 2 - np.abs(u) < w / 2 - np.abs(v), v, u) / .0058) % 1 < .58)
    r = over(r, '#fffaf0', st * .85)
    puff = smooth(.0, .018, d)
    r = r * (.90 + .14 * puff)[:, None]
    return shade_ao(c, r, .5), 0.


@painter
def is_gal(c, col=GAL, deep=GAL_D, hem=0., trim=None, flat=False, seed=1, stitch='#e9d3a8'):
    """cloth dyed in persimmon juice: never the same brown twice"""
    if flat:
        c.dim = (.52, .52)
        c.s, c.t = c.p[:, 0] / .52 + .5, (c.p[:, 1].max() - c.p[:, 1]) / .52
        c.x, c.y = c.s * .52, c.t * .52
    r = cloth(c, col, folds=0, ao=.5, seed=seed)
    q = fbm(c.x * 11 + seed, c.y * 3.2, 4, seed + 3)
    r = lerp(r, r * C('#8a5a48') * 1.35, (smooth(.40, .75, q) * .55)[:, None])
    r = lerp(r, shade_ao(c, np.tile(C('#dc9a5c'), (len(c.s), 1)), .5), (smooth(.50, .24, q) * .40)[:, None])
    r = strokes(c, r, 9, seed + 2, (.1, .9, .15, .9), (58, 122), (.04, .09), (.0018, .005), .20, wrap=not flat)
    if hem:
        d = c.dim[1] - c.y
        r = over(r, trim or deep, smooth(hem + .0008, hem - .0008, d))
        r = over(r, stitch, band(d, hem * 1.12, hem * 1.12 + .0016, .0004) * ((c.x / .0062) % 1 < .6) * .9)
    return r, 0.


@painter
def is_edge(c, col=GAL_D, stitch='#e9d3a8'):
    """narrow seam band"""
    r = cloth(c, col, folds=0, ao=.45, seed=3)
    d = np.minimum(c.x, c.dim[0] - c.x)
    return over(r, stitch, band(d, c.dim[0] * .22, c.dim[0] * .22 + .0014, .0004) * ((c.y / .0062) % 1 < .6) * .85), 0.


@painter
def is_gourd(c, net=True):
    """a dried gourd, brown from the smoke of the fire, in its net"""
    y = c.p[:, 1]
    r = lerp(np.tile(C('#c98f42'), (len(y), 1)), C('#f2cf86'), smooth(.25, .80, fbm(c.s * 7, c.t * 5, 4, 3))[:, None])
    r = lerp(r, C('#7c4a22'), (smooth(.62, .92, fbm(c.s * 9 + 4, c.t * 7, 3, 8)) * .7)[:, None])
    r = over(r, '#fff3cf', smooth(.55, .95, c.n[:, 1]) * .25)
    if net:
        n, th = 8, np.pi * c.t
        w = np.maximum(np.sin(th), .18)
        a, b = np.abs(((c.s * n + c.t * 3.5) % 1) - .5) * 2, np.abs(((c.s * n - c.t * 3.5) % 1) - .5) * 2
        g = np.maximum(smooth(1 - .17 / w, 1 - .10 / w, a), smooth(1 - .17 / w, 1 - .10 / w, b))
        r = r * (1 - .35 * np.maximum(smooth(1 - .27 / w, 1 - .10 / w, a), smooth(1 - .27 / w, 1 - .10 / w, b)))[:, None]
        r = over(r, '#f2e6c8', g)
    return shade_ao(c, r, .45), .2


@painter
def is_wicker(c, col='#d9ab62', dark='#7e5226', w=.0125, h=.0085):
    """split bamboo, woven over and under"""
    i, j = np.floor(c.x / w), np.floor(c.y / h)
    u, v = (c.x / w) % 1 - .5, (c.y / h) % 1 - .5
    up = ((i + j) % 2) == 0
    k = np.where(up, np.cos(u * np.pi) * smooth(.52, .36, np.abs(v)), np.cos(v * np.pi) * smooth(.52, .36, np.abs(u)) * .82)
    t = .84 + .32 * vnoise(np.where(up, j, i) * 7.7 + .5, np.where(up, 3., 9.), 4)
    r = lerp(np.tile(C(dark), (len(u), 1)), C(col) * 1., np.clip(k, 0, 1)[:, None]) * t[:, None]
    return shade_ao(c, r, .5), .12


@painter
def is_vine(c, col='#8a6a3c', dark='#3c2a18', n=64, rows=26):
    """a hat plaited from the vines of the hills: ribs that run out from the crown, one endless spiral round them"""
    a = np.abs(((c.s * n) % 1) - .5) * 2
    q = (c.t * rows + c.s) % 1
    b = np.abs(q - .5) * 2
    wv = ((np.floor(c.s * n) + np.floor(c.t * rows + c.s)) % 2)
    r = lerp(np.tile(C(col), (len(a), 1)), C(dark), (np.maximum(smooth(.62, 1., a) * .55, smooth(.55, 1., b) * .85))[:, None])
    r = r * (.86 + .22 * wv)[:, None] * (.90 + .2 * vnoise(c.s * 90, c.t * 30, 3))[:, None]
    return shade_ao(c, r, .45), .12


@painter
def is_fruit(c):
    """a tangerine"""
    n = c.n[:, 1] * .5 + .5
    r = lerp(C('#dd5f12'), C('#ffac2e'), smooth(.1, .8, n)[:, None])
    r = r * (.93 + .10 * vnoise(c.p[:, 0] * 420, c.p[:, 1] * 420 + c.p[:, 2] * 300, 3))[:, None]
    r = over(r, '#fff2c4', smooth(.80, .92, n) * .7)
    return shade_ao(c, r, .4), .2


@painter
def is_leaf(c, a='#2f7a45', b='#86c05a'):
    u = np.abs(c.s - .5) * 2
    r = lerp(C(a), C(b), smooth(.0, 1., c.t)[:, None])
    r = r * (1 - .22 * smooth(.55, .95, np.abs(((c.t * 7 - u * 1.6) % 1) - .5) * 2))[:, None]
    return over(r, '#dff0a8', aa(u - .09, .05) * .8), .2


@painter
def is_petal(c, a='#c01030', b='#ff5d66'):
    u = (c.s - .5) * 2
    r = lerp(C(a), C(b), smooth(.05, .85, c.t)[:, None])
    r = r * (1 - .14 * smooth(.5, 1., np.abs(((c.s * 9) % 1) - .5) * 2) * smooth(.9, .2, c.t))[:, None]
    r = over(r, '#ffc2c0', smooth(.88, 1., c.t) * .55 * (1 - .4 * np.abs(u)))
    return r, .05


@painter
def is_stamen(c):
    r = lerp(C('#fff2c8'), C('#ffc52e'), smooth(.55, .80, c.t)[:, None])
    q = np.abs(((c.s * 12) % 1) - .5) * 2
    return r * (1 - .35 * smooth(.5, 1., q))[:, None], .1


@painter
def is_paper(c, coins=True):
    """a strip of white paper, cut with round coins and little slits"""
    y = c.y
    r = cloth(c, '#fffdf8', folds=0, ao=.35, seed=2)
    w = c.dim[0]
    u, v = c.x - w / 2, ((y / (w * 1.25)) % 1 - .5) * w * 1.25
    if coins:
        d = np.hypot(u, v)
        r = over(r, '#c9bfd2', band(d, w * .20, w * .33, .0005) * .95)
        r = over(r, '#c9bfd2', aa(np.maximum(np.abs(u), np.abs(v)) - w * .075, .0005) * .95)
    d = np.minimum(c.x, w - c.x)
    return over(r, '#d8404e', band(d, .0004, .0018, .0003)), 0.


@painter
def is_five(c, k=0):
    """one of the five colours, gold at the end"""
    col = ('#d8364a', '#f3c33c', '#2f8a6a', '#2f5fae', '#fbf6ea')[k]
    r = cloth(c, col, grad=(tuple(np.array(C(col)) * .62), .2, 1.2), folds=0, ao=.4, seed=4 + k)
    r = strokes(c, r, 7, 6 + k, (.2, .8, .0, .85), (80, 100), (.05, .12), (.0015, .004), .24, wrap=False)
    y = c.dim[1] - c.y
    sh = Sheet(c.x, y)
    blossom(sh, c.dim[0] / 2, .030, c.dim[0] * .30, '#ffffff' if k < 4 else '#d8364a', '#ffe7c2' if k < 4 else '#ff8a7c', 5)
    r = sh.on(r)
    g = band(y, .0025, .0055, .0004) + band(y, .0530, .0550, .0004)
    return gild(r, c, np.maximum(g, sh.g))


@painter
def is_coat(c, col='#c81f38', deep='#7c0f28', hem=.075):
    """the red coat: camellias climb up from a dark blue hem"""
    y = c.dim[1] - c.y
    r = cloth(c, col, grad=(deep, -.2, .75), folds=0, ao=.5, seed=6, cool=(.86, .72, .90))
    r = strokes(c, r, 20, 4, (0, 1, .05, .9), (72, 108), (.07, .18), (.003, .008), .26, wrap=False)
    sh = Sheet(c.x, y)
    W = c.dim[0]
    q = np.random.RandomState(7)
    n = max(2, int(round(W / .15)))
    for i in range(n):
        x0 = (i + .5) / n * W
        h = (.30 if i % 2 else .22) + q.uniform(-.02, .03)
        bend = q.choice([-1, 1]) * .022
        bough(sh, [(x0, .02), (x0 + bend, h * .35), (x0 - bend * .6, h * .7), (x0 + bend * .5, h)], .0042, .0012, '#4a1820', gold=True)
        for k, (t, sd) in enumerate(((.30, 1), (.48, -1), (.66, 1), (.82, -1))):
            leaf(sh, x0 + bend * np.sin(t * 5) + sd * .004, h * t, 90 - sd * 48, .034, .017, '#1f5a44', '#6fae6a')
        for t, R, dx in ((.38, .026, -.022), (.72, .021, .020), (1., .018, 0)):
            blossom(sh, x0 + dx, h * t, R, '#fff3ec', '#ff9a94', 6, rot=q.uniform(0, 60), heart='#f6c64a')
    r = sh.on(r)
    r = over(r, '#1f2c56', smooth(hem + .0008, hem - .0008, y))
    r = over(r, '#8fb7e6', pat_wave(c.x, y - .012, .034) * (y < hem - .010) * (y > .010) * .8)
    e = np.minimum(c.x, W - c.x)
    return gild(r, c, np.maximum(sh.g, np.maximum(band(y, hem + .001, hem + .0035, .0004) + band(y, .004, .0062, .0004), band(e, .0018, .0040, .0004))))


@painter
def is_coatbody(c, col='#c81f38', deep='#7c0f28'):
    c.dim = (.52, .52)
    c.s, c.t = c.p[:, 0] / .52 + .5, (c.p[:, 1].max() - c.p[:, 1]) / .52
    c.x, c.y = c.s * .52, c.t * .52
    r = cloth(c, col, folds=0, ao=.5, seed=6, cool=(.86, .72, .90))
    r = strokes(c, r, 9, 4, (.14, .86, .2, .85), (50, 130), (.03, .08), (.0015, .0045), .18, wrap=False)
    sh = Sheet(c.p[:, 0], c.p[:, 1])
    for sx in (-1, 1):
        for x, y, R, a in ((.092, 1.205, .024, 0), (.072, 1.160, .017, 30)):
            leaf(sh, sx * x, y, 90 + sx * 130, .034, .016, '#1f5a44', '#6fae6a')
            leaf(sh, sx * x, y, 90 - sx * 40, .030, .015, '#1f5a44', '#6fae6a')
            blossom(sh, sx * x, y, R, '#fff3ec', '#ff9a94', 6, rot=a, heart='#f6c64a')
    r = sh.on(r)
    return gild(r, c, sh.g)


@painter
def is_trim(c, col='#1f2c56', g=1.):
    """dark band with a gold line on both sides and small flowers between them"""
    r = cloth(c, col, folds=0, ao=.4, seed=3)
    w = c.dim[0]
    m = np.abs(c.x - w / 2)
    k = pat_flower(c.x - w / 2, c.y, w * 1.05, w * .26, 5, 0) * .9
    return gild(r, c, np.maximum(band(m, w * .40, w * .46, .0004), k) * g)


@painter
def is_white(c, fold=14, trim=None, hem=0., tint='#dfe8f4', deep=None):
    """fine white ramie"""
    y = c.dim[1] - c.y
    r = cloth(c, '#fdfcfa', grad=None if deep is None else (deep, .3, 1.15), folds=0, ao=.45, seed=5, cool=(.76, .82, .96))
    r = strokes(c, r, fold, 3, (0, 1, .05, .95), (70, 110), (.06, .15), (.003, .008), .22)
    r = lerp(r, r * C(tint), .25)
    if hem:
        r = over(r, trim, smooth(hem + .0008, hem - .0008, y))
        return gild(r, c, band(y, hem + .001, hem + .0026, .0004))
    return r, 0.


@painter
def is_sea(c, top='#f7fffc', mid='#8fe0dc', low='#1f9fb0', deep='#184f8c', rows=3, fish=True):
    """the sea in the gown of its goddess: white wind above, turquoise water below, one wave behind the other, silver fish, shells on the hem"""
    y, t, W = c.dim[1] - c.y, c.t, c.dim[0]
    r = lerp(np.tile(C(top), (len(t), 1)), C(mid), smooth(.22, .56, t)[:, None])
    r = lerp(r, C(low), smooth(.52, .80, t)[:, None])
    r = lerp(r, C(deep), smooth(.78, 1.0, t)[:, None])
    f = ridge(c.s * 34 + .5 * np.sin(t * 4), t * 2.0, 3, 4)
    r = r * (1 - .13 * smooth(.78, .97, f) * smooth(.02, .2, t))[:, None]
    from characters.yeoul import _ripples
    r = over(r, '#ffffff', _ripples(c.x, y, .10, .0008) * .38 * smooth(1., .6, t))
    r = shade_ao(c, r, .42, (.74, .84, .99))
    sh = Sheet(c.x, y)
    q = np.random.RandomState(11)
    if fish:                                                       # a shoal goes round her, silver and gold
        n = int(W / .155)
        for i in range(n):
            k = i % 3
            fishy(sh, (i + .5) * W / n, c.dim[1] * (.36, .46, .30)[k], (.074, .056, .064)[k], (10, -6, 14)[k], (('#ffffff', '#e9fbff', '#7fe0e6'), ('#ffd27a', '#fff3cf', '#ffffff'), ('#ffffff', '#cdf6f6', '#4fb9d0'))[k])
    sets = (('#3fb6c6', '#7fdcdc', '#e2fbf6'), ('#2489b6', '#49c2cc', '#c9f5ee'), ('#1a5fa0', '#2fabc2', '#a8ece3'))
    for k in range(rows):
        s = (.105, .125, .140)[k % 3]
        n = int(np.ceil(W / (s * 1.02)))
        for i in range(-1, n + 1):
            breaker(sh, (i + .5 * (k % 2)) * W / n, .165 - k * .072, s * (1 - .12 * (i % 2)), sets[k % 3])
    sh.put('#f4e4ba', smooth(.0155, .0148, y))
    for i in range(int(W / .085)):
        scallop(sh, (i + .5) * .085, .020, .0165, 90 + 12 * ((i % 3) - 1))
    r = sh.on(r)
    return gild(r, c, np.maximum(sh.g, band(y, .0158, .0178, .0004)))


@painter
def is_breeze(c, a='#ffffff', b='#8fe6e2', end=True):
    """the floating shawl: thin silk that the wind has taken"""
    d = np.minimum(c.x, c.dim[0] - c.x)
    r = lerp(np.tile(C(a), (len(c.s), 1)), C(b), (.5 - .5 * np.cos(c.t * 2 * np.pi * 3.5) * .7)[:, None])
    r = strokes(c, r, 26, 6, (.1, .9, .0, 1.), (82, 98), (.08, .22), (.002, .006), .20, wrap=False)
    r = over(r, '#ffffff', aa(np.abs(np.abs(((c.y + .010 * np.sin(c.x * 60)) / .0135) % 1 - .5) - .25) * .0135 - .0008, .0005) * smooth(.3, .9, np.abs(((c.y / .30) % 1) - .5) * 2) * .55)
    return gild(shade_ao(c, r, .3, (.74, .84, .99)), c, band(d, .0012, .0032, .0004))


@painter
def is_wool(c, col='#d3ab84', deep='#8d5f48', fringe=.0):
    """a shawl knitted thick and worn for forty winters"""
    u, v = (c.x / .0085) % 1 - .5, (c.y / .0105 + np.abs((c.x / .0085) % 1 - .5) * .9) % 1 - .5
    r = cloth(c, col, grad=(deep, .0, 1.2), folds=0, ao=.5, seed=3)
    r = r * (.84 + .26 * np.cos(u * np.pi) * smooth(.5, .15, np.abs(v)))[:, None]
    q = (c.y / .060) % 1
    r = over(r, '#f4ead2', band(q, .08, .18, .02) * .75)
    r = over(r, '#2f6f78', band(q, .50, .62, .01) * .8)
    if fringe:
        y = c.dim[1] - c.y
        k = smooth(.55, .9, np.abs(((c.x / .0065) % 1) - .5) * 2) * (y < fringe)
        r = r * (1 - .5 * k)[:, None]
    return r, 0.


@painter
def is_basalt(c, col='#6f747d', deep='#3c414c'):
    """rock of the island, full of holes"""
    x, y, z = c.p.T
    f = fbm(x * 26 + z * 19, y * 26 + 3, 3, 4)
    r = lerp(np.tile(C(deep), (len(x), 1)), C(col), smooth(.25, .75, f)[:, None])
    h = vnoise(x * 210 + z * 160 + 4, y * 210 + z * 60, 7)
    r = r * (1 - .55 * smooth(.74, .84, h))[:, None]
    r = over(r, '#a9aeb6', smooth(.55, .95, c.n[:, 1]) * .45)
    return shade_ao(c, r, .55), .05


# ================================================================ parts
def camellia(r, seed=0, inner=True, **kw):
    """an open camellia in the XY plane, its golden heart towards +Z"""
    out = []
    for k, (n, lift, L, w) in enumerate(((5, .26, 1., 1.06), (4, .56, .70, .84)) if inner else ((6, .45, 1., .98),)):
        for i in range(n):
            a = 2 * np.pi * (i + .5 * k) / n + seed
            d, z = np.array([np.cos(a), np.sin(a), 0]), np.array([0, 0, 1.])
            P = np.array([d * r * .10, d * r * .46 * L + z * r * lift * .30, d * r * .82 * L + z * r * lift * .62, d * r * 1.0 * L + z * r * lift * .58])
            P = spline(P, 5)
            out.append(ribbon(P, z - d * lift * .9, r * w * np.array([.34, .86, 1.10, 1.0, .46]), r * .020, 'is_petal', cross=3, bulge=-r * .11, share='ptl', **kw))
    out.append(orient_out(lathe([(0, .50 * r), (.20 * r, .52 * r), (.31 * r, .44 * r), (.23 * r, .22 * r), (.16 * r, .02 * r)], 10, 'is_stamen', share='stm').xform(R=rot([1, 0, 0], 90)), np.array([[0, 0, r * .2]])))
    return out


def whiskers(ch, L=.05, w=.0125, n=17, span=66, out=.036, drop=.018, sw=.0085, spring=True):
    """a full beard in two layers along the jaw and a moustache of six strands"""
    h = ch.hair
    ids = ch.rig.chain('beard', 'Head', [(0, 1.515, -.085), (0, 1.515 - L * .5, -.110), (0, 1.515 - L, -.105)], stiffness=1.3, drag=.5, gravity=.4)
    fv = np.vstack([p['v'] for k, p in ch.base.face.items() if k.startswith('Face_SKIN')])
    for lay, (dl, m, up_) in enumerate(((1., n, .0), (.66, n - 3, .009))):
        for i, ph in enumerate(np.linspace(-span, span, m)):
            q = abs(ph) / 62
            y = 1.531 - .004 * np.cos(np.radians(ph)) + q ** 2 * .040 + up_ * (1 - .5 * q)
            d = np.array([-np.sin(np.radians(ph)), 0, -np.cos(np.radians(ph))])
            s = (fv[np.abs(fv[:, 1] - y) < .008] @ d).max()
            c0 = np.array([0, y, 0]) + d * (s - .005)
            ln = L * dl * (1 - .60 * min(q, 1.06) ** 1.3) * (1 + .10 * (-1) ** i)
            P = [c0, c0 + d * (.011 + .003 * lay) + [0, -ln * .22, 0], np.array([c0[0] * .86, y - ln * .62, c0[2] - .009 - .003 * lay]), np.array([c0[0] * .58, y - ln, c0[2] * .97])]
            h.lock(np.array(P), w, .42, 'spike', 8, chain=ids if spring else None, t0=.2, up=d, nblend=.3)
    for sg in (-1, 1):
        for k, q in enumerate((((-.0015, 1.5705, -.1135), (.015, 1.5700, -.1170), (.032, 1.5625, -.1085), (.046, 1.5570, -.0930)), ((-.0015, 1.5680, -.1140), (.013, 1.5655, -.1180), (.029, 1.5570, -.1110), (.043, 1.5465, -.0975)), ((-.0010, 1.5660, -.1135), (.009, 1.5615, -.1175), (.021, 1.5540, -.1145), (.033, 1.5420, -.1050)))):
            q = np.array(q) * [sg, 1, 1]
            x = np.linspace(0, 1, 4)
            q[:, 0] += sg * x ** 2 * (out - .036)
            q[:, 1] -= x ** 2 * (drop - .018)
            h.lock(q, sw * (.66 - .05 * k), .75, 'spike', 10, up=(sg * .2, .3, -1), nblend=.2)


def sprig(p, d, n, L=.05, w=.024, col=None):
    """one leaf from p along d, its face to n"""
    p, d, n = np.asarray(p, float), nz(np.asarray(d, float)), nz(np.asarray(n, float))
    P = spline(np.array([p, p + d * L * .5 + n * L * .10, p + d * L - n * L * .04]), 5)
    return ribbon(P, n, w * np.array([.18, .82, 1., .66, .06]), .0016, 'is_leaf', cross=3, bulge=-.0022, share='lf', **(dict(a=col[0], b=col[1]) if col else {}))


def tangerine(r, lf=True):
    out = [sphere((0, 0, 0), r, 10, 7, 'is_fruit', (1.06, .86, 1.06), share='frt')]
    if lf:
        out.append(sprig((0, r * .84, 0), (.9, .45, .2), (-.3, 1, 0), r * 1.35, r * .72))
    return out


def basket(w, d, h, flare=1.14, n=28, wall=.008, full=.72, paint='is_wicker', **kw):
    """square basket with round corners: wall, rim and the inside down to what fills it. The bottom is at the origin"""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    sq = lambda q, y, o=0.: np.stack([np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .55 * (w / 2 * q + o), np.full(n, y), np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .55 * (d / 2 * q + o)], 1)
    R = [sq(.02, 0), sq(.90, 0), sq(1., .012), sq(lerp(1, flare, .5), h * .5), sq(flare, h)]
    ax = np.array([[0, y, 0] for y in np.linspace(.01, h, 9)])
    out = [orient_out(loft(np.array(R), True, paint, **kw), ax)]
    i = orient_out(loft(np.array([sq(flare, h, -wall), sq(lerp(1, flare, full), h * full, -wall), sq(.02, h * full)]), True, paint, **kw), ax)
    i.f = i.f[:, ::-1]
    i.outline = np.full(len(i.v), -1.)
    out.append(i)
    e = sq(flare, h, -wall * .5)
    out.append(tube(np.vstack([e, e[:1]]), wall * .95, 6, paint='rope', turns=70, col='#c9964e', dark='#6a4420', cap=False))
    return out


def knit(ms, R=None, t=None):
    for m in ms:
        m.xform(R=R, t=t)
    return ms


def gourd_float(ch, c, r, bone):
    """the old float: a real gourd in a net, its stub to the side"""
    R_ = rot([0, 0, 1], -62) @ rot([0, 1, 0], 20)
    pr = [(0, 1.34), (.13, 1.33), (.15, 1.20), (.24, 1.05), (.55, .88), (.84, .55), (.98, .08), (.94, -.38), (.72, -.74), (.38, -.93), (0, -.98)]
    g = orient_out(lathe([(q * r, y * r) for q, y in pr], 24, 'is_gourd'), np.array([[0, y * r, 0] for y in np.linspace(-.9, 1.3, 15)]))
    ch.add(g.xform(R=R_, t=c), bone=bone)
    a = np.linspace(0, 2 * np.pi, 27)
    for q, y in ((1.005, .10), (.64, .84)):
        ch.add(tube(np.stack([np.sin(a) * r * q, np.full(27, r * y), np.cos(a) * r * q], 1), .0058, 6, paint='rope', turns=60, col='#f3e6c8', dark='#a58552', cap=False).xform(R=R_, t=c), bone=bone)


def kerchief(ch, lo, tail=True, paint='ye_kerchief', h=.026, **kw):
    """a cloth over the whole head; lo = its lower edge as [(|phi|, elevation)]. Knotted at the nape"""
    H = ch.head
    ph = np.linspace(-180, 180, 44, endpoint=False)
    l = np.interp(np.abs(ph), *np.array(lo, float).T)
    h = h + .010 * smooth(70, 30, np.abs(ph))                     # clear of the hair over the brow
    R = np.array([H.at(ph, lerp(l, 89, k), h + .010 * np.sin(np.pi * min(k * 1.2, 1)) + .0022 * np.sin(ph * .25 + k * 9) * (k < .95)) for k in (1., .78, .56, .36, .18, .05, 0)])
    m = orient_out(loft(R, True, paint, **kw), H.c[None])
    ch.add(m, bone='Head')
    e = H.at(ph, l - .5, h + .001)
    if tail:
        k0 = H.at(180, l[0] - 2, h[0] + .010)[0]
        ch.add(sphere(k0, .0150, 10, 7, paint, (1.2, .9, .9), **kw), bone='Head')
        for i, (dx, L) in enumerate(((.040, .135), (-.034, .110))):
            path = [k0, k0 + [dx * .6, -.014, .026], k0 + [dx, -L * .55, .040], k0 + [dx * 1.25, -L, .034]]
            ch.add(hang(ch.rig, f'kerch{i}', 'Head', path, np.interp(np.linspace(0, 1, 14), [0, .35, .9, 1], [.018, .040, .050, .030]), 3, (0, 0, 1), paint, spring=dict(stiffness=.7, drag=.4, gravity=.6), **kw))
    return e


def long_hair(ch, L=.85, line=None, layers=((.010, 15, .030, 1.0), (.018, 14, .028, .94), (.025, 11, .026, .86)), flare=.0, grav=.55, prof='curtain', wave=.0, seed=8, back=.018, n=17, lowest=None):
    """loose hair down the back in layers on seven spring chains. L = length below the nape"""
    h, H = ch.hair, ch.head
    h.cap(line or [(-180, -46), (-150, -45), (-125, -40), (-100, -8), (-80, 8), (-55, 32), (-25, 47), (0, 49), (25, 47), (55, 32), (80, 8), (100, -8), (125, -40), (150, -45)], .006)
    keys = [-155, -118, -84, 84, 118, 155, 180]
    chains = {}
    js = (.02, .24, .50, .76, 1.) if L > .8 else (.03, .34, .67, 1.)
    for ph in keys:
        a0 = H.at(ph, -28 if abs(ph) > 100 else -4, .014)[0]
        d = nz(np.array([a0[0], 0, a0[2] - H.c[2]]))
        pts = [a0]
        for k in js[1:]:
            y = 1.36 - L * k
            o = .012 + .032 * min(k * 2, 1) + flare * k ** 1.5
            pts.append(np.array([a0[0] * (.98 if abs(ph) < 100 else 1.08), y, a0[2]]) + d * o + [wave * np.sin(k * 7 + ph), 0, (back if abs(ph) > 100 else back + .012) + flare * .6 * k])
        chains[ph] = ch.rig.chain(f'hb{ph + 180}', 'Head', pts, stiffness=.75, drag=.45, gravity=grav, collide='back')
        chains[(ph, 'p')] = np.array(pts)
    rng = np.random.RandomState(seed)
    for layer, (lift, cnt, wd, len_) in enumerate(layers):
        for i in range(cnt):
            ph = lerp(-178, 178, (i + .5 * (layer % 2) + .25) / cnt)
            if abs(ph) < 74:
                ph = np.sign(ph) * (74 + (74 - abs(ph)) * .5)
            kk = min(keys, key=lambda k: abs((k - ph + 180) % 360 - 180))
            cp = chains[(kk, 'p')]
            p = H.flow((ph * .55 if abs(ph) < 120 else ph, 78), (ph, -20 if abs(ph) > 100 else 2), 6, (.010 + lift * .4, lift), .006)
            off = p[-1] - cp[0]
            sp = 1 + .25 * np.linspace(0, 1, len(cp) - 1)[:, None]
            q = cp[1:] + off * [1, 0, 1] * sp
            if wave:
                q[:, 0] += wave * .7 * np.sin(np.arange(len(q)) * 2.1 + i * 1.7)
            q[-1, 1] += (1 - len_) * L * .8 + rng.uniform(-.02, .02)
            h.lock(np.vstack([p, q]), wd * rng.uniform(.9, 1.08), .26, prof, n, chain=chains[kk], t0=.34, nblend=.6, up=None)
    return chains


# ================================================================ the head diver
def deogi(out):
    """상군 할망 덕이: 물질 예순 해. 누비 조각 저고리, 이마의 왕눈, 등에는 박 테왁"""
    ch = Char('deogi', 'Female', skin='#efcdb4', seed=31, face=dict(skin='#efcdb4', brow='#b5aeb0', lash='#4a3638', eye_h=.76, eye_w=1.0, eye_tilt=-6., jaw=1.03, blush_k=.50, blush='#dd8468', lip='#c9766a', fringe=.25, fringe_k=.2, age=.85))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.26); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .30)
    ch.skin_area(['Lleg', 'Rleg'], lambda v: .60 - v[:, 1]); ch.skin_area(['Lfoot', 'Rfoot'])
    jeogori(ch, '#fbf7ee', '#fbf7ee', INDIGO, 'roll', gorm=False, hemy=1.10, off=.0075)

    # quilted jacket of patches, open in front, half sleeves
    def coat(v):
        x, y, z = v.T
        ax = np.abs(x)
        return np.minimum.reduce([y - 1.030, np.where(z < 0, ax - np.interp(y, [1.03, 1.18, 1.25, 1.30, 1.345], [.060, .050, .054, .062, .074]), 1),
                                  np.where(y > 1.335, np.hypot(x, z - .010) - np.interp(y, [1.335, 1.36], [.050, .074]), 1)])
    fat = lambda v: .007 * smooth(1.25, 1.10, v[:, 1])
    vs = B.shell(TOP, under(coat, .135), off=.022, it=7, fat=fat, paint='is_quilt')
    ch.add(tuck(vs, 1.22, .088, .108), *TOP); ch.add(lining(vs, .003, 'plain', col='#8a4a2c', size=(48, 48)))
    vt = Bvh(vs.v, vs.f)
    e = np.array([(.045, 1.366, .058), (.072, 1.346, .012), (.071, 1.318, -.036), (.060, 1.270, -.080), (.053, 1.200, -.118), (.055, 1.120, -.116), (.061, 1.034, -.112)])
    P = spline(np.vstack([e[::-1] * [-1, 1, 1], [(0, 1.372, .075)], e]), 64)
    Q, N, _, _ = vt.near(P)
    ch.add(fur_ring(Q + N * .002, .0095, 7, 64, closed=False, bump=.05, seed=3, paint='is_edge', col=INDIGO), 'torso')
    r = B.ring_y(1.033, 56, .030, convex=1.)
    r = np.roll(r, -28, 0)
    r = r[(r[:, 2] > 0) | (np.abs(r[:, 0]) > .060)]
    ch.add(fur_ring(r, .0092, 7, 48, closed=False, bump=.05, seed=5, paint='is_edge', col=INDIGO), 'torso')
    for S in 'LR':
        sl = B.sleeve(S, np.array([.078, .10, .14, .18, .215, .24, .252]), [.020, .027, .034, .040, .044, .043, .036], 20, drop=np.array([0, .003, .008, .014, .020, .022, .020]), wr=.0022, wn=2.6, paint='is_quilt', share='qsl')
        ch.add(sl, S + 'arm', smooth_w=2); ch.add(lining(sl, .004, 'plain', col='#8a4a2c', size=(48, 48)))
        rr = B.ring_x(.250, 22, .038, S + 'arm')
        rr[:, 1] -= np.clip(-np.cos(np.linspace(0, 2 * np.pi, 22, endpoint=False)), 0, 1) ** 1.2 * .020
        ch.add(fur_ring(rr, .0085, 7, 30, bump=.05, seed=7, paint='is_edge', col=INDIGO), S + 'arm')
        ch.add(B.sleeve(S, [.420, .425, .44, .47, .50, .518, .524], [.003, .0068, .0062, .0056, .0062, .0078, .003], 16, paint='ye_wrap', share='wrp'), S + 'arm')

    # sash, dark diving trousers, bare shins, straw sandals
    sash = np.array([B.ring_y(y, 40, o, convex=1.) for y, o in ((1.100, .020), (1.094, .026), (1.065, .028), (1.040, .028), (1.032, .022))])
    ch.add(loft(sash, True, 'nb', flip=True, col='#c2553c', deep='#8a3626', fold=10), 'torso')
    ch.add(B.shell(['torso'], lambda v: 1.06 - v[:, 1], off=.0065, it=3, paint='plain', col='#26386a'), 'torso')
    for S, sd in (('L', 0), ('R', 2)):
        ch.add(baggy(ch, S, [.90, .87, .82, .76, .70, .64, .59, .555, .545, .5435], [.008, .014, .020, .025, .029, .032, .034, .035, .033, .026], 24, .0035, 7, sd, 'ye_shorts', share='shs'), S + 'leg', smooth_w=2)
        sole(ch, S, '#b9683a')
        rg = B.ring_leg(.150, 24, .004, S + 'leg')
        ch.add(tube(np.vstack([rg, rg[:1]]), .0042, 6, paint='rope', turns=30, col='#f3e6c8', dark='#a58552', cap=False, share='ank'), S + 'leg')
    # a single great pearl on a cord: the sea gave it to her forty years ago
    P = spline([(0, 1.398, .056), (-.046, 1.386, .034), (-.064, 1.350, -.010), (-.044, 1.300, -.066), (0, 1.262, -.100), (.044, 1.300, -.066), (.064, 1.350, -.010), (.046, 1.386, .034)], 41, True)
    Q, N, _, _ = B.tree('torso').near(P)
    P = Q + N * .0125
    ch.add(tube(np.vstack([P, P[:1]]), .0020, 5, paint='plain', col='#7c3f22', cap=False), 'torso')
    q = P[np.argmin(P[:, 1])]
    ch.add(sphere(q + [0, -.014, -.006], .0135, 14, 9, 'ye_pearl'), 'torso')

    # iron bar at the right hip, net bag at the left
    R_ = rot([0, 1, 0], 128) @ rot([1, 0, 0], 13) @ rot([0, 0, 1], 5)
    o_ = np.array([.126, 1.030, -.100])
    for m in (extrude_poly([(-.010, -.06), (-.0125, -.22), (-.018, -.265), (-.010, -.285), (.010, -.285), (.018, -.265), (.0125, -.22), (.010, -.06)], .006, .18, paint='ye_iron'),
              tube([(0, -.070, 0), (0, .032, 0)], .0115, 9, paint='rope', turns=12, col='#c98f42', dark='#6a4420', flat=.75), sphere((0, .038, 0), .0125, 10, 7, 'ye_pearl')):
        ch.add(m.xform(R=R_, t=o_), bone='Hips')

    # the gourd on her back, straps over both shoulders, the catch below it
    c = np.array([.010, 1.190, .262])
    gourd_float(ch, c, .128, 'UpperChest')
    for sg in (-1, 1):
        ch.add(tube(spline([(sg * .060, 1.318, .150), (sg * .082, 1.362, .060), (sg * .090, 1.345, -.030), (sg * .098, 1.240, -.124), (sg * .128, 1.120, -.066), (sg * .120, 1.095, .060), (sg * .062, 1.120, .165)], 26), .0078, 6, paint='rope', turns=36, col='#f3e6c8', dark='#a58552', flat=.65), 'torso')
    bt = c + [0, -.128, .004]
    ids = rig.chain('net', 'UpperChest', [bt + [0, .02, 0], bt + [0, -.05, .006], bt + [0, -.14, .010], bt + [0, -.215, .012]], stiffness=1.0, drag=.5, gravity=.8)
    a = np.linspace(0, 2 * np.pi, 18, endpoint=False)
    pr = [(.050, .016), (.070, .004), (.062, -.016), (.074, -.052), (.084, -.100), (.080, -.150), (.054, -.190), (.020, -.206), (0, -.208)]
    bag = loft(np.array([np.stack([r * np.sin(a), np.full(18, y), r * np.cos(a) * .80], 1) for r, y in pr]), True, 'ye_net')
    put_chain(ch, ids, orient_out(bag, np.array([[0, y, 0] for y in np.linspace(-.19, 0, 9)])).xform(t=bt), bt + [0, .02, 0], .235, 'UpperChest')
    a = np.linspace(0, 2 * np.pi, 23)
    put_chain(ch, ids, tube(np.stack([np.sin(a) * .069, 0 * a, np.cos(a) * .056], 1), .0055, 6, paint='rope', turns=36, col='#f3e6c8', dark='#a58552', cap=False).xform(t=bt + [0, .004, 0]), bt + [0, .02, 0], .235, 'UpperChest')

    # white hair under a white cloth, the big glass pushed up
    h = ch.hair
    cb, _ = hair_bun(ch, True, 1.0, sleek=True)
    ch.add(tube([cb + [-.070, .006, .006], cb + [.080, -.006, .006]], .0045, 8, paint='ye_iron'), bone='Head')
    ch.add(fan_shell(.022).xform(R=facing((-1, .2, .3)), t=cb + [-.074, -.006, .006]), bone='Head')
    h.fringe([(-34, 46, -56, 26, -70, 1.452, .012), (34, 46, 56, 26, 70, 1.452, .012), (-10, 48, -30, 38, -44, 1.502, .012), (8, 48, 26, 38, 42, 1.504, .012)], lift=.013, tuck=.009)
    kerchief(ch, [(0, 41), (30, 39), (55, 30), (75, 14), (95, 0), (125, -14), (180, -18)], h=.030)
    gl = np.array([(28, 51), (52, 46), (75, 36), (100, 22), (130, 8), (180, 2)], float)
    g_ = np.linspace(28, 332, 46)
    D = H.dir(g_, np.interp(np.minimum(g_, 360 - g_), gl[:, 0], gl[:, 1]))
    P = H.c + D * (H.rad_of(D) + lerp(.053, .0455, smooth(40, 90, np.minimum(g_, 360 - g_))))[:, None]
    ch.add(ribbon(P, nz(P - H.c), .0125, .003, 'plain', col='#3a2c28', mask=.25), bone='Head')
    c_ = H.at(0, 50, .056)[0]
    n = nz(nz(c_ - H.c) + [0, 0, -.45])
    Rg = facing(n)
    a = np.linspace(0, 2 * np.pi, 33)[:-1]
    ov = lambda k, z: np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .80 * .060 * k, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .80 * .0315 * k, np.full(32, z) + .0 - 2.6 * (np.cos(a) * .060 * k) ** 2 * -1], 1) @ Rg.T + c_
    rim = loft(np.array([ov(k, z) for k, z in ((.84, -.014), (1.02, -.012), (1.07, .000), (1.02, .0065), (.90, .0072), (.84, .0035))]), True, 'metal', **BRASS)
    ch.add(orient_out(rim, ov(.94, -.003)), bone='Head')
    lens = loft(np.array([ov(.90, .002), ov(.60, .0062), ov(.02, .0085)]), True, 'ye_lens')
    lens.st = np.stack([.5 + .5 * np.repeat([.95, .62, .02], 33) * np.tile(np.cos(np.linspace(0, 2 * np.pi, 33)), 3), .5 - .5 * np.repeat([.95, .62, .02], 33) * np.tile(np.sin(np.linspace(0, 2 * np.pi, 33)), 3)], 1)
    fn = np.cross(lens.v[lens.f[:, 1]] - lens.v[lens.f[:, 0]], lens.v[lens.f[:, 2]] - lens.v[lens.f[:, 0]])
    if (fn @ n).sum() < 0:
        lens.f = lens.f[:, ::-1]
    lens.front = True
    ch.add(lens, bone='Head')
    ch.finish(out, iris_of('brown'), dict(root='#cfcbd0', mid='#e2dfe4', tip='#f5f3f6', shine='#ffffff', dark=np.array([.72, .70, .78])), atlas=1024, density=620, hair_size=(256, 512))


# ================================================================ the stonecutter
@painter
def is_vest(c, col='#3c4150', deep='#232733'):
    """heavy cotton, stone dust in every fold"""
    c.dim = (.60, .60)
    c.s, c.t = c.p[:, 0] / .60 + .5, (c.p[:, 1].max() - c.p[:, 1]) / .60
    c.x, c.y = c.s * .60, c.t * .60
    r = cloth(c, col, folds=0, ao=.55, seed=9)
    r = strokes(c, r, 9, 5, (.14, .86, .2, .85), (50, 130), (.03, .08), (.0015, .0045), .18, wrap=False)
    w = .017
    for g in ((c.x + c.y) / w, (c.x - c.y) / w):            # quilting in lozenges
        r = over(r, '#8f97a8', aa(np.abs((g % 1) - .5) * w - .0006, .0004) * (((c.y / .0042) % 1) < .55) * .75)
    d = fbm(c.x * 16, c.y * 16 + 5, 4, 7)
    return over(r, '#b9bcc2', smooth(.58, .86, d) * .40), 0.


@painter
def is_apron(c, col='#8a5632'):
    r = np.tile(C(col), (len(c.s), 1)) * (.82 + .36 * fbm(c.x * 20, c.y * 14, 4, 4))[:, None]
    e = np.minimum(np.minimum(c.x, c.dim[0] - c.x), c.dim[1] - c.y)
    r = over(r, '#e9d3a8', band(e, .0055, .0072, .0004) * (((c.x + c.y) / .0066) % 1 < .6) * .9)
    r = r * (1 - .25 * smooth(.004, 0, e))[:, None]
    d = fbm(c.x * 30 + 2, c.y * 22, 3, 9)
    r = over(r, '#c9c6c2', smooth(.56, .85, d) * smooth(.1, .7, c.t) * .5)
    return shade_ao(c, r, .5), .25


def little_harubang(r):
    """a stone grandfather no taller than a finger"""
    pr = [(0, 1.62), (.34, 1.60), (.50, 1.48), (.56, 1.30), (.70, 1.25), (.72, 1.17), (.52, 1.13), (.55, .90), (.50, .72), (.40, .64), (.56, .50), (.62, .10), (.60, -.46), (.56, -.60), (0, -.62)]
    b = orient_out(lathe([(a * r, y * r) for a, y in pr], 16, 'is_basalt'), np.array([[0, y * r, 0] for y in np.linspace(-.5, 1.5, 15)]))
    out = [b]
    for sg in (-1, 1):
        out.append(sphere((sg * .20 * r, .98 * r, -.50 * r), .13 * r, 8, 6, 'is_basalt', share='hbe'))
        out.append(tube(spline([(sg * .56 * r, .36 * r, .0), (sg * .60 * r, .12 * r, -.30 * r), (sg * .16 * r, (.06 if sg > 0 else -.16) * r, -.62 * r)], 7), .10 * r, 6, paint='is_basalt', share='hba'))
    out.append(sphere((0, .84 * r, -.56 * r), .11 * r, 8, 6, 'is_basalt', (1.0, 1.5, 1.)))
    return out


def seokdol(out):
    """돌챙이 석돌: 마을의 돌담과 하르방을 쪼는 사람. 등에 큰 메, 허리에 정 다섯 자루"""
    ch = Char('seokdol', 'Male', skin='#dab394', seed=33, face=dict(skin='#dab394', brow='#2a211f', lash='#241c1c', eye_h=.84, eye_w=.98, eye_tilt=3., jaw=1.07, blush_k=.25, blush='#c96a50', lip='#b97862', fringe=.3, age=.30))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.25); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.66 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .115)

    def vest(v):
        x, y, z = v.T
        ax = np.abs(x)
        w = np.interp(y, [1.20, 1.28, 1.36, 1.42, 1.47], [0, .030, .050, .060, .066])
        op = np.where((z < -.002) & (y > 1.20), ax - w, 1)
        op = np.where(y > 1.44, np.minimum(op, np.hypot(x, z - .010) - np.interp(y, [1.44, 1.475], [.03, .070])), op)
        return np.minimum.reduce([y - 1.06, op, np.interp(y, [1.10, 1.20, 1.30, 1.40, 1.50], [.30, .165, .160, .158, .158]) - ax])
    vs = B.shell(TOP, vest, off=.014, it=7, fat=lambda v: .010 * smooth(1.22, 1.06, v[:, 1]), paint='is_vest')
    ch.add(vs, *TOP); ch.add(lining(vs, .003, 'plain', col='#232733', size=(48, 48)))
    vt = Bvh(vs.v, vs.f)
    for S, sg in (('L', -1), ('R', 1)):                           # bound armholes
        q = vs.v[(np.abs(vs.v[:, 0]) > .150) & (vs.v[:, 1] > 1.18) & (vs.v[:, 0] * sg > 0)]
        cen = np.array([sg * .158, 1.385, .012])
        an = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        ring = []
        for a in an:
            d = np.array([0, np.cos(a), np.sin(a)])
            k = ((q - cen) @ d)
            ring.append(cen + d * np.clip(k.max() if len(k) else .07, .05, .13))
        Q, N, _, _ = vt.near(np.array(ring))
        ch.add(tube(np.vstack([Q + N * .001, Q[:1] + N[:1] * .001]), .0068, 6, paint='is_edge', col='#b9683a', cap=False, share='arm'), *TOP)
    left = [(0, 1.482, .060), (-.050, 1.477, .036), (-.072, 1.452, -.006), (-.064, 1.400, -.066), (-.044, 1.320, -.112), (-.014, 1.235, -.126), (.030, 1.140, -.128)]
    right = [(-p[0], p[1], p[2]) for p in left[:-1]]
    ch.add([surf_ribbon(right, vt, .026, .0020, 28, .0035, 'is_edge', share='col', col='#b9683a'), surf_ribbon(left, vt, .026, .0055, 32, .0035, 'is_edge', share='col', col='#b9683a')], 'torso')

    # forearms wrapped in hemp
    for S in 'LR':
        ch.add(B.sleeve(S, np.array([.392, .398, .42, .47, .52, .565, .590, .596]) * 1.08, [.003, .009, .009, .008, .008, .009, .010, .004], 18, paint='wrap_cloth', col='#e3d6bd', turns=8, share='wrp'), S + 'arm')
    baji(ch, '#a25c34', '#3c4150', gaiter='#d8cbb0', top=1.10)
    shoes(ch, '#4b3a30', '#2c2220')

    # leather apron, belt with five chisels, a small guardian he carved as a boy
    panel(ch, 'apron', 'Hips', 1.118, .315, .685, [1.118, 1.06, .97, .86, .75, .65, .60], [0, .008, .022, .042, .060, .074, .080], .030, 9, 2, 4, 'is_apron', lin='#5a3620', legs=.4)
    belt = np.array([B.ring_y(y, 44, o, convex=1.) for y, o in ((1.152, .026), (1.149, .033), (1.128, .035), (1.106, .035), (1.103, .028))])
    ch.add(loft(belt, True, 'leather', flip=True, col='#5a3626'), 'torso')
    f = B.ring_y(1.128, 96, .036, convex=1.)
    ch.add(box_((.060, .046, .012), 'metal', col='#b9c0c8', dark='#4a525c').xform(R=facing((0, 0, -1)), t=f[48]), 'torso')
    for i in range(5):
        p = f[30 - i * 4] + [0, -.006, 0]
        n = nz(p * [1, 0, 1])
        ch.add(tube([p + [0, -.030, 0], p + [0, -.022, 0], p + [0, .022, 0], p + [0, .030, 0]], [.012, .0135, .0135, .012], 7, paint='leather', col='#3c241a', stitch=False, share='loop'), 'torso')
        L = (.085, .10, .078, .092, .084)[i]
        ch.add(tube([p + n * .002 + [0, .060, 0], p + n * .002 + [0, .045, 0], p + n * .002 + [0, -L, 0], p + n * .002 + [0, -L - .012, 0]], [.0085, .0070, .0062, .001], 6, paint='ye_iron', share='chs'), 'torso')
    k = f[66] + nz(f[66] * [1, 0, 1]) * .020 + [0, -.045, 0]
    for m in little_harubang(.026):
        ch.add(m.xform(R=facing(-nz(f[66] * [1, 0, 1]) * -1) @ rot([0, 1, 0], 180), t=k), bone='Hips')
    ch.add(tube([k + [0, .038, 0], k + [0, .060, -.004]], .0028, 5, paint='plain', col='#b9683a'), bone='Hips')

    # the great maul across his back
    a, b = np.array([.215, .800, .150]), np.array([-.190, 1.560, .190])
    d = nz(b - a)
    ch.add(tube(spline([a, lerp(a, b, .5) + [0, 0, .004], b], 9), [.0165, .0175, .0165, .0155, .0155, .0155, .0160, .0165, .0165], 9, paint='is_wood'), bone='UpperChest')
    ch.add(tube([a + d * .02, a + d * .17], .0200, 9, paint='rope', turns=14, col='#d8b98a', dark='#7c4a22'), bone='UpperChest')
    x = nz(np.cross(d, [0, 0, 1.]))
    Rm = np.stack([x, d, np.cross(x, d)], 1)
    hd = extrude_poly([(-.110, -.052), (-.098, -.062), (.098, -.062), (.110, -.052), (.110, .052), (.098, .062), (-.098, .062), (-.110, .052)], .112, .10, paint='is_basalt')
    ch.add(hd.xform(R=Rm, t=b - d * .02), bone='UpperChest')
    for s in (-.062, .062):
        ch.add(extrude_poly([(-.012, -.066), (.012, -.066), (.012, .066), (-.012, .066)], .122, .06, paint='ye_iron', share='bnd').xform(R=Rm, t=b - d * .02 + x * s), bone='UpperChest')
    ch.add(tube(spline([(-.120, 1.440, .135), (-.100, 1.478, .050), (-.094, 1.440, -.050), (-.030, 1.300, -.138), (.090, 1.180, -.120), (.160, 1.120, -.020), (.168, 1.000, .110)], 24), .0115, 7, paint='leather', col='#5a3626', stitch=False, flat=.45), 'torso')

    # hair tied in the nape, band over the brow, moustache and stubble
    h = ch.hair
    line = [(-180, -40), (-150, -39), (-125, -26), (-100, 2), (-80, 12), (-55, 30), (-25, 40), (0, 42), (25, 40), (55, 30), (80, 12), (100, 2), (125, -26), (150, -39)]
    h.cap(line, .008)
    tie = H.at(180, -22, .030)[0]
    for sg in (-1, 1):
        for ph, th in ((6, 46), (18, 45), (31, 42), (44, 36), (58, 26), (72, 13), (88, 3), (106, -8), (126, -24), (150, -36)):
            p = H.flow((sg * ph, th), (sg * 179, -16), 9, (.012, .024), .012)
            h.lock(np.vstack([p, tie[None]]), .029, .34, 'tied', 12, t_range=(.05, .45))
    for i in range(7):
        a_ = (i - 3) * 13
        q = [tie + [0, 0, -.006], tie + [np.sin(np.radians(a_)) * .020, -.028, .018], tie + [np.sin(np.radians(a_)) * .046, -.072 - .012 * (i % 2), .022], tie + [np.sin(np.radians(a_)) * .052, -.112 - .022 * (i % 2), .010]]
        h.lock(np.array(q), .020, .5, 'spike', 9, up=(0, .3, 1), nblend=.3)
    an = np.linspace(0, 2 * np.pi, 15)
    ch.add(tube(tie + np.stack([np.cos(an) * .021, 0 * an - .004, np.sin(an) * .019], 1), .0055, 6, paint='rope', turns=12, col='#b9683a', dark=GAL_D, cap=False), bone='Head')
    spikes(h, [(58, 26, 74, -18, .014, .013), (-58, 26, -74, -18, .014, .013), (66, 30, 84, -8, .018, .012), (-66, 30, -84, -8, .018, .012)])
    h.fringe([(8, 62, 22, 40, 30, 1.628, .014), (2, 62, -8, 41, -13, 1.634, .012), (-10, 60, -30, 38, -40, 1.622, .013)], lift=.026, tuck=.018)
    bl = [(-180, -2), (-120, 4), (-90, 12), (-60, 22), (-30, 30), (0, 32), (30, 30), (60, 22), (90, 12), (120, 4)]
    head_band(ch, bl, .036, lambda p: .0135 + .004 * smooth(60, 120, np.abs(p)), 44, 'nb', col='#d8cbb0', fold=10)
    whiskers(ch, .050, .0135)
    ch.finish(out, iris_of('grey'), dict(root='#1c1a1e', mid='#343038', tip='#6a666c', shine='#9a98a6', dark=np.array([.56, .54, .58])), atlas=1024, density=620, hair_size=(256, 512))


@painter
def is_wood(c, col='#a87848', dark='#6a4426'):
    q = ridge(c.s * 5, c.t * 2.2, 3, 4)
    r = lerp(np.tile(C(col), (len(c.s), 1)), C(dark), (smooth(.55, .97, q) * .7)[:, None])
    return shade_ao(c, r, .45), .2


# ================================================================ the tangerine farmer
def samchun(out):
    """감귤밭 삼춘: 갈옷에 정동벌립, 등에는 귤이 가득한 질구덕"""
    ch = Char('samchun', 'Male', skin='#e8c0a2', seed=35, face=dict(skin='#e8c0a2', brow='#5a4a44', lash='#3a2c2a', eye_h=.74, eye_w=1.0, eye_tilt=-7., jaw=1.03, blush_k=.55, blush='#d9694a', lip='#b96f58', fringe=.3, age=.65))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.28); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.66 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .32)
    n0 = len(ch.parts)
    jeogori(ch, GAL, GAL_D, GAL_D, 'roll', gorm=False)
    for m in ch.parts[n0:]:                                        # the same jacket in persimmon cloth
        if m.paint == 'nb':
            fl = m.kw.get('flat', False)
            m.paint, m.kw = 'is_gal', dict(flat=True) if fl else dict(hem=.030, seed=4)
    n0 = len(ch.parts)
    baji(ch, '#a5603a', GAL_D, gaiter='#e3d6bd')
    for m in ch.parts[n0:]:
        if m.paint == 'nb':
            m.paint, m.kw = 'is_gal', dict(col='#a5603a', deep='#6a3820', seed=6)
    shoes(ch, '#d9bc84', '#a5603a')
    sash = np.array([B.ring_y(y, 36, o, convex=1.) for y, o in ((1.16, .022), (1.155, .027), (1.105, .028), (1.098, .023))])
    ch.add(loft(sash, True, 'nb', flip=True, col='#e9dfc6', fold=10), 'torso')
    for i, (dx, L) in enumerate(((.0, .26), (.030, .20))):
        k = np.array([.075 + dx * .6, 1.118, -.142])
        ch.add(hang(rig, f'sash{i}', 'Hips', [k, k + [dx, -.06, -.014], k + [dx * 1.4, -L * .6, -.012], k + [dx * 1.6, -L, -.004]], .036, 3, (0, 0, -1), 'nb', spring=dict(stiffness=.6, drag=.45, gravity=.9, collide='legs'), col='#e9dfc6', fold=6, trim='#c2553c', hem=.02))
    # a towel round the neck
    t0 = np.array([0, 1.452, .012])
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    P = t0 + np.stack([np.sin(a) * .078, .012 * np.cos(a) - .014 * np.maximum(-np.cos(a), 0), np.cos(a) * .078 - .004], 1)
    ch.add(fur_ring(P, .0165, 9, 30, bump=.08, seed=3, paint='nb', col='#fbf7ee', trim='#4f8f7a', fold=10), 'torso')
    for sg, L in ((-1, .20), (1, .15)):
        k = t0 + [sg * .030, -.020, -.082]
        ch.add(hang(rig, f'towel{0 if sg < 0 else 1}', 'UpperChest', [k, k + [sg * .012, -.05, -.040], k + [sg * .018, -L * .6, -.052], k + [sg * .022, -L, -.050]], .060, 3, (0, 0, -1), 'nb', spring=dict(stiffness=.8, drag=.5, gravity=.8), col='#fbf7ee', trim='#4f8f7a', hem=.026, line='#ffffff', fold=6, share='twl'))
    # back basket heaped with tangerines
    bc = np.array([0, 1.130, .255])
    for m in basket(.300, .215, .250, 1.18, 30):
        ch.add(m.xform(R=rot([1, 0, 0], -5), t=bc), bone='UpperChest')
    rng = np.random.RandomState(3)
    top = bc + np.array([0, .205, .016])
    spots = [(x, z, 0) for x in (-.115, -.045, .030, .105) for z in (-.062, .008, .078)] + [(-.075, -.030, 1), (.0, -.028, 1), (.072, -.022, 1), (-.040, .042, 1), (.036, .046, 1), (-.006, .008, 2)]
    for i, (x, z, k) in enumerate(spots):
        r = rng.uniform(.034, .040)
        ms = tangerine(r, lf=i % 2 == 0)
        ch.add(knit(ms, rot([0, 1, 0], rng.uniform(0, 360)) @ rot([1, 0, 0], rng.uniform(-35, 35)), top + [x + rng.uniform(-.008, .008), .012 + k * .050, z]), bone='UpperChest')
    for sg in (-1, 1):
        ch.add(tube(spline([(sg * .085, 1.400, .150), (sg * .100, 1.468, .020), (sg * .096, 1.390, -.092), (sg * .112, 1.250, -.112), (sg * .138, 1.165, -.024), (sg * .110, 1.150, .145)], 20), .0100, 6, paint='rope', turns=30, col='#d8b06a', dark='#7c4a22', flat=.6), 'torso')
    # grey hair, the wide hat of vines
    h = ch.hair
    h.sweep(RISE, None, (180, 74), .011, 13, edge=.16)
    spikes(h, [(62, 24, 76, -16, .012, .012), (-62, 24, -76, -16, .012, .012), (170, -20, 172, -50, .020, .014), (-150, -20, -152, -46, .020, .013), (126, -8, 126, -34, .016, .011), (150, -18, 148, -46, .018, .012)])
    a = np.linspace(0, 2 * np.pi, 44, endpoint=False)
    g0, tl = np.array([0, 1.728, .012]), rot([1, 0, 0], 13)
    rg = lambda r, y: np.stack([np.sin(a) * r, np.full(44, y), np.cos(a) * r], 1) @ tl.T + g0
    ch.add(orient_out(loft(np.array([rg(r, y) for r, y in ((0, .122), (.044, .119), (.088, .104), (.116, .070), (.130, .028), (.135, .0))]), True, 'is_vine', rows=16), g0[None]), bone='Head')
    m = loft(np.array([rg(r, y) for r, y in ((.132, .004), (.162, .001), (.194, -.008), (.226, -.022), (.252, -.042))]), True, 'is_vine', rows=18, n=84)
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    if fn[:, 1].sum() < 0:
        m.f = m.f[:, ::-1]
    ch.add(m, bone='Head'); ch.add(lining(m, .004, 'is_vine', size=(160, 64), rows=18, n=84), bone='Head')
    e = rg(.252, -.042)
    ch.add(tube(np.vstack([e, e[:1]]), .0060, 6, paint='rope', turns=110, col='#8a6a3c', dark='#3c2a18', cap=False), bone='Head')
    b = rg(.1355, .012)
    ch.add(tube(np.vstack([b, b[:1]]), .0070, 6, paint='plain', col='#c2553c', cap=False, flat=1.3), bone='Head')
    q = rg(.137, .018)[16]                                         # a sprig behind the band
    for d, L in (((.8, .7, -.1), .070), ((.9, .1, .3), .062), ((.6, .5, -.7), .058)):
        ch.add(sprig(q, d, (.3, .6, -.6), L, .030), bone='Head')
    ch.add(knit(tangerine(.024, False), None, q + [.012, .020, -.010]), bone='Head')
    for sg in (-1, 1):
        ch.add(tube(spline([rg(.128, .002)[11 if sg > 0 else 33], (sg * .100, 1.640, -.010), (sg * .074, 1.545, -.060), (sg * .022, 1.502, -.092), (0, 1.498, -.096)], 12), .0032, 5, paint='plain', col='#c2553c'), bone='Head')
    whiskers(ch, .066, .0120, 15, 50, .038, .014)
    ch.finish(out, iris_of('brown'), dict(root='#6a6468', mid='#8f8a90', tip='#cfcbd0', shine='#f2f0f4', dark=np.array([.62, .60, .66])), atlas=1024, density=620, hair_size=(256, 512))



# ================================================================ the shaman
@painter
def is_bell(c):
    n = c.n[:, 1] * .5 + .5
    r = lerp(C('#9a6a2c'), C('#ffe29a'), smooth(.15, .85, n)[:, None])
    d = np.abs(c.t - .62)
    r = over(r, '#5a3414', aa(d - .022, .015) * .8)
    return over(r, '#fffbe8', smooth(.86, .94, n)), 1.


def bell(r):
    return [sphere((0, 0, 0), r, 9, 7, 'is_bell', share='bll'), tube([(0, r * .9, 0), (0, r * 1.35, 0)], r * .22, 5, paint='metal', share='bls')]


def yeonhwa(out):
    """심방 연화: 바람과 이야기하는 사람. 동백 화관과 흰 종이술, 손보다 긴 흰 소매"""
    ch = Char('yeonhwa', 'Female', long=True, skin='#ffe6da', seed=37, face=dict(skin='#ffe6da', brow='#4a1c28', lash='#280f1a', eye_h=.98, eye_w=1.10, eye_tilt=5., jaw=.96, chin=.002, blush_k=.45, blush='#f0788a', lip='#d8304a', lip_k=.9, fringe=.4))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.26); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1]); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .48)
    jeogori(ch, '#fdfcfa', '#fdfcfa', '#1f2c56', 'slim', gorm=False, off=.0070)
    sk = chima(ch, '#fdfcfa', '#b9c6e4', '#1f2c56', .050, 'cloud', '#dfe6f4', y1=.13, puff=.150)

    # the white sleeves run on far beyond the hands
    for S, sg in (('L', -1), ('R', 1)):
        xs = np.array([.445, .470, .51, .56, .62, .69, .77, .86, .94, 1.00])
        hh = np.array([.040, .046, .052, .060, .070, .080, .088, .094, .098, .100])
        zz = np.array([.040, .044, .046, .046, .042, .036, .030, .026, .024, .023])
        dr = np.array([0, .002, .006, .012, .020, .028, .036, .042, .046, .048])
        cen = np.array([B.arm_axis(min(x, .60), S + 'arm') for x in xs])
        cen[:, 0] = sg * xs
        a = np.linspace(0, 2 * np.pi, 22, endpoint=False)
        R = []
        for i in range(len(xs)):
            w = .006 * np.sin(a * 3 + i * 1.1) * smooth(.5, .8, xs[i])
            R.append(np.stack([np.full(22, sg * xs[i]) + sg * .018 * np.cos(a + .6) * (i == len(xs) - 1), cen[i, 1] - dr[i] + np.cos(a) * hh[i], cen[i, 2] - np.sin(a) * (zz[i] + w)], 1))
        m = orient_out(loft(np.array(R), True, 'is_sleeveend', share='hsm'), cen - [0, 1, 0] * dr[:, None])
        ids = rig.chain(f'hansam{S}', ('Left' if S == 'L' else 'Right') + 'Hand', [cen[3] - [0, dr[3], 0], cen[5] - [0, dr[5], 0], cen[7] - [0, dr[7], 0], cen[9] - [0, dr[9], 0]], stiffness=.28, drag=.42, gravity=1.1, radius=.03)
        x = np.abs(m.v[:, 0])
        Wc = chain_w(rig, ids, np.clip((x - .56) / .44, 0, 1), ('Left' if S == 'L' else 'Right') + 'Hand')
        q = m.copy()
        B.skin_to(q, S + 'arm', S + 'hand')
        k = smooth(.53, .62, x)[:, None]
        m.W = rig.pad(q.W) * (1 - k) + rig.pad(Wc) * k
        m.loose = True
        ch.add(m)
        ln = lining(m, .004, 'plain', col='#dfe6f4', size=(48, 48))
        ln.W = m.W
        ln.loose = True
        ch.add(ln)

    # the red coat, sleeveless, open in front
    def coat(v):
        x, y, z = v.T
        ax = np.abs(x)
        return np.minimum.reduce([y - 1.090, np.where(z < 0, ax - np.interp(y, [1.09, 1.18, 1.25, 1.30, 1.345], [.040, .044, .052, .061, .073]), 1),
                                  np.where(y > 1.335, np.hypot(x, z - .010) - np.interp(y, [1.335, 1.36], [.050, .074]), 1), np.interp(y, [1.10, 1.16, 1.24, 1.34], [.30, .136, .128, .124]) - ax])
    vs = B.shell(TOP, coat, off=.0185, it=7, paint='is_coatbody')
    ch.add(vs, *TOP); ch.add(lining(vs, .003, 'plain', col='#1f2c56', size=(48, 48)))
    vt = Bvh(vs.v, vs.f)
    e = np.array([(.045, 1.366, .058), (.072, 1.346, .012), (.071, 1.318, -.036), (.060, 1.270, -.080), (.047, 1.200, -.116), (.042, 1.140, -.116), (.040, 1.095, -.108)])
    P = spline(np.vstack([e[::-1] * [-1, 1, 1], [(0, 1.372, .075)], e]), 72)
    Q, N, _, _ = vt.near(P)
    ch.add(ribbon(Q + N * .0015, N, .027, .0032, 'is_trim', cross=3), 'torso')
    for S in 'LR':
        rr = B.ring_x(.126 * (-1 if S == 'L' else 1), 24, .0175, S + 'arm')
        ch.add(tube(np.vstack([rr, rr[:1]]), .0062, 6, paint='plain', col='#1f2c56', cap=False, share='arh'), *TOP)
    for s0, s1, y1 in ((-.232, .232, .30), (.244, .448, .30), (.552, .756, .30)):
        m = overskirt(sk, s0, s1, None, .0165, 7, 'is_coat', y1=y1)
        ch.add(m)
        ch.add(lining(m, .003, 'plain', col='#1f2c56', size=(48, 48)))

    # belt of five colours, ribbons at the sides, a cluster of seven bells, two small blades with paper tassels
    sash = np.array([B.ring_y(y, 48, o, convex=1.) for y, o in ((1.150, .0200), (1.145, .0265), (1.118, .0285), (1.092, .0290), (1.085, .0235))])
    ch.add(loft(sash, True, 'is_rainbow', flip=True), 'torso')
    f = B.ring_y(1.118, 96, .0300, convex=1.)
    ch.add(disc(f[48], (0, 0, -1), .030, 20, .010, 'metal', dome=.5), 'torso')
    ch.add(sphere(f[48] + [0, 0, -.010], .0125, 12, 8, 'ember_gem', (1, 1, .7), col='#ff5a5e', dark='#8a0f28'), 'torso')
    for i, (j, L) in enumerate(((58, .46), (62, .56), (66, .50), (71, .58), (76, .48))):
        p = f[j] + [0, -.016, 0]
        o = nz(p * [1, 0, 1])
        ch.add(hang(rig, f'five{i}', 'Hips', [p, p + o * .026 + [0, -.10, 0], p + o * .062 + [0, -L * .55, 0], p + o * .085 + [0, -L, 0]], np.interp(np.linspace(0, 1, 14), [0, .1, 1], [.026, .034, .042]), 3, o, 'is_five', spring=dict(stiffness=.55, drag=.42, gravity=.8, collide='legs'), k=i))
    p = f[28] + [0, -.020, 0]
    o = nz(p * [1, 0, 1])
    ids = rig.chain('bells', 'Hips', [p, p + o * .016 + [0, -.055, 0], p + o * .022 + [0, -.115, 0]], stiffness=.7, drag=.4, gravity=1., collide='legs')
    put_chain(ch, ids, tube([p, p + o * .014 + [0, -.045, 0]], .0042, 6, paint='rope', turns=8, col='#d8364a', dark='#7c0f28'), p, .115, 'Hips')
    side = nz(np.cross([0, 1, 0], o))
    for k in range(7):
        a = k / 7 * 2 * np.pi
        b = p + o * (.026 + .020 * np.sin(a)) + side * np.cos(a) * .024 + [0, -.068 - .012 * (k % 2), 0]
        for m in bell(.0135):
            put_chain(ch, ids, m.xform(t=b), p, .115, 'Hips')
    for i, j in enumerate((22, 18)):
        q = f[j] + [0, .012, 0]
        o = nz(q * [1, 0, 1])
        Rb = facing(o) @ rot([0, 0, 1], 8 - 10 * i)
        for m in (extrude_poly([(-.0085, -.015), (-.0095, -.15), (0, -.185), (.0095, -.15), (.0085, -.015)], .004, .25, paint='ye_iron', share='knf'), disc((0, -.012, 0), (0, 1, 0), .015, 12, .005, 'metal', share='knd'), tube([(0, -.010, 0), (0, .050, 0)], .0080, 8, paint='rope', turns=9, col='#d8364a', dark='#7c0f28', share='knh')):
            ch.add(m.xform(R=Rb, t=q + o * .012), bone='Hips')
        e0 = q + o * .012 + Rb @ np.array([0, .052, 0])
        ids = rig.chain(f'pap{i}', 'Hips', [e0, e0 + o * .034 + [0, -.05, 0], e0 + o * .036 + [0, -.14, 0]], stiffness=.5, drag=.4, gravity=.7)
        for k in range(3):
            d = Rb @ np.array([(k - 1) * .018, 0, .010])
            m = ribbon(spline(np.array([e0, e0 + d + o * .016 + [0, .006, 0], e0 + d * 1.5 + o * .034 + [0, -.05, 0], e0 + d * 1.8 + o * .036 + [0, -.14, 0]]), 10), o, .019, .002, 'is_paper', share='pap')
            put_chain(ch, ids, m, e0, .14, 'Hips')

    # black hair to the hips, a wreath of camellias, long strips of cut paper on both sides
    h = ch.hair
    long_hair(ch, .72, layers=((.010, 15, .030, 1.0), (.018, 14, .028, .95), (.025, 10, .026, .88)))
    for sg in (-1, 1):
        a0 = H.flow((sg * 48, 72), (sg * 66, 16), 6, (.013, .016), .006)
        e_ = a0[-1]
        ids = rig.chain('sideL' if sg > 0 else 'sideR', 'Head', [e_, e_ + [-sg * .004, -.075, -.006], e_ + [-sg * .010, -.16, -.020], e_ + [-sg * .004, -.245, -.030]], stiffness=.9, drag=.45, gravity=.4)
        for dph, w, L in ((-8, .016, .200), (4, .019, .245), (15, .016, .215)):
            p = H.flow((sg * (44 + dph * .5), 72), (sg * (66 + dph), 16), 6, (.013, .017), .006)
            e1 = p[-1]
            h.lock(np.vstack([p, [e1 + [-sg * .004, -L * .33, -.005], e1 + [-sg * .009, -L * .68, -.016], e1 + [-sg * .004, -L, -.026]]]), w, .34, 'long', 15, chain=ids, t0=.42, nblend=.6)
    h.fringe([(1, 73, -12, 43, -17, 1.487, .020), (-4, 73, -27, 42, -35, 1.480, .020), (-8, 72, -42, 39, -50, 1.466, .019), (4, 73, 14, 43, 19, 1.486, .020), (8, 73, 29, 42, 37, 1.480, .020), (12, 72, 44, 39, 52, 1.465, .019), (2, 74, 1, 44, 1, 1.494, .017)], lift=.018, tuck=.012)
    h.fringe([(0, 76, -20, 46, -26, 1.500, .011), (4, 76, 21, 46, 28, 1.499, .011)], lift=.024, tuck=.017)
    wr = [(0, 60), (40, 55), (80, 42), (120, 30), (180, 24)]
    at = lambda ph, h_: H.at(ph, np.interp(abs(ph), *np.array(wr, float).T), h_)[0]
    ring = np.array([at(ph, .036) for ph in np.linspace(-180, 180, 41)])
    ch.add(tube(ring, .0062, 6, paint='rope', turns=60, col='#6a4a2c', dark='#2c1c14', cap=False), bone='Head')
    rng = np.random.RandomState(4)
    for i, (ph, r) in enumerate(((0, .030), (-27, .025), (27, .025), (-53, .028), (53, .028), (-80, .022), (80, .022), (-108, .024), (108, .024), (-140, .020), (140, .020), (180, .023))):
        c0 = at(ph, .040)
        n = nz(c0 - H.c)
        ch.add(knit(camellia(r, i * .7, inner=r > .0235), facing(nz(n + [0, .15, 0])), c0), bone='Head')
    for i in range(22):
        ph = -172 + i * 360 / 22
        c0 = at(ph, .036)
        n = nz(c0 - H.c)
        t_ = nz(np.cross([0, 1, 0], n))
        d = nz(np.array([0, 1, 0]) * rng.uniform(.5, 1.) * (1 if i % 2 else -.7) + t_ * rng.uniform(-1., 1.) + n * .35)
        ch.add(sprig(c0, d, n, rng.uniform(.040, .056), .024, ('#1f5a3a', '#5f9a4a')), bone='Head')
    for sg in (-1, 1):
        for k, (ph, L) in enumerate(((84, .46), (97, .54), (110, .44))):
            c0 = at(sg * ph, .042)
            n = nz((c0 - H.c) * [1, 0, 1])
            ch.add(hang(rig, f'strip{"L" if sg < 0 else "R"}{k}', 'Head', [c0, c0 + n * .020 + [0, -.05, 0], c0 + n * .030 + [0, -L * .5, .006], c0 + n * .026 + [0, -L, .014]], .026, 3, n, 'is_paper', spring=dict(stiffness=.45, drag=.38, gravity=.7, collide='back'), share='str', n=14))
    ch.finish(out, iris(192, '#4a0f1c', '#c2303c', '#ffb07a', '#28080f', '#300c14', '#ffe6c8', seed=4), dict(root='#16101c', mid='#241826', tip='#7a2038', shine='#9a86b0', dark=np.array([.55, .52, .60]), mid_at=.60, tip_at=1.05), atlas=1024, density=620, hair_size=(256, 512))


@painter
def is_sleeveend(c):
    r, _ = is_white(c, 18)
    e = c.dim[1] - c.y
    return lerp(r, r * C('#c9d6ee'), (smooth(.3, 1., c.t) * .5)[:, None]) * (1 - .12 * smooth(.006, .003, e))[:, None], 0.


@painter
def is_rainbow(c):
    """woven belt in five colours"""
    cols = ('#d8364a', '#fbf6ea', '#f3c33c', '#2f8a6a', '#fbf6ea', '#2f5fae')
    k = np.floor(c.s * 48).astype(int) % 6
    r = shade_ao(c, np.array([C(q) for q in cols])[k], .5)
    r = r * (1 - .2 * smooth(.86, 1., np.abs(((c.s * 48) % 1) - .5) * 2))[:, None]
    d = np.minimum(c.y, c.dim[1] - c.y)
    return gild(r, c, band(d, .0040, .0062, .0004) + band(d, .0, .0016, .0003))



# ================================================================ the old woman on the beach, and who she is
@painter
def is_seed(c, a='#3f9a72', b='#a9f0b8'):
    """seeds of the sea, a light in every one"""
    n = c.n[:, 1] * .5 + .5
    return over(lerp(C(a), C(b), smooth(.1, .9, n)[:, None]), '#ffffff', smooth(.86, .95, n) * .8), .25


def halmang(out):
    """바닷가 할망: 바람이 끊긴 뒤 모래밭을 떠나지 못하는 나그네. 구덕에는 바다 씨앗이 가득하다"""
    ch = Char('halmang', 'Female', long=True, skin='#f4d8c6', seed=41, face=dict(skin='#f4d8c6', brow='#d6dcde', lash='#4a5560', eye_h=.84, eye_w=1.02, eye_tilt=-5., jaw=1.0, blush_k=.35, blush='#e59a8a', lip='#c9847a', fringe=.30, fringe_k=.25, age=.75))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.26); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .46)
    jeogori(ch, '#d9d3bf', '#f4efe2', '#3f6a70', 'wide', gcol='#5f8f92', lie=(-.016, -.040, -.080))
    chima(ch, '#6f9f9c', '#3c6570', '#e6ecdf', .045, 'cloud', '#a9cfc8', y1=.13, puff=.14)
    shoes(ch, '#d9c496', '#3f6a70')

    # the shawl: round the shoulders, crossed in front and pinned with a shell
    S_ = 46
    a = np.linspace(0, 2 * np.pi, S_, endpoint=False)
    R = []
    for y, rx, rz, z0, w in ((1.385, .070, .064, .012, 0), (1.365, .092, .080, .012, .002), (1.338, .140, .108, .008, .003), (1.300, .190, .130, .004, .004), (1.245, .222, .146, .000, .006), (1.175, .236, .158, -.002, .009), (1.105, .242, .168, -.004, .012)):
        rr = w * np.sin(a * 9 + y * 20)
        k = (1.385 - y) / .28
        R.append(np.stack([np.sin(a) * (rx + rr), y + .030 * k * np.cos(a * 2) + .016 * k * np.cos(a), z0 + np.cos(a) * (rz + rr)], 1))
    sh = orient_out(loft(np.array(R), True, 'is_wool', fringe=.0), np.array([[0, y, 0] for y in np.linspace(1.1, 1.38, 9)]))
    q = sh.copy()
    x = np.abs(sh.v[:, 0])
    W = np.zeros((len(sh.v), len(rig.names)))
    arm = smooth(.11, .21, x) * .62
    for n, sg in (('Left', -1), ('Right', 1)):
        W[:, rig.id(n + 'UpperArm')] = arm * (np.sign(sh.v[:, 0]) == sg)
    W[:, rig.id('UpperChest')] = 1 - W.sum(1)
    sh.W = W
    sh.over = True
    del q
    ch.add(sh)
    l_ = lining(sh, .004, 'plain', col='#8d5f48', size=(48, 48))
    l_.W = W
    ch.add(l_)
    hem = np.array(R[-1])
    for i in range(0, S_):                                            # fringe
        for t_ in (0., .5):
            p = lerp(hem[i], hem[(i + 1) % S_], t_)
            o = nz(p * [1, 0, 1])
            m = tube(np.array([p + [0, .004, 0], p + o * .004 + [0, -.022, 0], p + o * .003 + [0, -.046, 0]]), np.array([.0030, .0034, .0012]), 4, paint='plain', col='#f4ead2', share='frg', cap=False)
            m.W = np.repeat(W[np.argmin(np.linalg.norm(sh.v - p, axis=1))][None], len(m.v), 0)
            m.loose = True
            ch.add(m)
    pin = np.array([0, 1.262, -.142])
    ch.add(fan_shell(.034, n=9).xform(R=facing((0, .25, -1)), t=pin + [0, -.016, -.004]), 'torso')
    ch.add(sphere(pin + [0, -.020, -.014], .0085, 10, 7, 'ye_pearl'), 'torso')

    # basket on her back with the seeds of the sea
    bc = np.array([0, 1.075, .285])
    for m in basket(.250, .185, .200, 1.16, 28):
        ch.add(m.xform(R=rot([1, 0, 0], -5), t=bc), bone='UpperChest')
    rng = np.random.RandomState(6)
    top = bc + np.array([0, .155, .013])
    for i in range(30):
        g = i * 2.39996
        r_ = np.sqrt((i + .5) / 30)
        r = rng.uniform(.013, .022)
        ch.add(sphere(top + [np.cos(g) * r_ * .102, .012 + .034 * (1 - r_ ** 2), np.sin(g) * r_ * .066], r, 8, 6, 'is_seed', share=f'sd{i % 3}', **(dict(a='#1f7f96', b='#7fdcea') if i % 3 == 1 else (dict(a='#b8683a', b='#ffc98a') if i % 3 == 2 else {}))), bone='UpperChest')
    for i, (x0, z0, L, lean) in enumerate(((-.085, -.02, .24, -.10), (-.060, .05, .20, -.05), (.080, .03, .26, .09), (.055, -.04, .18, .06), (.0, .06, .22, .02))):
        p = top + [x0, 0, z0]                                         # kelp
        P = spline(np.array([p, p + [lean * .3, L * .35, .012], p + [lean * .9 + .020, L * .7, -.008], p + [lean * 1.3 - .012, L, .016]]), 10)
        ch.add(ribbon(P, (0, .1, 1), .030 * interp(np.linspace(0, 1, 10), [(0, .5), (.3, 1.), (.5, .8), (.75, 1.), (1, .1)]), .0016, 'is_leaf', cross=3, bulge=.003, a='#3f6a4a', b='#a9b85a', share='klp'), bone='UpperChest')
    for sg in (-1, 1):
        ch.add(tube(spline([(sg * .070, 1.290, .172), (sg * .098, 1.386, .070), (sg * .110, 1.362, -.030), (sg * .104, 1.285, -.116), (sg * .030, 1.245, -.158), (0, 1.235, -.162)], 18), .0075, 6, paint='rope', turns=26, col='#d8b06a', dark='#7c4a22', flat=.6), 'torso')

    # white hair, a scarf tied under the chin
    h = ch.hair
    hair_bun(ch, True, .66, sleek=True)
    h.fringe([(-6, 64, -34, 42, -50, 1.470, .014), (6, 64, 32, 42, 48, 1.474, .014), (-2, 64, -16, 45, -26, 1.500, .012), (3, 64, 16, 45, 24, 1.502, .012)], lift=.016, tuck=.011)
    side_locks(h, 1.405, .0110)
    ph = np.linspace(-180, 180, 44, endpoint=False)
    lo = np.interp(np.abs(ph), [0, 30, 58, 78, 98, 130, 180], [57, 53, 38, 12, -30, -46, -50])
    R = np.array([H.at(ph, lerp(lo, 89, k), .030 + .012 * np.sin(np.pi * min(k * 1.2, 1)) + .003 * np.sin(ph * .22 + k * 7) * (k < .95) + .058 * smooth(118, 168, np.abs(ph)) * np.exp(-((k - .20) / .20) ** 2)) for k in (1., .8, .6, .45, .32, .20, .09, 0)])
    m = orient_out(loft(R, True, 'nb', col='#3f7a80', pat='flower', patc='#bfe6dc', pk=.75, trim='#e6ecdf', hem=.010), H.c[None])
    ch.add(m, bone='Head'); ch.add(lining(m, .004, 'plain', col='#27505a', size=(48, 48)), bone='Head')
    kn = np.array([0, 1.372, -.075])
    for sg in (-1, 1):
        p0 = H.at(sg * 84, 0, .030)[0]
        P = spline(np.array([p0, [sg * .070, 1.420, -.020], [sg * .036, 1.384, -.062], kn]), 9)
        ch.add(ribbon(P, nz(P - np.array([0, 1.44, .02])), .030 * np.linspace(1.2, .6, 9), .0022, 'nb', col='#3f7a80', fold=4, cross=3, bulge=.002), bone='Head')
        ch.add(hang(rig, f'chin{0 if sg < 0 else 1}', 'Head', [kn, kn + [sg * .018, -.018, -.020], kn + [sg * .030, -.050, -.040], kn + [sg * .034, -.090, -.048]], np.interp(np.linspace(0, 1, 14), [0, .4, 1], [.016, .036, .042]), 3, (0, 0, -1), 'nb', spring=dict(stiffness=.9, drag=.45, gravity=.6), col='#3f7a80', fold=4, trim='#e6ecdf', hem=.008))
    ch.add(sphere(kn + [0, 0, -.006], .0115, 9, 7, 'nb', col='#3f7a80', fold=3), bone='Head')
    ch.finish(out, iris_of('sea'), dict(root='#dfe8ea', mid='#eef4f4', tip='#ffffff', shine='#ffffff', dark=np.array([.74, .78, .84])), atlas=1024, density=620, hair_size=(256, 512))


@painter
def yd_gold(c, col='#f6d98a', dark='#b9843a'):
    n = c.n[:, 1] * .5 + .5
    r = lerp(C(dark), C(col), smooth(.1, .9, n)[:, None])
    return over(r, '#fffbe8', smooth(.84, .94, n) * .9), 1.


def curl(r, turns=1.25, n=18):
    """a breaking wave drawn with one line, in the XY plane, rising from the origin"""
    t = np.linspace(0, 1, n)
    a = -np.pi / 2 - t * turns * 2 * np.pi
    R = r * (1 - t) ** .8 * .62 + r * .05
    c = np.array([r * .34, r * 1.28])
    sp = np.stack([c[0] + np.cos(a) * R * -1, c[1] + np.sin(a) * R * -1], 1)
    st = np.array([[-.10 * r, 0], [-.34 * r, .55 * r], [-.30 * r, 1.25 * r]])
    return np.c_[np.vstack([st, sp[2:]]), np.zeros(len(st) + n - 2)]


def yeongdeung(out):
    """영등할망: 음력 이월 초하루에 바람을 몰고 와 바다에 씨를 뿌리는 신. 본디 모습"""
    ch = Char('yeongdeung', 'Female', long=True, skin='#fdeee6', seed=43, face=dict(skin='#fdeee6', brow='#9fc9d2', lash='#24566a', eye_h=1.0, eye_w=1.08, eye_tilt=3., jaw=.97, chin=.002, blush_k=.35, blush='#f59a9a', lip='#e0707a', lip_k=.75, fringe=.4, white_sh='#a9c4d0'))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.235); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .44)
    jeogori(ch, '#ffffff', '#1f9fb0', '#1a5f96', 'slim', 'cloud', '#c9f1f0', gorm=False, off=.0070)
    n0 = len(ch.parts)
    chima(ch, '#ffffff', '#ffffff', '#1f9fb0', .05, y1=.055, puff=.235)
    for m in ch.parts[n0:]:
        if m.paint == 'nb':
            m.paint, m.kw = 'is_sea', {}
    # open overrobe with sleeves like wings
    def robe(v):
        x, y, z = v.T
        ax = np.abs(x)
        return np.minimum.reduce([y - 1.110, np.where(z < 0, ax - np.interp(y, [1.11, 1.18, 1.25, 1.30, 1.345], [.050, .050, .056, .064, .076]), 1), np.where(y > 1.335, np.hypot(x, z - .010) - np.interp(y, [1.335, 1.36], [.050, .076]), 1)])
    vs = B.shell(TOP, under(robe, .125), off=.0190, it=7, paint='yd_robe')
    ch.add(tuck(vs, 1.22, .080, .100), *TOP); ch.add(lining(vs, .003, 'plain', col='#bff0ee', size=(48, 48)))
    vt = Bvh(vs.v, vs.f)
    e = np.array([(.045, 1.368, .060), (.074, 1.348, .012), (.073, 1.320, -.036), (.062, 1.272, -.080), (.053, 1.205, -.116), (.050, 1.150, -.114), (.050, 1.114, -.108)])
    P = spline(np.vstack([e[::-1] * [-1, 1, 1], [(0, 1.374, .078)], e]), 72)
    Q, N, _, _ = vt.near(P)
    ch.add(ribbon(Q + N * .0015, N, .030, .0032, 'is_trim', cross=3, col='#1a5f96'), 'torso')
    xs = np.array([.074, .10, .15, .21, .28, .35, .41, .455, .485, .492])
    for S in 'LR':
        sl = B.sleeve(S, xs, [.018, .022, .026, .030, .034, .038, .040, .040, .037, .028], 24, drop=np.array([0, .006, .022, .062, .125, .195, .250, .280, .290, .285]), wr=.0035, wn=3.1, paint='yd_sleeve', share='wsl')
        ch.add(sl, S + 'arm', smooth_w=2)
        ch.add(lining(sl, .004, 'plain', col='#8fe0dc', size=(48, 48)))
    sash = np.array([B.ring_y(y, 48, o, convex=1.) for y, o in ((1.172, .0190), (1.166, .0255), (1.140, .0270), (1.112, .0285), (1.105, .0225))])
    ch.add(loft(sash, True, 'is_trim2', flip=True), 'torso')
    f = B.ring_y(1.139, 96, .0290, convex=1.)
    ch.add(fan_shell(.046, n=11, a='#9fe6e6', b='#ffffff').xform(R=facing((0, .06, -1)), t=f[48] + [0, -.024, 0]), 'torso')
    ch.add(sphere(f[48] + [0, -.018, -.013], .0115, 12, 8, 'ye_pearl'), 'torso')
    for i, (j, L) in enumerate(((44, .62), (52, .74))):
        p = f[j] + [0, -.018, 0]
        o = nz(p * [1, 0, 1])
        ch.add(hang(rig, f'sash{i}', 'Hips', [p, p + o * .05 + [0, -.10, 0], p + o * .145 + [0, -L * .55, 0], p + o * .195 + [0, -L, 0]], np.interp(np.linspace(0, 1, 16), [0, .1, 1], [.026, .040, .056]), 4, o, 'is_breeze', spring=dict(stiffness=.6, drag=.45, gravity=.5, collide='legs'), share='ysa', n=16))

    # the shawl of the wind: rises behind her like a sail, both ends trail on the air
    half = np.array([(0, 1.95, .34), (.22, 1.87, .33), (.41, 1.62, .30), (.48, 1.30, .22), (.455, 1.04, .12), (.42, .84, .03), (.40, .64, .00), (.47, .46, .08), (.64, .35, .22), (.86, .36, .38)])
    P = spline(np.vstack([half[:0:-1] * [-1, 1, 1], half]), 104)
    L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = np.abs(L_ / L_[-1] * 2 - 1)                                       # 0 above her head, 1 at both ends
    T = tangents(P)
    n_ = nz(P - np.array([0, 1.15, .10]))
    n_ = nz(n_ - T * (n_ * T).sum(1)[:, None])
    w_ = (.108 + .016 * np.sin(L_ * 5)) * np.interp(u, [0, .88, 1], [1, 1.05, .22])
    m = ribbon(P, n_, w_, .0020, 'is_breeze', cross=5, bulge=.014)
    W = np.zeros((len(m.v), len(rig.names)))
    W[:, rig.id('UpperChest')] = 1
    at_ = m.st[:, 1]
    for S, sg in (('L', -1), ('R', 1)):
        js = [np.array([np.interp(x, np.linspace(0, 1, 104), P[:, k]) for k in range(3)]) for x in ((.5 + sg * q / 2) for q in (.52, .66, .78, .89, 1.))]
        ids = rig.chain(f'breeze{S}', 'UpperChest', js, stiffness=.55, drag=.4, gravity=.04)
        W = rig.pad(W)
        k = np.clip(((at_ * 2 - 1) * sg - .52) / .48, 0, 1)
        Wc = chain_w(rig, ids, k, 'UpperChest')
        W = np.where((k > 0)[:, None], Wc, W)
    m.W = W
    m.loose = True
    ch.add(m)

    # hair like spray: white from the crown, sea-blue at its ends, down to the knees
    h = ch.hair
    long_hair(ch, 1.02, layers=((.010, 15, .032, 1.0), (.018, 14, .031, .93), (.026, 12, .029, .84)), flare=.075, grav=.22, wave=.022, n=20, back=.024)
    for sg in (-1, 1):
        a0 = H.flow((sg * 46, 72), (sg * 66, 16), 6, (.013, .016), .006)
        e_ = a0[-1]
        ids = rig.chain('sideL' if sg > 0 else 'sideR', 'Head', [e_, e_ + [-sg * .014, -.10, -.012], e_ + [sg * .010, -.22, -.040], e_ + [-sg * .012, -.34, -.050], e_ + [sg * .020, -.46, -.050]], stiffness=.8, drag=.42, gravity=.25)
        for dph, w, L in ((-10, .015, .33), (2, .021, .46), (14, .018, .39)):
            p = H.flow((sg * (42 + dph * .5), 72), (sg * (66 + dph), 16), 6, (.013, .018), .006)
            e1 = p[-1]
            h.lock(np.vstack([p, [e1 + [-sg * .014, -L * .22, -.011], e1 + [sg * .010, -L * .48, -.036], e1 + [-sg * .012, -L * .74, -.046], e1 + [sg * .018, -L, -.046]]]), w, .36, 'long', 19, chain=ids, t0=.32, nblend=.6)
    h.fringe([(0, 73, -16, 43, -24, 1.480, .022), (-4, 73, -31, 42, -42, 1.468, .021), (-8, 72, -46, 38, -57, 1.446, .019), (3, 73, 11, 43, 15, 1.488, .021), (7, 73, 28, 42, 38, 1.472, .021), (12, 72, 44, 39, 55, 1.450, .019)], lift=.020, tuck=.012)
    h.fringe([(0, 76, -23, 46, -31, 1.498, .012), (3, 76, 19, 46, 26, 1.500, .012), (1, 75, -3, 46, -5, 1.506, .012)], lift=.027, tuck=.018)

    # crown of golden waves with pearls for foam
    cr = [(0, 50), (45, 45), (80, 34), (110, 24)]
    at = lambda ph, h_: H.at(ph, np.interp(abs(ph), *np.array(cr, float).T), h_)[0]
    band_ = np.array([at(ph, .0400) for ph in np.linspace(-108, 108, 34)])
    ch.add(tube(band_, .0052, 6, paint='yd_gold'), bone='Head')
    for i, (ph, r) in enumerate(((-19, .046), (19, .046), (-38, .032), (38, .032), (-56, .026), (56, .026), (-74, .021), (74, .021))):
        c0 = at(ph, .0410)
        n = nz(nz(c0 - H.c) * [1, .35, 1])
        Rc = facing(n)
        sg = 1 if ph <= 0 else -1
        for mir in (sg,):
            k = curl(r) * [mir, 1, 1]
            ch.add(tube(k, np.interp(np.linspace(0, 1, len(k)), [0, .3, 1], [.0052, .0046, .0018]) * (r / .05) ** .4, 6, paint='yd_gold', share=f'crl{i}').xform(R=Rc, t=c0), bone='Head')
        ch.add(sphere(c0 + Rc @ np.array([sg * r * .30, r * 1.28, .002]), .0062, 10, 7, 'ye_pearl'), bone='Head')
    c0 = at(0, .0410)                                            # a golden shell in the middle, the great pearl before it
    Rc = facing(nz(nz(c0 - H.c) * [1, .35, 1]))
    ch.add(fan_shell(.062, n=9, a='#c98f42', b='#fff0c0').xform(R=Rc, t=c0 - [0, .004, 0]), bone='Head')
    ch.add(sphere(c0 + Rc @ np.array([0, .016, .018]), .0150, 14, 10, 'ye_pearl'), bone='Head')
    for sg in (-1, 1):
        q = at(sg * 84, .043)
        ids = rig.chain(f'crown{"L" if sg < 0 else "R"}', 'Head', [q, q + [sg * .006, -.05, -.004], q + [sg * .010, -.11, -.006], q + [sg * .010, -.17, -.008]], stiffness=.5, drag=.35, gravity=.9)
        for j in range(9):
            p = lerp(q, q + [sg * .010, -.16, -.008], j / 8)
            put_chain(ch, ids, sphere(p, .0042 if j % 3 else .0066, 7, 5, 'yd_gold' if j % 3 else 'ye_pearl', share=f'crp{j % 3}'), q, .17, 'Head')
        put_chain(ch, ids, fan_shell(.016, n=5, a='#9fe6e6', b='#ffffff', share='crs').xform(R=facing((sg * .6, .1, -1)), t=q + [sg * .010, -.186, -.008]), q, .17, 'Head')
    ch.finish(out, iris(192, '#14607c', '#38c4cc', '#eafff0', '#0c3a50', '#124658', '#ffffff', seed=4), dict(root='#f4fdff', mid='#d3f3f4', tip='#35b0c4', shine='#ffffff', dark=np.array([.70, .80, .90]), mid_at=.45, tip_at=1.0), atlas=2048, density=760, hair_size=(256, 512))


@painter
def yd_robe(c):
    c.dim = (.52, .52)
    c.s, c.t = c.p[:, 0] / .52 + .5, (c.p[:, 1].max() - c.p[:, 1]) / .52
    c.x, c.y = c.s * .52, c.t * .52
    r = cloth(c, '#3fbcc4', folds=0, ao=.45, seed=6, cool=(.72, .84, .99))
    r = lerp(r, shade_ao(c, np.tile(C('#d9f8f6'), (len(c.s), 1)), .45, (.74, .84, .99)), smooth(1.12, 1.33, c.p[:, 1])[:, None])
    sh = Sheet(c.p[:, 0], c.p[:, 1])
    for sx in (-1, 1):
        breaker(sh, sx * .088, 1.135, .060, ('#1a6fa4', '#37b6c6', '#c9f5ee'), flip=sx)
        cloudlet(sh, sx * .080, 1.235, .036, ('#ffffff', '#c9f1f0', '#7fd0d8'), flip=sx)
    r = sh.on(r)
    return gild(r, c, sh.g)


@painter
def yd_sleeve(c):
    """wing sleeves: white at the shoulder, waves along the long lower edge"""
    r = lerp(np.tile(C('#e6fbf9'), (len(c.s), 1)), C('#5fcdd2'), smooth(.25, .75, c.t)[:, None])
    r = lerp(r, C('#2489b6'), smooth(.72, 1., c.t)[:, None])
    r = shade_ao(c, r, .45, (.74, .84, .99))
    r = strokes(c, r, 16, 4, (0, 1, .15, .9), (60, 120), (.05, .12), (.003, .008), .18)
    y = c.dim[1] - c.y
    sh = Sheet(c.x, y)
    W = c.dim[0]
    n = max(3, int(W / .085))
    for i in range(-1, n + 1):
        breaker(sh, (i + .5) * W / n, .050, .090, ('#1a6fa4', '#37b6c6', '#c9f5ee'), flip=1)
    for i in range(3):
        fishy(sh, (i + .5) * W / 3, .175 + .03 * (i % 2), .050, 12 if i % 2 else -10, ('#eafcff', '#9fe6e6', '#ffffff'), flip=1 if i % 2 else -1)
    sh.put('#f4fbf6', smooth(.0150, .0143, y))
    sh.put('#1f9fb0', pat_wave(c.x, y - .001, .019) * (y < .0140))
    r = sh.on(r)
    return gild(r, c, np.maximum(sh.g, band(y, .0153, .0172, .0004)))


@painter
def is_trim2(c):
    """the wide belt: gold waves on deep blue"""
    r = cloth(c, '#154a80', folds=0, ao=.45, seed=3)
    d = np.minimum(c.y, c.dim[1] - c.y)
    k = pat_wave(c.x, c.y - c.dim[1] * .5 + .014, .028) * (np.abs(c.y - c.dim[1] * .5) < .014)
    return gild(r, c, np.maximum(k * .9, band(d, .0060, .0084, .0004) + band(d, .0008, .0022, .0003)))


ALL = dict(deogi=deogi, seokdol=seokdol, samchun=samchun, yeonhwa=yeonhwa, halmang=halmang, yeongdeung=yeongdeung)
if __name__ == '__main__':
    for n in (sys.argv[2].split(',') if len(sys.argv) > 2 else ALL):
        ALL[n](sys.argv[1])
