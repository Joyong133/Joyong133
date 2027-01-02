"""소별왕 — the young king who shot down the second sun and has carried it ever since. White silk scorched at every hem,
a night of stars inside it, a crown of thin gold branches, hands cracked like cooling embers."""
import numpy as np
from build import Char, skin
from mesh import *
from garment import *
from paint import painter, C, cloth, over, band, shade_ao, strokes, gild, pat_fret, pat_star, pat_cloud, pat_flame, vnoise, fbm, ridge, aa
from face import iris
from characters.common import *
from characters.mujin import wide_sleeve
from embroidery import Sheet, star, constellation, DIPPER, CROWN, RABBIT, _sub, _gold, _loc

SILK, NIGHT, NIGHT_D, GOLD_, EMBER = '#f5f2f0', '#1b2654', '#0f1634', '#f3cf7a', '#ff8a34'


def burnt(c, r, d, wide, x, y, seed=3, glow=1.):
    """cloth that has lain against the sun: d = metres from the burnt edge. Brown, then charcoal, then a seam of ember"""
    n = fbm(x * 26, y * 26, 4, seed) * .62 + vnoise(x * 9, y * 9, seed + 4) * .38
    k = np.clip(1 - d / wide + (n - .5) * .95, 0, 1.4)
    r = lerp(r, r * C('#d9b79a'), smooth(.10, .42, k)[:, None])
    r = lerp(r, C('#7d5646'), (smooth(.38, .62, k) * .92)[:, None])
    r = lerp(r, C('#231a1e'), smooth(.58, .74, k)[:, None])
    cr = ridge(x * 30, y * 30, 3, seed + 9)
    e = np.maximum(smooth(.060, .012, np.abs(k - .76)), smooth(.86, .96, cr) * smooth(.74, .90, k)) * glow
    r = over(r, '#e2431c', smooth(.10, .5, e))
    r = over(r, EMBER, smooth(.45, .85, e))
    r = over(r, '#ffe3a0', smooth(.86, 1., e) * .8)
    return r, e


def crow(sh, x, y, R):
    """the three-legged crow that lives in the sun, on a ground of night"""
    ii = sh.near(x, y, R * 1.3)
    if not len(ii):
        return
    p, q = _loc(sh, ii, x, y, 0)
    d, e = np.hypot(p, q), .0005
    a = np.arctan2(q, p)
    _sub(sh, ii, NIGHT, aa(d - R, e))
    ray = np.abs(((a / (2 * np.pi) * 24) % 1) - .5) * 2
    _gold(sh, ii, aa(np.abs(d - R * (.865 + .050 * ray ** 1.6)) - .0008, e) * (d < R))
    _sub(sh, ii, '#d8492c', aa(d - R * .74, e))
    _sub(sh, ii, '#f08a3a', aa(np.hypot(p + R * .10, q - R * .12) - R * .56, e) * .75)
    _gold(sh, ii, np.maximum(aa(np.abs(d - R * .96) - .0016, e), aa(np.abs(d - R * .76) - .0010, e)))
    s = R * .74
    u, v = p / s, q / s
    k = np.zeros(len(ii))
    lines = np.zeros(len(ii))

    def blob(cx, cy, rx, ry, an=0.):
        ca, sa = np.cos(np.radians(an)), np.sin(np.radians(an))
        a_, b_ = (u - cx) * ca + (v - cy) * sa, -(u - cx) * sa + (v - cy) * ca
        return (np.hypot(a_ / rx, b_ / ry) - 1) * min(rx, ry)
    w = e / s * 1.4
    for sg in (-1, 1):                                            # raised wings, five feathers each
        for j, (an, L) in enumerate(((62, .66), (44, .74), (26, .72), (8, .62), (-10, .48))):
            t = np.radians(an)
            cx, cy = sg * (.10 + np.cos(t) * L * .50), .02 + np.sin(t) * L * .50
            f = blob(cx, cy, L * .54, .105 if j else .090, sg * an if sg > 0 else 180 - an)
            k = np.maximum(k, aa(f, w))
            lines = np.maximum(lines, aa(np.abs(f + .018) - .006, w))
    for sg in (-1, 1):
        k = np.maximum(k, aa(blob(sg * .22, .13, .27, .13, 34 if sg > 0 else 146), w))
    k = np.maximum(k, aa(blob(.0, -.06, .165, .31), w))
    k = np.maximum(k, aa(blob(-.04, .27, .105, .105), w))
    k = np.maximum(k, aa(np.maximum(np.abs(v - .285 - (u + .14) * .10) - .030 * np.clip((u + .30) / .18, 0, 1), np.maximum(-.30 - u, u + .08)), w))
    for sx, tx in ((-.10, -.17), (0, 0), (.10, .17)):              # three legs
        t = np.clip((-.34 - v) / .28, 0, 1)
        k = np.maximum(k, aa(np.maximum(np.abs(u - lerp(sx, tx, t)) - .022, np.abs(v + .46) - .17), w))
        k = np.maximum(k, aa(np.maximum(np.abs(v + .62 + .35 * np.abs(u - tx)) - .020, np.abs(u - tx) - .085), w))
    for an in (-104, -90, -76):                                     # tail
        t = np.radians(an)
        k = np.maximum(k, aa(blob(np.cos(t) * .34, np.sin(t) * .34 + .02, .17, .050, an), w))
    _sub(sh, ii, '#171226', k)
    _gold(sh, ii, np.maximum(lines * k, aa(np.hypot(u + .075, v - .295) - .020, w)))


@painter
def sb_robe(c):
    x, y, z = c.p.T
    r = cloth(c, SILK, folds=0, ao=.52, seed=2, cool=(.78, .80, .97))
    r = over(r, '#dfe3f4', pat_star(x + .5, y, .040, .0085, 8, .5) * .55)
    sh = Sheet(np.where(z < .0, x, -x), y)
    crow(sh, 0., 1.268, .086)
    k = np.ones(len(x))
    r = sh.on(r, 1.)
    return gild(r, c, sh.g * k)


@painter
def sb_collar(c):
    r = cloth(c, NIGHT, folds=0, ao=.42, cool=(.8, .8, 1.))
    d = np.minimum(c.y, c.dim[1] - c.y) if c.dim[0] > c.dim[1] else np.minimum(c.x, c.dim[0] - c.x)
    return gild(r, c, band(d, .0018, .0034, .0003) + band(d, .0052, .0060, .0003))


@painter
def sb_under(c):
    r = cloth(c, '#c8434e', folds=0, ao=.42)
    d = np.minimum(c.x, c.dim[0] - c.x)
    return gild(r, c, band(d, .0020, .0032, .0003))


@painter
def sb_sleeve(c):
    r = cloth(c, SILK, folds=0, ao=.55, seed=5, cool=(.78, .80, .97))
    r = strokes(c, r, 12, 3, (.2, .8, .25, .85), (40, 95), (.08, .18), (.004, .010), .22)
    y = c.dim[1] - c.y                                             # metres from the mouth of the sleeve
    r = over(r, '#dfe3f4', pat_star(c.x, c.y, .040, .0085, 8, .5) * .55)
    sh = Sheet(c.x, y)
    W = c.dim[0]
    for q, s_, f in ((.20, DIPPER, 1), (.70, CROWN, 1)):
        constellation(sh, W * q - .055, .215, .115, s_[0], s_[1], .0072, f)
    g = np.maximum(sh.g, band(y, .168, .1700, .0004) + band(y, .1735, .1745, .0003))
    r, t = gild(sh.on(r), c, g * smooth(.11, .16, y + (fbm(c.x * 26, y * 26, 3, 8) - .5) * .06))
    r, e = burnt(c, r, y, .150, c.x, y, 3)
    return r, np.maximum(t * (e < .05), .75 * smooth(.25, .5, e))


@painter
def sb_skirt(c):
    y = c.dim[1] - c.y
    W = c.dim[0]
    r = cloth(c, SILK, folds=0, ao=.5, seed=7, cool=(.78, .80, .97))
    r = strokes(c, r, 34, 5, (0, 1, .0, .85), (84, 96), (.16, .40), (.005, .014), .22)
    r = over(r, '#dfe3f4', pat_star(c.x, c.y, .040, .0085, 8, .5) * .50)
    sh = Sheet(c.x, y)
    for i, q in enumerate((.06, .22, .36, .64, .78, .94)):
        constellation(sh, W * q - .085, .385 + .03 * (i % 2), .185, *((DIPPER, CROWN, RABBIT)[i % 3]), .0098, 1)
    g = np.maximum(sh.g, band(y, .295, .2975, .0005) + band(y, .3020, .3032, .0004) + pat_cloud(c.x, y - .262, .070, lw=.0012) * band(y, .235, .290))
    r, t = gild(sh.on(r), c, g * smooth(.17, .25, y + (fbm(c.x * 20, y * 20, 3, 8) - .5) * .12))
    r, e = burnt(c, r, y, .285, c.x, y, 6)
    return r, np.maximum(t * (e < .05), .75 * smooth(.25, .5, e))


@painter
def sb_night(c, ao=.35):
    """the lining: a whole night"""
    u, v = (c.x, c.y) if c.dim[0] != 1. else (c.p[:, 0] + c.p[:, 2], c.p[:, 1])
    r = lerp(C(NIGHT_D), C('#31438c'), smooth(.35, .72, fbm(u * 5, v * 5, 4, 3))[:, None])
    r = lerp(r, C('#7a5aa8'), (smooth(.58, .80, fbm(u * 7 + 3, v * 7, 4, 8)) * .55)[:, None])
    s = np.maximum(pat_star(u, v, .060, .0052, 4, .37, .28), pat_star(u + .021, v + .033, .047, .0026, 4, .61, .3))
    r = over(r, '#fff1c8', s)
    return shade_ao(c, r, ao), .75 * (s > .5)


@painter
def sb_panel(c):
    y = c.dim[1] - c.y
    r, _ = sb_night(c)
    e = np.minimum(np.minimum(c.x, c.dim[0] - c.x), y)
    r = over(r, '#131a3a', smooth(.0190, .0185, e))
    sh = Sheet(c.x, y)
    W = c.dim[0]
    crow(sh, W / 2, .185, min(W * .36, .060))
    constellation(sh, W / 2 - .055, .330, .115, CROWN[0], CROWN[1], .0085)
    constellation(sh, W / 2 - .050, .420, .105, DIPPER[0], DIPPER[1], .0085)
    r = sh.on(r)
    g = np.maximum(sh.g, band(e, .0188, .0206, .0004) + band(e, .0040, .0052, .0003) + (pat_flame(c.x, y - .020, .034, .050, 3)[0] - pat_flame(c.x, y - .0176, .034, .050, 3)[0]) * (y > .020) * (y < .085))
    r, t = gild(r, c, g)
    r, k = burnt(c, r, y, .055, c.x, y, 12)
    return r, np.maximum(t * (k < .05), .75 * smooth(.25, .5, k))


@painter
def sb_ribbon(c):
    """the heavenly stole: night that thins out into embers"""
    t = c.t
    r = lerp(C('#3c56b0'), C(NIGHT), smooth(.0, .45, t)[:, None]) * np.ones((len(t), 1))
    s = pat_star(c.x, c.y, .046, .0050, 4, .37, .28)
    r = over(r, '#fff1c8', s * (t < .8))
    d = np.minimum(c.x, c.dim[0] - c.x) if c.dim[0] < c.dim[1] else np.minimum(c.y, c.dim[1] - c.y)
    L = max(c.dim)
    r, g = gild(shade_ao(c, r, .3), c, band(d, .0026, .0044, .0004))
    r, k = burnt(c, r, (1 - t) * L, .17, c.x, c.y, 15)
    return r, np.maximum(g * (k < .05), .75 * smooth(.25, .5, k))


@painter
def sb_belt(c):
    r = np.tile(C('#171d3c'), (len(c.s), 1))
    y = c.y - c.dim[1] / 2
    w = c.dim[0] / 18
    u = ((c.x / w) % 1 - .5) * w
    i = np.floor(c.x / w)
    R = np.maximum(np.abs(u) - w * .36, np.abs(y) - .0115)
    n = c.n[:, 1] * .5 + .5
    j = np.where((i % 2)[:, None] < .5, lerp(C('#4f9f86'), C('#cdf3e0'), smooth(.1, .9, n)[:, None]), lerp(C('#b98a3a'), C('#ffe6a4'), smooth(.1, .9, n)[:, None]))
    r = lerp(r, j, aa(R, .0006)[:, None])
    g = aa(np.abs(R + .0004) - .0012, .0005)
    d = c.dim[1] / 2 - np.abs(y)
    r, t = gild(shade_ao(c, r, .45), c, np.maximum(g, band(d, .0008, .0024, .0004)))
    return r, np.maximum(t, .08 * (aa(R, .0006) > .5))


@painter
def sb_hand(c, tex=None, tone='#fdefe8'):
    """skin that turns to cooling ember towards the finger tips"""
    r, m = skin(c, tex=tex, tone=tone)
    x, y, z = c.p.T
    ax = np.abs(x)
    n = fbm(x * 60, y * 60 + z * 47, 4, 5)
    k = smooth(.53, .70, ax + (n - .5) * .09)
    r = lerp(r, r * C('#e9a58c'), smooth(.02, .30, k)[:, None])
    r = lerp(r, C('#3c2628'), (smooth(.25, .75, k) * .95)[:, None])
    r = lerp(r, C('#1d1519'), (smooth(.70, 1., k) * .8)[:, None])
    cr = np.maximum(ridge(ax * 46 + z * 20, y * 70 + z * 62, 3, 11), ridge(ax * 90 + 7, z * 110 + y * 60, 2, 4) * .97)
    e = smooth(.885, .975, cr) * smooth(.12, .5, k)
    r = over(r, '#d93a18', smooth(.0, .35, e))
    r = over(r, EMBER, smooth(.35, .75, e))
    r = over(r, '#ffe09a', smooth(.75, 1., e) * .9)
    return r, np.where(e > .30, .75, np.where(k > .5, .08, m))


@painter
def sb_boot(c, sole=.030):
    y, z = c.p[:, 1], c.p[:, 2]
    r = np.tile(C('#20284e'), (len(y), 1)) * (.88 + .22 * fbm(z * 90, y * 90 + c.p[:, 0] * 60, 3, 3))[:, None]
    r = lerp(r, np.tile(C('#f4efe6'), (len(y), 1)), smooth(sole + .001, sole - .001, y)[:, None])
    g = np.clip(band(z - .10 * (y - .05), -.1025, -.0985, .0004) * (y > sole) + band(y, sole, sole + .0026, .0004), 0, 1)
    return gild(shade_ao(c, r, .5), c, g, .2)


def brow_mark(sk):
    """a small sun on the forehead, and eyes that have wept for a long time"""
    n = sk.shape[0]
    y, x = np.mgrid[0:n, 0:n] / n
    out = sk
    for cx in (.35, .65):
        d = np.hypot((x - cx) / .105, (y - .578) / .030)
        out = lerp(out, out * np.array([.98, .74, .70]), (smooth(1.25, .2, d) * .42)[..., None])
    u, v = x - .5, y - .418
    d, a = np.hypot(u, v), np.arctan2(v, u)
    ray = np.abs(((a / (2 * np.pi) * 8) % 1) - .5) * 2
    k = np.maximum(smooth(.0105, .0090, d), smooth(.0016, .0, d - (.0155 + .0085 * (1 - ray) ** 1.5)) * smooth(.0120, .0132, d))
    return lerp(out, np.array([.86, .30, .16]), (k * .92)[..., None])


def make(out):
    ch = Char('sobyeol', 'Male', long=True, skin='#fdefe8', seed=77,
              face=dict(skin='#fdefe8', brow='#8d86a4', lash='#3b303c', eye_h=.98, eye_w=1.05, eye_tilt=1.5, jaw=.945, blush_k=.07, blush='#e79a90', lip='#d68f88', lip_k=.3, fringe=.34, white_sh='#b7adbd'))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.32)
    for p in (['Lhand', 'Rhand'],):
        m = ch.skin_area(p)
        m.paint, m.kw = 'sb_hand', dict(tex=ch.skin_tex, tone='#fdefe8')
    ch.skin_area(['skull'], lambda v: 1.66 - v[:, 1])
    m = ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .44)
    m.paint, m.kw = 'sb_hand', dict(tex=ch.skin_tex, tone='#fdefe8')

    # ---------------- white robe with a round collar
    def neck(v):
        x, y, z = v.T
        r = np.hypot(x, z - .006)
        lim = np.interp(np.arctan2(-z, np.abs(x)), [-1.57, 0, .8, 1.57], [.066, .068, .074, .080])
        return np.minimum(y - 1.05, np.where(y > 1.40, r - np.interp(y, [1.40, 1.425, 1.46, 1.48], [.0, .060, .068, .074]) * lim / .070, 1))
    top = B.shell(TOP, under(neck, .135), off=.0095, it=7, paint='sb_robe')
    ch.add(tuck(top, 1.32), *TOP)
    tt = Bvh(top.v, top.f)
    ring = [(0, 1.488, .062), (-.046, 1.481, .044), (-.071, 1.467, .004), (-.060, 1.448, -.043), (-.033, 1.434, -.074), (0, 1.428, -.085), (.033, 1.434, -.074), (.060, 1.448, -.043), (.071, 1.467, .004), (.046, 1.481, .044)]
    ch.add(surf_ribbon(ring, tt, .030, .0032, 50, .0036, 'sb_collar', closed=True), 'torso')
    inner = np.array(ring) * [.83, 1, .84] + [0, .014, .003]
    ch.add(ribbon(spline(inner, 45, True), nz(spline(inner, 45, True) - [0, 1.43, 0.006]) * [1, .25, 1], .020, .0026, 'sb_under', cross=3), 'torso')
    # gold clasp at the right shoulder and a cord that closes the collar
    f = tt.near(np.array([[-.083, 1.435, -.050]]))[0][0]
    ch.add(disc(f + np.array([-.002, .004, -.006]), nz(np.array([-.55, .35, -1.])), .0125, 16, .007, 'metal', dome=.5), 'torso')
    xs = np.array([.082, .10, .13, .17, .21, .25, .29, .33, .37, .41, .45, .49, .53, .565, .572])
    off = [.009, .012, .016, .020, .024, .027, .031, .034, .037, .038, .038, .038, .038, .038, .030]
    dr = np.array([0, 0, .003, .012, .030, .058, .094, .136, .180, .220, .252, .276, .290, .296, .292])
    for S in 'LR':
        sl = wide_sleeve(ch, S, xs, off, dr, 'sb_sleeve', 'slv')
        ch.add(lining(clip(sl, lambda v: np.abs(v[:, 0]) - .36), .004, 'sb_night', size=(256, 256)))
        ch.add(B.sleeve(S, [.44, .445, .48, .52, .548, .554], [.003, .0075, .0065, .0055, .0060, .003], 16, paint='sb_guard', share='grd'), S + 'arm')

    # ---------------- long skirt: white without, night within
    ys = [1.13, 1.10, 1.05, .98, .90, .80, .69, .58, .47, .36, .26, .17, .105, .080]
    fl = np.array([0, .004, .014, .030, .047, .068, .091, .115, .140, .165, .188, .206, .216, .218])
    sk = skirt(B.ring_y(1.13, 76, .013, convex=1.), ys, fl, paint='sb_skirt', wave=.040, front=lambda s: 1 - .060 * np.exp(-((s - .5) / .12) ** 2) + .030 * np.exp(-((np.minimum(s, 1 - s)) / .16) ** 2))
    ring_chains(rig, 'robe', 'Hips', sk, 8, 4, legs=.62, calf=.55, span=.30, top=.10, stiffness=.9, drag=.5, gravity=.55, collide='legs')
    ch.add(sk)
    ch.add(lining(sk, .003, 'sb_night', size=(1024, 256)))
    pn = overskirt(sk, .445, .555, off=.007, paint='sb_panel', y1=.300)
    ch.add(pn)
    ch.add(lining(pn, .002, 'plain', col=NIGHT_D, size=(48, 48)))

    # ---------------- jade belt, loose as at court
    R = []
    for y, o in ((1.128, .0250), (1.126, .0300), (1.096, .0310), (1.094, .0255)):
        q = B.ring_y(y, 48, o, convex=1.)
        q[:, 1] += np.interp(q[:, 2], [-.15, .15], [-.010, .010])
        R.append(q)
    ch.add(loft(np.array(R), True, 'sb_belt', flip=True), 'torso')
    for i, (k, L) in enumerate(((17, .30), (31, .34))):
        p = B.ring_y(1.098, 48, .036, convex=1.)[k]
        pendant(ch, f'pend{i}', 'Hips', p, L, col='#e0533a', deep='#5a1c22', gem='ember_gem' if i else 'jade_gem', cord='#f3cf7a', knots=2, r=1.15, collide='legs')

    # ---------------- heavenly stole: lies over both shoulders and streams behind
    for i, sg in enumerate((-1, 1)):
        p0 = np.array([sg * .112, 1.452, .020])
        path = [p0 + [0, .004, -.012], p0 + [sg * .010, -.030, .060], p0 + [sg * .060, -.20, .135], p0 + [sg * .130, -.50, .190], p0 + [sg * .190, -.86, .235], p0 + [sg * .230, -1.16, .270]]
        ch.add(hang(rig, f'stole{i}', 'UpperChest', path, np.interp(np.linspace(0, 1, 26), [0, .12, .5, 1], [.060, .078, .096, .104]), 6, (sg * .35, .1, 1), 'sb_ribbon', n=26, cross=5, bulge=.006, thick=.003,
                    spring=dict(stiffness=.34, drag=.34, gravity=.34, collide='back'), share='stl'))
        q = [(sg * .010, 1.470, .072), (sg * .070, 1.476, .052), (sg * .112, 1.462, .018), (sg * .116, 1.420, -.050), (sg * .100, 1.370, -.092)]
        ch.add(surf_ribbon(q, tt, .046, .0052, 20, .0035, 'sb_collar', share='ste'), 'torso')
        e = tt.near(np.array([q[-1]]))[0][0]
        ch.add(disc(e + [0, -.004, -.0105], nz(np.array([sg * .35, .1, -1.])), .0165, 18, .007, 'metal', dome=.5), 'torso')
        ch.add(sphere(e + [0, -.004, -.0165], .0085, 10, 7, 'ember_gem'), 'torso')

    # ---------------- white trousers below the hem, boots
    for S, sd in (('L', 0), ('R', 2)):
        ch.add(baggy(ch, S, [.93, .86, .78, .70, .62, .54, .46, .38, .30, .24, .20, .175, .160, .150], [.004, .008, .012, .016, .018, .020, .022, .024, .025, .024, .018, .010, .013, .006], 18, .004, 5, sd, 'plain', col='#e9e4ee', share='trs'), S + 'leg', smooth_w=2)
        ch.add(B.leg_tube(S, [.185, .16, .12, .085], [.0065, .0060, .0055, .0055], 16, 'plain', share='sock', col='#20284e'), S + 'leg', S + 'foot')
    sh = ch.base.body['Shoes_CLOTH']
    m = M(sh['v'], sh['f'], sh['uv'], sh['W'], 'sb_boot', unwrap=True)
    m.v = m.v + vnormals(m.v, m.f) * .0025
    ch.add(m)

    # ---------------- hair: long and silver, singed gold at the ends
    h = ch.hair
    line = [(-180, -44), (-150, -43), (-125, -36), (-100, -6), (-80, 10), (-55, 33), (-25, 47), (0, 49), (25, 47), (55, 33), (80, 10), (100, -6), (125, -36), (150, -43)]
    h.cap(line, .006)
    chains, keys = {}, [-150, -112, -82, 82, 112, 150, 180]
    for ph in keys:
        a0 = H.at(ph, -26 if abs(ph) > 100 else -4, .014)[0]
        d = nz(np.array([a0[0], 0, a0[2] - H.c[2]]))
        pts = [a0]
        for y, o in ((1.44, .016), (1.27, .046), (1.08, .064), (.90, .070)):
            if abs(ph) < 100:
                pts.append(np.array([a0[0] * np.interp(y, [.90, 1.08, 1.27, 1.44], [1.26, 1.14, .96, .80]), y, a0[2] + np.interp(y, [.90, 1.08, 1.27, 1.44], [.150, .140, .112, .052])]))
            else:
                pts.append(np.array([a0[0] * 1.12, y, a0[2]]) + d * o + [0, 0, .022])
        chains[ph] = (rig.chain(f'hb{ph + 180}', 'Head', pts, stiffness=.7, drag=.42, gravity=.5, collide='back'), np.array(pts))
    rng = np.random.RandomState(8)
    for layer, (lift, n, wd, len_) in enumerate(((.010, 14, .032, 1.0), (.019, 13, .030, .90), (.027, 10, .027, .78))):
        for i in range(n):
            ph = lerp(-178, 178, (i + .5 * (layer % 2) + .25) / n)
            if abs(ph) < 74:
                ph = np.sign(ph) * (74 + (74 - abs(ph)) * .5)
            ids, cp = chains[min(keys, key=lambda k: abs((k - ph + 180) % 360 - 180))]
            p = H.flow((ph * .55 if abs(ph) < 120 else ph, 78), (ph, -18 if abs(ph) > 100 else 2), 6, (.010 + lift * .4, lift), .006)
            of = p[-1] - cp[0]
            q = cp[1:] + of * [1, 0, 1] * (1 + .25 * np.linspace(0, 1, 4)[:, None])
            q[1:, 0] += np.sin(np.arange(3) * 1.9 + i * 1.3) * np.array([.012, .022, .032])
            q[1:, 2] += np.cos(np.arange(3) * 2.1 + i * 2.3) * np.array([.006, .012, .018])
            q[-1, 1] += (1 - len_) * .62 + rng.uniform(-.05, .05)
            h.lock(np.vstack([p, q]), wd * rng.uniform(.85, 1.1) * (.80 if abs(ph) < 100 else 1.), .34, 'tail', 18, chain=ids, t0=.34, nblend=.6, up=None)
    tie = H.at(180, 48, .040)[0]                                   # the upper half is gathered under the crown
    for ph, th in ((-64, 34), (-86, 20), (-110, 12), (-140, 8), (180, 8), (140, 8), (110, 12), (86, 20), (64, 34)):
        p = H.flow((ph, th), (176 if ph > 0 else -176, 40), 8, (.016, .030), .010)
        h.lock(np.vstack([p, tie[None]]), .027, .34, 'tied', 11, t_range=(.05, .42))
    for ph in (-46, -24, -4, 16, 38):
        p = H.flow((ph, 66), (178 if ph > 0 else -178, 62), 9, (.014, .032), .010)
        h.lock(np.vstack([p, tie[None]]), .028, .34, 'tied', 11, t_range=(.05, .42))
    tl = [tie, tie + [0, .010, .030], tie + [0, -.07, .074], tie + [0, -.24, .088], tie + [0, -.46, .092]]
    pc = rig.chain('pony', 'Head', spline(tl, 5), stiffness=.6, drag=.4, gravity=.6, collide='back')
    for i in range(7):
        a = i * 2.39996
        o_ = np.array([np.cos(a), 0, np.sin(a) * .7]) * np.sqrt((i + .5) / 7)
        q = np.array([np.array(t) + o_ * kk for t, kk in zip(tl, [0, .016, .028, .030, .014])])
        q[-1, 1] += rng.uniform(0, .10)
        h.lock(q, rng.uniform(.017, .023), .5, 'tail', 14, chain=pc, up=nz(o_ + [0, .1, .35]), nblend=.25)
    for sg in (-1, 1):                                            # long strands before the ears
        p = H.flow((sg * 44, 70), (sg * 66, 20), 5, (.012, .016), .006)
        e = p[-1]
        q = [e + [-sg * .004, -.06, -.006], e + [-sg * .012, -.16, -.012], e + [sg * .002, -.27, -.022]]
        ids = rig.chain('sideL' if sg > 0 else 'sideR', 'Head', [e] + q, stiffness=.8, drag=.4, gravity=.45)
        h.lock(np.vstack([p, q]), .018, .42, 'long', 16, chain=ids, t0=.36, nblend=.5)
        p = H.flow((sg * 52, 68), (sg * 78, 22), 5, (.014, .018), .006)
        e = p[-1]
        h.lock(np.vstack([p, [e + [0, -.05, -.004], e + [-sg * .004, -.13, -.012], e + [-sg * .012, -.19, -.018]]]), .014, .42, 'long', 14, chain=ids, t0=.42, nblend=.5)
    h.fringe([(4, 72, -8, 42, -12, 1.608, .022), (8, 73, 12, 43, 18, 1.600, .022), (12, 72, 30, 41, 40, 1.592, .021), (0, 72, -28, 41, -36, 1.598, .022), (14, 70, 46, 37, 56, 1.578, .019), (-2, 70, -46, 37, -56, 1.582, .019)], lift=.018, tuck=.011)
    h.fringe([(6, 75, 2, 46, 5, 1.630, .012), (8, 75, 22, 46, 30, 1.624, .012), (2, 75, -20, 45, -26, 1.628, .012)], lift=.024, tuck=.015)

    # ---------------- the crown: a thin band and branches of gold with trembling leaves
    cl = [(-180, 30), (-120, 34), (-80, 42), (-40, 50), (0, 53), (40, 50), (80, 42), (120, 34)]
    head_band(ch, cl, .0150, .0345, 64, 'sb_crown', thick=.0035)
    Lc = np.vstack([np.array(cl, float), [180, 30]])

    def flame(ph, hgt, lean=0., wd=1.):
        """a plate of gold cut like a tongue of fire, with an ember in its heart"""
        o = H.at(ph, np.interp(ph, Lc[:, 0], Lc[:, 1]), .0375)[0]
        n_ = nz((o - H.c) * [1, 0, 1])
        u_ = nz(np.array([0, 1, 0]) + n_ * .10)
        s_ = np.cross(u_, n_)
        A = [spline(np.array(k_), 7)[:-1] for k_ in ([(.0060, -.002), (.0175, .011), (.0208, .030), (.0196, .048), (.0270, .072)], [(.0270, .072), (.0170, .064), (.0122, .052)], [(.0122, .052), (.0166, .070), (.0126, .090), (0., .116)])]
        q = np.vstack(A)[:, :2] * [wd, 1]
        q = np.vstack([q, [(0., .116)], (q * [-1, 1])[::-1]]) * hgt / .100
        q[:, 0] += lean * (np.clip(q[:, 1], 0, 1) / hgt) ** 2 * hgt
        R = np.stack([s_, u_, n_], 1)
        k = hgt / .100
        ch.add(extrude_poly(q, .0030, .10, paint='sb_flame', share='flm').xform(R=R, t=o), bone='Head')
        q2 = (q - np.array([lean * .09 * hgt, .040 * k])) * [.62, .66] + np.array([lean * .09 * hgt, .037 * k])
        ch.add(extrude_poly(q2, .0026, .10, paint='plain', col='#b92f2a', mask=.10, folds=0, share='enm').xform(R=R, t=o + n_ * .0011), bone='Head')
        ch.add(sphere(o + u_ * .030 * k + n_ * .0026, .0058 * k + .0008, 10, 7, 'ember_gem', (.85, 1.3, .6), share='fge'), bone='Head')
        for sg in (-1, 1):                                       # little leaves that hang from the side tongues and shine
            t = o + u_ * .060 * k + s_ * (sg * .0245 * k * wd + lean * .36 * hgt) + n_ * .003
            ch.add(tube([t + u_ * .003, t - u_ * .005], .0007, 4, paint='metal', cap=False), bone='Head')
            ch.add(disc(t - u_ * .0095, n_, .0048, 9, .0014, 'metal', dome=.2, share='lef'), bone='Head')
    flame(0, .096)
    for sg in (-1, 1):
        flame(sg * 31, .074, sg * -.10, .92)
        flame(sg * 60, .056, sg * -.16, .90)
    f = H.at(0, 53, .039)[0]
    ch.add(disc(f, nz(f - H.c), .0125, 18, .006, 'metal', dome=.4), bone='Head')
    ch.add(sphere(f + nz(f - H.c) * .006, .0078, 12, 8, 'ember_gem', (1, 1, .8)), bone='Head')
    k0 = tie + np.array([0, .006, .004])                          # ring and pin that hold the gathered hair
    ch.add(tube([tie + [0, -.004, -.004], tie + [0, .012, .030]], .0165, 12, paint='metal', lines=3), bone='Head')
    ch.add(tube([k0 + [-.075, .004, .012], k0 + [.075, .004, .012]], np.array([.0026, .0034]), 7, paint='metal'), bone='Head')
    ch.add(sphere(k0 + [-.080, .004, .012], .0075, 10, 7, 'ember_gem'), bone='Head')
    ch.add(sphere(k0 + [.080, .004, .012], .0060, 10, 7, 'jade_gem'), bone='Head')
    for sg in (-1, 1):                                           # long chains of leaves beside the face
        s0 = H.at(sg * 84, 40, .040)[0]
        pts = [s0, s0 + [sg * .010, -.07, -.004], s0 + [sg * .012, -.15, -.008], s0 + [sg * .010, -.235, -.010]]
        ids = rig.chain('cleafL' if sg > 0 else 'cleafR', 'Head', pts, stiffness=.5, drag=.35, gravity=.9)
        Q = spline(pts, 15)
        put_chain(ch, ids, tube(Q, .0012, 4, paint='metal', cap=False), s0, .235, 'Head')
        for i in range(1, 15):
            if i % 2:
                put_chain(ch, ids, disc(Q[i] + [sg * .002, 0, -.002], nz(np.array([sg * .55, 0, -1.])), .0062, 9, .0014, 'metal', dome=.2, share='lef'), s0, .235, 'Head')
            else:
                put_chain(ch, ids, sphere(Q[i], .0034, 7, 5, 'metal', share='bdc'), s0, .235, 'Head')
        put_chain(ch, ids, sphere(Q[-1] + [0, -.012, 0], .0080, 9, 7, 'jade_gem', (.8, 1.9, .8), share='cma'), s0, .25, 'Head')

    ir = iris(256, '#8c2a10', '#f0861e', '#ffe59a', '#2a110c', '#3b1a12', '#fff4c0', style='round', star=.0, seed=21)
    ch.finish(out, ir, dict(root='#d9d6e6', mid='#f1eff8', tip='#f2a24e', shine='#ffffff', dark=np.array([.66, .66, .80]), mid_at=.42, tip_at=1.16), skin_fn=brow_mark, gloss='#dfe6ff')


@painter
def sb_guard(c):
    r = np.tile(C('#20284e'), (len(c.s), 1)) * (.9 + .2 * fbm(c.x * 80, c.y * 80, 3, 11))[:, None]
    d = np.minimum(c.y, c.dim[1] - c.y)
    return gild(shade_ao(c, r, .45), c, band(d, .0030, .0054, .0003) + pat_star(c.x, c.y, .026, .0062, 4, .5, .3) * (d > .009))


@painter
def sb_flame(c):
    """cut and chased: a second tongue runs inside the first"""
    n = c.n[:, 1] * .5 + .5
    r = lerp(C('#b0762e'), C('#ffe4a6'), smooth(.0, .8, n)[:, None])
    x, y = c.s - .5, c.t
    q = vnoise(c.p[:, 0] * 340, c.p[:, 1] * 340, 4)
    return shade_ao(c, r * (.92 + .14 * q)[:, None], .3), 1.


@painter
def sb_crown(c):
    n = c.n[:, 1] * .5 + .5
    r = lerp(C('#a8702c'), C('#ffe2a0'), smooth(.05, .85, n)[:, None])
    d = np.minimum(c.y, c.dim[1] - c.y) if c.dim[0] > c.dim[1] else np.minimum(c.x, c.dim[0] - c.x)
    u = (c.x if c.dim[0] > c.dim[1] else c.y) % .012 - .006
    w = min(c.dim) / 2
    r = over(r, '#8a5620', band(d, .0022, .0030, .0003))
    r = over(r, '#8a5620', aa(np.abs(np.hypot(u, d - w)) - .0022, .0004) * .9)
    return shade_ao(c, r, .35), 1.


if __name__ == '__main__':
    import sys
    make(sys.argv[1])
