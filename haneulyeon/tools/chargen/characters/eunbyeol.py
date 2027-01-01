"""은별 — 금(쇠)의 기운, 달방망이. 달에서 내려온 토끼. 별을 수놓은 남색 당의와 색동 소매."""
import numpy as np
from build import Char
from mesh import *
from garment import *
from paint import painter, C, cloth, over, band, gold, shade_ao, edge_lines, strokes, gild, pat_star, pat_flower, pat_cloud, pat_dots, vnoise, fbm, ridge, aa, tile
from face import iris
from characters.common import *
from embroidery import Sheet, constellation, star, DIPPER, CROWN, RABBIT

NAVY, NAVY_D, PINK, PINK_D, MILK, SUN = '#2c2f63', '#1b1c42', '#f28ba6', '#b9476e', '#fff8f0', '#f7cf62'
SAEK = ['#f28ba6', '#fff4e6', '#f8c65a', '#6cc3b4', '#fff4e6', '#7b8fe0', '#c58be0', '#fff4e6']


def stars(c, x, y, seed=0, dens=.55):
    """scattered golden stars of several sizes with faint constellation lines"""
    u, v, i, j = tile(x, y, .026, .026, .5)
    h = vnoise(i * 7.3 + 5, j * 9.1 + 2, seed + 11)
    h2 = vnoise(i * 3.1 + 9, j * 5.7 + 4, seed + 5)
    ox, oy = (h - .5) * .010, (h2 - .5) * .010
    r = .0030 + .0060 * smooth(.45, .95, h2)
    a, d = np.arctan2(u - ox, v - oy), np.hypot(u - ox, v - oy)
    k = np.abs(((a / (2 * np.pi) * np.where(h > .5, 4, 5)) % 1) - .5) * 2
    return aa(d - r * lerp(.32, 1, k ** 1.7), .0004) * (h > 1 - dens)


def moon(x, y, r):
    """crescent with a small star, centred at 0"""
    d1, d2 = np.hypot(x, y), np.hypot(x - r * .42, y + r * .10)
    c = aa(d1 - r, .0006) * (1 - aa(d2 - r * .80, .0006))
    ring = aa(np.abs(d1 - r * 1.18) - .0010, .0005)
    a, d = np.arctan2(x - r * .40, y), np.hypot(x - r * .40, y)
    k = np.abs(((a / (2 * np.pi) * 5) % 1) - .5) * 2
    s = aa(d - r * .30 * lerp(.42, 1, k ** 1.6), .0005)
    dots = aa(np.hypot((((np.arctan2(y, x) / (2 * np.pi)) * 36) % 1 - .5) * r * .20, d1 - r * 1.34) - .0011, .0004)
    return np.clip(c + ring + s + dots, 0, 1)


@painter
def eb_top(c):
    x, y, z = c.p.T
    r = cloth(c, NAVY, folds=0, ao=.5, seed=2)
    r = lerp(r, r * C('#a79af0') * 1.35, (smooth(1.20, .96, y) * .55)[:, None])
    q = ridge(x * 8 + z * 6, y * 6, 3, 8)
    r = r * (1 - .16 * smooth(.82, .97, q))[:, None]
    g = stars(c, x + np.sign(z) * .2, y) * (1 - smooth(.055, .045, np.hypot(x, y - 1.17)) * (z > 0))
    g = np.maximum(g, moon(x, 1.17 - y, .036) * (z > 0))
    sh = Sheet(-x, y)
    constellation(sh, .030, 1.195, .105, *RABBIT, r=.0085)
    k = smooth(-.10, -.45, c.n[:, 2])
    return gild(r, c, np.maximum(g * (1 - smooth(.095, .075, np.hypot(x + .062, y - 1.21)) * (z < 0)), sh.g * k))


@painter
def eb_peplum(c):
    r = cloth(c, NAVY, folds=0, ao=.5, seed=2)
    r = lerp(r, r * C('#a79af0') * 1.35, (smooth(.0, 1., c.t) * .5)[:, None])
    r = strokes(c, r, 16, 4, (0, 1, .0, .7), (80, 100), (.06, .12), (.003, .008), .24)
    d = c.dim[1] - c.y
    W = c.dim[0]
    sh = Sheet(c.x, d)
    for i, (P, f) in enumerate(((DIPPER, 1), (CROWN, 1), (RABBIT, 1), (DIPPER, -1), (CROWN, -1), (RABBIT, -1))):
        constellation(sh, W * (i + (.12 if f > 0 else .88)) / 6, .062 + .022 * (i % 2), W / 6 * .78, *P, r=.0085, flip=f)
    g = np.maximum(stars(c, c.x, c.y, 7, .20), sh.g)
    r = over(r, PINK, band(d, -.02, .013))
    g = np.where(d < .020, 0, g) + band(d, .0135, .0152, .0004) + band(d, .0020, .0032, .0003)
    g = g + pat_star(c.x, d - .0083 + .012, .024, .0050, 5, 0, .42) * (d < .0128)
    return gild(r, c, g)


@painter
def eb_belt(c):
    r = cloth(c, PINK, folds=0, ao=.45)
    d = np.minimum(c.y, c.dim[1] - c.y)
    return gild(r, c, band(d, .0018, .0032, .0004) + pat_star(c.x, c.y - c.dim[1] / 2 + .014, .028, .0085, 5, 0, .42) * (d > .005))


@painter
def eb_collar(c):
    r = cloth(c, MILK, folds=0, ao=.4)
    s, w = c.s * c.dim[0], c.dim[0]
    r = over(r, PINK, band(s, .0085, w - .0040))
    g = band(s, .0078, .0088, .0003) + band(s, w - .0044, w - .0032, .0003) + pat_star(c.y, s - (w + .0045) / 2 + .0110, .022, .0062, 5, 0, .42) * (np.abs(s - (w + .0045) / 2) < .0070)
    return gild(r, c, g)


@painter
def eb_sleeve(c):
    """saekdong stripes from the elbow down, navy with stars above"""
    t = c.t
    r = cloth(c, NAVY, folds=0, ao=.55, seed=5)
    y = c.dim[1] - c.y
    sh = Sheet(c.x, y)
    for q, P in ((.04, DIPPER), (.54, CROWN)):
        constellation(sh, c.dim[0] * q, .205, c.dim[0] * .34, *P, r=.0085)
    g = np.maximum(stars(c, c.x, c.y, 3, .25), sh.g)
    L = .150
    k = np.clip(((L - y) / (L - .026) * 8), 0, 7.999)
    j = k.astype(int)
    cols = np.array([C(q) for q in SAEK])
    st = cols[j]
    st = st * (1 - .16 * smooth(.92, 1., k - j))[:, None]
    st = shade_ao(c, st, .5)
    m = (y < L)
    r = np.where(m[:, None], st, r)
    r = strokes(c, r, 9, 3, (.2, .8, .35, .85), (60, 120), (.05, .10), (.003, .007), .18)
    r = over(r, MILK, smooth(.0265, .0255, y))
    g = np.where(m, 0, g) + band(y, L - .0004, L + .0020, .0004) + band(y, .0258, .0276, .0004) + pat_star(c.x, y - .0135 + .0125, .025, .0075, 5, 0, .42) * (y < .024) * (y > .003)
    return gild(r, c, g)


@painter
def eb_ribbon(c, col=PINK, deep=PINK_D):
    y = c.dim[1] - c.y
    r = cloth(c, col, grad=(deep, .3, 1.25), folds=0, ao=.4, seed=6)
    r = strokes(c, r, 7, 6, (.2, .8, .0, .8), (80, 100), (.05, .12), (.0015, .004), .26, wrap=False)
    d = np.minimum(np.minimum(c.x, c.dim[0] - c.x), y)
    u = c.x - c.dim[0] / 2
    g = band(d, .0012, .0024, .0003) + pat_star(u + .014, y - .002, .028, .0085, 5, 0, .42) * (y < .066) * (d > .004)
    return gild(r, c, g)


@painter
def eb_shorts(c):
    r = cloth(c, '#fff7f1', folds=0, ao=.6, seed=9, cool=(.80, .80, .98))
    r = strokes(c, r, 16, 2, (0, 1, .1, .95), (70, 110), (.05, .12), (.003, .008), .20)
    y = c.dim[1] - c.y
    r = over(r, '#e9d3ea', pat_dots(c.x, c.y, .026, .0026) * .8)
    r = over(r, PINK, band(y, .006, .020))
    return gild(r, c, band(y, .0204, .0220, .0004) + band(y, .0042, .0058, .0004))


@painter
def eb_tights(c):
    y = c.y
    j = np.floor(y / .034)
    r = np.where((j % 2 == 0)[:, None], C('#fbf3f4'), C('#6a6bb8'))
    r = shade_ao(c, r, .5)
    f = (y / .034) % 1
    r = r * (1 - .10 * smooth(.88, 1., f))[:, None]
    return r, 0.


@painter
def eb_boot(c):
    r = np.tile(C('#f6e4d6'), (len(c.s), 1)) * (.92 + .14 * vnoise(c.x * 120, c.y * 120))[:, None]
    f = np.abs(((c.s + .5) % 1) - .5)
    r = over(r, PINK, aa(np.abs(f - .0) - .055, .004))
    lace = np.abs(((c.y / .022) % 1) - .5) < .13
    r = over(r, '#ffffff', lace * aa(f - .046, .004))
    g = band(f, .052, .060, .003)
    return gild(shade_ao(c, r, .5), c, g, .1)


@painter
def eb_shoe(c, sole_y=.045):
    y = c.p[:, 1]
    r = np.tile(C('#f6e4d6'), (len(c.s), 1)) * (.92 + .14 * vnoise(c.p[:, 2] * 140, y * 140))[:, None]
    r = lerp(r, np.tile(C(PINK), (len(y), 1)), smooth(sole_y + .001, sole_y - .001, y)[:, None])
    r = over(r, PINK_D, smooth(.012, .010, y))
    toe = c.p[:, 2] + .072
    r = over(r, NAVY, smooth(.0, -.002, toe) * smooth(sole_y, sole_y + .002, y))
    st = pat_star(c.p[:, 0] - np.sign(c.p[:, 0]) * .046 + .010, y - .075 + .010, .020, .0075, 5, 0, .42) * (toe < 0)
    g = np.clip(band(toe, .0005, .0026, .0004) * (y > sole_y) + band(y, sole_y - .004, sole_y - .0022, .0004) + st, 0, 1)
    return gild(shade_ao(c, r, .5), c, g, .1)


@painter
def eb_ear(c):
    """white fur outside, soft pink inside (s .25-.75 = inner side)"""
    q = np.abs(c.s - .5)
    r = lerp(np.tile(C('#fbf7ff'), (len(c.s), 1)), C('#d9d4f0'), (smooth(.55, 1., c.t) * .5)[:, None])
    f = ridge(c.s * 30, c.t * 6, 3, 4)
    r = r * (1 - .10 * smooth(.75, .97, f))[:, None]
    inner = smooth(.200, .165, q + .10 * smooth(.75, 1., c.t) + .08 * smooth(.12, .0, c.t))
    r = over(r, '#f9aebd', inner)
    r = over(r, '#e77f9c', inner * smooth(.10, .0, q) * .45)
    return shade_ao(c, r, .35), 0.


@painter
def eb_pouch(c):
    r = cloth(c, SUN, grad=('#e2814e', .5, 1.2), folds=0, ao=.5)
    r = strokes(c, r, 10, 4, (0, 1, .0, .4), (75, 105), (.02, .05), (.002, .004), .35)
    u, v = ((c.s * 2) % 1 - .5) * c.dim[0] / 2, c.y - c.dim[1] * .56
    a, d = np.arctan2(u, -v), np.hypot(u, v)
    k = np.abs(((a / (2 * np.pi) * 5) % 1) - .5) * 2
    r = over(r, PINK_D, aa(d - .0185, .0005))
    g = aa(d - .0145 * lerp(.42, 1, k ** 1.6), .0005) + aa(np.abs(d - .0185) - .0008, .0004)
    return gild(r, c, g)


def star_plate(r, thick=.006, inner=.46):
    a = np.arange(10) / 10 * 2 * np.pi
    rr = np.where(np.arange(10) % 2 == 0, r, r * inner)
    P = np.stack([np.sin(a) * rr, np.cos(a) * rr], 1)
    z = thick / 2
    n = 10
    v = np.vstack([np.c_[P * .86, np.full(n, z * .5)], np.c_[P, np.zeros(n)], np.c_[P * .86, np.full(n, -z * .5)], [[0, 0, z * 1.4]], [[0, 0, -z * 1.4]]])
    f = []
    for i in range(n):
        k = (i + 1) % n
        f += [[n + i, i, k], [n + i, k, n + k], [2 * n + i, n + i, n + k], [2 * n + i, n + k, 2 * n + k], [3 * n, k, i], [3 * n + 1, 2 * n + i, 2 * n + k]]
    m = M(v, f, (v[:, :2] / r + 1) / 2, paint='metal')
    m = orient_out(m, np.zeros((1, 3)))
    return m


def make(out):
    ch = Char('eunbyeol', 'Female', skin='#ffece4', seed=31,
              face=dict(skin='#ffece4', brow='#9a8fb0', lash='#3a2c48', eye_h=1.17, eye_w=1.10, eye_tilt=-1.5, eye_up=-.001, jaw=.99, cheek=1.02, chin=.004, blush_k=.75, blush='#ff93a4', lip='#ee7d92', fringe=.42, white_sh='#b9a9cb'))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.27)
    ch.skin_area(['Lhand', 'Rhand'])
    ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .34)
    ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1])

    # ---------------- dangui jacket
    def neck(v):
        x, y, z = v.T
        w = np.interp(y, [1.275, 1.31, 1.35, 1.40], [0, .022, .050, .052])
        front = np.where(y > 1.275, np.abs(x) - w, 1)
        col = np.hypot(x, z - .012) - np.interp(y, [1.34, 1.37], [.02, .060])
        op = np.where(z < .0, np.minimum(front, np.where(y > 1.34, col, 1)), np.where(y > 1.35, col, 1))
        return np.minimum(y - 1.040, op)
    top = B.shell(TOP, under(neck, .120), off=.0085, it=7, fat=lambda v: .006 * smooth(1.18, 1.06, v[:, 1]), paint='eb_top')
    ch.add(tuck(top, 1.22), *TOP)
    # flared jacket skirt, long in front and back, high over the hips
    ys = [1.062, 1.045, 1.02, .99, .96, .93, .905, .89]
    pp = skirt(B.ring_y(1.062, 60, .0145, convex=1.), ys, [0, .004, .014, .028, .044, .060, .072, .078], paint='eb_peplum', wave=.014, clear=lambda y: B.ring_y(max(y, .91), 60, .024, convex=1.),
               front=lambda s: 1.02 - .44 * np.abs(np.sin(s * 2 * np.pi)) ** 2.4)
    ring_chains(rig, 'pep', 'Hips', pp, 6, 3, legs=.25, top=.15, stiffness=1.4, drag=.5, gravity=.4, collide='legs')
    ch.add(pp)
    ch.add(lining(pp, .003, 'plain', col=PINK, size=(64, 64)))
    pb = np.array([B.ring_y(y, 48, o, convex=1.) for y, o in ((1.082, .0125), (1.076, .0170), (1.060, .0180), (1.044, .0190), (1.038, .0150))])
    ch.add(loft(pb, True, 'eb_belt', flip=True), 'torso')
    tt = Bvh(top.v, top.f)
    left = [(0, 1.380, .062), (-.046, 1.372, .038), (-.058, 1.350, .000), (-.046, 1.316, -.040), (-.020, 1.275, -.080), (.018, 1.232, -.108), (.050, 1.190, -.112)]
    right = [(-p[0], p[1], p[2]) for p in left[:-1]]
    c2 = surf_ribbon(right, tt, .030, .0018, 30, .003, 'eb_collar', share='col')
    c1 = surf_ribbon(left, tt, .030, .0048, 36, .003, 'eb_collar', share='col')
    c2.st[:, 0] = 1 - c2.st[:, 0]
    ch.add([c2, c1], 'torso')
    for S in 'LR':
        sl = B.sleeve(S, [.070, .085, .11, .15, .19, .23, .26, .29, .32, .345, .365, .380, .392, .396], [.009, .013, .017, .019, .021, .025, .029, .034, .039, .042, .043, .040, .034, .026], 22,
                      drop=np.array([0, 0, .002, .006, .014, .026, .038, .050, .058, .062, .060, .054, .046, .040]), wr=.0028, wn=3.1, paint='eb_sleeve', share='slv')
        ch.add(sl, S + 'arm', smooth_w=2)
        ch.add(lining(clip(sl, lambda v: np.abs(v[:, 0]) - .30), .003, 'plain', col='#ffe3ea', size=(64, 64)))
        ch.add(fur_ring(B.ring_x(.392, 12, .036, S + 'arm') - np.array([[0, d, 0] for d in np.clip(-np.cos(np.linspace(0, 2 * np.pi, 12, endpoint=False)), 0, 1) ** 1.2 * .043]), .0115, 8, 32, seed=4, share='frc'), S + 'arm')
        ch.add(B.sleeve(S, [.488, .494, .505, .514, .519], [.003, .0065, .0065, .006, .003], 14, paint='plain', col=PINK, share='brc'), S + 'arm')

    # ---------------- goreum and pouch
    kp = np.array([.046, 1.182, -.118])
    for i, (dx, L, dz) in enumerate(((.008, .26, -.004), (-.018, .20, .0))):
        path = [kp + [0, .0, dz], kp + [dx, -.05, -.016 + dz], kp + [dx * 1.8, -L * .5, -.028 + dz], kp + [dx * 1.6, -L, -.030 + dz]]
        ch.add(hang(rig, f'goreum{i}', 'Chest', path, .036, 4, (0, 0, -1), 'eb_ribbon', spring=dict(stiffness=.55, drag=.45, gravity=.8), share='gor'))
    ch.add(bow(kp + [0, 0, -.007], (1, .1, .2), (.1, 0, -1), .062, .042, 'eb_ribbon', droop=.012, tilt=.15, share='bow1'), 'torso')
    s = star_plate(.017, .009)
    ch.add(s.xform(t=kp + [0, 0, -.024]), 'torso')

    # ---------------- back bow, tail, pouch
    bk = np.array([0, 1.085, .055])
    ch.add(bow(bk + [0, 0, .012], (1, 0, 0), (0, .1, 1), .150, .088, 'eb_ribbon', droop=.030, tilt=.22, share='bow2'), 'torso')
    ch.add(bow(bk + [0, -.004, .006], (1, 0, 0), (0, .1, 1), .120, .070, 'eb_ribbon', droop=.060, tilt=-.22, share='bow2'), 'torso')
    ch.add(sphere(bk + [0, 0, .024], .019, 12, 8, 'plain', (1, 1.1, .7), col=PINK_D), 'torso')
    s = star_plate(.022, .010)
    ch.add(s.xform(t=bk + [0, 0, .040]), 'torso')
    for sx in (-1, 1):
        path = [bk + [sx * .010, -.008, .022], bk + [sx * .036, -.08, .080], bk + [sx * .070, -.24, .135], bk + [sx * .100, -.42, .165]]
        ch.add(hang(rig, 'tail' + ('L' if sx < 0 else 'R'), 'Hips', path, np.interp(np.linspace(0, 1, 14), [0, .2, .9, 1], [.030, .052, .066, .060]), 4, (0, .3, 1), 'eb_ribbon', spring=dict(stiffness=.6, drag=.4, gravity=.7), share='gor'))
    # cotton tail
    tl = fur_ring([(0, .965, .118), (0, .975, .134), (0, .982, .152), (0, .987, .170), (0, .990, .186)], np.array([.010, .027, .034, .037, .034, .024, .002]), 10, 7, closed=False, bump=.10, seed=9)
    ch.add(tl, bone='Hips')
    q = np.array([-.172, 1.015, -.052])
    ids = rig.chain('pouch', 'Hips', [q + [0, .02, 0], q + [0, -.02, 0], q + [0, -.07, 0], q + [0, -.13, 0]], stiffness=.7, drag=.4, gravity=1., collide='legs')
    a = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    pr = [(.004, .010), (.018, .004), (.011, -.012), (.022, -.026), (.034, -.044), (.036, -.062), (.026, -.078), (.0, -.084)]
    Rg = np.array([np.stack([r * np.sin(a) * (1 + .10 * np.sin(a * 6) * (i < 4)), np.full(16, y), r * np.cos(a) * .72 * (1 + .10 * np.sin(a * 6) * (i < 4))], 1) for i, (r, y) in enumerate(pr)])
    pc = orient_out(loft(Rg, True, 'eb_pouch'), np.array([[0, y, 0] for y in np.linspace(-.08, 0, 10)]))
    pc.xform(R=rot([0, 1, 0], 66), t=q)
    put_chain(ch, ids, pc, q + [0, .02, 0], .15, 'Hips')
    P = [q + [np.cos(t) * .013 * np.cos(np.radians(66)), -.012, np.sin(t) * .010] for t in np.linspace(0, 2 * np.pi, 13)]
    put_chain(ch, ids, tube(np.array(P), .0030, 6, paint='plain', col=PINK_D, cap=False), q + [0, .02, 0], .15, 'Hips')
    pendant(ch, 'nori', 'Hips', (-.128, 1.020, -.128), L=.14, col='#7b8fe0', deep=NAVY, gem='jade_gem', r=.85, collide='legs')

    # ---------------- puffy shorts, tights, boots
    rg = [B.ring_y(y, 40, o, convex=.8) for y, o in ((1.04, .010), (1.0, .013), (.95, .015), (.905, .015))]
    rg += [rg[-1] * [1, 0, 1] + [0, y, 0] for y in (.87, .845)]
    ch.add(loft(np.array(rg), True, 'plain', flip=True, col='#fff7f1'), 'torso')
    for S, sd in (('L', 0), ('R', 2)):
        ch.add(baggy(ch, S, [.875, .85, .82, .79, .76, .73, .705, .685, .672, .664, .652, .648], [.016, .024, .032, .038, .042, .043, .040, .032, .019, .012, .014, .006], 22, .0045, 7, sd, 'eb_shorts', share='shs'), S + 'leg', smooth_w=2)
        ch.add(B.leg_tube(S, [.70, .66, .62, .58, .55, .52, .48, .43, .38, .33, .28, .22, .18], .0034, 18, 'eb_tights', share='tgt'), S + 'leg')
        ch.add(B.leg_tube(S, [.268, .262, .245, .22, .195, .170, .145], [.012, .016, .014, .012, .012, .012, .006], 20, 'eb_boot', share='boot'), S + 'leg')
        ring = B.ring_leg(.268, 14, .013, S + 'leg')
        ch.add(fur_ring(ring, .0150, 8, 30, seed=2, share='frb'), S + 'leg')
        for zz in (-1,):
            f = ring[7] + np.array([0, -.022, -.010])
            for i, (dx, dy) in enumerate(((-.014, -.012), (.014, -.018))):
                ch.add(sphere(f + [dx, dy - .010, -.006], .0095, 9, 6, 'fur', share='pom'), S + 'leg')
                ch.add(tube([f, f + [dx * .6, dy * .4, -.006], f + [dx, dy - .004, -.006]], .0018, 5, paint='plain', col=PINK), S + 'leg')
    sh = ch.base.body['Shoes_CLOTH']
    m = M(sh['v'], sh['f'], sh['uv'], sh['W'], 'eb_shoe', unwrap=True)
    m.v = m.v + vnormals(m.v, m.f) * .0025
    ch.add(clip(m, lambda v: .172 - v[:, 1]))

    # ---------------- hair: airy bob with long side locks
    h = ch.hair
    line = [(-180, -44), (-150, -43), (-125, -34), (-100, -2), (-80, 10), (-55, 32), (-25, 47), (0, 49), (25, 47), (55, 32), (80, 10), (100, -2), (125, -34), (150, -43)]
    h.cap(line, .007)
    cb = {}
    for ph in (-150, -105, 105, 150):
        a0 = H.at(ph, -12, .030)[0]
        d = nz(np.array([a0[0], 0, a0[2] - H.c[2]]))
        cb[ph] = rig.chain(f'bob{ph + 180}', 'Head', [a0, a0 + d * .012 + [0, -.06, 0], a0 + [0, -.13, 0]], stiffness=1.0, drag=.45, gravity=.3)
    rng = np.random.RandomState(12)
    for layer, (n, th1, lift, w, yb) in enumerate(((13, 2, .030, .032, 1.385), (12, 14, .036, .031, 1.405), (9, 34, .040, .029, 1.440))):
        for i in range(n):
            ph = lerp(-176, 176, (i + .5) / n)
            if abs(ph) < 78:
                continue
            p = H.flow((ph * .7 if abs(ph) < 130 else ph, 82), (ph, th1), 6, (.010, lift), .010)
            e = p[-1]
            d = nz(np.array([e[0], 0, e[2] - H.c[2]]))
            yb_ = yb + rng.uniform(-.012, .012)
            q = [e + d * .010 + [0, (yb_ - e[1]) * .45, 0], e + d * .006 + [0, (yb_ - e[1]) * .80, 0], e - d * .022 + [0, yb_ - e[1], 0]]
            kk = min(cb, key=lambda k: abs(k - ph))
            h.lock(np.vstack([p, q]), w * rng.uniform(.9, 1.1), .34, 'long', 13, chain=cb[kk], t0=.5, nblend=.55)
    # nape fill
    spikes(h, [(180, 10, 180, -52, .018, .024), (150, 8, 152, -50, .018, .024), (-150, 8, -152, -50, .018, .024), (125, 4, 128, -44, .018, .024), (-125, 4, -128, -44, .018, .024)])
    # little cowlick
    spikes(h, [(10, 80, 40, 62, .060, .012), (-6, 82, -46, 66, .046, .010)])
    # long side locks tied with beads
    for sg in (-1, 1):
        p = H.flow((sg * 46, 72), (sg * 66, 18), 6, (.013, .017), .006)
        e = p[-1]
        q = [e + [-sg * .006, -.055, -.006], e + [-sg * .010, -.130, -.010], e + [-sg * .002, -.215, -.022], e + [-sg * .010, -.300, -.020]]
        ids = rig.chain('sideL' if sg > 0 else 'sideR', 'Head', [e] + q[0:1] + q[1:], stiffness=.7, drag=.4, gravity=.5)
        h.lock(np.vstack([p, q]), .021, .42, 'long', 17, chain=ids, t0=.33, nblend=.55)
        h.lock(np.vstack([H.flow((sg * 42, 73), (sg * 58, 20), 6, (.011, .014), .006), np.array(q[:3]) + [sg * .010, .02, -.004]]), .014, .42, 'long', 15, chain=ids, t0=.40, clen=.7, nblend=.55)
        h.lock(np.vstack([H.flow((sg * 52, 72), (sg * 78, 14), 6, (.012, .018), .006), np.array(q[:3]) + [-sg * .010, .03, .012]]), .016, .42, 'long', 15, chain=ids, t0=.40, clen=.7, nblend=.55)
        t = np.array(q[1])
        for k_, (dy, col) in enumerate(((0, PINK_D), (-.013, '#f7cf62'), (-.026, PINK_D))):
            b = tube([t + [0, dy + .0062, 0], t + [0, dy - .0062, 0]], .0125, 9, paint='plain' if k_ != 1 else 'metal', flat=.8, **(dict(col=col) if k_ != 1 else {}))
            put_chain(ch, ids, b, e, .300, 'Head')
    h.fringe([(-3, 73, -14, 42, -19, 1.484, .023), (3, 73, 4, 43, 8, 1.478, .022), (8, 73, 24, 42, 30, 1.490, .023), (-12, 72, -33, 41, -40, 1.486, .022), (16, 72, 42, 40, 49, 1.480, .021), (-18, 70, -48, 37, -55, 1.470, .018)], lift=.020, tuck=.012)
    h.fringe([(0, 75, -5, 46, -6, 1.504, .013), (6, 75, 15, 46, 20, 1.506, .012), (-8, 75, -24, 45, -30, 1.505, .012), (12, 74, 33, 44, 39, 1.504, .011)], lift=.026, tuck=.017)

    # ---------------- rabbit ears
    for sg in (-1, 1):
        r0 = H.at(sg * 62, 58, .010)[0]
        path = [r0, r0 + [-sg * .022, .060, .010], r0 + [-sg * .062, .088, .018], r0 + [-sg * .104, .062, .018], r0 + [-sg * .128, -.010, .010], r0 + [-sg * .138, -.105, .000], r0 + [-sg * .140, -.200, -.006]]
        ids = rig.chain('earL' if sg > 0 else 'earR', 'Head', spline(path, 6), stiffness=1.5, drag=.35, gravity=.35)
        P = spline(path, 20)
        t = np.linspace(0, 1, 20)
        T = tangents(P)
        fw = np.array([0, 0, -1.])
        Bb = nz(np.cross(T, fw))
        N = nz(np.cross(Bb, T))
        w = interp(t, [(0, .016), (.10, .021), (.40, .030), (.68, .040), (.86, .034), (.96, .016), (1, .003)])
        a = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        # s = .5 is the inner face, turned toward the front
        cu = -np.cos(a)
        x_, y_ = np.sin(a), cu
        inner = np.clip(cu, 0, 1)
        R = P[:, None] + fw * 0 + Bb[:, None] * (x_[None] * w[:, None])[..., None] + N[:, None] * ((y_ * .30 - inner ** 2 * .22)[None] * w[:, None])[..., None]
        m = loft(R, True, 'eb_ear', share='ear')
        c_ = m.v[m.f].mean(1)
        fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
        from scipy.spatial import cKDTree
        _, i = cKDTree(P).query(c_)
        if ((c_ - P[i]) * fn).sum() < 0:
            m.f = m.f[:, ::-1]
        m.W = chain_w(rig, ids, np.repeat(t, 17), 'Head')
        ch.add(m)
        # ribbon at the ear root
        if sg > 0:
            b = r0 + [-sg * .020, .046, -.010]
            ch.add(bow(b, (.8, .5, 0), (-.2, .1, -1), .040, .030, 'eb_ribbon', droop=.006, tilt=.1, share='bow3'), bone='Head')
            s = star_plate(.015, .008)
            ch.add(s.xform(t=b + [0, 0, -.014]), bone='Head')
    # star hairpins
    for ph, th, r, a in ((-44, 40, .019, 12), (-54, 28, .012, -20)):
        pin = H.at(ph, th, .036)[0]
        n = nz(pin - H.c)
        R = np.stack([nz(np.cross([0, 1, 0], n)), np.cross(n, nz(np.cross([0, 1, 0], n))), n], 1)
        ch.add(star_plate(r, .009).xform(R=rot(n, a) @ R, t=pin), bone='Head')

    ir = iris(256, '#7a2c5a', '#e0718f', '#ffd9b0', '#3a1430', '#43203c', '#fff3c8', style='round', star=.34, seed=12)
    ch.finish(out, ir, dict(root='#cfc6e4', mid='#efeaf8', tip='#f6c9da', shine='#ffffff', dark=np.array([.74, .70, .86]), mid_at=.42, tip_at=1.08), gloss='#ffffff')


if __name__ == '__main__':
    import sys
    make(sys.argv[1])
