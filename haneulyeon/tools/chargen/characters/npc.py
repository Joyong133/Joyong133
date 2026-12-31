"""Villagers: one parametric hanbok wardrobe, six people."""
import sys
import numpy as np
from build import Char
from mesh import *
from garment import *
from paint import painter, C, cloth, over, band, gold, shade_ao, edge_lines, strokes, gild, pat_flower, pat_star, pat_fret, pat_cloud, pat_rhomb, pat_dots, vnoise, fbm, ridge, aa
from face import iris
from characters.common import *


@painter
def nb(c, col='#dddddd', trim=None, pat=None, patc='#ffffff', pk=.3, hem=0., gold_=False, deep=None, fold=12, seed=1, up=False, w=.05):
    """generic hanbok cloth: colour, printed pattern, coloured hem"""
    r = cloth(c, col, grad=None if deep is None else (deep, .4, 1.15), folds=0, ao=.5, seed=seed)
    if fold:
        r = strokes(c, r, fold, seed + 2, (0, 1, .05, .9), (62, 118), (.07, .18), (.003, .009), .24)
    x, y = c.x, c.y
    if pat:
        f = dict(flower=lambda: pat_flower(x, y, w, w * .3, 5), cloud=lambda: pat_cloud(x, y, w * 1.3, lw=.0008), dots=lambda: pat_dots(x, y, w * .4, w * .05), rhomb=lambda: pat_rhomb(x, y, w * .6, .0007),
                 star=lambda: pat_star(x, y, w * .7, w * .16))[pat]()
        r = over(r, patc, f * pk)
    g = np.zeros(len(x))
    if hem and trim:
        d = y if up else c.dim[1] - y
        r = over(r, trim, smooth(hem + .0008, hem - .0008, d))
        if gold_:
            g = band(d, hem, hem + .0018, .0004) + pat_flower(x, d - hem / 2 + hem * .75, hem * 1.5, hem * .32, 5, 0) * (d < hem)
    return gild(r, c, g) if gold_ else (r, 0.)


@painter
def nb_collar(c, col='#ffffff', trim='#884455'):
    r = cloth(c, trim, folds=0, ao=.4)
    s = c.s * c.dim[0]
    return over(r, col, smooth(.0085, .0078, s))


@painter
def nb_ribbon(c, col='#aa4455', deep='#662233'):
    r = cloth(c, col, grad=(deep, .3, 1.25), folds=0, ao=.4, seed=6)
    return strokes(c, r, 7, 6, (.2, .8, .0, .8), (80, 100), (.05, .12), (.0015, .004), .26, wrap=False)


@painter
def nb_shoe(c, col='#f3ead8', toe='#b9476e', sole=.03):
    y = c.p[:, 1]
    r = np.tile(C(col), (len(y), 1))
    r = lerp(r, np.tile(C('#8a7560'), (len(y), 1)), smooth(sole + .001, sole - .001, y)[:, None])
    r = over(r, toe, smooth(-.055, -.058, c.p[:, 2]) * (y > sole))
    return shade_ao(c, r, .5), .1


@painter
def straw(c, col='#dcbc78', dark='#8f6a34', n=40, m=30):
    a = np.abs(((c.s * n + .5 * (np.floor(c.t * m) % 2)) % 1) - .5) * 2
    b = np.abs(((c.t * m) % 1) - .5) * 2
    r = lerp(np.tile(C(col), (len(c.s), 1)), C(dark), (np.maximum(smooth(.6, 1., a), smooth(.7, 1., b)) * .55)[:, None])
    return shade_ao(c, r, .45), .1


@painter
def saekdong(c, cols=('#e0566a', '#fff4e6', '#f8c65a', '#4fa38f', '#fff4e6', '#5b74c8')):
    k = np.clip((c.t * 14).astype(int), 0, 13)
    r = np.array([C(q) for q in cols])[k % len(cols)]
    r = shade_ao(c, r, .5)
    return r * (1 - .14 * smooth(.9, 1., (c.t * 14) % 1))[:, None], 0.


def jeogori(ch, col, trim, collar, sleeve='wide', pat=None, patc='#ffffff', hemy=None, gorm=True, gcol=None, seed=1, off=.0085):
    B, rig = ch.body, ch.rig
    M_ = ch.sex == 'Male'
    s = 1.075 if M_ else 1.
    y0 = 1.03 if M_ else (hemy or 1.090)

    def neck(v):
        x, y, z = v.T
        t = 1.27 if not M_ else 1.33
        w = np.interp(y, [t, t + .035, t + .08, t + .13], [0, .024, .052 * s, .056 * s])
        front = np.where(y > t, np.abs(x) - w, 1)
        cy = 1.34 if not M_ else 1.44
        col_ = np.hypot(x, z - .010) - np.interp(y, [cy, cy + .035], [.02, .064 * s])
        op = np.where(z < -.002, np.minimum(front, np.where(y > cy, col_, 1)), np.where(y > cy + .01, col_, 1))
        return np.minimum(y - y0, op)
    top = B.shell(['torso'], neck, off=off, it=7, fat=(lambda v: .012 * smooth(1.2, 1.05, v[:, 1])) if M_ else (lambda v: .008 * smooth(1.2, 1.08, v[:, 1])), paint='nb', col=col, pat=pat, patc=patc, seed=seed)
    ch.add(top, 'torso')
    ch.add(lining(clip(top, lambda v: y0 + .06 - v[:, 1]), .003, 'plain', col='#efe3d2', size=(48, 48)))
    tt = Bvh(top.v, top.f)
    if M_:
        left = [(0, 1.482, .058), (-.050, 1.477, .036), (-.071, 1.455, -.006), (-.061, 1.415, -.055), (-.033, 1.355, -.095), (.006, 1.29, -.116), (.050, 1.21, -.116)]
    else:
        left = [(0, 1.376, .062), (-.048, 1.367, .036), (-.060, 1.344, -.003), (-.048, 1.308, -.045), (-.020, 1.262, -.085), (.020, 1.210, -.114), (.054, 1.150, -.106)]
    right = [(-p[0], p[1], p[2]) for p in left[:-1]]
    c2 = surf_ribbon(right, tt, .030, .0018, 26, .003, 'nb_collar', share='col', col='#fffaf2', trim=collar)
    c1 = surf_ribbon(left, tt, .030, .0048, 30, .003, 'nb_collar', share='col', col='#fffaf2', trim=collar)
    c2.st[:, 0] = 1 - c2.st[:, 0]
    ch.add([c2, c1], 'torso')
    a = 1.13 if M_ else 1.
    if sleeve == 'wide':
        xs, off_, dr = np.array([.072, .10, .15, .20, .26, .32, .38, .42, .455, .468]) * a, [.010, .015, .018, .020, .023, .027, .029, .028, .024, .015], np.array([0, .002, .008, .020, .036, .050, .054, .046, .034, .026])
    elif sleeve == 'roll':
        xs, off_, dr = np.array([.072, .10, .15, .20, .25, .29, .305, .32, .335, .34]) * a, [.009, .013, .016, .018, .022, .026, .032, .033, .030, .016], np.array([0, .002, .005, .010, .015, .016, .014, .012, .010, .006])
    else:
        xs, off_, dr = np.array([.072, .10, .15, .20, .26, .32, .38, .43, .47, .482]) * a, [.009, .013, .015, .016, .017, .018, .018, .017, .015, .008], np.array([0, .002, .005, .008, .012, .014, .012, .010, .006, .003])
    for S in 'LR':
        kw = dict(paint='saekdong') if sleeve == 'saek' else dict(paint='nb', col=col, trim=trim, hem=.034, pat=pat, patc=patc, seed=seed + 3)
        sl = B.sleeve(S, xs, off_, 18, drop=dr, wr=.0026, wn=3.1, share='slv', **kw)
        ch.add(sl, S + 'arm', smooth_w=2)
        ch.add(lining(clip(sl, lambda v: np.abs(v[:, 0]) - xs[-3]), .003, 'plain', col='#f4e9da', size=(48, 48)))
    if gorm:
        kp = np.array([.050, 1.150, -.116]) if not M_ else np.array([.052, 1.215, -.128])
        for i, (dx, L, dz) in enumerate(((.008, .34, -.004), (-.016, .27, .0))):
            path = [kp + [0, .0, dz], kp + [dx, -.06, -.016 + dz], kp + [dx * 1.6, -L * .5, -.028 + dz], kp + [dx * 1.3, -L, -.028 + dz]]
            ch.add(hang(rig, f'goreum{i}', 'Chest', path, .032, 3, (0, 0, -1), 'nb_ribbon', spring=dict(stiffness=.6, drag=.5, gravity=.8), share='gor', col=gcol or collar, deep=collar))
        ch.add(bow(kp + [0, 0, -.006], (1, .10, .25), (.2, 0, -1), .070, .032, 'nb_ribbon', droop=.006, tilt=.05, sides=(1,), col=gcol or collar, deep=collar), 'torso')
        ch.add(sphere(kp + [0, 0, -.010], .010, 8, 6, 'plain', col=gcol or collar), 'torso')


def chima(ch, col, deep, trim, hem=.05, pat=None, patc='#ffffff', gold_=False, y1=.16, puff=.17, apron=None):
    B, rig = ch.body, ch.rig
    y0 = 1.115
    ys = [y0, 1.08, 1.03, .96, .86, .74, .60, .46, .33, .22, y1]
    fl = np.interp(ys[::-1], [y1, .33, .60, .86, 1.03, y0], [puff, puff * .97, puff * .80, puff * .52, puff * .17, 0])[::-1]
    sk = skirt(B.ring_y(y0, 84, .009, convex=1.), ys, fl, pleats=21, depth=.016, paint='nb', col=col, deep=deep, trim=trim, hem=hem, pat=pat, patc=patc, gold_=gold_, fold=26, w=.075)
    ring_chains(rig, 'chima', 'Hips', sk, 7, 4, legs=.42, top=.10, stiffness=1.0, drag=.5, gravity=.6, collide='legs')
    ch.add(sk)
    ch.add(lining(sk, .003, 'plain', col=deep, size=(48, 48)))
    rb = np.array([B.ring_y(y, 36, .0105, convex=1.) for y in (1.135, 1.115, 1.098)])
    ch.add(loft(rb, True, 'plain', flip=True, col='#fbf3e6'), 'torso')
    if apron:
        panel(ch, 'apron', 'Hips', 1.105, .345, .655, [1.105, 1.04, .94, .80, .66, .52, .44], [0, .020, .048, .092, .128, .156, .168], .022, 9, 2, 4, 'nb', col=apron, trim='#c98a5a', hem=.02, lin='#d9cbb4', legs=.3)
        sash = np.array([B.ring_y(y, 36, o, convex=1.) for y, o in ((1.122, .0135), (1.115, .0185), (1.092, .0195), (1.086, .0150))])
        ch.add(loft(sash, True, 'plain', flip=True, col=apron), 'torso')


def baji(ch, col, tie, gaiter='#e9dfcf'):
    B = ch.body
    M_ = ch.sex == 'Male'
    ch.add(B.shell(['torso'], lambda v: (1.12 if M_ else 1.08) - v[:, 1], off=.012, it=5, paint='plain', col=col), 'torso')
    for S, sd in (('L', 0), ('R', 2)):
        ch.add(baggy(ch, S, [.93, .88, .80, .72, .64, .56, .48, .40, .345, .315, .30], [.008, .017, .027, .034, .041, .046, .047, .042, .028, .014, .008], 20, .005, 6, sd, 'nb', col=col, share='trs', fold=16), S + 'leg', smooth_w=2)
        ch.add(B.leg_tube(S, [.335, .33, .30, .24, .18, .13, .10], [.012, .0145, .012, .011, .011, .010, .006], 16, 'wrap_cloth', share='gai', col=gaiter, turns=5), S + 'leg')
        ch.add(B.leg_tube(S, [.338, .334, .318, .314], [.014, .018, .018, .014], 16, 'plain', share='tie', col=tie), S + 'leg')


def shoes(ch, col, toe):
    sh = ch.base.body['Shoes_CLOTH']
    m = M(sh['v'], sh['f'], sh['uv'], sh['W'], 'nb_shoe', unwrap=True, col=col, toe=toe)
    if ch.sex == 'Female':
        m = clip(m, lambda v: .10 - v[:, 1])
        for S in 'LR':
            ch.add(ch.body.leg_tube(S, [.60, .45, .30, .20, .13, .08], .004, 14, 'plain', share='sock', col='#fbf6ec'), S + 'leg', S + 'foot')
        n = vnormals(m.v, m.f)
        m.v = m.v + n * .002
        m.v[:, 1] = np.where(m.v[:, 1] < .046, m.v[:, 1], m.v[:, 1])
    else:
        m.v = m.v + vnormals(m.v, m.f) * .0025
    ch.add(m)


CAPLINE = [(-180, -42), (-150, -41), (-125, -28), (-100, 2), (-80, 13), (-55, 33), (-25, 48), (0, 50), (25, 48), (55, 33), (80, 13), (100, 2), (125, -28), (150, -41)]


def hair_bun(ch, low=True, big=1., braid=False):
    h, H = ch.hair, ch.head
    h.cap(CAPLINE, .006)
    k = (180, -20 if low else 40)
    tie = H.at(180, k[1], .030)[0]
    for sg in (-1, 1):
        for ph, th in [(2, 52), (14, 50), (28, 47), (42, 42), (56, 34), (70, 22), (86, 10), (102, 0), (120, -24), (140, -38), (162, -42)]:
            a = H.flow((sg * max(ph * .25, 1), 60 if ph < 90 else 30), (sg * ph, th + 1), 3, (.012, .010), 0)
            p = H.flow((sg * ph, th), (sg * 179, k[1]), 9, (.009, .020), .008)
            del a
            h.lock(np.vstack([p, tie[None]]), .026, .30, 'tied', 11, t_range=(.05, .45))
    r = .042 * big
    if braid:
        path = [tie, tie + [0, -.04, .035], tie + [0, -.18, .055], tie + [0, -.36, .055], tie + [0, -.52, .060]]
        ids = ch.rig.chain('braid', 'Head', spline(path, 5), stiffness=.6, drag=.4, gravity=.6, collide='back')
        h.braid(path, .030, ids, 6, 40)
        return path[-1], ids
    c = tie + nz(tie - H.c) * r * .55
    f = nz(tie - H.c)
    u = nz(np.cross([0, 1, 0], f))
    w = np.cross(f, u)
    for j, (R_, z, hw) in enumerate(((r * .78, .0, r * .52), (r * .52, r * .38, r * .42), (r * .20, r * .62, r * .36))):
        t = np.linspace(0, 2 * np.pi, 15) + j
        P = c + u * (np.cos(t) * R_)[:, None] + w * (np.sin(t) * R_)[:, None] + f * z
        N = nz(P - c + f * .02)
        m = h.lock_path(P, np.full(15, hw), .9, N, (.1, .6))
        m.W = np.zeros((len(m.v), len(ch.rig.names)))
        m.W[:, ch.rig.id('Head')] = 1
    return c, None


def beard(ch, L, col_w=.020, full=True):
    """locks from chin and jaw"""
    h, H = ch.hair, ch.head
    ids = ch.rig.chain('beard', 'Head', [(0, 1.515, -.085), (0, 1.515 - L * .5, -.110), (0, 1.515 - L, -.105)], stiffness=1.3, drag=.5, gravity=.4)
    fv = np.vstack([p['v'] for k, p in ch.base.face.items() if k.startswith('Face_SKIN')])
    ang = [-62, -44, -28, -14, 0, 14, 28, 44, 62] if full else [-12, 0, 12]
    for ph in ang:
        y = 1.532 - .004 * np.cos(np.radians(ph)) + (abs(ph) / 62) ** 2 * .040
        d = np.array([-np.sin(np.radians(ph)), 0, -np.cos(np.radians(ph))])
        k = np.abs(fv[:, 1] - y) < .008
        s = (fv[k] @ d).max()
        c0 = np.array([0, y, 0]) + d * (s - .006)
        ln = L * (1 - .55 * (abs(ph) / 62) ** 1.2)
        q = [c0, c0 + d * .014 + [0, -.020, 0], np.array([c0[0] * .8, y - ln * .55, c0[2] - .012]), np.array([c0[0] * .35, y - ln, c0[2] * .96])]
        h.lock(np.array(q), col_w, .5, 'long', 10, chain=ids, t0=.2, up=d, nblend=.2)
    for sg in (-1, 1):
        c0 = np.array([sg * .006, 1.569, -.1125])
        h.lock(np.array([c0, c0 + [sg * .016, -.002, -.004], c0 + [sg * .032, -.016, .006], c0 + [sg * .036, -.045, .012]]), .0065, .6, 'long', 9, up=(0, .2, -1), nblend=.2)


def iris_of(k):
    return iris(192, *dict(brown=('#3a2216', '#7a4a2c', '#d0a070', '#1a0e0a', '#241510', '#ffe6b0'), grey=('#2f3440', '#6a7488', '#c4cedc', '#15181f', '#1c2028', '#f0f6ff'), green=('#24402c', '#5c8a4a', '#cfe08a', '#101c12', '#182418', '#f6ffc8'),
                                amber=('#5a3010', '#b8701e', '#ffd27a', '#241208', '#30180c', '#fff0b8'))[k], seed=4)


def grandma(out):
    ch = Char('halmae', 'Female', skin='#f3d3bd', seed=3, face=dict(skin='#f3d3bd', brow='#a9a4a8', lash='#5a4a50', eye_h=.72, eye_w=1.0, eye_tilt=-7., jaw=1.02, blush_k=.4, lip='#c9786f', fringe=.36))
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.26); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .46)
    jeogori(ch, '#7f5a86', '#f7efe2', '#4a2c52', 'wide', 'flower', '#d9b9dc')
    chima(ch, '#8f97a8', '#5d6478', '#4a2c52', .05, 'cloud', '#c9cfdd', y1=.13, puff=.15)
    # quilted vest with fur edge
    B = ch.body
    def vest(v):
        x, y, z = v.T
        ax = np.abs(x)
        return np.minimum.reduce([y - 1.10, np.where(z < 0, ax - np.interp(y, [1.1, 1.25, 1.40], [.040, .048, .066]), 1), np.where(y > 1.34, np.hypot(x, z - .01) - .075, 1), np.interp(y, [1.13, 1.18, 1.25, 1.36], [.3, .122, .112, .108]) - ax])
    vs = B.shell(['torso'], vest, off=.0175, it=6, paint='nb', col='#b9566a', pat='flower', patc='#f3cf7a', pk=.8)
    ch.add(vs, 'torso'); ch.add(lining(vs, .003, 'plain', col='#6a2c40', size=(48, 48)))
    w0 = weld(vs, 1e-5)
    for lp in boundary_loops(w0.f):
        q = w0.v[lp]
        if len(lp) > 12:
            ch.add(fur_ring(spline(q[::max(1, len(q) // 30)], 40, True)[:-1], .0085, 7, min(60, 40), seed=3, share='fr'), 'torso')
    shoes(ch, '#e9dfd2', '#7f5a86')
    c, _ = hair_bun(ch, True, 1.0)
    ch.add(tube([c + [-.075, .004, .006], c + [.085, -.004, .006]], .0042, 8, paint='metal'), bone='Head')
    ch.add(sphere(c + [-.080, .004, .006], .0095, 10, 7, 'jade_gem'), bone='Head')
    ch.finish(out, iris_of('brown'), dict(root='#c9c5cb', mid='#dcd9de', tip='#efedf0', shine='#ffffff', dark=np.array([.72, .70, .78])), atlas=1024, density=620, hair_size=(256, 512))


def merchant(out):
    ch = Char('beodeul', 'Female', skin='#fbe0cc', seed=7, face=dict(skin='#fbe0cc', brow='#4a3028', lash='#2c1c1e', eye_h=1.08, eye_w=1.05, eye_tilt=-1., blush_k=.6, lip='#e0705f'))
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.26); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .30)
    jeogori(ch, '#f2c45a', '#fffaf0', '#c2553c', 'roll', 'dots', '#fff3cf', gcol='#d9654a')
    chima(ch, '#5f9a68', '#2f5f48', '#f7e6b8', .035, 'flower', '#a9d49a', y1=.17, puff=.15, apron='#f4ead8')
    shoes(ch, '#f3ead8', '#c2553c')
    c, _ = hair_bun(ch, True, .85)
    h = ch.hair
    h.fringe([(4, 70, -30, 42, -50, 1.475, .020), (18, 70, 34, 42, 52, 1.472, .020), (7, 73, -14, 44, -30, 1.498, .018), (14, 73, 18, 45, 34, 1.500, .017)], lift=.018, tuck=.012)
    # head scarf
    H = ch.head
    ph = np.linspace(-180, 180, 40, endpoint=False)
    lo = np.interp(np.abs(ph), [0, 40, 80, 120, 180], [58, 52, 32, 8, -4])
    R = np.array([H.at(ph, lerp(lo, 89, k), .026 + .010 * np.sin(np.pi * min(k * 1.2, 1))) for k in (1., .75, .5, .25, .06, 0)])
    m = orient_out(loft(R, True, 'nb', col='#c2553c', pat='flower', patc='#ffe0b0', pk=.8, trim='#fff3dc', hem=.012), H.c[None])
    ch.add(m, bone='Head')
    ch.finish(out, iris_of('green'), dict(root='#2a1814', mid='#4a2c20', tip='#8a5434', shine='#c99a78', dark=np.array([.58, .54, .54])), atlas=1024, density=620, hair_size=(256, 512))


def smith(out):
    ch = Char('beomsoe', 'Male', skin='#d9a27c', seed=9, face=dict(skin='#d9a27c', brow='#201818', lash='#201818', eye_h=.90, eye_w=.98, eye_tilt=2., jaw=1.05, blush_k=.25, blush='#c96a4a', lip='#b06a55', fringe=.36))
    B = ch.body
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.28); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.66 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .32)
    jeogori(ch, '#c9bda8', '#c9bda8', '#5a4a40', 'roll', gorm=False)
    baji(ch, '#6a5a52', '#3a2c28')
    # leather apron
    P = []
    for y, w, o in ((1.36, .055, .016), (1.30, .085, .017), (1.22, .105, .018), (1.14, .118, .020)):
        r = B.ring_y(y, 96, o, convex=.8)
        s = np.linspace(.5 - w * 1.45, .5 + w * 1.45, 9)
        P.append(np.stack([np.interp(s, np.arange(96) / 96, r[:, k]) for k in range(3)], 1))
    m = loft(np.array(P), False, 'leather', col='#6a432e')
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    if fn[:, 2].sum() > 0:
        m.f = m.f[:, ::-1]
    ch.add(m, 'torso')
    panel(ch, 'apron', 'Hips', 1.15, .30, .70, [1.15, 1.08, .98, .86, .74, .62, .54], [0, .008, .022, .044, .064, .080, .088], .020, 9, 2, 4, 'leather', col='#6a432e', lin='#4a2c1e', legs=.4)
    for sg in (-1, 1):
        ch.add(tube(spline([(sg * .050, 1.362, -.112), (sg * .062, 1.42, -.068), (sg * .066, 1.468, .0), (sg * .045, 1.44, .068), (0, 1.36, .088)], 14), .0075, 6, paint='leather', col='#4a2c1e', stitch=False, flat=.5), 'torso')
    sash = np.array([B.ring_y(y, 36, o, convex=1.) for y, o in ((1.165, .021), (1.16, .025), (1.12, .026), (1.112, .022))])
    ch.add(loft(sash, True, 'leather', flip=True, col='#4a2c1e'), 'torso')
    ch.add(tube([(.150, 1.13, -.05), (.158, .92, -.06)], .0085, 7, paint='plain', col='#9a6a3c'), bone='Hips')
    ch.add(box_((.050, .050, .092), 'metal', col='#b9c0c8', dark='#4a525c').xform(t=[.150, 1.150, -.055]), bone='Hips')
    shoes(ch, '#4a3a32', '#2c2220')
    h, H = ch.hair, ch.head
    h.cap(CAPLINE, .006)
    spikes(h, [(0, 80, 180, 50, .040, .026), (45, 76, 140, 40, .040, .026), (-45, 76, -140, 40, .040, .026), (180, 50, 180, 0, .034, .028), (150, 46, 152, -4, .034, .026), (-150, 46, -152, -4, .034, .026), (118, 44, 118, -4, .030, .026), (-118, 44, -118, -4, .030, .026),
               (180, 10, 180, -46, .022, .024), (150, 8, 150, -46, .022, .024), (-150, 8, -150, -46, .022, .024), (122, 4, 120, -40, .020, .022), (-122, 4, -120, -40, .020, .022), (86, 40, 90, -6, .022, .020), (-86, 40, -90, -6, .022, .020)])
    h.fringe([(0, 72, -20, 50, -30, 1.655, .022), (4, 72, 14, 50, 14, 1.660, .022), (10, 70, 38, 46, 48, 1.640, .022), (-8, 70, -46, 44, -58, 1.630, .020)], lift=.024, tuck=.020)
    head_band(ch, [(-180, 4), (-120, 10), (-90, 20), (-60, 34), (-30, 41), (0, 43), (30, 41), (60, 34), (90, 20), (120, 10)], .036, .034, 44, 'nb', col='#e9dfcf', fold=8)
    beard(ch, .075, .021)
    ch.finish(out, iris_of('brown'), dict(root='#17120f', mid='#2a201b', tip='#4a3a30', shine='#8f8078', dark=np.array([.55, .52, .52])), atlas=1024, density=620, hair_size=(256, 512))


def box_(s, paint, **kw):
    w, h, d = s
    return extrude_poly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], d, .10, paint=paint, **kw)


def sage(out):
    ch = Char('hunjang', 'Male', skin='#efd0b8', seed=13, face=dict(skin='#efd0b8', brow='#e6e2e6', lash='#6a5c60', eye_h=.70, eye_w=.98, eye_tilt=-8., jaw=1., blush_k=.3, lip='#c08070', fringe=.34))
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.30); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.66 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .52)
    jeogori(ch, '#e8eef0', '#2f4a5a', '#2f4a5a', 'wide', 'cloud', '#b9cdd6', gcol='#4f7a8a')
    B, rig = ch.body, ch.rig
    ys = [1.13, 1.09, 1.02, .92, .80, .66, .52, .38, .26, .19]
    sk = skirt(B.ring_y(1.13, 72, .016, convex=1.), ys, [0, .006, .020, .040, .060, .082, .104, .124, .138, .145], paint='nb', col='#e8eef0', deep='#b9cbd4', trim='#2f4a5a', hem=.045, pat='cloud', patc='#b9cdd6', wave=.026, fold=26, w=.075)
    ring_chains(rig, 'robe', 'Hips', sk, 7, 4, legs=.42, top=.10, stiffness=1., drag=.5, gravity=.6, collide='legs')
    ch.add(sk); ch.add(lining(sk, .003, 'plain', col='#9fb4be', size=(48, 48)))
    sash = np.array([B.ring_y(y, 36, o, convex=1.) for y, o in ((1.165, .020), (1.16, .025), (1.115, .026), (1.107, .021))])
    ch.add(loft(sash, True, 'plain', flip=True, col='#2f4a5a'), 'torso')
    pendant(ch, 'nori', 'Hips', (.06, 1.115, -.150), L=.22, col='#c2553c', deep='#7a2c20', collide='legs')
    baji(ch, '#f1ebe0', '#2f4a5a')
    shoes(ch, '#e9dfd2', '#2c2a30')
    hair_bun(ch, False, .9)
    beard(ch, .26, .019)
    # three-peaked horsehair hat
    H = ch.head
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    g = np.array([0, 1.690, .018])
    for k, (r, h0, h1) in enumerate(((.108, -.02, .125), (.092, .02, .170))):
        pk = .5 + .5 * np.cos(a * 3)
        R = np.array([np.stack([np.sin(a) * r * (1 + .10 * t), h0 + (h1 * (.70 + .30 * pk) - h0) * t, np.cos(a) * r * (1 + .10 * t)], 1) + g for t in (1., .66, .33, 0)])
        m = orient_out(loft(R, True, 'straw', col='#2a252b', dark='#5a505a', n=90, m=22), g[None] + [0, .05, 0])
        ch.add(m, bone='Head'); ch.add(lining(m, .003, 'plain', col='#1a161b', size=(48, 48)), bone='Head')
    head_band(ch, [(-180, 6), (-120, 12), (-90, 22), (-60, 34), (-30, 41), (0, 43), (30, 41), (60, 34), (90, 22), (120, 12)], .034, .024, 44, 'straw', col='#2a252b', dark='#5a505a', n=60, m=6)
    ch.finish(out, iris_of('grey'), dict(root='#dfe0e4', mid='#ecedf0', tip='#ffffff', shine='#ffffff', dark=np.array([.76, .77, .84])), atlas=1024, density=620, hair_size=(256, 512))


def child(out):
    ch = Char('sori', 'Female', skin='#ffe2d0', seed=17, face=dict(skin='#ffe2d0', brow='#4a2c28', lash='#2c1c1e', eye_h=1.18, eye_w=1.12, eye_tilt=-1., jaw=1.02, cheek=1.03, chin=.006, blush_k=.85, lip='#e8756a'))
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.26); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .46)
    jeogori(ch, '#f8d96a', '#e0566a', '#e0566a', 'saek', 'flower', '#fff6d0', gcol='#e0566a')
    chima(ch, '#e0566a', '#a92c4a', '#fbe3a0', .05, 'flower', '#ffb0a8', True, y1=.24, puff=.17)
    shoes(ch, '#fff3e0', '#e0566a')
    end, ids = hair_bun(ch, True, 1., braid=True)
    ch.hair.fringe([(0, 73, -14, 43, -18, 1.492, .022), (4, 73, 6, 44, 8, 1.488, .022), (8, 73, 26, 42, 32, 1.494, .021), (-8, 72, -34, 41, -42, 1.490, .021), (14, 71, 44, 39, 54, 1.478, .018)], lift=.018, tuck=.012)
    b = bow(end + [0, .02, .008], (1, 0, 0), (0, .1, 1), .070, .044, 'nb_ribbon', droop=.014, tilt=.1, col='#e0566a', deep='#a92c4a')
    for m in b:
        put_chain(ch, ids, m, end + [0, .52, 0], .54, 'Head')
    ch.finish(out, iris_of('brown'), dict(root='#1c1210', mid='#382018', tip='#6a3c28', shine='#b98a70', dark=np.array([.58, .54, .54])), atlas=1024, density=620, hair_size=(256, 512))


def peddler(out):
    ch = Char('bobusang', 'Male', skin='#e9bf9c', seed=19, face=dict(skin='#e9bf9c', brow='#33231c', lash='#241a18', eye_h=1.0, eye_w=1.02, eye_tilt=-3., jaw=1.0, blush_k=.35, lip='#c97a68', fringe=.36))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.28); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.66 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .50)
    jeogori(ch, '#4f7f94', '#f3ead8', '#f3ead8', 'slim', 'rhomb', '#8fb9c8', gcol='#d9b06a')
    baji(ch, '#e6dac4', '#c2553c')
    sash = np.array([B.ring_y(y, 36, o, convex=1.) for y, o in ((1.16, .022), (1.155, .027), (1.105, .028), (1.098, .023))])
    ch.add(loft(sash, True, 'nb', flip=True, col='#c2553c', fold=10), 'torso')
    shoes(ch, '#8a6a4a', '#5a4030')
    h = ch.hair
    h.cap(CAPLINE, .006)
    spikes(h, [(180, 60, 180, 10, .026, .028), (145, 56, 148, 6, .026, .028), (-145, 56, -148, 6, .026, .028), (112, 50, 112, 0, .024, .026), (-112, 50, -112, 0, .024, .026), (180, 14, 180, -46, .018, .024), (150, 12, 150, -46, .018, .024), (-150, 12, -150, -46, .018, .024), (120, 6, 118, -40, .018, .022), (-120, 6, -118, -40, .018, .022),
               (84, 42, 88, -8, .020, .020), (-84, 42, -88, -8, .020, .020)])
    h.fringe([(0, 72, -20, 44, -26, 1.620, .022), (4, 72, 8, 45, 10, 1.614, .022), (10, 71, 32, 42, 42, 1.612, .022), (-8, 71, -42, 41, -52, 1.608, .021)], lift=.018, tuck=.012)
    # paeraengi: bamboo hat with cotton balls
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    g0, tl = np.array([0, 1.742, .016]), rot([1, 0, 0], -6)
    rg = lambda r, y: np.stack([np.sin(a) * r, np.full(40, y), np.cos(a) * r], 1) @ tl.T + g0
    ch.add(orient_out(loft(np.array([rg(r, y) for r, y in ((0, .098), (.050, .096), (.085, .080), (.103, .040), (.112, .0))]), True, 'straw'), g0[None]), bone='Head')
    m = loft(np.array([rg(r, y) for r, y in ((.110, .003), (.15, .002), (.19, -.008), (.215, -.022))]), True, 'straw', n=70, m=10)
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    if fn[:, 1].sum() < 0:
        m.f = m.f[:, ::-1]
    ch.add(m, bone='Head'); ch.add(lining(m, .003, 'straw', size=(128, 48)), bone='Head')
    for sg in (-1, 1):
        ch.add(fur_ring([(sg * .118, 1.772, .0), (sg * .135, 1.780, .0), (sg * .152, 1.786, 0), (sg * .166, 1.788, 0)], np.array([.018, .030, .030, .006]), 9, 4, closed=False, bump=.08), bone='Head')
    # wooden pack frame (jige) with goods
    fr = lambda P, r=.012: ch.add(tube(spline(P, 10), r, 7, paint='plain', col='#a9774a'), bone='UpperChest')
    for sg in (-1, 1):
        fr([(sg * .095, 1.62, .115), (sg * .105, 1.40, .125), (sg * .125, 1.10, .130), (sg * .150, .78, .150)])
        fr([(sg * .118, 1.14, .130), (sg * .120, 1.15, .22), (sg * .118, 1.19, .33)], .010)
        ch.add(tube(spline([(sg * .070, 1.445, .10), (sg * .098, 1.462, .01), (sg * .095, 1.38, -.085), (sg * .11, 1.24, -.105), (sg * .135, 1.16, -.02), (sg * .11, 1.14, .11)], 18), .0095, 6, paint='rope', turns=30, flat=.6), 'torso')
    for y in (1.52, 1.30, 1.12):
        fr([(-.115, y, .124), (.115, y, .124)], .009)
    for c, s, col, t in (((0, 1.27, .235), (.24, .15, .17), '#c2553c', 4), ((-.02, 1.41, .225), (.20, .12, .15), '#5f9a68', -6), ((.015, 1.53, .215), (.16, .10, .13), '#e2b04a', 8)):
        b = box_(s, 'nb', col=col, pat='flower', patc='#fff3dc', pk=.5, fold=0)
        ch.add(b.xform(R=rot([0, 1, 0], t), t=c), bone='UpperChest')
        ch.add(tube([(c[0], c[1] + s[1] / 2 + .002, c[2] - s[2] / 2), (c[0], c[1] + s[1] / 2 + .004, c[2] + s[2] / 2), (c[0], c[1] - s[1] / 2, c[2] + s[2] / 2 + .004)], .005, 5, paint='rope', turns=18), bone='UpperChest')
    ch.add(tube([(-.09, 1.60, .20), (.09, 1.60, .20)], .035, 10, paint='straw', col='#e6dac4', dark='#a98a5a'), bone='UpperChest')
    beard(ch, .035, .012, False)
    ch.finish(out, iris_of('amber'), dict(root='#1f1512', mid='#3a261c', tip='#6a4630', shine='#a98a70', dark=np.array([.58, .54, .54])), atlas=1024, density=620, hair_size=(256, 512))


ALL = dict(halmae=grandma, beodeul=merchant, beomsoe=smith, hunjang=sage, sori=child, bobusang=peddler)
if __name__ == '__main__':
    for n in (sys.argv[2].split(',') if len(sys.argv) > 2 else ALL):
        ALL[n](sys.argv[1])
