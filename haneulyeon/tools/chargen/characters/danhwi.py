"""단휘 — 화(불)의 기운, 월도. 가마터의 장인 무사. 검은 쾌자와 다홍 안감, 불꽃 자락, 두건."""
import numpy as np
from build import Char
from mesh import *
from garment import *
from paint import painter, C, cloth, over, band, gold, shade_ao, edge_lines, strokes, gild, pat_flame, pat_fret, pat_rhomb, pat_cloud, pat_star, vnoise, fbm, aa
from face import iris
from characters.common import *
from embroidery import Sheet, flamewheel, cloudlet

BLACK, SOOT, VERM, VERM_D, ASH, BRONZE = '#2b2630', '#1a171f', '#e0472b', '#96231d', '#ece7df', '#c98c43'


@painter
def dh_inner(c):
    r = cloth(c, ASH, folds=0, ao=.55, seed=2)
    x, y = c.p[:, 0], c.p[:, 1]
    r = lerp(r, r * C('#c9c2cf'), smooth(1.30, 1.12, y)[:, None] * .5)
    f = ridge(x * 9 + .5 * np.sin(y * 20), y * 7, 3, 5)
    return r * (1 - .14 * smooth(.80, .97, f))[:, None]


@painter
def dh_inner_sleeve(c):
    r = cloth(c, ASH, folds=0, ao=.55, seed=4)
    r = strokes(c, r, 10, 3, (.1, .9, .15, .75), (20, 70), (.05, .10), (.003, .007), .30)
    r = strokes(c, r, 8, 6, (0, 1, .72, .92), (-14, 14), (.05, .12), (.003, .006), .34)
    y = c.dim[1] - c.y
    return over(r, '#b9afb5', band(y, .040, .0425, .0006) + band(y, .018, .0205, .0006))


@painter
def dh_collar(c, col='#3b3440', trim=VERM):
    r = cloth(c, col, folds=0, ao=.45)
    s = c.s * c.dim[0]
    w = c.dim[0]
    r = over(r, trim, smooth(.0068, .0060, s))
    g = band(s, .0075, .0088, .0003) + band(s, w - .0030, w - .0018, .0003)
    return gild(r, c, g)


@painter
def dh_vest(c):
    x, y, z = c.p.T
    r = cloth(c, BLACK, folds=0, ao=.5, seed=3)
    r = lerp(r, C('#3a3040'), (smooth(1.22, 1.42, y) * .5)[:, None])
    p = pat_rhomb(x + .5, y, .034, .0006) * .20
    r = over(r, '#8a6a78', p)
    f = ridge(x * 7 + z * 6, y * 5, 3, 8)
    r = r * (1 - .20 * smooth(.82, .97, f))[:, None]
    # the wheel of fire on his back
    sh = Sheet(x, y)
    flamewheel(sh, 0, 1.290, .074)
    k = smooth(.10, .40, c.n[:, 2])
    r = sh.on(r, k)
    return gild(r, c, sh.g * k)


@painter
def dh_trim(c):
    """vermilion facing with a gold fret"""
    r = cloth(c, VERM, grad=(VERM_D, .4, 1.2), folds=0, ao=.45)
    w = c.dim[0]
    q = c.x
    g = pat_fret(c.y, q - (w - .013) / 2, .013) * band(q, (w - .013) / 2 - .0005, (w + .013) / 2 + .0005) + band(q, .0012, .0028, .0003) + band(q, w - .0028, w - .0012, .0003)
    return gild(r, c, g)


@painter
def dh_panel(c, seed=0):
    y = c.dim[1] - c.y
    r = cloth(c, BLACK, folds=.0, ao=.5, seed=3)
    r = lerp(r, C('#201b26'), (smooth(.2, .8, c.t) * .4)[:, None])
    r = strokes(c, r, 8, 6 + seed, (.05, .95, .0, .75), (80, 100), (.10, .22), (.003, .008), .35, wrap=False)
    r = over(r, '#8a6a78', pat_rhomb(c.x, c.y, .034, .0006) * .20 * smooth(.20, .26, y))
    sh = Sheet(c.x, y)
    for u, v, q, fl in ((.30, .300, .046, 1), (.72, .372, .038, -1), (.34, .452, .032, 1)):
        cloudlet(sh, c.dim[0] * u, v, q, ('#5b2a30', '#8f3230', '#c2452f'), fl)
    r = sh.on(r)
    a, b, d = pat_flame(c.x + .013 * seed, y, .085, .185, seed)
    line = np.clip(aa(np.abs(np.zeros_like(y)), .1), 0, 1) * 0
    r = over(r, '#7d1d1c', a)
    r = over(r, VERM, b)
    r = over(r, '#ff9a3c', d)
    # gold contour around the outer tongue
    a2, _, _ = pat_flame(c.x + .013 * seed, y - .0032, .085, .185, seed)
    g = np.clip(a2 - a, 0, 1)
    e = np.minimum(np.minimum(c.x, c.dim[0] - c.x), y)
    r = over(r, VERM_D, smooth(.0085, .0080, e))
    g = np.clip(g + band(e, .0085, .0104, .0003) + band(e, .0012, .0026, .0003) + line + sh.g * .8, 0, 1)
    return gild(r, c, g)


@painter
def dh_trouser(c):
    r = cloth(c, '#37313d', folds=0, ao=.55, seed=9)
    r = strokes(c, r, 14, 2, (0, 1, .05, .95), (50, 130), (.08, .20), (.005, .012), .40)
    r = strokes(c, r, 9, 5, (0, 1, .78, .98), (70, 110), (.05, .10), (.004, .008), .45)
    return r


@painter
def dh_gaiter(c):
    r = cloth(c, '#d9cfc2', folds=.05, ao=.55, seed=3)
    y = c.y
    r = strokes(c, r, 8, 3, (0, 1, .2, .9), (70, 110), (.05, .11), (.002, .005), .25)
    for q in (.030, .185):
        r = over(r, VERM, band(y, q, q + .017))
        r = over(r, VERM_D, band(y, q + .017, q + .0195) * .8)
    r = over(r, '#8a7a70', band(c.x, .010, .0118) * .8)
    k = (np.abs(((y / .022) % 1) - .5) < .16) * band(c.x, .004, .0175)
    r = over(r, BRONZE, k * .9)
    return r, 0.


@painter
def dh_boot(c, sole=.030):
    y = c.p[:, 1]
    r = np.tile(C('#4b3530'), (len(y), 1)) * (.86 + .24 * fbm(c.p[:, 2] * 90, y * 90 + c.p[:, 0] * 60, 3, 3))[:, None]
    r = lerp(r, np.tile(C('#1f1a1c'), (len(y), 1)), smooth(sole + .001, sole - .001, y)[:, None])
    z = c.p[:, 2]
    toe = smooth(-.118, -.121, z) * (y > sole)
    r = over(r, '#6f4a38', band(z, -.075, -.055, .001) * (y > sole))
    g = band(z, -.0545, -.0525, .0004) * (y > sole) + band(z, -.0775, -.0755, .0004) * (y > sole)
    r = lerp(shade_ao(c, r, .5), gold(c) * C(BRONZE) / C('#f3cf7a'), np.clip(g + toe, 0, 1)[:, None])
    return r, np.maximum(np.clip(g + toe, 0, 1), .25)


@painter
def dh_sash(c):
    r = cloth(c, VERM, grad=(VERM_D, .3, 1.1), folds=0, ao=.5)
    r = strokes(c, r, 16, 4, (0, 1, .1, .9), (-8, 8), (.06, .16), (.002, .005), .34)
    d = np.minimum(c.y, c.dim[1] - c.y)
    return gild(r, c, band(d, .002, .0036, .0004))


@painter
def dh_buckle(c):
    """bronze boss with a goblin face, painted relief"""
    u, v = (c.s - .5) * 2, (c.t - .5) * 2
    r = np.hypot(u, v)
    n = c.n[:, 1] * .5 + .5
    base = lerp(C('#8a5524'), C('#e6b264'), smooth(.1, .9, n)[:, None])
    dk = aa(np.abs(r - .80) - .02, .02) + aa(np.abs(r - .93) - .015, .02)
    ex = np.abs(u) - .28
    dk = dk + aa(np.hypot(ex / 1.25, v + .10) - .15, .03) + aa(np.abs(v + .34 + .5 * np.abs(ex)) - .045, .03) * (np.abs(ex) < .24)
    dk = dk + aa(np.hypot(u / 1.4, v - .15) - .10, .03)
    m = np.abs(v - .42 + .35 * u * u) - .09
    dk = dk + aa(m, .02) * (np.abs(u) < .48)
    teeth = aa(np.abs(((u / .16) % 1) - .5) - .33, .05) * aa(m + .02, .02) * (np.abs(u) < .46)
    beads = aa(np.hypot((((np.arctan2(v, u) / (2 * np.pi)) * 28) % 1 - .5) * .19, (r - .866)) - .030, .01)
    out = lerp(base, C('#4a2a14'), np.clip(dk, 0, 1)[:, None] * .85)
    out = lerp(out, C('#ffe0a0'), np.clip(teeth + beads * .8, 0, 1)[:, None] * .9)
    eye = aa(np.hypot(ex / 1.2, v + .10) - .065, .03)
    return over(out, '#ff8a2a', eye), 1.


@painter
def dh_gauntlet(c):
    """bronze plate forearm guard"""
    n = c.n[:, 1] * .5 + .5
    r = lerp(C('#7a4a22'), C('#dca457'), smooth(.05, .9, n)[:, None])
    q = c.t * 4.0
    j = q % 1
    r = r * (1 - .5 * smooth(.86, .97, j))[:, None]
    r = over(r, '#ffe3a6', band(j, .04, .14, .03) * .55)
    a = np.abs(((c.s + .0) % 1) - .25)
    ridge_l = aa(np.abs(a - .10) - .006, .004)
    r = over(r, '#5a3014', ridge_l * .8)
    fl = pat_cloud(c.x, c.y, .045, lw=.0009)
    r = over(r, '#6a3c18', fl * (a < .095) * .75)
    d = np.minimum(c.y, c.dim[1] - c.y)
    r = over(r, VERM_D, smooth(.0065, .006, d))
    return shade_ao(c, r, .4), np.where(d < .006, .0, 1.)


@painter
def dh_band(c):
    r = cloth(c, VERM, folds=0, ao=.4)
    r = strokes(c, r, 12, 5, (0, 1, .1, .9), (80, 100), (.05, .12), (.0015, .004), .30)
    d = np.minimum(c.x, c.dim[0] - c.x)
    g = band(d, .0022, .0036, .0004)
    return gild(r, c, g)


@painter
def dh_tail(c):
    r = cloth(c, VERM, grad=(VERM_D, .3, 1.1), folds=0, ao=.4)
    r = strokes(c, r, 7, 6, (.2, .8, .0, .9), (80, 100), (.05, .12), (.0015, .004), .30, wrap=False)
    y = c.dim[1] - c.y
    d = np.minimum(np.minimum(c.x, c.dim[0] - c.x), y)
    a, b, e = pat_flame(c.x, y, c.dim[0], .10, 0)
    r = over(r, '#ffb055', b * .9)
    return gild(r, c, band(d, .0018, .0032, .0004))


@painter
def dh_bandage(c):
    r = cloth(c, '#e9e0d2', folds=.05, ao=.55, seed=3)
    ph = (c.t * 9 + c.s * 1.0 + .12 * np.sin(c.s * 2 * np.pi * 2)) % 1
    r = r * (1 - .24 * smooth(.78, .98, ph))[:, None]
    r = over(r, '#8f7a6c', band(ph, .955, .995, .01) * .8)
    return over(r, '#c9b9a6', smooth(.62, .9, vnoise(c.x * 60, c.y * 60, 3)) * .25)


def make(out):
    ch = Char('danhwi', 'Male', skin='#f4cfb2', seed=5,
              face=dict(skin='#f4cfb2', brow='#2a2024', lash='#231a1e', eye_h=1.02, eye_w=1.02, eye_tilt=4.0, jaw=.97, blush_k=.22, blush='#e8917a', lip='#d2836f', lip_k=.3, fringe=.36, white_sh='#a9a0ae'))
    B, rig, H = ch.body, ch.rig, ch.head
    # ---------------- skin
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.25)
    ch.skin_area(['Lhand', 'Rhand'])
    ch.skin_area(['skull'], lambda v: 1.66 - v[:, 1])
    ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .30)

    # ---------------- inner jeogori
    def neck(v):
        x, y, z = v.T
        w = np.interp(y, [1.27, 1.35, 1.42, 1.50], [0, .034, .062, .070])
        front = np.where(y > 1.27, np.abs(x) - w, 1)
        col = np.hypot(x, z - .006) - np.interp(y, [1.43, 1.47], [.03, .079])
        op = np.where(z < -.005, np.minimum(front, np.where(y > 1.43, col, 1)), np.where(y > 1.44, col, 1))
        return np.minimum(y - 1.03, op)
    top = B.shell(TOP, under(neck, .135), off=.0075, it=6, paint='dh_inner')
    ch.add(tuck(top, 1.32), *TOP)
    tt = Bvh(top.v, top.f)
    left = [(0, 1.480, .058), (-.052, 1.476, .036), (-.074, 1.452, -.008), (-.064, 1.405, -.06), (-.036, 1.335, -.10), (.006, 1.265, -.118), (.045, 1.20, -.115)]
    right = [(-p[0], p[1], p[2]) for p in left[:-1]]
    c2 = surf_ribbon(right, tt, .030, .0018, 30, .003, 'dh_collar', share='col')
    c1 = surf_ribbon(left, tt, .030, .0046, 34, .003, 'dh_collar', share='col')
    c2.st[:, 0] = 1 - c2.st[:, 0]
    ch.add([c2, c1], 'torso')
    for S in 'LR':
        sl = B.sleeve(S, [.082, .10, .13, .16, .20, .24, .28, .31, .325, .338, .35, .352], [.006, .008, .011, .013, .015, .018, .021, .024, .026, .027, .024, .012], 20,
                      drop=np.array([0, 0, .002, .004, .008, .012, .016, .016, .014, .012, .010, .006]), wr=.0035, wn=3.3, paint='dh_inner_sleeve', share='slv')
        ch.add(sl, S + 'arm', smooth_w=2)

    # ---------------- kwaeja vest
    def vest(v):
        x, y, z = v.T
        ax = np.abs(x)
        w = np.interp(y, [1.05, 1.15, 1.30, 1.44, 1.50], [.046, .044, .070, .088, .090])
        f = np.where(z < .0, ax - w, 1)
        col = np.hypot(x, z - .006) - np.interp(y, [1.42, 1.47], [.03, .088])
        arm = np.interp(y, [1.20, 1.28, 1.36, 1.46], [.30, .150, .142, .138]) - ax
        return np.minimum.reduce([y - 1.085, f, np.where(y > 1.42, col, 1), arm])
    vs = B.shell(['torso'], vest, off=.0165, it=7, fat=lambda v: .004 * smooth(1.2, 1.08, v[:, 1]), paint='dh_vest')
    ch.add(vs, 'torso')
    ch.add(lining(vs, .0035, 'plain', col=VERM_D, size=(64, 64)))
    vt = Bvh(vs.v, vs.f)
    for sg in (-1, 1):
        e = [(0, 1.475, .070), (sg * .055, 1.468, .050), (sg * .092, 1.448, .0), (sg * .088, 1.40, -.062), (sg * .072, 1.31, -.105), (sg * .050, 1.18, -.125), (sg * .050, 1.092, -.125)]
        ch.add(surf_ribbon(e, vt, .024, .0012, 34, .003, 'dh_trim', share='trm'), 'torso')
    # arm hole piping follows the cut edge
    w0 = weld(vs, 1e-5)
    for lp in boundary_loops(w0.f):
        q = w0.v[lp]
        if len(lp) > 12 and np.abs(q[:, 0]).min() > .10:
            P = spline(q[::max(1, len(q) // 26)], 44, True)
            for _ in range(3):
                P = .25 * np.roll(P[:-1], 1, 0) + .5 * P[:-1] + .25 * np.roll(P[:-1], -1, 0)
                P = np.vstack([P, P[:1]])
            ch.add(tube(P, .0050, 6, paint='plain', col=VERM, cap=False), 'torso')

    # ---------------- shoulder guard (right), three lamellar rows
    for i in range(3):
        x0, x1 = .118 + i * .034, .172 + i * .036
        a = np.linspace(-.27, .27, 13)
        R = []
        for k, x in enumerate(np.linspace(x0, x1, 4)):
            rg = B.ring_x(x, 48, .030 + .006 * k + .004 * (2 - i) + (.012 if i == 0 else 0) * (k < 2) * .3, 'Rarm')
            rr = np.vstack([rg, rg[:1]])
            R.append(np.stack([np.interp(a % 1, np.arange(49) / 48, rr[:, q]) for q in range(3)], 1))
        pl = orient_out(loft(np.array(R), False, 'lamellar', nx=8, ny=2, share='lam'), np.array([B.arm_axis(x, 'Rarm') for x in np.linspace(x0, x1, 9)]))
        W = np.zeros((len(pl.v), len(rig.names)))
        f = [.45, .75, .9][i]
        W[:, rig.id('RightUpperArm')] = f
        W[:, rig.id('RightShoulder')] = 1 - f
        pl.W = W
        ch.add(pl)
        ch.add(lining(pl, .004, 'plain', col='#2a2024', size=(64, 64)))
    ch.add(tube(spline([(.112, 1.462, -.02), (.05, 1.38, -.118), (-.05, 1.29, -.138), (-.122, 1.23, -.070), (-.10, 1.27, .055), (.0, 1.36, .092), (.09, 1.44, .055), (.118, 1.468, .01)], 40, True), .0062, 6, paint='leather', col='#5a3a2c', stitch=False, flat=.6), 'torso')

    # ---------------- waist sash, rope, buckle
    sash = np.array([B.ring_y(y, 44, o, convex=1.) for y, o in ((1.165, .0150), (1.158, .0215), (1.135, .0245), (1.108, .0255), (1.086, .0250), (1.078, .0190))])
    ch.add(loft(sash, True, 'dh_sash', flip=True), 'torso')
    for dy, ph in ((.012, 0), (-.010, 1)):
        P = B.ring_y(1.122 + dy, 48, .0305, convex=1.)
        P = np.vstack([P, P[:1]])
        ch.add(tube(P, .0072, 7, paint='rope', turns=70, cap=False, share='rope'), 'torso')
    bz = B.ring_y(1.12, 48, .034, convex=1.)[24, 2]
    ch.add(disc((0, 1.122, bz), (0, 0, -1), .036, 24, .010, 'dh_buckle', dome=.5), 'torso')
    p = B.ring_y(1.10, 48, .036, convex=1.)[28]
    for i, (dx, L) in enumerate(((0., .22), (-.018, .17))):
        q = p + [dx, 0, 0]
        ids = rig.chain(f'rope{i}', 'Hips', [q, q + [-.01, -L * .4, -.012], q + [-.012, -L * .8, -.012], q + [-.012, -L - .07, -.010]], stiffness=.5, drag=.4, gravity=.9, collide='legs')
        put_chain(ch, ids, tube(spline([q + [0, .015, .006], q, q + [-.01, -L * .4, -.012], q + [-.012, -L * .8, -.012]], 12), .0062, 7, paint='rope', turns=12), q, L + .07, 'Hips')
        put_chain(ch, ids, sphere(q + [-.012, -L * .82, -.012], .012, 10, 6, 'metal', col='#e0a659'), q, L + .07, 'Hips')
        ys = np.array([0, .012, .035, .075])
        rr = np.array([.005, .012, .014, .017])
        a = np.linspace(0, 2 * np.pi, 10, endpoint=False)
        R = np.stack([np.stack([k * np.cos(a), np.full(10, -yy), k * np.sin(a)], 1) for k, yy in zip(rr, ys)]) + q + [-.012, -L * .84, -.012]
        put_chain(ch, ids, orient_out(loft(R, True, 'tassel', col='#d8b06a', deep='#8a5a2c'), np.array([q + [-.012, -L * .84, -.012], q + [-.012, -L - .1, -.012]])), q, L + .07, 'Hips')

    # ---------------- four coat panels
    ys = [1.10, 1.06, 1.00, .93, .85, .76, .67, .58, .50]
    fl = np.array([0, .006, .016, .030, .046, .062, .078, .094, .108])
    front = lambda q: 1 - .10 * (1 - q)
    back = lambda q: 1.02 + .06 * np.sin(np.pi * q)
    panel(ch, 'panFR', 'Hips', 1.10, .455, .275, ys, fl, .024, 9, 2, 4, 'dh_panel', cut=front, lin=VERM, convex=1., legs=.20, seed=1)
    panel(ch, 'panFL', 'Hips', 1.10, .545, .725, ys, fl, .024, 9, 2, 4, 'dh_panel', cut=front, lin=VERM, convex=1., legs=.20, seed=2)
    panel(ch, 'panBR', 'Hips', 1.10, .245, .010, ys, fl * 1.15, .0225, 11, 2, 4, 'dh_panel', cut=back, lin=VERM, convex=1., legs=.12, seed=3)
    panel(ch, 'panBL', 'Hips', 1.10, .755, .990, ys, fl * 1.15, .0225, 11, 2, 4, 'dh_panel', cut=back, lin=VERM, convex=1., legs=.12, seed=4)

    # ---------------- trousers, gaiters, boots
    pel = B.shell(['torso'], lambda v: 1.10 - v[:, 1], off=.013, it=5, paint='plain', col='#37313d')
    ch.add(pel, 'torso')
    for S, sd in (('L', 0), ('R', 2)):
        ch.add(baggy(ch, S, [.93, .90, .86, .81, .76, .71, .66, .61, .565, .525, .495, .470, .455], [.008, .014, .020, .025, .030, .035, .040, .046, .050, .050, .042, .026, .012], 22, .005, 6, sd, 'dh_trouser', share='trs'), S + 'leg', smooth_w=2)
        ch.add(B.leg_tube(S, [.470, .464, .44, .39, .33, .27, .21, .175, .160], [.012, .0155, .0125, .009, .0085, .0085, .009, .008, .006], 20, 'dh_gaiter', share='gai'), S + 'leg')
    sh = ch.base.body['Shoes_CLOTH']
    m = M(sh['v'], sh['f'], sh['uv'], sh['W'], 'dh_boot', unwrap=True)
    m.v = m.v + vnormals(m.v, m.f) * .0025
    ch.add(m)
    for S in 'LR':
        ch.add(B.leg_tube(S, [.172, .166, .14, .11, .085], [.008, .0135, .014, .013, .008], 18, 'leather', col='#4b3530', share='anl'), S + 'leg', S + 'foot')

    # ---------------- arms
    ch.add(B.sleeve('L', [.395, .405, .43, .46, .49, .52, .55, .575, .60, .612], [.002, .0045, .0045, .0042, .0042, .0042, .0042, .0042, .0045, .002], 16, paint='dh_bandage'), 'Larm', 'Lhand')
    ch.add(B.sleeve('R', [.400, .405, .42, .45, .48, .51, .54, .565, .582, .588], [.010, .0205, .0190, .0135, .0120, .0118, .0118, .0125, .0150, .008], 18, paint='dh_gauntlet'), 'Rarm')
    ch.add(B.sleeve('R', [.385, .392, .410], [.004, .012, .010], 16, paint='plain', col='#3b2a2a'), 'Rarm')

    # ---------------- pendant
    P = spline([(0, 1.475, .052), (-.050, 1.468, .030), (-.062, 1.435, -.020), (-.034, 1.375, -.086), (0, 1.335, -.108), (.034, 1.375, -.086), (.062, 1.435, -.020), (.050, 1.468, .030)], 44, True)
    Q, N, _, _ = B.tree('torso').near(P)
    P = Q + N * .0045
    ch.add(tube(np.vstack([P, P[:1]]), .0022, 5, paint='plain', col='#2a1d1a', cap=False), 'torso')
    q = P[np.argmin(P[:, 1])]
    ch.add(sphere(q + [0, -.010, -.006], .0095, 12, 8, 'ember_gem', (1, 1.25, .8)), 'torso')
    ch.add(disc(q + [0, .002, -.004], (0, 0, -1), .0075, 10, .004, 'metal', col='#e0a659'), 'torso')

    # ---------------- hair
    h = ch.hair
    line = [(-180, -40), (-150, -38), (-125, -26), (-100, 4), (-80, 14), (-55, 34), (-25, 48), (0, 50), (25, 48), (55, 34), (80, 14), (100, 4), (125, -26), (150, -38)]
    h.cap(line, .006)
    # crown spikes flow back from the whorl in three layers, tips kicked up
    spikes(h, [(0, 84, 180, 44, .050, .026), (40, 80, 148, 40, .052, .026), (-40, 80, -146, 42, .050, .026), (75, 74, 118, 34, .050, .026), (-75, 74, -116, 36, .048, .026)])
    spikes(h, [(20, 80, 165, 58, .066, .021), (-22, 80, -160, 60, .064, .021), (62, 74, 128, 52, .064, .021), (-60, 74, -128, 54, .062, .021), (5, 84, 172, 74, .070, .017),
               (88, 64, 104, 24, .044, .024), (-88, 64, -104, 24, .042, .024)])
    spikes(h, [(180, 60, 180, 14, .044, .028), (150, 56, 158, 10, .044, .027), (-150, 56, -158, 10, .044, .027), (124, 50, 132, 6, .042, .027), (-124, 50, -132, 6, .042, .027)])
    # nape and side spikes
    spikes(h, [(180, 28, 180, -30, .034, .025), (155, 26, 154, -32, .036, .025), (-155, 26, -154, -32, .036, .025), (130, 22, 126, -28, .036, .025), (-130, 22, -126, -28, .036, .025),
               (168, 4, 170, -52, .022, .020), (-168, 4, -170, -52, .022, .020), (143, 0, 140, -50, .022, .020), (-143, 0, -140, -50, .022, .020), (118, 8, 112, -40, .020, .018), (-118, 8, -112, -40, .020, .018)])
    # side locks in front of the ears
    for sg in (-1, 1):
        for ph, tp, y, w in ((78, 84, 1.560, .020), (66, 74, 1.590, .018), (90, 96, 1.575, .019)):
            p = H.flow((sg * ph * .8, 66), (sg * ph, 26), 5, (.014, .018), .008)
            q = H.at_y(sg * tp, y, .012)
            md = H.at_y(sg * (ph + tp) / 2, (p[-1][1] + y) / 2, .021)
            h.lock(np.vstack([p, md[None], q[None]]), w, .36, 'bang', 11, nblend=.5)
    # fringe: jagged, parted on the right, one strand between the eyes
    h.fringe([(-4, 72, 16, 42, 24, 1.612, .023), (-6, 74, -2, 44, 5, 1.598, .020), (-8, 72, -22, 42, -20, 1.614, .022), (-12, 70, -40, 40, -42, 1.606, .022), (6, 70, 34, 40, 46, 1.602, .022),
              (10, 68, 50, 36, 62, 1.590, .020), (-14, 68, -54, 36, -62, 1.592, .020)], lift=.022, tuck=.013)
    h.fringe([(2, 76, 8, 48, 13, 1.630, .013), (-10, 76, -12, 48, -10, 1.626, .014), (8, 74, 26, 46, 36, 1.628, .013), (-10, 74, -32, 46, -31, 1.626, .012)], lift=.030, tuck=.018)
    # tufts over the band
    spikes(h, [(-8, 72, 30, 52, .046, .015), (-14, 70, -40, 50, .042, .014)])

    # ---------------- dugeon headband and tails
    line = [(-180, 2), (-120, 8), (-90, 18), (-60, 33), (-30, 40), (0, 42), (30, 40), (60, 33), (90, 18), (120, 8)]
    head_band(ch, line, .034, lambda p: lerp(.0215, .0325, smooth(100, 55, np.abs(p))), 60, 'dh_band')
    k = H.at(180, 2, .036)[0]
    ch.add(sphere(k, .017, 10, 7, 'plain', (1.2, 1, .9), col=VERM), bone='Head')
    for sx in (-1, 1):
        ch.add(bow(k + [0, 0, .004], (sx, .25, .15), (0, .2, 1), .062, .034, 'dh_band', droop=.008, tilt=.2, sides=(1,), share='bnd2'), bone='Head')
        path = [k + [sx * .004, -.002, .006], k + [sx * .034, -.03, .055], k + [sx * .066, -.12, .100], k + [sx * .085, -.26, .120], k + [sx * .100, -.42, .125]]
        ch.add(hang(rig, 'dugeon' + ('L' if sx < 0 else 'R'), 'Head', path, np.interp(np.linspace(0, 1, 15), [0, .2, .85, 1], [.018, .036, .046, .010]), 5, (0, .15, 1), 'dh_tail', n=15,
                    spring=dict(stiffness=.45, drag=.3, gravity=.55), share='dgt'))
    # small bronze plate on the band
    f = H.at(0, 42, .037)[0]
    n = nz(f - H.c)
    R = np.stack([nz(np.cross([0, 1, 0], n)), np.cross(n, nz(np.cross([0, 1, 0], n))), n], 1)
    ch.add(extrude_poly([(-.030, .013), (.030, .013), (.036, 0), (.030, -.013), (-.030, -.013), (-.036, 0)], .007, .16, paint='metal', col='#e6b264', dark='#8a5524').xform(R=R, t=f), bone='Head')
    ch.add(sphere(f + n * .003, .0088, 12, 8, 'ember_gem', (1, 1, .7)), bone='Head')

    ir = iris(256, '#5a1a10', '#d9641e', '#ffd76a', '#2a0c0c', '#34100e', '#fff0a8', seed=5)
    ch.finish(out, ir, dict(root='#17141b', mid='#241e27', tip='#e0602a', shine='#8d8390', dark=np.array([.55, .50, .55]), mid_at=.55, tip_at=1.02), gloss='#d8a48c')


if __name__ == '__main__':
    import sys
    make(sys.argv[1])
