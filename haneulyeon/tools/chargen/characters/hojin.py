"""호진 — 금(쇠)의 기운, 화승총. 흰뫼의 산포수. 먹빛 털배자와 벙거지, 다홍 목도리, 달을 할퀸 범 발톱 무늬."""
import numpy as np
from build import Char
from mesh import *
from garment import *
from paint import painter, C, cloth, over, band, shade_ao, strokes, gild, pat_rhomb, pat_cloud, vnoise, fbm, ridge, aa
from face import iris
from characters.common import *
from characters.seolha import silver
from characters.yeoul import facing
from embroidery import Sheet

SLATE, SLATE_D, INK, SNOW, CRIM, CRIM_D, HIDE, HIDE_D = '#3a4a68', '#232d43', '#171c2b', '#f1f4fa', '#c22f40', '#7a1a2c', '#6b4a38', '#3a2620'
SILVER = dict(col='#f2f6ff', dark='#6b7c9e')
AMBER = dict(col='#ffb347', dark='#a8481a')


def tiger(u, y, W, w, seed=1, k=.30, rise=.9, reach=.30, soft=.0007):
    """tiger stripes: strokes that run in from both edges and thin out towards the middle; u 0..W across, y upwards"""
    sd = (u < W / 2).astype(float)
    e = np.clip(np.minimum(u, W - u), 0, None)
    v = y / w + .5 * sd - rise * e / W + .20 * np.sin(e / W * 9 + sd * 2 + seed)
    j = np.floor(v)
    a, b = vnoise(j * 7.31 + .5, sd * 3.7 + .5, seed), vnoise(j * 3.17 + .5, sd * 9.1 + .5, seed + 3)
    L = W * reach * (.62 + .80 * a)
    th = k * np.clip(1 - e / L, 0, 1) ** .62 * (.75 + .5 * b)
    return aa(np.abs(v - j - .5) * w - th * w, soft) * (e < L)


def claw(x, y, cx, cy, L, w, ang=68., gap=.030, n=3):
    """marks of a claw: n slanted cuts, thick in the middle and thin at the ends"""
    c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    dx, dy = x - cx, y - cy
    a, b = dx * c + dy * s, dx * s - dy * c
    out = np.zeros_like(x)
    for i in range(n):
        o = (i - (n - 1) / 2) * gap
        l = L * (1 if i == (n - 1) // 2 else .80)
        t = a / l
        h = w * np.clip(1 - np.abs(t + .12) ** 1.6, 0, 1) * np.where(t > -.2, 1, .9)
        out = np.maximum(out, aa(np.abs(b - o - .010 * t * t) - h, .0006) * (np.abs(t) < 1))
    return out


@painter
def hj_inner(c):
    """padded jacket: pale slate, quilted in long lozenges"""
    x, y = c.p[:, 0], c.p[:, 1]
    r = cloth(c, '#c9d2e2', folds=0, ao=.55, seed=2)
    u, v = (x + y) / .020, (x - y) / .020
    q = np.minimum(np.abs((u % 1) - .5), np.abs((v % 1) - .5))
    r = r * (1 - .20 * smooth(.40, .5, np.maximum(np.abs((u % 1) - .5), np.abs((v % 1) - .5))))[:, None] * (1.03 + .0 * q)[:, None]
    return lerp(r, r * C('#a9b4cf'), smooth(1.32, 1.12, y)[:, None] * .6)


@painter
def hj_sleeve(c):
    """the sleeve of the padded jacket, tiger stripes along the forearm"""
    r = cloth(c, '#c9d2e2', folds=0, ao=.55, seed=4)
    u, v = (c.x + c.y) / .020, (c.x - c.y) / .020
    r = r * (1 - .20 * smooth(.40, .5, np.maximum(np.abs((u % 1) - .5), np.abs((v % 1) - .5))))[:, None]
    r = strokes(c, r, 10, 3, (.1, .9, .25, .85), (20, 70), (.05, .10), (.003, .007), .24)
    r = lerp(r, r * C('#8f9cc0'), (smooth(.35, 1., c.t) * .65)[:, None])
    return r, 0.


@painter
def hj_collar(c):
    r = cloth(c, SLATE_D, folds=0, ao=.4, seed=3)
    s, w = c.s * c.dim[0], c.dim[0]
    r = over(r, SNOW, smooth(.0072, .0065, s))
    return silver(r, c, band(s, .0078, .0090, .0003) + band(s, w - .0030, w - .0018, .0003))


@painter
def hj_vest(c):
    """suede the colour of a winter night; on the back a full moon torn by three claws"""
    x, y, z = c.p.T
    r = cloth(c, SLATE, folds=0, ao=.5, seed=3)
    r = lerp(r, r * C('#8a97bd'), (smooth(1.42, 1.06, y) * .6)[:, None])
    r = r * (.94 + .12 * fbm(x * 60 + z * 40, y * 60, 3, 4))[:, None]
    f = ridge(x * 7 + z * 6, y * 5, 3, 8)
    r = r * (1 - .18 * smooth(.82, .97, f))[:, None]
    bk = smooth(.05, .35, c.n[:, 2])
    W = .33
    st = tiger(x + W / 2, y - 1.0, W, .042, 3, .27, .9, .25)
    r = over(r, '#141a2a', st * bk * .9)
    st2 = tiger(x + W / 2, y - 1.0 + .0035, W, .042, 3, .27, .9, .25) * (1 - st)
    d = np.hypot(x, y - 1.315)
    m = aa(d - .058, .0006) * bk
    cr = fbm(x * 34, y * 34, 3, 9)
    moon = lerp(np.tile(C('#dfe8fb'), (len(x), 1)), C('#aebde0'), smooth(.45, .75, cr)[:, None])
    r = lerp(r, shade_ao(c, moon, .35), m[:, None])
    cl = claw(x, y, 0, 1.312, .098, .0062, 64, .0315) * bk
    r = over(r, SLATE_D, cl * m)
    r = over(r, CRIM, cl * (1 - m))
    g = band(d, .0610, .0630, .0004) * bk * (1 - cl) + st2 * bk * .55
    return silver(r, c, g)


@painter
def hj_trim(c):
    r = cloth(c, CRIM, grad=(CRIM_D, .4, 1.2), folds=0, ao=.45)
    w = c.dim[0]
    return silver(r, c, band(c.x, .0014, .0030, .0003) + band(c.x, w - .0030, w - .0014, .0003))


@painter
def hj_panel(c, seed=0):
    """coat tails: stripes come in from both edges, a crimson hem under a line of silver"""
    y, W = c.dim[1] - c.y, c.dim[0]
    r = cloth(c, SLATE, folds=.0, ao=.5, seed=3)
    r = lerp(r, r * C('#7f8cb4'), (smooth(.15, .9, c.t) * .7)[:, None])
    r = strokes(c, r, 8, 6 + seed, (.05, .95, .0, .75), (80, 100), (.10, .22), (.003, .008), .30, wrap=False)
    st = tiger(c.x, y, W, .052, seed + 2, .30, .8, .42)
    hi = tiger(c.x, y + .0042, W, .052, seed + 2, .30, .8, .42) * (1 - st)
    k = smooth(c.dim[1] * .92, c.dim[1] * .55, y)
    mo = 0.
    if seed == 4:
        cx, cy, R = W * .50, c.dim[1] * .46, .062
        d = np.hypot((c.x - cx) * 1.2, y - cy)
        k = k * smooth(R + .004, R + .016, d)
        mo = (d, R, cx, cy)
    r = over(r, '#141a2a', st * k)
    if mo:
        d, R, cx, cy = mo
        m = aa(d - R, .0006)
        moon = lerp(np.tile(C('#e6edfb'), (len(y), 1)), C('#aebde0'), smooth(.45, .75, fbm(c.x * 34, y * 34, 3, 9))[:, None])
        r = lerp(r, shade_ao(c, moon, .35), m[:, None])
        cl = claw((c.x - cx) * 1.2, y, 0, cy - .004, .104, .0070, 62, .036)
        r = over(r, SLATE_D, cl * m)
        r = over(r, CRIM, cl * (1 - m))
        hi = np.maximum(hi * (d > R + .008), band(d, R + .0030, R + .0052, .0004) * (1 - cl) / .75)
        k = np.maximum(k, (d < R + .007) * 1.)
    e = np.minimum(np.minimum(c.x, W - c.x), y)
    r = over(r, CRIM, smooth(.0120, .0114, e))
    r = over(r, CRIM_D, smooth(.0042, .0036, e) * .8)
    return silver(r, c, np.maximum(hi * k * .75, band(e, .0122, .0142, .0003) + band(e, .0050, .0060, .0003)))


@painter
def hj_trouser(c):
    r = cloth(c, '#2b3347', folds=0, ao=.55, seed=9)
    r = strokes(c, r, 14, 2, (0, 1, .05, .95), (50, 130), (.08, .20), (.005, .012), .38)
    return strokes(c, r, 9, 5, (0, 1, .78, .98), (70, 110), (.05, .10), (.004, .008), .42)


@painter
def hj_legging(c):
    """hide leggings, laced crosswise"""
    r = np.tile(C(HIDE), (len(c.s), 1)) * (.84 + .30 * fbm(c.x * 60, c.y * 60, 3, 3))[:, None]
    r = lerp(r, r * C('#8a6a5a'), (smooth(.3, 1., c.t) * .5)[:, None])
    u = np.abs(((c.y / .052) % 1) - .5) * .104 - np.abs(((c.s * 2) % 1) - .5) * .104
    r = r * (1 - .45 * aa(np.abs(u) - .0070, .002))[:, None]
    r = over(r, '#e6ddd0', aa(np.abs(u) - .0036, .0006))
    r = over(r, '#a9978a', aa(np.abs(u + .0022) - .0008, .0006) * .7)
    return shade_ao(c, r, .5), .1


@painter
def hj_boot(c, sole=.030):
    y, z = c.p[:, 1], c.p[:, 2]
    r = np.tile(C('#4a3329'), (len(y), 1)) * (.84 + .28 * fbm(z * 90, y * 90 + c.p[:, 0] * 60, 3, 3))[:, None]
    r = lerp(r, np.tile(C('#211a1c'), (len(y), 1)), smooth(sole + .001, sole - .001, y)[:, None])
    toe = smooth(-.108, -.111, z) * (y > sole)
    r = over(r, HIDE_D, band(z, -.070, -.048, .001) * (y > sole))
    g = np.clip(band(z, -.0475, -.0455, .0004) * (y > sole) + band(z, -.0725, -.0705, .0004) * (y > sole) + toe, 0, 1)
    r, m = silver(shade_ao(c, r, .5), c, g, .15)
    return r, np.where(toe > .5, 1., m)


@painter
def hj_scarf(c, end=0., loop=False):
    """heavy crimson wool, silver tiger stripes near the ends"""
    x, y = (c.y, c.x) if loop else (c.x, c.y)
    r = cloth(c, CRIM, grad=None if loop else (CRIM_D, -.1, .7), folds=0, ao=.5, seed=6, cool=(.90, .74, .88))
    u, v = (x / .0075) % 1 - .5, (y / .0092 + np.abs((x / .0075) % 1 - .5) * .9) % 1 - .5
    r = r * (.86 + .22 * np.cos(u * np.pi) * smooth(.5, .15, np.abs(v)))[:, None]
    if loop:
        q = ridge(c.s * 5 + .6 * np.sin(c.t * 9), c.t * 7, 3, 3)
        return r * (1 - .30 * smooth(.70, .96, q))[:, None]
    r = strokes(c, r, 9, 6, (.15, .85, .0, .9), (82, 98), (.08, .20), (.002, .006), .26, wrap=False)
    if end:
        e = c.dim[1] - c.y
        st = tiger(c.x, e - .03, c.dim[0], .030, 5, .30, .9, .52, .0005) * band(e, .032, .190, .003)
        r = over(r, '#f1f4fa', st * .95)
        r = over(r, '#f1f4fa', band(e, .0225, .0255, .0005))
        k = smooth(.55, .9, np.abs(((c.x / .0062) % 1) - .5) * 2) * (e < .020)
        r = r * (1 - .55 * k)[:, None]
    return r


@painter
def hj_felt(c, n=0):
    """pressed wool, dark as the sky before snow"""
    r = np.tile(C('#2a3348'), (len(c.s), 1)) * (.88 + .24 * fbm(c.s * 60, c.t * 40, 3, 5))[:, None]
    return shade_ao(c, lerp(r, r * 1.65, (smooth(.5, .0, c.t) * .35)[:, None]), .45), .06


@painter
def hj_under(c):
    """inside of the brim: crimson with silver stripes that run out from the head"""
    r = np.tile(C(CRIM), (len(c.s), 1))
    a = (c.s * 20) % 1 - .5
    k = aa(np.abs(a + .10 * np.sin(c.t * 7)) - .17 * smooth(.15, 1., c.t), .02)
    r = over(r, '#5a1222', k * .8)
    return shade_ao(c, r, .4), .05


@painter
def hj_plate(c):
    """silver bracer: three ridges like claws, dark hide between them"""
    n = c.n[:, 1] * .5 + .5
    r = lerp(C('#64759a'), C('#f4f8ff'), smooth(.05, .9, n)[:, None])
    a = np.abs(c.s - .25) * c.dim[0]
    d = np.minimum(c.y, c.dim[1] - c.y)
    hide = np.tile(C(HIDE_D), (len(a), 1)) * (.84 + .3 * fbm(c.x * 80, c.y * 80, 3, 4))[:, None]
    L = c.dim[1]
    pl = np.zeros(len(a))
    for o, l in ((-.0185, .80), (0., 1.), (.0185, .80)):
        q = (c.s - .25) * c.dim[0] - o
        t = np.clip((c.y - .010) / (L * l * .86), 0, 1)
        pl = np.maximum(pl, aa(np.abs(q) - .0078 * np.clip(1 - t ** 2.4, 0, 1) ** .7, .0006) * (c.y > .010) * (t < 1))
    edge = smooth(.0078, .0072, d)
    m = np.maximum(pl, edge)
    r = lerp(hide, r, m[:, None])
    lace = np.abs(((c.y / .016) % 1) * .10 - np.abs(c.s - .75))
    r = over(r, '#e6ddd0', aa(lace - .005, .002) * (np.abs(c.s - .75) < .10) * (1 - edge))
    return shade_ao(c, r, .45), np.where(m > .5, 1., .2)


@painter
def hj_glove(c):
    r = np.tile(C(HIDE_D), (len(c.s), 1)) * (.84 + .34 * fbm(c.x * 90, c.y * 90, 3, 7))[:, None]
    d = np.minimum(c.y, c.dim[1] - c.y)
    return silver(shade_ao(c, r, .45), c, band(d, .0030, .0044, .0003), .2)


@painter
def hj_buckle(c):
    """a tiger's face as the painters of the market draw it"""
    u, v = (c.s - .5) * 2, (c.t - .5) * 2
    r = np.hypot(u, v)
    n = c.n[:, 1] * .5 + .5
    base = lerp(C('#75859f'), C('#f2f6ff'), smooth(.1, .9, n)[:, None])
    ex, dk = np.abs(u) - .31, aa(np.abs(r - .90) - .02, .02)
    dk = np.maximum(dk, aa(np.hypot(ex, v + .08) - .175, .03))
    for q in (-.50, -.38):                                                       # the king's mark on the brow
        dk = np.maximum(dk, aa(np.maximum(np.abs(v - q) - .028, np.abs(u) - .17 + .05 * (q < -.45)), .02))
    dk = np.maximum(dk, aa(np.maximum(np.abs(u) - .025, np.abs(v + .44) - .12), .02))
    dk = np.maximum(dk, aa(np.hypot(u / 1.5, v - .26) - .085, .02))
    dk = np.maximum(dk, aa(np.abs(v - .46 + .5 * np.abs(np.abs(u) - .15)) - .028, .02) * (np.abs(u) < .34))
    for q in (-.02, .18, .38):
        dk = np.maximum(dk, aa(np.abs(v - q - .35 * (np.abs(u) - .7)) - .032 * smooth(.50, .80, np.abs(u)), .02) * (np.abs(u) > .5) * (r < .86))
    out = lerp(base, C('#1f2940'), np.clip(dk, 0, 1)[:, None] * .92)
    out = over(out, '#ffb23e', aa(np.hypot(ex, v + .08) - .135, .03))
    return over(out, '#171c2b', aa(np.hypot(ex + .03, v + .06) - .060, .03)), 1.


@painter
def hj_claw(c):
    """an old claw, yellow at the root"""
    r = lerp(np.tile(C('#e9d7a8'), (len(c.s), 1)), C('#fffaf0'), smooth(.0, .5, c.t)[:, None])
    r = lerp(r, C('#8a7a66'), (smooth(.75, 1., c.t) * .6)[:, None])
    r = r * (.90 + .14 * vnoise(c.s * 16, c.t * 3, 3))[:, None]
    return shade_ao(c, r, .4), .2


@painter
def hj_horn(c):
    r = lerp(np.tile(C('#e3cfa8'), (len(c.s), 1)), C('#3a2a28'), smooth(.25, 1., c.t + .18 * (fbm(c.s * 9, c.t * 4, 3, 3) - .5))[:, None])
    r = over(r, '#fff4dc', smooth(.55, .95, c.n[:, 1]) * .35)
    return shade_ao(c, r, .4), .2


@painter
def hj_charge(c):
    """a wooden charge with a paper stripe"""
    y = c.t
    r = np.tile(C('#7c2733'), (len(y), 1)) * (.9 + .16 * vnoise(c.s * 30, c.t * 4, 3))[:, None]
    r = over(r, '#efe7d6', band(y, .44, .66, .01))
    r = over(r, '#7c2733', band(y, .52, .58, .01))
    return shade_ao(c, r, .5), .15


@painter
def hj_feather(c):
    """tail feather of a pheasant: bars of dark brown on amber, pale edges"""
    u, t = np.abs(c.s - .5) * 2, c.t
    r = lerp(C('#d99a4e'), C('#f0d9a6'), smooth(.35, .95, u)[:, None])
    q = np.abs(((t * 15 - u * .9) % 1) - .5) * 2
    r = over(r, '#3a2420', smooth(.60, .74, q) * smooth(1., .80, u))
    r = r * (.88 + .18 * smooth(.2, .8, np.abs(((t * 70 - u * 5) % 1) - .5) * 2))[:, None]
    return over(r, '#fff2d2', aa(u - .09, .04)), 0.


def scars(sk):
    """two old cuts across the left cheek bone"""
    n = sk.shape[0]
    y, x = np.mgrid[0:n, 0:n] / n
    out = sk
    for o, L in ((0., .050), (.026, .040)):
        cx, cy = .735 + o * .2, .640 + o
        c, s = np.cos(np.radians(-24)), np.sin(np.radians(-24))
        a, b = (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c
        k = smooth(1.15, .7, np.abs(b) / (.0034 * np.clip(1 - (a / L) ** 2, 0, 1) ** .5 + 1e-6)) * (np.abs(a) < L)
        out = lerp(out, out * np.array([.80, .52, .48]), (k * .85)[..., None])
        k2 = smooth(1.2, .6, np.abs(b + .0042) / .0018) * (np.abs(a) < L * .8)
        out = lerp(out, np.minimum(out * 1.08, 1), (k2 * .5)[..., None])
    return out


def make(out):
    ch = Char('hojin', 'Male', skin='#f2cdb2', seed=29,
              face=dict(skin='#f2cdb2', brow='#232837', lash='#1f2230', eye_h=.94, eye_w=1.06, eye_tilt=5.5, jaw=1.00, chin=.001, blush_k=.16, blush='#e08a78', lip='#c97c6e', lip_k=.3, fringe=.40, white_sh='#a3a7ba'))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.30)
    ch.skin_area(['Lhand', 'Rhand'])
    ch.skin_area(['skull'], lambda v: 1.66 - v[:, 1])
    ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .50)

    # ---------------- padded jacket, long sleeves
    def neck(v):
        x, y, z = v.T
        w = np.interp(y, [1.33, 1.38, 1.43, 1.50], [0, .026, .050, .064])
        front = np.where(y > 1.33, np.abs(x) - w, 1)
        col = np.hypot(x, z - .006) - np.interp(y, [1.44, 1.48], [.03, .076])
        op = np.where(z < -.005, np.minimum(front, np.where(y > 1.44, col, 1)), np.where(y > 1.45, col, 1))
        return np.minimum(y - 1.03, op)
    top = B.shell(TOP, under(neck, .135), off=.0080, it=6, paint='hj_inner')
    ch.add(tuck(top, 1.32), *TOP)
    tt = Bvh(top.v, top.f)
    left = [(0, 1.484, .058), (-.052, 1.480, .036), (-.073, 1.458, -.008), (-.062, 1.415, -.058), (-.034, 1.355, -.098), (.006, 1.285, -.118), (.045, 1.21, -.115)]
    right = [(-p[0], p[1], p[2]) for p in left[:-1]]
    c2 = surf_ribbon(right, tt, .030, .0018, 30, .003, 'hj_collar', share='col')
    c1 = surf_ribbon(left, tt, .030, .0046, 34, .003, 'hj_collar', share='col')
    c2.st[:, 0] = 1 - c2.st[:, 0]
    ch.add([c2, c1], 'torso')
    for S in 'LR':
        sl = B.sleeve(S, [.082, .11, .15, .20, .25, .30, .34, .38, .405, .425, .436], [.007, .012, .017, .021, .024, .027, .030, .031, .027, .018, .010], 20,
                      drop=np.array([0, .002, .004, .007, .010, .014, .018, .018, .012, .005, .0]), wr=.0042, wn=3.6, paint='hj_sleeve', share='slv')
        ch.add(sl, S + 'arm', smooth_w=2)

    # ---------------- fur vest, open in front
    def vest(v):
        x, y, z = v.T
        ax = np.abs(x)
        w = np.interp(y, [1.05, 1.15, 1.30, 1.42, 1.50], [.062, .056, .066, .086, .092])
        f = np.where(z < .0, ax - w, 1)
        col = np.hypot(x, z - .006) - np.interp(y, [1.42, 1.47], [.03, .088])
        arm = np.interp(y, [1.18, 1.26, 1.36, 1.46], [.30, .152, .146, .142]) - ax
        return np.minimum.reduce([y - 1.060, f, np.where(y > 1.42, col, 1), arm])
    vs = B.shell(['torso'], vest, off=.0190, it=7, fat=lambda v: .007 * smooth(1.25, 1.06, v[:, 1]), paint='hj_vest')
    ch.add(vs, 'torso')
    ch.add(lining(vs, .004, 'plain', col='#dfe5ef', size=(64, 64)))
    vt = Bvh(vs.v, vs.f)
    edge = []
    for sg in (-1, 1):
        e = np.array([(sg * .066, 1.062, -.13), (sg * .060, 1.15, -.13), (sg * .070, 1.29, -.115), (sg * .090, 1.40, -.062), (sg * .094, 1.450, .0), (sg * .060, 1.470, .050), (0, 1.476, .072)])
        edge.append(e if sg > 0 else e[::-1])
    P = spline(np.vstack([edge[1], edge[0][:-1][::-1]]) if False else np.vstack([edge[1][::-1], edge[0][::-1][1:]]), 74)
    Q, N, _, _ = vt.near(P)
    fur_kw = dict(paint='fur', col='#f7f9fd', deep='#a3aec8')
    ch.add(fur_ring(Q + N * .005, np.interp(np.linspace(0, 1, 74), [0, .25, .5, .75, 1], [.0165, .0185, .0235, .0185, .0165]), 9, 74, closed=False, bump=.24, seed=3, **fur_kw), 'torso')
    r = B.ring_y(1.066, 64, .0330, convex=1.)
    r = np.roll(r, -32, 0)
    r = r[(r[:, 2] > 0) | (np.abs(r[:, 0]) > .066)]
    ch.add(fur_ring(r, .0165, 9, 62, closed=False, bump=.24, seed=5, **fur_kw), 'torso')
    w0 = weld(vs, 1e-5)
    for lp in boundary_loops(w0.f):                       # thick rolls of fur round the arm holes
        q = w0.v[lp]
        if len(lp) > 12 and np.abs(q[:, 0]).min() > .10:
            A = spline(q[::max(1, len(q) // 22)], 40, True)
            for _ in range(3):
                A = .25 * np.roll(A[:-1], 1, 0) + .5 * A[:-1] + .25 * np.roll(A[:-1], -1, 0)
                A = np.vstack([A, A[:1]])
            c_ = A[:-1].mean(0)
            A = A + nz(A - c_) * .004 + np.array([np.sign(c_[0]) * .006, 0, 0])
            ch.add(fur_ring(A[:-1], .0185, 9, 40, closed=True, bump=.26, seed=7, **fur_kw), 'torso')
    # silver clasp: a loop and a claw toggle
    for y in (1.225,):
        f = vt.near(np.array([[-.060, y, -.14], [.060, y, -.14]]))[0] + [0, 0, -.024]
        ch.add(tube(spline([f[0], [-.03, y - .010, -.158], [.0, y - .014, -.162], [.03, y - .010, -.158], f[1]], 16), .0034, 6, paint='rope', turns=26, col='#dfe6f4', dark='#5c6b8c'), 'torso')
        ch.add(sphere([0, y - .014, -.164], .0105, 12, 8, 'metal', (1.5, 1, .8), **SILVER), 'torso')

    # ---------------- bandolier with charges, right shoulder to left hip
    vv = Bvh(np.vstack([vs.v, top.v]), np.vstack([vs.f, top.f + len(vs.v)]))
    bp = [(.104, 1.462, -.010), (.084, 1.395, -.088), (.030, 1.315, -.142), (-.040, 1.225, -.152), (-.108, 1.145, -.120), (-.158, 1.095, -.030), (-.135, 1.110, .070), (-.050, 1.215, .125), (.045, 1.350, .120), (.095, 1.440, .060)]
    P = spline(np.array(bp), 73, True)[:-1]
    Q, N, _, _ = vv.near(P)
    off = np.array([.013 if q[2] < -.03 else .010 for q in Q])
    for _ in range(6):                                     # the strap does not dive into the gap of the vest
        Q = .25 * np.roll(Q, 1, 0) + .5 * Q + .25 * np.roll(Q, -1, 0)
        N = nz(.25 * np.roll(N, 1, 0) + .5 * N + .25 * np.roll(N, -1, 0))
    Q = Q + N * off[:, None]
    ch.add(ribbon(np.vstack([Q, Q[:2]]), np.vstack([N, N[:2]]), .034, .0038, 'leather', cross=3, col='#54382c', line='#e0c49a'), 'torso')
    T = nz(np.roll(Q, -1, 0) - np.roll(Q, 1, 0))
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    for i, u in enumerate(np.linspace(.085, .315, 7)):
        q, n_, t_ = (np.array([np.interp(u, L, a[:, k]) for k in range(3)]) for a in (Q, N, T))
        n_ = nz(n_)
        b_ = nz(np.cross(t_, n_))
        b_ = b_ if b_[1] > 0 else -b_
        b_ = nz(b_ + [0, .55, 0])
        R = np.stack([nz(np.cross(b_, n_)), b_, np.cross(nz(np.cross(b_, n_)), b_)], 1)
        o = q + n_ * .0125
        ch.add(orient_out(lathe([(.0088, .026), (.0094, .020), (.0094, -.022), (.0060, -.030)], 10, 'hj_charge', share='chg').xform(R=R, t=o), o[None]), 'torso')
        ch.add(orient_out(lathe([(0, .037), (.0052, .036), (.0100, .030), (.0104, .022), (.0096, .021)], 10, 'metal', share='chc', **SILVER).xform(R=R, t=o), (o + b_ * .026)[None]), 'torso')
    # silver slide where the strap crosses the breast
    q = Q[6] + N[6] * .004
    ch.add(extrude_poly([(-.022, .012), (.022, .012), (.027, 0), (.022, -.012), (-.022, -.012), (-.027, 0)], .007, .18, paint='metal', share='sld', **SILVER).xform(R=np.stack([nz(np.cross(T[6], N[6])), T[6], N[6]], 1), t=q), 'torso')

    # ---------------- scarf: two heavy turns and two long ends in the wind
    for k, (dy, dz, rr) in enumerate(((0, 0, .0270), (.021, .006, .0230))):
        pts = np.array([(0, 1.478, .088), (-.066, 1.474, .062), (-.104, 1.455, -.004), (-.084, 1.428, -.074), (-.010, 1.402 + .012 * k, -.126), (.070, 1.424, -.090), (.104, 1.452, -.010), (.066, 1.474, .060)]) * ([1, 1, 1] if k == 0 else [.90, 1, .92]) + [0, dy, dz]
        P = spline(pts, 57, True)
        a = np.linspace(0, 2 * np.pi, 11, endpoint=False)
        T_ = nz(np.roll(P[:-1], -1, 0) - np.roll(P[:-1], 1, 0))
        O = nz(P[:-1] - [0, 1.44, -.005])
        O[:, 1] *= .3
        O = nz(O)
        U = nz(np.cross(T_, O))
        U = U * np.sign(U[:, 1:2] + 1e-6)
        fold = 1 + .13 * np.sin(np.arange(56) * .9 + k)[:, None] * np.cos(a * 2)[None] + .07 * np.sin(np.arange(56) * 1.7 + 2)[:, None] * np.sin(a * 3)[None]
        R = P[:-1, None] + (O[:, None] * np.cos(a)[None, :, None] * rr * .86 + U[:, None] * np.sin(a)[None, :, None] * rr * 1.16) * fold[..., None]
        m = loft(np.concatenate([R, R[:1]], 0), True, 'hj_scarf', loop=True)
        m.st[:, [0, 1]] = m.st[:, [1, 0]]
        ch.add(orient_out(m, P), 'torso')
    kn = np.array([-.082, 1.462, .070])
    ch.add(sphere(kn, .030, 12, 8, 'hj_scarf', (1.0, 1.1, .9), loop=True), 'torso')
    for i, (dx, L_, w_) in enumerate(((-.010, .62, .084), (.024, .48, .076))):
        path = [kn + [0, .004, .010], kn + [-.020 + dx, -.040, .050], kn + [-.060 + dx * 1.6, -.19, .100], kn + [-.100 + dx * 2.2, -L_ * .62, .128], kn + [-.128 + dx * 2.6, -L_, .150]]
        ch.add(hang(rig, f'scarf{i}', 'UpperChest', path, np.interp(np.linspace(0, 1, 20), [0, .15, .5, 1], [w_ * .45, w_ * .85, w_, w_ * 1.02]), 5, (0, .1, 1), 'hj_scarf', n=20, cross=5, bulge=.004, thick=.005, end=1.,
                    spring=dict(stiffness=.42, drag=.34, gravity=.50, collide='back')))

    # ---------------- sash, belt, tiger buckle
    sash = np.array([B.ring_y(y, 44, o, convex=1.) for y, o in ((1.128, .0250), (1.122, .0330), (1.098, .0360), (1.074, .0360), (1.052, .0340), (1.044, .0270))])
    ch.add(loft(sash, True, 'hj_trim', flip=True) if False else loft(sash, True, 'plain', flip=True, col='#1c2333'), 'torso')
    bl = np.array([B.ring_y(y, 48, o, convex=1.) for y, o in ((1.112, .0385), (1.108, .0420), (1.074, .0420), (1.070, .0385))])
    ch.add(loft(bl, True, 'leather', flip=True, col='#5d3d30', line='#e0c49a'), 'torso')
    bz = B.ring_y(1.09, 48, .046, convex=1.)[24, 2]
    ch.add(disc((0, 1.090, bz), (0, 0, -1), .037, 26, .011, 'hj_buckle', dome=.45), 'torso')
    for i in (18, 20, 28, 30):
        q = B.ring_y(1.091, 48, .0425, convex=1.)
        ch.add(disc(q[i], nz((q[i] - [0, 1.091, 0]) * [1, 0, 1]), .0085, 10, .004, 'metal', share='std', **SILVER), 'torso')

    # the claw his father left him: silver cap, crimson cord and tassel
    p = B.ring_y(1.070, 48, .047, convex=1.)[29]
    ids = rig.chain('claw', 'Hips', [p, p + [-.004, -.05, -.006], p + [-.006, -.12, -.008], p + [-.006, -.24, -.006]], stiffness=.55, drag=.4, gravity=.9, collide='legs')
    put = lambda m: put_chain(ch, ids, m, p, .24, 'Hips')
    put(tube([p + [0, .012, .004], p + [-.002, -.030, -.006]], .0030, 6, paint='rope', turns=8, col='#d8485a', dark='#7a1a2c'))
    c0 = p + [-.002, -.034, -.006]
    put(orient_out(lathe([(0, .010), (.010, .008), (.0165, -.004), (.0170, -.020), (.0150, -.024)], 12, 'metal', lines=3, **SILVER).xform(t=c0), c0[None]))
    cp = spline([c0 + [0, -.014, 0], c0 + [-.003, -.040, 0], c0 + [-.014, -.064, 0], c0 + [-.034, -.082, 0]], 12)
    put(tube(cp, np.interp(np.linspace(0, 1, 12), [0, .3, .7, 1], [.0145, .0130, .0080, .0008]), 9, up=(0, 0, 1), flat=.72, paint='hj_claw'))
    for s_, l_ in ((.008, .11), (.002, .09)):
        q = c0 + [s_, -.022, .008]
        ys = np.array([0, .010, .030, l_])
        a = np.linspace(0, 2 * np.pi, 9, endpoint=False)
        R = np.stack([np.stack([k * np.cos(a), np.full(9, -yy), k * np.sin(a)], 1) for k, yy in zip((.003, .0080, .0095, .0125), ys)]) + q
        put(orient_out(loft(R, True, 'tassel', col='#d8485a', deep='#7a1a2c'), np.array([q, q + [0, -l_, 0]])))

    # powder horn at the right hip, pouch behind it
    p = B.ring_y(1.060, 48, .050, convex=1.)[15]
    o = nz((p - [0, 1.06, 0]) * [1, 0, 1])
    ids = rig.chain('horn', 'Hips', [p, p + [0, -.06, 0] + o * .012, p + [0, -.13, 0] + o * .016, p + [0, -.22, 0] + o * .014], stiffness=.7, drag=.45, gravity=.9, collide='legs', radius=.03)
    put = lambda m: put_chain(ch, ids, m, p, .22, 'Hips')
    f_ = np.array([-o[2], 0, o[0]])
    f_ = f_ if f_[2] < 0 else -f_
    hp = spline([p + o * .020 - f_ * .052 + [0, -.060, 0], p + o * .024 - f_ * .020 + [0, -.108, 0], p + o * .024 + f_ * .030 + [0, -.118, 0], p + o * .020 + f_ * .074 + [0, -.088, 0], p + o * .016 + f_ * .096 + [0, -.050, 0]], 16)
    put(tube(hp, np.interp(np.linspace(0, 1, 16), [0, .2, .6, 1], [.0250, .0240, .0160, .0080]), 12, paint='hj_horn'))
    put(tube(hp[:3] + (hp[0] - hp[1]) * .1, .0272, 12, paint='metal', **SILVER))
    put(tube(hp[-3:] + (hp[-1] - hp[-2]) * .2, .0098, 10, paint='metal', **SILVER))
    put(sphere(hp[-1] + nz(hp[-1] - hp[-2]) * .012, .0085, 9, 6, 'metal', **SILVER))
    for a_, b_ in ((hp[1], p + [0, .01, 0]), (hp[-3], p + [0, .01, 0])):
        put(tube(spline([a_ + [0, .018, 0], lerp(a_, b_, .5) + o * .004, b_], 8), .0030, 5, paint='rope', turns=14, col='#d8485a', dark='#7a1a2c'))
    p = B.ring_y(1.040, 48, .046, convex=1.)[6]
    o = nz((p - [0, 1.04, 0]) * [1, 0, 1])
    R = np.stack([nz(np.cross([0, 1, 0], o)), [0, 1, 0], o], 1)
    for m in (extrude_poly([(-.050, .040), (.050, .040), (.058, -.010), (.046, -.056), (0, -.066), (-.046, -.056), (-.058, -.010)], .046, .22, paint='leather', col='#6a4636', line='#e0c49a'),
              extrude_poly([(-.054, .046), (.054, .046), (.056, .012), (0, -.022), (-.056, .012)], .054, .14, paint='fur', col='#f3f5fb', deep='#a3aec8'), sphere((0, -.012, .030), .0085, 9, 6, 'metal', **SILVER)):
        ch.add(m.xform(R=R, t=p + o * .016), bone='Hips')

    # ---------------- coat tails
    ys = [1.08, 1.04, .98, .91, .83, .74, .65, .56, .47]
    fl = np.array([0, .004, .014, .030, .048, .066, .084, .102, .118])
    front = lambda q: .70 + .16 * q
    back = lambda q: .98 - .16 * (1 - q) ** 1.4 + .03 * np.sin(np.pi * q)
    panel(ch, 'panFR', 'Hips', 1.08, .440, .270, ys, fl, .030, 9, 2, 4, 'hj_panel', cut=front, lin=CRIM_D, convex=1., legs=.20, seed=1)
    panel(ch, 'panFL', 'Hips', 1.08, .560, .730, ys, fl, .030, 9, 2, 4, 'hj_panel', cut=front, lin=CRIM_D, convex=1., legs=.20, seed=2)
    panel(ch, 'panBR', 'Hips', 1.08, .245, .012, ys, fl * 1.2, .0285, 11, 2, 4, 'hj_panel', cut=back, lin=CRIM_D, convex=1., legs=.12, seed=3)
    panel(ch, 'panBL', 'Hips', 1.08, .755, .988, ys, fl * 1.2, .0285, 11, 2, 4, 'hj_panel', cut=back, lin=CRIM_D, convex=1., legs=.12, seed=4)

    # ---------------- trousers, laced leggings with fur, boots
    ch.add(B.shell(['torso'], lambda v: 1.10 - v[:, 1], off=.013, it=5, paint='plain', col='#2b3347'), 'torso')
    for S, sd in (('L', 0), ('R', 2)):
        ch.add(baggy(ch, S, [.93, .90, .86, .81, .76, .71, .66, .61, .565, .535, .515, .500], [.008, .014, .020, .025, .029, .033, .036, .038, .038, .034, .026, .012], 22, .005, 6, sd, 'hj_trouser', share='trs'), S + 'leg', smooth_w=2)
        ch.add(B.leg_tube(S, [.490, .480, .44, .39, .33, .27, .21, .165, .140], [.012, .0160, .0140, .0115, .0110, .0115, .0125, .0125, .010], 20, 'hj_legging', share='leg'), S + 'leg')
        ch.add(fur_ring(B.ring_leg(.492, 26, .020, S + 'leg'), .0205, 9, 34, bump=.26, seed=9, share='lgf', **fur_kw), S + 'leg')
        ch.add(fur_ring(B.ring_leg(.128, 22, .014, S + 'leg'), .0150, 8, 28, bump=.24, seed=11, share='lga', **fur_kw), S + 'leg', S + 'foot')
    sh = ch.base.body['Shoes_CLOTH']
    m = M(sh['v'], sh['f'], sh['uv'], sh['W'], 'hj_boot', unwrap=True)
    m.v = m.v + vnormals(m.v, m.f) * .0035
    ch.add(m)

    # ---------------- arms: silver bracers with a fur cuff, fingerless gloves
    for S in 'LR':
        ch.add(B.sleeve(S, [.424, .428, .45, .49, .53, .565, .585, .590], [.006, .0180, .0160, .0130, .0115, .0115, .0130, .006], 18, paint='hj_plate', share='brc'), S + 'arm')
        ch.add(fur_ring(B.ring_x(.424, 22, .020, S + 'arm'), .0170, 8, 28, bump=.26, seed=13, share='cff', **fur_kw), S + 'arm')
        ch.add(B.sleeve(S, [.585, .590, .604, .622, .636, .640], [.002, .0050, .0046, .0046, .0050, .002], 16, paint='hj_glove', share='glv'), S + 'arm', S + 'hand')

    # ---------------- hair: black with snow at the tips, tied low
    h = ch.hair
    line = [(-180, -40), (-150, -38), (-125, -26), (-100, 4), (-80, 14), (-55, 34), (-25, 48), (0, 50), (25, 48), (55, 34), (80, 14), (100, 4), (125, -26), (150, -38)]
    h.cap(line, .006)
    tie = H.at(180, -30, .030)[0]
    for ph, th in [(-70, 26), (-88, 10), (-105, -4), (-122, -22), (-140, -32), (-160, -37), (180, -38), (160, -37), (140, -32), (122, -22), (105, -4), (88, 10), (70, 26)]:
        p = H.flow((ph * .9, max(th + 30, 10)), (180 if ph > 0 else -180, -22), 8, (.010, .018), .008)
        h.lock(np.vstack([p, tie[None]]), .024, .34, 'tied', 10, t_range=(.05, .42))
    for ph in (-52, -28, -8, 12, 34, 56, 76, -76):
        p = H.flow((ph, 66), (178 if ph > 0 else -178, -6), 10, (.010, .018), .010)
        h.lock(np.vstack([p, tie[None]]), .029, .34, 'tied', 12, t_range=(.05, .42))
    tl = [tie, tie + [0, -.016, .040], tie + [.004, -.10, .088], tie + [-.006, -.24, .104], tie + [.004, -.40, .100]]
    pc = rig.chain('pony', 'Head', spline(tl, 5), stiffness=.6, drag=.4, gravity=.6, collide='back')
    rng = np.random.RandomState(4)
    for i in range(8):
        a = i * 2.39996
        r = np.sqrt((i + .5) / 8)
        o_ = np.array([np.cos(a), 0, np.sin(a) * .7]) * r
        q = np.array([np.array(t) + o_ * kk for t, kk in zip(tl, [0, .016, .028, .028, .012])])
        q[-1, 1] += rng.uniform(0, .09)
        h.lock(q, rng.uniform(.016, .022), .5, 'tail', 14, chain=pc, up=nz(o_ + [0, .1, .35]), nblend=.25)
    ch.add(tube([tie + [0, .008, .010], tie + [0, -.018, .036]], .0140, 10, paint='metal', lines=3, **SILVER), bone='Head')
    for sg in (-1, 1):                                     # loose strands beside the face
        for ph, tp, y, w in ((74, 80, 1.560, .018), (62, 70, 1.585, .016), (88, 95, 1.570, .018)):
            p = H.flow((sg * ph * .8, 62), (sg * ph, 24), 5, (.014, .017), .008)
            q = H.at_y(sg * tp, y - .010 * (sg > 0), .012)
            md = H.at_y(sg * (ph + tp) / 2, (p[-1][1] + y) / 2, .020)
            h.lock(np.vstack([p, md[None], q[None]]), w, .36, 'bang', 11, nblend=.5)
    h.fringe([(14, 70, 4, 42, -2, 1.604, .021), (16, 70, -14, 42, -22, 1.612, .021), (14, 70, -34, 40, -42, 1.600, .021), (18, 70, 24, 41, 30, 1.606, .020), (20, 68, 42, 38, 52, 1.592, .021), (12, 68, -50, 36, -60, 1.590, .019)], lift=.019, tuck=.012)
    h.fringe([(14, 72, 12, 46, 14, 1.626, .012), (14, 72, -24, 45, -30, 1.624, .012), (16, 72, 32, 45, 42, 1.622, .012)], lift=.024, tuck=.016)

    # ---------------- the hunter's felt hat, pushed back a little
    g0, tilt, r0, brim = np.array([0, 1.727, .013]), -10., .112, .213
    nA = 52
    a = np.linspace(0, 2 * np.pi, nA, endpoint=False)
    R_ = rot([1, 0, 0], tilt) @ rot([0, 0, 1], 3.5)
    rg = lambda r, y: np.stack([np.sin(a) * r, np.full(nA, y) if np.isscalar(y) else y, np.cos(a) * r * 1.04], 1) @ R_.T + g0
    ch.add(orient_out(loft(np.array([rg(r0 * k, .100 * q) for k, q in ((0, 1.), (.40, .985), (.70, .90), (.90, .66), (1., .30), (1.02, 0))]), True, 'hj_felt'), g0[None]), bone='Head')
    up = lambda k: .030 * max(k, 0) ** 2 * np.abs(np.sin(a)) ** 1.5 - .012 * max(k, 0) ** 1.5 * np.maximum(-np.cos(a), 0) ** 2 - .010 * k
    rs = np.linspace(r0 * .98, brim, 7)
    m = loft(np.array([rg(r, .004 + up((r - r0) / (brim - r0))) for r in rs]), True, 'hj_felt')
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    if fn[:, 1].sum() < 0:
        m.f = m.f[:, ::-1]
    ch.add(m, bone='Head')
    ch.add(lining(m, .0035, 'hj_under', size=(256, 64)), bone='Head')
    e = rg(brim, .004 + up(1.))
    ch.add(tube(np.vstack([e, e[:1]]), .0036, 6, paint='metal', cap=False, **SILVER), bone='Head')
    b = rg(r0 * 1.03, .016)
    ch.add(tube(np.vstack([b, b[:1]]), .0095, 8, paint='plain', col=CRIM, cap=False, flat=1.2), bone='Head')
    b = rg(r0 * 1.045, .027)
    ch.add(tube(np.vstack([b, b[:1]]), .0036, 6, paint='metal', cap=False, **SILVER), bone='Head')
    u_ = R_[:, 1]
    f = rg(r0 * 1.04, .046)[nA // 2]                         # claw badge in front
    n_ = nz(f - g0 - u_ * .030)
    Rf = np.stack([nz(np.cross([0, 1, 0], n_)), np.cross(n_, nz(np.cross([0, 1, 0], n_))), n_], 1)
    ch.add(disc(f + n_ * .002, n_, .0210, 18, .006, 'metal', dome=.35, **SILVER), bone='Head')
    for k in (-1, 0, 1):
        q = np.array([(k * .0085 + .004, .0135 - .003 * abs(k), .0105), (k * .0085, .002, .0135), (k * .0085 - .005, -.0125 + .003 * abs(k), .0095)]) @ Rf.T + f
        ch.add(tube(spline(q, 6), np.array([.0006, .0018, .0026, .0026, .0018, .0006]), 5, paint='plain', col=CRIM), bone='Head')
    # top ornament with a red plume of horsehair
    tp = g0 + u_ * .100
    ch.add(orient_out(lathe([(0, .034), (.0075, .032), (.0100, .024), (.0060, .016), (.0140, .008), (.0200, -.002)], 14, 'metal', lines=4, **SILVER).xform(R=R_, t=tp), tp[None]), bone='Head')
    q = tp + u_ * .034
    ids = rig.chain('tuft', 'Head', [q, q + [.018, .012, .030], q + [.050, -.012, .078], q + [.074, -.085, .116], q + [.080, -.170, .126]], stiffness=.55, drag=.35, gravity=.6)
    for i in range(6):
        d = np.array([np.cos(i * 1.05), 0, np.sin(i * 1.05)]) * .012
        pth = spline([q, q + d * .6 + [.018, .014, .030], q + d * 1.2 + [.050, -.010, .078], q + d * 1.5 + [.074, -.085, .116], q + d + [.080, -.160 - .012 * (i % 3), .126]], 11)
        m = tube(pth, np.interp(np.linspace(0, 1, 11), [0, .25, .7, 1], [.0050, .0105, .0115, .0012]), 7, paint='tassel', col='#d83c4c', deep='#8a1e30')
        m.W = chain_w(rig, ids, m.st[:, 1], 'Head')
        m.loose = True
        ch.add(m)
    # a pheasant's tail feather at the left
    q = rg(r0 * 1.06, .020)[int(nA * .70)]
    d = nz(np.array([-.50, .78, .55]))
    P = spline([q, q + d * .09 + [0, .004, 0], q + d * .18 + [-.012, -.004, .020], q + d * .26 + [-.036, -.036, .050]], 12)
    ch.add(ribbon(P, nz(np.cross(tangents(P), np.cross(d, [0, 0, 1.]))), np.interp(np.linspace(0, 1, 12), [0, .15, .6, 1], [.006, .022, .026, .002]), .0016, 'hj_feather', cross=3, bulge=.003), bone='Head')

    # amber beads from the brim
    for sg, L_ in ((-1, .30), (1, .0)):
        if not L_:
            continue
        s0 = rg(.150, .002)[int(nA * .76)]
        pts = [s0, s0 + [.004, -.09, -.006], s0 + [.008, -.19, -.008], s0 + [.008, -.285, -.004]]
        ids = rig.chain('beads', 'Head', pts, stiffness=.5, drag=.35, gravity=.9)
        Q_ = spline(pts, 17)
        for i, p in enumerate(Q_):
            big = i % 5 == 4
            put_chain(ch, ids, sphere(p, .0088 if big else .0054, 9, 6, 'ember_gem' if big else 'plain', share='bda' if big else 'bdb', **({} if big else dict(col='#2a1d1a'))), s0, .29, 'Head')
        q = Q_[-1]
        put_chain(ch, ids, orient_out(lathe([(0, .002), (.0045, 0), (.0070, -.008), (.0085, -.030), (.0100, -.060)], 9, 'tassel', col='#d8485a', deep='#7a1a2c').xform(t=q + [0, -.006, 0]), np.array([q, q - [0, .05, 0]])), s0, .29, 'Head')
    for p in h.parts:                                        # the felt presses the hair down
        q = (p.v - g0) @ R_
        r = np.hypot(q[:, 0], q[:, 2] / 1.04)
        q[:, 1] = np.minimum(q[:, 1], np.interp(r, [0, r0 * .7, r0, brim], [.030, .002, -.004, -.020]))
        p.v = q @ R_.T + g0

    ir = iris(256, '#7a3a0c', '#e8951e', '#ffe48a', '#231410', '#3a1e10', '#fff3b0', style='slit', seed=9)
    ch.finish(out, ir, dict(root='#181b27', mid='#272c3b', tip='#e3e9f5', shine='#8f9cbb', dark=np.array([.55, .56, .66]), mid_at=.66, tip_at=1.0), skin_fn=scars, gloss='#aebfe4')


if __name__ == '__main__':
    import sys
    make(sys.argv[1])
