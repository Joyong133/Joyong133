"""설하 — 수(물)의 기운, 각궁. 달못을 지키는 학의 무사. 흰빛에서 남빛으로 물드는 철릭, 아얌, 긴 생머리."""
import numpy as np
from build import Char
from mesh import *
from garment import *
from paint import painter, C, cloth, over, band, gold, shade_ao, edge_lines, strokes, gild, pat_cloud, pat_wave, pat_star, pat_flower, pat_fret, vnoise, fbm, ridge, aa, tile
from face import iris
from characters.common import *
from embroidery import Sheet, flake

SNOW, NAVY, NAVY_D, ICE, AQUA, SILVER, RED = '#f2f5fb', '#25325f', '#161d3f', '#a9cdea', '#5fb6d6', '#cfd8e6', '#c93a4c'


def silver(rgb, c, g, mask=0.):
    g = np.clip(g, 0, 1)
    c.thread = g if c.thread is None else np.maximum(c.thread, g)
    col = np.array([.90, .95, 1.0]) * (.88 + .18 * vnoise(c.x * 420, c.y * 420, 5))[:, None]
    return lerp(rgb, col, (g * .95)[:, None]), np.maximum(g * .25, mask)


def crane(x, y, cx, cy, s, flip=1, rot_=0.):
    """flying crane silhouette; returns body, dark, red coverage"""
    a = np.radians(rot_)
    u, v = (x - cx) * flip / s, (y - cy) / s
    u, v = u * np.cos(a) + v * np.sin(a), v * np.cos(a) - u * np.sin(a)
    w = .02
    # neck and head: curve to the right, legs to the left
    n = np.abs(v - .10 * np.sin(np.clip(u - .10, 0, .6) * 5.2)) - np.interp(u, [.05, .2, .55, .62], [.075, .030, .020, .0])
    body = aa(np.where((u > .05) & (u < .62), n, 9), w)
    body = np.maximum(body, aa(np.hypot(u / .24, (v + .01) / .095) - 1, .1))
    legs = aa(np.where((u < -.15) & (u > -.72), np.abs(v - .02 - .04 * (u + .15)) - .010, 9), w)
    head = aa(np.hypot((u - .60) / .055, (v - .062) / .042) - 1, .15)
    beak = aa(np.where((u > .62) & (u < .78), np.abs(v - .055) - .016 * (1 - (u - .62) / .16), 9), w)
    crown = aa(np.hypot((u - .60) / .032, (v - .092) / .022) - 1, .2)
    # wings: two fans of feathers
    wing, dark = np.zeros_like(u), np.zeros_like(u)
    for sg, base_a in ((1, 112), (-1, -118)):
        for k in range(8):
            an = np.radians(base_a + sg * (k * 7.5 - 6))
            L = .74 - .045 * k - .10 * (k == 0)
            du, dv = u + .02 * k - .06, v
            p, q = du * np.cos(an) + dv * np.sin(an), -du * np.sin(an) + dv * np.cos(an)
            f = aa(np.where((p > 0) & (p < L), np.abs(q) - (.018 + .050 * np.clip(p / L, 0, 1)) * np.sqrt(np.clip(1 - (p / L) ** 6, 0, 1)), 9), w)
            wing = np.maximum(wing, f)
            dark = np.maximum(dark, f * smooth(.68, .74, p / L))
    return np.maximum.reduce([body, wing, head]), np.maximum.reduce([dark, legs, beak]), crown


@painter
def sh_top(c):
    x, y = c.p[:, 0], c.p[:, 1]
    r = cloth(c, SNOW, folds=0, ao=.5, seed=2, cool=(.74, .80, .98))
    r = lerp(r, r * C('#b9cdf0'), (smooth(1.22, 1.04, y) * .55)[:, None])
    f = pat_cloud(x + .31, y + .01, .070, lw=.0007) * .35
    r = over(r, '#a9c3e6', f)
    q = ridge(x * 9, y * 7 + z_(c) * 5, 3, 5)
    return r * (1 - .10 * smooth(.80, .97, q))[:, None]


def z_(c):
    return c.p[:, 2]


@painter
def sh_collar(c):
    r = cloth(c, NAVY, folds=0, ao=.45)
    s, w = c.s * c.dim[0], c.dim[0]
    r = over(r, '#ffffff', smooth(.0075, .0068, s))
    r = over(r, NAVY_D, band(s, .0075, .0090, .0003))
    g = band(s, .0115, .0126, .0003) + band(s, w - .0030, w - .0018, .0003) + pat_star(c.y, s - (w + .012) / 2 + .0100, .020, .0058, 4, 0, .3) * (np.abs(s - (w + .012) / 2) < .007)
    return silver(r, c, g)


@painter
def sh_sleeve(c):
    r = cloth(c, SNOW, folds=0, ao=.55, seed=5, cool=(.74, .80, .98))
    r = strokes(c, r, 9, 3, (.2, .8, .30, .75), (15, 60), (.05, .10), (.003, .007), .20)
    r = strokes(c, r, 8, 4, (0, 1, .02, .25), (70, 110), (.04, .08), (.003, .006), .18)
    r = strokes(c, r, 8, 7, (0, 1, .80, .98), (-14, 14), (.04, .09), (.002, .005), .24)
    r = over(r, '#a9c3e6', pat_cloud(c.x, c.y, .070, lw=.0007) * .35 * smooth(.55, .35, c.t))
    r = lerp(r, r * C('#7fa3de'), (smooth(.35, 1., c.t) * .75)[:, None])
    # snow gathers towards the hem
    sh = Sheet(c.x, c.dim[1] - c.y)
    W, H = c.dim
    q = np.random.RandomState(12)
    for i in range(26):
        v = q.uniform(.012, .60) ** 1.35 * H
        flake(sh, q.uniform(0, 1) * W, v, q.uniform(.009, .021) * (1 - .35 * v / H), '#ffffff', q.uniform(0, 60))
    r = sh.on(r, .92)
    y = c.dim[1] - c.y
    return silver(r, c, band(y, .0040, .0058, .0004) + band(y, .0078, .0086, .0003))


@painter
def sh_skirt(c, n=30):
    y = c.dim[1] - c.y
    t = c.t
    N = len(t)
    r = lerp(np.tile(C(SNOW), (N, 1)), C('#8fb2e0'), smooth(.18, .52, t)[:, None])
    r = lerp(r, C('#3c559c'), smooth(.44, .74, t)[:, None])
    r = lerp(r, C(NAVY_D), smooth(.70, 1.0, t)[:, None])
    ph = (c.s * n) % 1
    r = r * (1 - .15 * smooth(.80, .98, ph) * smooth(.02, .2, t))[:, None]
    r = r * (1 + .10 * band(ph, .10, .32, .08))[:, None]
    r = shade_ao(c, r, .5, (.74, .80, .98))
    # water rings, reeds of light, cranes
    wv = pat_wave(c.x, y - .012, .046) * smooth(.105, .06, y) * (y > .013)
    r = over(r, '#8fc6ea', np.clip(wv, 0, 1) * .60)
    st = aa(np.abs(((c.x * 97 + np.floor(c.y * 60) * .37) % 1) - .5) - .02, .02) * (vnoise(c.x * 60, c.y * 60, 3) > .86) * smooth(.35, .6, t)
    r = over(r, '#dff1ff', st * .8)
    W = c.dim[0]
    for cx, cy, s, fl, ro in ((.10, .205, .125, 1, 14), (.265, .300, .100, -1, 20), (.40, .190, .120, 1, 8), (.60, .190, .120, -1, 8), (.735, .300, .100, 1, 20), (.90, .205, .125, -1, 14)):
        b, d, k = crane(c.x, y, cx * W, cy, s, fl, ro)
        r = over(r, '#ffffff', b)
        r = over(r, NAVY_D, d * .92)
        r = over(r, RED, k)
    g = band(y, .0045, .0062, .0004) + band(y, .0105, .0115, .0003)
    return silver(r, c, g)


@painter
def sh_sash(c):
    r = cloth(c, '#3d62a8', folds=0, ao=.45, seed=4)
    r = strokes(c, r, 12, 5, (0, 1, .1, .9), (-8, 8), (.06, .14), (.0015, .004), .25)
    d = np.minimum(c.y, c.dim[1] - c.y)
    g = band(d, .0020, .0034, .0004) + pat_fret(c.x, c.y - c.dim[1] / 2 + .009, .018) * (np.abs(c.y - c.dim[1] / 2) < .009)
    return silver(r, c, g)


@painter
def sh_ribbon(c, col='#3d62a8', deep=NAVY_D, end=.16):
    y = c.dim[1] - c.y
    r = cloth(c, col, grad=(deep, .25, 1.1), folds=0, ao=.4, seed=6)
    r = strokes(c, r, 7, 6, (.2, .8, .0, .8), (80, 100), (.05, .12), (.0015, .004), .28, wrap=False)
    d = np.minimum(np.minimum(c.x, c.dim[0] - c.x), y)
    u = c.x - c.dim[0] / 2
    g = band(d, .0014, .0026, .0003) + pat_cloud(u + .02, y, .044, lw=.0008) * (y < end) * (d > .004) + band(y, end, end + .0016, .0004)
    return silver(r, c, g)


@painter
def sh_cape(c):
    r = cloth(c, '#3d62a8', grad=(NAVY, .1, 1.1), folds=0, ao=.45, seed=6)
    d = np.minimum(np.minimum(c.x, c.dim[0] - c.x), c.dim[1] - c.y)
    g = band(d, .0060, .0076, .0004) + band(d, .0092, .0100, .0003) + pat_cloud(c.x - c.dim[0] / 2 + .025, c.y - .004, .050, lw=.0009) * (d > .012)
    return silver(r, c, g)


@painter
def sh_guard(c):
    """lacquered bracer, silver rim"""
    r = np.tile(C('#28305a'), (len(c.s), 1)) * (.9 + .2 * fbm(c.x * 60, c.y * 60, 3, 4))[:, None]
    d = np.minimum(c.y, c.dim[1] - c.y)
    lace = np.minimum(np.abs(((c.y / .018) % 1) * .10 - np.abs(c.s - .5)), 9)
    r = over(r, '#dfe9f8', aa(lace - .004, .002) * (np.abs(c.s - .5) < .10) * (d > .010))
    fr = np.minimum(np.abs(c.s - .5) - .13, 1)
    g = band(d, .0010, .0040, .0004) + aa(np.abs(fr) - .006, .003) + pat_cloud(c.x, c.y, .05, lw=.0008) * (fr > .03) * (d > .007)
    g = np.clip(g, 0, 1)
    n = c.n[:, 1] * .5 + .5
    sv = lerp(C('#7d8cae'), C('#f4f8ff'), smooth(.1, .85, n)[:, None])
    return lerp(shade_ao(c, r, .45), sv, g[:, None]), np.maximum(g, .28)


@painter
def sh_boot(c, top=True):
    r = np.tile(C('#27305c'), (len(c.s), 1)) * (.90 + .18 * vnoise(c.x * 160, c.y * 160))[:, None]
    y = c.y
    r = over(r, SNOW, band(y, -.01, .014))
    g = band(y, .0145, .0165, .0004) + band(y, .0385, .0400, .0004) + pat_cloud(c.x, y - .009, .036, lw=.0007) * band(y, .018, .037)
    return silver(shade_ao(c, r, .5), c, np.clip(g, 0, 1), .25)


@painter
def sh_shoe(c, sole_y=.045):
    y = c.p[:, 1]
    r = np.tile(C('#27305c'), (len(c.s), 1)) * (.90 + .18 * vnoise(c.p[:, 2] * 160, y * 160))[:, None]
    r = lerp(r, np.tile(C('#eef2fa'), (len(y), 1)), smooth(sole_y + .001, sole_y - .001, y)[:, None])
    r = over(r, '#8c99bd', smooth(.012, .010, y))
    toe = c.p[:, 2] + .075
    r = over(r, '#5a82c4', smooth(.0, -.002, toe) * smooth(sole_y, sole_y + .002, y))
    g = np.clip(band(toe, .0005, .0030, .0004) * (y > sole_y) + band(y, sole_y - .004, sole_y - .0022, .0004), 0, 1)
    return silver(shade_ao(c, r, .5), c, g, .25)


@painter
def sh_stock(c):
    r = cloth(c, '#e9eefb', folds=0, ao=.5, cool=(.74, .80, .98))
    r = strokes(c, r, 9, 9, (0, 1, .1, 1), (-15, 25), (.02, .05), (.002, .004), .14)
    return r


@painter
def sh_cap(c):
    """silk ayam: navy quilting with silver blossoms"""
    r = cloth(c, NAVY, folds=0, ao=.45, seed=3)
    q = np.abs(((c.s * 28) % 1) - .5) * 2
    r = r * (1 - .28 * smooth(.88, .99, q))[:, None]
    g = pat_flower(c.x, c.y - .004, .036, .0085, 5, 0) + band(c.y, c.dim[1] - .0042, c.dim[1] - .0024, .0004)
    return silver(r, c, g)


@painter
def sh_quiver(c):
    r = np.tile(C('#2b3566'), (len(c.s), 1)) * (.88 + .24 * fbm(c.x * 80, c.y * 80, 3, 11))[:, None]
    d = np.minimum(c.y, c.dim[1] - c.y)
    g = band(d, .0010, .0060, .0004) + pat_cloud(c.x, c.y, .055, lw=.0010) * (d > .010)
    n = c.n[:, 1] * .5 + .5
    sv = lerp(C('#7d8cae'), C('#f4f8ff'), smooth(.1, .85, n)[:, None])
    g = np.clip(g, 0, 1)
    return lerp(shade_ao(c, r, .45), sv, g[:, None]), np.maximum(g, .28)


@painter
def feather(c, col='#ffffff', tip='#27305c'):
    r = lerp(np.tile(C(col), (len(c.s), 1)), C(tip), smooth(.55, .62, c.t)[:, None])
    q = np.abs((((c.t * 14 + np.abs(c.s - .5) * 3) % 1)) - .5)
    return r * (1 - .18 * smooth(.38, .48, q))[:, None], 0.


def make(out):
    ch = Char('seolha', 'Female', skin='#fbeae6', seed=21,
              face=dict(skin='#fbeae6', brow='#27305a', lash='#1d1c33', eye_h=1.00, eye_w=1.05, eye_tilt=4.5, jaw=.945, chin=-.001, blush_k=.30, blush='#f5a0a6', lip='#d9607a', lip_k=.65, fringe=.42, white_sh='#a9aecb'))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.27)
    ch.skin_area(['Lhand', 'Rhand'])
    ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1])

    # ---------------- upper robe, high crossed collar
    def neck(v):
        x, y, z = v.T
        w = np.interp(y, [1.265, 1.31, 1.35, 1.40], [0, .026, .050, .052])
        front = np.where(y > 1.265, np.abs(x) - w, 1)
        col = np.hypot(x, z - .012) - np.interp(y, [1.34, 1.37], [.02, .060])
        op = np.where(z < .0, np.minimum(front, np.where(y > 1.34, col, 1)), np.where(y > 1.35, col, 1))
        return np.minimum(y - 1.030, op)
    top = B.shell(TOP, under(neck, .120), off=.0085, it=7, fat=lambda v: .004 * smooth(1.20, 1.08, v[:, 1]), paint='sh_top')
    ch.add(tuck(top, 1.22), *TOP)
    tt = Bvh(top.v, top.f)
    left = [(0, 1.382, .062), (-.046, 1.374, .038), (-.058, 1.350, .000), (-.046, 1.316, -.040), (-.020, 1.272, -.080), (.020, 1.215, -.112), (.058, 1.150, -.105), (.082, 1.09, -.07)]
    right = [(-p[0], p[1], p[2]) for p in left[:-2]]
    c2 = surf_ribbon(right, tt, .032, .0018, 30, .003, 'sh_collar', share='col')
    c1 = surf_ribbon(left, tt, .032, .0050, 38, .003, 'sh_collar', share='col')
    c2.st[:, 0] = 1 - c2.st[:, 0]
    ch.add([c2, c1], 'torso')
    for S in 'LR':
        sl = B.sleeve(S, [.070, .085, .11, .15, .19, .23, .27, .30, .325, .345, .358, .362], [.009, .012, .015, .016, .017, .019, .023, .027, .029, .026, .017, .008], 20,
                      drop=np.array([0, 0, .002, .005, .010, .016, .022, .025, .022, .014, .006, .002]), wr=.0030, wn=3.1, paint='sh_sleeve', share='slv')
        ch.add(sl, S + 'arm', smooth_w=2)
        ch.add(B.sleeve(S, [.352, .357, .37, .40, .43, .46, .49, .510, .518, .522], [.007, .0125, .0115, .0088, .0080, .0076, .0080, .0098, .0112, .006], 18, paint='sh_guard', share='grd'), S + 'arm')
    # small cape-like shoulder pieces of layered cloth with fur edge
    for S, sg in (('L', -1), ('R', 1)):
        R = []
        for k, x in enumerate(np.linspace(.075, .165, 6)):
            rg = B.ring_x(x, 48, .0225 + .0035 * k, S + 'arm')
            rr = np.vstack([rg, rg[:1]])
            a = np.linspace(-.30, .30, 15) * (1 - .10 * (k == 0))
            R.append(np.stack([np.interp(a % 1, np.arange(49) / 48, rr[:, q]) for q in range(3)], 1))
        axp = np.array([B.arm_axis(x, S + 'arm') for x in np.linspace(.075, .165, 9)])
        pl = orient_out(loft(np.array(R), False, 'sh_top'), axp)
        W = np.zeros((len(pl.v), len(rig.names)))
        side = 'Left' if S == 'L' else 'Right'
        k = smooth(.075, .150, np.abs(pl.v[:, 0]))
        W[:, rig.id(side + 'UpperArm')] = k * .85
        W[:, rig.id(side + 'Shoulder')] = 1 - k * .85
        pl.W = W
        pl.paint, pl.kw = 'sh_cape', {}
        ch.add(pl)
        ch.add(lining(pl, .003, 'plain', col=NAVY_D, size=(64, 64)))
        fr = fur_ring(R[-1], .0095, 7, 26, closed=False, seed=3, share='frs')
        W = np.zeros((len(fr.v), len(rig.names)))
        W[:, rig.id(side + 'UpperArm')] = .85
        W[:, rig.id(side + 'Shoulder')] = .15
        fr.W = W
        ch.add(fr)

    # ---------------- fur collar
    P = [(0, 1.374, .070), (-.050, 1.366, .048), (-.070, 1.344, .004), (-.066, 1.312, -.044), (-.040, 1.288, -.082)]
    P = P[::-1] + [(-p[0], p[1], p[2]) for p in P[1:]]
    ch.add(fur_ring(P, np.interp(np.linspace(0, 1, 44), [0, .08, .5, .92, 1], [.006, .0135, .0175, .0135, .006]), 9, 44, closed=False, seed=5), 'torso')
    ch.add(tube(spline([(-.040, 1.287, -.092), (-.015, 1.278, -.106), (.015, 1.278, -.106), (.040, 1.287, -.092)], 10), .003, 6, paint='plain', col=RED), 'torso')
    ch.add(disc((0, 1.277, -.106), (0, .2, -1), .0125, 14, .006, 'jade_gem', col='#c9ecff', dark='#4a86c0'), 'torso')

    # ---------------- sash and skirt split at the front
    sash = np.array([B.ring_y(y, 44, o, convex=1.) for y, o in ((1.112, .0085), (1.104, .0125), (1.075, .0160), (1.045, .0190), (1.028, .0205), (1.020, .0170))])
    ch.add(loft(sash, True, 'sh_sash', flip=True), 'torso')
    y0 = 1.045
    ys = [1.045, 1.02, .985, .94, .88, .81, .73, .64, .55, .46, .37, .30, .265]
    fl = np.array([0, .008, .020, .036, .054, .072, .092, .112, .132, .152, .172, .188, .196])
    ring = B.ring_y(y0, 128, .0095, convex=1.)
    seg = 181
    gap = .012
    s = np.linspace(.5 + gap, 1.5 - gap, seg)
    rr = np.vstack([ring, ring[:1]])
    P = np.stack([np.interp(s % 1, np.arange(129) / 128, rr[:, k]) for k in range(3)], 1)
    c0 = np.array([0, 0, ring[:, 2].mean()])
    d = P - c0
    d[:, 1] = 0
    r0 = np.linalg.norm(d, axis=1)
    u = d / r0[:, None]
    q = np.linspace(0, 1, seg)
    hemk = 1 - .42 * (np.exp(-(q / .085) ** 2) + np.exp(-((1 - q) / .085) ** 2)) + .035 * np.cos((q - .5) * 2 * np.pi)
    R = []
    for i, y in enumerate(ys):
        k = (y0 - y) / (y0 - ys[-1])
        ph = (q * 30) % 1
        saw = np.where(ph < .72, ph / .72, 1 - (ph - .72) / .28)
        rad = r0 + fl[i] + .020 * (saw - .5) * smooth(0, .3, k)
        ang = np.arctan2(u[:, 0], u[:, 2])
        # the front edges swing open
        op = np.exp(-(q / .10) ** 2) - np.exp(-((1 - q) / .10) ** 2)
        ang = ang - op * .42 * k
        p = c0 + np.stack([np.sin(ang), np.zeros(seg), np.cos(ang)], 1) * rad[:, None]
        p[:, 1] = y0 + (y - y0) * hemk
        R.append(p)
    sk = loft(np.array(R), False, 'sh_skirt')
    fc = sk.v[sk.f].mean(1) - c0
    fc[:, 1] = 0
    fn = np.cross(sk.v[sk.f[:, 1]] - sk.v[sk.f[:, 0]], sk.v[sk.f[:, 2]] - sk.v[sk.f[:, 0]])
    if (fc * fn).sum() < 0:
        sk.f = sk.f[:, ::-1]
    sk.grid = (len(ys), seg)
    # spring chains spread over the open ring
    G = sk.v.reshape(len(ys), seg, 3)
    t = sk.st[:, 1].reshape(len(ys), seg)[:, 0]
    cnt, jn, tp = 9, 5, .10
    ids = []
    for ci in range(cnt):
        x = ci / (cnt - 1) * (seg - 1)
        x = np.clip(x, 3, seg - 4)
        i = int(x)
        ids.append(rig.chain(f'skirt{ci}', 'Hips', np.stack([np.interp(np.linspace(tp, 1, jn), t, G[:, i, k]) for k in range(3)], 1), stiffness=1.0, drag=.45, gravity=.6, collide='legs'))
    x = sk.st[:, 0] * (cnt - 1)
    i = np.minimum(np.floor(x).astype(int), cnt - 2)
    fr = smooth(0, 1, x - i)
    tq = np.clip((sk.st[:, 1] - tp) / (1 - tp), 0, 1)
    W = np.zeros((len(sk.v), len(rig.names)))
    for ci in range(cnt):
        W += chain_w(rig, ids[ci], tq, 'Hips') * ((i == ci) * (1 - fr) + (i + 1 == ci) * fr)[:, None]
    k = .26 * smooth(.05, .5, sk.st[:, 1])
    L = np.zeros_like(W)
    wl = np.clip(.5 - sk.v[:, 0] / .12, 0, 1)
    L[:, rig.id('LeftUpperLeg')], L[:, rig.id('RightUpperLeg')] = wl, 1 - wl
    sk.W = W * (1 - k[:, None]) + L * k[:, None]
    ch.add(sk)
    ch.add(lining(sk, .003, 'plain', col='#6f93cf', size=(64, 64)))
    sk.tucked = lambda v: smooth(.24, .17, np.abs(v[:, 0])) * smooth(.03, -.02, v[:, 2]) * smooth(1.0, .95, v[:, 1])      # the two front edges lie on each other: no shade between them
    # front apron panel and its silver tassels
    for sx, nm in ((-.030, 'aprL'), (.030, 'aprR')):
        z = B.ring_y(1.03, 48, .024, convex=1.)[24, 2]
        path = [(sx * .5, 1.040, z), (sx * .8, .94, z - .022), (sx, .80, z - .040), (sx * 1.1, .60, z - .052)]
        ch.add(hang(rig, nm, 'Hips', path, .046, 4, (0, 0, -1), 'sh_ribbon', spring=dict(stiffness=.6, drag=.45, gravity=.8, collide='legs'), share='apr', n=16))
    ch.add(bow((0, 1.066, -.140), (1, 0, 0), (0, 0, -1), .070, .040, 'sh_ribbon', droop=.014, tilt=.10, end=0., share='bow'), 'torso')
    ch.add(sphere((0, 1.066, -.146), .012, 10, 8, 'plain', (1, 1.1, .7), col='#3d62a8'), 'torso')
    pendant(ch, 'nori', 'Hips', (-.105, 1.012, -.075), L=.17, col=RED, deep='#7d1d33', gem='jade_gem', collide='legs')

    # ---------------- legs
    for S in 'LR':
        ch.add(B.leg_tube(S, [.845, .82, .76, .70, .63, .57, .52, .47, .42, .36, .30], [.004, .0035, .0032, .0032, .0032, .0032, .0032, .0032, .0032, .0032, .0032], 18, 'sh_stock', share='stk'), S + 'leg')
        ch.add(B.leg_tube(S, [.432, .428, .40, .36, .31, .27, .23, .19, .165, .145], [.013, .0165, .0145, .011, .010, .009, .010, .012, .012, .006], 20, 'sh_boot', share='boot'), S + 'leg')
    pel = B.shell(['torso'], lambda v: 1.03 - v[:, 1], off=.004, it=2, paint='plain', col='#e9eefb')
    ch.add(pel, 'torso')
    sh = ch.base.body['Shoes_CLOTH']
    m = M(sh['v'], sh['f'], sh['uv'], sh['W'], 'sh_shoe', unwrap=True)
    m.v = m.v + vnormals(m.v, m.f) * .0015
    ch.add(clip(m, lambda v: .172 - v[:, 1]))

    # ---------------- quiver on the right hip, slanted back
    Rq = rot([0, 0, 1], -16) @ rot([1, 0, 0], -28)
    org = np.array([.150, .985, .060])
    pr = [(.0, -.20), (.030, -.205), (.034, -.15), (.038, -.05), (.043, .05), (.046, .115), (.050, .120), (.046, .112), (.036, .10)]
    a = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    Rg = np.array([np.stack([r * np.sin(a) * 1.25, np.full(16, y), r * np.cos(a) * .72], 1) for r, y in pr])
    qv = loft(Rg, True, 'sh_quiver')
    qv = orient_out(qv, np.array([[0, y, 0] for y in np.linspace(-.2, .1, 20)]))
    ch.add(qv.xform(R=Rq, t=org), bone='Hips')
    rng = np.random.RandomState(3)
    for i in range(7):
        x, z = (i % 4 - 1.5) * .018, (i // 4 - .5) * .022
        top_ = .235 + rng.uniform(-.018, .018)
        sh_ = tube([(x, .02, z), (x * 1.15, top_, z * 1.1)], .0024, 5, paint='plain', col='#c9a36a', share='arw')
        ch.add(sh_.xform(R=Rq, t=org), bone='Hips')
        for an in (0, 60, 120):
            f = extrude_poly([(-.011, 0), (-.013, .055), (0, .070), (.013, .055), (.011, 0)], .0016, .1, paint='feather', share='fth')
            ch.add(f.xform(R=rot([0, 1, 0], an + i * 17), t=(x * 1.12, top_ - .075, z * 1.08)).xform(R=Rq, t=org), bone='Hips')

    # ---------------- hair: long, straight, princess cut
    h = ch.hair
    line = [(-180, -46), (-150, -45), (-125, -40), (-100, -8), (-80, 8), (-55, 32), (-25, 47), (0, 49), (25, 47), (55, 32), (80, 8), (100, -8), (125, -40), (150, -45)]
    h.cap(line, .006)
    # back curtain in three layers, spring chains shared by neighbours
    rootsB = [-150, -112, -75, 75, 112, 150]
    chains = {}
    for ph in (-155, -118, -84, 84, 118, 155, 180):
        a0 = H.at(ph, -28 if abs(ph) > 100 else -4, .014)[0]
        d = nz(np.array([a0[0], 0, a0[2] - H.c[2]]))
        pts = [a0]
        for y, o in ((1.33, .012), (1.17, .030), (.98, .040), (.80, .042)):
            pts.append(np.array([a0[0] * (.98 if abs(ph) < 100 else 1.08), y, a0[2]]) + d * o + [0, 0, .018 if abs(ph) > 100 else .030])
        chains[ph] = rig.chain(f'hb{ph + 180}', 'Head', pts, stiffness=.75, drag=.45, gravity=.55, collide='back')
        chains[(ph, 'p')] = np.array(pts)
    keys = [-155, -118, -84, 84, 118, 155, 180]
    rng = np.random.RandomState(8)
    for layer, (lift, n, wd, len_) in enumerate(((.010, 15, .030, 1.0), (.018, 14, .028, .94), (.025, 11, .026, .86))):
        for i in range(n):
            ph = lerp(-178, 178, (i + .5 * (layer % 2) + .25) / n)
            if abs(ph) < 74:
                ph = np.sign(ph) * (74 + (74 - abs(ph)) * .5)
            kk = min(keys, key=lambda k: abs((k - ph + 180) % 360 - 180))
            cp = chains[(kk, 'p')]
            p = H.flow((ph * .55 if abs(ph) < 120 else ph, 78), (ph, -20 if abs(ph) > 100 else 2), 6, (.010 + lift * .4, lift), .006)
            a0 = p[-1]
            off = a0 - cp[0]
            spread = 1 + .25 * np.linspace(0, 1, 4)[:, None]
            q = cp[1:] + off * [1, 0, 1] * spread
            q[-1, 1] += (1 - len_) * .6 + rng.uniform(-.02, .02)
            h.lock(np.vstack([p, q]), wd * rng.uniform(.9, 1.08), .26, 'curtain', 17, chain=chains[kk], t0=.34, nblend=.6, up=None)
    # blunt side locks (hime cut) in front of the ears
    for sg in (-1, 1):
        a0 = H.flow((sg * 48, 72), (sg * 66, 16), 6, (.013, .016), .006)
        e = a0[-1]
        ids = rig.chain('himeL' if sg > 0 else 'himeR', 'Head', [e, e + [-sg * .004, -.055, -.004], e + [-sg * .002, -.115, -.008], e + [0, -.165, -.010]], stiffness=1.0, drag=.45, gravity=.4)
        for dph, w, L in ((-7, .020, .150), (5, .021, .158), (16, .019, .150)):
            p = H.flow((sg * (44 + dph * .5), 72), (sg * (66 + dph), 16), 6, (.013, .017), .006)
            e = p[-1]
            q = [e + [-sg * .003, -L * .35, -.002], e + [-sg * .002, -L * .7, -.004], e + [0, -L, -.006]]
            h.lock(np.vstack([p, q]), w, .28, 'blunt', 14, chain=ids, t0=.46, nblend=.6)
    # straight fringe
    h.fringe([(-2, 73, -8, 42, -8, 1.503, .021), (6, 73, 8, 42, 8, 1.505, .021), (-10, 73, -23, 42, -24, 1.502, .021), (12, 73, 23, 42, 24, 1.503, .021),
              (-16, 72, -37, 40, -39, 1.499, .021), (18, 72, 37, 40, 39, 1.500, .021), (-20, 70, -50, 36, -52, 1.492, .019), (22, 70, 50, 36, 52, 1.493, .019)], prof='blunt', lift=.018, tuck=.014)
    h.fringe([(0, 76, -1, 46, -1, 1.500, .011), (-14, 75, -30, 44, -31, 1.497, .011), (14, 75, 30, 44, 31, 1.498, .011)], prof='blunt', lift=.024, tuck=.018)

    # ---------------- ayam cap with fur, tassel and long back ribbons
    cl = [(-180, 26), (-120, 32), (-80, 42), (-40, 52), (0, 56), (40, 52), (80, 42), (120, 32)]
    ph = np.linspace(-180, 180, 48, endpoint=False)
    Lc = np.vstack([np.array(cl, float), [180, 26]])
    lo = np.interp(ph, Lc[:, 0], Lc[:, 1])
    R = []
    for k, ho in zip((0, .25, .5, .75, 1.), (.0345, .037, .039, .0385, .036)):
        R.append(H.at(ph, lerp(lo, lo + 23, k), ho))
    cp = orient_out(loft(np.array(R)[::-1], True, 'sh_cap'), H.c[None])
    ch.add(cp, bone='Head')
    ch.add(lining(cp, .004, 'plain', col=NAVY_D, size=(64, 64)), bone='Head')
    lw = H.at(ph, lo - 1, .0365)
    ch.add(fur_ring(lw[::4], .0125, 9, 48, closed=True, seed=6), bone='Head')
    f = H.at(0, 79, .037)[0]
    ch.add(tube([H.at(0, 80, .036)[0], H.at(0, 92, .048)[0], H.at(180, 80, .036)[0]], .003, 6, paint='plain', col=RED), bone='Head')
    g = H.at(0, 59, .049)[0]
    ch.add(disc(g, nz(g - H.c), .0125, 16, .006, 'metal', col='#f4f8ff', dark='#7d8cae'), bone='Head')
    ch.add(sphere(g + nz(g - H.c) * .006, .0075, 10, 8, 'jade_gem', (1, 1, .8), col='#c9ecff', dark='#3f7fc0'), bone='Head')
    tp_ = H.at(-24, 60, .049)[0]
    ids = rig.chain('ayam', 'Head', [tp_, tp_ + [.016, -.030, -.012], tp_ + [.022, -.060, -.010], tp_ + [.024, -.100, -.008]], stiffness=.4, drag=.35, gravity=.9)
    put_chain(ch, ids, tube(spline([g, tp_ + [0, .004, -.002], tp_ + [.016, -.030, -.012]], 8), .0024, 6, paint='plain', col=RED), tp_, .10, 'Head')
    put_chain(ch, ids, sphere(tp_ + [.017, -.034, -.012], .0085, 10, 6, 'jade_gem', col='#c9ecff', dark='#3f7fc0'), tp_, .10, 'Head')
    yv, rv = np.array([0, .008, .024, .060]), np.array([.004, .009, .0105, .0125])
    an = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    b0 = tp_ + [.018, -.040, -.012]
    ch_t = orient_out(loft(np.stack([np.stack([k * np.cos(an), np.full(10, -yy), k * np.sin(an)], 1) for k, yy in zip(rv, yv)]) + b0, True, 'tassel', col=RED, deep='#7d1d33'), np.array([b0, b0 + [0, -.06, 0]]))
    put_chain(ch, ids, ch_t, tp_, .10, 'Head')
    k0 = H.at(180, 30, .046)[0]
    for sx in (-1, 1):
        path = [k0 + [sx * .012, 0, .002], k0 + [sx * .022, -.05, .040], k0 + [sx * .032, -.20, .070], k0 + [sx * .042, -.42, .085], k0 + [sx * .050, -.62, .090]]
        ch.add(hang(rig, 'drim' + ('L' if sx < 0 else 'R'), 'Head', path, np.interp(np.linspace(0, 1, 18), [0, .1, .9, 1], [.022, .034, .044, .040]), 5, (0, .1, 1), 'sh_ribbon', n=18, end=.20,
                    spring=dict(stiffness=.5, drag=.4, gravity=.7, collide='back'), share='drm'))
    ch.add(bow(k0 + [0, .004, .004], (1, 0, 0), (0, .2, 1), .058, .036, 'sh_ribbon', droop=.010, tilt=.1, end=0., share='bow'), bone='Head')
    ch.add(sphere(k0 + [0, .004, .010], .011, 10, 8, 'plain', (1, 1.1, .8), col='#3d62a8'), bone='Head')

    ir = iris(256, '#1b2f6b', '#4f93d6', '#c8f2ff', '#111a3c', '#141a38', '#f2ffff', seed=9)
    ch.finish(out, ir, dict(root='#141833', mid='#1c2450', tip='#57b7d8', shine='#7f93d0', dark=np.array([.55, .56, .70]), mid_at=.62, tip_at=1.05), gloss='#94c6ff')


if __name__ == '__main__':
    import sys
    make(sys.argv[1])
