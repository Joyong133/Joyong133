"""하늬 — 목(나무)의 기운, 환도. 연지기. 청록 저고리와 다홍 주름치마, 높이 묶은 머리와 붉은 댕기."""
import numpy as np
from build import Char
from mesh import *
from garment import *
from paint import painter, C, cloth, over, band, gold, shade_ao, edge_lines, lerp, smooth, strokes, gild, pat_flower, pat_star, pat_fret, pat_cloud, vnoise, aa, GOLD
from face import iris
from characters.common import pendant
from embroidery import Sheet, blossom, leaf, bough, swallow

JADE, JADE_D, RED, RED_D, CREAM, NAVY = '#6fb8a0', '#2f7a6d', '#cf4250', '#8f2340', '#fbf3e6', '#1d3440'


@painter
def hani_top(c):
    r = cloth(c, JADE, folds=.0, weave=.015, ao=.5, seed=2)
    y, x = c.p[:, 1], c.p[:, 0]
    r = lerp(r, r * C('#c9e6da') ** .4, smooth(1.12, 1.33, y)[:, None])
    r = lerp(r, r * C('#7fbfae'), smooth(1.17, 1.07, y)[:, None] * .45)
    f = pat_cloud(x + .3, y, .062, lw=.0007) * .16 * (1 - smooth(1.12, 1.10, y))
    r = over(r, '#d9f3e4', f)
    d = y - 1.078
    r = over(r, CREAM, band(d, -.02, .010))
    r = over(r, JADE_D, band(d, .010, .013))
    # a spray of plum over the heart
    sh = Sheet(-x, y)
    bough(sh, [(.112, 1.318), (.098, 1.282), (.106, 1.236), (.082, 1.200), (.088, 1.168)], .0030, .0010, '#5d3b34')
    bough(sh, [(.100, 1.262), (.074, 1.250), (.056, 1.232)], .0018, .0008, '#5d3b34')
    for u, v, a, L in ((.110, 1.290, 35, .020), (.092, 1.222, 200, .019), (.090, 1.188, -20, .018)):
        leaf(sh, u, v, a, L, .0055, '#2b6f62', '#9ed2a6')
    for u, v, R, q in ((.098, 1.272, .0165, 10), (.060, 1.234, .0145, 40), (.102, 1.226, .0150, 70), (.086, 1.176, .0120, 20)):
        blossom(sh, u, v, R, '#e8607a', '#ffe9ea', 5, q)
    k = smooth(-.10, -.45, c.n[:, 2])
    r = sh.on(r, k)
    return gild(r, c, sh.g * k)


@painter
def hani_collar(c):
    r = cloth(c, JADE_D, folds=0, ao=.4)
    s = c.s * c.dim[0]
    w = c.dim[0]
    r = over(r, CREAM, smooth(.0088, .0080, s))
    r = over(r, '#1f4f4a', band(s, .0080, .0092, .0003))
    g = pat_flower(c.y, s - .0185, .021, .0068, 5, 0) * (s > .010)
    ln = band(s, w - .0032, w - .0018, .0003)
    k = np.clip(g + ln, 0, 1)
    return gild(r, c, k)


@painter
def hani_sleeve(c):
    r = cloth(c, JADE, folds=0, ao=.5, seed=5)
    r = strokes(c, r, 9, 3, (.25, .75, .30, .62), (15, 60), (.05, .10), (.003, .007), .24)
    r = strokes(c, r, 7, 4, (0, 1, .02, .22), (70, 110), (.04, .08), (.003, .006), .22)
    r = strokes(c, r, 8, 5, (.2, .8, .62, .9), (60, 120), (.05, .09), (.003, .006), .20)
    y = c.dim[1] - c.y
    r = lerp(r, r * C('#7fbfae'), smooth(.20, .0, y)[:, None] * .5)
    r = over(r, '#d9f3e4', pat_cloud(c.x, c.y, .062, lw=.0007) * .16 * smooth(.05, .06, y))
    W = c.dim[0]
    sh = Sheet(c.x, y)
    for q in (0, .5):                                   # swallows over a plum bough, on both faces of the sleeve
        X = W * q
        bough(sh, [(X + W * .02, .050), (X + W * .12, .074), (X + W * .24, .070), (X + W * .36, .098), (X + W * .46, .094)], .0034, .0011, '#5d3b34')
        bough(sh, [(X + W * .22, .072), (X + W * .27, .100), (X + W * .25, .126)], .0020, .0008, '#5d3b34')
        for u, v, a, L in ((.10, .070, 100, .024), (.33, .090, -40, .022), (.41, .100, 70, .022), (.26, .112, 20, .018)):
            leaf(sh, X + W * u, v, a, L, .0066, '#2b6f62', '#a9dcae')
        for u, v, R, t in ((.15, .078, .0200, 0), (.30, .078, .0170, 30), (.25, .128, .0150, 50), (.38, .100, .0185, 15), (.06, .064, .0140, 60)):
            blossom(sh, X + W * u, v, R, '#e8607a', '#fff0ee', 5, t)
        swallow(sh, X + W * .13, .150, .044, 24)
        swallow(sh, X + W * .37, .172, .036, 152, -1)
    r = sh.on(r)
    r = over(r, CREAM, smooth(.046, .045, y))
    r = over(r, RED, band(y, .014, .036))
    g = pat_fret(c.x, y - .0165, .0175) * band(y, .0160, .0345) + band(y, .0445, .0468, .0004) + band(y, .0096, .0118, .0004)
    g = np.where(y < .046, np.clip(g, 0, 1), sh.g)
    return gild(r, c, g)


@painter
def hani_skirt(c, n=26):
    y = c.dim[1] - c.y
    r = cloth(c, '#d84c56', grad=(RED_D, .55, 1.25), folds=.05, fold_scale=(n, 2), ao=.55, seed=7)
    ph = (c.s * n) % 1
    r = r * (1 - .16 * smooth(.80, .98, ph) * smooth(.05, .3, c.t))[:, None]
    r = over(r, '#ff9b8c', .16 * band(ph, .10, .30, .08))
    # a wide border: gold blossoms between two rails, above it boughs of plum with swallows
    W = c.dim[0]
    sh = Sheet(c.x, y)
    for i in range(6):
        X, f = W * (i + .5) / 6, W / 6
        bough(sh, [(X - f * .47, .064), (X - f * .22, .086), (X - f * .02, .076), (X + f * .20, .104), (X + f * .44, .094)], .0036, .0012, '#4d2430')
        bough(sh, [(X - f * .06, .078), (X + f * .02, .112), (X - f * .06, .142)], .0022, .0009, '#4d2430')
        for u, v, a, L in ((-.30, .080, 120, .024), (.12, .096, -30, .024), (.30, .102, 60, .025), (-.02, .118, 160, .020), (.40, .094, -60, .020)):
            leaf(sh, X + f * u, v, a, L, .0070, '#2b6f62', '#a9dcae')
        for u, v, R, t in ((-.22, .088, .0230, 0), (.06, .082, .0190, 30), (.22, .108, .0215, 15), (-.06, .146, .0165, 50), (-.40, .068, .0165, 10), (.42, .098, .0170, 40)):
            blossom(sh, X + f * u, v, R, '#f08a94', '#fff4ec', 5, t)
        swallow(sh, X + f * .20, .168 + .016 * (i % 2), .046, 28 if i % 2 else 150, 1 if i % 2 else -1, dark='#1d2f45')
    r = sh.on(r)
    r = over(r, RED_D, band(y, .0085, .0425) * .75)
    g = band(y, .0062, .0086, .0004) + band(y, .0425, .0446, .0004) + pat_flower(c.x, y - .0255 + .019, .038, .0140, 5, 0) * band(y, .010, .041)
    g = np.where(y < .046, np.clip(g, 0, 1), sh.g)
    return gild(r, c, g)


@painter
def hani_under(c):
    y = c.dim[1] - c.y
    r = cloth(c, '#fffaf2', folds=.10, fold_scale=(40, 2), ao=.6, seed=9)
    sc = np.abs(np.sin(c.x / .014 * np.pi))
    r = over(r, '#e7b9b0', aa(np.abs(y - .004 - .003 * sc) - .0009, .0004))
    return r


@painter
def hani_band(c):
    r = cloth(c, CREAM, folds=.04, ao=.45)
    d = np.minimum(c.y, c.dim[1] - c.y)
    return edge_lines(c, r, d, '#d9a5a0', .0012, .003, .8)


@painter
def hani_sash(c):
    r = cloth(c, '#264d57', folds=0, ao=.45, seed=4)
    d = np.minimum(c.y, c.dim[1] - c.y)
    g = band(d, .0022, .0036, .0004) + pat_flower(c.x, c.y - c.dim[1] / 2 + .014, .028, .0088, 6, 0) * (d > .006)
    g = np.clip(g, 0, 1)
    return gild(r, c, g)


@painter
def hani_ribbon(c, col=RED, end=.10, deep=RED_D):
    y = c.dim[1] - c.y
    r = cloth(c, col, grad=(deep, .3, 1.2), folds=0, ao=.4, seed=6)
    r = strokes(c, r, 7, 6, (.2, .8, .0, .8), (80, 100), (.05, .12), (.0015, .004), .28, wrap=False)
    d = np.minimum(c.x, c.dim[0] - c.x)
    u = c.x - c.dim[0] / 2
    fl = pat_flower(u + .013, y - .012 + .013, .026, .0100, 5, 0) * (y < end) * (y > .008)
    g = np.clip(band(d, .0012, .0022, .0003) + fl + band(y, .0035, .0052, .0004) + band(y, end, end + .0016, .0004), 0, 1)
    return gild(r, c, g)


@painter
def hani_tail(c):
    y = c.dim[1] - c.y
    r = cloth(c, '#2a5f60', grad=('#5da896', .5, 1.15), folds=0, ao=.45, seed=8)
    r = strokes(c, r, 8, 8, (.1, .9, .0, .9), (82, 98), (.08, .2), (.002, .006), .25, wrap=False)
    d = np.minimum(np.minimum(c.x, c.dim[0] - c.x), y)
    r = over(r, '#e8fbf0', pat_cloud(c.x + .02, c.y, .075, lw=.0009) * .45 * smooth(.2, .7, c.t))
    g = np.clip(band(d, .0030, .0048, .0004) + band(d, .0066, .0074, .0003), 0, 1)
    return gild(r, c, g)


@painter
def hani_stock(c):
    r = cloth(c, '#fdf7ee', folds=0, ao=.5)
    r = strokes(c, r, 9, 9, (0, 1, .3, 1), (-15, 25), (.02, .05), (.002, .004), .16)
    y = c.y
    r = over(r, JADE_D, band(y, .004, .018))
    g = band(y, .0005, .0032, .0004) + band(y, .0188, .0204, .0004) + pat_rh(c.x, y)
    return gild(r, c, g)


def pat_rh(x, y):
    u = np.abs(((x / .012) % 1) - .5) * .012
    return aa(u + np.abs(y - .011) - .0042, .0004)


@painter
def hani_boot(c, top=True):
    r = np.tile(C('#7a4b36'), (len(c.s), 1)) * (.90 + .18 * vnoise(c.x * 160, c.y * 160))[:, None]
    r = lerp(r, r * C('#8a5a52'), smooth(.5, 1, c.t)[:, None] * .4)
    y = c.y
    if top:
        r = over(r, CREAM, band(y, -.01, .016))
        r = over(r, JADE_D, band(y, .016, .030))
        g = band(y, .0305, .0325, .0004) + band(y, .0145, .0162, .0004)
        return lerp(shade_ao(c, r, .5), gold(c), np.clip(g, 0, 1)[:, None]), np.maximum(np.clip(g, 0, 1), .25)
    return shade_ao(c, r, .5), .25


@painter
def hani_shoe(c, sole_y=.045):
    y = c.p[:, 1]
    r = np.tile(C('#7a4b36'), (len(c.s), 1)) * (.90 + .18 * vnoise(c.p[:, 2] * 160, y * 160))[:, None]
    r = lerp(r, np.tile(C('#f0e4d2'), (len(y), 1)), smooth(sole_y + .001, sole_y - .001, y)[:, None])
    r = over(r, '#caa98a', smooth(.012, .010, y))
    toe = c.p[:, 2] + .075
    r = over(r, JADE_D, smooth(.0, -.002, toe) * smooth(sole_y, sole_y + .002, y))
    g = band(toe, .0005, .0030, .0004) * (y > sole_y) + band(y, sole_y - .004, sole_y - .0022, .0004)
    g = np.clip(g, 0, 1)
    return lerp(shade_ao(c, r, .5), gold(c), g[:, None]), np.maximum(g, .25 * (y > sole_y))


@painter
def hani_guard(c):
    r = np.tile(C('#7a4b36'), (len(c.s), 1)) * (.90 + .18 * vnoise(c.x * 160, c.y * 160))[:, None]
    d = np.minimum(c.y, c.dim[1] - c.y)
    r = over(r, JADE_D, smooth(.012, .0115, d))
    lace = np.minimum(np.abs(((c.y / .016) % 1) * .10 - np.abs(c.s - .25)), 9)
    r = over(r, CREAM, aa(lace - .004, .002) * (np.abs(c.s - .25) < .10) * (d > .013))
    g = band(d, .0118, .0134, .0003)
    return lerp(shade_ao(c, r, .45), gold(c), g[:, None]), np.maximum(g, .25)


def make(out):
    ch = Char('hani', 'Female', skin='#ffe6d8', seed=11,
              face=dict(skin='#ffe6d8', brow='#2c4a4c', lash='#2a1c26', eye_h=1.10, eye_w=1.05, eye_tilt=1.5, jaw=.965, chin=.002, blush_k=.5, lip='#e8757a'))
    B, rig, H = ch.body, ch.rig, ch.head
    # ---------------- skin
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.235)
    ch.skin_area(['Lhand', 'Rhand'])
    ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1])
    ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .515)
    ch.skin_area(['Lleg', 'Rleg'], lambda v: np.minimum(v[:, 1] - .49, .80 - v[:, 1]))

    # ---------------- jeogori
    def neck(v):
        x, y, z = v.T
        w = np.interp(y, [1.245, 1.30, 1.345, 1.40], [0, .030, .058, .058])
        front = np.where(y > 1.245, np.abs(x) - w, 1)
        col = np.hypot(x, z - .012) - np.interp(y, [1.33, 1.36], [.02, .066])
        op = np.where(z < .0, np.minimum(front, np.where(y > 1.33, col, 1)), np.where(y > 1.34, col, 1))
        return np.minimum(y - 1.076, op)
    top = B.shell(TOP, under(neck), off=.0085, it=7, fat=lambda v: .010 * smooth(1.20, 1.08, v[:, 1]), paint='hani_top')
    ch.add(tuck(top), *TOP)
    ch.add(lining(clip(top, lambda v: 1.13 - v[:, 1]), .003, 'plain', col='#efe3d2', size=(64, 64)))
    tt = Bvh(top.v, top.f)
    left = [(0, 1.372, .062), (-.050, 1.362, .035), (-.063, 1.338, -.005), (-.050, 1.300, -.05), (-.020, 1.255, -.09), (.020, 1.205, -.115), (.052, 1.150, -.105)]
    right = [(0, 1.372, .062), (.050, 1.362, .035), (.063, 1.338, -.005), (.050, 1.300, -.05), (.022, 1.258, -.09), (-.005, 1.222, -.11)]
    c2 = surf_ribbon(right, tt, .034, .0018, 30, .003, 'hani_collar', share='col')
    c1 = surf_ribbon(left, tt, .034, .0050, 34, .003, 'hani_collar', share='col')
    c2.st[:, 0] = 1 - c2.st[:, 0]
    ch.add([c2, c1], 'torso')
    for S in 'LR':
        sl = B.sleeve(S, [.070, .085, .11, .15, .19, .23, .27, .31, .345, .38, .41, .435, .455], np.array([.010, .014, .017, .018, .019, .021, .024, .027, .029, .030, .030, .030, .031]), 22,
                      drop=np.array([0, 0, .002, .008, .018, .030, .042, .052, .056, .054, .048, .044, .042]), wr=.0022, wn=3.1, paint='hani_sleeve', share='slv')
        ch.add(sl, S + 'arm', smooth_w=2)
        ch.add(lining(clip(sl, lambda v: np.abs(v[:, 0]) - .37), .003, 'plain', col='#f4e9da', size=(64, 64)))
        ch.add(B.sleeve(S, [.425, .44, .46, .48, .50, .515, .525], [.004, .0055, .006, .006, .006, .0065, .005], 16, paint='hani_guard', share='grd'), S + 'arm')

    # ---------------- goreum
    kp = np.array([.050, 1.150, -.116])
    for i, (dx, L, dz) in enumerate(((.008, .40, -.004), (-.016, .33, .0))):
        path = [kp + [0, .0, dz], kp + [dx, -.06, -.016 + dz], kp + [dx * 1.6, -L * .5, -.030 + dz], kp + [dx * 1.3, -L, -.028 + dz]]
        ch.add(hang(rig, f'goreum{i}', 'Chest', path, .034, 4, (0, 0, -1), 'hani_ribbon', spring=dict(stiffness=.55, drag=.45, gravity=.8), share='gor'))
    ch.add(bow(kp + [0, 0, -.006], (1, .10, .25), (.2, 0, -1), .080, .034, 'hani_ribbon', droop=.006, tilt=.05, sides=(1,), end=0.), 'torso')
    ch.add(ribbon(spline([kp + [-.006, .016, -.006], kp + [-.002, 0, -.015], kp + [.004, -.017, -.006]], 6), (0, 0, -1), .020, .003, 'hani_ribbon', bulge=.003, end=.0), 'torso')

    # ---------------- waist band, sash, skirt
    rb = np.array([B.ring_y(y, 40, .0065, convex=.7) for y in (1.115, 1.09, 1.06, 1.035)])
    ch.add(loft(rb, True, 'hani_band', flip=True), 'torso')
    wr = B.ring_y(1.045, 52, .0085, convex=1.)
    ys = [1.045, 1.02, .985, .94, .89, .84, .79, .74, .69, .655]
    fl = [0, .010, .026, .044, .062, .080, .098, .116, .134, .146]
    ln = lambda s: 1 - .10 * np.exp(-((s - .5) / .13)**2) + .13 * (np.cos(s * 2 * np.pi) * .5 + .5)
    wr2 = np.repeat(wr, 3, 0)[:104 + 52]
    a = np.linspace(0, 2 * np.pi, 156, endpoint=False)
    wr2 = np.stack([np.interp(a, np.linspace(0, 2 * np.pi, 53), np.append(wr[:, k], wr[0, k])) for k in range(3)], 1)
    sk = skirt(wr2, ys, fl, pleats=26, depth=.020, paint='hani_skirt', front=ln)
    ids = ring_chains(rig, 'skirt', 'Hips', sk, 8, 4, legs=.30, top=.10, stiffness=1.1, drag=.45, gravity=.6, collide='legs')
    ch.add(sk)
    ch.add(lining(sk, .003, 'plain', col='#8f2340', size=(64, 64)))
    us = skirt(wr2 * [.985, 1, .985], [y - .022 * (i > 6) for i, y in enumerate(ys)], np.array(fl) * .90 - .004, pleats=39, depth=.012, paint='hani_under', front=ln)
    us.W = None
    from scipy.spatial import cKDTree
    _, ii = cKDTree(sk.v).query(us.v)
    us.W = sk.W[ii]
    us = clip(us, lambda v: .82 - v[:, 1])
    ch.add(us)
    sash = np.array([B.ring_y(y, 44, o, convex=1.) for y, o in ((1.062, .0105), (1.054, .0135), (1.036, .0165), (1.018, .0195), (1.010, .0190))])
    ch.add(loft(sash, True, 'hani_sash', flip=True), 'torso')
    # back tails
    for S, sx in (('L', -1), ('R', 1)):
        path = [(sx * .035, 1.045, .078), (sx * .055, .96, .150), (sx * .085, .78, .215), (sx * .115, .56, .245), (sx * .135, .40, .262)]
        m = hang(rig, f'tail{S}', 'Hips', path, np.interp(np.linspace(0, 1, 16), [0, .25, .8, .92, 1], [.050, .085, .115, .100, .012]), 5, (0, .3, 1), 'hani_tail', n=16, cross=5, bulge=.004,
                 spring=dict(stiffness=.7, drag=.4, gravity=.7), share='tail')
        ch.add(m)
    # bow at the back of the sash
    ch.add(bow((0, 1.040, .086), (1, 0, 0), (0, .1, 1), .125, .062, 'hani_ribbon', droop=.030, tilt=.12, end=0., share='bow'), 'torso')
    ch.add(sphere((0, 1.036, .098), .018, 12, 8, 'plain', (1, 1.15, .7), col=RED), 'torso')
    pendant(ch, 'nori', 'Hips', (-.112, 1.008, -.062), collide='legs')
    # kite reel on the right hip
    for z in (-.022, .022):
        r = lathe([(0, .003), (.030, .003), (.033, 0), (.030, -.003), (0, -.003)], 8, 'plain', col='#c98a4b', mask=.25)
        r.xform(R=rot([1, 0, 0], 90)).xform(t=[0, 0, z]).xform(R=rot([0, 1, 0], -62)).xform(t=[.150, .985, -.020])
        ch.add(orient_out(r, r.v.mean(0)[None]), bone='Hips')
    sp = lathe([(.012, .022), (.021, .018), (.021, -.018), (.012, -.022)], 10, 'plain', col='#f7efe0')
    sp.xform(R=rot([0, 1, 0], -62) @ rot([1, 0, 0], 90), t=[.150, .985, -.020])
    ch.add(orient_out(sp, np.array([[.150, .985, -.020]])), bone='Hips')
    ch.add(tube([(.128, .985, -.008), (.172, .985, -.031)], .0055, 8, paint='plain', col='#7a4b36', mask=.25), bone='Hips')

    # ---------------- legs
    for S in 'LR':
        ch.add(B.leg_tube(S, [.525, .515, .49, .45, .41, .36, .31], [.0045, .0042, .0038, .0035, .0035, .0035, .0035], 18, 'hani_stock', share='stk'), S + 'leg')
        ch.add(B.leg_tube(S, [.372, .368, .345, .31, .27, .23, .19, .165, .145], [.016, .0195, .0175, .013, .011, .011, .013, .012, .006], 20, 'hani_boot', share='boot'), S + 'leg')
    sh = ch.base.body['Shoes_CLOTH']
    m = M(sh['v'], sh['f'], sh['uv'], sh['W'], 'hani_shoe', unwrap=True)
    m.v = m.v + vnormals(m.v, m.f) * .0015
    ch.add(clip(m, lambda v: .172 - v[:, 1]))

    # ---------------- hair
    h = ch.hair
    hairline = [(-180, -44), (-150, -43), (-125, -30), (-100, 2), (-80, 12), (-55, 32), (-25, 47), (0, 49), (25, 47), (55, 32), (80, 12), (100, 2), (125, -30), (150, -43)]
    h.cap(hairline, .005)
    tie = H.at(180, 47, .020)[0]
    # combed-back locks to the tie
    for ph, th in [(-62, 34), (-78, 22), (-95, 6), (-110, -14), (-128, -34), (-145, -43), (-163, -45), (180, -45), (163, -45), (145, -43), (128, -34), (110, -14), (95, 6), (78, 22), (62, 34)]:
        p = H.flow((ph, th), (180 if ph > 0 else -180, 50), 7, (.004, .016), .006)
        h.lock(np.vstack([p, tie[None]]), .023, .34, 'tied', 9, t_range=(.42, .05), head_w=1)
    for ph in (-46, -28, -10, 10, 28, 46):
        p = H.flow((ph, 50 - abs(ph) * .10), (178 if ph > 0 else -178, 58), 9, (.010, .018), .012)
        h.lock(np.vstack([p, tie[None]]), .027, .36, 'tied', 11, t_range=(.40, .05))
    # ponytail
    tl = [tie, tie + [0, .045, .055], tie + [0, .015, .125], tie + [0, -.13, .165], tie + [0, -.32, .150], tie + [0, -.52, .165]]
    pc = rig.chain('pony', 'Head', spline(tl, 6), stiffness=.55, drag=.35, gravity=.55, collide='back')
    rng = np.random.RandomState(4)
    for i in range(17):
        a = i * 2.39996
        r = np.sqrt((i + .5) / 17)
        o = np.array([np.cos(a), .0, np.sin(a)]) * r
        k = [0, .024, .040, .056, .060, .030]
        ln = 1 - .30 * r * rng.rand()
        q = [np.array(t) + o * kk + [0, np.sin(a) * r * .012 * (j in (1, 2)), 0] for j, (t, kk) in enumerate(zip(tl, k))]
        q = spline(q, 24)[:int(24 * ln)]
        q[-5:] += np.outer(np.linspace(0, 1, 5)**2, [o[0] * .05, .0, o[2] * .04 + .01])
        h.lock(q[::3] if len(q) % 3 else q[::3], rng.uniform(.020, .030), .5, 'tail', 15, chain=pc, clen=ln, up=nz(o + [0, .2, .35]), nblend=.25)
    # fringe, swept from a parting on her left
    h.fringe([(4, 70, -30, 40, -52, 1.468, .024), (22, 72, 36, 42, 50, 1.474, .023), (7, 73, -18, 43, -34, 1.489, .023), (19, 74, 23, 46, 31, 1.497, .021),
              (10, 74, -6, 45, -17, 1.500, .021), (12, 75, 3, 45, -4, 1.482, .017), (15, 75, 13, 47, 16, 1.508, .012)])
    h.fringe([(11, 75, -2, 48, -9, 1.512, .009), (17, 75, 28, 47, 40, 1.505, .010), (6, 73, -25, 44, -43, 1.500, .010)], lift=.021, tuck=.014)
    # face-framing locks
    for sg in (-1, 1):
        ph = 62 * -sg
        p = H.flow((ph * .75, 70), (ph, 22), 5, (.012, .014), .004)
        a0 = p[-1]
        q = [a0 + [sg * .010, -.045, -.004], a0 + [sg * .014, -.100, -.004], a0 + [sg * .006, -.165, -.012], a0 + [sg * .012, -.225, -.022]]
        ids = rig.chain('sideL' if sg < 0 else 'sideR', 'Head', [a0, q[1], q[2], q[3]], stiffness=.8, drag=.4, gravity=.4)
        h.lock(np.vstack([p, q]), .018, .40, 'long', 16, chain=ids, t0=.42, nblend=.5)
        p = H.flow((ph * .8, 66), (ph * 1.22, 16), 5, (.010, .012), .004)
        a0 = p[-1]
        q = [a0 + [sg * .006, -.04, 0], a0 + [sg * .010, -.09, -.006], a0 + [sg * .002, -.135, -.014]]
        h.lock(np.vstack([p, q]), .013, .40, 'long', 13, chain=ids, t0=.5, clen=.55, nblend=.5)
        # thin baby hair
        p = H.flow((ph * .35, 72), (ph * .62, 36), 4, (.013, .016), .003)
        q = [p[-1] + [sg * .010, -.045, -.010], p[-1] + [sg * .004, -.085, -.006]]
        h.lock(np.vstack([p, q]), .007, .5, 'long', 11, nblend=.6)
    # daenggi bow on the tie
    ch.add(bow(tie + [0, -.004, .012], (1, 0, 0), (0, .25, 1), .088, .046, 'hani_ribbon', droop=.012, tilt=.10, end=0., share='bow'), bone='Head')
    for sx in (-1, 1):
        path = [tie + [sx * .004, 0, .020], tie + [sx * .030, -.02, .060], tie + [sx * .050, -.16, .100], tie + [sx * .060, -.34, .095]]
        ch.add(hang(rig, 'daenggi' + ('L' if sx < 0 else 'R'), 'Head', path, np.interp(np.linspace(0, 1, 14), [0, .2, .85, 1], [.018, .034, .038, .030]), 4, (0, .1, 1), 'hani_ribbon', spring=dict(stiffness=.5, drag=.35, gravity=.7), share='gor'))
    ch.add(sphere(tie + [0, .004, .016], .017, 12, 8, 'plain', (1.1, 1, .8), col=RED), bone='Head')
    # kite-shaped hairpin on the left
    pin = H.at(52, 34, .024)[0]
    out_n = nz(pin - H.c)
    R = np.stack([nz(np.cross([0, 1, 0], out_n)), np.cross(out_n, nz(np.cross([0, 1, 0], out_n))), out_n], 1)
    ch.add(extrude_poly([(-.017, .022), (.017, .022), (.017, -.022), (-.017, -.022)], .006, .2, paint='metal', col='#f3cf7a').xform(R=rot(out_n, 18) @ R, t=pin), bone='Head')
    ch.add(disc(pin + out_n * .003, out_n, .0085, 12, .004, 'jade_gem'), bone='Head')

    ir = iris(256, '#12343a', '#2f8f7c', '#a9e8a0', '#0b1c22', '#0d1a20', '#f6ffb8', seed=3)
    ch.finish(out, ir, dict(root='#0f131c', mid='#16252f', tip='#2b6a68', shine='#6690a0', dark=np.array([.50, .52, .62])), gloss='#8fe3d2')


if __name__ == '__main__':
    import sys
    make(sys.argv[1])
