"""흰뫼 사람들: 화덕지기 구들할멈, 범 모자를 쓴 다온, 수비대장이자 대장장이 쇠비, 말을 끊은 묵언스님, 심마니 어인마니."""
import sys
import numpy as np
from build import Char
from mesh import *
from garment import *
from paint import painter, C, cloth, over, band, shade_ao, strokes, gild, pat_wave, pat_flower, pat_dots, pat_cloud, pat_rhomb, vnoise, fbm, ridge, aa
from characters.common import *
from characters.npc import jeogori, chima, baji, shoes, hair_bun, side_locks, beard, topknot, iris_of, box_, straw, RISE
from characters.isle import kerchief, whiskers, basket, knit, sprig, is_apron, is_wicker, is_edge
from characters.yeoul import facing
from embroidery import Sheet, blossom, leaf

WOLF, HARE, BADGER = dict(col='#a7adbd', deep='#5b6076'), dict(col='#fbf7f2', deep='#c7cbdd'), dict(col='#8a6a50', deep='#46322c')


# ================================================================ cloth and things
@painter
def no_nubi(c, col='#b8502f', deep=None, w=.0125, hem=0., trim=None, flat=False, stitch='#fff2dc', seed=1, pat=None, patc='#f3cf7a', line=None):
    """cotton wadding between two cloths, sewn down in rows: soft rolls, a running stitch in every valley"""
    if flat:
        c.dim = (.60, .60)
        c.s, c.t = c.p[:, 0] / .60 + .5, (c.p[:, 1].max() - c.p[:, 1]) / .60
        c.x, c.y = c.s * .60, c.t * .60
    r = cloth(c, col, grad=None if deep is None else (deep, .25, 1.15), folds=0, ao=.5, seed=seed)
    r = strokes(c, r, 9, seed + 2, (.1, .9, .1, .9), (78, 102), (.05, .12), (.0018, .005), .16, wrap=not flat)
    if pat:
        r = over(r, patc, pat_flower(c.x, c.y, .046, .0125, 5) * .85)
        r = over(r, '#fff6e2', pat_dots(c.x + .023, c.y + .012, .046, .0022) * .8)
    u = np.abs((c.x / w) % 1 - .5) * 2
    r = r * (1.07 - .30 * u ** 3.2)[:, None]
    r = over(r, stitch, smooth(.90, .96, u) * (((c.y / .0062) % 1) < .55) * .55)
    if hem:
        y = c.dim[1] - c.y
        r = over(r, trim or deep or '#3a2a30', smooth(hem + .0008, hem - .0008, y))
        g = band(y, hem + .0014, hem + .0034, .0004)
        if line:
            r = over(r, line, band(y, hem * .42, hem * .42 + .0022, .0004) * .9)
        return gild(r, c, g)
    return r, 0.


@painter
def no_cap(c, col='#23202e', n=7, seed=2):
    """black silk, flowers pressed on it in gold leaf, a red silk edge"""
    y = c.dim[1] - c.y
    r = cloth(c, col, folds=0, ao=.45, seed=seed)
    r = over(r, '#4a4562', pat_cloud(c.x, c.y, .05) * .5)
    W = c.dim[0] / n
    u = (c.x % W) - W / 2
    k = np.maximum(pat_flower(u, y - .045, 9., .0155, 6), pat_flower(((c.x + W / 2) % W) - W / 2, y - .082, 9., .0115, 5))
    k = np.maximum(k, band(np.hypot(u, y - .045), .0190, .0205, .0004))
    r = over(r, '#c8323c', smooth(.0135, .0125, y))
    return gild(r, c, np.maximum(k, band(y, .0135, .0160, .0004)))


@painter
def no_tiger(c, base='#f0a935', pale='#fff1d2', ink='#2a1c26'):
    """a child's winter hood made like the head of a tiger; eyes, nose and ears are sewn on as pieces"""
    x, y, z = c.p[:, 0], c.p[:, 1] - 1.53, c.p[:, 2] - .010
    al = np.degrees(np.arctan2(np.abs(x), -z))                          # 0 front .. 180 back
    r = cloth(c, base, folds=0, ao=.45, seed=4)
    r = lerp(r, np.tile(C('#ffc75e'), (len(x), 1)), (smooth(.02, .12, y) * .45)[:, None])
    r = strokes(c, r, 12, 5, (.0, 1., .05, .95), (70, 110), (.03, .08), (.0015, .004), .16, wrap=False)
    # from the ridge at the back wedges run round to the sides, long and short by turns
    for i, (y0, w, L) in enumerate(((-.088, .0090, 74), (-.056, .0105, 50), (-.020, .0115, 82), (.018, .0110, 52), (.056, .0110, 80), (.092, .0085, 60))):
        k = (180 - al) / L
        d = np.abs(y - (y0 - .026 * np.clip(k, 0, 1.2) ** 1.6))
        t = w * np.clip(1 - np.clip(k, 0, 9) ** 1.25, 0, 1)
        r = over(r, ink, smooth(.0009, -.0009, d - t) * (k < 1.) * .96)
    # two short ones on each cheek
    for y0, a0, a1, w in ((.020, 46, 84, .0070), (-.012, 50, 86, .0066)):
        q = np.clip((al - a0) / (a1 - a0), 0, 1)
        r = over(r, ink, smooth(.0009, -.0009, np.abs(y - y0 - .010 * q) - w * np.sin(np.pi * q ** .7) ** .8) * (al > a0) * (al < a1) * .96)
    e = c.dim[1] - c.y
    return gild(r, c, band(e, .0035, .0055, .0004))


@painter
def no_ear(c, ink='#2a1c26'):
    r = cloth(c, '#efae3e', folds=0, ao=.4, seed=4)
    d = np.hypot(c.s - .5, c.t - .5) * 2
    return over(r, ink, smooth(.72, .80, d)), 0.


@painter
def no_gasa(c, col='#8e3626', deep='#5c1f1c'):
    """the cloth over a monk's shoulder: fields of brown red divided by dykes, as rice land is"""
    c.dim = (.70, .70)
    c.s, c.t = c.p[:, 0] / .70 + .5, (c.p[:, 1].max() - c.p[:, 1]) / .70
    x, y = c.s * .70, c.t * .70
    u, v = x * .97 + y * .24, -x * .24 + y * .97
    c.x, c.y = u, v
    r = cloth(c, col, grad=(deep, .2, 1.1), folds=0, ao=.5, seed=6)
    W = .086
    i = np.floor(u / W)
    a = (v + .37 * vnoise(i * 3.3 + .5, i * 0 + 2.5, 4)) % .26
    cut = np.where(i % 2 == 0, .172, .096)                                  # a long field and a short one by turns
    r = r * (.92 + .12 * vnoise(i * 5.3 + .5, (a > cut) * 7.1 + .5, 9))[:, None]
    d = np.minimum(W * (.5 - np.abs((u / W) % 1 - .5)), np.minimum(np.abs(a - cut), np.minimum(a, .26 - a)))
    r = over(r, '#6a2420', smooth(.0100, .0090, d) * .75)
    r = r * (1 - .30 * smooth(.0025, .0, np.abs(d - .0096)))[:, None]
    return gild(r, c, band(d, .0044, .0056, .0004) * .85)


@painter
def no_stubble(c, col='#8f8d98'):
    """the shadow of hair that was shaved this morning"""
    r = np.tile(C(col), (len(c.s), 1)) * (.94 + .12 * fbm(c.s * 90, c.t * 60, 3, 4))[:, None]
    return shade_ao(c, r, .3), .33


@painter
def no_plaque(c, text='묵언'):
    """a small board of jujube wood, two syllables cut into it"""
    from beasts3 import written
    x, y = c.p[:, 0], c.p[:, 1]
    g = ridge(x * 60 + 3, y * 9, 3, 4)
    r = lerp(np.tile(C('#a8683c'), (len(x), 1)), C('#6a3a22'), (smooth(.5, .95, g) * .6)[:, None])
    front = c.n[:, 2] < -.5
    r = over(r, '#2a1712', written(text, -x, y, 0., .034, .034) * front * .95)
    r = r * (1 - .35 * smooth(.0030, .0, np.minimum(.024 - np.abs(x), .042 - np.abs(y))))[:, None]
    return shade_ao(c, r, .4), .2


@painter
def no_hide(c, col='#a8693c', deep='#6a3a24', spots=True):
    """deer hide with its hair on, white flecks"""
    r = np.tile(C(col), (len(c.s), 1))
    f = fbm(c.x * 30, c.y * 90, 4, 3)
    r = lerp(r, C(deep), smooth(.42, .75, f)[:, None])
    r = over(r, '#d9a070', smooth(.44, .30, f) * .5)
    if spots:
        r = over(r, '#fff0d8', smooth(.0078, .0055, pat_cell(c.x, c.y, .034)) * .9)
    return shade_ao(c, r, .5), .2


def pat_cell(x, y, w):
    """distance to the nearest of many scattered points"""
    d = np.full(len(x), 9.)
    i, j = np.floor(x / w), np.floor(y / w)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            p, q = i + a, j + b
            d = np.minimum(d, np.hypot(x - (p + .2 + .6 * vnoise(p * 7.3 + .5, q * 3.1 + .5, 3)) * w, y - (q + .2 + .6 * vnoise(p * 2.7 + .5, q * 8.9 + .5, 8)) * w))
    return d


@painter
def no_iron(c, col='#8f99ad', dark='#3d4459', hot=0.):
    y = c.t
    r = lerp(np.tile(C(dark), (len(y), 1)), C(col), smooth(.25, .75, fbm(c.x * 60, c.y * 40 + 3, 3, 4))[:, None])
    r = over(r, '#dfe7f5', smooth(.55, .95, c.n[:, 1]) * .35)
    return shade_ao(c, r, .45), .6


@painter
def no_apron(c, col='#8a5632'):
    """thick leather: pale where it rubs, black where sparks fell"""
    r = np.tile(C(col), (len(c.s), 1)) * (.86 + .26 * fbm(c.x * 14, c.y * 9, 4, 4))[:, None]
    r = over(r, '#b98258', smooth(.56, .80, fbm(c.x * 7 + 3, c.y * 5, 3, 7)) * .45)
    e = np.minimum(np.minimum(c.x, c.dim[0] - c.x), c.dim[1] - c.y)
    r = over(r, '#e9d3a8', band(e, .0062, .0080, .0004) * (((c.x + c.y) / .0078) % 1 < .6) * .95)
    r = over(r, '#54301e', smooth(.0046, .0034, e))
    d = pat_cell(c.x + .01, c.y, .052)
    r = over(r, '#2a1712', smooth(.0062, .0028, d + .004 * (fbm(c.x * 90, c.y * 90, 2, 3) - .5)) * .85 * smooth(.12, .4, c.t + .2))
    return shade_ao(c, r, .5), .25


@painter
def no_kaki(c):
    """a persimmon, peeled and hung in the wind until sugar came out of it"""
    r = lerp(np.tile(C('#8a3a1c'), (len(c.s), 1)), C('#d9772e'), smooth(.2, .8, c.n[:, 1] * .5 + .5)[:, None])
    f = fbm(c.s * 14, c.t * 9, 4, 5)
    return shade_ao(c, over(r, '#f6e4d4', smooth(.48, .72, f) * .62), .5), .2


@painter
def no_plate(c, col='#3d4c70', trim='#c98243'):
    """shoulder iron: blue lacquer, copper edge, rivets"""
    r = cloth(c, col, folds=0, ao=.5, seed=3)
    r = over(r, '#7f95c8', smooth(.35, .05, c.t) * .35)
    y = c.dim[1] - c.y
    e = np.minimum(np.minimum(c.x, c.dim[0] - c.x), y)
    k = smooth(.0072, .0064, e)
    n = np.hypot(((c.x / .024) % 1 - .5) * .024, y - .0150) < .0030
    r = over(r, trim, np.maximum(k, n))
    r = over(r, '#ffe0b0', band(e, .0040, .0052, .0004) * .8)
    return shade_ao(c, r, .4), np.maximum(k, n) * .8 + .12


# ================================================================ parts
def quilted(ch, n0, **kw):
    """the same jacket or trousers, wadded for the north"""
    for m in ch.parts[n0:]:
        if m.paint == 'nb':
            k = {q: v for q, v in kw.items() if q in ('col', 'deep', 'w', 'stitch', 'seed', 'pat', 'patc')}
            m.paint, m.kw = 'no_nubi', dict(k, flat=True) if m.kw.get('flat') else dict(k, hem=kw.get('hem', 0.), trim=kw.get('trim'))


def fur_vest(ch, paint, fur_=HARE, y0=1.085, gap=.040, off=.022, lin='#5a2c34', arm=.131, thick=.0092, **kw):
    """a sleeveless jacket, fur where the wind could come in"""
    B = ch.body
    M_ = ch.sex == 'Male'
    s, up = (1.09, .108) if M_ else (1., 0.)
    Y = lambda *q: [a + up * smooth(1.05, 1.30, np.array(a)) * 1. for a in q]

    def field(v):
        x, y, z = v.T
        ax = np.abs(x)
        return np.minimum.reduce([y - y0, np.where(z < 0, ax - np.interp(y, Y(1.10, 1.18, 1.25, 1.30, 1.345), np.array([gap, gap + .002, .050, .060, .074]) * s), 1),
                                  np.where(y > Y(1.335)[0], np.hypot(x, z - .010) - np.interp(y, Y(1.335, 1.36), [.050 * s, .074 * s]), 1), np.interp(y, Y(1.12, 1.17, 1.24, 1.34), np.array([.30, arm + .007, arm, arm - .004]) * s * (1.10 if M_ else 1.)) - ax])
    vs = B.shell(TOP, field, off=off, it=7, fat=lambda v: (.010 if M_ else .005) * smooth(1.22, 1.08, v[:, 1]), paint=paint, **kw)
    ch.add(vs, *TOP)
    ch.add(lining(vs, .003, 'plain', col=lin, size=(48, 48)))
    vt = Bvh(vs.v, vs.f)
    e = np.array([(.045, 1.366, .058), (.072, 1.346, .012), (.071, 1.318, -.036), (.060, 1.270, -.080), (gap + .006, 1.200, -.118), (gap + .002, 1.140, -.112), (gap + .001, y0 + .004, -.100)]) * [s, 1, s]
    e[:, 1] = Y(*e[:, 1])
    P = spline(np.vstack([e[::-1] * [-1, 1, 1], [(0, Y(1.372)[0], .075 * s)], e]), 72)
    Q, N, _, _ = vt.near(P)
    ch.add(fur_trim(Q + N * .002, thick, N, 84, 7, .8, closed=False, seed=3, share='fr', **fur_), 'torso')
    r = np.roll(B.ring_y(y0 + .003, 56, off + .002 + (.008 if M_ else 0), convex=1.), -28, 0)
    r = r[(r[:, 2] > 0) | (np.abs(r[:, 0]) > gap)]
    ch.add(fur_trim(r, thick * .95, lambda p: p * [1, 0, 1] - [0, .9 * thick, 0], 70, 7, .8, closed=False, seed=5, share='fr', **fur_), 'torso')
    for S in 'LR':
        rg = B.ring_x((arm - .003) * s * (1.10 if M_ else 1.) * (-1 if S == 'L' else 1), 20, off - .002, S + 'arm')
        ch.add(fur_trim(rg, thick * .9, lambda p, c=rg.mean(0): nz(p - c) + [(-1 if S == 'L' else 1) * 1.1, 0, 0], 42, 7, .8, seed=7, share='fr', **fur_), *TOP)
    return vs


def fur_boots(ch, col='#6a4630', fur_=BADGER, top=.30, lace='#e9d3a8'):
    """hide boots, fur turned out at the top, laced with a cord"""
    B = ch.body
    sh = ch.base.body['Shoes_CLOTH']
    m = M(sh['v'], sh['f'], sh['uv'], sh['W'], 'no_boot', unwrap=True, col=col)
    if ch.sex == 'Female':
        m = clip(m, lambda v: .10 - v[:, 1])
    m.v = m.v + vnormals(m.v, m.f) * .0045
    ch.add(m)
    for S in 'LR':
        ch.add(B.leg_tube(S, [top, top - .012, top * .75 + .02, top * .5 + .03, .11, .075], [.016, .0205, .0185, .0175, .0175, .0140], 20, 'leather', share='bt', col=col, stitch=False), S + 'leg', S + 'foot')
        rg = B.ring_leg(top, 26, .021, S + 'leg')
        ch.add(fur_trim(rg, .0165, lambda p, c=rg.mean(0): nz(p - c) + [0, -.5, 0], 44, 8, .7, seed=9, share='btf', **fur_), S + 'leg')
        ys = np.linspace(.10, top - .035, 46)
        for h in (0, 1):
            a = np.linspace(0, 2 * np.pi * 2.5, 46) * (1 if h else -1) + np.pi
            P = []
            for y, q in zip(ys, a):
                r = B.ring_leg(y, 24, .0215, S + 'leg')
                k = (q / (2 * np.pi) * 24) % 24
                i = int(k)
                P.append(r[i] * (1 - k + i) + r[(i + 1) % 24] * (k - i))
            ch.add(tube(np.array(P), .0028, 5, paint='plain', col=lace, share='lace'), S + 'leg')


@painter
def no_boot(c, col='#6a4630', sole=.026):
    y, z = c.p[:, 1], c.p[:, 2]
    r = np.tile(C(col), (len(y), 1)) * (.84 + .30 * fbm(z * 90, y * 90 + c.p[:, 0] * 60, 3, 3))[:, None]
    r = lerp(r, np.tile(C('#2a1f20'), (len(y), 1)), smooth(sole + .001, sole - .001, y)[:, None])
    r = over(r, '#e9d3a8', band(y, sole + .004, sole + .0058, .0004) * ((z / .0075) % 1 < .55) * .9)
    return shade_ao(c, r, .5), .2


def mitten(ch, S, col='#e4573f', trim='#fbf3e2', fur_=HARE):
    """a warm hand without fingers"""
    sg = -1 if S == 'L' else 1
    B = ch.body
    ax = np.array([B.arm_axis(sg * x, S + 'arm') for x in (.50, .53)])
    c0 = ax[1]
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    R = []
    for x, h, w in ((.474, .024, .025), (.500, .029, .030), (.535, .031, .034), (.560, .027, .042), (.590, .024, .047), (.620, .021, .046), (.648, .018, .040), (.668, .013, .028), (.680, .002, .004)):
        R.append(np.stack([np.full(20, sg * x), c0[1] - .004 + np.cos(a) * h, c0[2] - .002 + np.sin(a) * w], 1))
    pts = np.array([[sg * x, c0[1] - .004, c0[2] - .002] for x in np.linspace(.474, .68, 9)])
    ch.add(orient_out(loft(np.array(R), True, 'no_nubi', col=col, w=.016, stitch=trim, share='mit'), pts), bone=('Left' if S == 'L' else 'Right') + 'Hand')
    q = np.array([(sg * .548, c0[1] - .006, c0[2] - .030), (sg * .572, c0[1] - .009, c0[2] - .056), (sg * .600, c0[1] - .010, c0[2] - .070)])
    ch.add(tube(spline(q, 8), np.interp(np.linspace(0, 1, 8), [0, .5, .85, 1], [.018, .0165, .0135, .004]), 10, paint='no_nubi', col=col, w=.016, stitch=trim, share='mth'), bone=('Left' if S == 'L' else 'Right') + 'Hand')
    rg = np.stack([np.full(20, sg * .499), c0[1] - .004 + np.cos(a) * .035, c0[2] - .002 + np.sin(a) * .036], 1)
    ch.add(fur_trim(rg, .0145, lambda p, c=rg.mean(0): nz(p - c) + [sg * .5, 0, 0], 36, 7, .7, seed=7, share='mf', **fur_), S + 'arm')


def warm_legs(ch, col, tie, top=None, **kw):
    n0 = len(ch.parts)
    baji(ch, col, tie, top=top)
    quilted(ch, n0, col=col, **kw)


# ================================================================ the keeper of the hearth
def gudeul(out):
    """구들할멈: 너와골 큰 화덕을 마흔 해 지킨 사람. 남바위를 쓰고 허리에는 부집게, 등허리에는 주걱과 곶감"""
    ch = Char('gudeul', 'Female', long=True, skin='#efc4a6', seed=41, face=dict(skin='#efc4a6', brow='#cfcacd', lash='#5a4648', eye_h=.68, eye_w=1.02, eye_tilt=-9., jaw=1.07, cheek=1.03, blush_k=.85, blush='#e57f68', lip='#c8715f', fringe=.25, fringe_k=.2, age=.90))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.26); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .40)
    n0 = len(ch.parts)
    jeogori(ch, '#b8502f', '#f7ead2', '#5a2c34', 'wide', gorm=False)
    quilted(ch, n0, col='#c05a34', hem=.036, trim='#f7ead2', seed=4)
    chima(ch, '#4c4f7c', '#2c2f54', '#d9a24e', .045, 'cloud', '#7f84b4', y1=.12, puff=.160, apron='#f3e6cb')
    fur_vest(ch, 'no_nubi', HARE, 1.070, .036, .0235, '#1f3f3a', thick=.0102, flat=True, col='#2f6a60', pat=True, patc='#f0cf8a', w=.016, seed=7)
    shoes(ch, '#e9dfd2', '#7a3a2c')
    # two cloth knots close the vest
    f = lambda y: B.ring_y(y, 48, .034, convex=1.)[24]
    for y in (1.165, 1.105):
        p = f(y)
        ch.add(tube([p + [-.034, .001, .004], p + [-.016, 0, -.002], p + [.016, 0, -.002], p + [.034, .001, .004]], .0042, 6, paint='plain', col='#d9a24e'), 'torso')
        ch.add(sphere(p + [0, 0, -.004], .0095, 10, 7, 'ember_gem'), 'torso')
    # fire tongs on a ring at the right hip
    R_ = rot([0, 1, 0], 105) @ rot([1, 0, 0], 9)
    o_ = np.array([.168, 1.045, -.040])
    for sg in (-1, 1):
        ch.add(tube([(sg * .003, 0, 0), (sg * .010, -.03, 0), (sg * .0125, -.20, 0), (sg * .0095, -.33, 0), (sg * .0085, -.345, 0)], [.0045, .0048, .0044, .0036, .002], 7, paint='no_iron', share='tng').xform(R=R_, t=o_), bone='Hips')
    a = np.linspace(0, 2 * np.pi, 17)
    ch.add(tube(np.stack([np.cos(a) * .015, np.sin(a) * .015 + .012, 0 * a], 1), .0032, 6, paint='no_iron', cap=False).xform(R=R_, t=o_), bone='Hips')
    for i in range(3):
        ch.add(tube([(-.011, -.045 - i * .012, 0), (.011, -.040 - i * .012, 0)], .0022, 5, paint='no_iron', share='tg2').xform(R=R_, t=o_), bone='Hips')
    # a string of persimmons at the other side
    k = B.ring_y(1.085, 48, .030, convex=1.)[34]
    ids = rig.chain('kaki', 'Hips', [k, k + [-.016, -.07, -.006], k + [-.020, -.15, -.008], k + [-.022, -.235, -.006]], stiffness=.7, drag=.5, gravity=.9, collide='legs')
    put_chain(ch, ids, tube(spline([k, k + [-.016, -.07, -.006], k + [-.020, -.15, -.008], k + [-.022, -.235, -.006]], 12), .0030, 5, paint='rope', turns=30), k, .24, 'Hips')
    for i in range(5):
        t = .045 + i * .043
        q = k + np.array([-.018 - .0006 * i, -t, -.007]) + [(.006 if i % 2 else -.006), 0, 0]
        put_chain(ch, ids, sphere(q, .0205 - .0012 * (i % 2), 12, 8, 'no_kaki', (1.05, .86, .80), share='kaki'), k, .24, 'Hips')
    # wooden paddle stuck into the apron string behind
    pd = extrude_poly([(-.010, -.11), (-.011, .05), (-.026, .075), (-.034, .115), (-.030, .155), (-.014, .175), (.014, .175), (.030, .155), (.034, .115), (.026, .075), (.011, .05), (.010, -.11)], .009, .24, paint='is_wood')
    ch.add(pd.xform(R=rot([1, 0, 0], -8) @ rot([0, 0, 1], -28), t=(-.030, 1.150, .118)), bone='Spine')
    # hair parted in the middle, silver pin, and the black cap with fur all round
    c, _ = hair_bun(ch, True, .95, sleek=True)
    ch.add(tube([c + [-.072, .004, .006], c + [.080, -.004, .006]], .0042, 8, paint='metal', col='#e9eef6', dark='#7f8aa0'), bone='Head')
    ch.add(sphere(c + [-.077, .004, .006], .0098, 10, 7, 'ember_gem'), bone='Head')
    lo = [(0, 45), (28, 42), (48, 33), (64, 16), (78, -8), (92, -25), (112, -24), (130, -4), (150, 6), (180, 10)]
    e = kerchief(ch, lo, tail=False, paint='no_cap', h=.028)
    ch.add(fur_trim(e, .0140, lambda p: nz(p - H.c) + nz(p - [0, p[:, 1].mean(), p[:, 2].mean()]) * .4, 84, 8, .75, seed=3, **HARE), bone='Head')
    top = H.at(0, 62, .040)[0]
    ch.add(sphere(top, .0105, 12, 8, 'metal'), bone='Head'); ch.add(sphere(top + [0, .002, -.011], .0085, 10, 7, 'ember_gem'), bone='Head')
    q = H.at(0, 47, .052)[0]
    ch.add(tube(spline([top, H.at(0, 54, .046)[0], q], 8), .0030, 5, paint='plain', col='#d8364a'), bone='Head')
    for sg, col in ((-1, '#d8364a'), (1, '#d8364a')):
        b = H.at(sg * 100, -26, .034)[0]
        pendant(ch, 'capt' + ('L' if sg < 0 else 'R'), 'Head', b, L=.115, col=col, deep='#8f1f34', gem='ember_gem', plate=False, r=.8)
    ch.finish(out, iris_of('brown'), dict(root='#cbc7cc', mid='#dfdce1', tip='#f3f1f4', shine='#ffffff', dark=np.array([.72, .70, .78])), atlas=1024, density=620, hair_size=(256, 512))


@painter
def is_wood(c, col='#a87848', dark='#6a4426'):
    q = ridge(c.s * 5, c.t * 2.2, 3, 4)
    r = lerp(np.tile(C(col), (len(c.s), 1)), C(dark), (smooth(.55, .97, q) * .7)[:, None])
    return shade_ao(c, r, .45), .2


def tiger_hood(ch):
    """the head of a tiger over the head of a child: ears, button eyes, a nose, whiskers, two felt fangs over the brow"""
    H = ch.head
    ph = np.linspace(-180, 180, 52, endpoint=False)
    l = np.interp(np.abs(ph), [0, 28, 46, 60, 74, 88, 110, 135, 160, 180], [45, 42, 34, 18, -10, -30, -35, -37, -39, -39])
    R = []
    for k in (0, .05, .14, .26, .40, .54, .68, .81, .92, 1.):           # higher than the head in it, the brow nearly upright
        el = lerp(l, 89, k)
        R.append(H.at(ph, el, np.interp(el, [-40, 0, 28, 45, 54, 64, 76, 89], [.030, .035, .037, .034, .050, .066, .073, .073]) + .0016 * np.sin(ph * .22 + k * 9) * (k < .9)))
    m = orient_out(loft(np.array(R[::-1]), True, 'no_tiger'), H.c[None])
    ch.add(m, bone='Head'); ch.add(lining(m, .004, 'plain', col='#c8402f', size=(48, 48)), bone='Head')
    cap = Bvh(m.v, m.f)

    def on(az, el, off=0.):
        Q, N, _, _ = cap.near(H.at(az, el, .090))
        n = N[0] if (Q[0] - H.c) @ N[0] > 0 else -N[0]
        return Q[0] + n * off, n
    e = H.at(ph, l - .5, .031)
    ch.add(fur_trim(e, .0155, lambda p: nz(p - H.c) + nz(p - [0, p[:, 1].mean(), p[:, 2].mean()]) * .5, 92, 8, .75, seed=3, **HARE), bone='Head')

    def B_(m):
        m.front = True                                                  # never pulled back behind the cloth it is sewn on
        ch.add(m, bone='Head')
    for sg in (-1, 1):
        # eyes: cream ring, amber, pupil, light
        q, n = on(sg * 20, 60.5, .0)
        n = nz(n + [0, -.15, -.35])
        for r_, o_, pa, kw, d in ((.0230, .0010, 'plain', dict(col='#fff1d2'), .25), (.0176, .0046, 'plain', dict(col='#2a1c26'), .05), (.0152, .0100, 'no_button', {}, .5)):
            B_(disc(q + n * o_, n, r_, 20, .007, pa, dome=d, **kw))
        B_(sphere(q + n * .0190 + [-.0052, .0052, 0], .0034, 8, 6, 'plain', col='#ffffff'))
        # brows of black felt
        P = np.array([on(sg * a, t, .0055)[0] for a, t in ((8, 69), (18, 74), (31, 73), (42, 65))])
        B_(tube(spline(P, 10), np.interp(np.linspace(0, 1, 10), [0, .3, .7, 1], [.0025, .0054, .0046, .0010]), 7, paint='plain', col='#2a1c26', flat=.6))
        # muzzle and whiskers
        q, n = on(sg * 7.5, 50.5, .002)
        B_(sphere(q, .0182, 14, 9, 'plain', (1.10, .82, .80), col='#fff1d2'))
        for i in range(3):
            d = nz(np.array([sg * 1., -.16 + .22 * i, -.05]))
            w = q + [sg * .009, -.005 + .005 * i, -.010]
            B_(tube(spline([w, w + d * .034, w + d * .060 + [0, -.008, .010]], 6), [.0012, .0012, .0011, .0009, .0007, .0003], 5, paint='plain', col='#4a3038', share='wsk'))
        # a fang of white felt hangs over the brow
        q, n = on(sg * 15, 47.5, .006)
        B_(tube(spline([q + [0, .004, 0], q + [0, -.008, -.003], q + [-sg * .002, -.021, -.001]], 6), [.0066, .0066, .0058, .0045, .0028, .0006], 8, paint='plain', col='#ffffff'))
        # ears, cupped, with white wool in them
        q, n = on(sg * 66, 66, -.004)
        up = nz(np.array([sg * .52, .86, .0]))
        fw = nz(np.array([sg * .22, .10, -1.]))
        sd = nz(np.cross(up, fw))
        a = np.linspace(0, np.pi, 11)
        for r_, o_, pa, kw, th in ((.0370, .0, 'no_ear', {}, .0065), (.0240, -.0060, 'plain', dict(col='#ffd9c6'), .004)):
            o2 = q + up * .006 - fw * o_
            rim = o2 + sd * (np.cos(a) * r_)[:, None] + up * (np.sin(a) * r_ * 1.10)[:, None]
            mid = o2 + up * r_ * .42 + fw * (-.006 if pa == 'no_ear' else .0035)
            rows = np.array([rim + fw * th, lerp(rim, mid, .10) + fw * (th * 1.7), lerp(rim, mid, .55) + fw * th * .2, np.repeat(mid[None], 11, 0)])
            front = loft(rows, False, pa, share='ear' if pa == 'no_ear' else 'eari', **kw)
            c_ = np.cross(front.v[front.f[:, 1]] - front.v[front.f[:, 0]], front.v[front.f[:, 2]] - front.v[front.f[:, 0]])
            if (c_ @ fw).sum() < 0:
                front.f = front.f[:, ::-1]
            B_(front)
            if pa == 'no_ear':
                rows = np.array([rim + fw * th, lerp(rim, mid, .05) - fw * th, np.repeat((o2 + up * r_ * .42 - fw * .012)[None], 11, 0)])
                back = loft(rows, False, pa, share='earb')
                c_ = np.cross(back.v[back.f[:, 1]] - back.v[back.f[:, 0]], back.v[back.f[:, 2]] - back.v[back.f[:, 0]])
                if (c_ @ fw).sum() > 0:
                    back.f = back.f[:, ::-1]
                B_(back)
    q, n = on(0, 54.0, .010)
    B_(sphere(q + [0, .004, -.006], .0088, 12, 8, 'plain', (1.25, .80, .8), col='#e0566a'))
    # the sign of a king between the brows
    for t, w in ((68.5, 6.0), (73, 5.5), (77.5, 8.5)):
        B_(tube(spline([on(-w, t, .0016)[0], on(0, t, .0022)[0], on(w, t, .0016)[0]], 7), [.0012, .0025, .0027, .0027, .0027, .0025, .0012], 6, paint='plain', col='#2a1c26', flat=.6))
    B_(tube(np.array([on(0, t, .0020)[0] for t in (68.5, 71.5, 74.5, 77.5)]), .0025, 6, paint='plain', col='#2a1c26', flat=.6))


@painter
def no_button(c):
    d = np.hypot(c.s - .5, c.t - .5) * 2
    r = lerp(np.tile(C('#ffd24a'), (len(d), 1)), C('#e07a1c'), smooth(.45, .95, d)[:, None])
    return over(r, '#20121a', smooth(.56, .50, d)), .1


# ================================================================ the child with the tiger cap
def daon(out):
    """다온: 대장장이 쇠비의 딸. 범 얼굴을 수놓은 모자를 쓰고 눈썰매를 끈다"""
    ch = Char('daon', 'Female', child=(1.27, .84), skin='#ffdcc6', seed=43, face=dict(skin='#ffdcc6', brow='#4a2c22', lash='#2c1a1a', eye_h=1.20, eye_w=1.14, eye_tilt=2., jaw=1.03, cheek=1.05, chin=.008, blush_k=1.05, blush='#f2806c', lip='#e8756a'))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.26); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1])
    n0 = len(ch.parts)
    jeogori(ch, '#e4573f', '#fff3dc', '#fff3dc', 'slim', gorm=False, hemy=1.05, off=.012)
    quilted(ch, n0, col='#e4573f', hem=.030, trim='#3f7f92', seed=3, w=.015, stitch='#ffe3b0')
    warm_legs(ch, '#4f86a8', '#e4573f', top=1.02, w=.016, stitch='#e6f4fb', seed=5)
    fur_boots(ch, '#8a5a3a', HARE, .31, '#e4573f')
    # the coat stands out like a bell, white fur at its edge
    ys = [1.10, 1.06, 1.00, .93, .86, .79, .73]
    sk = skirt(B.ring_y(1.10, 60, .022, convex=1.), ys, [0, .008, .022, .038, .052, .064, .072], clear=lambda y: B.ring_y(y, 60, .034, convex=1.) if y > .87 else None, paint='no_nubi', col='#e4573f', deep='#b83a30', w=.018, hem=.020, trim='#3f7f92', stitch='#ffe3b0', seed=6, wave=.012)
    ring_chains(rig, 'bell', 'Hips', sk, 6, 3, legs=.62, span=.25, top=.20, stiffness=1.2, drag=.5, gravity=.5, collide='legs')
    ch.add(sk); ch.add(lining(sk, .003, 'plain', col='#7a2a26', size=(48, 48)))
    G = sk.v.reshape(*sk.grid, 3)[-1][:-1]
    tr = fur_trim(G, .0165, lambda p: nz(p * [1, 0, 1]) + [0, -.8, 0], 84, 8, .75, seed=12, **HARE)
    ch.add(copy_weights(rig, tr, sk))
    fur_vest(ch, 'no_nubi', HARE, 1.045, .030, .030, '#7a4a1c', thick=.0118, flat=True, col='#f0b93f', pat=True, patc='#e4573f', w=.018, stitch='#fff6da', seed=8)
    f = lambda y: B.ring_y(y, 48, .046, convex=1.)[24]
    for y in (1.170, 1.118, 1.066):
        p = f(y)
        ch.add(tube([p + [-.030, 0, .005], p + [-.014, 0, 0], p + [.014, 0, 0], p + [.030, 0, .005]], .0042, 6, paint='plain', col='#e4573f'), 'torso')
        ch.add(tube([p + [0, -.011, -.005], p + [0, .011, -.005]], .0058, 7, paint='is_wood'), 'torso')
    for S in 'LR':
        mitten(ch, S)
    # a cord over the shoulders so that no mitten is ever lost
    ch.add(tube(spline([(-.118, 1.342, .020), (-.060, 1.372, .060), (0, 1.380, .078), (.060, 1.372, .060), (.118, 1.342, .020)], 16), .0042, 6, paint='rope', turns=30, col='#fff0d0', dark='#c98a5a'), 'torso')
    # a scarf of three colours
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    n1 = np.array([0, 1.380, .010])
    for k, (r, y, w) in enumerate(((.072, .000, .0225), (.078, -.027, .0240))):
        P = n1 + np.stack([np.sin(a) * r, y + .010 * np.cos(a), np.cos(a) * r * .98 - .004], 1)
        ch.add(fur_ring(P, w, 9, 30, bump=.07, seed=3 + k, paint='no_knit'), 'torso')
    k = n1 + [.040, -.020, -.084]
    ch.add(hang(rig, 'scarf', 'UpperChest', [k, k + [.010, -.05, -.030], k + [.016, -.14, -.030], k + [.018, -.23, -.016]], np.interp(np.linspace(0, 1, 14), [0, .25, 1], [.040, .056, .060]), 3, (0, 0, -1), 'no_knit', spring=dict(stiffness=.8, drag=.45, gravity=.7), fringe=.02), )
    # two short plaits, and the tiger on top
    h = ch.hair
    h.cap([(-180, -30), (-150, -30), (-120, -20), (-100, 2), (-80, 13), (-55, 33), (-25, 48), (0, 50), (25, 48), (55, 33), (80, 13), (100, 2), (120, -20), (150, -30)], .006)
    for sg in (-1, 1):
        b = H.at(sg * 112, -24, .022)[0]
        path = spline([b, b + [sg * .020, -.030, -.004], b + [sg * .030, -.085, -.018], b + [sg * .026, -.145, -.024]], 6)
        ids = rig.chain('pl' + ('L' if sg < 0 else 'R'), 'Head', path[[0, 2, 4, 5]], stiffness=.8, drag=.45, gravity=.6)
        h.braid(path, .0235, ids, 3, 20)
        for m in bow(path[-1] + [0, .008, 0], (1, 0, .2 * sg), (0, .1, -1), .046, .026, 'nb_ribbon', droop=.010, tilt=.1, col='#3f9fa8', deep='#1f5f6c'):
            put_chain(ch, ids, m, b, .15, 'Head')
        h.fringe([(sg * 34, 52, sg * 58, 24, sg * 74, 1.430, .013)], lift=.013, tuck=.010, prof='long')
    h.fringe([(0, 56, -12, 42, -16, 1.500, .021), (4, 56, 7, 42, 10, 1.496, .021), (9, 55, 26, 40, 32, 1.500, .020), (-9, 55, -32, 40, -40, 1.498, .020)], lift=.013, tuck=.010)
    tiger_hood(ch)
    for sg in (-1, 1):
        b = H.at(sg * 92, -30, .040)[0]
        pendant(ch, 'cap' + ('L' if sg < 0 else 'R'), 'Head', b, L=.10, col='#e4573f', deep='#9a2a20', gem='jade_gem', plate=False, r=.8)
    ch.finish(out, iris_of('amber'), dict(root='#1f1210', mid='#40241a', tip='#7a4630', shine='#c99a78', dark=np.array([.58, .54, .54])), atlas=1024, density=620, hair_size=(256, 512))


@painter
def no_knit(c, cols=('#3f9fa8', '#fff3dc', '#e4573f'), fringe=0.):
    """thick wool, three colours by turns"""
    u, v = (c.x / .0085) % 1 - .5, (c.y / .0105 + np.abs((c.x / .0085) % 1 - .5) * .9) % 1 - .5
    L = c.y if c.dim[1] > c.dim[0] * .9 else c.x
    k = (np.floor(L / .030) % 3).astype(int)
    r = np.array([C(q) for q in cols])[k]
    r = r * (.80 + .28 * np.cos(u * np.pi) * smooth(.5, .15, np.abs(v)))[:, None]
    if fringe:
        r = r * (1 - .5 * smooth(.55, .9, np.abs(((c.x / .0070) % 1) - .5) * 2) * (c.dim[1] - c.y < fringe))[:, None]
    return shade_ao(c, r, .5), 0.


# ================================================================ captain and smith
def soebi(out):
    """쇠비: 범마루산성의 수비대장. 낮에는 화덕 앞에서 쇠를 두드리고 밤에는 성벽을 돈다"""
    ch = Char('soebi', 'Female', skin='#d79e7a', seed=45, face=dict(skin='#d79e7a', brow='#2a1a18', lash='#241616', eye_h=.90, eye_w=1.02, eye_tilt=5., jaw=1.05, blush_k=.40, blush='#c8664c', lip='#b85c4a', fringe=.30, age=.22))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.26); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .30)
    n0 = len(ch.parts)
    jeogori(ch, '#34466b', '#f3e6cf', '#c98243', 'roll', gorm=False, hemy=1.06, off=.011)
    quilted(ch, n0, col='#3a4f7c', hem=.030, trim='#f3e6cf', seed=3, stitch='#a9bce6')
    # the coat below the belt, in four panels
    ys = [1.10, 1.06, .98, .88, .78, .70, .64]
    fl = np.array([0, .008, .024, .046, .066, .080, .088])
    sk = skirt(B.ring_y(1.10, 72, .022, convex=1.), ys, fl * .80, clear=lambda y: B.ring_y(y, 72, .030, convex=1.) if y > .87 else None, paint='no_nubi', col='#3a4f7c', deep='#26345a', w=.018, hem=.034, trim='#c98243', seed=5, stitch='#a9bce6', line='#ffe0b0', wave=.018)
    ring_chains(rig, 'coat', 'Hips', sk, 7, 4, legs=.55, span=.30, top=.14, stiffness=1., drag=.5, gravity=.6, collide='legs')
    ch.add(sk); ch.add(lining(sk, .003, 'plain', col='#8f3a24', size=(48, 48)))
    warm_legs(ch, '#4a4046', '#c98243', top=1.08, w=.016, stitch='#a8989c', seed=6)
    fur_boots(ch, '#4b342a', WOLF, .36, '#c98243')
    # leather apron with sparks burnt into it
    panel(ch, 'apron', 'Hips', 1.145, .345, .655, [1.145, 1.09, 1.00, .89, .78, .69, .64], [0, .006, .020, .042, .064, .080, .088], .034, 9, 2, 4, 'no_apron', lin='#4a2c1c', legs=.3)
    P = []
    for y, w, o in ((1.300, .070, .029), (1.25, .090, .033), (1.20, .104, .035), (1.145, .112, .037)):
        r = B.ring_y(y, 96, o, convex=.8)
        s = np.linspace(.5 - w * 1.35, .5 + w * 1.35, 9)
        P.append(np.stack([np.interp(s, np.arange(96) / 96, r[:, k]) for k in range(3)], 1))
    bib = loft(np.array(P), False, 'no_apron')
    fn = np.cross(bib.v[bib.f[:, 1]] - bib.v[bib.f[:, 0]], bib.v[bib.f[:, 2]] - bib.v[bib.f[:, 0]])
    if fn[:, 2].sum() > 0:
        bib.f = bib.f[:, ::-1]
    ch.add(bib, 'torso'); ch.add(lining(bib, .003, 'plain', col='#4a2c1c', size=(48, 48)))
    for sg in (-1, 1):
        ch.add(tube(spline([P[0][0 if sg < 0 else -1] * [1, 1, 1], (sg * .074, 1.345, -.040), (sg * .066, 1.372, .020), (sg * .040, 1.372, .062), (0, 1.365, .078)], 14), .0068, 6, paint='leather', col='#4b2f24', stitch=False, flat=.5), 'torso')
    belt = np.array([B.ring_y(y, 44, o, convex=1.) for y, o in ((1.140, .028), (1.136, .037), (1.118, .040), (1.100, .038), (1.096, .028))])
    ch.add(loft(belt, True, 'leather', flip=True, col='#4b2f24'), 'torso')
    f = B.ring_y(1.118, 96, .041, convex=1.)
    ch.add(disc(f[48], (0, 0, -1), .027, 20, .009, 'metal', dome=.5, col='#d98f4e', dark='#7a3f22'), 'torso')
    # fur over the shoulders
    P = spline([(0, 1.395, .070), (-.062, 1.378, .046), (-.100, 1.345, .010), (-.092, 1.318, -.040), (-.064, 1.290, -.082), (-.034, 1.262, -.108)], 24)
    Q, N, _, _ = B.tree('torso').near(P)
    Q = Q + N * .022
    ch.add(fur_trim(np.vstack([Q[::-1], Q[1:] * [-1, 1, 1]]), np.interp(np.linspace(0, 1, 78), [0, .12, .5, .88, 1], [.009, .021, .027, .021, .009]), np.vstack([N[::-1], N[1:] * [-1, 1, 1]]), 112, 12, .42, closed=False, seed=4, lean=.15, **WOLF), 'torso')
    # iron on the left shoulder, a tiger's head as its boss
    for i in range(3):
        x0, x1 = -.104 - i * .034, -.156 - i * .036
        a = np.linspace(-.27, .27, 13)
        R = []
        for k, x in enumerate(np.linspace(x0, x1, 4)):
            rg = B.ring_x(x, 48, .032 + .006 * k + .004 * (2 - i), 'Larm')
            rr = np.vstack([rg, rg[:1]])
            R.append(np.stack([np.interp(a % 1, np.arange(49) / 48, rr[:, q]) for q in range(3)], 1))
        pl = orient_out(loft(np.array(R), False, 'no_plate', share='spl'), np.array([B.arm_axis(x, 'Larm') for x in np.linspace(x0, x1, 9)]))
        W = np.zeros((len(pl.v), len(rig.names)))
        q = [.45, .75, .9][i]
        W[:, rig.id('LeftUpperArm')], W[:, rig.id('LeftShoulder')] = q, 1 - q
        pl.W = W
        ch.add(pl); ch.add(lining(pl, .004, 'plain', col='#2a2430', size=(64, 64)))
    ch.add(tube(spline([(-.112, 1.352, -.02), (-.05, 1.285, -.118), (.04, 1.215, -.140), (.112, 1.155, -.070), (.10, 1.18, .055), (.0, 1.27, .092), (-.085, 1.340, .055), (-.116, 1.357, .01)], 40, True), .0062, 6, paint='leather', col='#4b2f24', stitch=False, flat=.6), 'torso')
    for S in 'LR':                                                # wraps on the forearms, iron at the wrist
        ch.add(B.sleeve(S, np.array([.372, .378, .40, .44, .48, .512, .530, .536]), [.003, .0085, .0080, .0075, .0070, .0075, .0085, .004], 18, paint='wrap_cloth', col='#e3d6bd', turns=7, share='wrp'), S + 'arm')
        ch.add(B.sleeve(S, np.array([.486, .489, .505, .521, .524]), [.008, .0155, .0145, .0150, .008], 18, paint='no_plate', share='wri'), S + 'arm')
    # hammer at the right hip, tongs at the left, the horn that calls the watch
    def tool(o, R_, ms):
        for m in ms:
            ch.add(m.xform(R=R_, t=o), bone='Hips')
    hd = extrude_poly([(-.046, -.017), (-.038, -.022), (.030, -.022), (.052, -.006), (.052, .006), (.030, .022), (-.038, .022), (-.046, .017)], .040, .12, paint='no_iron')
    tool(f[26] + [.020, -.012, 0], rot([0, 1, 0], 80) @ rot([1, 0, 0], 6) @ rot([0, 0, 1], 8), [hd, tube([(0, .030, 0), (0, -.06, 0), (0, -.25, 0)], [.0095, .0095, .0110], 9, paint='is_wood'), tube([(0, -.17, 0), (0, -.245, 0)], .0128, 9, paint='leather', col='#4b2f24', stitch=False)])
    tg = []
    for sg in (-1, 1):
        tg.append(tube(spline([(sg * .020, .085, 0), (sg * .006, .030, 0), (0, .0, 0), (-sg * .012, -.06, 0), (-sg * .016, -.16, 0), (-sg * .010, -.25, 0)], 14), [.004] * 3 + [.0052] * 8 + [.0046] * 3, 7, paint='no_iron', share='tgs'))
    tool(f[70] + [-.020, -.040, 0], rot([0, 1, 0], -80) @ rot([1, 0, 0], 6), tg + [sphere((0, 0, 0), .0085, 9, 7, 'metal')])
    P = spline([(0, 0, 0), (-.030, -.045, .012), (-.040, -.105, .030), (-.020, -.165, .040), (.030, -.200, .038)], 18)
    horn = [tube(P, np.interp(np.linspace(0, 1, 18), [0, 1], [.0085, .0270]), 12, paint='no_horn')]
    for i, r in ((1, .0115), (9, .0205), (16, .0278)):
        horn.append(tube([P[i] - nz(P[i + 1] - P[i]) * .004, P[i] + nz(P[i + 1] - P[i]) * .004], r, 12, paint='metal', col='#d98f4e', dark='#7a3f22', share='hrg'))
    tool(f[12] + nz(f[12] * [1, 0, 1]) * .034 + [0, -.020, 0], rot([0, 1, 0], 35), horn)
    # hair pulled up into a knot with a red cloth, a white streak
    h = ch.hair
    h.sweep([(0, 35), (20, 35), (40, 29), (56, 17), (68, 4), (78, -6), (88, -2), (100, 3), (120, -18), (145, -34), (180, -38)], None, (180, 52), .012, 14, edge=.16)
    c = H.at(180, 52, .028)[0]
    ax = nz(c - H.c + [0, .05, 0])
    u, w = np.array([1., 0, 0]), nz(np.cross(ax, [1., 0, 0]))
    for R_, z, hw in ((.034, .004, .026), (.032, .026, .026), (.018, .044, .024)):
        t = np.linspace(0, 2 * np.pi, 15)
        P = c + u * (np.cos(t) * R_)[:, None] + w * (np.sin(t) * R_)[:, None] + ax * z
        m = h.lock_path(P, np.full(15, hw), .9, nz(P - c - ax * z + ax * .01), (.1, .6))
        m.W = np.zeros((len(m.v), len(rig.names))); m.W[:, rig.id('Head')] = 1
    t = np.linspace(0, 2 * np.pi, 19)
    for z, r in ((-.004, .0095), (.008, .0085)):
        ch.add(tube(c + u * (np.cos(t) * .041)[:, None] + w * (np.sin(t) * .041)[:, None] + ax * z, r, 7, paint='nb', col='#c8402f', fold=10, cap=False), bone='Head')
    for i, (dx, L) in enumerate(((.030, .17), (-.022, .13))):
        q = c + [dx * .5, -.010, .034]
        ch.add(hang(rig, f'knot{i}', 'Head', [q, q + [dx * .5, -.03, .024], q + [dx, -L * .6, .034], q + [dx * 1.2, -L, .030]], np.interp(np.linspace(0, 1, 14), [0, .4, .9, 1], [.016, .034, .040, .020]), 3, (0, .2, 1), 'nb', spring=dict(stiffness=.6, drag=.4, gravity=.6), col='#c8402f', deep='#8a2420', fold=8))
    head_band(ch, [(-180, -6), (-120, 0), (-90, 9), (-60, 21), (-30, 30), (0, 33), (30, 30), (60, 21), (90, 9), (120, 0)], .030, lambda p: .0140 + .004 * smooth(60, 120, np.abs(p)), 44, 'nb', col='#c8402f', fold=10)
    h.fringe([(6, 56, -10, 42, -18, 1.512, .016), (10, 55, 34, 38, 46, 1.492, .018), (26, 50, 52, 30, 64, 1.462, .014), (-16, 54, -46, 34, -60, 1.470, .014)], lift=.018, tuck=.012)
    spikes(h, [(70, 18, 82, -24, .016, .011), (-70, 18, -82, -24, .016, .011), (170, -24, 172, -48, .016, .012), (-155, -24, -156, -46, .016, .011)])
    ch.finish(out, iris_of('amber'), dict(root='#1c1316', mid='#3a2424', tip='#7a4a34', shine='#c9937a', dark=np.array([.58, .54, .56])), atlas=1024, density=620, hair_size=(256, 512))


@painter
def no_horn(c):
    r = lerp(np.tile(C('#e9d9bd'), (len(c.s), 1)), C('#3a2a2c'), smooth(.55, .12, c.t + .12 * fbm(c.s * 6, c.t * 5, 3, 4))[:, None])
    r = r * (1 - .18 * smooth(.6, 1., np.abs(((c.t * 26) % 1) - .5) * 2))[:, None]
    return shade_ao(c, r, .4), .2


# ================================================================ the monk who keeps silent
def mukeon(out):
    """묵언스님: 벼랑암자의 종지기. 흉내 내는 짐승에게 목소리를 내주지 않으려고 석 달째 말을 끊었다"""
    ch = Char('mukeon', 'Male', long=True, skin='#dfae8c', seed=47, face=dict(skin='#dfae8c', brow='#77727a', lash='#3a2e2c', eye_h=.64, eye_w=1.0, eye_tilt=-5., jaw=.99, blush_k=.30, blush='#c97a60', lip='#b4735c', fringe=.0, age=.60))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.30); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull']); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .52)
    n0 = len(ch.parts)
    jeogori(ch, '#8f95a4', '#6f7586', '#e6e2da', 'wide', gorm=False, hemy=1.125)
    quilted(ch, n0, col='#99a0b0', hem=.030, trim='#6f7586', seed=4, w=.014, stitch='#dfe4ee')
    ys = [1.13, 1.09, 1.02, .92, .80, .66, .52, .38, .26, .18]
    sk = skirt(B.ring_y(1.13, 72, .016, convex=1.), ys, [0, .006, .020, .040, .062, .086, .108, .128, .142, .150], paint='no_nubi', col='#99a0b0', deep='#6d7488', w=.026, hem=.034, trim='#6f7586', seed=5, stitch='#dfe4ee', wave=.024)
    ring_chains(rig, 'robe', 'Hips', sk, 7, 4, legs=.66, calf=.55, span=.30, top=.10, stiffness=1., drag=.5, gravity=.6, collide='legs')
    ch.add(sk); ch.add(lining(sk, .003, 'plain', col='#565c70', size=(48, 48)))
    baji(ch, '#a9adb8', '#565c70', top=.93)
    shoes(ch, '#e9e2d4', '#8f95a4')
    sash = np.array([B.ring_y(y, 36, o, convex=1.) for y, o in ((1.165, .020), (1.16, .025), (1.120, .026), (1.112, .021))])
    ch.add(loft(sash, True, 'nb', flip=True, col='#565c70', fold=8), 'torso')

    # the brown red cloth from the left shoulder to the right hip
    def gasa(v):
        x, y, z = v.T
        d = (y - 1.155) + (x - .150) * 1.02                         # below the slanting line
        up = np.where(y > 1.43, np.hypot(x, z - .010) - np.interp(y, [1.43, 1.475], [.030, .084]), 1)
        return np.minimum.reduce([-d * .70, y - 1.045, up, x + .178])
    gs = B.shell(TOP, gasa, off=.030, it=8, fat=lambda v: .014 * smooth(1.24, 1.06, v[:, 1]), paint='no_gasa')
    ch.add(gs, *TOP); ch.add(lining(gs, .003, 'plain', col='#5c1f1c', size=(48, 48)))
    ov = overskirt(sk, .46, 1.10, .62, .012, 5, 'no_gasa')
    ch.add(ov); ch.add(lining(ov, .002, 'plain', col='#5c1f1c', size=(48, 48)))
    gt = Bvh(gs.v, gs.f)
    q = np.array([-.072, 1.395, -.110])
    Q, N, _, _ = gt.near(q[None])
    k = Q[0] + N[0] * .006
    a = np.linspace(0, 2 * np.pi, 21)
    ch.add(tube(k + np.stack([np.cos(a) * .024, np.sin(a) * .024, 0 * a], 1) @ facing(-N[0]).T, .0052, 7, paint='metal', col='#f0cf8a', dark='#9a6a34', cap=False), 'torso')
    for i, (dx, L) in enumerate(((-.014, .17), (.014, .13))):
        p = k + [dx * .6, -.020, 0]
        ch.add(hang(rig, f'gasa{i}', 'UpperChest', [p, p + [dx, -.05, -.016], p + [dx * 1.3, -L * .6, -.018], p + [dx * 1.4, -L, -.012]], .020, 3, (0, 0, -1), 'nb_ribbon', spring=dict(stiffness=.8, drag=.5, gravity=.8), col='#b0503a', deep='#5c1f1c'))
    # beads, three times round
    bt = Bvh(np.vstack([gs.v]), gs.f)
    for lp, (L, n, r, off) in enumerate(((.300, 46, .0078, .020), (.235, 38, .0072, .034))):
        P = spline([(0, 1.486, .066), (-.058, 1.476, .036), (-.082, 1.440, -.020), (-.066, 1.470 - L * .55, -.110), (0, 1.478 - L, -.126), (.066, 1.470 - L * .55, -.110), (.082, 1.440, -.020), (.058, 1.476, .036)], n, True)
        Q, N, _, _ = B.tree('torso').near(P)
        P = Q + N * (off + r) + [0, 0, -.006]
        for i, p in enumerate(P):
            big = i == np.argmin(P[:, 1])
            ch.add(sphere(p, r * (1.7 if big else 1.), 7 if not big else 10, 5 if not big else 7, 'ember_gem' if big else 'plain', **({} if big else dict(col='#5a3424')), share='bead' if not big else None), 'torso')
    # the board that speaks for him
    b = np.array([.030, 1.240, -.176])
    ch.add(box_((.048, .084, .008), 'no_plaque').xform(R=rot([0, 1, 0], -8) @ rot([1, 0, 0], 6) @ rot([0, 0, 1], 4), t=b), bone='Chest')
    # wooden fish at the right hip and the stick for it
    m = B.ring_y(1.10, 96, .060, convex=1.)[27]
    w_ = sphere((0, 0, 0), .046, 20, 14, 'no_fish', (1., .88, .92))
    ch.add(w_.xform(R=rot([0, 1, 0], 100), t=m + [0, -.060, 0]), bone='Hips')
    ch.add(tube([m + [0, -.020, 0], m + [-.006, .020, .0]], .0045, 6, paint='rope', turns=10, col='#b0503a', dark='#5c1f1c'), bone='Hips')
    ch.add(tube([m + [.006, .010, -.046], m + [.012, -.09, -.052], m + [.016, -.170, -.050]], [.0045, .0050, .0058], 7, paint='is_wood'), bone='Hips'); ch.add(sphere(m + [.017, -.180, -.050], .0125, 10, 7, 'is_wood'), bone='Hips')
    # wide hat of reeds on his back, snow on it
    g0, R_ = np.array([0, 1.330, .160]), rot([1, 0, 0], -82)
    a = np.linspace(0, 2 * np.pi, 44, endpoint=False)
    hx = 1 + .035 * np.cos(a * 6)
    rg = lambda r, y: (np.stack([np.sin(a) * r * hx, np.full(44, y), np.cos(a) * r * hx], 1)) @ R_.T + g0
    hat = orient_out(loft(np.array([rg(r, y) for r, y in ((0, -.150), (.050, -.122), (.110, -.086), (.180, -.044), (.245, -.004), (.252, .004))]), True, 'straw', col='#d9b878', dark='#8a6434', n=72, m=16), g0[None] - np.array([0, 0, .4]))
    c_ = hat.v.mean(0)
    fn = np.cross(hat.v[hat.f[:, 1]] - hat.v[hat.f[:, 0]], hat.v[hat.f[:, 2]] - hat.v[hat.f[:, 0]])
    if fn[:, 2].sum() < 0:
        hat.f = hat.f[:, ::-1]
    del c_
    ch.add(hat, bone='UpperChest'); ch.add(lining(hat, .004, 'no_straw', size=(128, 48)), bone='UpperChest')
    sn = loft(np.array([rg(r, y - .010) for r, y in ((0, -.152), (.050, -.126), (.105, -.092), (.140, -.068), (.150, -.060))]), True, 'plain', col='#f4f7ff')
    fn = np.cross(sn.v[sn.f[:, 1]] - sn.v[sn.f[:, 0]], sn.v[sn.f[:, 2]] - sn.v[sn.f[:, 0]])
    if fn[:, 2].sum() < 0:
        sn.f = sn.f[:, ::-1]
    ch.add(sn, bone='UpperChest')
    for sg in (-1, 1):
        ch.add(tube(spline([(sg * .100, 1.420, .130), (sg * .092, 1.474, .050), (sg * .074, 1.440, -.060), (sg * .020, 1.380, -.140), (0, 1.372, -.148)], 16), .0044, 6, paint='plain', col='#565c70'), 'torso')
    # the shaved head: brows, long ears, a breath of stubble
    ph = np.linspace(-180, 180, 48, endpoint=False)
    lo = np.interp(np.abs(ph), [0, 20, 40, 56, 68, 78, 88, 100, 120, 145, 180], [38, 38, 33, 22, 10, 4, 6, 4, -18, -34, -38])
    R = np.array([H.at(ph, lerp(lo, 89, k), .0014 + .0032 * min(k * 8, 1)) for k in (1., .9, .8, .7, .6, .5, .42, .33, .26, .18, .12, .04, 0)])
    ch.add(orient_out(loft(R, True, 'no_stubble'), H.c[None]), bone='Head')
    ch.finish(out, iris_of('grey'), dict(root='#77727a', mid='#8f8a92', tip='#aaa6ae', shine='#e0dde4', dark=np.array([.66, .64, .70])), atlas=1024, density=620, hair_size=(256, 512))


@painter
def no_straw(c):
    return straw.__wrapped__(c, '#c9a468', '#7a5630', 72, 16) if hasattr(straw, '__wrapped__') else (np.tile(C('#b8935a'), (len(c.s), 1)) * (.86 + .2 * np.abs(((c.s * 72) % 1) - .5))[:, None], .1)


@painter
def no_bark(c, col='#b98a56', dark='#5a3a22', w=.0175, h=.0120):
    """linden bark, plaited"""
    i, j = np.floor(c.x / w), np.floor(c.y / h)
    u, v = (c.x / w) % 1 - .5, (c.y / h) % 1 - .5
    up = ((i + j) % 2) == 0
    k = np.where(up, np.cos(u * np.pi) * smooth(.52, .36, np.abs(v)), np.cos(v * np.pi) * smooth(.52, .36, np.abs(u)) * .82)
    t = .84 + .32 * vnoise(np.where(up, j, i) * 7.7 + .5, np.where(up, 3., 9.), 4)
    r = lerp(np.tile(C(dark), (len(u), 1)), C(col) * 1., np.clip(k, 0, 1)[:, None]) * t[:, None]
    return shade_ao(c, r, .5), .12


@painter
def no_fish(c):
    """a wooden fish that never closes its eyes"""
    x, y, z = c.p.T
    q = ridge(x * 40, y * 60 + z * 20, 3, 4)
    r = lerp(np.tile(C('#b06a38'), (len(x), 1)), C('#6a3418'), (smooth(.5, .95, q) * .6)[:, None])
    r = over(r, '#1d0f0c', smooth(.0050, .0034, np.abs(y + .010)) * (z < .012))
    r = over(r, '#1d0f0c', smooth(.0075, .0060, np.hypot(y + .010, z - .012)) * (np.abs(x) > .02))
    d = np.hypot(y - .016, z + .012)
    r = over(r, '#ffe0a8', band(d, .0060, .0082, .0005) * (np.abs(x) > .02) * .9)
    r = over(r, '#ffe0a8', smooth(.0028, .0018, d) * (np.abs(x) > .02) * .9)
    return shade_ao(c, r, .4), .25


# ================================================================ the old man who digs for ginseng
def mani(out):
    """어인마니: 산삼 캐는 이들의 우두머리. 오소리털 모자, 사슴가죽 앉을깨, 등에는 주루먹과 설피"""
    ch = Char('mani', 'Male', skin='#dcab86', seed=49, face=dict(skin='#dcab86', brow='#d3cfd4', lash='#4a3a36', eye_h=.72, eye_w=1.0, eye_tilt=-7., jaw=1.05, blush_k=.70, blush='#d8694c', lip='#b56a52', fringe=.3, fringe_k=.25, age=.88))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.28); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.66 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .50)
    n0 = len(ch.parts)
    jeogori(ch, '#6f7a4a', '#4a5234', '#e9dcc0', 'slim', gorm=False)
    quilted(ch, n0, col='#7c8650', hem=.034, trim='#4a5234', seed=4, w=.0145, stitch='#e6e6b8')
    warm_legs(ch, '#8a7a62', '#4a5234', w=.018, stitch='#efe2c6', seed=6)
    fur_boots(ch, '#5a3f2e', BADGER, .34, '#e9d3a8')
    sk = skirt(B.ring_y(1.10, 60, .016, convex=1.), [1.10, 1.06, 1.00, .93, .86, .81], [0, .008, .020, .034, .046, .052], paint='no_nubi', col='#7c8650', deep='#565f36', w=.018, hem=.026, trim='#4a5234', stitch='#e6e6b8', seed=6, wave=.014)
    ring_chains(rig, 'bell', 'Hips', sk, 6, 3, legs=.62, span=.25, top=.20, stiffness=1.2, drag=.5, gravity=.5, collide='legs')
    ch.add(sk); ch.add(lining(sk, .003, 'plain', col='#3f462c', size=(48, 48)))
    fur_vest(ch, 'no_hide', BADGER, 1.050, .046, .030, '#4a2c20', .150, .0125)
    belt = np.array([B.ring_y(y, 44, o, convex=1.) for y, o in ((1.140, .034), (1.136, .041), (1.118, .043), (1.100, .041), (1.096, .034))])
    ch.add(loft(belt, True, 'rope_belt', flip=True), 'torso')
    f = B.ring_y(1.118, 96, .046, convex=1.)
    # the seat of deer hide hangs behind him
    panel(ch, 'seat', 'Hips', 1.10, .145, -.145, [1.10, 1.04, .95, .86, .79], [0, .012, .034, .056, .070], .044, 9, 2, 3, 'no_hide', lin='#8a5a3a', legs=.2, cut=lambda s: 1 - .10 * np.abs(s * 2 - 1) ** 3)
    # small pick, knife of antler
    R_ = rot([0, 1, 0], 82) @ rot([1, 0, 0], 7)
    for m in (tube([(0, .05, 0), (0, -.24, 0)], [.0095, .0110], 8, paint='is_wood'), tube(spline([(-.085, -.018, 0), (-.045, .022, 0), (0, .036, 0), (.045, .024, 0)], 12), [.002, .005, .008, .010, .0115, .012, .012, .012, .0115, .011, .0105, .008], 7, paint='no_iron', flat=.7)):
        ch.add(m.xform(R=R_, t=f[26] + [.016, -.020, 0]), bone='Hips')
    P = spline([(0, .01, 0), (.006, -.05, .004), (-.004, -.11, .006), (.004, -.16, .002)], 10)
    ch.add(tube(P, [.0125, .0135, .0130, .0125, .0125, .0120, .0110, .0095, .007, .002], 9, paint='no_horn').xform(R=rot([0, 1, 0], -70), t=f[70] + [-.014, -.020, 0]), bone='Hips')
    # the pack plaited from linden bark: ginseng with its berries looks out of it
    bc = np.array([0, 1.145, .262])
    for m in basket(.300, .190, .300, 1.06, 30, paint='no_bark'):
        ch.add(m.xform(R=rot([1, 0, 0], -4), t=bc), bone='UpperChest')
    ch.add(sphere(bc + [0, .285, .010], .118, 18, 8, 'no_hide', (1.10, .34, .74), spots=False), bone='UpperChest')
    rng = np.random.RandomState(5)
    for x, z, hh, sz in ((-.080, .02, .150, 1.), (.030, -.030, .205, 1.15), (.095, .035, .130, .9)):
        o = bc + np.array([x, .300, z])
        t = o + [x * .20, hh, .010]
        ch.add(tube(spline([o, (o + t) / 2 + [.008, 0, 0], t], 7), [.0052, .0048, .0045, .0042, .0040, .0038, .0034], 6, paint='plain', col='#7fa04a'), bone='UpperChest')
        for i in range(4):
            q = i * np.pi / 2 + rng.uniform(0, .6)
            d = np.array([np.cos(q), .30, np.sin(q)])
            s_ = t - [0, .020, 0]
            e = s_ + d * .052 * sz
            ch.add(tube([s_, e], .0024, 5, paint='plain', col='#7fa04a', share='gst'), bone='UpperChest')
            for j, (b_, L) in enumerate(((0, 1.), (.75, .78), (-.75, .78), (1.45, .5), (-1.45, .5))):
                dd = np.array([np.cos(q + b_), -.16, np.sin(q + b_)])
                ch.add(sprig(e, dd, (0, 1, 0), .062 * L * sz, .027 * L * sz, ('#2f7a45', '#9ccf62')), bone='UpperChest')
        ch.add(tube([t, t + [0, .050, 0]], .0022, 5, paint='plain', col='#7fa04a'), bone='UpperChest')
        for i in range(11):
            v = rng.normal(size=3)
            v = v / np.linalg.norm(v)
            ch.add(sphere(t + [0, .056, 0] + v * [.0150, .0120, .0150], .0078, 7, 5, 'no_berry', share='brr'), bone='UpperChest')
    for sg in (-1, 1):
        ch.add(tube(spline([(sg * .085, 1.405, .165), (sg * .104, 1.476, .030), (sg * .102, 1.395, -.100), (sg * .116, 1.250, -.124), (sg * .146, 1.165, -.024), (sg * .115, 1.150, .165)], 20), .0110, 6, paint='rope', turns=30, col='#c9a068', dark='#5a3a22', flat=.6), 'torso')
    # snow shoes tied to the pack
    for sg in (-1, 1):
        a = np.linspace(0, 2 * np.pi, 27)
        egg = np.stack([np.cos(a) * .074 * (1 + .14 * np.sin(a)), np.sin(a) * .128, 0 * a], 1)
        T_ = dict(R=rot([0, 0, 1], sg * 13) @ rot([1, 0, 0], 3), t=bc + [sg * .078, .150, .118 + .012 * (sg > 0)])
        ch.add(tube(egg, .0078, 7, paint='is_wood', cap=False, share='snw').xform(**T_), bone='UpperChest')
        for y in (-.055, .0, .055):
            w = .074 * np.sqrt(1 - (y / .128) ** 2)
            ch.add(tube([(-w, y, 0), (w, y, 0)], .0040, 5, paint='rope', turns=10, col='#e9d3a8', dark='#8a6434', share='snr').xform(**T_), bone='UpperChest')
        for x in (-.026, .026):
            ch.add(tube([(x, -.115, .002), (x, .115, .002)], .0036, 5, paint='rope', turns=14, col='#e9d3a8', dark='#8a6434', share='sns').xform(**T_), bone='UpperChest')
    # cap of badger: a dome of hide, a broad roll of fur, flaps over the ears
    h = ch.hair
    h.sweep(RISE, None, (180, 74), .010, 13, edge=.16)
    spikes(h, [(66, 20, 78, -18, .014, .013), (-66, 20, -78, -18, .014, .013), (170, -22, 172, -54, .022, .015), (-150, -22, -152, -50, .022, .014), (128, -10, 128, -40, .018, .013), (-122, -10, -122, -38, .018, .013), (150, -20, 149, -52, .020, .013)])
    lo = [(0, 50), (30, 48), (60, 40), (90, 32), (120, 28), (150, 26), (180, 25)]
    e = kerchief(ch, lo, tail=False, paint='no_hide', h=.030, spots=False, col='#7a4f34', deep='#4a2c20')
    ch.add(fur_trim(e + [0, .004, 0], .0265, lambda p: nz(p - H.c) + [0, .5, 0], 72, 11, .55, seed=3, **BADGER), bone='Head')
    for sg in (-1, 1):
        P = np.array([H.at(sg * q, t, .030)[0] for q, t in ((84, 24), (88, 2), (92, -22), (95, -40))])
        ch.add(fur_trim(P, np.array([.022, .030, .031, .026, .012]), nz(P.mean(0) - H.c) * [1, .1, 1] + [0, -.25, 0], 20, 10, .5, closed=False, seed=8 + sg, share='flap', **BADGER), bone='Head')
        ch.add(tube(spline([P[-1], P[-1] + [0, -.030, -.006], P[-1] + [-sg * .008, -.075, -.010]], 7), .0030, 5, paint='plain', col='#c8402f'), bone='Head')
    ch.add(sphere(H.at(0, 64, .050)[0], .0125, 12, 8, 'ember_gem'), bone='Head')
    whiskers(ch, .165, .0155, 17, 62, .046, .030, .0100)
    ch.finish(out, iris_of('brown'), dict(root='#c9c5c8', mid='#dcd9dc', tip='#f2f0f2', shine='#ffffff', dark=np.array([.70, .68, .76])), atlas=1024, density=620, hair_size=(256, 512))


@painter
def no_berry(c):
    n = c.n[:, 1] * .5 + .5
    r = lerp(C('#a81228'), C('#ff4a4e'), smooth(.1, .8, n)[:, None])
    return over(r, '#ffe2dc', smooth(.80, .92, n) * .85), .2


@painter
def rope_belt(c):
    a = np.abs(((c.s * 46 + c.t * 2.4) % 1) - .5) * 2
    r = lerp(np.tile(C('#d8b47a'), (len(a), 1)), C('#6a4426'), (smooth(.45, 1., a) * .75)[:, None])
    return shade_ao(c, r, .5), .15


# ================================================================ two who followed the voice and were given back
def makdong(out):
    """막동: 젊은 심마니. 누빈 저고리에 사슴가죽 배자, 머리에는 무명 수건"""
    ch = Char('makdong', 'Male', skin='#e0a684', seed=52, face=dict(skin='#e0a684', brow='#2c1d1a', lash='#2a1a18', eye_h=.92, eye_w=1.02, eye_tilt=-1., jaw=1.0, blush_k=.55, blush='#dd7c60', lip='#c07a66', fringe=.25, fringe_k=.2, age=.10))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.28); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.66 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .50)
    n0 = len(ch.parts)
    jeogori(ch, '#a4623a', '#f3e6cf', '#f3e6cf', 'slim', gorm=False)
    quilted(ch, n0, col='#a9663c', hem=.034, trim='#6a3a2a', seed=5, w=.0155, stitch='#f2d3a4')
    warm_legs(ch, '#59687c', '#a9663c', w=.018, stitch='#b9cbe0', seed=8)
    fur_boots(ch, '#6a4630', WOLF, .33, '#e9d3a8')
    sk = skirt(B.ring_y(1.10, 54, .016, convex=1.), [1.10, 1.05, .98, .90, .84], [0, .014, .034, .054, .064], clear=lambda y: B.ring_y(y, 54, .034, convex=1.) if y > .93 else None, paint='no_nubi', col='#a9663c', deep='#7a4426', w=.018, hem=.026, trim='#6a3a2a', stitch='#f2d3a4', seed=6, wave=.012)
    ring_chains(rig, 'bell', 'Hips', sk, 6, 3, legs=.62, span=.25, top=.20, stiffness=1.2, drag=.5, gravity=.5, collide='legs')
    ch.add(sk); ch.add(lining(sk, .003, 'plain', col='#5a3222', size=(48, 48)))
    fur_vest(ch, 'no_hide', HARE, 1.060, .046, .030, '#4a2c20', .150, .0120, col='#8d5c3a', deep='#5a3826', spots=False)
    belt = np.array([B.ring_y(y, 44, o, convex=1.) for y, o in ((1.140, .034), (1.136, .041), (1.118, .043), (1.100, .041), (1.096, .034))])
    ch.add(loft(belt, True, 'rope_belt', flip=True), 'torso')
    f = B.ring_y(1.118, 96, .050, convex=1.)
    # a pouch of plaited bark with one root in it, a small pick at the other side
    k = f[66]
    for m in basket(.105, .070, .120, 1.10, 18, paint='no_bark'):
        ch.add(m.xform(R=rot([0, 1, 0], -58), t=k + [-.030, -.135, -.014]), bone='Hips')
    ch.add(tube([k, k + [-.026, -.030, -.014]], .0036, 5, paint='rope', turns=8, col='#e9d3a8', dark='#8a6434'), bone='Hips')
    g = k + [-.030, -.020, -.014]
    for d in ((.020, .060, .004), (-.018, .052, .010), (.002, .070, -.012)):
        ch.add(tube(spline([g, g + np.array(d) * .6, g + np.array(d)], 5), [.0060, .0052, .0040, .0028, .0014], 6, paint='plain', col='#e6cf9a', share='rt'), bone='Hips')
    R_ = rot([0, 1, 0], 82) @ rot([1, 0, 0], 7)
    for m in (tube([(0, .05, 0), (0, -.22, 0)], [.0095, .0110], 8, paint='is_wood'), tube(spline([(-.080, -.018, 0), (-.045, .020, 0), (0, .034, 0), (.045, .022, 0)], 12), [.002, .005, .008, .010, .0115, .012, .012, .012, .0115, .011, .0105, .008], 7, paint='no_iron')):
        ch.add(m.xform(R=R_, t=f[26] + [.016, -.020, 0]), bone='Hips')
    # a knitted scarf from the village, hair pulled up and a cloth tied round it
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    n1 = np.array([0, 1.478, .010])
    P = n1 + np.stack([np.sin(a) * .082, .012 * np.cos(a), np.cos(a) * .080 - .004], 1)
    ch.add(fur_ring(P, .0260, 9, 30, bump=.07, seed=3, paint='no_knit', cols=('#3f6a8a', '#e9dcc0', '#3f6a8a')), 'torso')
    h = ch.hair
    h.cap(RISE, .006)
    h.sweep(RISE, None, (180, 74), .012, 15, edge=.14)
    topknot(ch, 76, .026, .050)
    for q in (-1, 1):
        h.fringe([(q * 14, 46, q * 22, 30, q * 27, 1.640, .012), (q * 30, 42, q * 50, 20, q * 60, 1.600, .011)], lift=.012, tuck=.010)
    lo = [(-180, -22), (-130, -12), (-90, 8), (-50, 29), (0, 37), (50, 29), (90, 8), (130, -12)]
    head_band(ch, lo, .038, .019, 60, 'no_kerch')
    b = H.at(168, -20, .034)[0]
    for sg in (-1, 1):
        ch.add(hang(rig, 'tie' + ('L' if sg < 0 else 'R'), 'Head', [b, b + [sg * .014, -.035, .010], b + [sg * .024, -.085, .012]], np.interp(np.linspace(0, 1, 14), [0, .3, 1], [.018, .030, .034]), 2, (0, 0, 1), 'no_kerch', spring=dict(stiffness=.7, drag=.45, gravity=.6)))
    ch.finish(out, iris_of('brown'), dict(root='#1c1414', mid='#3a2620', tip='#5c3e30', shine='#a98a74', dark=np.array([.58, .55, .58])), atlas=1024, density=560, hair_size=(256, 512))


def solne(out):
    """솔네: 심마니. 솜 둔 저고리에 짧은 치마, 털배자, 머리에는 목화 무늬 머릿수건"""
    ch = Char('solne', 'Female', long=True, skin='#eeb999', seed=53, face=dict(skin='#eeb999', brow='#3a2420', lash='#2a1818', eye_h=.98, eye_w=1.02, eye_tilt=-2., jaw=1.0, cheek=1.02, blush_k=.75, blush='#e88670', lip='#cf7264', fringe=.30, fringe_k=.3, age=.18))
    B, rig, H = ch.body, ch.rig, ch.head
    ch.skin_area(['torso'], lambda v: v[:, 1] - 1.26); ch.skin_area(['Lhand', 'Rhand']); ch.skin_area(['skull'], lambda v: 1.53 - v[:, 1]); ch.skin_area(['Larm', 'Rarm'], lambda v: np.abs(v[:, 0]) - .46)
    n0 = len(ch.parts)
    jeogori(ch, '#8c5a84', '#fbf0dc', '#5a3250', 'slim', gorm=False, hemy=1.10, off=.011)
    quilted(ch, n0, col='#96608c', hem=.030, trim='#fbf0dc', seed=6, w=.0155, stitch='#f0cfe6')
    warm_legs(ch, '#6a5a50', '#96608c', top=1.02, w=.017, stitch='#d9c6b4', seed=9)
    fur_boots(ch, '#7a5236', HARE, .32, '#e9d3a8')
    ys = [1.16, 1.11, 1.03, .93, .82, .71, .61]
    sk = skirt(B.ring_y(1.16, 64, .016, convex=1.), ys, [0, .012, .034, .062, .086, .104, .114], clear=lambda y: B.ring_y(y, 64, .030, convex=1.) if y > .87 else None, paint='no_nubi', col='#4c7466', deep='#2f5046', w=.019, hem=.034, trim='#e0b25a', stitch='#a9cfc0', seed=7, wave=.014)
    ring_chains(rig, 'skirt', 'Hips', sk, 7, 4, legs=.55, span=.30, top=.16, stiffness=1., drag=.5, gravity=.6, collide='legs')
    ch.add(sk); ch.add(lining(sk, .003, 'plain', col='#24403a', size=(48, 48)))
    fur_vest(ch, 'no_nubi', BADGER, 1.090, .036, .0235, '#5a2c20', thick=.0100, flat=True, col='#c98a3e', pat=True, patc='#fff0cc', w=.016, stitch='#ffe6b0', seed=9)
    belt = np.array([B.ring_y(y, 40, o, convex=1.) for y, o in ((1.152, .028), (1.148, .034), (1.134, .036), (1.120, .034), (1.116, .028))])
    ch.add(loft(belt, True, 'rope_belt', flip=True), 'torso')
    k = B.ring_y(1.118, 48, .036, convex=1.)[14]
    for m in basket(.120, .085, .110, 1.10, 20, paint='no_bark'):
        ch.add(m.xform(R=rot([0, 1, 0], 62), t=k + [.040, -.130, -.010]), bone='Hips')
    ch.add(tube([k, k + [.034, -.028, -.010]], .0036, 5, paint='rope', turns=8, col='#e9d3a8', dark='#8a6434'), bone='Hips')
    c0 = k + [.040, -.022, -.010]
    for i in range(7):
        q = i * 2.4
        ch.add(sphere(c0 + [np.cos(q) * .022 * (i > 0), .004 * (i % 2), np.sin(q) * .020 * (i > 0)], .0120, 8, 6, 'no_berry', share='brr'), bone='Hips')
    c, _ = hair_bun(ch, True, .85)
    side_locks(ch.hair)
    ch.hair.fringe([(0, 55, -14, 40, -22, 1.512, .016), (5, 55, 20, 39, 30, 1.510, .016)], lift=.012, tuck=.010)
    lo = [(0, 50), (30, 46), (55, 32), (80, 10), (105, -8), (130, -18), (155, -24), (180, -26)]
    kerchief(ch, lo, paint='no_kerch', h=.024, col='#c8483a', flower='#fff2dc')
    ch.finish(out, iris_of('brown'), dict(root='#201414', mid='#40281f', tip='#6a4634', shine='#b99178', dark=np.array([.58, .55, .58])), atlas=1024, density=560, hair_size=(256, 512))


@painter
def no_kerch(c, col='#efe3cc', flower=None):
    """homespun cotton, a small flower here and there"""
    r = np.tile(C(col), (len(c.s), 1)) * (.90 + .10 * np.sin(c.x / .0016) * np.sin(c.y / .0016) + .10 * fbm(c.x * 60, c.y * 60, 3, 3))[:, None]
    if flower:
        w = .030
        j = np.floor(c.y / w)
        u, v = ((c.x / w + .5 * (j % 2)) % 1 - .5) * w, (c.y / w % 1 - .5) * w
        a, d = np.arctan2(v, u), np.hypot(u, v)
        r = over(r, flower, smooth(.0092, .0080, d / (.72 + .28 * np.abs(np.cos(a * 2.5)))))
        r = over(r, '#f0b93f', smooth(.0028, .0020, d))
    return shade_ao(c, r, .5), 0.


ALL = dict(gudeul=gudeul, daon=daon, soebi=soebi, mukeon=mukeon, mani=mani, makdong=makdong, solne=solne)
if __name__ == '__main__':
    for n in (sys.argv[2].split(',') if len(sys.argv) > 2 else ALL):
        ALL[n](sys.argv[1])
