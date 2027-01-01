"""The creatures of the snow land: the lord of the mountain, and the white tiger of light that a hunter calls out of his gun."""
import os
import sys
from functools import lru_cache
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
from paint import (painter, C, cloth, over, band, shade_ao, vnoise, fbm, ridge, aa, lerp, smooth)
from mesh import *
from sdf import *
from critters import FakeBase, Critter
from beasts import fbm3, vn3, cells3, crack3, ridge3, frame_to, b2_bigeye, b2_mouth
from characters.common import fur_ring, rope

DEG = np.pi / 180


@lru_cache(None)
def turing(seed, h=184, w=208, aniso=2.3, n=3800, F=.038, K=.0605):
    """stripes the way a skin makes them: two dyes that react and spread, faster round the body (columns) than along it (rows). One wave = 11.5 rows"""
    r = np.random.RandomState(seed)
    wob = gaussian_filter(r.rand(h, w), (4, 10), mode='wrap')
    wob = (wob - wob.mean()) / wob.std()
    v = np.where(np.sin(2 * np.pi * np.arange(h)[:, None] / 11.5 + 1.25 * wob) > .5, .45, 0.) * (gaussian_filter(r.rand(h, w), 2, mode='wrap') > .46)
    u = 1 - v
    R = np.roll
    for _ in range(n):
        lu = R(u, 1, 0) + R(u, -1, 0) - 2 * u + aniso * (R(u, 1, 1) + R(u, -1, 1) - 2 * u)
        lv = R(v, 1, 0) + R(v, -1, 0) - 2 * v + aniso * (R(v, 1, 1) + R(v, -1, 1) - 2 * v)
        uvv = u * v * v
        u += .16 * lu * .8 - uvv + F * (1 - u)
        v += .08 * lv * .8 + uvv - (F + K) * v
    a, b = np.percentile(v, (4, 96))
    return np.clip((v - a) / (b - a), -.1, 1.1)


def stripes(u, v, seed=1):
    """u along the spine, v round the body, both counted in waves"""
    f = turing(seed)
    return map_coordinates(f, [u * 11.5 % f.shape[0], v * 11.5 % f.shape[1]], order=3, mode='grid-wrap')


def ab(p):
    return np.abs(p[:, 0:1]) * [1, 0, 0] + p * [0, 1, 1]


# =================================================================== the lord of the mountain
INK, FUR, SHADE = '#222a44', '#f6f8fd', '#b7c6e6'
SPOT = ((-.34, .955, .150), (.630, .945, .170))          # the seal on shoulder and haunch: z, y, radius


def tg_fur(c, flow, warm=0.):
    """white coat: light where it lies open, blue in the folds, fine strokes along the lie of the hair"""
    p = c.p
    a = fbm3(p * flow, 1., 3, 3)
    b = fbm3(p * (np.asarray(flow) * .33), 1., 3, 8)
    r = lerp(np.tile(C(SHADE), (len(p), 1)), C(FUR), smooth(.24, .60, .55 * a + .45 * b)[:, None])
    r = lerp(r, C('#dbe5f8'), (smooth(.1, -.8, c.n[:, 1]) * .55)[:, None])
    r = over(r, '#ffffff', smooth(.60, .74, a) * .8)
    return r, a


def seal(d, al, r):
    """three commas chasing one another inside a double ring"""
    q = d / r
    s = np.abs(((al * 3 / (2 * np.pi) + 1.15 * q ** .8) % 1) - .5) * 2
    arm = smooth(.60 + .30 * q, .50 + .30 * q, s) * smooth(.80, .74, q) * smooth(.10, .16, q)
    return np.maximum.reduce([arm, smooth(.115, .085, q), band(q, .875, .955, .02), band(q, 1.04, 1.075, .015) * .9])


@painter
def tg_coat(c, seals=True, glow='#9fe2ff'):
    x, y, z = c.p.T
    ax, sg = np.abs(x), np.sign(x)
    leg = smooth(.86, .66, y)
    front = z < .12
    lx, lz = np.where(front, .222, .200), np.where(front, np.interp(y, [.1, .2, .6, .9], [-.45, -.40, -.34, -.36]), np.interp(y, [.08, .32, .58, .9], [.68, .80, .53, .62]))
    r, a = tg_fur(c, (46, 46, 7) if leg.mean() < .5 else (46, 9, 46))
    th = np.arctan2(x, y - .96)
    w1 = .05 * np.sin(z * 9 + 1) * np.abs(th)
    f1 = stripes((z + w1 + 3.) / .142, th * .36 / .142 + 40, 1)
    ph = np.arctan2(ax - lx, z - lz)
    f2 = stripes((y + 2.) / .112, ph * .115 / .112 + 9 + 11 * sg + 5 * front, 2)
    f = lerp(f1, f2, leg) + .30 * (a - .5)
    low = np.abs(th)
    thr = .47 + .75 * smooth(1.75, 2.35, low) * (1 - leg) + .55 * smooth(-.50, -.66, z) * (1 - leg) * smooth(.35, 1.1, low)
    thr = thr + leg * (.13 + .42 * smooth(.2, -.7, c.n[:, 0] * sg)) + .5 * smooth(.20, .10, y)
    k = smooth(thr, thr + .10, f)
    m = np.zeros(len(x))
    g = np.zeros(len(x))
    if seals:
        for cz, cy, R in SPOT:
            d = np.hypot(z - cz, y - cy)
            on = (ax > .13) * smooth(.25, .5, np.abs(c.n[:, 0]))
            k = k * (1 - on * smooth(R * 1.34, R * 1.20, d))
            g = np.maximum(g, seal(d, np.arctan2(y - cy, (z - cz)), R) * on * (d < R * 1.2))
    r = over(r, '#44547f', smooth(thr - .10, thr + .02, f) * (k >= 0) * .5 * smooth(0, .2, k + .4 * smooth(thr - .1, thr, f)))
    r = over(r, INK, k)
    r = over(r, '#46557e', k * smooth(.60, .72, a) * .55)                       # single hairs catch the light
    r = shade_ao(c, r, .5, (.72, .80, 1.))
    if seals:
        r = lerp(r, C(glow), g[:, None])
        m = np.where(g > .45, .75, 0.)
    return r, m


@painter
def tg_face(c):
    x, y, z = c.p.T
    ax = np.abs(x)
    r, a = tg_fur(c, (70, 18, 18))
    hair = .012 * (a - .5)
    fi = np.arctan2(y - 1.335, -(z + .900)) / DEG
    k = np.zeros(len(x))

    def bar(u, v, hw, hl):                                                      # brush stroke: u across it, v along it
        return smooth(.0022, -.0022, np.abs(u) + hair - hw * np.sqrt(np.clip(1 - (v / hl) ** 2, 0, 1)) + .05 * (np.abs(v) > hl))
    up = (fi > 30) * (fi < 120)
    V = fi * DEG * .215
    for f0, L, w in ((39, .050, .0095), (53, .044, .0090), (68, .066, .0110)):                  # the sign for king
        k = np.maximum(k, bar(V - f0 * DEG * .215 - .10 * ax * (ax > .0), x, w, L) * up)
    k = np.maximum(k, bar(x, V - 53.5 * DEG * .215, .0080, .064) * up)
    for f0, x0, L, w, sl in ((56, .118, .046, .011, .95), (72, .135, .056, .012, .80), (90, .110, .066, .013, .5), (104, .05, .07, .012, .2)):
        u = V - f0 * DEG * .215 + sl * (ax - x0) * .6
        k = np.maximum(k, bar(u, ax - x0, w, L) * up)
    q, al = np.hypot(y - 1.305, z + 1.090), np.arctan2(y - 1.305, z + 1.090) / DEG
    side = smooth(.060, .095, ax) * (fi < 80)
    for R0, a0, a1, w in ((.122, -66, 6, .0095), (.160, -66, 26, .0115), (.200, -58, 40, .0125), (.240, -52, 44, .0130)):
        t = (al - a0) / (a1 - a0)
        k = np.maximum(k, smooth(.0025, -.0025, np.abs(q - R0 - .012 * np.sin(al * .07 + R0 * 30)) + hair - w * np.sqrt(np.clip(4 * t * (1 - t), 0, 1)) + .05 * ((t < 0) | (t > 1))) * side)
    r = over(r, INK, k)
    # the ring of ink round the eye, drawn out towards the nose and the temple
    ex, ey, ez = ax - .100, y - 1.378, z + 1.055
    e = np.sqrt(ex ** 2 + ey ** 2 + (z + 1.038) ** 2)
    near = z < -.97
    lid = smooth(.0695, .0655, e + .003 * smooth(-.1, .6, ey / .05)) * near
    lid = np.maximum(lid, smooth(.004, -.004, np.abs(ey + .020 + (ex + .05) * .62) - .0062 * smooth(-.095, -.045, ex)) * (ex < -.03) * (ex > -.095) * near)
    lid = np.maximum(lid, smooth(.004, -.004, np.abs(ey - .018 - (ex - .05) * .50) - .010 * smooth(.125, .05, ex)) * (ex > .03) * (ex < .125) * near)
    r = over(r, '#141a2e', lid)
    # muzzle
    mu = smooth(-1.075, -1.125, z) * smooth(1.345, 1.315, y)
    r = lerp(r, C('#ffffff'), (mu * .8 * (1 - k))[:, None])
    for i in range(3):
        for j in range(4):
            r = over(r, INK, smooth(.0052, .0030, np.hypot(ax - .050 - .020 * j, y - 1.262 + .018 * i - .004 * j)) * (z < -1.10) * .9)
    no = smooth(-1.192, -1.202, z) * smooth(1.268, 1.276, y - .25 * np.maximum(.03 - ax, 0)) * smooth(1.348, 1.338, y) * smooth(.060, .052, ax)
    r = lerp(r, lerp(np.tile(C('#c9616c'), (len(x), 1)), C('#f2a3a0'), smooth(1.285, 1.325, y)[:, None]), no[:, None])
    r = over(r, '#3a1522', smooth(.0125, .0085, np.hypot((ax - .027) * .8, (y - 1.298) * 1.1)) * no)
    r = over(r, INK, smooth(.0052, .0030, np.abs(x) + .0) * (z < -1.17) * (y < 1.276) * (y > 1.19))
    # inside of the mouth
    i = smooth(.012, .0, sph(c.p, (0, 1.176, -1.035), .1, (.92, .52, 1.55))) * smooth(-.1, -.5, c.n[:, 1] - .6 * (np.abs(c.n[:, 2]) > .6))
    r = lerp(r, lerp(np.tile(C('#3d0c1c'), (len(x), 1)), C('#a8394a'), smooth(-.95, -1.15, z)[:, None]), i[:, None])
    # ears: rosy and woolly inside, ink with a white moon behind
    er = (y > 1.475) * (ax > .09) * (z > -.97)
    fr = smooth(.15, -.35, c.n[:, 2])
    r = lerp(r, C('#e9b9bd'), (er * fr * smooth(.055, .040, np.hypot(ax - .158, y - 1.535)) * (.55 + .45 * smooth(.45, .6, vnoise(x * 190, y * 60, 3))))[:, None])
    bk = er * (1 - fr) * smooth(1.485, 1.505, y)
    r = over(r, INK, bk)
    r = over(r, '#ffffff', bk * smooth(.026, .020, np.hypot(ax - .160, y - 1.545)))
    return shade_ao(c, r, .5, (.72, .80, 1.)), np.zeros(len(x))


@painter
def tg_jaw(c):
    x, y, z = c.p.T
    r, a = tg_fur(c, (70, 18, 18))
    top = smooth(1.158, 1.170, y)
    r = over(r, '#2a1626', top * smooth(.3, .7, c.n[:, 1]))
    i = smooth(.25, .75, c.n[:, 1]) * smooth(.016, .004, sph(c.p, (0, 1.178, -1.035), .1, (.74, .48, 1.42)))
    r = lerp(r, C('#8a2436'), i[:, None])
    return shade_ao(c, r, .5, (.72, .80, 1.)), 0.


@painter
def tg_lock(c, dark=0., root=FUR, tip='#c3d2f0'):
    t = c.t
    q = vnoise(c.s * 26, c.t * 3 + 7 * dark, 3)
    r = lerp(np.tile(C(root), (len(t), 1)), C(tip), smooth(.45, 1.05, t + .3 * (q - .5))[:, None])
    r = r * (.90 + .16 * q)[:, None]
    if dark:
        r = over(r, INK, smooth(.34, .44, t + .22 * (q - .5)) * smooth(.34 + dark, .24 + dark, t + .22 * (q - .5)))
    return shade_ao(c, r, .45, (.72, .80, 1.)), 0.


@painter
def tg_tail(c):
    t = c.t
    a = fbm3(c.p * [40, 40, 9], 1., 3, 3)
    r = lerp(np.tile(C(SHADE), (len(t), 1)), C(FUR), smooth(.25, .58, a)[:, None])
    L = t * 9.2
    k = smooth(.52, .60, np.abs(((L + .25 * np.sin(c.s * 6.28 + 1)) % 1) - .5) * 2 + .25 * (a - .5) + .18 * np.cos((c.s - .25) * 6.28))
    r = over(r, INK, np.maximum(k * smooth(.02, .08, t), smooth(.90, .94, t + .05 * (a - .5))))
    return shade_ao(c, r, .5, (.72, .80, 1.)), 0.


@painter
def tg_eye(c, c0=(0, 0, 0), r0=.05, sx=1.):
    """gold round a wide black moon, as the old painters saw it"""
    q = (c.p - np.array(c0)) / r0
    x, y = q[:, 0] - .10 * sx * -1, q[:, 1] + .02
    d, f = np.hypot(x, y), q[:, 2] < .1
    r = np.tile(C('#fbfaf2'), (len(d), 1))
    r = over(r, '#9aa6bd', smooth(.72, 1., d) * .6)
    i = aa(d - .88, .03) * f
    k = lerp(np.tile(C('#e88a12'), (len(d), 1)), C('#ffe45e'), smooth(.45, -.55, y)[:, None])
    k = lerp(k, C('#8fd06a'), (band(d, .42, .55, .05) * .75)[:, None])
    k = k * (.90 + .18 * np.abs(np.sin(np.arctan2(y, x) * 15)))[:, None]
    r = lerp(r, k, i[:, None])
    r = over(r, '#3a1c0c', band(d, .82, .91, .03) * f)
    pu = aa(np.hypot(x, y) - .37, .03) * f
    r = over(r, '#0b0c18', pu)
    hi = np.maximum(aa(np.hypot(x + .25, y - .30) - .17, .03), aa(np.hypot(x - .24, y + .26) - .08, .03)) * f
    r = over(r, '#ffffff', hi)
    return r, np.where((i > .5) & (pu < .5) & (hi < .5), .75, .2)


@painter
def tg_ice(c, a='#4f9fe6', b='#c9f0ff', tip='#ffffff'):
    """clear ice: deep blue where it is thick, a white edge, a few cracks"""
    t = c.t
    e = np.abs(((c.s * 6) % 1) - .5) * 2
    r = lerp(np.tile(C(a), (len(t), 1)), C(b), smooth(.0, .85, t)[:, None])
    r = r * (.86 + .22 * (np.floor(c.s * 6) % 2))[:, None]
    r = over(r, tip, np.maximum(smooth(.80, .96, e) * .9, smooth(.90, .99, t)))
    r = over(r, '#eaf9ff', smooth(.90, .97, ridge(c.p[:, 0] * 14 + c.p[:, 2] * 9, c.p[:, 1] * 13, 3, 4)) * .55)
    return shade_ao(c, r, .35, (.65, .80, 1.)), .22


def crystal(p, d, L, w, seed=0, bite=.05, **kw):
    """six-sided ice, slightly uneven, rooted a little below p"""
    r = np.random.RandomState(seed)
    d = nz(np.asarray(d, float))
    F = frame_to(d)
    a = np.arange(6) * np.pi / 3 + r.rand() * 6
    j = 1 + .22 * (r.rand(6) - .5)
    prof = ((0, .84), (.30, 1.), (.72, .88), (.94, .30))
    R = [np.asarray(p) - d * bite + (np.stack([np.cos(a) * j, np.zeros(6), np.sin(a) * j], 1) * w * k + [0, (L + bite) * h, 0]) @ F.T for h, k in prof]
    tip = np.asarray(p) + d * L + F @ np.array([w * .2 * (r.rand() - .5), 0, 0])
    R.append(np.tile(tip, (6, 1)))
    m = loft(np.stack(R), True, 'tg_ice', **kw)
    m = orient_out(m, np.asarray(p) + d * np.linspace(0, L * .8, 12)[:, None])
    f = m.v[m.f]                                                               # flat faces: every face its own corners
    m2 = M(f.reshape(-1, 3), np.arange(len(m.f) * 3).reshape(-1, 3), m.st[m.f].reshape(-1, 2), paint='tg_ice', **kw)
    A = np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1) > 1e-9
    m2.f = m2.f[A]
    m2 = compact(m2)
    return m2


def lock(p, d, L, w, bend=(0, -.25, 0), n=5, flat=.42, seg=6, up=(0, 1, 0), **kw):
    """one tuft of hair: full in the middle, pointed, falling towards bend"""
    p, d = np.asarray(p, float), nz(np.asarray(d, float))
    t = np.linspace(0, 1, n)
    P = p + d * (L * t)[:, None] + np.asarray(bend, float) * (L * t ** 2)[:, None]
    return tube(P, w * np.interp(t, [0, .25, .55, .85, 1], [.72, 1., .84, .36, .02]), seg, up=up, flat=flat, paint=kw.pop('paint', 'tg_lock'), **kw)


TIGER = [('Hips', None, (0, .98, .60)), ('Spine', 'Hips', (0, 1.00, .20)), ('Chest', 'Spine', (0, 1.00, -.20)), ('Neck', 'Chest', (0, 1.10, -.50)), ('Head', 'Neck', (0, 1.27, -.78)),
         ('Jaw', 'Head', (0, 1.225, -.905)),
         ('Tail1', 'Hips', (0, 1.04, .90)), ('Tail2', 'Tail1', (0, .88, 1.14)), ('Tail3', 'Tail2', (0, .68, 1.34)), ('Tail4', 'Tail3', (0, .56, 1.60)), ('Tail5', 'Tail4', (0, .62, 1.88)),
         ('IceTop', 'Head', (0, 1.52, -.88)), ('IceA', 'Chest', (0, 1.28, -.30)), ('IceB', 'Spine', (0, 1.24, .15)), ('IceC', 'Hips', (0, 1.24, .58)), ('Scarf', 'Neck', (0, 1.06, -.66))]
for S_, s_ in (('Left', -1), ('Right', 1)):
    TIGER += [(S_ + 'FrontUp', 'Chest', (s_ * .20, .96, -.34)), (S_ + 'FrontLow', S_ + 'FrontUp', (s_ * .222, .60, -.32)), (S_ + 'FrontFoot', S_ + 'FrontLow', (s_ * .222, .17, -.40)),
              (S_ + 'BackUp', 'Hips', (s_ * .17, .94, .62)), (S_ + 'BackLow', S_ + 'BackUp', (s_ * .205, .58, .52)), (S_ + 'BackHock', S_ + 'BackLow', (s_ * .20, .33, .80)), (S_ + 'BackFoot', S_ + 'BackHock', (s_ * .20, .09, .72)),
              (S_ + 'Eye', 'Head', (s_ * .100, 1.378, -1.055)), (S_ + 'Lid', 'Head', (s_ * .100, 1.378, -1.055)), (S_ + 'Brow', 'Head', (s_ * .100, 1.455, -1.060)), (S_ + 'Ice', S_ + 'FrontUp', (s_ * .30, 1.06, -.34))]


def sangun(out, light=False):
    """the white tiger who rules the mountain; ice has grown out of his back. light: the same beast drawn with few lines, made of nothing but light"""
    k = Critter('baekho' if light else 'sangun', FakeBase([b for b in TIGER if not (light and ('Ice' in b[0] or b[0] in ('Scarf', 'LeftEye', 'RightEye', 'LeftLid', 'RightLid', 'LeftBrow', 'RightBrow')))]))
    T = lambda n: int(n * .30) if light else n
    lock = (lambda *a, **kw: globals()['lock'](*a, **{**kw, 'n': 4, 'seg': 4})) if light else globals()['lock']
    h = {n: k.rig.head[i] for i, n in enumerate(k.rig.names)}

    def body(p):
        q = ab(p)
        d = sph(p, (0, .980, -.24), .335, (.92, 1.05, 1.16))
        d = su(d, sph(p, (0, .985, .22), .275, (.88, .98, 1.35)), .16)
        d = su(d, sph(p, (0, 1.00, .62), .280, (.90, 1.0, 1.08)), .14)
        d = su(d, sph(q, (.135, 1.170, -.30), .170, (.74, 1.15, 1.25)), .09)                # shoulder blades
        d = su(d, cap(p, (0, 1.07, -.42), (0, 1.27, -.78), .255, .195), .12)
        d = su(d, cap(q, (.200, .95, -.34), (.226, .62, -.32), .188, .128), .07)
        d = su(d, cap(q, (.226, .62, -.32), (.224, .20, -.40), .120, .093), .04)
        d = su(d, sph(q, (.222, .082, -.455), .130, (1.04, .66, 1.18)), .05)
        for i, a in enumerate((-.066, -.022, .022, .066)):
            d = su(d, sph(q, (.222 + a, .056, -.575 + 14 * a * a), .040, (.86, 1., 1.25)), .014)
        d = su(d, cap(q, (.165, .93, .62), (.208, .60, .50), .222, .140), .08)
        d = su(d, cap(q, (.208, .58, .52), (.200, .33, .79), .122, .078), .05)
        d = su(d, cap(q, (.200, .33, .79), (.200, .11, .70), .068, .068), .03)
        d = su(d, sph(q, (.200, .072, .620), .112, (1.0, .66, 1.28)), .05)
        for i, a in enumerate((-.060, -.020, .020, .060)):
            d = su(d, sph(q, (.200 + a, .052, .500 + 14 * a * a), .037, (.86, 1., 1.25)), .014)
        return d + .010 * (fbm3(p * [1, 1, .45], 13, 2, 5) - .5)
    m = mesh_sdf(body, (-.46, -.02, -1.0), (.46, 1.40, 1.02), .0185, T(11000), 'tg_coat', seals=not light)
    sg = {'Hips': (h['Hips'] + [0, 0, .10], h['Spine'] + [0, 0, .12], 1.35), 'Spine': (h['Spine'], h['Chest'] + [0, 0, .10], 1.35), 'Chest': (h['Chest'], h['Chest'] + [0, .02, -.18], 1.45), 'Neck': (h['Neck'] + [0, .03, 0], h['Head'], 1.15)}
    for S in ('Left', 'Right'):
        for a, b, r in (('FrontUp', 'FrontLow', .62), ('FrontLow', 'FrontFoot', .50), ('BackUp', 'BackLow', .70), ('BackLow', 'BackHock', .52), ('BackHock', 'BackFoot', .42)):
            sg[S + a] = (h[S + a] - [0, .06 if a.endswith('Up') else 0, 0], h[S + b], r)
        sg[S + 'FrontFoot'] = (h[S + 'FrontFoot'] - [0, .05, .02], h[S + 'FrontFoot'] + [0, -.11, -.16], .62)
        sg[S + 'BackFoot'] = (h[S + 'BackFoot'] - [0, .0, .04], h[S + 'BackFoot'] + [0, -.03, -.20], .58)
    k.add(m, seg=sg, power=5.)

    def head(p):
        q = ab(p)
        d = sph(p, (0, 1.345, -.900), .200, (1.10, .96, 1.05))
        d = su(d, sph(q, (.115, 1.270, -.950), .112, (1., 1.05, 1.)), .05)
        d = su(d, cap(p, (0, 1.340, -1.000), (0, 1.308, -1.150), .094, .064), .05)
        d = su(d, sph(q, (.053, 1.248, -1.125), .080, (1.02, .84, 1.04)), .020)
        d = su(d, box(p, (0, 1.306, -1.196), (.050, .030, .022), .020), .014)
        d = su(d, cap(q, (.040, 1.424, -1.064), (.158, 1.452, -1.010), .038, .034), .028)             # brow
        ear = np.maximum(sph(q, (.158, 1.525, -.850), .078, (1., 1.08, .55)), -sph(q, (.160, 1.540, -.915), .060, (1., 1.1, 1.)))
        d = su(d, ear, .022)
        d = ss(d, sph(q, (.100, 1.374, -1.066), .054), .012)
        d = ss(d, sph(p, (0, 1.172, -1.035), .1, (.92, .52, 1.55)), .012)                          # the mouth
        return np.maximum(d, 1.170 - p[:, 1] + .9 * np.maximum(p[:, 2] + .93, 0) * -1)
    k.add(mesh_sdf(head, (-.30, 1.00, -1.28), (.30, 1.66, -.66), .0105, T(7000), 'tg_face'), 'Head')

    def jaw(p):
        q = ab(p)
        d = sph(p, (0, 1.150, -1.045), .100, (.86, .62, 1.30))
        d = su(d, sph(p, (0, 1.135, -1.130), .062, (1.05, .85, .9)), .03)
        d = su(d, cap(q, (.085, 1.190, -.920), (.060, 1.150, -1.06), .048, .046), .03)
        d = ss(d, sph(p, (0, 1.190, -1.035), .1, (.70, .44, 1.38)), .010)
        return np.maximum(d, p[:, 1] - 1.172 - .25 * np.maximum(p[:, 2] + 1.0, 0))
    k.add(mesh_sdf(jaw, (-.18, 1.02, -1.24), (.18, 1.27, -.84), .0095, T(1900), 'tg_jaw'), 'Jaw')
    k.add(tube(spline([(0, 1.150, -.95), (0, 1.166, -1.03), (0, 1.170, -1.10), (0, 1.160, -1.150)], 7), np.array([.030, .040, .044, .044, .040, .030, .006]), 8, up=(0, 1, 0), flat=.32, paint='plain', col='#e5848c'), 'Jaw')
    for s in (-1, 1):
        k.add(tube(spline([(s * .050, 1.208, -1.155), (s * .053, 1.160, -1.172), (s * .050, 1.118, -1.160)], 6), np.array([.0165, .0160, .0138, .0102, .0058, .0006]), 7, paint='plain', col='#fff8e6', share='tooth'), 'Head')
        k.add(tube(spline([(s * .036, 1.150, -1.145), (s * .040, 1.190, -1.160), (s * .037, 1.222, -1.152)], 5), np.array([.0135, .0125, .0095, .0055, .0006]), 6, paint='plain', col='#fff8e6', share='tooth'), 'Jaw')
        for i in range(0 if light else 3):
            k.add(tube(np.array([[s * (.008 + .0125 * i), 1.206, -1.182 + .003 * i], [s * (.008 + .0125 * i), 1.186, -1.184 + .003 * i]]), np.array([.0062, .0016]), 5, paint='plain', col='#fff8e6', share='tooth'), 'Head')
            k.add(tube(np.array([[s * .066, 1.196, -1.100 + .038 * i], [s * .066, 1.166, -1.100 + .038 * i]]), np.array([.0100, .0012]), 5, paint='plain', col='#fff8e6', share='tooth'), 'Head')
        S = 'Left' if s < 0 else 'Right'
        e = np.array([s * .100, 1.374, -1.040])
        k.add(sphere(e, .0520, 20, 14, 'tg_eye', c0=tuple(e), r0=.0520, sx=s, size=(360, 200)), 'Head' if light else S + 'Eye')
        if light:
            continue
        lid = clip(sphere((0, 0, 0), .0558, 18, 12, 'plain', col='#e9eefb'), lambda v: v @ nz(np.array([0, 1., .30])) - .004)
        lid.v = lid.v @ rot([1, 0, 0], 24).T + e
        k.add(lid, S + 'Lid')
        for i in range(5):                                                       # long white brows of an old lord
            a = i / 4
            k.add(lock((s * (.062 + .075 * a), 1.440 + .012 * np.sin(a * 3), -1.085 + .030 * a), (s * (.35 + .9 * a), .55 - .15 * a, -.55), .060 + .055 * a, .0165, (s * .15, -.35 - .25 * a, .35), share='lockw'), S + 'Brow')
        for i in range(4):
            p0 = np.array([s * (.072 + .006 * i), 1.262 - .016 * i, -1.172 + .010 * i])
            d = np.array([s * 1., .12 - .20 * i, .10 + .06 * i])
            w = tube(spline([p0, p0 + nz(d) * .14, p0 + nz(d) * .27 + [0, -.05, .05]], 6), np.linspace(.0030, .0009, 6), 3, paint='plain', col='#ffffff', share='whisk')
            w.outline[:] = .25
            k.add(w, 'Head')
    rng = np.random.RandomState(5)
    # the ruff: three rows of tufts that stream back from the cheeks, every third one inked
    for row, (cz, cy, rx, ry, L, w, n, back) in enumerate(((-.875, 1.270, .225, .215, .175, .044, 20, .85), (-.800, 1.235, .245, .240, .215, .050, 20, 1.05), (-.690, 1.180, .250, .255, .235, .054, 18, 1.25))):
        for i in range(n):
            a = 2 * np.pi * (i + .5 * (row % 2)) / n
            ca, sa = np.cos(a), np.sin(a)
            if row == 0 and ca > .45:
                continue                                                        # the brow stays free
            p0 = np.array([sa * rx, cy + ca * ry, cz])
            d = np.array([sa, ca * .9, back * (.75 + .4 * rng.rand())])
            l = L * (1.0 + .35 * max(-ca, 0) + .15 * (rng.rand() - .5))
            k.add(lock(p0 - nz(d) * .05, d, l, w * (.9 + .25 * rng.rand()), (0, -.30, .10), up=(sa, ca, 0), share='lockd' if (i + row) % 3 == 1 else 'lockw', dark=.34 if (i + row) % 3 == 1 else 0.), 'Head' if row == 0 else 'Neck')
    for i in range(5):                                                           # beard
        a = (i - 2) / 2
        k.add(lock((a * .050, 1.108, -1.105 + .03 * abs(a)), (a * .35, -1, -.10), .150 - .035 * abs(a), .030, (0, 0, .35), share='lockw', up=(0, 0, 1)), 'Jaw')
    for s, S in ((-1, 'Left'), (1, 'Right')):
        for i in range(4):                                                       # tufts behind the elbows and the hocks
            k.add(lock((s * .235, .70 - .055 * i, -.235 + .010 * i), (s * .25, -.25, 1.), .185 - .020 * i, .036, (0, -.45, 0), up=(1, 0, 0), share='lockw'), S + 'FrontLow' if i > 1 else S + 'FrontUp')
            k.add(lock((s * .205, .42 - .045 * i, .855 - .028 * i), (s * .2, -.2, 1.), .110 - .010 * i, .027, (0, -.25, 0), up=(1, 0, 0), share='lockw'), S + 'BackHock')
        for x0, z0, b, y0 in ((.222, -.632, 'FrontFoot', .050), (.200, .443, 'BackFoot', .046)):
            for a in (-.066, -.022, .022, .066):
                z1 = z0 + 14 * a * a
                k.add(tube(spline([(s * (x0 + a), y0 + .012, z1 + .012), (s * (x0 + a), y0 + .006, z1 - .026), (s * (x0 + a), y0 - .030, z1 - .046)], 5), np.array([.0135, .0130, .0100, .0058, .0006]), 6, paint='plain', col='#39415c', share='claw'), S + b)
    for i in range(11):                                                          # belly fringe
        z = -.42 + .088 * i
        for s in (-1, 1):
            k.add(lock((s * .100, .700 + .05 * abs(z - .2) + .010 * (i % 2), z), (s * .10, -.42, 1.), .17, .036, (0, -.20, 0), up=(1, 0, 0), share='lockw', n=4, seg=5), 'Chest' if z < -.05 else 'Spine' if z < .35 else 'Hips')
    # tail
    P = spline([(0, 1.05, .82), (0, 1.00, 1.00), (0, .84, 1.18), (0, .66, 1.36), (0, .56, 1.60), (0, .60, 1.86), (0, .76, 2.06)], 27)
    t = np.linspace(0, 1, 27)
    m = tube(P, np.interp(t, [0, .08, .5, .9, 1], [.080, .070, .058, .060, .030]), 7 if light else 10, up=(0, 1, 0), paint='tg_tail')
    W = np.zeros((len(m.v), len(k.rig.names)))
    zs = [h['Tail%d' % i] for i in range(1, 6)]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    from scipy.spatial import cKDTree
    _, j = cKDTree(P).query(m.v)
    at = [L[cKDTree(P).query(z)[1]] for z in zs]
    s_ = L[j]
    for i in range(5):
        a0, a1 = at[i], at[i + 1] if i < 4 else L[-1] + .2
        up_ = smooth(a0 - .07, a0 + .07, s_) if i else np.ones(len(s_))
        W[:, k.rig.id('Tail%d' % (i + 1))] = up_ * (1 - smooth(a1 - .07, a1 + .07, s_)) if i < 4 else up_
    m.W = W / np.maximum(W.sum(1, keepdims=True), 1e-9)
    k.add(m)
    for i in range(11):
        a = i * 2.4
        d = np.array([np.cos(a) * .55, .55 + .2 * np.sin(a), .75])
        k.add(lock(np.array([0, .745, 2.045]) + np.array([np.cos(a), np.sin(a), 0]) * .018, d, .20 + .07 * (i % 3), .040, (0, .35, -.1), share='lockt', root=INK, tip='#5f74ad', up=(1, 0, 0)), 'Tail5')
    if light:
        return k.finish(out, 1024, 420, outline=1., ao=.5)
    # the red scarf of a friend, tied round his neck long ago
    a = np.linspace(0, 2 * np.pi, 30, endpoint=False)
    N_ = nz(np.array([0, .55, -.85]))
    U = nz(np.cross(N_, [1, 0, 0]))
    ring = np.array([0, 1.120, -.600]) + .268 * np.cos(a)[:, None] * np.array([1., 0, 0]) + .262 * np.sin(a)[:, None] * U
    k.add(fur_ring(ring, np.full(36, .040), 8, 36, bump=.14, seed=4, paint='tg_scarf'), 'Scarf')
    k.add(sphere((.03, .860, -.765), .050, 10, 8, 'tg_scarf', scale=(1.1, .9, .8)), 'Scarf')
    for x0, L_, y_ in ((-.02, .30, 0), (.075, .22, 1)):
        q = np.array([x0, .850, -.770])
        k.add(ribbon(spline([q, q + [x0 * .5, -.06, -.045], q + [x0 * .9, -L_ * .6, -.030], q + [x0 * 1.3, -L_, .010]], 7), (0, .1, -1), np.array([.05, .070, .078, .084, .088, .092, .094]), .008, 'tg_scarf', cross=3, bulge=.008, share='sc%d' % y_, end=True), 'Scarf')
    # ice
    def ice(bone, specs):
        for i, (p, d, L, w) in enumerate(specs):
            k.add(crystal(p, d, L, w, seed=i + 11 * len(bone), share=None), bone)
    ice('IceTop', [((0, 1.520, -.860), (0, 1, .42), .30, .042)] + [((s * .060, 1.505, -.865), (s * .42, 1, .46), .24, .036) for s in (-1, 1)] + [((s * .105, 1.475, -.835), (s * .95, 1, .55), .165, .028) for s in (-1, 1)])
    r = np.random.RandomState(8)
    for b, zs, L0 in (('IceA', (-.44, -.27, -.10), .46), ('IceB', (.06, .22, .36), .36), ('IceC', (.50, .64, .78), .34)):
        sp = []
        for j_, z in enumerate(zs):                                              # clusters: a lord in the middle, his people leaning away from him
            x0 = .045 * (-1) ** j_
            top = lambda x, z_: 1.262 - 1.3 * x * x - .035 * abs(z_)
            sp.append(((x0, top(x0, z), z), (x0 * 3, 1, .42), L0 * (1.05 - .22 * abs(j_ - 1)) * (.9 + .2 * r.rand()), .052 + .012 * r.rand()))
            for q in range(4):
                an = q * 1.57 + r.rand()
                x1, z1 = x0 + np.cos(an) * .082, z + np.sin(an) * .060
                sp.append(((x1, top(x1, z1), z1), (np.cos(an) * .75 + x0, 1, .42 + np.sin(an) * .55), L0 * (.30 + .28 * r.rand()), .026 + .016 * r.rand()))
        ice(b, sp)
    for s, S in ((-1, 'Left'), (1, 'Right')):
        ice(S + 'Ice', [((s * (.285 + .01 * i), 1.10 - .045 * i, -.44 + .075 * i), (s * 1., .75 - .22 * (i % 2), .35), (.20, .27, .23, .15)[i], (.032, .040, .034, .026)[i]) for i in range(4)])
    k.finish(out, 2048, 820, outline=1., ao=.5)


@painter
def tg_scarf(c, end=False):
    f = fbm(c.s * 9, c.t * 22, 3, 5)
    r = lerp(np.tile(C('#a3182f'), (len(c.s), 1)), C('#e23b4a'), smooth(.25, .62, f)[:, None])
    r = r * (.90 + .14 * np.abs(np.sin(c.y * 900)) * np.abs(np.sin(c.x * 900)))[:, None]
    if end:
        for a, b in ((.66, .70), (.76, .84), (.90, .93)):
            r = over(r, '#f4dfc0', band(c.t, a, b, .006) * .9)
    return shade_ao(c, r, .5), 0.


# =================================================================== frost wolf
@painter
def wf_coat(c, head=False):
    x, y, z = c.p.T
    ax = np.abs(x)
    a = fbm3(c.p * ((90, 24, 24) if head else (60, 30, 11)), 1., 3, 3)
    b = fbm3(c.p * 9, 1., 3, 8)
    top = c.n[:, 1] * .55 + (y - (.99 if head else .70)) * (3.2 if head else 2.6) + .55 * (a - .5) + .35 * (b - .5)
    r = lerp(np.tile(C('#eef4ff'), (len(x), 1)), C('#8ea3cf'), smooth(-.50, -.05, top)[:, None])
    r = lerp(r, C('#4b5d92'), smooth(.0, .34, top)[:, None])
    r = lerp(r, C('#27325c'), smooth(.42, .95, top)[:, None])
    r = r * (.88 + .26 * smooth(.30, .70, a))[:, None]
    m = np.zeros(len(x))
    if not head:
        ice = smooth(.30, .05, y + .10 * (a - .5))                                  # the paws are frost
        r = lerp(r, C('#c4ecff'), (ice * .85)[:, None])
        r = over(r, '#ffffff', smooth(.62, .74, a) * smooth(.3, .8, c.n[:, 1]) * .7)
        return shade_ao(c, r, .55, (.66, .74, 1.)), m
    q = np.hypot(y - .965, z + .700)
    ck = smooth(.030, .062, ax) * smooth(.155, .10, np.hypot(y - .925, (z + .64) * .8) + .02 * (a - .5)) * smooth(.3, .0, c.n[:, 1])
    r = lerp(r, C('#f4f8ff'), (ck * .95)[:, None])                                       # white cheeks
    r = over(r, '#f4f8ff', smooth(.021, .015, np.hypot((ax - .046) * 1.0, (y - 1.058) * 1.1)) * (z < -.60) * .95)        # spots over the eyes
    mz = smooth(-.70, -.74, z)
    r = lerp(r, C('#f4f8ff'), (mz * smooth(.962, .940, y - .16 * (z + .74)) * .95)[:, None])
    r = over(r, '#1b2347', mz * smooth(.968, .985, y - .10 * (z + .74)) * .85)
    e = np.sqrt((ax - .058) ** 2 + ((y - 1.014) * 1.25) ** 2 + ((z + .690) * .8) ** 2)
    r = over(r, '#101633', smooth(.038, .031, e))                                       # kohl round the eyes, drawn back
    r = over(r, '#101633', smooth(.009, .004, np.abs(y - 1.016 - .55 * (z + .655))) * (z > -.675) * (z < -.60) * (ax > .05))
    nose = smooth(-.858, -.864, z) * (y > .935)
    r = over(r, '#141830', nose)
    r = over(r, '#5a6aa0', nose * smooth(.55, .8, c.n[:, 1]) * .6)
    ear = (y > 1.095) * (z > -.66)
    fr = smooth(.1, -.4, c.n[:, 2])
    r = lerp(r, lerp(np.tile(C('#5b6ca6'), (len(x), 1)), C('#eaf2ff'), smooth(.4, .7, a)[:, None]), (ear * fr * .85)[:, None])
    r = over(r, '#1b2347', ear * (1 - fr) * .8)
    i = smooth(.010, .0, sph(c.p, (0, .912, -.765), .1, (.34, .20, .92))) * smooth(.1, -.5, c.n[:, 1])
    r = lerp(r, C('#5a1830'), i[:, None])
    return shade_ao(c, r, .5, (.66, .74, 1.)), m


@painter
def wf_jaw(c):
    x, y, z = c.p.T
    r = np.tile(C('#eef4ff'), (len(x), 1))
    t = smooth(.4, .8, c.n[:, 1]) * smooth(.900, .906, y)
    r = lerp(r, C('#8a2444'), t[:, None])
    return shade_ao(c, r, .5, (.66, .74, 1.)), 0.


@painter
def wf_eye(c, c0=(0, 0, 0), r0=.02):
    q = (c.p - np.array(c0)) / r0
    d = np.hypot(q[:, 1], np.minimum(np.abs(q[:, 2]), 9))
    r = lerp(np.tile(C('#2fb9ff'), (len(d), 1)), C('#e9fdff'), smooth(.75, .15, d)[:, None])
    return r, .75


@painter
def wf_lock(c, root='#4b5d92', mid='#93a8d6', tip='#f2f8ff'):
    t = c.t + .25 * (vnoise(c.s * 24, c.t * 3, 3) - .5)
    r = lerp(np.tile(C(root), (len(t), 1)), C(mid), smooth(.05, .45, t)[:, None])
    r = lerp(r, C(tip), smooth(.50, .88, t)[:, None])
    return shade_ao(c, r, .5, (.66, .74, 1.)), 0.


def legs_(front, back):
    o = []
    for S, s in (('Left', -1), ('Right', 1)):
        m = lambda p: (s * p[0], p[1], p[2])
        o += [(S + 'FrontUp', 'Chest', m(front[0])), (S + 'FrontLow', S + 'FrontUp', m(front[1])), (S + 'FrontFoot', S + 'FrontLow', m(front[2])),
              (S + 'BackUp', 'Hips', m(back[0])), (S + 'BackLow', S + 'BackUp', m(back[1])), (S + 'BackHock', S + 'BackLow', m(back[2])), (S + 'BackFoot', S + 'BackHock', m(back[3]))]
    return o


def leg_segs(h, r):
    """which part of the skin follows which bone. r: radii for upper, lower, wrist, thigh, shank, hock, foot"""
    sg = {}
    for S in ('Left', 'Right'):
        for (a, b), q in zip((('FrontUp', 'FrontLow'), ('FrontLow', 'FrontFoot'), ('BackUp', 'BackLow'), ('BackLow', 'BackHock'), ('BackHock', 'BackFoot')), (r[0], r[1], r[3], r[4], r[5])):
            sg[S + a] = (h[S + a] - [0, .04 if a.endswith('Up') else 0, 0], h[S + b], q)
        for a, q in (('FrontFoot', r[2]), ('BackFoot', r[6])):
            f = h[S + a]
            sg[S + a] = (f - [0, f[1] * .3, .0], [f[0], f[1] * .25, f[2] - .55 * f[1] - .03], q)
    return sg


def wolf(out):
    """made of snow and the north wind; runs in packs"""
    B = [('Hips', None, (0, .705, .36)), ('Spine', 'Hips', (0, .730, .10)), ('Chest', 'Spine', (0, .720, -.16)), ('Neck', 'Chest', (0, .800, -.36)), ('Head', 'Neck', (0, .955, -.545)), ('Jaw', 'Head', (0, .925, -.655)),
         ('Tail1', 'Hips', (0, .745, .52)), ('Tail2', 'Tail1', (0, .690, .68)), ('Tail3', 'Tail2', (0, .600, .84)),
         ('LeftEar', 'Head', (-.060, 1.065, -.585)), ('RightEar', 'Head', (.060, 1.065, -.585))] + legs_(((.110, .665, -.255), (.122, .425, -.215), (.122, .110, -.265)), ((.098, .665, .375), (.118, .425, .300), (.112, .245, .495), (.112, .060, .445)))
    k = Critter('wolf', FakeBase(B))
    h = {n: k.rig.head[i] for i, n in enumerate(k.rig.names)}

    def body(p):
        q = ab(p)
        d = sph(p, (0, .700, -.175), .190, (.82, 1.08, 1.28))
        d = su(d, sph(p, (0, .722, .130), .132, (.86, .98, 1.7)), .10)
        d = su(d, sph(p, (0, .705, .370), .158, (.86, 1.02, 1.08)), .08)
        d = su(d, cap(p, (0, .755, -.30), (0, .940, -.565), .172, .122), .07)
        d = su(d, sph(p, (0, .640, -.330), .120, (.95, 1.25, .9)), .06)
        d = su(d, cap(q, (.105, .67, -.255), (.120, .430, -.215), .092, .052), .045)
        d = su(d, cap(q, (.120, .430, -.215), (.122, .070, -.268), .051, .040), .02)
        d = su(d, sph(q, (.122, .046, -.300), .060, (1.02, .74, 1.45)), .022)
        d = su(d, cap(q, (.095, .665, .375), (.118, .435, .305), .125, .066), .05)
        d = su(d, cap(q, (.118, .430, .305), (.112, .250, .490), .060, .036), .03)
        d = su(d, cap(q, (.112, .250, .490), (.112, .060, .440), .037, .036), .018)
        d = su(d, sph(q, (.112, .040, .402), .050, (1.02, .74, 1.45)), .022)
        return d + .012 * (fbm3(p * [1, 1, .5], 16, 2, 5) - .5)
    sg = {'Hips': (h['Hips'] + [0, 0, .06], h['Spine'] + [0, 0, .08], .85), 'Spine': (h['Spine'], h['Chest'] + [0, 0, .07], .80), 'Chest': (h['Chest'], h['Chest'] + [0, 0, -.12], .92), 'Neck': (h['Neck'] + [0, .02, 0], h['Head'], .72)}
    sg.update(leg_segs(h, (.38, .30, .36, .44, .32, .26, .34)))
    k.add(mesh_sdf(body, (-.26, -.02, -.72), (.26, 1.10, .58), .0125, 3000, 'wf_coat'), seg=sg, power=5.)

    def head(p):
        q = ab(p)
        d = sph(p, (0, .990, -.600), .106, (1.02, .92, 1.08))
        d = su(d, sph(q, (.060, .950, -.600), .060, (1., 1., 1.1)), .03)
        d = su(d, cap(p, (0, .972, -.680), (0, .945, -.845), .062, .036), .030)
        d = su(d, sph(p, (0, .962, -.868), .022, (1.05, .85, .9)), .010)
        d = su(d, cap(q, (.030, 1.040, -.690), (.072, 1.040, -.640), .018, .016), .018)
        ear = np.maximum(cap(q, (.060, 1.050, -.580), (.094, 1.178, -.556), .050, .005), -cap(q, (.068, 1.066, -.634), (.098, 1.180, -.588), .038, .004))
        d = su(d, ear, .014)
        d = ss(d, sph(p, (0, .912, -.765), .1, (.34, .20, .92)), .006)
        return np.maximum(d, .912 - p[:, 1] + np.where(p[:, 2] > -.68, -.9 * (p[:, 2] + .68), 0))
    hd = mesh_sdf(head, (-.16, .78, -.91), (.16, 1.25, -.47), .0072, 1900, 'wf_coat', head=True)
    hw = {'Head': (h['Head'], (0, .95, -.86), 1.)}
    for S, s in (('Left', -1), ('Right', 1)):
        hw[S + 'Ear'] = ((s * .074, 1.118, -.572), (s * .092, 1.170, -.560), .40)
    k.add(hd, seg=hw, power=6.)

    def jaw(p):
        d = su(cap(p, (0, .905, -.700), (0, .900, -.835), .044, .026), cap(ab(p), (.045, .925, -.655), (.022, .905, -.75), .024, .022), .02)
        return np.maximum(d, p[:, 1] - .908 - .25 * np.maximum(p[:, 2] + .70, 0))
    k.add(mesh_sdf(jaw, (-.10, .82, -.90), (.10, .98, -.60), .0072, 360, 'wf_jaw'), 'Jaw')
    k.add(tube(np.array([[0, .905, -.70], [0, .912, -.77], [0, .908, -.84], [0, .902, -.855]]), np.array([.018, .021, .016, .004]), 6, up=(0, 1, 0), flat=.35, paint='plain', col='#f08a9c'), 'Jaw')
    for s in (-1, 1):
        k.add(tube(np.array([[s * .022, .925, -.832], [s * .024, .900, -.840], [s * .022, .872, -.834]]), np.array([.0072, .0058, .0004]), 5, paint='plain', col='#f4fbff', share='tooth'), 'Head')
        k.add(tube(np.array([[s * .015, .900, -.828], [s * .017, .922, -.836], [s * .016, .940, -.832]]), np.array([.0062, .0046, .0004]), 5, paint='plain', col='#f4fbff', share='tooth'), 'Jaw')
        for i in range(3):
            k.add(tube(np.array([[s * .032, .922, -.800 + .034 * i], [s * .033, .902, -.800 + .034 * i]]), np.array([.0065, .0005]), 4, paint='plain', col='#f4fbff', share='tooth'), 'Head')
        e = np.array([s * .0585, 1.014, -.688])
        m = sphere((0, 0, 0), .0250, 12, 7, 'wf_eye', c0=tuple(e), r0=.0250, scale=(.56, .56, 1.12))
        m.v = m.v @ (rot([0, 1, 0], s * -34) @ rot([1, 0, 0], -26)).T + e
        k.add(m, 'Head')
        k.add(tube(spline([(s * .030, 1.018, -.738), (s * .052, 1.036, -.716), (s * .074, 1.050, -.676), (s * .086, 1.060, -.630)], 6), np.array([.004, .0125, .0160, .0150, .0110, .002]), 6, up=(0, 1, 0), flat=.8, paint='plain', col='#1b2347'), 'Head')
    rng = np.random.RandomState(5)
    for row, (cz, cy, rx, ry, L, w, n, back) in enumerate(((-.560, .965, .112, .116, .125, .034, 13, .9), (-.480, .895, .152, .156, .180, .043, 14, 1.15), (-.370, .815, .176, .196, .200, .048, 13, 1.5), (-.250, .760, .176, .200, .190, .048, 11, 2.0))):
        for i in range(n):
            a = 2 * np.pi * (i + .5 * (row % 2)) / n
            ca, sa = np.cos(a), np.sin(a)
            if row == 0 and ca > .3:
                continue
            p0 = np.array([sa * rx, cy + ca * ry, cz])
            d = np.array([sa, ca * .9, back * (.8 + .4 * rng.rand())])
            k.add(lock(p0 - nz(d) * .03, d, L * (1 + .3 * max(-ca, 0) + .2 * (rng.rand() - .5)), w, (0, -.25, .05), n=4, seg=5, up=(sa, ca, 0), paint='wf_lock', share='wl%d' % (ca < -.1), root='#4b5d92' if ca >= -.1 else '#b9c9ea', mid='#93a8d6' if ca >= -.1 else '#e6eefc'), 'Head' if row == 0 else 'Neck' if row < 3 else 'Chest')
    for i in range(9):                                                             # the shaggy breast
        a = (i % 3 - 1) * .8
        k.add(lock((a * .085, .800 - .085 * (i // 3), -.455 + .035 * (i // 3)), (a * .5, -.85, -.32), .165, .044, (0, -.1, .25), n=4, seg=5, up=(0, 0, 1), paint='wf_lock', share='wl1', root='#b9c9ea', mid='#e6eefc'), 'Neck' if i < 3 else 'Chest')
    for s, S in ((-1, 'Left'), (1, 'Right')):                                      # feathers of elbow and thigh
        for i in range(4):
            k.add(lock((s * .125, .545 - .050 * i, -.185 - .010 * i), (s * .15, -.35, 1.), .125 - .012 * i, .028, (0, -.4, 0), n=4, seg=5, up=(1, 0, 0), paint='wf_lock', share='wl1', root='#b9c9ea', mid='#e6eefc'), S + 'FrontUp')
            k.add(lock((s * .118, .610 - .055 * i, .440 - .012 * i), (s * .25, -.35, 1.), .125 - .010 * i, .030, (0, -.4, 0), n=4, seg=5, up=(1, 0, 0), paint='wf_lock', share='wl1', root='#93a8d6', mid='#cfdcf6'), S + 'BackUp')
    for i in range(8):                                                             # bristling back
        z = -.24 + .085 * i
        y = np.interp(z, [-.3, -.1, .15, .4], [.905, .895, .845, .860])
        k.add(lock((0, y - .02, z), ((-1) ** i * .18, .62, 1.), .125, .030, (0, -.15, 0), n=4, seg=5, up=(1, 0, 0), paint='wf_lock', share='wl2', root='#27325c', mid='#4b5d92', tip='#bcd0f4'), 'Chest' if z < -.02 else 'Spine' if z < .24 else 'Hips')
    P = spline([(0, .745, .50), (0, .715, .62), (0, .630, .76), (0, .545, .92)], 7)
    at = P[:, 2]
    k.add(tube(P, np.array([.040, .056, .070, .078, .072, .052, .012]), 7, up=(0, 1, 0), paint='wf_lock', share='wt'), seg={'Tail1': (h['Tail1'], h['Tail2'], 1.), 'Tail2': (h['Tail2'], h['Tail3'], 1.), 'Tail3': (h['Tail3'], (0, .53, .96), 1.)}, power=5.)
    for i in range(15):
        u = .18 + .78 * (i // 3) / 4
        a = i * 2.1 + .5
        p0 = np.array([np.interp(u, np.linspace(0, 1, 7), P[:, j]) for j in range(3)])
        k.add(lock(p0 + np.array([np.cos(a), np.sin(a), 0]) * .040, (np.cos(a) * .75, np.sin(a) * .75 - .35, 1.1), .170, .042, (0, -.1, 0), n=4, seg=5, up=(np.cos(a), np.sin(a), 0), paint='wf_lock', share='wl%d' % (np.sin(a) < -.2)), 'Tail1' if u < .35 else 'Tail2' if u < .7 else 'Tail3')
    for i, (b, p, d, L, w) in enumerate((('Chest', (.10, .860, -.20), (.75, 1, .35), .19, .026), ('Chest', (-.10, .860, -.20), (-.75, 1, .35), .19, .026), ('Chest', (.13, .815, -.11), (1.1, .9, .5), .13, .020), ('Chest', (-.13, .815, -.11), (-1.1, .9, .5), .13, .020),
                                         ('Chest', (0, .890, -.12), (.05, 1, .5), .20, .027), ('Spine', (.02, .850, .06), (.1, 1, .5), .15, .022), ('Hips', (-.01, .855, .30), (-.1, 1, .55), .16, .024), ('Hips', (.03, .845, .42), (.25, 1, .7), .11, .018), ('Head', (0, 1.075, -.645), (0, 1, .55), .085, .014))):
        k.add(crystal(p, d, L, w, seed=i + 40, bite=.03), b)
    for s, S in ((-1, 'Left'), (1, 'Right')):
        for x0, z0, b in ((.122, -.372, 'FrontFoot'), (.112, .332, 'BackFoot')):
            for a in (-.030, 0, .030):
                k.add(tube(np.array([[s * (x0 + a), .030, z0 + 12 * a * a + .010], [s * (x0 + a), .026, z0 + 12 * a * a - .014], [s * (x0 + a), .006, z0 + 12 * a * a - .032]]), np.array([.0088, .0072, .0005]), 5, paint='plain', col='#d9f4ff', share='claw'), S + b)
    k.finish(out, 1024, 900, ao=.3)


# =================================================================== the mimic with the white hair
@painter
def jg_skin(c, lit=False):
    """smooth and dark like the sky between stars, paler where the bones press through"""
    f = fbm3(c.p * [3, 3, 3], 2., 4, 4)
    r = lerp(np.tile(C('#12162c'), (len(f), 1)), C('#2d3763'), smooth(.30, .70, f + .28 * c.n[:, 1])[:, None])
    r = over(r, '#6a7cc0', smooth(.80, .95, ridge3(c.p, 9, 3, 2)) * .16)
    return shade_ao(c, r, .4, (.7, .7, 1.)), .33 * 0


@painter
def jg_face(c):
    x, y, z = c.p.T
    ax = np.abs(x)
    f = fbm3(c.p, 9., 3, 4)
    fr = smooth(.25, -.25, c.n[:, 2])
    r = lerp(np.tile(C('#0f1328'), (len(x), 1)), C('#2b3560'), smooth(.25, .85, f + .25 * c.n[:, 1])[:, None])
    r = over(r, '#3d4a82', smooth(.060, .0, np.abs(x)) * smooth(1.50, 1.60, y) * fr * .5)
    # eyes: two lying moons
    ex, ey = ax - .092, y - 1.545 + .30 * (ax - .092)
    e1 = np.hypot(ex / 1.55, ey) - .037
    e2 = np.hypot(ex / 1.50, ey - .021) - .035
    moon = np.minimum(smooth(.003, -.003, e1), smooth(-.003, .003, e2)) * fr
    r = over(r, '#5b6fc4', smooth(.030, .0, np.maximum(e1, -e2)) * fr * .55)
    r = over(r, '#d9f6ff', moon)
    # mouth: a smile that is too wide, the corners run up to the cheeks
    my = 1.398 + 2.6 * np.maximum(ax - .012, 0) ** 2 + .9 * np.maximum(ax - .085, 0)
    g = smooth(.0075, .0025, np.abs(y - my) - .004 * smooth(.16, .02, ax)) * (ax < .158) * fr
    r = over(r, '#bfe9ff', g)
    for s in range(7):                                                              # stitched with its own hair
        r = over(r, '#f4f6fc', smooth(.0035, .0015, np.abs(ax - .012 - .023 * s + .2 * (y - my))) * smooth(.022, .016, np.abs(y - my)) * fr * .9)
    mk = smooth(.008, .004, np.abs(np.hypot(x, y - 1.655) - .030)) * fr                  # a ring on the brow
    r = over(r, '#8fb8ff', mk)
    i = smooth(.35, .75, np.abs(c.n[:, 1])) * (np.abs(y - 1.402) < .018) * (z < -.80) * (1 - fr)
    r = over(r, '#9fe4ff', i)
    return shade_ao(c, r, .3, (.7, .7, 1.)), np.where((moon > .4) | (g > .5) | (mk > .5) | (i > .5), .75, 0.)


@painter
def jg_hair(c, root='#ffffff', tip='#8ba3e0', k=1.):
    t = c.t
    u = c.s * 44
    st = vnoise(u, t * 2.2, 3)
    r = lerp(np.tile(C(root), (len(t), 1)), C('#d5def5'), smooth(.15, .60, t + .25 * (st - .5))[:, None])
    r = lerp(r, C(tip), (smooth(.62, 1.02, t + .22 * (st - .5)) * k)[:, None])
    r = r * (.84 + .22 * smooth(.25, .65, st))[:, None]
    r = over(r, '#8494c8', smooth(.80, .92, vnoise(u * 1.7 + 9, t * 1.5, 6)) * .5)
    return shade_ao(c, r, .5, (.66, .72, 1.)), 0.


@painter
def jg_claw(c):
    r = lerp(np.tile(C('#171c36'), (len(c.t), 1)), C('#cfe8ff'), smooth(.55, .95, c.t)[:, None])
    return shade_ao(c, r, .4), .22


def jangsan(out):
    """white hair to the ground, a dark face, and the voice of whoever you miss"""
    side = []
    for i, (par, z) in enumerate((('Chest', -.42), ('Chest', -.05), ('Spine', .32), ('Hips', .70))):
        side += [(S + 'Hair%d' % (i + 1), par, (s * .17, 1.40 - .10 * i, z)) for S, s in (('Left', -1), ('Right', 1))]
    B = [('Hips', None, (0, 1.08, .62)), ('Spine', 'Hips', (0, 1.20, .22)), ('Chest', 'Spine', (0, 1.32, -.20)), ('Neck', 'Chest', (0, 1.46, -.50)), ('Head', 'Neck', (0, 1.52, -.76)), ('Jaw', 'Head', (0, 1.440, -.800)),
         ('LeftLock', 'Head', (-.13, 1.72, -.82)), ('RightLock', 'Head', (.13, 1.72, -.82)), ('Tail1', 'Hips', (0, 1.10, .86)), ('Tail2', 'Tail1', (0, .84, 1.06)), ('Tail3', 'Tail2', (0, .54, 1.20))] + side + \
        legs_(((.250, 1.28, -.32), (.345, .740, -.200), (.335, .150, -.430)), ((.175, 1.02, .640), (.235, .620, .480), (.225, .340, .780), (.225, .080, .700)))
    k = Critter('jangsan', FakeBase(B))
    h = {n: k.rig.head[i] for i, n in enumerate(k.rig.names)}

    def body(p):
        q = ab(p)
        d = sph(p, (0, 1.290, -.240), .300, (.86, .92, 1.10))
        d = su(d, sph(p, (0, 1.180, .220), .190, (.95, .95, 1.5)), .12)
        d = su(d, sph(p, (0, 1.060, .640), .205, (.95, 1., 1.05)), .10)
        d = su(d, cap(p, (0, 1.42, -.42), (0, 1.54, -.76), .140, .105), .08)
        d = su(d, cap(q, (.225, 1.30, -.320), (.345, .760, -.200), .125, .070), .07)
        d = su(d, cap(q, (.345, .760, -.200), (.335, .190, -.420), .068, .050), .03)
        d = su(d, sph(q, (.335, .085, -.480), .082, (1.05, .70, 1.30)), .04)
        d = su(d, cap(q, (.165, 1.02, .640), (.235, .630, .480), .155, .085), .07)
        d = su(d, cap(q, (.235, .630, .480), (.225, .345, .775), .080, .048), .04)
        d = su(d, cap(q, (.225, .345, .775), (.225, .100, .690), .047, .045), .02)
        d = su(d, sph(q, (.225, .055, .620), .072, (1.02, .70, 1.45)), .03)
        return d + .010 * (fbm3(p, 7, 2, 5) - .5)
    sg = {'Hips': (h['Hips'] + [0, 0, .08], h['Spine'] + [0, 0, .1], 1.15), 'Spine': (h['Spine'], h['Chest'] + [0, 0, .1], 1.1), 'Chest': (h['Chest'], h['Chest'] + [0, 0, -.16], 1.3), 'Neck': (h['Neck'], h['Head'], .9)}
    sg.update(leg_segs(h, (.60, .46, .5, .62, .48, .38, .5)))
    k.add(mesh_sdf(body, (-.52, -.02, -.95), (.52, 1.72, .95), .0195, 3200, 'jg_skin'), seg=sg, power=5.)

    def head(p):
        q = ab(p)
        d = sph(p, (0, 1.560, -.845), .200, (.94, 1.14, .82))
        d = su(d, sph(p, (0, 1.440, -.890), .135, (1.10, .88, .80)), .07)
        d = su(d, cap(p, (0, 1.545, -1.000), (0, 1.480, -1.018), .022, .024), .03)
        d = ss(d, sph(q, (.090, 1.560, -1.045), .050, (1.3, .8, 1.)), .035)
        d = np.maximum(d, -box(p, (0, 1.400, -.96), (.150, .005, .15)))
        return np.maximum(d, 1.400 - p[:, 1] - .6 * np.maximum(p[:, 2] + .84, 0))
    k.add(mesh_sdf(head, (-.26, 1.28, -1.10), (.26, 1.84, -.62), .0110, 2200, 'jg_face'), 'Head')

    def jaw(p):
        d = su(sph(p, (0, 1.560, -.845), .200, (.94, 1.14, .82)), sph(p, (0, 1.440, -.890), .135, (1.10, .88, .80)), .07)
        return np.maximum(d, p[:, 1] - 1.398 + .6 * np.maximum(p[:, 2] + .84, 0))
    k.add(mesh_sdf(jaw, (-.20, 1.24, -1.06), (.20, 1.46, -.70), .0110, 500, 'jg_face'), 'Jaw')
    for s in (-1, 1):
        for i in range(6):
            x0 = s * (.012 + .023 * i)
            zz = -1.000 + 2.2 * x0 * x0
            k.add(tube(np.array([[x0, 1.404, zz + .004], [x0, 1.376 + .004 * (i % 2), zz]]), np.array([.0085, .0006]), 4, paint='plain', col='#eaf6ff', share='tooth'), 'Head')
            k.add(tube(np.array([[x0 + .010 * s, 1.394, zz + .006], [x0 + .010 * s, 1.420, zz + .004]]), np.array([.0075, .0006]), 4, paint='plain', col='#eaf6ff', share='tooth'), 'Jaw')
    rng = np.random.RandomState(9)
    for s, S in ((-1, 'Left'), (1, 'Right')):
        for (x0, y0, z0), b, L, n in (((.335, .070, -.520), 'FrontFoot', .25, 4), ((.225, .045, .560), 'BackFoot', .15, 3)):        # fingers
            for i in range(n):
                a = (i - (n - 1) / 2) * (.34 if n == 4 else .30) + .10 * 0
                d = np.array([s * np.sin(a), 0, -np.cos(a)])
                p0 = np.array([s * x0, y0, z0]) + d * .02
                k.add(tube(spline([p0, p0 + d * L * .40 + [0, .050, 0], p0 + d * L * .78 + [0, .030, 0], p0 + d * L + [0, -y0 + .006, 0]], 6), np.array([.026, .024, .020, .015, .009, .0006]), 6, paint='jg_claw', share='claw%d' % n), S + b)
        # the curtain of hair: two layers from the crest of the back to the ground, wide enough for shoulders and haunches to move under it
        for lay in range(2):
            for i in range(17):
                z = -.60 + .090 * i + .045 * lay + .030 * (rng.rand() - .5)
                y = np.interp(z, [-.6, -.3, .1, .5, .9], [1.63, 1.62, 1.42, 1.31, 1.18])
                x = .012 + .030 * lay
                L = (np.interp(z, [-.6, -.1, .4, .9], [1.22, 1.24, 1.06, .98]) - .22 * lay) * (.84 + .28 * rng.rand())
                wide = np.interp(z, [-.62, -.40, -.1, .25, .6, .9], [.33, .50, .50, .40, .44, .34]) - .035 * lay + .05 * (rng.rand() - .5)
                wv = .030 * (rng.rand() - .5)
                P = spline([(s * x, y - .01, z - .02), (s * (x + wide * .55), y + .012 - .05 * lay, z + .01), (s * wide * .97, y - L * .28, z + .05 + wv), (s * (wide + .045), y - L * .66, z + .10 - wv), (s * (wide + .01 + .07 * rng.rand()), y - L, z + .16 + .12 * (rng.rand() - .3))], 8)
                m = tube(P, (.074 + .034 * rng.rand()) * np.array([.55, .95, 1.1, 1.08, 1.02, .88, .58, .02]), 5, up=(s * .8, .6, 0), flat=.34, paint='jg_hair', share='hr%d' % (i % 3))
                W = np.zeros((len(m.v), len(k.rig.names)))
                at = [h[S + 'Hair%d' % q][2] for q in (1, 2, 3, 4)]
                par = ['Chest', 'Chest', 'Spine', 'Hips']
                w = np.clip(1 - np.abs(np.array(at) - z) / .37, 0, 1)
                w /= w.sum()
                low = smooth(y - .05, y - .42, m.v[:, 1])
                for q in range(4):
                    W[:, k.rig.id(S + 'Hair%d' % (q + 1))] += w[q] * low
                    W[:, k.rig.id(par[q])] += w[q] * (1 - low)
                m.W = W
                k.add(m)
        for i in range(6):                                                          # the mane that falls over the parting
            z = -.66 + .24 * i
            y = np.interp(z, [-.6, -.3, .1, .5, .9], [1.66, 1.65, 1.45, 1.34, 1.20])
            k.add(lock((s * .01, y - .03, z), (s * (.34 + .2 * (i % 2)), .22, 1.), .50, .070, (s * .25, -.55, 0), n=6, seg=5, flat=.38, up=(0, 1, 0), paint='jg_hair', share='hr%d' % (i % 3)), 'Neck' if i == 0 else 'Chest' if z < .1 else 'Spine' if z < .45 else 'Hips')
        for i in range(12):                                                         # from the crown past the face
            a = i / 11
            z0 = -.985 + .36 * a
            y0 = 1.560 + .236 * np.sqrt(max(1 - ((z0 + .845) / .172) ** 2, .10))
            out_ = .172 + .050 * a + .012 * rng.rand()
            P = spline([(s * .008, y0, z0), (s * out_ * .62, y0 - .030 - .035 * (1 - a), z0 + .004), (s * out_, 1.560, -.975 + .030 * i), (s * (out_ + .030), 1.280, -.965 + .034 * i), (s * (out_ + .010 + .03 * rng.rand()), 1.00 + .16 * rng.rand(), -.930 + .038 * i)], 8)
            m = tube(P, (.044 + .016 * rng.rand()) * np.array([.55, .95, 1.1, 1.05, .98, .84, .55, .02]), 5, up=(s * .6, .5, -.6), flat=.36, paint='jg_hair', share='hr%d' % (i % 3))
            m.W = np.zeros((len(m.v), len(k.rig.names)))
            low = smooth(1.66, 1.38, m.v[:, 1])
            m.W[:, k.rig.id(S + 'Lock')], m.W[:, k.rig.id('Head')] = low, 1 - low
            k.add(m)
        for i in range(7):                                                          # sleeves of hair on the forelegs
            a = i / 6
            p0 = lerp(np.array([s * .31, 1.10, -.27]), np.array([s * .345, .52, -.29]), a)
            k.add(lock(p0, (s * (.55 + .2 * (i % 2)), -.9, .40 - .5 * (i % 3)), .36 - .08 * a, .058, (0, -.5, 0), n=5, seg=5, flat=.34, up=(s, .2, 0), paint='jg_hair', share='hr%d' % (i % 3)), S + 'FrontUp' if a < .55 else S + 'FrontLow')
    for i in range(9):                                                              # tail
        a = i * 2.4
        k.add(lock((.03 * np.cos(a), 1.12, .80), (.35 * np.cos(a), -.25 + .2 * np.sin(a), 1.), .78 + .1 * np.sin(a * 2), .060, (0, -.85, -.25), n=7, seg=5, flat=.4, up=(np.cos(a), np.sin(a), 0), paint='jg_hair', share='hr%d' % (i % 3)), seg={'Tail1': (h['Tail1'], h['Tail2'], 1.), 'Tail2': (h['Tail2'], h['Tail3'], 1.), 'Tail3': (h['Tail3'], (0, .2, 1.25), 1.)}, power=5.)
    # what it took from those who followed it
    for i, (b, p, col, deep) in enumerate((('LeftHair1', (-.560, 1.12, -.36), '#e8455a', '#8f2340'), ('RightHair1', (.575, .98, -.34), '#f3b53c', '#a8702c'), ('RightHair2', (.555, .84, .06), '#58c6a0', '#1f6a5c'), ('LeftHair3', (-.485, .84, .40), '#f3b53c', '#a8702c'), ('LeftLock', (-.246, 1.22, -.96), '#58c6a0', '#1f6a5c'), ('RightHair4', (.485, .80, .72), '#e8455a', '#8f2340'))):
        p = np.array(p)
        k.add(sphere(p, .026, 9, 6, 'jade_gem' if col == '#58c6a0' else 'ember_gem'), b)
        k.add(tube(np.array([p - [0, .02, 0], p - [0, .045, 0], p - [0, .12, 0], p - [0, .17, 0]]), np.array([.010, .020, .024, .021]), 7, paint='tassel', col=col, deep=deep), b)
        k.add(tube(np.array([p + [0, .02, 0], p + [0, .10, 0]]), .005, 4, paint='plain', col=col), b)
    k.finish(out, 2048, 620, ao=.45)


# =================================================================== the frozen guardian post
@lru_cache(None)
def script(text, font='../../game/assets/fonts/GowunBatang-Bold.ttf', n=220):
    """a word written from top to bottom, as a mask: rows down, columns across"""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('L', (n, n * len(text)), 0)
    f = ImageFont.truetype(font, int(n * .92))
    for i, ch in enumerate(text):
        b = f.getbbox(ch)
        ImageDraw.Draw(im).text((n / 2 - (b[0] + b[2]) / 2, n * (i + .5) - (b[1] + b[3]) / 2), ch, 255, font=f)
    return gaussian_filter(np.asarray(im, float) / 255, 1.2)


def written(text, x, y, x0, y0, h):
    """how dark the word is at (x, y): middle x0, top y0, every sign h high"""
    im = script(text)
    n = im.shape[1]
    return map_coordinates(im, [(y0 - y) / h * n, (x - x0) / h * n + n / 2], order=1, mode='constant')


@painter
def js_wood(c, face=False):
    x, y, z = c.p.T
    ax = np.abs(x)
    al = np.arctan2(x, -z)
    g = vnoise(al * 13 + 30, y * 1.6 + .4 * np.sin(al * 5), 3) * .6 + vnoise(al * 38 + 90, y * 3.2, 5) * .4                # the grain runs upwards
    r = lerp(np.tile(C('#4b3f4a'), (len(x), 1)), C('#94806f'), smooth(.25, .72, g)[:, None])
    fr = smooth(.15, -.45, c.n[:, 2])
    if face:
        pa = smooth(.42, .30, vnoise(x * 17 + 4, y * 19, 8) - .25 * fr)                                                        # old red paint that flakes
        r = lerp(r, lerp(np.tile(C('#a8342f'), (len(x), 1)), C('#e0664a'), smooth(.2, .8, g + .25 * c.n[:, 1])[:, None]), (fr * (.35 + .6 * pa))[:, None])
        e = np.hypot((ax - .112) / 1.15, y - 1.770)
        r = over(r, '#1d1a2c', smooth(.118, .108, e) * smooth(.085, .092, e) * fr)
        br = np.abs(y - 1.905 - .35 * (ax - .10) + 2.2 * (ax - .13) ** 2) - .024 * smooth(.26, .05, ax)
        r = over(r, '#1d1a2c', smooth(.006, -.004, br) * (ax > .018) * (ax < .25) * fr)
        mo = np.hypot(x / 1.5, y - 1.478)
        r = over(r, '#f2e6cf', smooth(.135, .125, mo) * smooth(.112, .118, mo) * fr * .9)
        for sx, sy in ((.225, 1.625), (.225, 1.625)):
            r = over(r, '#f0c9a8', smooth(.046, .040, np.hypot(ax - sx, y - sy)) * fr * .55)
        ins = smooth(.004, -.004, box(c.p, (0, 1.478, -.30), (.150, .050, .12), .04))
        r = over(r, '#200c18', ins)
    else:
        pl = smooth(.148, .142, ax) * smooth(.49, .50, y) * smooth(1.135, 1.125, y) * fr                                         # the board with the name
        r = lerp(r, lerp(np.tile(C('#c9c2b6'), (len(x), 1)), C('#efe9dc'), smooth(.25, .6, g)[:, None]), (pl * .92)[:, None])
        r = over(r, '#7e2a2c', pl * np.maximum(smooth(.130, .134, ax), np.maximum(smooth(.515, .510, y), smooth(1.110, 1.115, y))))
        r = over(r, '#1b1626', pl * smooth(.35, .65, written('동장군', -x, y, 0, 1.095, .192)))
    fz = smooth(.58, .30, y + .14 * vnoise(al * 5 + 9, y * 6, 2)) if not face else 0
    r = lerp(r, C('#bfe4fb'), (np.maximum(fz, smooth(.55, .8, c.n[:, 1] + .3 * (g - .5))) * .85)[:, None])
    r = over(r, '#e9f8ff', smooth(.66, .78, vnoise(al * 22, y * 26, 12)) * .35)
    return shade_ao(c, r, .5, (.66, .74, 1.)), 0.


@painter
def js_eye(c, c0=(0, 0, 0), r0=.1):
    """rings cut with the gouge, and a cold light in the middle"""
    q = (c.p - np.array(c0)) / r0
    d = np.hypot(q[:, 0], q[:, 1])
    r = lerp(np.tile(C('#cfc6ba'), (len(d), 1)), C('#f5f0e4'), smooth(.9, .3, d)[:, None])
    r = over(r, '#2a2238', np.maximum(band(d, .60, .68, .03), smooth(.92, 1., d)))
    g = smooth(.40, .34, d) * (q[:, 2] < 0)
    r = lerp(r, lerp(np.tile(C('#1f8fd6'), (len(d), 1)), C('#dffcff'), smooth(.36, .05, d)[:, None]), g[:, None])
    return r, np.where(g > .5, .75, 0.)


@painter
def js_hat(c):
    x, y, z = c.p.T
    r = lerp(np.tile(C('#141628'), (len(x), 1)), C('#39406a'), smooth(.2, .9, c.n[:, 1] * .5 + .5 * fbm3(c.p, 12., 2, 3))[:, None])
    return shade_ao(c, r, .5, (.66, .74, 1.)), .25


@painter
def js_snow(c):
    a = fbm3(c.p, 16., 3, 4)
    r = lerp(np.tile(C('#a9bfe9'), (len(a), 1)), C('#ffffff'), smooth(-.5, .25, c.n[:, 1] + .5 * (a - .5))[:, None])
    return shade_ao(c, r, .55, (.64, .74, 1.)), 0.


def jangseung(out):
    """a guardian post that the frost has pulled out of the ground"""
    B = [('Base', None, (0, .02, 0)), ('Post', 'Base', (0, .62, 0)), ('Crown', 'Post', (0, 1.28, 0)), ('Jaw', 'Crown', (0, 1.50, -.10)), ('ShellA', 'Base', (0, .30, 0)), ('ShellB', 'Post', (0, .95, .0)), ('ShellC', 'Crown', (0, 1.9, .1)), ('Hat', 'Crown', (0, 2.06, .02))]
    for S, s in (('Left', -1), ('Right', 1)):
        B += [(S + 'Arm', 'Post', (s * .22, 1.20, 0)), (S + 'Hand', S + 'Arm', (s * .60, 1.02, -.04)), (S + 'Eye', 'Crown', (s * .112, 1.770, -.225))]
    k = Critter('jangseung', FakeBase(B))
    h = {n: k.rig.head[i] for i, n in enumerate(k.rig.names)}
    R = lambda y: np.interp(y, [0, .12, .5, 1.1, 1.30, 1.42, 1.70, 1.95, 2.10], [.285, .245, .225, .232, .245, .285, .300, .280, .255])
    al = lambda p: np.arctan2(p[:, 0], -p[:, 2])

    def trunk(p):
        d = (np.hypot(p[:, 0], p[:, 2]) - R(p[:, 1]) + .008 * np.abs(np.sin(al(p) * 8 + .5 * np.sin(p[:, 1] * 5))) - .012 * fbm3(p * [1, .25, 1], 9, 2, 2)) * .85
        d = ss(d, box(p, (0, .81, -.300), (.146, .322, .09), .01), .006)
        return np.maximum(np.maximum(d, -p[:, 1] + .03 * np.cos(al(p) * 5)), p[:, 1] - 1.33)
    k.add(mesh_sdf(trunk, (-.36, -.06, -.36), (.36, 1.36, .36), .0190, 1500, 'js_wood'), seg={'Base': ((0, .0, 0), (0, .45, 0), 1.), 'Post': ((0, .78, 0), (0, 1.35, 0), 1.)}, power=6.)
    k.add(mesh_sdf(lambda p: box(p, (0, .81, -.232), (.140, .316, .012), .006), (-.17, .46, -.28), (.17, 1.16, -.19), .0135, 120, 'js_wood'), seg={'Base': ((0, .0, 0), (0, .45, 0), 1.), 'Post': ((0, .78, 0), (0, 1.35, 0), 1.)}, power=6.)

    def crown(p):
        q = ab(p)
        d = (np.hypot(p[:, 0], p[:, 2]) - R(p[:, 1]) - .010 * fbm3(p * [1, .3, 1], 9, 2, 2)) * .85
        d = np.maximum(np.maximum(d, 1.30 - p[:, 1]), p[:, 1] - 2.07)
        d = su(d, cap(q, (.035, 1.890, -.285), (.215, 1.925, -.205), .040, .030), .03)
        d = su(d, sph(q, (.112, 1.770, -.215), .112, (1.1, 1., .8)), .02)
        d = su(d, cap(p, (0, 1.840, -.290), (0, 1.650, -.375), .034, .060), .03)
        d = su(d, sph(q, (.052, 1.640, -.335), .042), .02)
        d = su(d, sph(q, (.205, 1.625, -.190), .080), .05)
        d = su(d, box(p, (0, 1.478, -.262), (.190, .088, .040), .040), .03)
        d = ss(d, box(p, (0, 1.478, -.30), (.150, .050, .12), .04), .01)
        d = su(d, sph(q, (.300, 1.690, .02), .075, (.45, 1.5, 1.)), .02)
        return d
    k.add(mesh_sdf(crown, (-.38, 1.26, -.48), (.38, 2.12, .36), .0175, 3000, 'js_wood', face=True), 'Crown')
    for s, S in ((-1, 'Left'), (1, 'Right')):
        e = np.array([s * .112, 1.770, -.240])
        k.add(sphere(e, .083, 16, 10, 'js_eye', c0=tuple(e), r0=.083, size=(260, 150)), S + 'Eye')
        P = spline([(s * .16, 1.21, 0), (s * .36, 1.23, .01), (s * .52, 1.12, -.02), (s * .62, 1.00, -.05)], 9)
        k.add(tube(P, np.array([.062, .056, .050, .046, .044, .043, .044, .046, .040]), 8, up=(0, 0, 1), paint='js_wood'), seg={S + 'Arm': ((s * .16, 1.21, 0), (s * .56, 1.09, -.03), 1.), S + 'Hand': ((s * .62, 1.0, -.05), (s * .66, .9, -.08), 1.)}, power=6.)
        k.add(tube(spline([(s * .34, 1.235, .01), (s * .40, 1.33, .03), (s * .47, 1.40, .03)], 5), np.array([.026, .022, .017, .012, .003]), 6, paint='js_wood'), S + 'Arm')
        for i, (d, L, w) in enumerate((((s * .55, -1, -.35), .36, .050), ((s * .05, -1, -.62), .33, .046), ((s * .30, -1, .25), .30, .042), ((s * 1.05, -.55, -.10), .27, .038))):
            k.add(crystal((s * .625, .985, -.055), d, L, w, seed=i + 7, bite=.05), S + 'Hand')
        for i in range(3):
            k.add(crystal((s * (.30 + .11 * i), 1.19 - .035 * i, .0), (s * .05, -1, 0), .15 - .03 * i, .020, seed=i, bite=.02), S + 'Arm')
    # lower jaw with its teeth, a beard of icicles under it
    k.add(mesh_sdf(lambda p: su(box(p, (0, 1.425, -.262), (.165, .030, .062), .028), box(p, (0, 1.385, -.230), (.120, .040, .060), .035), .02), (-.24, 1.30, -.38), (.24, 1.50, -.12), .0120, 420, 'js_wood', face=True), 'Jaw')
    for i in range(6):
        x = (i - 2.5) * .047
        k.add(extrude_poly(np.array([[-.019, -.026], [.019, -.026], [.017, .026], [-.017, .026]]), .024, .12, 'plain', col='#f1e6cc').xform(t=(x, 1.508 - .25 * abs(x) * .2, -.290 + .6 * x * x)), 'Crown')
        k.add(extrude_poly(np.array([[-.017, -.022], [.017, -.022], [.019, .022], [-.019, .022]]), .024, .12, 'plain', col='#f1e6cc').xform(t=(x, 1.455, -.285 + .6 * x * x)), 'Jaw')
    for i in range(9):
        a = (i - 4) / 4
        k.add(crystal((a * .165, 1.385 + .02 * abs(a), -.275 + .070 * a * a), (a * .12, -1, -.10), .34 - .20 * abs(a) + .05 * (i % 2), .030 - .006 * abs(a), seed=i + 20, bite=.03), 'Jaw')
    k.add(crystal((0, 1.635, -.385), (0, -1, -.05), .13, .018, seed=3, bite=.02), 'Crown')
    # hat of an officer, snow on it
    k.add(lathe([(.300, 2.02), (.312, 2.045), (.290, 2.06), (.270, 2.065), (.262, 2.17), (.235, 2.20), (.0005, 2.205)], 20, 'js_hat'), 'Hat')
    k.add(mesh_sdf(lambda p: np.maximum(sph(p, (0, 2.24, .085), .19, (1., .92, .78)), 2.15 - p[:, 1]), (-.24, 2.12, -.12), (.24, 2.46, .28), .016, 420, 'js_hat'), 'Hat')
    k.add(mesh_sdf(lambda p: su(sph(p, (0, 2.400, .085), .165, (1.02, .42, .84)), sph(p, (.03, 2.215, -.140), .150, (1.15, .30, .70)), .03) + .020 * (fbm3(p, 14, 2, 2) - .5), (-.24, 2.12, -.30), (.24, 2.52, .28), .0165, 420, 'js_snow'), 'Hat')
    for s in (-1, 1):
        k.add(tube(spline([(s * .17, 2.25, .15), (s * .32, 2.29, .16), (s * .46, 2.25, .17)], 6), np.array([.016, .040, .050, .048, .036, .004]), 8, up=(0, 1, 0), flat=.25, paint='js_hat'), 'Hat')
        k.add(mesh_sdf(lambda p, s=s: sph(p, (s * .31, 1.755, .02), .07, (.9, .42, 1.)) + .01 * (fbm3(p, 20, 2, 2) - .5), (min(s * .2, s * .42), 1.68, -.1), (max(s * .2, s * .42), 1.84, .14), .016, 110, 'js_snow'), 'Crown')
    # the straw rope with its paper slips
    t = np.linspace(0, 2 * np.pi, 30)
    k.add(tube(np.stack([np.sin(t) * .262, 1.285 + .012 * np.cos(3 * t), np.cos(t) * .262], 1), .026, 7, cap=False, paint='rope', turns=26, col='#e3c98a', dark='#8a6a3a'), 'Post')
    for a in (-52, 0, 48, 180):
        d = np.array([np.sin(a * DEG), 0, -np.cos(a * DEG)])
        q = d * .285 + [0, 1.275, 0]
        sd = np.cross(d, [0, 1, 0])
        k.add(ribbon(np.array([q, q - [0, .050, 0] + sd * .020, q - [0, .055, 0] - sd * .012, q - [0, .115, 0] + sd * .016, q - [0, .120, 0] - sd * .010, q - [0, .185, 0] + sd * .010]), d, .042, .004, 'plain', cross=2, col='#ffffff'), 'Post')
    # ice that holds it all
    rng = np.random.RandomState(3)
    for i in range(11):
        a = i * 2.4
        d = np.array([np.sin(a), 0, -np.cos(a)])
        k.add(crystal(d * (.215 + .03 * (i % 2)) + [0, .02 + .05 * (i % 3), 0], d * .55 + [0, 1, 0], .30 + .22 * rng.rand(), .060 + .025 * rng.rand(), seed=i + 31), 'ShellA')
    for i, (a, y) in enumerate(((118, .92), (150, 1.08), (-125, 1.00), (-160, .80), (178, .96), (95, .74), (-98, .78))):
        d = np.array([np.sin(a * DEG), 0, -np.cos(a * DEG)])
        k.add(crystal(d * .20 + [0, y, 0], d + [0, .85, 0], .26 + .12 * rng.rand(), .055 + .02 * rng.rand(), seed=i + 51), 'ShellB')
    for i, (a, y) in enumerate(((150, 1.72), (-150, 1.76), (180, 1.90), (100, 1.94), (-105, 1.92))):
        d = np.array([np.sin(a * DEG), 0, -np.cos(a * DEG)])
        k.add(crystal(d * .25 + [0, y, 0], d + [0, .9, 0], .24 + .10 * rng.rand(), .048, seed=i + 71), 'ShellC')
    k.finish(out, 1024, 620, ao=.4)


# =================================================================== the snowball with a temper
@painter
def sb_snow(c):
    x, y, z = c.p.T
    a = fbm3(c.p, 9., 4, 4)
    b = fbm3(c.p, 34., 2, 7)
    r = lerp(np.tile(C('#a3bbea'), (len(x), 1)), C('#ffffff'), smooth(-.85, .30, c.n[:, 1] + .7 * (a - .5))[:, None])
    r = over(r, '#d3e2fb', smooth(.56, .70, b) * .5)
    q = np.abs(x)
    fr = z < 0
    r = lerp(r, C('#ff9fb0'), (smooth(.070, .030, np.hypot((q - .205) / 1.2, y - .385)) * fr * .62)[:, None])                 # cold cheeks
    return shade_ao(c, r, .45, (.64, .74, 1.)), 0.


@painter
def sb_coal(c, c0=(0, 0, 0), r0=.05):
    q = (c.p - np.array(c0)) / r0
    r = lerp(np.tile(C('#0c0d1a'), (len(q), 1)), C('#3b4264'), smooth(.45, .8, fbm3(q, 2.2, 2, 3))[:, None])
    hi = np.maximum(smooth(.34, .28, np.hypot(q[:, 0] + .28, q[:, 1] - .34)), smooth(.17, .12, np.hypot(q[:, 0] - .30, q[:, 1] + .30))) * (q[:, 2] < 0)
    return over(r, '#ffffff', hi), np.where(hi > .5, .0, .22)


@painter
def sb_gourd(c):
    x, y, z = c.p.T
    a = fbm3(c.p, 7., 3, 2)
    r = lerp(np.tile(C('#c98a45'), (len(x), 1)), C('#f3cf8a'), smooth(.2, .8, a + .3 * c.n[:, 1])[:, None])
    r = over(r, '#7e4f26', smooth(.60, .68, vnoise(x * 60, y * 60 + z * 30, 3)) * .35)
    return shade_ao(c, r, .5), .22


def snowball(out):
    """somebody rolled it, gave it a face, and forgot it in the storm"""
    B = [('Base', None, (0, 0, 0)), ('Trunk', 'Base', (0, .42, 0)), ('Cap', 'Base', (0, .80, .03)), ('Mouth', 'Trunk', (0, .330, -.400))]
    for S, s in (('Left', -1), ('Right', 1)):
        B += [(S + 'Twig', 'Trunk', (s * .37, .50, 0)), (S + 'Eye', 'Trunk', (s * .130, .500, -.372)), (S + 'Brow', 'Trunk', (s * .135, .610, -.345)), (S + 'Foot', 'Base', (s * .17, .05, -.05))]
    k = Critter('snowball', FakeBase(B))

    def ball(p):
        d = sph(p, (0, .42, 0), .42, (1.02, .97, 1.))
        d = su(d, sph(p, (0, .30, .02), .40, (1.08, .74, 1.05)), .08)
        return d + .050 * (fbm3(p, 4.5, 3, 3) - .5) + .012 * (fbm3(p, 17, 2, 5) - .5)
    k.add(mesh_sdf(ball, (-.52, -.06, -.52), (.52, .90, .52), .0270, 1500, 'sb_snow'), 'Trunk')
    for s, S in ((-1, 'Left'), (1, 'Right')):
        e = np.array([s * .130, .500, -.382])
        k.add(sphere(e, .060, 12, 8, 'sb_coal', c0=tuple(e), r0=.060, scale=(.86, 1.12, .55)), S + 'Eye')
        k.add(tube(spline([(s * .070, .598, -.392), (s * .135, .622, -.372), (s * .200, .600, -.342)], 5), np.array([.013, .019, .021, .017, .008]), 6, paint='sb_coal', c0=(s * .5, .6, 0), r0=.1), S + 'Brow')
        P = spline([(s * .34, .500, 0), (s * .50, .580, -.02), (s * .62, .700, -.05)], 7)
        k.add(tube(P, np.array([.021, .020, .018, .017, .015, .013, .005]), 6, paint='js_wood'), S + 'Twig')
        for a, b in (((s * .545, .615, -.03), (s * .665, .625, -.09)), ((s * .580, .655, -.04), (s * .570, .765, -.02))):
            k.add(tube(np.array([a, lerp(np.array(a), np.array(b), .55), b]), np.array([.012, .010, .003]), 5, paint='js_wood'), S + 'Twig')
        k.add(mesh_sdf(lambda p, s=s: sph(p, (s * .17, .055, -.10), .105, (1., .62, 1.25)) + .016 * (fbm3(p, 15, 2, 5) - .5), (min(s * .04, s * .30), -.03, -.27), (max(s * .04, s * .30), .15, .07), .018, 130, 'sb_snow'), S + 'Foot')
    k.add(tube(spline([(0, .438, -.392), (0, .432, -.470), (.006, .418, -.545), (.014, .392, -.600)], 7), np.array([.036, .040, .037, .031, .023, .013, .002]), 9, up=(0, 1, 0), paint='plain', col='#e8352c'), 'Trunk')                # a red pepper for a nose
    k.add(tube(np.array([[0, .452, -.390], [0, .470, -.440], [.004, .490, -.470]]), np.array([.016, .010, .006]), 5, paint='plain', col='#4f9a3a'), 'Trunk')
    k.add(sphere((0, .330, -.398), .050, 12, 8, 'plain', col='#2a1226', scale=(1.25, .62, .42)), 'Mouth')
    Q = rot([1, 0, 0], 11) @ rot([0, 0, 1], 8)
    on = lambda m: m.xform(R=Q, t=(0, .715, .020))
    k.add(on(lathe([(.300, .0), (.318, .006), (.312, .075), (.280, .145), (.215, .205), (.120, .240), (.0005, .250)], 20, 'sb_gourd')), 'Cap')
    k.add(on(tube(np.array([[np.sin(t) * .310, .004, np.cos(t) * .310] for t in np.linspace(0, 2 * np.pi, 25)]), .017, 6, cap=False, paint='sb_gourd')), 'Cap')
    k.add(on(tube(spline([(.0, .240, .0), (.02, .300, .01), (.07, .335, .02)], 5), np.array([.026, .020, .017, .015, .010]), 6, paint='sb_gourd')), 'Cap')
    k.add(on(mesh_sdf(lambda p: sph(p, (-.05, .215, .03), .17, (1.1, .34, 1.)) + .02 * (fbm3(p, 14, 2, 3) - .5), (-.28, .12, -.20), (.18, .32, .26), .02, 130, 'js_snow')), 'Cap')
    k.finish(out, 512, 560, ao=.4)


# =================================================================== the ginseng child
@painter
def gs_root(c, face=False):
    x, y, z = c.p.T
    a = fbm3(c.p, 15., 3, 4)
    r = lerp(np.tile(C('#e0b873'), (len(x), 1)), C('#fff1cf'), smooth(.15, .75, a + .30 * c.n[:, 1] * .5)[:, None])
    ring = smooth(.80, .95, vnoise(y * 92 + 2 * a, np.arctan2(x, z) * 1.6 + 5, 3))
    r = over(r, '#b98544', ring * (.16 if face else .46))
    r = over(r, '#a06c34', smooth(.72, .82, vnoise(x * 46 + 3, y * 46 + z * 40, 6)) * (.10 if face else .30))
    if face:
        r = lerp(r, C('#ff8f7c'), (smooth(.040, .016, np.hypot((np.abs(x) - .116) / 1.15, y - .392)) * (z < 0) * .75)[:, None])
    else:
        r = lerp(r, C('#c98d4c'), (smooth(.10, .0, y) * .45)[:, None])
    return shade_ao(c, r, .5, (1., .84, .74)), 0. if not face else .33 * 0


@painter
def gs_leaf(c, a='#2f7d3a', b='#9ad65c'):
    u = np.abs(c.s - .5) * 2
    r = lerp(np.tile(C(b), (len(u), 1)), C(a), smooth(.1, 1., c.t * .55 + .4 * u)[:, None])
    r = over(r, '#e3f7a8', np.maximum(smooth(.10, .05, u), smooth(.06, .02, np.abs(((c.t * 6 - u * .9) % 1) - .5)) * .5) * .8)
    return shade_ao(c, r, .45), 0.


@painter
def gs_bib(c):
    x, y, z = c.p.T
    r = cloth(c, '#e23b3b', folds=.10)
    r = r[0] if isinstance(r, tuple) else r
    d = np.hypot(x, y - .232)
    k = smooth(.0035, .0015, np.abs(d - .036)) + np.maximum.reduce([smooth(.014, .011, np.hypot(x - .021 * np.cos(t), y - .232 - .021 * np.sin(t))) for t in np.arange(5) * 1.2566 + 1.5708])
    r = over(r, '#ffe08a', np.clip(k, 0, 1))
    r = over(r, '#e23b3b', smooth(.008, .005, d))
    return r, .0


def dongja(out):
    """a hundred years under the snow, and it still cannot sit still"""
    b = [('Hips', None, (0, .155, 0)), ('Chest', 'Hips', (0, .225, 0)), ('Head', 'Chest', (0, .330, 0)), ('Sprout', 'Head', (0, .600, .0)), ('Mouth', 'Head', (0, .366, -.146)), ('Scarf', 'Hips', (0, .165, .085)), ('Scarf2', 'Scarf', (.01, .105, .175))]
    for S, sg in (('Left', -1), ('Right', 1)):
        b += [(S + 'Arm', 'Chest', (sg * .090, .290, 0)), (S + 'Hand', S + 'Arm', (sg * .165, .225, -.02)), (S + 'Leg', 'Hips', (sg * .048, .140, 0)), (S + 'Eye', 'Head', (sg * .070, .452, -.112)), (S + 'Lid', 'Head', (sg * .070, .452, -.112)), (S + 'Brow', 'Head', (sg * .070, .525, -.128))]
    k = Critter('dongja', FakeBase(b))

    def body(p):
        d = su(sph(p, (0, .180, 0), .098, (1.02, .95, .95)), sph(p, (0, .275, .0), .076, (1.05, 1., .92)), .05)
        d = su(d, cap(p, (0, .26, 0), (0, .36, 0), .05), .02)
        return d + .0035 * np.sin(p[:, 1] * 180 + 2 * np.sin(p[:, 0] * 30)) + .008 * (fbm3(p, 20, 2, 3) - .5)
    k.add(mesh_sdf(body, (-.15, .06, -.15), (.15, .40, .15), .0088, 800, 'gs_root'), 'Hips')

    def head(p):
        q = ab(p)
        d = sph(p, (0, .455, .0), .150, (1.05, .96, .98))
        d = su(d, sph(p, (0, .392, -.018), .116, (1.14, .72, 1.)), .04)
        d = su(d, cap(p, (0, .56, .0), (0, .608, .0), .050, .026), .03)
        d = ss(d, sph(q, (.070, .452, -.158), .050, (1, 1.05, .9)), .008)
        d = su(d, sph(p, (0, .412, -.154), .016), .010)
        return d + .005 * (fbm3(p, 18, 2, 5) - .5)
    k.add(mesh_sdf(head, (-.20, .28, -.20), (.20, .64, .18), .0080, 1900, 'gs_root', face=True), 'Head')
    for S, sg in (('Left', -1), ('Right', 1)):
        e = np.array([sg * .070, .452, -.108])
        k.add(sphere(e, .0500, 16, 11, 'b2_bigeye', c0=tuple(e), r0=.0500, sx=1., size=(240, 140)), S + 'Eye')
        lid = clip(sphere((0, 0, 0), .0545, 14, 9, 'plain', col='#f3d79c'), lambda v: v @ nz(np.array([0, 1., .28])) - .003)
        lid.v = lid.v @ rot([1, 0, 0], 52).T + e
        k.add(lid, S + 'Lid')
        k.add(tube(spline([(sg * .040, .520, -.132), (sg * .070, .530, -.134), (sg * .100, .518, -.120)], 5), np.array([.004, .0075, .0085, .0070, .003]), 5, flat=.7, paint='plain', col='#8a5a2c'), S + 'Brow')
        # arms and legs are roots that run out into threads
        k.add(tube(spline([(sg * .070, .295, 0), (sg * .125, .265, -.005), (sg * .165, .215, -.02), (sg * .185, .170, -.045)], 8), np.array([.036, .037, .034, .032, .032, .030, .020, .006]), 8, paint='gs_root'), S + 'Arm')
        k.add(tube(spline([(sg * .165, .225, -.02), (sg * .205, .215, -.04), (sg * .225, .190, -.07)], 5), np.array([.014, .012, .009, .006, .001]), 5, paint='gs_root'), S + 'Arm')
        k.add(tube(spline([(sg * .045, .150, 0), (sg * .060, .095, -.004), (sg * .062, .040, -.008), (sg * .066, .020, -.060)], 9), np.array([.054, .054, .050, .045, .042, .041, .036, .024, .005]), 9, paint='gs_root'), S + 'Leg')
        k.add(tube(spline([(sg * .070, .055, .0), (sg * .100, .030, .030), (sg * .130, .012, .035)], 5), np.array([.014, .011, .008, .005, .001]), 5, paint='gs_root'), S + 'Leg')
    a = np.linspace(np.pi, 2 * np.pi, 9)
    shp = np.vstack([np.stack([np.cos(a) * .034, np.sin(a) * .026], 1), [[.022, .003], [0, .002], [-.022, .003]]])
    k.add(extrude_poly(shp, .024, .1, 'b2_mouth').xform(t=(0, .372, -.138)), 'Mouth')
    for q, L in (((.0, .165, .080), 1.), ((.03, .15, .075), .7), ((-.035, .155, .072), .6)):
        P = spline([q, (q[0] * 1.4 + .01, .120, .080 + .09 * L), (q[0] * 2.2 + .02, .070, .080 + .15 * L), (q[0] * 2.6 - .02, .050, .080 + .24 * L)], 8)
        m = tube(P, np.array([.022, .019, .016, .013, .010, .007, .004, .001]) * (.6 + .4 * L), 6, paint='gs_root')
        m.W = np.zeros((len(m.v), len(k.rig.names)))
        w = smooth(.15, .21, m.v[:, 2])
        m.W[:, k.rig.id('Scarf')], m.W[:, k.rig.id('Scarf2')] = 1 - w, w
        k.add(m)
    # the red bib every child wore
    u, v = np.meshgrid(np.linspace(-1, 1, 13), np.linspace(0, 1, 7))
    w = np.interp(v, [0, .35, .7, 1], [.50, 1.12, 1.30, .85])
    th = u * w
    yy = .308 - .150 * v - .018 * (1 - u * u) * (v > .9)
    rr = np.interp(yy, [.12, .18, .24, .30, .32], [.092, .108, .100, .088, .082]) + .006
    P = np.stack([np.sin(th) * rr * 1.03, yy, -np.cos(th) * rr * .97], 2)
    sh = loft(P, False, 'gs_bib', flip=True)
    k.add(orient_out(sh, np.array([[0, y_, 0] for y_ in np.linspace(.1, .35, 9)])), 'Chest')
    for sg in (-1, 1):
        k.add(tube(spline([(sg * .038, .306, -.076), (sg * .066, .338, -.030), (sg * .050, .345, .050), (0, .340, .070)], 8), .0055, 5, paint='plain', col='#b8243a'), 'Chest')
    # stem, five fingers of leaf on each of four stalks, and the red berries
    st = np.array([0, .600, 0])
    k.add(tube(spline([st, st + [.006, .050, .004], st + [-.004, .100, .0]], 5), np.array([.012, .010, .009, .008, .007]), 7, paint='plain', col='#7da64a'), 'Sprout')
    t0 = st + [-.004, .098, 0]
    for i in range(4):
        a = i * np.pi / 2 + .5
        d = nz(np.array([np.cos(a), .42, np.sin(a)]))
        t1 = t0 + d * .088
        k.add(tube(np.array([t0, lerp(t0, t1, .5) + [0, .008, 0], t1]), np.array([.0062, .005, .004]), 5, paint='plain', col='#6d9a3c'), 'Sprout')
        sd = nz(np.cross(d, [0, 1, 0]))
        for j in range(5):
            b_ = (j - 2) * 38 * DEG
            e = nz(d * np.cos(b_) + sd * np.sin(b_)) * np.array([1, .55, 1])
            L = (.105, .092, .066)[abs(j - 2)]
            P = np.array([t1, t1 + e * L * .35 + [0, .012, 0], t1 + e * L * .72 + [0, .004, 0], t1 + e * L - [0, .020, 0]])
            k.add(ribbon(P, (0, 1, 0), np.array([.006, .038, .034, .002]) * (L / .1), .003, 'gs_leaf', cross=2, bulge=.005, share='leaf'), 'Sprout')
    k.add(tube(np.array([t0, t0 + [0, .030, -.006], t0 + [.0, .058, -.010]]), np.array([.005, .0045, .004]), 5, paint='plain', col='#7da64a'), 'Sprout')
    q0 = t0 + [0, .078, -.012]
    for i in range(11):
        y_ = 1 - 2 * (i + .5) / 11
        a = i * 2.4
        k.add(sphere(q0 + np.array([np.cos(a) * np.sqrt(1 - y_ * y_), y_, np.sin(a) * np.sqrt(1 - y_ * y_)]) * .024, .0145, 8, 6, 'plain', col='#e8262e', mask=.22), 'Sprout')
    k.extra = dict(puppet=True)
    k.finish(out, 1024, 1500)


# ================================================================ the magpie who sits beside the tiger in every old picture
def sheen(c, r, f, k=1.):
    """black that turns blue and green in the light"""
    return over(over(r, '#2f5fc8', smooth(.42, .70, f) * .62 * k), '#2fa89a', smooth(.60, .84, f) * .55 * k)


@painter
def mp_body(c):
    x, y, z = c.p.T
    a = np.arctan2(np.abs(x), -z + .02)
    r = np.tile(C('#1b1b29'), (len(x), 1)) * (.86 + .3 * fbm3(c.p, 40, 3, 3))[:, None]
    r = sheen(c, r, fbm3(c.p, 14, 2, 5), .7)
    jag = .010 * np.abs(((a * 9 / np.pi) % 1) - .5) * 2
    top = .300 - .018 * np.cos(a) + jag                                     # the white shirt ends in points
    w = smooth(.0015, -.0015, y - top) * smooth(.0015, -.0015, z - (.055 + .55 * (.30 - y) * (y > .2) + jag)) * smooth(.150, .160, y + jag * .6)
    r = over(r, '#fbf8f4', w)
    r = over(r, '#cfd3e2', w * smooth(.50, .72, fbm3(c.p * [1, 2.4, 1], 30, 3, 7)) * .5)
    return shade_ao(c, r, .5), .1


@painter
def mp_head(c):
    r = np.tile(C('#1b1b29'), (len(c.s), 1)) * (.88 + .26 * fbm3(c.p, 46, 3, 3))[:, None]
    r = sheen(c, r, fbm3(c.p, 15, 2, 9) + .10 * smooth(.40, .48, c.p[:, 1]), .8)
    return shade_ao(c, r, .5), .1


@painter
def mp_wing(c, sg=1):
    """a folded wing: a white shoulder, scaled blacks, long blue quills. s along, t across are taken from the place itself"""
    y, z = c.p[:, 1], c.p[:, 2]
    u = (z + .075) / .235                                                     # 0 shoulder .. 1 tip
    v = (y - (.318 - .145 * u)) / .060                                        # + top edge, - lower edge
    r = np.tile(C('#1a1a27'), (len(u), 1))
    row = np.floor(u * 9)
    d = np.abs(((v * 2.6 + .5 * (row % 2)) % 1) - .5)
    scale = smooth(.42, .30, d) * smooth(.95, .55, (u * 9) % 1)
    r = over(r, '#35355a', scale * .55 * (u < .5))
    q = (v * 3.1 + .35 * u) % 1                                               # quills
    k = smooth(.40, .48, u)
    r = lerp(r, lerp(np.tile(C('#15204a'), (len(u), 1)), C('#3a78e0'), smooth(.15, .75, q)[:, None]), (k * .92)[:, None])
    r = over(r, '#35b8a4', k * smooth(.55, .9, q) * smooth(.45, .9, u) * .45)
    r = over(r, '#0b0d1c', k * smooth(.10, .03, q))
    w = smooth(.06, -.02, np.hypot((u - .20) / 1.05, (v - .55) * .30) - .17 + .03 * np.abs(((v * 5) % 1) - .5))
    r = over(r, '#fbf8f4', w)
    return shade_ao(c, r, .45), .15


@painter
def mp_quill(c, col='#3a78e0', deep='#151d44', white=0., green=.5):
    """one long feather"""
    u, v = c.t, (c.s - .5) * 2
    r = lerp(np.tile(C(deep), (len(u), 1)), C(col), (smooth(-.9, .6, v) * smooth(.02, .30, u))[:, None])
    r = over(r, '#36b6a0', green * smooth(.30, .80, u) * smooth(.9, .0, np.abs(v)))
    r = over(r, '#7a4fd0', green * .8 * smooth(.72, .95, u) * .7)
    if white:
        r = over(r, '#fbf8f4', smooth(.12, .22, u) * smooth(.88, .78, u) * smooth(.80, .55, np.abs(v)) * white)
    r = r * (.86 + .20 * (np.abs(((u * 26 + np.abs(v) * 3) % 1) - .5) * 2))[:, None]
    r = over(r, '#0c0e1e', smooth(.10, .04, np.abs(v)) * .8)
    return shade_ao(c, r, .3), .15


@painter
def mp_gat(c):
    """horse hair, woven so fine that light comes through"""
    a = np.abs(((c.s * 90) % 1) - .5) + np.abs(((c.t * 26) % 1) - .5)
    r = lerp(np.tile(C('#15131c'), (len(a), 1)), C('#4a4458'), smooth(.25, .85, a)[:, None] * .7)
    return shade_ao(c, r, .35), .15


def kkadong(out):
    """까동: 산군의 오랜 벗. 작은 갓을 비뚜름히 쓰고 붉은 목도리를 맸다"""
    k_ = [('Hips', None, (0, .175, .015)), ('Chest', 'Hips', (0, .245, .0)), ('Head', 'Chest', (0, .345, -.030)), ('Sprout', 'Head', (0, .492, -.026)), ('Mouth', 'Head', (0, .40, -.10)), ('Jaw', 'Head', (0, .404, -.098)),
          ('Scarf', 'Chest', (.040, .322, -.088)), ('Scarf2', 'Scarf', (.050, .262, -.112)), ('Tail', 'Hips', (0, .205, .105)), ('Tail2', 'Tail', (0, .185, .245))]
    for S, sg in (('Left', -1), ('Right', 1)):
        k_ += [(S + 'Arm', 'Chest', (sg * .082, .312, -.030)), (S + 'Wing', 'Chest', (sg * .070, .312, -.020)), (S + 'Wing2', S + 'Wing', (sg * .215, .322, -.020)), (S + 'Leg', 'Hips', (sg * .042, .140, .012)),
               (S + 'Eye', 'Head', (sg * .056, .425, -.082)), (S + 'Lid', 'Head', (sg * .056, .425, -.082)), (S + 'Brow', 'Head', (sg * .052, .470, -.100))]
    k = Critter('kkadong', FakeBase(k_))
    body = lambda p: su(su(sph(p, (0, .215, .010), .098, (.94, 1.04, 1.12)), sph(p, (0, .290, -.022), .080, (1., 1., .98)), .05), cap(p, (0, .20, .07), (0, .205, .125), .050, .026), .05)
    k.add(mesh_sdf(body, (-.14, .08, -.14), (.14, .40, .18), .0088, 900, 'mp_body'), 'Hips')
    b = k.parts[-1]
    b.W = seg_weights(k.rig, b.v, {'Hips': ((0, .16, .03), (0, .22, .03), 1.), 'Chest': ((0, .27, -.01), (0, .34, -.02), 1.)})

    def head(p):
        q = ab(p)
        d = su(sph(p, (0, .412, -.030), .092, (1.0, .94, 1.02)), cap(p, (0, .33, -.02), (0, .39, -.03), .062), .03)
        d = ss(d, sph(q, (.056, .425, -.122), .034, (1, 1.05, .9)), .006)
        return su(d, sph(p, (0, .402, -.112), .024, (1.2, .9, 1.)), .014)
    k.add(mesh_sdf(head, (-.13, .28, -.16), (.13, .53, .09), .0068, 1500, 'mp_head'), 'Head')
    # the bill, with a little smile in it
    up = tube(spline([(0, .409, -.108), (0, .413, -.150), (0, .405, -.190), (0, .392, -.214)], 9), np.array([.0215, .0200, .0178, .0152, .0125, .0098, .0070, .0042, .0010]), 10, paint='plain', col='#3b3648')
    up.v[:, 1] = np.where(up.v[:, 1] < .397, .397 + (up.v[:, 1] - .397) * .35, up.v[:, 1])
    k.add(up, 'Head')
    k.add(tube(spline([(0, .398, -.104), (0, .395, -.145), (0, .392, -.180), (0, .389, -.198)], 8), np.array([.0165, .0155, .0138, .0115, .0090, .0062, .0035, .0008]), 9, paint='plain', col='#2c2838', flat=.62), 'Jaw')
    k.add(tube(spline([(0, .400, -.100), (0, .398, -.140), (0, .397, -.172)], 5), np.array([.0100, .0095, .0080, .0055, .001]), 7, paint='plain', col='#e0667a', flat=.5), 'Jaw')
    for S, sg in (('Left', -1), ('Right', 1)):
        e = np.array([sg * .056, .425, -.078])
        k.add(sphere(e, .0385, 16, 11, 'b2_bigeye', c0=tuple(e), r0=.0385, sx=1., size=(240, 140)), S + 'Eye')
        lid = clip(sphere((0, 0, 0), .0418, 14, 9, 'plain', col='#2a2a40'), lambda v: v @ nz(np.array([0, 1., .28])) - .0025)
        lid.v = lid.v @ rot([1, 0, 0], 52).T + e
        k.add(lid, S + 'Lid')
        k.add(tube(spline([(sg * .026, .466, -.112), (sg * .054, .478, -.110), (sg * .084, .466, -.090)], 7), np.array([.003, .0068, .0082, .0080, .0070, .0048, .0012]), 6, flat=.7, paint='plain', col='#fbf8f4'), S + 'Brow')
        # the folded wing lies along the side
        t = np.linspace(0, 1, 13)
        mid = np.stack([sg * (.083 + .020 * np.sin(np.pi * t ** .7) - .030 * t ** 2), .318 - .145 * t, -.075 + .235 * t], 1)
        wd = .062 * np.sin(np.pi * np.clip(t * .82 + .10, 0, 1)) ** .62 * np.interp(t, [0, .1, .8, 1], [.55, 1., .80, .16])
        a = np.linspace(0, 2 * np.pi, 14, endpoint=False)
        R = np.array([m + np.stack([sg * np.cos(a) * np.interp(x, [0, .2, .7, 1], [.010, .017, .012, .004]), np.sin(a) * w * np.ones(14), np.sin(a) * w * .42], 1) for m, w, x in zip(mid, wd, t)])
        w_ = orient_out(loft(R, True, 'mp_wing', sg=sg), mid)
        w_.unwrap = True
        k.add(w_, S + 'Arm')
        for i in range(3):
            q = mid[9] + np.array([sg * (.006 - .004 * i), .010 - .016 * i, 0])
            k.add(ribbon(spline([q, q + [-sg * .010, -.030, .055], q + [-sg * .022, -.055, .110 - .018 * i]], 6), (sg, .25, 0), np.array([.020, .026, .026, .024, .018, .003]), .0028, 'mp_quill', cross=2, bulge=.003, share='prim' + S), S + 'Arm')
        # the open wing: nine quills in a fan, coverts over their roots. White with black tips, as magpies are
        o = np.array([sg * .070, .312, -.020])
        for i in range(10):
            f = i / 9.
            root = o + np.array([sg * (.020 + .150 * f), .004 + .012 * f, .016 - .010 * f])
            an = np.interp(f, [0, .5, 1], [84, 52, 8]) * DEG
            L = np.interp(f, [0, .45, .8, 1], [.150, .200, .235, .215])
            d = np.array([sg * np.cos(an), .02, np.sin(an)])
            P = spline([root, root + d * L * .5 + [0, .010, 0], root + d * L + [0, -.004, 0]], 6)
            m = ribbon(P, (0, 1, 0), np.array([.022, .036, .040, .040, .031, .006]), .0026, 'mp_quill', cross=2, bulge=.004, share='fly%d%s' % (i > 4, S), white=1. if i > 4 else 0., green=.2 if i > 4 else .5)
            m.v[:, 1] += .0022 * i
            k.add(m, S + ('Wing2' if i > 4 else 'Wing'))
        for bone, x0, x1 in ((S + 'Wing', .0, .165), (S + 'Wing2', .140, .205)):
            g = np.linspace(x0, x1, 6)
            P = o + np.stack([sg * g, .006 + .05 * g, -.012 - .03 * np.sin(np.pi * g / .205)], 1)
            k.add(tube(P, np.interp(g, [0, .05, .15, .205], [.030, .034, .024, .008]), 9, up=(0, 1, 0), flat=.38, paint='mp_head'), bone)
        # legs: thin, with four toes
        k.add(tube(spline([(sg * .042, .150, .012), (sg * .046, .105, .004), (sg * .046, .060, .016), (sg * .046, .014, .0)], 9), np.array([.030, .026, .018, .0105, .0085, .0078, .0076, .0080, .0085]), 8, paint='mp_leg'), S + 'Leg')
        for x, z in ((-.022, -.046), (.004, -.054), (.028, -.042), (.002, .036)):
            k.add(tube(spline([(sg * .046, .012, .0), (sg * (.046 + x * .6), .013, z * .6), (sg * (.046 + x), .004, z)], 6), np.array([.0082, .0074, .0066, .0060, .0045, .0010]), 6, paint='mp_leg', share='toe'), S + 'Leg')
    # the tail: long steps of blue and green
    for i, (x, L) in enumerate(((0, .300), (-.014, .275), (.014, .275), (-.027, .225), (.027, .225), (-.038, .165), (.038, .165))):
        q = np.array([x * .6, .212 - .0032 * i, .092])
        P = spline([q, q + [x * .6, -.010, L * .45], q + [x * 1.5, -.040, L]], 9)
        m = ribbon(P, (0, 1, 0), np.array([.020, .026, .030, .032, .034, .035, .035, .030, .008]), .0028, 'mp_quill', cross=2, bulge=.004, share='tl%d' % (i // 2))
        m.W = np.zeros((len(m.v), len(k.rig.names)))
        w = smooth(.19, .30, m.v[:, 2])
        m.W[:, k.rig.id('Tail')], m.W[:, k.rig.id('Tail2')] = 1 - w, w
        k.add(m)
    # a scholar's hat of horse hair, too small and a little askew; jade beads hold it
    T_ = dict(R=rot([0, 0, 1], -9) @ rot([1, 0, 0], 4), t=(.006, .488, -.028))
    pr = [(.000, .070), (.034, .070), (.0375, .066), (.0400, .030), (.0430, .003), (.0500, .0005), (.0850, .0055), (.1060, .0030), (.1065, .0008), (.0850, .0025), (.0440, -.0030), (.0, -.0030)]
    k.add(orient_out(lathe(pr, 26, 'mp_gat'), np.array([[0, y, 0] for y in np.linspace(-.002, .06, 8)])).xform(**T_), 'Sprout')
    k.add(tube(np.array([[np.sin(t) * .0432, .009, np.cos(t) * .0432] for t in np.linspace(0, 2 * np.pi, 21)]), .0046, 6, cap=False, paint='plain', col='#c8323c').xform(**T_), 'Sprout')
    k.add(sphere((0, .010, -.045), .0075, 9, 7, 'plain', col='#5fd0a0', mask=.25).xform(**T_), 'Sprout')
    for sg in (-1, 1):
        for p in spline([(sg * .074, .482, -.030), (sg * .088, .430, -.034), (sg * .082, .375, -.046), (sg * .050, .335, -.090)], 11):
            k.add(sphere(p, .0058, 7, 5, 'plain', col='#5fd0a0', mask=.25, share='bd'), 'Head')
    # red scarf: the hunter's wife wove three
    t = np.linspace(0, 2 * np.pi, 18, endpoint=False)
    P = np.stack([np.sin(t) * .078, .330 - .012 * np.cos(t) * -1, np.cos(t) * .078 - .022], 1)
    k.add(fur_ring(P, .0215, 8, 26, bump=.06, seed=3, paint='mp_scarf'), 'Chest')
    for x, L in ((.030, .125), (.056, .095)):
        q = np.array([x, .322, -.092])
        m = ribbon(spline([q, q + [.004, -.030, -.024], q + [.008, -L * .6, -.026], q + [.010, -L, -.020]], 7), (.1, .2, -1), .036, .009, 'mp_scarf', cross=3, bulge=.004, share='sce')
        m.W = np.zeros((len(m.v), len(k.rig.names)))
        w = smooth(.290, .240, m.v[:, 1])
        m.W[:, k.rig.id('Scarf')], m.W[:, k.rig.id('Scarf2')] = 1 - w, w
        k.add(m)
    k.extra = dict(puppet=True, bird=True)
    k.finish(out, 1024, 1700)


@painter
def mp_leg(c):
    r = np.tile(C('#2a2634'), (len(c.s), 1)) * (.8 + .4 * (np.abs(((c.y / .010) % 1) - .5) * 2 < .8))[:, None]
    return shade_ao(c, r, .4), .15


@painter
def mp_scarf(c, col='#d8323e', deep='#8f1f34'):
    """red wool with two pale stripes at the ends: the same hand as the scarf of the tiger"""
    u = np.abs(((c.x / .0075) % 1) - .5) * 2
    r = lerp(np.tile(C(deep), (len(u), 1)), C(col), smooth(1.05, .35, u)[:, None])
    r = r * (.90 + .16 * (((c.y / .0062 + (np.floor(c.x / .0075) % 2) * .5) % 1) < .6))[:, None]
    e = c.dim[1] - c.y
    return shade_ao(c, over(r, '#ffe9cf', np.maximum(band(e, .012, .018, .0005), band(e, .024, .027, .0005)) * (c.dim[1] > c.dim[0])), .45), 0.


ALL = dict(kkadong=kkadong, jangseung=jangseung, snowball=snowball, dongja=dongja, wolf=wolf, jangsan=jangsan, sangun=sangun, baekho=lambda out: sangun(out, True))

if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for n in (sys.argv[2].split(',') if len(sys.argv) > 2 else ALL):
        ALL[n](sys.argv[1])
