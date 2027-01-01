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
def nb(c, col='#dddddd', trim=None, pat=None, patc='#ffffff', pk=.3, hem=0., gold_=False, deep=None, fold=12, seed=1, up=False, w=.05, flat=False, pleat=0, line=None):
    """generic hanbok cloth: colour, printed pattern, coloured hem"""
    if flat:                                  # jackets and vests: seen straight from the front or the back, free of seams
        c.dim = (.52, .52)
        c.s, c.t = c.p[:, 0] / .52 + .5, (c.p[:, 1].max() - c.p[:, 1]) / .52
        c.x, c.y = c.s * .52, c.t * .52
    r = cloth(c, col, grad=None if deep is None else (deep, .4, 1.15), folds=0, ao=.5, seed=seed)
    if fold:
        r = strokes(c, r, fold, seed + 2, (0, 1, .05, .9), (62, 118), (.07, .18), (.003, .009), .24) if not flat else strokes(c, r, 9, seed + 2, (.14, .86, .3, .85), (50, 130), (.03, .08), (.0015, .0045), .16, wrap=False)
    x, y = c.x, c.y
    if pat:
        f = dict(flower=lambda: pat_flower(x, y, w, w * .3, 5), cloud=lambda: pat_cloud(x, y, w * 1.3, lw=.0008), dots=lambda: pat_dots(x, y, w * .4, w * .05), rhomb=lambda: pat_rhomb(x, y, w * .6, .0007),
                 star=lambda: pat_star(x, y, w * .7, w * .16))[pat]()
        r = over(r, patc, f * pk)
    if pleat:                                 # pressed pleats: a soft crease, a lit edge
        q = (c.s * pleat) % 1
        r = r * (1 - .30 * smooth(.62, .98, q) * smooth(0, .12, c.t))[:, None]
        r = over(r, '#ffffff', band(q, .0, .10, .05) * .16)
    g = np.zeros(len(x))
    if hem and trim:
        d = y if up else c.dim[1] - y
        r = over(r, trim, smooth(hem + .0008, hem - .0008, d))
        if line:
            r = over(r, line, band(d, hem * .30, hem * .46, .0008) + band(d, hem, hem * 1.12, .0008))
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


def jeogori(ch, col, trim, collar, sleeve='wide', pat=None, patc='#ffffff', hemy=None, gorm=True, gcol=None, seed=1, off=.0085, lie=None):
    B, rig = ch.body, ch.rig
    M_ = ch.sex == 'Male'
    s = 1.075 if M_ else 1.
    y0 = hemy or (1.03 if M_ else 1.090)

    def neck(v):
        x, y, z = v.T
        t = 1.27 if not M_ else 1.33
        w = np.interp(y, [t, t + .035, t + .08, t + .13], [0, .024, .052 * s, .056 * s])
        front = np.where(y > t, np.abs(x) - w, 1)
        cy = 1.34 if not M_ else 1.44
        col_ = np.hypot(x, z - .010) - np.interp(y, [cy, cy + .035], [.02, .064 * s])
        op = np.where(z < -.002, np.minimum(front, np.where(y > cy, col_, 1)), np.where(y > cy + .01, col_, 1))
        return np.minimum(y - y0, op)
    top = B.shell(TOP, under(neck, .135 if M_ else .120), off=off, it=7, fat=(lambda v: .012 * smooth(1.2, 1.05, v[:, 1])) if M_ else (lambda v: .008 * smooth(1.2, 1.08, v[:, 1])), paint='nb', flat=True, col=col, pat=pat, patc=patc, seed=seed)
    ch.add(tuck(top, 1.32 if M_ else 1.22), *TOP)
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
            z1, z2, z3 = lie or ((-.016, -.028, -.028) if M_ else (-.022, -.060, -.124))      # over a full skirt they lie on its slope
            path = [kp + [0, .0, dz], kp + [dx, -.06, z1 + dz], kp + [dx * 1.6, -L * .5, z2 + dz], kp + [dx * 1.3, -L, z3 + dz]]
            ch.add(hang(rig, f'goreum{i}', 'Chest', path, .032, 3, (0, 0, -1), 'nb_ribbon', spring=dict(stiffness=.6, drag=.5, gravity=.8) if M_ and not lie else dict(stiffness=1.4, drag=.55, gravity=.15), share='gor', col=gcol or collar, deep=collar))
        ch.add(bow(kp + [0, 0, -.006], (1, .10, .25), (.2, 0, -1), .070, .032, 'nb_ribbon', droop=.006, tilt=.05, sides=(1,), col=gcol or collar, deep=collar), 'torso')
        ch.add(sphere(kp + [0, 0, -.010], .010, 8, 6, 'plain', col=gcol or collar), 'torso')


def chima(ch, col, deep, trim, hem=.05, pat=None, patc='#ffffff', gold_=False, y1=.16, puff=.17, apron=None):
    B, rig = ch.body, ch.rig
    y0 = 1.115
    ys = [y0, 1.08, 1.03, .96, .86, .74, .60, .46, .33, .22, y1]
    fl = np.interp(ys[::-1], [y1, .33, .60, .86, 1.03, y0], [puff, puff * .97, puff * .80, puff * .52, puff * .17, 0])[::-1]
    sk = skirt(B.ring_y(y0, 84, .009, convex=1.), ys, fl, pleats=21, depth=.016, paint='nb', col=col, deep=deep, trim=trim, hem=hem, pat=pat, patc=patc, gold_=gold_, fold=26, w=.075)
    ring_chains(rig, 'chima', 'Hips', sk, 7, 4, legs=.50, span=.30, top=.10, stiffness=1.0, drag=.5, gravity=.6, collide='legs')
    ch.add(sk)
    ch.add(lining(sk, .003, 'plain', col=deep, size=(48, 48)))
    rb = np.array([B.ring_y(y, 36, .0105, convex=1.) for y in (1.135, 1.115, 1.098)])
    ch.add(loft(rb, True, 'plain', flip=True, col='#fbf3e6'), 'torso')
    if apron:
        ap = overskirt(sk, .335, .665, .70, .005, 5, 'nb', col=apron, trim='#c98a5a', hem=.02, pat='flower', patc='#e2b98c', pk=.35, fold=10, w=.06)
        ch.add(ap)
        ch.add(lining(ap, .002, 'plain', col='#d9cbb4', size=(48, 48)))
        sash = np.array([B.ring_y(y, 36, o, convex=1.) for y, o in ((1.122, .0135), (1.115, .0185), (1.092, .0195), (1.086, .0150))])
        ch.add(loft(sash, True, 'plain', flip=True, col=apron), 'torso')
    return sk


def baji(ch, col, tie, gaiter='#e9dfcf', top=None):
    B = ch.body
    M_ = ch.sex == 'Male'
    ch.add(B.shell(['torso'], lambda v: (top or (1.12 if M_ else 1.08)) - v[:, 1], off=.012, it=5, paint='plain', col=col), 'torso')
    for S, sd in (('L', 0), ('R', 2)):
        ch.add(baggy(ch, S, [.93, .88, .80, .72, .64, .56, .48, .40, .345, .315, .30], [.008, .017, .027, .034, .041, .046, .047, .042, .028, .014, .008], 20, .005, 6, sd, 'nb', col=col, share='trs', fold=16), S + 'leg', smooth_w=2)
        ch.add(B.leg_tube(S, [.335, .33, .30, .24, .18, .13, .10], [.012, .0145, .012, .011, .011, .010, .006], 16, 'wrap_cloth', share='gai', col=gaiter, turns=5), S + 'leg')
        ch.add(B.leg_tube(S, [.338, .334, .318, .314], [.014, .018, .018, .014], 16, 'plain', share='tie', col=tie), S + 'leg')


def shoes(ch, col, toe, sock=True):
    sh = ch.base.body['Shoes_CLOTH']
    m = M(sh['v'], sh['f'], sh['uv'], sh['W'], 'nb_shoe', unwrap=True, col=col, toe=toe)
    if ch.sex == 'Female':
        m = clip(m, lambda v: .10 - v[:, 1])
        for S in 'LR' if sock else '':
            ch.add(ch.body.leg_tube(S, [.60, .45, .30, .20, .13, .08], .004, 14, 'plain', share='sock', col='#fbf6ec'), S + 'leg', S + 'foot')
        n = vnormals(m.v, m.f)
        m.v = m.v + n * .002
        m.v[:, 1] = np.where(m.v[:, 1] < .046, m.v[:, 1], m.v[:, 1])
    else:
        m.v = m.v + vnormals(m.v, m.f) * .0025
    ch.add(m)


RISE = [(0, 34), (20, 34), (40, 28), (56, 16), (68, 3), (78, -8), (88, -4), (100, 3), (120, -20), (145, -38), (180, -42)]      # hairline of a man whose hair is pulled up
CAPLINE = [(-180, -42), (-150, -41), (-125, -28), (-100, 2), (-80, 13), (-55, 33), (-25, 48), (0, 50), (25, 48), (55, 33), (80, 13), (100, 2), (125, -28), (150, -41)]


def hair_bun(ch, low=True, big=1., braid=False, sleek=False):
    h, H = ch.hair, ch.head
    k = (180, -20 if low else (76 if sleek else 40))
    tie = H.at(180, k[1], .030)[0]
    if sleek and low:                     # combed flat from a middle parting, as married women wear it
        h.sweep([(.5, 32), (12, 33), (27, 31), (42, 23), (55, 12), (66, 2), (76, -5), (88, -1), (100, 3), (118, -10), (140, -26), (160, -30), (180, -20)],
                [(0, 32), (0, 56), (0, 82), (180, 74), (180, 50), (180, 24), (180, 0)], k, .013, 9, part=.0075)
    elif sleek:                           # everything pulled up into a topknot
        h.sweep(RISE, None, k, .010, 14, edge=.16)
    else:
        h.cap(CAPLINE, .006)
    for sg in (-1, 1) if not sleek else ():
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


def topknot(ch, th, r, L):
    """a small upright knot of hair wound with a cord"""
    h, H = ch.hair, ch.head
    c = H.at(180, th, .006)[0]
    ax = nz(np.array([0, 1., .10]))
    u, w = np.array([1., 0, 0]), nz(np.cross(ax, [1., 0, 0]))
    for R_, z, hw in ((r * .52, L * .18, r * .62), (r * .60, L * .55, r * .60), (r * .34, L * .92, r * .52)):
        t = np.linspace(0, 2 * np.pi, 13)
        P = c + u * (np.cos(t) * R_)[:, None] + w * (np.sin(t) * R_)[:, None] + ax * z
        m = h.lock_path(P, np.full(13, hw), .9, nz(P - c - ax * z + ax * .01), (.1, .6))
        m.W = np.zeros((len(m.v), len(ch.rig.names)))
        m.W[:, ch.rig.id('Head')] = 1
    ch.add(tube(spline(np.array([c + u * np.cos(a) * r * .86 + w * np.sin(a) * r * .86 + ax * L * .10 for a in np.linspace(0, 2 * np.pi, 13)]), 24), .0045, 6, paint='plain', col='#b9476e'), bone='Head')


def side_locks(h, y=1.412, w=.0115):
    """loose strands in front of the ears"""
    for sg in (-1, 1):
        h.fringe([(sg * 34, 58, sg * 60, 24, sg * 76, y, w), (sg * 38, 50, sg * 68, 16, sg * 80, y + .026, w * .7)], lift=.015, tuck=.010, prof='long')


def beard(ch, L, col_w=.020, full=True):
    """locks from chin and jaw"""
    h, H = ch.hair, ch.head
    ids = ch.rig.chain('beard', 'Head', [(0, 1.515, -.085), (0, 1.515 - L * .5, -.110), (0, 1.515 - L, -.105)], stiffness=1.3, drag=.5, gravity=.4)
    fv = np.vstack([p['v'] for k, p in ch.base.face.items() if k.startswith('Face_SKIN')])
    ang = [-62, -44, -28, -14, 0, 14, 28, 44, 62] if full else [-7, 0, 7]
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
        c0 = np.array([sg * .004, 1.569, -.1125])
        if full:
            h.lock(np.array([c0, c0 + [sg * .016, -.002, -.004], c0 + [sg * .032, -.016, .006], c0 + [sg * .036, -.045, .012]]), .0060, .6, 'long', 9, up=(0, .2, -1), nblend=.2)
        else:                             # waxed tips that turn up
            h.lock(np.array([c0, c0 + [sg * .013, -.0035, -.0035], c0 + [sg * .027, -.0070, .003], c0 + [sg * .037, .0005, .011]]), .0046, .6, 'long', 9, up=(0, .2, -1), nblend=.2)


def iris_of(k):
    return iris(192, *dict(brown=('#3a2216', '#7a4a2c', '#d0a070', '#1a0e0a', '#241510', '#ffe6b0'), grey=('#2f3440', '#6a7488', '#c4cedc', '#15181f', '#1c2028', '#f0f6ff'), green=('#24402c', '#5c8a4a', '#cfe08a', '#101c12', '#182418', '#f6ffc8'),
                                sea=('#16384a', '#2f8fa0', '#a8f0dc', '#0c1c28', '#122a34', '#e8fff4'),
                                amber=('#5a3010', '#b8701e', '#ffd27a', '#241208', '#30180c', '#fff0b8'))[k], seed=4)


def grandma(out):
    ch = Char('halmae', 'Female', long=True, skin='#f3d3bd', seed=3, face=dict(skin='#f3d3bd', brow='#a9a4a8', lash='#5a4a50', eye_h=.72, eye_w=1.0, eye_tilt=-7., jaw=1.02, blush_k=.4, lip='#c9786f', fringe=.30, fringe_k=.25, age=.8))
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.26); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .46)
    jeogori(ch, '#7f5a86', '#f7efe2', '#4a2c52', 'wide', 'flower', '#d9b9dc')
    chima(ch, '#8f97a8', '#5d6478', '#4a2c52', .05, 'cloud', '#c9cfdd', y1=.13, puff=.15)
    # quilted vest with fur along the front, the hem and the armholes
    B = ch.body
    def vest(v):
        x, y, z = v.T
        ax = np.abs(x)
        return np.minimum.reduce([y - 1.100, np.where(z < 0, ax - np.interp(y, [1.10, 1.18, 1.25, 1.30, 1.345], [.046, .047, .054, .062, .074]), 1),
                                  np.where(y > 1.335, np.hypot(x, z - .010) - np.interp(y, [1.335, 1.36], [.050, .074]), 1), np.interp(y, [1.12, 1.17, 1.24, 1.34], [.30, .138, .131, .127]) - ax])
    vs = B.shell(TOP, vest, off=.021, it=7, fat=lambda v: .004 * smooth(1.2, 1.1, v[:, 1]), paint='nb', flat=True, col='#b9566a', pat='flower', patc='#f3cf7a', pk=.8)
    ch.add(vs, *TOP); ch.add(lining(vs, .003, 'plain', col='#6a2c40', size=(48, 48)))
    vt = Bvh(vs.v, vs.f)
    e = np.array([(.045, 1.366, .058), (.072, 1.346, .012), (.071, 1.318, -.036), (.060, 1.270, -.080), (.050, 1.200, -.118), (.047, 1.140, -.112), (.046, 1.103, -.100)])
    P = spline(np.vstack([e[::-1] * [-1, 1, 1], [(0, 1.372, .075)], e]), 72)
    Q, N, _, _ = vt.near(P)
    ch.add(fur_ring(Q + N * .002, .0088, 7, 72, closed=False, seed=3, share='fr'), 'torso')
    r = B.ring_y(1.103, 56, .0225, convex=1.)
    r = np.roll(r, -28, 0)                                   # starts and ends in front
    r = r[(r[:, 2] > 0) | (np.abs(r[:, 0]) > .046)]
    ch.add(fur_ring(r, .0082, 7, 52, closed=False, seed=5, share='fr'), 'torso')
    for S in 'LR':
        ch.add(fur_ring(B.ring_x(.128 * (-1 if S == 'L' else 1), 20, .0195, S + 'arm'), .0078, 7, 34, seed=7, share='fr'), *TOP)
    shoes(ch, '#e9dfd2', '#7f5a86')
    c, _ = hair_bun(ch, True, 1.0, sleek=True)
    ch.add(tube([c + [-.075, .004, .006], c + [.085, -.004, .006]], .0042, 8, paint='metal'), bone='Head')
    ch.add(sphere(c + [-.080, .004, .006], .0095, 10, 7, 'jade_gem'), bone='Head')
    ch.finish(out, iris_of('brown'), dict(root='#c9c5cb', mid='#dcd9de', tip='#efedf0', shine='#ffffff', dark=np.array([.72, .70, .78])), atlas=1024, density=620, hair_size=(256, 512))


def merchant(out):
    ch = Char('beodeul', 'Female', long=True, skin='#fbe0cc', seed=7, face=dict(skin='#fbe0cc', brow='#4a3028', lash='#2c1c1e', eye_h=1.08, eye_w=1.05, eye_tilt=-1., blush_k=.6, lip='#e0705f'))
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.26); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .30)
    jeogori(ch, '#f2c45a', '#fffaf0', '#c2553c', 'roll', 'dots', '#fff3cf', gcol='#d9654a')
    chima(ch, '#5f9a68', '#2f5f48', '#f7e6b8', .035, 'flower', '#a9d49a', y1=.17, puff=.15, apron='#f4ead8')
    shoes(ch, '#f3ead8', '#c2553c')
    c, _ = hair_bun(ch, True, .85, sleek=True)
    h = ch.hair
    side_locks(h)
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
    h.sweep(RISE, None, (180, 74), .011, 13, edge=.16)
    topknot(ch, 74, .030, .052)
    h.fringe([(10, 60, 20, 42, 24, 1.640, .012), (6, 60, 8, 43, 6, 1.652, .010), (14, 58, 34, 38, 44, 1.634, .010)], lift=.024, tuck=.016)
    spikes(h, [(62, 24, 74, -14, .012, .012), (-62, 24, -74, -14, .012, .012), (150, -20, 152, -50, .020, .014), (-164, -20, -164, -52, .020, .014), (178, -20, 176, -50, .022, .013), (122, -8, 122, -34, .016, .011), (-128, -10, -130, -38, .016, .012)])
    line = [(-180, 0), (-120, 6), (-90, 13), (-60, 23), (-30, 31), (0, 33), (30, 31), (60, 23), (90, 13), (120, 6)]
    head_band(ch, line, .034, lambda p: .0125 + .004 * smooth(60, 120, np.abs(p)), 44, 'nb', col='#e9dfcf', fold=8)
    kn = H.at(180, 0, .024)[0]
    ch.add(sphere(kn, .015, 10, 7, 'nb', col='#e9dfcf', fold=3), bone='Head')
    for i, (dx, L) in enumerate(((.030, .15), (-.026, .11))):
        ch.add(hang(ch.rig, f'band{i}', 'Head', [kn, kn + [dx * .6, -.010, .022], kn + [dx, -L * .5, .040], kn + [dx * 1.2, -L, .038]], .024, 3, (0, 0, 1), 'nb', spring=dict(stiffness=.7, drag=.4, gravity=.6), col='#e9dfcf', fold=6))
    beard(ch, .075, .021)
    ch.finish(out, iris_of('brown'), dict(root='#17120f', mid='#2a201b', tip='#4a3a30', shine='#8f8078', dark=np.array([.55, .52, .52])), atlas=1024, density=620, hair_size=(256, 512))


def box_(s, paint, **kw):
    w, h, d = s
    return extrude_poly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], d, .10, paint=paint, **kw)


def sage(out):
    ch = Char('hunjang', 'Male', long=True, skin='#efd0b8', seed=13, face=dict(skin='#efd0b8', brow='#e6e2e6', lash='#6a5c60', eye_h=.70, eye_w=.98, eye_tilt=-8., jaw=1., blush_k=.3, lip='#c08070', fringe=.32, fringe_k=.3, age=.85))
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.30); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.66 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .52)
    jeogori(ch, '#e8eef0', '#2f4a5a', '#2f4a5a', 'wide', 'cloud', '#b9cdd6', gcol='#4f7a8a', hemy=1.125, lie=(-.018, -.050, -.090))
    B, rig = ch.body, ch.rig
    ys = [1.13, 1.09, 1.02, .92, .80, .66, .52, .38, .26, .19]
    sk = skirt(B.ring_y(1.13, 72, .016, convex=1.), ys, [0, .006, .020, .040, .060, .082, .104, .124, .138, .145], paint='nb', col='#e8eef0', deep='#b9cbd4', trim='#2f4a5a', hem=.045, pat='cloud', patc='#b9cdd6', wave=.026, fold=26, w=.075)
    ring_chains(rig, 'robe', 'Hips', sk, 7, 4, legs=.66, calf=.55, span=.30, top=.10, stiffness=1., drag=.5, gravity=.6, collide='legs')
    ch.add(sk); ch.add(lining(sk, .003, 'plain', col='#9fb4be', size=(48, 48)))
    sash = np.array([B.ring_y(y, 36, o, convex=1.) for y, o in ((1.165, .020), (1.16, .025), (1.115, .026), (1.107, .021))])
    ch.add(loft(sash, True, 'plain', flip=True, col='#2f4a5a'), 'torso')
    pendant(ch, 'nori', 'Hips', (.06, 1.115, -.150), L=.22, col='#c2553c', deep='#7a2c20', collide='legs')
    baji(ch, '#f1ebe0', '#2f4a5a', top=.93)
    shoes(ch, '#e9dfd2', '#2c2a30')
    hair_bun(ch, False, .9, sleek=True)
    beard(ch, .26, .019)
    # three-peaked horsehair hat
    H = ch.head
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    g = np.array([0, 1.680, .018])
    for k, (r, h0, h1) in enumerate(((.108, -.02, .125), (.092, .02, .170))):
        pk = .5 + .5 * np.cos(a * 3)
        R = np.array([np.stack([np.sin(a) * r * (1 + .10 * t), h0 + (h1 * (.70 + .30 * pk) - h0) * t, np.cos(a) * r * (1 + .10 * t)], 1) + g for t in (1., .66, .33, 0)])
        m = orient_out(loft(R, True, 'straw', col='#2a252b', dark='#5a505a', n=90, m=22), g[None] + [0, .05, 0])
        ch.add(m, bone='Head'); ch.add(lining(m, .003, 'plain', col='#1a161b', size=(48, 48)), bone='Head')
    head_band(ch, [(-180, 5), (-120, 10), (-90, 17), (-60, 27), (-30, 33.5), (0, 35), (30, 33.5), (60, 27), (90, 17), (120, 10)], .036, .024, 44, 'straw', col='#2a252b', dark='#5a505a', n=60, m=6)
    ch.finish(out, iris_of('grey'), dict(root='#dfe0e4', mid='#ecedf0', tip='#ffffff', shine='#ffffff', dark=np.array([.76, .77, .84])), atlas=1024, density=620, hair_size=(256, 512))


def child(out):
    ch = Char('sori', 'Female', long=True, skin='#ffe2d0', seed=17, face=dict(skin='#ffe2d0', brow='#4a2c28', lash='#2c1c1e', eye_h=1.18, eye_w=1.12, eye_tilt=-1., jaw=1.02, cheek=1.03, chin=.006, blush_k=.85, lip='#e8756a'))
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.26); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .46)
    jeogori(ch, '#f8d96a', '#e0566a', '#e0566a', 'saek', 'flower', '#fff6d0', gcol='#94407e')
    chima(ch, '#e0566a', '#a92c4a', '#fbe3a0', .05, 'flower', '#ffb0a8', True, y1=.24, puff=.17)
    shoes(ch, '#fff3e0', '#e0566a')
    end, ids = hair_bun(ch, True, 1., braid=True, sleek=True)
    side_locks(ch.hair)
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
    h.sweep(RISE, None, (180, 76), .011, 13, edge=.16)
    spikes(h, [(62, 24, 76, -16, .012, .012), (-62, 24, -76, -16, .012, .012), (170, -20, 172, -52, .020, .014), (-150, -20, -152, -48, .020, .013), (126, -8, 126, -36, .016, .011)])
    h.fringe([(0, 54, -18, 40, -26, 1.620, .020), (4, 54, 7, 40, 10, 1.614, .020), (10, 53, 30, 38, 42, 1.612, .020), (-10, 53, -40, 37, -52, 1.608, .019)], lift=.013, tuck=.011)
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
        ch.add(fur_ring([(sg * .112, 1.770, .0), (sg * .116, 1.772, .0), (sg * .133, 1.779, .0), (sg * .150, 1.785, 0), (sg * .164, 1.789, 0), (sg * .167, 1.790, 0)], np.array([.001, .019, .030, .030, .017, .001]), 9, 6, closed=False, bump=.08), bone='Head')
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
    beard(ch, .046, .0085, False)
    ch.finish(out, iris_of('amber'), dict(root='#1f1512', mid='#3a261c', tip='#6a4630', shine='#a98a70', dark=np.array([.58, .54, .54])), atlas=1024, density=620, hair_size=(256, 512))


def felt_hat(ch, g0, tilt, r0, h, brim, col='#1f1c2a', trim='#d9a24e', lift=.012, back=0.):
    """jeonnip: round crown of black felt, wide soft brim edged with metal"""
    a = np.linspace(0, 2 * np.pi, 44, endpoint=False)
    R_ = rot([1, 0, 0], tilt)
    g0 = np.asarray(g0, float)
    rg = lambda r, y: np.stack([np.sin(a) * r, np.full(44, y) if np.isscalar(y) else y, np.cos(a) * r], 1) @ R_.T + g0
    ch.add(orient_out(loft(np.array([rg(r0 * k, h * q) for k, q in ((0, 1.), (.42, .985), (.74, .90), (.93, .62), (1., .28), (1.02, 0))]), True, 'felt', col=col), g0[None]), bone='Head')
    wave = lambda k: lift * k * np.cos(a * 2) - back * k * np.maximum(np.cos(a), 0)
    rs = np.linspace(r0 * .98, brim, 6)
    m = loft(np.array([rg(r, .004 - .035 * ((r - r0) / (brim - r0)) ** 2 + wave((r - r0) / (brim - r0))) for r in rs]), True, 'felt', col=col)
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    if fn[:, 1].sum() < 0:
        m.f = m.f[:, ::-1]
    ch.add(m, bone='Head')
    ch.add(lining(m, .003, 'plain', col='#7a2a34', size=(48, 48)), bone='Head')
    e = rg(brim, .004 - .035 + wave(1.))
    ch.add(tube(np.vstack([e, e[:1]]), .0034, 6, paint='metal', col=trim), bone='Head')
    b = rg(r0 * 1.03, .012)
    ch.add(tube(np.vstack([b, b[:1]]), .0065, 7, paint='rope', col='#d9a24e', dark='#8a5a2c', turns=60), bone='Head')
    return rg


@painter
def felt(c, col='#1f1c2a'):
    r = np.tile(C(col), (len(c.s), 1)) * (.90 + .20 * fbm(c.s * 60, c.t * 40, 3, 5))[:, None]
    return shade_ao(c, lerp(r, r * 1.7, (smooth(.5, .0, c.t) * .35)[:, None]), .45), .1


@painter
def plume(c, col='#2f8f8a', tip='#1d2f6e', eye='#e8b84a'):
    """a peacock feather: vane with fine barbs, an eye near the tip"""
    u, t = (c.s - .5) * 2, c.t
    r = lerp(C(col), C('#7fc24a'), (np.abs(u) * .7)[:, None]) * (.82 + .30 * smooth(.2, .8, np.abs(((t * 46 - np.abs(u) * 5) % 1) - .5) * 2))[:, None]
    d = np.hypot(u * .55, (t - .80) * 2.6)
    for R, k in ((.42, eye), (.30, '#2f9fb0'), (.17, tip)):
        r = over(r, k, aa(d - R, .03))
    return over(r, '#f3e2b0', aa(np.abs(u) - .05, .03) * (t < .7)), 0.


def captain(out):
    """마루: master of the sky ship. A navy coat with pleated skirt, felt hat with a peacock plume, red scarf, spyglass"""
    ch = Char('maru', 'Female', long=True, skin='#e6b08c', seed=23, face=dict(skin='#e6b08c', brow='#2c2a3c', lash='#1f1c28', eye_h=.90, eye_w=1.05, eye_tilt=5., jaw=1.0, blush_k=.42, blush='#d9705a', lip='#c85f50', fringe=.32))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.26); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .46)
    jeogori(ch, '#2a4a86', '#2a4a86', '#c2402f', 'slim', 'rhomb', '#6f97d6', gorm=False)
    for S in 'LR':                                           # leather bracers over the cuffs
        ch.add(B.sleeve(S, np.array([.386, .394, .43, .474, .488]), [.022, .028, .026, .024, .012], 16, paint='leather', col='#5a3626'), S + 'arm', smooth_w=2)
    ys = [1.118, 1.09, 1.04, .97, .88, .79, .70, .62, .56]
    sk = skirt(B.ring_y(1.118, 96, .014, convex=1.), ys, [0, .008, .024, .046, .072, .096, .118, .136, .146], pleats=32, depth=.014, paint='nb', col='#2a4a86', deep='#1b2f5e', trim='#c2402f', hem=.040, line='#e9b85a', fold=0, pleat=32)
    ring_chains(rig, 'chima', 'Hips', sk, 7, 3, legs=.62, span=.30, top=.10, stiffness=1.0, drag=.5, gravity=.6, collide='legs')
    ch.add(sk); ch.add(lining(sk, .003, 'plain', col='#8f2f2a', size=(48, 48)))
    baji(ch, '#e9e0d2', '#c2402f', gaiter='#4b2f24', top=.92)
    shoes(ch, '#4b2f24', '#c98c43', sock=False)
    for S in 'LR':                                           # tall boots with a turned-down edge
        ch.add(B.leg_tube(S, [.395, .390, .372, .358, .30, .22, .15, .10, .07], [.030, .040, .040, .026, .021, .017, .015, .015, .012], 18, 'leather', share='boot', col='#4b2f24'), S + 'leg', S + 'foot')
    sash = np.array([B.ring_y(y, 44, o, convex=1.) for y, o in ((1.180, .015), (1.174, .021), (1.155, .022), (1.138, .022), (1.120, .022), (1.106, .023), (1.098, .017))])
    ch.add(loft(sash, True, 'nb', flip=True, col='#c2402f', deep='#8f2a26', fold=14), 'torso')
    belt = np.array([B.ring_y(y, 44, o, convex=1.) for y, o in ((1.155, .021), (1.152, .033), (1.138, .035), (1.124, .033), (1.121, .021))])
    ch.add(loft(belt, True, 'leather', flip=True, col='#4b2f24'), 'torso')
    f = B.ring_y(1.138, 96, .034, convex=1.)[48]
    ch.add(sphere(f, .017, 12, 8, 'metal'), 'torso')
    pendant(ch, 'compass', 'Hips', (.075, 1.118, -.128), L=.15, col='#e9b85a', deep='#a8702c', collide='legs')
    # spyglass at the hip
    q = np.array([-.158, 1.055, .020])
    d = nz(np.array([-.14, -1., .26]))
    for a, b, r, k in ((.045, -.075, .0190, 'leather'), (-.075, -.150, .0160, 'metal'), (-.150, -.205, .0132, 'metal')):
        ch.add(tube([q - d * a, q - d * b], r, 12, paint=k, **(dict(col='#6b4632') if k == 'leather' else {})), bone='Hips')
    for a, r in ((.048, .0212), (-.074, .0205), (-.150, .0176), (-.206, .0150)):
        ch.add(tube([q - d * (a + .004), q - d * (a - .004)], r, 12, paint='metal'), bone='Hips')
    # scarf: wound round the neck, two ends in the wind
    n0 = np.array([0, 1.385, .012])
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    for k, (r, y, w) in enumerate(((.069, .000, .021), (.074, -.024, .023))):
        P = n0 + np.stack([np.sin(a) * r, y + .010 * np.cos(a) + .004 * np.sin(a * 2 + k), np.cos(a) * r * .98 - .004], 1)
        ch.add(fur_ring(P, w, 9, 30, bump=.07, seed=3 + k, paint='nb', col='#d9493a', deep='#9a2a2c', fold=10), 'torso')
    for i, (dx, L, dz) in enumerate(((.030, .46, .0), (-.034, .36, .012))):
        k = n0 + [dx * .8, -.006, .070]
        ch.add(hang(rig, f'scarf{i}', 'UpperChest', [k, k + [dx * .7, -.05, .055], k + [dx * 1.4, -L * .5, .105 + dz], k + [dx * 2., -L, .120 + dz]], np.interp(np.linspace(0, 1, 14), [0, .25, 1], [.034, .062, .080]), 4, (0, .2, 1), 'nb', spring=dict(stiffness=.45, drag=.35, gravity=.55, collide='back'), share='scarf', col='#d9493a', deep='#9a2a2c', trim='#f3d58a', hem=.02, fold=12), )
    # hair: a long tail tied low, a sweep of fringe under the hat
    end, ids = hair_bun(ch, True, 1., braid=True, sleek=True)
    side_locks(ch.hair, 1.400, .0125)
    ch.hair.fringe([(2, 60, -20, 40, -30, 1.478, .021), (6, 60, 2, 42, -6, 1.492, .019), (12, 60, 26, 40, 36, 1.474, .022), (17, 58, 44, 37, 55, 1.462, .019), (-6, 59, -42, 38, -54, 1.464, .019)], lift=.013, tuck=.010)
    for m in bow(end + [0, .02, .008], (1, 0, 0), (0, .1, 1), .060, .034, 'nb_ribbon', droop=.012, tilt=.1, col='#d9493a', deep='#9a2a2c'):
        put_chain(ch, ids, m, end + [0, .52, 0], .54, 'Head')
    # hat, plume and beads
    g0 = np.array([0, 1.612, .024])
    rg = felt_hat(ch, g0, -7, .108, .092, .214, back=.020)
    top = g0 + np.array([0, .094, .0]) + [0, 0, .010]
    ch.add(sphere(top, .0125, 12, 8, 'metal'), bone='Head'); ch.add(sphere(top + [0, .016, 0], .0085, 10, 7, 'ember_gem'), bone='Head')
    s0 = g0 + np.array([.097, .040, .020])
    for k, (e, w) in enumerate((((.205, .165, .135), .052), ((.235, .105, .175), .044))):
        P = spline(np.array([s0, s0 + np.array([.045, .060, .035]) * (1 - .3 * k), s0 + np.array(e) * .72, s0 + np.array(e)]), 16)
        ch.add(ribbon(P, np.tile(nz(np.array([-.6, .8, -.1])), (16, 1)), np.interp(np.linspace(0, 1, 16), [0, .15, .72, .90, 1], [.004, .018, w, w * .9, .006]), .0025, 'plume', cross=3), bone='Head')
    ch.add(sphere(s0, .013, 10, 7, 'metal'), bone='Head')
    for sg in (-1, 1):                                       # strings of beads under the chin
        pts = spline(np.array([(sg * .100, 1.606, .010), (sg * .098, 1.540, -.020), (sg * .078, 1.452, -.052), (sg * .030, 1.400, -.092), (0, 1.392, -.098)]), 15)
        for j, c in enumerate(pts[1:]):
            ch.add(sphere(c, .0052 if j % 3 else .0072, 7, 5, 'ember_gem' if j % 3 == 0 else 'plain', **({} if j % 3 == 0 else dict(col='#e9b85a'))), bone='Head')
    ch.finish(out, iris_of('sea'), dict(root='#181c30', mid='#26335a', tip='#4a78b0', shine='#a8d4ff', dark=np.array([.55, .55, .64])), atlas=1024, density=620, hair_size=(256, 512))


ALL = dict(maru=captain, halmae=grandma, beodeul=merchant, beomsoe=smith, hunjang=sage, sori=child, bobusang=peddler)
if __name__ == '__main__':
    for n in (sys.argv[2].split(',') if len(sys.argv) > 2 else ALL):
        ALL[n](sys.argv[1])
