"""무진 — 토(흙)의 기운, 큰붓. 마고봉의 기록관. 검은 갓과 크림빛 심의, 황토색 답호, 호박 갓끈."""
import numpy as np
from build import Char
from mesh import *
from garment import *
from paint import painter, C, cloth, over, band, gold, shade_ao, edge_lines, strokes, gild, pat_fret, pat_rhomb, pat_cloud, pat_flower, vnoise, fbm, ridge, aa, tile
from face import iris
from characters.common import *
from embroidery import Sheet, inkhills, pine, sundisc, swallow

CREAM, INK, OCHRE, OCHRE_D, AMBER, MOSS = '#f3ead8', '#272228', '#b9813a', '#7c4f22', '#f0a63a', '#5d6b45'


def mount(x, y, w=.11, h=.05):
    """layered mountain line work"""
    out = np.zeros_like(x)
    for k, (a, f, o) in enumerate(((1., 1., 0.), (.72, 1.7, .3), (.45, 2.6, .62))):
        u = (x / w * f + o) % 1
        top = h * a * (1 - np.abs(u - .5) * 2) ** .8 + .003 * np.sin(x / w * 40 + k)
        out = np.maximum(out, aa(np.abs(y - top) - .0009, .0005))
        for q in (.25, .5, .75):
            out = np.maximum(out, .55 * aa(np.abs(y - top * q) - .0006, .0005) * (np.abs(u - .5) > .10))
    return out


@painter
def mj_robe(c):
    x, y, z = c.p.T
    r = cloth(c, CREAM, folds=0, ao=.5, seed=2)
    r = lerp(r, r * C('#dcc9ae'), (smooth(1.35, 1.1, y) * .45)[:, None])
    q = ridge(x * 8 + z * 5, y * 6, 3, 8)
    return r * (1 - .12 * smooth(.80, .97, q))[:, None]


@painter
def mj_collar(c):
    r = cloth(c, INK, folds=0, ao=.45)
    s, w = c.s * c.dim[0], c.dim[0]
    r = over(r, '#fffaf0', smooth(.0070, .0063, s))
    g = band(s, .0092, .0102, .0003) + band(s, w - .0030, w - .0019, .0003)
    return gild(r, c, g)


@painter
def mj_sleeve(c):
    r = cloth(c, CREAM, folds=0, ao=.55, seed=5)
    r = strokes(c, r, 12, 3, (.2, .8, .25, .85), (40, 95), (.08, .18), (.004, .010), .26)
    r = strokes(c, r, 8, 4, (0, 1, .02, .2), (70, 110), (.04, .08), (.003, .006), .20)
    y = c.dim[1] - c.y
    W = c.dim[0]
    sh = Sheet(c.x, y)
    for q in (.27, .77):
        sundisc(sh, W * q, .165, .017)
    inkhills(sh, .185, .040, W, ('#b9c0bd', '#8c9a98', '#5f716f'), 3)
    for q in (.02, .52):
        pine(sh, W * q, .052, .105, 1 if q < .5 else -1)
    r = sh.on(r)
    r = over(r, INK, smooth(.040, .0393, y))
    g = band(y, .0405, .0424, .0004) + band(y, .0340, .0353, .0004) + pat_fret(c.x, y - .009, .019) * (y > .009) * (y < .028)
    g = np.where(y < .043, np.clip(g, 0, 1), sh.g)
    return gild(r, c, g)


@painter
def mj_skirt(c):
    y = c.dim[1] - c.y
    r = cloth(c, CREAM, grad=('#d9c3a0', .5, 1.2), folds=0, ao=.5, seed=7)
    r = strokes(c, r, 34, 5, (0, 1, .0, .85), (84, 96), (.16, .40), (.005, .014), .26)
    # his own brush went over the robe: mountains in mist, old pines, a red sun
    W = c.dim[0]
    sh = Sheet(c.x, y)
    for q in (.10, .43, .77):
        sundisc(sh, W * q, .335, .030)
    inkhills(sh, .400, .060, W / 2, ('#c3cac6', '#9aa8a5', '#708482', '#48605f'), 1)
    for i, q in enumerate((.04, .21, .37, .55, .70, .88)):
        pine(sh, W * q, .066, .150 + .035 * (i % 2), 1 if i % 2 else -1)
    r = sh.on(r)
    r = over(r, INK, smooth(.062, .0612, y))
    g = band(y, .0625, .0646, .0004) + band(y, .0060, .0077, .0004) + band(y, .0545, .0558, .0004) + pat_cloud(c.x, y - .030, .070, lw=.0012) * band(y, .010, .052)
    g = np.where(y < .066, np.clip(g, 0, 1), sh.g)
    return gild(r, c, g)


@painter
def mj_vest(c):
    x, y, z = c.p.T
    r = cloth(c, OCHRE, folds=0, ao=.5, seed=3)
    r = lerp(r, C('#cf9a4d'), (smooth(1.20, 1.42, y) * .4)[:, None])
    r = over(r, '#e3b76c', pat_flower(x + .5, y, .052, .0125, 4, .5) * .42)
    q = ridge(x * 8 + z * 5, y * 6, 3, 8)
    return r * (1 - .18 * smooth(.82, .97, q))[:, None]


@painter
def mj_panel(c):
    y = c.dim[1] - c.y
    r = cloth(c, OCHRE, grad=(OCHRE_D, .35, 1.1), folds=0, ao=.5, seed=3)
    r = strokes(c, r, 9, 7, (.05, .95, .0, .9), (82, 98), (.12, .30), (.004, .010), .32, wrap=False)
    r = over(r, '#e3b76c', pat_flower(c.x, c.y, .052, .0125, 4, .5) * .42 * smooth(.17, .20, y))
    e = np.minimum(np.minimum(c.x, c.dim[0] - c.x), y)
    r = over(r, INK, smooth(.0165, .0160, e))
    m = mount(c.x, y - .018, .12, .085)
    g = m * (e > .018) + band(e, .0166, .0182, .0004) + band(e, .0040, .0050, .0003)
    return gild(r, c, g)


@painter
def mj_trim(c):
    r = cloth(c, INK, folds=0, ao=.45)
    w, q = c.dim[0], c.x
    g = band(q, .0018, .0030, .0003) + band(q, w - .0030, w - .0018, .0003) + pat_rhomb(c.y, q - w / 2 + .0075, .015, .0009) * (np.abs(q - w / 2) < .0075)
    return gild(r, c, g)


@painter
def mj_sash(c):
    r = cloth(c, INK, folds=0, ao=.45, seed=4)
    r = strokes(c, r, 12, 5, (0, 1, .1, .9), (-8, 8), (.06, .14), (.0015, .004), .25)
    d = np.minimum(c.y, c.dim[1] - c.y)
    r = over(r, '#fffaf0', smooth(.0038, .0033, d))
    return gild(r, c, band(d, .0042, .0052, .0003))


@painter
def mj_hang(c):
    y = c.dim[1] - c.y
    r = cloth(c, '#fbf4e6', folds=0, ao=.4, seed=6)
    r = strokes(c, r, 7, 6, (.2, .8, .0, .9), (82, 98), (.05, .12), (.0015, .004), .22, wrap=False)
    d = np.minimum(np.minimum(c.x, c.dim[0] - c.x), y)
    r = over(r, INK, smooth(.0100, .0095, d))
    return gild(r, c, band(d, .0104, .0116, .0003))


@painter
def mj_gat(c, brim=False):
    """horsehair and bamboo weave"""
    r = np.tile(C('#1e1a20'), (len(c.s), 1))
    a = np.abs(((c.s * (150 if brim else 64)) % 1) - .5) * 2
    b = np.abs(((c.t * (26 if brim else 30)) % 1) - .5) * 2
    k = np.maximum(smooth(.55, .95, a), smooth(.6, .95, b))
    r = lerp(r, C('#4d434c'), (k * .55)[:, None])
    if brim:
        r = over(r, '#0f0c10', smooth(.955, .965, c.t))
    return shade_ao(c, r, .35), .18


@painter
def mj_gatband(c):
    r = cloth(c, '#17131a', folds=0, ao=.4)
    d = np.minimum(c.y, c.dim[1] - c.y)
    return gild(r, c, band(d, .0016, .0030, .0004))


@painter
def bead(c, col=AMBER, dark='#a14e12', mask=.35):
    n = c.n[:, 1] * .5 + .5
    r = lerp(C(dark), C(col), smooth(.1, .85, n)[:, None])
    return over(r, '#fff3cf', smooth(.76, .84, n) * .9), mask


@painter
def mj_boot(c, sole=.030):
    y = c.p[:, 1]
    r = np.tile(C('#2a252b'), (len(y), 1)) * (.88 + .22 * fbm(c.p[:, 2] * 90, y * 90 + c.p[:, 0] * 60, 3, 3))[:, None]
    z = c.p[:, 2]
    r = lerp(r, np.tile(C('#f1e8d8'), (len(y), 1)), smooth(sole + .001, sole - .001, y)[:, None])
    toe = smooth(-.100, -.103, z - .10 * (y - .05)) * (y > sole)
    r = over(r, '#f3ead8', toe)
    g = np.clip(band(z - .10 * (y - .05), -.1025, -.0995, .0004) * (y > sole) + band(y, sole, sole + .0022, .0004), 0, 1)
    return gild(shade_ao(c, r, .5), c, g, .2)


@painter
def mj_book(c, kind='cover'):
    if kind == 'page':
        r = np.tile(C('#f4e8cf'), (len(c.s), 1))
        q = np.abs(((c.t * 16) % 1) - .5) * 2
        return shade_ao(c, r * (1 - .16 * smooth(.5, 1, q))[:, None], .4), 0.
    r = cloth(c, '#35507a', folds=0, ao=.4, weave=.06)
    s, t = c.s, c.t
    r = over(r, '#f4ead6', (np.abs(s - .70) < .075) * (np.abs(t - .34) < .22))
    for k in range(4):
        r = over(r, INK, aa(np.maximum(np.abs(s - .70) - .030, np.abs(t - .19 - k * .098) - .028), .008) * .85)
    x = s
    st = band(x, .115, .135, .004) + sum(aa(np.maximum(x - .125, np.abs(t - q) - .006), .003) for q in (.1, .3, .5, .7, .9))
    return over(r, '#f6efe2', np.clip(st, 0, 1)), 0.


def box(w, h, d, paint, **kw):
    return extrude_poly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], d, .02, paint=paint, **kw)


def wide_sleeve(ch, S, xs, off, drop, paint, share, seg=24, at=(.34, .45, .55), joints=3, **kw):
    """hanging sleeve: the part below the arm swings on spring chains so it falls toward the ground in every pose"""
    B, rig = ch.body, ch.rig
    m = B.sleeve(S, xs, off, seg, drop=drop, paint=paint, share=share, **kw)
    B.skin_to(m, S + 'arm', smooth_it=2)
    sg = -1 if S == 'L' else 1
    side = 'Left' if S == 'L' else 'Right'
    ids = []
    for i, x in enumerate(at):
        c = B.arm_axis(x, S + 'arm')
        d = np.interp(x, xs, drop) + .03
        ids.append(rig.chain(f'slv{S}{i}', side + 'LowerArm', [c + [0, -.02, 0], c + [0, -.02 - d * .5, 0], c + [0, -.02 - d, 0]], stiffness=.25, drag=.5, gravity=1.2))
    W0 = rig.pad(m.W)
    ax = np.abs(m.v[:, 0])
    cy = np.array([B.arm_axis(x, S + 'arm')[1] for x in ax])
    d = np.interp(ax, xs, drop) + .03
    h = np.clip((cy - .035 - m.v[:, 1]) / np.maximum(d, .02), 0, 1)
    k = smooth(.02, .45, h) * smooth(.24, .36, ax)
    x = np.clip(np.interp(ax, at, np.arange(len(at))), 0, len(at) - 1)
    W = np.zeros((len(m.v), len(rig.names)))
    for i in range(len(at)):
        w = np.clip(1 - np.abs(x - i), 0, 1)
        W += chain_w(rig, ids[i], np.clip(h, 0, 1), side + 'LowerArm') * w[:, None]
    m.W = W0 * (1 - k[:, None]) + W * k[:, None]
    ch.add(m)
    return m


def make(out):
    ch = Char('mujin', 'Male', long=True, skin='#f8dcc4', seed=41,
              face=dict(skin='#f8dcc4', brow='#3a2a22', lash='#2b2022', eye_h=.96, eye_w=1.03, eye_tilt=-1., jaw=.955, blush_k=.20, blush='#eca08a', lip='#d98c7e', lip_k=.3, fringe=.36, white_sh='#b5aab2'))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.32)
    ch.skin_area(['Lhand', 'Rhand'])
    ch.skin_area(['skull'], lambda v: 1.66 - v[:, 1])
    ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .50)

    # ---------------- simui robe
    def neck(v):
        x, y, z = v.T
        w = np.interp(y, [1.335, 1.38, 1.44, 1.50], [0, .026, .054, .064])
        front = np.where(y > 1.335, np.abs(x) - w, 1)
        col = np.hypot(x, z - .006) - np.interp(y, [1.44, 1.48], [.03, .070])
        op = np.where(z < -.005, np.minimum(front, np.where(y > 1.44, col, 1)), np.where(y > 1.45, col, 1))
        return np.minimum(y - 1.05, op)
    top = B.shell(TOP, under(neck, .135), off=.0085, it=6, paint='mj_robe')
    ch.add(tuck(top, 1.32), *TOP)
    tt = Bvh(top.v, top.f)
    left = [(0, 1.488, .056), (-.048, 1.482, .036), (-.068, 1.462, -.004), (-.058, 1.425, -.050), (-.030, 1.365, -.092), (.006, 1.305, -.116), (.048, 1.23, -.118), (.080, 1.16, -.095)]
    right = [(-p[0], p[1], p[2]) for p in left[:-2]]
    c2 = surf_ribbon(right, tt, .034, .0018, 30, .003, 'mj_collar', share='col')
    c1 = surf_ribbon(left, tt, .034, .0048, 38, .003, 'mj_collar', share='col')
    c2.st[:, 0] = 1 - c2.st[:, 0]
    ch.add([c2, c1], 'torso')
    xs = np.array([.082, .10, .13, .17, .21, .25, .29, .33, .37, .41, .45, .49, .53, .555, .562])
    off = [.008, .011, .015, .018, .021, .024, .028, .031, .033, .034, .034, .034, .034, .034, .026]
    dr = np.array([0, 0, .003, .010, .024, .046, .074, .106, .138, .166, .188, .204, .214, .218, .214])
    for S in 'LR':
        sl = wide_sleeve(ch, S, xs, off, dr, 'mj_sleeve', 'slv')
        ch.add(lining(clip(sl, lambda v: np.abs(v[:, 0]) - .40), .004, 'plain', col='#e6d6ba', size=(64, 64)))
        ch.add(B.sleeve(S, [.50, .51, .54, .57, .595, .605], [.003, .0065, .0055, .005, .0055, .003], 16, paint='mj_guard', share='grd'), S + 'arm')

    # ---------------- long skirt of the robe
    ys = [1.13, 1.10, 1.05, .98, .90, .80, .69, .58, .47, .36, .27, .20, .175]
    fl = np.array([0, .004, .014, .028, .042, .058, .076, .094, .112, .130, .144, .154, .157])
    sk = skirt(B.ring_y(1.13, 72, .012, convex=1.), ys, fl, paint='mj_skirt', wave=.030, front=lambda s: 1 - .045 * np.exp(-((s - .5) / .12) ** 2))
    ring_chains(rig, 'robe', 'Hips', sk, 8, 4, legs=.66, calf=.55, span=.30, top=.10, stiffness=1.0, drag=.5, gravity=.6, collide='legs')
    ch.add(sk)
    ch.add(lining(sk, .003, 'plain', col='#cdb48c', size=(64, 64)))

    # ---------------- ochre dapho
    def vest(v):
        x, y, z = v.T
        ax = np.abs(x)
        w = np.interp(y, [1.05, 1.15, 1.30, 1.44, 1.50], [.060, .060, .076, .092, .094])
        f = np.where(z < .0, ax - w, 1)
        col = np.hypot(x, z - .006) - np.interp(y, [1.42, 1.47], [.03, .092])
        arm = np.interp(y, [1.20, 1.28, 1.36, 1.46], [.30, .152, .146, .142]) - ax
        return np.minimum.reduce([y - 1.10, f, np.where(y > 1.42, col, 1), arm])
    vs = B.shell(['torso'], vest, off=.0175, it=7, fat=lambda v: .004 * smooth(1.2, 1.08, v[:, 1]), paint='mj_vest')
    ch.add(vs, 'torso')
    ch.add(lining(vs, .0035, 'plain', col=OCHRE_D, size=(64, 64)))
    vt = Bvh(vs.v, vs.f)
    for sg in (-1, 1):
        e = [(0, 1.475, .072), (sg * .057, 1.468, .052), (sg * .096, 1.448, .0), (sg * .092, 1.40, -.062), (sg * .080, 1.31, -.100), (sg * .066, 1.18, -.120), (sg * .066, 1.105, -.120)]
        ch.add(surf_ribbon(e, vt, .022, .0012, 34, .003, 'mj_trim', share='trm'), 'torso')
    for s0, s1, sh in ((.435, .285, 'pnf'), (.565, .715, 'pnf'), (-.225, .225, None)):      # they lie on the robe and move with it
        pn = overskirt(sk, s0, s1, off=.006, paint='mj_panel', y1=.345, **(dict(share=sh) if sh else {}))
        ch.add(pn)
        ch.add(lining(pn, .002, 'plain', col=OCHRE_D, size=(48, 48)))

    # ---------------- sash, hanging ends, cord with tassels
    sash = np.array([B.ring_y(y, 44, o, convex=1.) for y, o in ((1.172, .0190), (1.166, .0245), (1.145, .0265), (1.122, .0275), (1.106, .0270), (1.100, .0210))])
    ch.add(loft(sash, True, 'mj_sash', flip=True), 'torso')
    zf = B.ring_y(1.13, 48, .031, convex=1.)[24, 2]
    kn = np.array([0, 1.137, zf])
    ch.add(bow(kn, (1, 0, 0), (0, 0, -1), .070, .036, 'mj_hang', droop=.012, tilt=.06, share='bow'), 'torso')
    ch.add(sphere(kn + [0, 0, -.006], .013, 10, 8, 'plain', (1, 1.2, .7), col=INK), 'torso')
    for i, sx in enumerate((-.020, .020)):
        path = [kn + [sx * .6, -.006, -.002], kn + [sx, -.12, -.022], kn + [sx * 1.3, -.36, -.048], kn + [sx * 1.5, -.62, -.080]]
        ch.add(hang(rig, f'dae{i}', 'Hips', path, .042, 4, (0, 0, -1), 'mj_hang', spring=dict(stiffness=.6, drag=.45, gravity=.8, collide='legs'), share='dae', n=16))
    for i, (sx, L) in enumerate(((-.050, .30), (.048, .25))):
        q = B.ring_y(1.13, 96, .035, convex=1.)[48 + int(sx * 160)]
        T = L + .10
        ids = rig.chain(f'cord{i}', 'Hips', [q, q + [0, -L * .4, -.018], q + [0, -L, -.034], q + [0, -T, -.040]], stiffness=.5, drag=.4, gravity=.9, collide='legs')
        put_chain(ch, ids, tube(spline([q + [0, .012, .004], q, q + [0, -L * .4, -.018], q + [0, -L, -.034]], 14), .0050, 7, paint='rope', turns=22, col='#e8cf8e', dark='#5d6b45', share='crd'), q, T, 'Hips')
        for dy, r_ in ((-L * .52, .0105), (-L, .0115)):
            put_chain(ch, ids, sphere(q + [0, dy, -.021 if dy > -L * .8 else -.034], r_, 10, 7, 'bead', share='bd'), q, T, 'Hips')
        an = np.linspace(0, 2 * np.pi, 10, endpoint=False)
        b0 = q + [0, -L - .008, -.034]
        R = np.stack([np.stack([k * np.cos(an), np.full(10, -yy), k * np.sin(an)], 1) for k, yy in zip((.005, .012, .014, .017), (0, .012, .035, .085))]) + b0
        put_chain(ch, ids, orient_out(loft(R, True, 'tassel', col=MOSS, deep='#2f3a26'), np.array([b0, b0 + [0, -.08, 0]])), q, T, 'Hips')

    # ---------------- book and brush case on the left hip
    Rb = rot([0, 1, 0], 78) @ rot([0, 0, 1], 8)
    o = np.array([-.178, 1.005, -.005])
    for z, th in ((0, .020),):
        ch.add(box(.096, .136, th, 'mj_book', kind='page').xform(R=Rb, t=o), bone='Hips')
    for z in (-.0115, .0115):
        ch.add(box(.104, .146, .0045, 'mj_book').xform(t=[0, 0, z]).xform(R=Rb, t=o), bone='Hips')
    P = [(-.160, 1.128, -.028), (-.172, 1.09, -.03), (-.180, 1.075, -.022)]
    ch.add(tube(spline(P, 6), .0036, 6, paint='rope', turns=8, col='#e8cf8e', dark='#5d6b45'), bone='Hips')
    P = [(-.158, 1.125, .030), (-.172, 1.09, .024), (-.182, 1.075, .014)]
    ch.add(tube(spline(P, 6), .0036, 6, paint='rope', turns=8, col='#e8cf8e', dark='#5d6b45'), bone='Hips')

    # ---------------- white trousers (below the hem), shoes
    for S, sd in (('L', 0), ('R', 2)):
        ch.add(baggy(ch, S, [.93, .86, .78, .70, .62, .54, .46, .38, .30, .24, .20, .175, .160, .150], [.004, .008, .012, .016, .018, .020, .022, .024, .025, .024, .018, .010, .013, .006], 18, .004, 5, sd, 'plain', col='#f6efe2', share='trs', grad=('#d8c7ae', .5, 1.2)), S + 'leg', smooth_w=2)
        ch.add(B.leg_tube(S, [.185, .16, .12, .085], [.006, .0045, .004, .004], 16, 'plain', share='sock', col='#fbf6ec'), S + 'leg', S + 'foot')
    sh = ch.base.body['Shoes_CLOTH']
    m = M(sh['v'], sh['f'], sh['uv'], sh['W'], 'mj_boot', unwrap=True)
    m.v = m.v + vnormals(m.v, m.f) * .0025
    ch.add(m)

    # ---------------- hair
    h = ch.hair
    line = [(-180, -40), (-150, -38), (-125, -26), (-100, 2), (-80, 12), (-55, 33), (-25, 47), (0, 49), (25, 47), (55, 33), (80, 12), (100, 2), (125, -26), (150, -38)]
    h.cap(line, .006)
    tie = H.at(180, -34, .030)[0]
    for ph, th in [(-70, 26), (-88, 10), (-105, -4), (-122, -22), (-140, -34), (-160, -40), (180, -41), (160, -40), (140, -34), (122, -22), (105, -4), (88, 10), (70, 26)]:
        p = H.flow((ph * .9, max(th + 30, 10)), (180 if ph > 0 else -180, -26), 8, (.010, .020), .008)
        h.lock(np.vstack([p, tie[None]]), .024, .34, 'tied', 10, t_range=(.05, .45), head_w=1)
    for ph in (-52, -30, -10, 10, 30, 52, 75, -75):
        p = H.flow((ph, 66), (178 if ph > 0 else -178, -8), 10, (.010, .020), .010)
        h.lock(np.vstack([p, tie[None]]), .029, .34, 'tied', 12, t_range=(.05, .45))
    tl = [tie, tie + [0, -.03, .030], tie + [.004, -.13, .055], tie + [-.004, -.26, .055], tie + [.004, -.42, .065]]
    pc = rig.chain('pony', 'Head', spline(tl, 5), stiffness=.6, drag=.4, gravity=.6, collide='back')
    rng = np.random.RandomState(4)
    for i in range(9):
        a = i * 2.39996
        r = np.sqrt((i + .5) / 9)
        o_ = np.array([np.cos(a), 0, np.sin(a) * .7]) * r
        k = [0, .018, .030, .030, .010]
        q = np.array([np.array(t) + o_ * kk for t, kk in zip(tl, k)])
        q[-1, 1] += rng.uniform(0, .07)
        h.lock(q, rng.uniform(.018, .024), .5, 'tail', 14, chain=pc, up=nz(o_ + [0, .1, .35]), nblend=.25)
    ch.add(tube([tie + [0, .010, .006], tie + [0, -.022, .024]], .0145, 10, paint='plain', col=INK), bone='Head')
    ch.add(tube([tie + [0, .000, .012], tie + [0, -.012, .018]], .0160, 10, paint='metal'), bone='Head')
    for sg in (-1, 1):
        p = H.flow((sg * 44, 70), (sg * 66, 20), 5, (.012, .015), .006)
        e = p[-1]
        q = [e + [-sg * .006, -.05, -.004], e + [-sg * .010, -.115, -.006], e + [-sg * .002, -.170, -.012]]
        ids = rig.chain('sideL' if sg > 0 else 'sideR', 'Head', [e] + q, stiffness=.9, drag=.4, gravity=.4)
        h.lock(np.vstack([p, q]), .016, .42, 'long', 14, chain=ids, t0=.42, nblend=.5)
    h.fringe([(6, 72, -10, 42, -18, 1.612, .022), (8, 73, 10, 44, 20, 1.606, .021), (10, 72, 30, 41, 42, 1.600, .022), (2, 72, -30, 41, -42, 1.608, .022), (12, 70, 46, 37, 58, 1.584, .019), (0, 70, -46, 37, -58, 1.590, .019)], lift=.018, tuck=.011)
    h.fringe([(8, 75, 2, 46, 3, 1.634, .012), (9, 75, 20, 46, 31, 1.628, .012), (5, 75, -20, 45, -30, 1.630, .012)], lift=.023, tuck=.015)

    # ---------------- gat
    g0 = np.array([0, 1.750, .016])
    tl_ = rot([1, 0, 0], -7)
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    def ringg(r, y):
        return (np.stack([np.sin(a) * r, np.full(48, y), np.cos(a) * r * 1.03], 1)) @ tl_.T + g0
    cr = orient_out(loft(np.array([ringg(r, y) for r, y in ((.0, .126), (.052, .126), (.062, .122), (.064, .115), (.071, .06), (.079, .0))]), True, 'mj_gat'), np.array([g0 + [0, y, 0] for y in (0, .03, .06, .09)]))
    ch.add(cr, bone='Head')
    bt = ch.add(loft(np.array([ringg(r, y) for r, y in ((.077, .004), (.115, .006), (.155, .003), (.195, -.004), (.225, -.014), (.232, -.018))]), True, 'mj_gat', brim=True), bone='Head')
    c_ = np.cross(bt.v[bt.f[:, 1]] - bt.v[bt.f[:, 0]], bt.v[bt.f[:, 2]] - bt.v[bt.f[:, 0]])
    if c_[:, 1].sum() < 0:
        bt.f = bt.f[:, ::-1]
        bt.normals()
    ch.add(lining(bt, .003, 'mj_gat', brim=True, size=(256, 128)), bone='Head')
    ch.add(tube(np.vstack([ringg(.232, -.018), ringg(.232, -.018)[:1]]), .0032, 6, paint='plain', col='#120f13', cap=False), bone='Head')
    ch.add(orient_out(loft(np.array([ringg(r, y) for r, y in ((.0755, .036), (.0785, .034), (.0815, .008), (.079, .005))]), True, 'mj_gatband'), np.array([g0])), bone='Head')
    for p in h.parts:                     # the brim presses the hair down
        q = (p.v - g0) @ tl_
        r = np.hypot(q[:, 0], q[:, 2] / 1.03)
        lim = np.interp(r, [.077, .115, .155, .195, .225], [.004, .006, .003, -.004, -.014]) - .0055
        q[:, 1] = np.where(r > .064, np.minimum(q[:, 1], lim), q[:, 1])
        p.v = q @ tl_.T + g0
    # amber bead strap: hangs from the brim to the chest
    s0, s1 = ringg(.110, .002)[36], ringg(.110, .002)[12]
    low = np.array([0, 1.395, -.150])
    path = [s0, s0 + [.004, -.10, -.010], (-.070, 1.50, -.095), (-.036, 1.42, -.140), low, (.036, 1.42, -.140), (.070, 1.50, -.095), s1 + [-.004, -.10, -.010], s1]
    P = spline(path, 72)
    ids = rig.chain('gatkkeun', 'Head', [(0, 1.60, -.085), (0, 1.52, -.110), (0, 1.45, -.135), tuple(low)], stiffness=1.2, drag=.5, gravity=.5)
    def strapw(m):
        t = np.clip((1.60 - m.v[:, 1]) / (1.60 - 1.395), 0, 1)
        m.W = chain_w(rig, ids, t, 'Head')
        ch.add(m)
    strapw(tube(P, .0016, 4, paint='plain', col='#2a1d14', cap=False))
    nb = 38
    Q = spline(path, nb)
    for i in range(1, nb - 1):
        big = i % 6 == 3
        strapw(sphere(Q[i], .0082 if big else .0056, 8, 5, 'bead', share='bd2' if big else 'bd3', **({} if big else dict(col='#4a2f22', dark='#1a0f0c'))))

    # ---------------- round spectacles
    ey = ch.base.face['EyeIris_EYE']['v']
    for sg in (-1, 1):
        q = ey[np.sign(ey[:, 0]) == sg]
        c = (q.min(0) + q.max(0)) / 2
        n = nz(np.array([sg * .16, .02, -1.]))
        u = nz(np.cross([0, 1, 0], n))
        w = np.cross(n, u)
        th = np.linspace(0, 2 * np.pi, 29)
        cc = np.array([sg * .0425, c[1] - .003, c[2] - .022])
        P = cc + u * np.cos(th)[:, None] * .0285 + w * np.sin(th)[:, None] * .0260
        ch.add(tube(P, .0013, 5, paint='metal', cap=False, share='gls'), bone='Head')
        e = cc + u * (.0285 if (u * sg)[0] > 0 else -.0285)
        ch.add(tube(spline([e, e + [sg * .012, .002, .030], (sg * .092, c[1] + .004, .015)], 8), .0013, 5, paint='metal', share='gls'), bone='Head')
    c = np.array([0, ey[:, 1].mean() + .001, ey[:, 2].min() - .030])
    ch.add(tube(spline([c + [-.0145, -.002, .004], c + [0, .003, 0], c + [.0145, -.002, .004]], 8), .0013, 5, paint='metal', share='gls'), bone='Head')

    ir = iris(256, '#3d2411', '#a5702e', '#f3d27a', '#22130c', '#2c1a12', '#fff2b8', seed=15)
    ch.finish(out, ir, dict(root='#241a17', mid='#3f2c22', tip='#7a5436', shine='#b9987a', dark=np.array([.58, .54, .54]), mid_at=.5, tip_at=1.05), gloss='#dcb88e')


@painter
def mj_guard(c):
    r = np.tile(C('#6a4a30'), (len(c.s), 1)) * (.88 + .22 * fbm(c.x * 80, c.y * 80, 3, 11))[:, None]
    d = np.minimum(c.y, c.dim[1] - c.y)
    lace = np.minimum(np.abs(((c.y / .018) % 1) * .10 - np.abs(c.s - .25)), 9)
    r = over(r, '#efe0c2', aa(lace - .004, .002) * (np.abs(c.s - .25) < .10) * (d > .008))
    g = band(d, .0040, .0056, .0003)
    return gild(shade_ao(c, r, .45), c, g, .25)


if __name__ == '__main__':
    import sys
    make(sys.argv[1])
