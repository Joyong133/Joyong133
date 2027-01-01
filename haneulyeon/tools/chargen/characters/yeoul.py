"""여울 — 수(물)의 기운, 작살. 물마을 해녀. 흰 물적삼과 남빛 소중이, 이마에 올린 물안경, 허리의 테왁과 망사리."""
import numpy as np
from build import Char
from mesh import *
from garment import *
from paint import painter, C, cloth, over, band, shade_ao, strokes, gild, pat_wave, pat_dots, pat_star, vnoise, fbm, ridge, aa, tile
from face import iris
from characters.common import *
from characters.seolha import silver
from embroidery import Sheet, breaker, fishy, scallop, seastar, bough

WHITE, NAVY, NAVY_D, TURQ, AQUA, CORAL, CORAL_D, CORD, PEARL = '#f8faf7', '#26386a', '#151f40', '#28aeb8', '#a8ece3', '#ff7d5c', '#c8432f', '#dcc08a', '#fff3e6'


def _ripples(x, y, w=.030, lw=.0006):
    """long soft wave lines, one above the other"""
    d = np.abs(((y + .18 * w * np.sin(x / w * 2.4)) / (w * .36)) % 1 - .5) * w * .36
    return aa(np.abs(w * .18 - d) - lw, .0004)


@painter
def ye_inner(c):
    """the dark diving dress, white chest band"""
    y = c.p[:, 1]
    r = cloth(c, NAVY, folds=0, ao=.5)
    k = smooth(1.2095, 1.2105, y)
    r = lerp(r, shade_ao(c, np.tile(C(WHITE), (len(y), 1)), .45, (.74, .84, .98)), k[:, None])
    r = over(r, TURQ, pat_wave(c.p[:, 0], y - 1.2125, .026) * k * (y < 1.246))
    r = over(r, TURQ, smooth(1.2485, 1.2495, y))
    g = band(y, 1.2070, 1.2086, .0004) + band(y, 1.2455, 1.2470, .0004)
    return silver(r, c, g)


@painter
def ye_top(c):
    """white summer cloth, thin enough for the light"""
    x, y = c.p[:, 0], c.p[:, 1]
    r = cloth(c, WHITE, folds=0, ao=.5, seed=2, cool=(.72, .84, .98))
    r = lerp(r, r * C('#bfe6ee'), (smooth(1.24, 1.10, y) * .5)[:, None])
    r = over(r, '#9fd9e2', _ripples(x + .3, y, .060) * .30)
    q = ridge(x * 9, y * 7 + c.p[:, 2] * 5, 3, 5)
    return r * (1 - .09 * smooth(.80, .97, q))[:, None]


@painter
def ye_hem(c):
    y = c.dim[1] - c.y
    r = cloth(c, WHITE, folds=0, ao=.45, seed=2, cool=(.72, .84, .98))
    r = strokes(c, r, 16, 4, (0, 1, .0, .7), (75, 105), (.02, .05), (.002, .004), .22)
    r = lerp(r, r * C('#bfe6ee'), .45)
    r = over(r, TURQ, smooth(.0125, .0118, y))
    r = over(r, WHITE, pat_wave(c.x, y - .001, .017) * (y < .0115))
    return silver(r, c, band(y, .0132, .0146, .0004))


@painter
def ye_collar(c):
    r = cloth(c, TURQ, folds=0, ao=.4, seed=3)
    s, w = c.s * c.dim[0], c.dim[0]
    r = over(r, WHITE, smooth(.0070, .0063, s))
    m = s - (w + .008) / 2
    r = over(r, AQUA, pat_wave(c.y, m + .0100, .020) * (np.abs(m) < .0088) * .95)
    return silver(r, c, band(s, .0074, .0086, .0003) + band(s, w - .0030, w - .0018, .0003))


@painter
def ye_sleeve(c):
    r = cloth(c, WHITE, folds=0, ao=.55, seed=5, cool=(.72, .84, .98))
    r = strokes(c, r, 9, 3, (.2, .8, .30, .75), (15, 60), (.05, .10), (.003, .007), .20)
    r = strokes(c, r, 9, 4, (0, 1, .02, .25), (70, 110), (.04, .08), (.003, .006), .18)
    r = strokes(c, r, 12, 8, (0, 1, .78, 1.), (70, 110), (.03, .06), (.002, .005), .24)
    r = over(r, '#9fd9e2', _ripples(c.x, c.y, .060) * .30)
    r = lerp(r, r * C('#8fd6de'), (smooth(.30, 1., c.t) * .6)[:, None])
    sh = Sheet(c.x, c.dim[1] - c.y)
    for cx, cy, s, a, f in ((.20, .135, .040, 20, 1), (.34, .100, .032, 8, 1), (.72, .130, .038, 160, -1), (.58, .165, .028, 172, -1)):
        fishy(sh, cx * c.dim[0], cy, s, a, flip=f)
    r = sh.on(r, .95)
    return silver(r, c, sh.g)


@painter
def ye_cuff(c):
    """rolled up, the printed lining outside"""
    y = c.y
    r = cloth(c, TURQ, folds=0, ao=.5, seed=7)
    r = strokes(c, r, 12, 2, (0, 1, .1, .9), (-10, 10), (.03, .06), (.0015, .003), .25)
    m = np.abs(y - c.dim[1] * .5)
    r = over(r, WHITE, pat_wave(c.x, y - c.dim[1] * .5 + .0135, .027) * (m < .0135))
    return silver(r, c, band(m, .0148, .0162, .0004))


@painter
def ye_wrap(c):
    """fingerless glove laced with white cord"""
    r = cloth(c, NAVY, folds=0, ao=.5, seed=5)
    u = np.abs(((c.y / .030) % 1) - .5) * .060 - np.abs(((c.s * 2) % 1) - .5) * .060
    r = over(r, '#0d1530', aa(np.abs(u) - .0036, .0006) * .6)
    r = over(r, WHITE, aa(np.abs(u) - .0022, .0005))
    d = np.minimum(c.y, c.dim[1] - c.y)
    r = over(r, TURQ, smooth(.0092, .0086, d))
    return silver(r, c, band(d, .0094, .0108, .0004) + band(d, .0008, .0018, .0003))


@painter
def ye_sash(c):
    r = cloth(c, CORAL, folds=0, ao=.45, seed=4, cool=(.92, .76, .90))
    r = strokes(c, r, 14, 5, (0, 1, .1, .9), (-8, 8), (.06, .14), (.0015, .004), .28)
    d = np.minimum(c.y, c.dim[1] - c.y)
    r = over(r, CORAL_D, band(d, -.01, .0022) * .8)
    r = over(r, '#ffd2b4', band(d, .0048, .0060, .0004))
    return r


@painter
def ye_ribbon(c, end=.15):
    """coral ribbon, white surf at its end"""
    y = c.dim[1] - c.y
    r = cloth(c, CORAL, grad=(CORAL_D, -.1, .5), folds=0, ao=.4, seed=6, cool=(.92, .76, .90))
    r = strokes(c, r, 7, 6, (.2, .8, .0, .8), (80, 100), (.05, .12), (.0015, .004), .28, wrap=False)
    d = np.minimum(np.minimum(c.x, c.dim[0] - c.x), y)
    if end:
        sh = Sheet(c.x, y)
        w = c.dim[0]
        breaker(sh, w * .36, .004, w * .62, (CORAL_D, '#ffab8c', '#fff1e4'), gold=False)
        r = lerp(r, C('#ffd9c4'), (smooth(end * .55, 0, y) * .45)[:, None])
        r = sh.on(r)
    return silver(r, c, band(d, .0014, .0026, .0003))


@painter
def ye_shorts(c):
    """the dark diving trousers: a slit at the side closed with white ties, surf along the hem"""
    y = c.dim[1] - c.y
    r = cloth(c, NAVY, folds=0, ao=.5, seed=8)
    r = strokes(c, r, 14, 3, (0, 1, .05, .75), (65, 115), (.04, .09), (.003, .006), .24)
    W = c.dim[0]
    r = over(r, TURQ, smooth(.0165, .0158, y))
    r = over(r, WHITE, pat_wave(c.x, y - .0015, .021) * (y < .0155))
    sh = Sheet(c.x, y)
    n = 6
    for i in range(-1, n + 1):
        breaker(sh, (i + .5) * W / n, .020, .046 if i % 2 else .036, ('#1f6fa8', '#2bb3bd', '#a8ece3'), flip=1)
    r = sh.on(r)
    for i in range(4):                       # ties at the side seam
        yy = .075 + i * .030
        u = np.abs(c.s - .75) * W
        r = over(r, WHITE, aa(np.maximum(np.abs(y - yy + u * .25) - .0017, u - .013), .0005))
        r = over(r, PEARL, aa(np.hypot(u, y - yy) - .0042, .0005))
    return silver(r, c, sh.g + band(y, .0170, .0184, .0004))


@painter
def ye_wrapskirt(c):
    """the sea from the deep to the surf: runs from white through turquoise into dark blue, breakers and fish along the hem"""
    y, t, W = c.dim[1] - c.y, c.t, c.dim[0]
    N = len(t)
    r = lerp(np.tile(C('#e9fbf7'), (N, 1)), C('#7fdcd8'), smooth(.06, .34, t)[:, None])
    r = lerp(r, C(TURQ), smooth(.30, .56, t)[:, None])
    r = lerp(r, C('#1f6fa8'), smooth(.52, .80, t)[:, None])
    r = lerp(r, C('#1d3a78'), smooth(.78, 1., t)[:, None])
    f = ridge(c.s * 26 + .5 * np.sin(t * 4), t * 2.2, 3, 4)
    r = r * (1 - .16 * smooth(.78, .97, f) * smooth(.02, .2, t))[:, None]
    r = over(r, '#ffffff', _ripples(c.x, y, .085, .0007) * .34 * smooth(.95, .5, t))
    r = shade_ao(c, r, .45, (.72, .82, .98))
    sh = Sheet(c.x, y)
    q = np.random.RandomState(5)
    for i in range(26):                      # bubbles
        bx, by, br = q.uniform(.04, .96) * W, q.uniform(.16, .40), q.uniform(.0028, .0075)
        ii = sh.near(bx, by, br * 1.5)
        d = np.hypot(sh.u[ii] - bx, sh.v[ii] - by)
        from embroidery import _sub, E
        _sub(sh, ii, '#ffffff', aa(np.abs(d - br) - .0006, E) * .9)
    for cx, cy, s, a, fl in ((.13, .235, .060, 18, 1), (.27, .300, .046, 8, 1), (.40, .235, .052, 24, 1), (.60, .245, .052, 158, -1), (.74, .310, .046, 172, -1), (.87, .235, .060, 160, -1)):
        fishy(sh, cx * W, cy, s, a, flip=fl)
    for k, (yy, s, n, off, cols) in enumerate(((.070, .088, 7, .0, ('#2a86b8', '#43c6c9', '#c9f5ee')), (.018, .100, 7, .5, ('#1f5c9a', '#2bb3bd', '#a8ece3')))):
        for i in range(-1, n + 1):
            breaker(sh, (i + off + .35) / n * W, yy, s * (1 - .12 * (i % 2)), cols)
    sh.put(TURQ, smooth(.0185, .0178, y))
    sh.put('#ffffff', pat_wave(c.x, y - .002, .023) * (y < .0175))
    for cx, r_ in ((.06, 72), (.31, 100), (.50, 90), (.69, 80), (.94, 108)):
        scallop(sh, cx * W, .0215, .022, r_)
    r = sh.on(r)
    e = np.minimum(c.x, W - c.x)
    return silver(r, c, np.maximum(sh.g, np.maximum(band(y, .0190, .0205, .0004), band(e, .0015, .0030, .0004))))


@painter
def ye_kerchief(c):
    """the diver's head cloth: white with printed waves, folded"""
    d = np.minimum(c.x, c.dim[0] - c.x)
    r = cloth(c, WHITE, folds=0, ao=.45, seed=9, cool=(.72, .84, .98))
    q = ridge(c.s * 3.2 + .4 * np.sin(c.y * 30), c.y * 9, 3, 6)
    r = r * (1 - .20 * smooth(.70, .95, q))[:, None]
    r = over(r, TURQ, pat_wave(c.y, c.x - c.dim[0] / 2 + .0105, .021) * (np.abs(c.x - c.dim[0] / 2) < .0105) * .92)
    r = over(r, TURQ, band(d, .0025, .0052, .0004))
    return r


@painter
def ye_kerend(c):
    """its free corners"""
    d = np.minimum(np.minimum(c.x, c.dim[0] - c.x), np.minimum(c.y, c.dim[1] - c.y))
    r = cloth(c, WHITE, folds=0, ao=.4, seed=9, cool=(.72, .84, .98))
    r = strokes(c, r, 6, 6, (.2, .8, .0, .9), (80, 100), (.03, .08), (.0015, .004), .25, wrap=False)
    e = c.dim[1] - c.y
    r = over(r, TURQ, pat_wave(c.x, c.y, .021) * (d > .006) * smooth(.045, .030, e) * .85)
    return over(r, TURQ, band(d, .0016, .0042, .0004))


@painter
def ye_lens(c):
    """thick glass full of sky"""
    u, v = (c.s - .5) * 2, (.5 - c.t) * 2
    r = lerp(np.tile(C('#0f5f86'), (len(u), 1)), C('#7ff0e6'), smooth(.9, -.9, v + .25 * u)[:, None])
    d = np.hypot(u, v)
    r = over(r, '#0a3f63', smooth(.72, .98, d) * .7)
    r = over(r, '#ffffff', aa(np.abs(u * .8 + v * .6 - .28) - .10, .03) * (d < .74) * .85)
    r = over(r, '#ffffff', aa(np.abs(u * .8 + v * .6 - .02) - .030, .03) * (d < .74) * .7)
    return r, .25


@painter
def ye_shell(c, a=CORAL, b=PEARL, n=7):
    """a fan shell, ribs running to the hinge"""
    f = np.abs(((c.s * n) % 1) - .5) * 2
    r = lerp(C(a), C(b), smooth(.05, .95, c.t)[:, None])
    r = r * (1 - .24 * smooth(.45, 1., f))[:, None]
    q = (c.t * 5) % 1
    r = r * (1 - .10 * smooth(.75, 1., q))[:, None]
    return shade_ao(c, r, .4), .22


@painter
def ye_pearl(c, col='#fff3ea'):
    n = c.n[:, 1] * .5 + .5
    r = lerp(C('#c4b6d6'), C(col), smooth(.0, .7, n)[:, None])
    r = lerp(r, r * C('#ffe0e6'), smooth(.2, .9, c.n[:, 0] * .5 + .5)[:, None])
    return over(r, '#ffffff', smooth(.84, .92, n)), .25


@painter
def ye_float(c):
    """the round float: coral cloth in a white net"""
    th = np.pi * c.t
    r = cloth(c, '#ff7449', folds=0, ao=.45, seed=3, cool=(.92, .72, .80))
    r = lerp(r, C('#ffc27a'), (smooth(.55, .05, c.t) * .55)[:, None])
    n = 9
    a = c.s * n
    k = np.abs(((a + th / np.pi * 4) % 1) - .5) * 2
    l = np.abs(((a - th / np.pi * 4) % 1) - .5) * 2
    w = np.maximum(np.sin(th), .15)
    net = np.maximum(smooth(1 - .16 / w, 1 - .11 / w, k), smooth(1 - .16 / w, 1 - .11 / w, l))
    kn = smooth(1 - .30 / w, 1 - .20 / w, k) * smooth(1 - .30 / w, 1 - .20 / w, l)
    r = over(r, '#a23a22', np.maximum(smooth(1 - .24 / w, 1 - .12 / w, k), smooth(1 - .24 / w, 1 - .12 / w, l)) * .45)
    return over(r, '#fbf4e4', np.maximum(net, kn)), .08


@painter
def ye_net(c):
    """the catch bag below it"""
    r = np.tile(C('#1b3a5c'), (len(c.s), 1)) * (.8 + .5 * vnoise(c.x * 60, c.y * 60, 3))[:, None]
    u, v, i, j = tile(c.x, c.y, .030, .030, .5)
    for (k, col, q) in ((0, '#ffe7d2', .0095), (1, '#ff9a7c', .0085), (2, '#8fe0d8', .0090)):
        m = (np.floor(vnoise(i * 3.1, j * 5.7, 8) * 3) == k)
        r = over(r, col, aa(np.hypot(u, v) - q, .0008) * m)
        r = over(r, '#ffffff', aa(np.hypot(u + .003, v + .003) - q * .28, .0008) * m)
    g = .0165
    a, b = np.abs((((c.x + c.y) / g) % 1) - .5) * 2, np.abs((((c.x - c.y) / g) % 1) - .5) * 2
    r = over(r, '#f4ecd8', np.maximum(smooth(.80, .88, a), smooth(.80, .88, b)))
    return shade_ao(c, r, .45), .05


@painter
def ye_iron(c):
    n = c.n[:, 1] * .5 + .5
    r = lerp(C('#56627c'), C('#dfe9f4'), smooth(.1, .9, n * .5 + c.s * .5)[:, None])
    return r * (.92 + .12 * vnoise(c.x * 200, c.y * 200, 3))[:, None], .9


@painter
def ye_straw(c, col='#e2c68c', dark='#9a7440'):
    """twisted straw, the sole of a sandal"""
    u = np.abs((((c.x + c.y * .6) / .0075) % 1) - .5) * 2
    r = lerp(C(col), C(dark), (smooth(.5, 1., u) * .8)[:, None])
    r = r * (.92 + .14 * vnoise(c.x * 600, c.y * 600, 2))[:, None]
    return shade_ao(c, r, .5)


def fan_shell(r, thick=.26, n=7, **kw):
    """a fan shell in the XY plane, its hinge at the origin and its dome towards +Z"""
    a = np.linspace(np.radians(-64), np.radians(64), n * 2 + 1)
    t = np.array([.0, .20, .58, 1.])
    f = np.abs((np.arange(n * 2 + 1) % 2))
    rim = (1 - .14 * (np.abs(a) / np.radians(64)) ** 2.2) * (.95 + .05 * f)
    top = np.array([np.stack([np.sin(a) * r * rim * q, np.cos(a) * r * rim * q, r * thick * np.sin(np.pi * min(q + .10, 1.) ** .8) ** .8 * (.72 + .28 * np.cos(a / np.radians(64) * 1.3)) * (.90 + .10 * f)], 1) for q in t])
    bot = top * [1, 1, 0] - [0, 0, r * .03]
    R = np.concatenate([top, bot[::-1]], 0)
    m = loft(R, False, 'ye_shell', **kw)
    S = len(a)
    m.st[:, 0] = np.tile(np.linspace(0, 1, S), len(R))
    m.st[:, 1] = np.repeat(np.r_[t, t[::-1]], S)
    return orient_out(m, np.array([[0, r * .5, r * .05]]))


def cowrie(r, **kw):
    """small egg shell with a slit"""
    return sphere((0, 0, 0), r, 8, 5, 'ye_pearl', (.78, 1.15, .55), **kw)


def facing(n, up=(0, 1, 0)):
    """matrix whose z looks along n"""
    n = nz(np.asarray(n, float))
    x = nz(np.cross(up, n))
    return np.stack([x, np.cross(n, x), n], 1)


def freckles(sk):
    """a dusting of sun over nose and cheeks"""
    n = sk.shape[0]
    y, x = np.mgrid[0:n, 0:n] / n
    r = np.random.RandomState(4)
    k = np.zeros((n, n))
    for i in range(44):
        sx = r.choice([-1, 1]) * r.beta(1.3, 1.6) * .215
        cx, cy, q = .5 + sx, .640 + .012 * np.cos(sx * 9) + r.normal() * .016, r.uniform(.0017, .0032)
        k = np.maximum(k, smooth(1.3, .5, np.hypot((x - cx) / q, (y - cy) / q)) * r.uniform(.35, .75))
    out = lerp(sk, sk * np.array([.84, .66, .56]), k[..., None])
    d = np.hypot((x - .5) / .16, (y - .628) / .030)
    return lerp(out, out * np.array([1., .88, .82]), (smooth(1.2, .0, d) * .55)[..., None])


def make(out):
    ch = Char('yeoul', 'Female', skin='#fbd6b6', seed=17,
              face=dict(skin='#fbd6b6', brow='#5b3527', lash='#2a1a22', eye_h=1.09, eye_w=1.08, eye_tilt=1.5, jaw=.97, cheek=1.01, chin=.001, blush_k=.50, blush='#ff8f78', lip='#e8695a', lip_k=.70, fringe=.42, white_sh='#a9b6c4'))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.235)
    ch.skin_area(['Lhand', 'Rhand'])
    ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .27)
    ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1])
    ch.skin_area(['Lleg', 'Rleg'], lambda v: .74 - v[:, 1])
    ch.skin_area(['Lfoot', 'Rfoot'])

    # ---------------- dark dress below, white jacket above, open at the neck
    inn = B.shell(['torso'], lambda v: np.minimum(1.262 - .03 * np.clip(v[:, 2] * 12, -1, 0) * 0 - v[:, 1], v[:, 1] - .99), off=.0055, it=5, paint='ye_inner')
    ch.add(inn, 'torso')

    def neck(v):
        x, y, z = v.T
        w = np.interp(y, [1.190, 1.25, 1.31, 1.35, 1.40], [0, .030, .050, .058, .056])
        front = np.where(y > 1.190, np.abs(x) - w, 1)
        col = np.hypot(x, z - .012) - np.interp(y, [1.34, 1.37], [.02, .060])
        op = np.where(z < .0, np.minimum(front, np.where(y > 1.34, col, 1)), np.where(y > 1.35, col, 1))
        return np.minimum(y - 1.140, op)
    top = B.shell(TOP, under(neck, .120), off=.0125, it=8, fat=lambda v: .004 * smooth(1.22, 1.14, v[:, 1]), paint='ye_top')
    ch.add(tuck(top, 1.22), *TOP)
    yh = [1.150, 1.138, 1.122, 1.106, 1.094]
    hm = skirt(B.ring_y(1.150, 72, .0165, convex=.9), yh, [0, .003, .008, .014, .019], paint='ye_hem', wave=.007)
    ch.add(hm, 'torso')
    ch.add(lining(hm, .003, 'plain', col='#cfeef0', size=(64, 64)))
    tt = Bvh(top.v, top.f)
    left = [(0, 1.380, .062), (-.046, 1.372, .038), (-.061, 1.350, .000), (-.056, 1.312, -.044), (-.036, 1.255, -.092), (-.006, 1.196, -.116), (.024, 1.155, -.114)]
    right = [(-p[0], p[1], p[2]) for p in left[:-1]]
    c2 = surf_ribbon(right, tt, .029, .0018, 30, .003, 'ye_collar', share='col')
    c1 = surf_ribbon(left, tt, .029, .0046, 36, .003, 'ye_collar', share='col')
    c2.st[:, 0] = 1 - c2.st[:, 0]
    ch.add([c2, c1], 'torso')
    for S in 'LR':
        sl = B.sleeve(S, [.070, .085, .11, .15, .19, .225, .252, .272, .286, .292], [.009, .014, .020, .026, .031, .035, .036, .034, .029, .018], 22,
                      drop=np.array([0, 0, .003, .007, .012, .016, .016, .013, .009, .005]), wr=.0034, wn=3.1, paint='ye_sleeve', share='slv')
        ch.add(sl, S + 'arm', smooth_w=2)
        ch.add(B.sleeve(S, [.262, .264, .274, .288, .302, .311, .312], [.022, .036, .0415, .0425, .0395, .031, .018], 22, drop=np.array([.008, .010, .010, .009, .007, .005, .003]), paint='ye_cuff', share='cuf'), S + 'arm')
        ch.add(B.sleeve(S, [.420, .425, .44, .47, .50, .518, .524], [.003, .0068, .0062, .0056, .0062, .0078, .003], 16, paint='ye_wrap', share='wrp'), S + 'arm')
    # bracelet of pearls and cowries on the left wrist
    rg = B.ring_x(.406, 13, .0075, 'Larm')
    for i, p in enumerate(rg):
        m = sphere((0, 0, 0), .0072, 7, 5, 'ye_pearl', share='prl') if i % 4 else cowrie(.0098, share='cow')
        cx = B.arm_axis(.406, 'Larm')
        ch.add(m.xform(R=facing(p - cx, (1, 0, 0)), t=p), 'Larm')
    ch.add(tube(np.vstack([rg, rg[:1]]), .0022, 5, paint='plain', col=CORD, cap=False), 'Larm')
    # knot at the crossing
    kp = np.array([.020, 1.160, -.134])
    ch.add(bow(kp, (1, .05, .1), (.05, 0, -1), .048, .030, 'ye_ribbon', droop=.010, tilt=.12, end=0., share='bow1'), 'torso')
    ch.add(fan_shell(.020, share='fsh').xform(R=facing((.05, .1, -1)), t=kp + [0, -.011, -.008]), 'torso')
    for i, (dx, L) in enumerate(((.006, .150), (-.014, .120))):
        path = [kp + [0, .0, 0], kp + [dx, -.035, -.010], kp + [dx * 2.0, -L * .6, -.012], kp + [dx * 2.2, -L, -.008]]
        ch.add(hang(rig, f'goreum{i}', 'Chest', path, .026, 3, (0, 0, -1), 'ye_ribbon', spring=dict(stiffness=.55, drag=.45, gravity=.8), share='gor', n=12))

    # ---------------- necklace: cord, pearls, cowries and a drop of sea glass
    P = spline([(0, 1.400, .056), (-.046, 1.388, .034), (-.064, 1.352, -.010), (-.044, 1.306, -.066), (0, 1.278, -.096), (.044, 1.306, -.066), (.064, 1.352, -.010), (.046, 1.388, .034)], 61, True)
    Q, N, _, _ = B.tree('torso').near(P)
    P = Q + N * .0042
    ch.add(tube(np.vstack([P, P[:1]]), .0014, 4, paint='plain', col='#c89a6a', cap=False), 'torso')
    fr = np.nonzero((P[:, 2] < -.035))[0]
    fr = fr[np.argsort(P[fr, 0])]
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[fr], axis=0), axis=1))]
    for i, u in enumerate(np.linspace(0, d[-1], 15)):
        p = np.array([np.interp(u, d, P[fr, k]) for k in range(3)])
        n = np.array([np.interp(u, d, N[fr, k]) for k in range(3)])
        if i == 7:
            continue
        m = cowrie(.0098, share='cow') if i % 2 else sphere((0, 0, 0), .0078, 7, 5, 'ye_pearl', share='prl')
        ch.add(m.xform(R=facing(n), t=p + n * .0042), 'torso')
    q = P[np.argmin(P[:, 1])]
    ch.add(disc(q + [0, -.001, -.004], (0, 0, -1), .0070, 10, .004, 'metal', col='#f4f8ff', dark='#7d8cae'), 'torso')
    ch.add(sphere(q + [0, -.017, -.006], .0092, 12, 8, 'jade_gem', (1, 1.5, .75), col='#9ff5ea', dark='#1a86a8'), 'torso')

    # ---------------- sash, rope belt, shell buckle
    sash = np.array([B.ring_y(y, 44, o, convex=1.) for y, o in ((1.104, .0070), (1.098, .0110), (1.072, .0150), (1.048, .0180), (1.034, .0190), (1.028, .0150))])
    ch.add(loft(sash, True, 'ye_sash', flip=True), 'torso')
    for y, o in ((1.072, .0200), (1.060, .0215)):
        r = B.ring_y(y, 40, o, convex=1.)
        r[:, 1] += .004 * np.sin(np.linspace(0, 2 * np.pi, 40, endpoint=False) * 3 + y * 90)
        ch.add(tube(np.vstack([r, r[:1]]), .0048, 6, paint='rope', turns=70, col='#f3e6c8', dark='#a58552', cap=False), 'torso')
    f = B.ring_y(1.062, 40, .026, convex=1.)[20]
    ch.add(fan_shell(.037, n=11, share='fsb').xform(R=facing((0, .10, -1)), t=f + [0, -.018, .002]), 'torso')
    for sx in (-1, 1):
        ch.add(seastar3(.017).xform(R=facing((sx * .45, .1, -1)) @ rot([0, 0, 1], sx * 14), t=B.ring_y(1.064, 72, .026, convex=1.)[36 - sx * 7]), 'torso')
        ch.add(sphere(f + [sx * .040, -.004, .002], .0075, 9, 6, 'ye_pearl', share='prl'), 'torso')
    for i, (sx, L) in enumerate(((-.010, .150), (.014, .115))):         # rope ends
        p = f + [sx, -.014, -.002]
        ids = rig.chain(f'rope{i}', 'Hips', [p, p + [sx * .4, -L * .5, -.016], p + [sx * .8, -L, -.020]], stiffness=.6, drag=.45, gravity=1., collide='legs')
        put_chain(ch, ids, tube(spline([p, p + [sx * .4, -L * .5, -.016], p + [sx * .8, -L, -.020]], 8), .0044, 6, paint='rope', turns=16, col='#f3e6c8', dark='#a58552'), p, L, 'Hips')
        put_chain(ch, ids, sphere(p + [sx * .8, -L - .006, -.020], .0095, 9, 6, 'ye_pearl', share='prl'), p, L, 'Hips')

    # ---------------- short trousers
    pel = B.shell(['torso'], lambda v: 1.045 - v[:, 1], off=.0065, it=3, paint='plain', col=NAVY)
    ch.add(pel, 'torso')
    for S, sd in (('L', 0), ('R', 2)):
        ch.add(baggy(ch, S, [.880, .865, .84, .81, .78, .75, .72, .695, .683, .6815], [.008, .0125, .017, .020, .023, .026, .029, .031, .030, .024], 26, .0035, 7, sd, 'ye_shorts', share='shs'), S + 'leg', smooth_w=2)

    # ---------------- the sea at her back: a skirt open at the front
    ys = [1.052, 1.035, 1.00, .95, .89, .82, .75, .68, .61, .55, .505]
    fl = [0, .011, .029, .052, .072, .088, .102, .116, .131, .144, .152]
    panel(ch, 'wrap', 'Hips', 1.052, -.335, .335, ys, fl, off=.0125, seg=49, count=8, joints=5, paint='ye_wrapskirt',
               cut=lambda q: .46 + .54 * np.sin(np.pi * np.clip(q, 0, 1)) ** .62 + .025 * np.cos(q * 2 * np.pi * 6), lin='#9fe6df', legs=.16, top=.08, clear=.020,
               spring=dict(stiffness=.95, drag=.45, gravity=.6, collide='legs', radius=.012))

    # ---------------- coral bow with long ends
    bk = np.array([.012, 1.072, .060])
    ch.add(bow(bk + [0, 0, .012], (1, 0, 0), (0, .1, 1), .112, .070, 'ye_ribbon', droop=.030, tilt=.18, end=0., share='bow2'), 'torso')
    ch.add(sphere(bk + [0, 0, .024], .017, 12, 8, 'plain', (1, 1.15, .7), col=CORAL_D), 'torso')
    for sx in (-1, 1):
        path = [bk + [sx * .010, -.008, .020], bk + [sx * .030, -.09, .075], bk + [sx * .050, -.26, .130], bk + [sx * .060, -.46, .165]]
        ch.add(hang(rig, 'tail' + ('L' if sx < 0 else 'R'), 'Hips', path, np.interp(np.linspace(0, 1, 14), [0, .2, .9, 1], [.026, .046, .060, .056]), 4, (0, .3, 1), 'ye_ribbon', spring=dict(stiffness=.6, drag=.4, gravity=.7), share='btl'))

    # ---------------- float and catch bag on the left hip
    p0, pc = np.array([-.118, 1.050, .052]), np.array([-.198, .962, .118])
    tw = rig.chain('tewak', 'Hips', [p0, pc, pc + [-.010, -.150, .012], pc + [-.012, -.250, .014]], stiffness=1.1, drag=.5, gravity=.7, collide='legs', radius=.05)
    bn = lambda i: rig.names[tw[i]]
    Rf = rot([0, 0, 1], 16) @ rot([1, 0, 0], -14)
    ch.add(sphere((0, 0, 0), .092, 26, 16, 'ye_float', (1, .88, 1)).xform(R=Rf, t=pc), bone=bn(0))
    a = np.linspace(0, 2 * np.pi, 25)
    ch.add(tube(np.stack([np.sin(a) * .0935, 0 * a, np.cos(a) * .0935], 1), .0058, 6, paint='rope', turns=60, col='#f3e6c8', dark='#a58552', cap=False).xform(R=Rf, t=pc), bone=bn(0))
    tp = Rf @ np.array([0, .081, 0]) + pc
    ch.add(tube(spline([tp, (tp + p0) / 2 + [0, .016, .004], p0], 8), .0052, 6, paint='rope', turns=16, col='#f3e6c8', dark='#a58552'), bone=bn(0))
    ch.add(tube(np.stack([np.sin(a) * .016, 0 * a, np.cos(a) * .016], 1), .0050, 6, paint='rope', turns=14, col=CORAL, dark=CORAL_D, cap=False).xform(R=Rf, t=tp), bone=bn(0))
    bt = Rf @ np.array([0, -.080, 0]) + pc
    pr = [(.040, .010), (.046, .004), (.041, -.006), (.050, -.034), (.058, -.070), (.056, -.106), (.040, -.134), (.016, -.148), (0, -.150)]
    b_ = np.linspace(0, 2 * np.pi, 18, endpoint=False)
    bag = loft(np.array([np.stack([r * np.sin(b_), np.full(18, y), r * np.cos(b_) * .84], 1) for r, y in pr]), True, 'ye_net')
    ch.add(orient_out(bag, np.array([[0, y, 0] for y in np.linspace(-.14, 0, 9)])).xform(t=bt + [0, -.010, 0]), bone=bn(1))
    ch.add(tube(np.stack([np.sin(a) * .0455, 0 * a, np.cos(a) * .0385], 1), .0050, 6, paint='rope', turns=30, col='#f3e6c8', dark='#a58552', cap=False).xform(t=bt + [0, -.005, 0]), bone=bn(1))
    for i, (x, z, k) in enumerate(((-.022, .012, 0), (.016, .016, 1), (.000, -.018, 2), (.026, -.010, 0), (-.026, -.014, 1))):
        m = fan_shell(.030, share='fsh').xform(R=rot([0, 1, 0], i * 70) @ rot([1, 0, 0], -24), t=(0, -.006, 0)) if k == 0 else (sphere((0, .012, 0), .014, 10, 7, 'ye_pearl', share='prb') if k == 1 else seastar3(.024).xform(R=rot([1, 0, 0], -60), t=(0, .016, 0)))
        ch.add(m.xform(t=bt + [x, .002, z]), bone=bn(1))

    # ---------------- iron bar for abalone on the right hip
    R_ = rot([0, 1, 0], 128) @ rot([1, 0, 0], 13) @ rot([0, 0, 1], 5)
    o_ = np.array([.113, 1.020, -.104])
    add = lambda m: ch.add(m.xform(R=R_, t=o_), bone='Hips')
    add(extrude_poly([(-.010, -.06), (-.0125, -.20), (-.017, -.245), (-.010, -.262), (.010, -.262), (.017, -.245), (.0125, -.20), (.010, -.06)], .0055, .18, paint='ye_iron'))
    add(tube([(0, -.070, 0), (0, .030, 0)], .0105, 9, paint='rope', turns=14, col='#3fb7bd', dark='#16576c', flat=.75))
    add(sphere((0, .036, 0), .0125, 10, 7, 'ye_pearl', share='prb'))
    add(tube(spline([(0, .040, .004), (.020, .060, .010), (.006, .082, .004), (-.016, .060, .0), (0, .040, -.004)], 13), .0026, 5, paint='rope', turns=18, col=CORAL, dark=CORAL_D))

    # ---------------- bare legs: band, anklet, sandals laced up the calf
    r = B.ring_leg(.585, 30, .0030, 'Lleg')
    ch.add(tube(np.vstack([r, r[:1]]), .0052, 6, paint='rope', turns=40, col=CORAL, dark=CORAL_D, cap=False), 'Lleg')
    for i in range(0, 30, 3):
        ch.add((cowrie(.0100, share='cow') if i % 2 else sphere((0, 0, 0), .0072, 7, 5, 'ye_pearl', share='prl')).xform(R=facing(r[i] - B.leg_axis(.585, 'Lleg')), t=r[i] + nz(r[i] - B.leg_axis(.585, 'Lleg')) * .003), 'Lleg')
    for S, sg in (('L', -1), ('R', 1)):
        sole(ch, S)
        t2 = Bvh(B.skin.v, B.skin.f[np.isin(B.part[B.skin.f[:, 0]], [S + 'leg', S + 'foot'])])
        for k in (-1, 1):                                            # two ribbons cross up to the calf
            a = np.linspace(0, 2.55 * np.pi, 34)
            y = np.linspace(.118, .335, 34)
            Pq = []
            for i in range(34):
                rr = B.ring_leg(y[i], 32, .004, S + 'leg') if y[i] > .158 else B.ring_leg(.158, 32, .004, S + 'leg') * [1, 0, 1] + [0, y[i], 0]
                u = ((.5 + k * a[i] / (2 * np.pi)) % 1) * 32
                i0 = int(u) % 32
                Pq.append(lerp(rr[i0], rr[(i0 + 1) % 32], u - int(u)))
            ch.add(surf_ribbon(Pq, t2, .0115, .0020 + .0010 * (k > 0), 34, .0016, 'plain', col=TURQ if k > 0 else '#35c2c6', resample=False, share=f'lc{k}'), S + 'leg', S + 'foot')
        rr = B.ring_leg(.340, 32, .0045, S + 'leg')
        ch.add(tube(np.vstack([rr, rr[:1]]), .0038, 6, paint='rope', turns=34, col='#f3e6c8', dark='#a58552', cap=False, share='clf'), S + 'leg')
        sd = rr[8 if sg > 0 else 24]
        ch.add(fan_shell(.0165, share='fsh').xform(R=facing((sg, .1, 0)), t=sd + [sg * .006, -.008, 0]), S + 'leg')

    # ---------------- hair: drawn to the left into a thick plait over the shoulder
    h = ch.hair
    line = [(-180, -44), (-150, -43), (-125, -32), (-100, 0), (-80, 12), (-55, 32), (-25, 47), (0, 49), (25, 47), (55, 32), (80, 12), (100, 0), (125, -32), (150, -43)]
    h.cap(line, .007)
    tie = H.at(152, -30, .026)[0]
    part_ = -16
    for ph, th in ((-64, 32), (-80, 20), (-97, 4), (-112, -14), (-130, -30), (-150, -38), (-172, -40), (168, -38), (126, -24), (112, -10), (97, 6), (80, 20), (64, 32)):
        q0 = H.flow((part_ + (ph - part_) * .35, 74), (ph * .97, th + 12), 5, (.014, .020), .010)
        q1 = H.flow((ph * .97, th + 12), (152 if ph > 0 or ph < -140 else -200, -24), 6, (.021, .024), .010 if ph < 0 else .006)
        h.lock(np.vstack([q0, q1[1:], tie[None]]), .029, .34, 'tied', 15, t_range=(.03, .40))
    for ph, th in ((-40, 62), (-90, 60), (-140, 58), (180, 56), (140, 56), (100, 58), (55, 62)):
        q0 = H.flow((part_ + (ph - part_) * .25, 80), (ph, th - 22), 5, (.018, .031), .008)
        q1 = H.flow((ph, th - 22), (152 if ph > 0 or ph < -140 else -200, -22), 7, (.031, .026), .010)
        h.lock(np.vstack([q0, q1[1:], tie[None]]), .033, .34, 'tied', 17, t_range=(.03, .40))
    path = np.array([tie, (-.078, 1.412, .060), (-.104, 1.396, .004), (-.116, 1.350, -.062), (-.110, 1.262, -.124), (-.100, 1.160, -.152), (-.094, 1.060, -.158), (-.092, .985, -.150)])
    full = np.vstack([path, [(-.094, .930, -.142), (-.098, .880, -.134)]])
    F = spline(full, 60)
    L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(F, axis=0), axis=1))]
    at = lambda s: np.array([np.interp(s * L_[-1], L_, F[:, k]) for k in range(3)])
    i0 = .30
    ids = rig.chain('braid', 'Head', [at(s) for s in np.linspace(i0, 1, 6)], stiffness=.55, drag=.5, gravity=.7, collide='back', radius=.030)
    n0 = len(h.parts)
    nb = 62
    bd = F[L_ <= L_[-1] * .84]
    h.braid(bd, .037, None, 7, nb, t_range=(.12, 1.))
    up_ = rig.id('UpperChest')
    for m in h.parts[n0:]:
        from scipy.spatial import cKDTree
        s_ = L_[cKDTree(F).query(m.v)[1]] / L_[-1]
        W = chain_w(rig, ids, np.clip((s_ - i0) / (1 - i0), 0, 1), 'Head')
        k = smooth(.02, .24, s_) * smooth(i0 + .10, i0 - .02, s_)        # where it lies on the shoulder it goes half with the chest
        W *= (1 - .5 * k)[:, None]
        W[:, up_] += .5 * k
        m.W = W
    e = at(.83)
    dn = nz(at(1.) - e)
    for i in range(9):                                                   # the free end
        a = i * 2.39996
        o = np.array([np.cos(a), 0, np.sin(a)]) * np.sqrt((i + .5) / 9)
        q = [e - dn * .014, e + dn * .020 + o * .020, e + dn * .065 + o * .036, e + dn * (.105 + .02 * (i % 3)) + o * .022]
        h.lock(np.array(q), .017, .5, 'tail', 9, up=nz(o + 1e-3), nblend=.2, t_range=(.80, 1.))
        h.parts[-1].W = chain_w(rig, ids, np.repeat(np.linspace((.83 - i0) / (1 - i0), 1, 9), len(h.parts[-1].v) // 9), 'Head')
    tN = (.83 - i0) / (1 - i0)
    for k, (dy, rr, pt, kw) in enumerate(((-.010, .0235, 'rope', dict(turns=10, col=CORAL, dark=CORAL_D)), (.004, .0245, 'rope', dict(turns=10, col='#f3e6c8', dark='#a58552')))):
        a = np.linspace(0, 2 * np.pi, 17)
        x_ = nz(np.cross(dn, [0, 0, 1.]))
        z_ = np.cross(x_, dn)
        m = tube(e + dn * dy + (np.cos(a)[:, None] * x_ + np.sin(a)[:, None] * z_) * rr, .0058, 6, paint=pt, cap=False, **kw)
        m.W = chain_w(rig, ids, np.full(len(m.v), tN), 'Head')
        m.loose = True
        ch.add(m)
    for m in (fan_shell(.027, share='fsh').xform(R=facing((-.25, .1, -1)), t=e + [-.006, -.018, -.029]), sphere(e + [.016, -.006, -.028], .0080, 9, 6, 'ye_pearl', share='prl')):
        m.W = chain_w(rig, ids, np.full(len(m.v), tN), 'Head')
        m.loose = True
        ch.add(m)
    # pearls plaited in
    for s in (.36, .46, .56, .66, .75):
        p = at(s)
        m = sphere(p + nz(np.array([p[0] * .6, 0, -1.])) * .032 + [.004 * (-1) ** int(s * 100), 0, 0], .0078, 9, 6, 'ye_pearl', share='prl')
        m.W = chain_w(rig, ids, np.full(len(m.v), (s - i0) / (1 - i0)), 'Head')
        m.loose = True
        ch.add(m)
    # nape wisps
    spikes(h, [(-162, 4, -166, -54, .024, .018), (-138, 2, -142, -52, .024, .018), (176, 4, 178, -54, .022, .018)])
    # fringe, parted on her right, tips lifted by the salt
    h.fringe([(-20, 73, 2, 42, 10, 1.486, .024, .013), (-16, 73, 20, 42, 30, 1.476, .024, .014), (-13, 73, 36, 41, 46, 1.468, .022, .016), (-10, 72, 50, 37, 60, 1.452, .020, .018),
              (-24, 73, -14, 43, -12, 1.492, .022, .012), (-26, 72, -32, 41, -36, 1.478, .023, .014), (-28, 70, -46, 37, -54, 1.458, .020, .017)], lift=.022, tuck=.013)
    h.fringe([(-18, 75, 10, 46, 20, 1.508, .012), (-14, 75, 28, 46, 41, 1.500, .012), (-23, 75, -4, 47, -2, 1.512, .012), (-27, 75, -24, 46, -23, 1.506, .011), (-27, 74, -40, 43, -46, 1.496, .011)], lift=.028, tuck=.018)
    spikes(h, [(-14, 82, 34, 66, .052, .012), (-22, 82, -64, 62, .048, .011), (-18, 84, 150, 64, .050, .013)])
    # wavy locks before the ears
    for sg in (-1, 1):
        p = H.flow((sg * 46, 70), (sg * 68, 16), 6, (.014, .018), .006)
        e0 = p[-1]
        w = 1. if sg < 0 else .78                                       # the longer one on the side without the plait
        q = [e0 + np.array([-sg * .012, -.050, -.006]) * [1, w, 1], e0 + np.array([-sg * .002, -.110, -.016]) * [1, w, 1], e0 + np.array([-sg * .020, -.170, -.022]) * [1, w, 1], e0 + np.array([-sg * .006, -.225, -.036]) * [1, w, 1]]
        ids2 = rig.chain('sideL' if sg > 0 else 'sideR', 'Head', [e0] + q, stiffness=.75, drag=.4, gravity=.45)
        h.lock(np.vstack([p, q]), .021, .42, 'long', 18, chain=ids2, t0=.38, nblend=.5)
        p = H.flow((sg * 52, 70), (sg * 80, 12), 6, (.013, .018), .006)
        e1 = p[-1]
        h.lock(np.vstack([p, [e1 + np.array([-sg * .010, -.045, -.002]) * [1, w, 1], e1 + np.array([-sg * .002, -.095, -.012]) * [1, w, 1], e1 + np.array([-sg * .018, -.140, -.020]) * [1, w, 1]]]), .016, .42, 'long', 15, chain=ids2, t0=.44, clen=.65, nblend=.5)
        p = H.flow((sg * 38, 72), (sg * 58, 26), 5, (.016, .018), .004)
        h.lock(np.vstack([p, [p[-1] + [-sg * .010, -.045, -.010], p[-1] + [-sg * .002, -.088, -.010]]]), .010, .5, 'long', 12, nblend=.6)

    # ---------------- head cloth, knotted on her right
    kl = [(-180, -12), (-130, 0), (-100, 20), (-75, 40), (-45, 56), (0, 63), (45, 56), (75, 40), (100, 20), (130, 0)]
    head_band(ch, kl, lambda_w(56, .044, .030), lambda p: lerp(.040, .0455, smooth(120, 70, np.abs(p))) - .0065 * smooth(45, 15, np.abs(p)), 56, 'ye_kerchief')
    kt = H.at(-46, 56, .054)[0]
    n = nz(kt - H.c)
    Rk = facing(n)
    ch.add(sphere((0, 0, 0), .0165, 12, 8, 'ye_kerend', (1.15, .95, .8)).xform(R=Rk, t=kt), bone='Head')
    for a, L, w in ((52, .105, .052), (104, .100, .050), (196, .060, .034)):
        d = Rk @ np.array([np.cos(np.radians(a)), np.sin(np.radians(a)), 0])
        P = spline([kt, kt + d * L * .35 + n * .020, kt + d * L * .75 + n * .026, kt + d * L + n * .014], 9)
        ch.add(ribbon(P, n, L * .0 + w * interp(np.linspace(0, 1, 9), [(0, .30), (.35, .80), (.70, 1.), (1, .12)]), .0024, 'ye_kerend', cross=5, bulge=.004, share='kre'), bone='Head')
    ch.add(seastar3(.020).xform(R=Rk @ rot([0, 0, 1], 12), t=kt + n * .014), bone='Head')

    # ---------------- round goggles pushed up over the fringe
    gl = np.array([(33, 46), (52, 44), (72, 38), (95, 26), (125, 12), (155, 2), (180, -2), (205, 2), (235, 12), (265, 26), (288, 38), (308, 44), (327, 46)], float)
    g_ = np.linspace(33, 327, 48)
    D = H.dir(g_, np.interp(g_, gl[:, 0], gl[:, 1]))
    P = H.c + D * (H.rad_of(D) + lerp(.0520, .0480, smooth(60, 100, np.minimum(g_, 360 - g_))))[:, None]
    ch.add(ribbon(P, nz(P - H.c), .0125, .003, 'plain', col='#5a3a2e', mask=.25), bone='Head')
    for sg in (-1, 1):
        c_ = H.at(sg * 15.5, 45.5, .0500)[0]
        n = nz(nz(c_ - H.c) + [0, 0, -.45])
        Rg = facing(n)
        a = np.linspace(0, 2 * np.pi, 25)
        circ = lambda r, z: (np.stack([np.cos(a) * r, np.sin(a) * r * .94, np.full(25, z)], 1)) @ Rg.T + c_
        rim = loft(np.array([circ(r, z)[:-1] for r, z in ((.0235, -.012), (.0290, -.010), (.0300, .000), (.0285, .0055), (.0250, .0060), (.0230, .0035))]), True, 'metal', col='#f0cf8a', dark='#9a6a34', share='gog')
        ch.add(orient_out(rim, circ(.0262, -.003)), bone='Head')
        gl_ = disc(c_ + n * .0005, n, .0245, 22, .0026, 'ye_lens', dome=.9, share='len')
        gl_.front = True
        ch.add(gl_, bone='Head')
        for k in (35, 145, 215, 325):
            ch.add(sphere(c_ + Rg @ np.array([np.cos(np.radians(k)) * .0272, np.sin(np.radians(k)) * .0256, .0058]), .0024, 6, 5, 'metal', col='#fff0c8', dark='#9a6a34', share='riv'), bone='Head')
    b0, b1 = H.at(-4.6, 46.5, .0555)[0], H.at(4.6, 46.5, .0555)[0]
    ch.add(tube([b0, (b0 + b1) / 2 + nz((b0 + b1) / 2 - H.c) * .003, b1], .0048, 7, paint='metal', col='#f0cf8a', dark='#9a6a34'), bone='Head')

    ir = iris(256, '#0d4a63', '#1fb3b4', '#fff0a0', '#08263a', '#10283a', '#f4ffd0', seed=14)
    ch.finish(out, ir, dict(root='#3d2420', mid='#7a4a35', tip='#43d3cb', shine='#f0b98c', dark=np.array([.62, .50, .52]), mid_at=.50, tip_at=.98), gloss='#e0aa82', skin_fn=freckles)


def lambda_w(n, a, b):
    """width of the head cloth around the head: broad in front, narrow at the nape"""
    ph = np.r_[np.linspace(-180, 180, n, endpoint=False), -180, -180 + 360 / n]
    return lerp(b, a, smooth(140, 40, np.abs(ph)))


@painter
def ye_seastar(c):
    n = c.n[:, 2] * .5 + .5
    r = lerp(C('#e2553c'), C('#ffb089'), smooth(.3, 1., n)[:, None])
    d = np.hypot(c.s - .5, c.t - .5)
    r = over(r, '#ffe3cf', aa(np.abs(((d * 26) % 1) - .5) - .17, .08) * smooth(.46, .1, d) * .7)
    return r, .1


def seastar3(r):
    """a small starfish in the XY plane, looking to +Z"""
    a = np.arange(20) / 20 * 2 * np.pi
    k = np.abs(((a / (2 * np.pi) * 5) % 1) - .5) * 2
    rim = r * lerp(.38, 1., k ** 1.8)
    R = []
    for q, z in ((1., 0), (.90, .20), (.55, .34), (0., .40)):
        rr = rim * q if q > .3 else rim * 0
        R.append(np.stack([np.sin(a) * rr, np.cos(a) * rr, np.full(20, z * r) * (.55 + .45 * (k if q < 1 else 0))], 1))
    m = loft(np.array(R), True, 'ye_seastar', share=f'sst{int(r * 1000)}')
    m.st = m.v[:, :2] / r * .5 + .5
    return orient_out(m, np.array([[0, 0, -r * .2]]))


def sole(ch, S, strap=TURQ):
    """straw sandal under the bare foot"""
    from scipy.spatial import ConvexHull
    B = ch.body
    k = np.isin(B.part, [S + 'foot'])
    v = B.skin.v[k]
    lo = v[v[:, 1] < .075]
    P = lo[:, [0, 2]]
    hull = P[ConvexHull(P).vertices]
    c = hull.mean(0)
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    d = np.stack([np.sin(a), np.cos(a)], 1)
    rad = np.array([max((hull - c) @ q) for q in d])
    # support function to outline
    pts = []
    for q in d:
        t = np.inf
        for p0, p1 in zip(hull, np.roll(hull, -1, 0)):
            e = p1 - p0
            den = q[0] * e[1] - q[1] * e[0]
            if abs(den) < 1e-12:
                continue
            w = p0 - c
            s, u = (w[0] * e[1] - w[1] * e[0]) / den, (w[0] * q[1] - w[1] * q[0]) / den
            if s > 0 and -1e-6 <= u <= 1 + 1e-6:
                t = min(t, s)
        pts.append(t)
    del rad
    t = np.array(pts) + .0065
    y0 = lo[:, 1].min() + .003
    ring = lambda q, y: np.stack([c[0] + d[:, 0] * t * q, np.full(40, y), c[1] + d[:, 1] * t * q], 1)
    R = [ring(0, y0), ring(.90, y0), ring(1.0, y0 - .003), ring(1.03, y0 - .010), ring(1.0, y0 - .018), ring(1.02, y0 - .026), ring(1.0, .003), ring(.93, 0), ring(0, 0)]
    m = loft(np.array(R), True, 'ye_straw', share='sol')
    m.st[:, 0] = np.tile(np.linspace(0, 1, 41), len(R))
    m = orient_out(m, np.array([[c[0], y0 * .5, c[1] + z] for z in np.linspace(-.06, .06, 7)]))
    ch.add(m, S + 'foot')
    sg = -1 if S == 'L' else 1
    t2 = B.tree(S + 'foot')
    cl = np.array([sg * .036, .075, -.088])
    for pth in ([cl, (sg * .020, .085, -.052), (sg * .012, .085, -.012), (sg * .014, .078, .024)], [cl, (sg * .060, .085, -.058), (sg * .082, .078, -.018), (sg * .086, .068, .020)]):
        ch.add(surf_ribbon(pth, t2, .0125, .0026, 20, .0036, 'plain', col=strap, bulge=.0015, share='stp'), S + 'foot')
    ch.add(tube([cl + [0, -.006, 0], [cl[0], y0 - .002, cl[2] - .004]], .0042, 6, paint='plain', col=TURQ), S + 'foot')
    ch.add(sphere(cl + [0, .002, .002], .0085, 9, 6, 'ye_pearl', (1, .8, 1), share='prl'), S + 'foot')


if __name__ == '__main__':
    import sys
    make(sys.argv[1])
