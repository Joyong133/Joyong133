"""Weapons, arrow, scabbard and the shield kite. Grip at the origin, business end towards +Y, edge towards -Z."""
import json
import os
import sys
import numpy as np
from PIL import Image
import paint
from paint import (painter, C, cloth, over, band, gold, shade_ao, strokes, gild, pat_flower, pat_star, pat_cloud, pat_fret, pat_flame, pat_wave, pat_rhomb,
                   vnoise, fbm, ridge, aa, lerp, smooth, GOLD)
from mesh import *
from characters.common import rope, tassel, jade_gem, ember_gem, fur
from glbio import Writer


@painter
def blade(c, col='#eef4fb', dark='#8fa0b8', glow='#7dffc8', edge='#ffffff', runes='leaf'):
    """st: s across (0 back .. 1 edge), t from guard to tip"""
    s, t = c.s, c.t
    r = lerp(C(dark), C(col), smooth(.15, .75, s)[:, None])
    r = r * (.94 + .1 * vnoise(c.x * 40, c.y * 700, 3))[:, None]
    r = over(r, edge, smooth(.80, .86, s) * .85)
    r = over(r, dark, band(s, .76, .80, .012) * .7)
    x, y = (s - .38) * c.dim[0], c.y
    if runes == 'leaf':
        st = aa(np.abs(x - .0035 * np.sin(y * 90)) - .0010, .0005)
        for sg in (-1, 1):
            u = ((y / .036) + (.5 if sg > 0 else 0)) % 1
            lx, ly = sg * x - .0055, (u - .5) * .036
            st = np.maximum(st, aa(np.hypot(lx / .0040, (ly - lx * .8) / .0085) - 1, .12))
        g = st * band(t, .06, .72, .02)
    elif runes == 'flame':
        a, b, d = pat_flame(y, (s - .02) * c.dim[0], .09, c.dim[0] * .52)
        g = np.clip(b * .55 + d * .45, 0, 1) * band(t, .02, .97, .02)
    else:
        g = np.zeros_like(s)
    r = lerp(r, C(glow), g[:, None])
    return r, np.where(g > .4, .75, 1.)


@painter
def lacquer(c, col='#221a26', pat='#c99a4a', kind='cloud', mask=.3):
    r = np.tile(C(col), (len(c.s), 1)) * (.92 + .14 * vnoise(c.x * 200, c.y * 200, 3))[:, None]
    if kind == 'cloud':
        g = pat_cloud(c.x, c.y, .05, lw=.0008)
    elif kind == 'leaf':
        g = pat_flower(c.x, c.y, .030, .0080, 4, .5)
    elif kind == 'rhomb':
        g = pat_rhomb(c.x, c.y, .016, .0006)
    elif kind == 'star':
        g = pat_star(c.x, c.y, .030, .0070, 5, .5, .42)
    elif kind == 'tide':                          # two long currents winding round the shaft, drops between them
        W = c.dim[0]
        u = np.abs(((c.s + c.y / .21) % .5) - .25) * W
        g = np.maximum(aa(u - .0030, .0006), aa(np.abs(u - .0062) - .0008, .0005))
        v = (c.s + c.y / .21 + .25) % .5 - .25
        g = np.maximum(g, aa(np.hypot(v * W, ((c.y / .042) % 1 - .5) * .042) - .0032, .0006) * (u > .010))
    else:
        g = np.zeros_like(c.s)
    d = np.minimum(c.y, c.dim[1] - c.y)
    g = np.clip(g * (d > .004), 0, 1)
    return lerp(shade_ao(c, r, .4), C(pat), g[:, None] * .9), np.maximum(g * .8, mask)


@painter
def cordwrap(c, col='#4aa58d', dark='#1f5a50', under='#f4ead8', n=12):
    u = c.s * 4
    v = c.t * n
    a = np.abs(((u + v) % 1) - .5)
    b = np.abs(((u - v) % 1) - .5)
    k = np.maximum(smooth(.16, .20, a), smooth(.16, .20, b))
    r = lerp(C(under), C(col), k[:, None])
    r = lerp(r, C(dark), (smooth(.42, .5, np.maximum(a, b)) * .7)[:, None])
    r = r * (.92 + .16 * vnoise(c.x * 900, c.y * 900, 3))[:, None]
    return shade_ao(c, r, .4), 0.


@painter
def bamboo(c, col='#caa869', dark='#7c5a2c', n=6):
    q = (c.t * n) % 1
    r = lerp(C(col), C(dark), (smooth(.4, 1., ridge(c.s * 14, c.t * 5, 3, 2)) * .35)[:, None])
    r = over(r, dark, band(q, .965, .995, .008) * .9)
    r = over(r, '#f1dba6', band(q, .0, .05, .02) * .7)
    return shade_ao(c, r, .4), .2


@painter
def bristle(c):
    r = lerp(np.tile(C('#f6efe2'), (len(c.s), 1)), C('#1c1a24'), smooth(.42, .70, c.t + .10 * (vnoise(c.s * 30, c.t * 2, 3) - .5))[:, None])
    q = ridge(c.s * 40, c.t * 1.5, 3, 4)
    r = r * (1 - .30 * smooth(.70, .97, q))[:, None]
    g = smooth(.60, .95, c.t) * smooth(.75, .95, vnoise(c.s * 26, c.t * 9, 8))
    return lerp(r, C('#ffd27a'), (g * .8)[:, None]), np.where(g > .4, .75, .1)


@painter
def moonface(c):
    """end of the mallet: full moon with a rabbit silhouette"""
    u, v = (c.s - .5) * 2, (.5 - c.t) * 2
    r_ = np.hypot(u, v)
    r = lerp(C('#fff6da'), C('#f3cf8a'), smooth(.1, 1., r_)[:, None])
    r = r * (1 - .10 * smooth(.55, .8, fbm(u * 3 + 5, v * 3 + 2, 4, 3)))[:, None]
    # rabbit pounding
    b = aa(np.hypot((u + .02) / .30, (v + .22) / .30) - 1, .06)
    b = np.maximum(b, aa(np.hypot((u - .14) / .17, (v - .16) / .15) - 1, .08))
    for ax, an in ((.06, 14), (.17, -6)):
        ca, sa = np.cos(np.radians(an)), np.sin(np.radians(an))
        du, dv = u - ax, v - .44
        b = np.maximum(b, aa(np.hypot((du * ca + dv * sa) / .055, (-du * sa + dv * ca) / .22) - 1, .1))
    b = np.maximum(b, aa(np.hypot((u + .30) / .08, (v + .28) / .08) - 1, .1))
    r = over(r, '#5b5fa8', b * .9)
    r = over(r, '#e08aa6', aa(np.abs(r_ - .90) - .035, .02))
    g = aa(np.abs(r_ - .97) - .03, .02) + aa(np.abs(r_ - .82) - .012, .01)
    return lerp(r, np.tile(GOLD, (len(u), 1)), np.clip(g, 0, 1)[:, None]), np.where(g > .4, 1., .1)


@painter
def kite_sail(c, back=False):
    """bangpae-yeon: rectangle with a round hole, five-direction colours and a painted sun over waves"""
    W, H = c.dim
    x, y = (c.s - .5) * W, (.5 - c.t) * H
    d = np.hypot(x, y)
    paper = np.tile(C('#fbf3e2'), (len(x), 1)) * (.95 + .08 * fbm(x * 30 + 5, y * 30 + 5, 3, 2))[:, None]
    r = paper
    a = np.arctan2(x, y)
    # four coloured corner fields
    fld = np.where(y > 0, np.where(x > 0, 0, 1), np.where(x > 0, 2, 3))
    cols = np.array([C('#3f8f9d'), C('#d9483b'), C('#f0ad3c'), C('#2c3a72')])
    k = smooth(.30, .32, np.abs(x) / W * 1.0 + np.abs(y) / H * .92 - .22)
    r = lerp(r, cols[fld] * (.94 + .1 * fbm(x * 22, y * 22, 3, 6))[:, None], k[:, None])
    e = np.abs(np.abs(x) / W + np.abs(y) / H * .92 - .22 - .31)
    r = over(r, '#2a2028', aa(e * W - .006, .002))
    cl = pat_cloud(x + 2, y + 2, .24, lw=.0032)
    r = over(r, '#fff3d6', cl * k * .85)
    # ring around the hole
    ring = aa(np.abs(d - .215) - .028, .002)
    r = over(r, '#2a2028', aa(np.abs(d - .215) - .034, .002))
    r = lerp(r, np.array([C('#d9483b'), C('#f7efdd'), C('#3f8f9d'), C('#f0ad3c'), C('#2c3a72')])[(((a / (2 * np.pi)) % 1) * 20).astype(int) % 5], ring[:, None])
    # border
    b = np.minimum(W / 2 - np.abs(x), H / 2 - np.abs(y))
    r = over(r, '#2a2028', aa(b - .026, .002))
    r = over(r, '#f3cf7a', band(b, .010, .016, .001))
    if back:
        r = r * .82 + .06
    return r, 0.


def swept_blade(path, width, thick, back=.38, n=26, paint='blade', **kw):
    """blade along a path in the YZ plane; the edge looks to -Z. width(t), thickness"""
    P = spline(path, n)
    T = tangents(P)
    E = np.stack([np.zeros(n), T[:, 2], -T[:, 1]], 1)     # to the edge
    t = np.linspace(0, 1, n)
    w = interp(t, width)
    X = np.array([1., 0, 0])
    prof = [(-back, .0, 0.), (-back + .12, 1., .12), (.25, .85, .62), (1 - back, 0., 1.), (.25, -.85, .62), (-back + .12, -1., .12)]
    R = np.array([[p + e * (w_ * a) + X * thick * b * min(1, w_ / width_ref(width) * 1.6) for a, b, _ in prof] for p, e, w_ in zip(P, E, w)])
    m = loft(R, True, paint, **kw)
    s = np.array([q[2] for q in prof] + [0.])
    m.st[:, 0] = np.tile(s, n)
    return orient_out(m, P + E * (w * .1)[:, None])


def width_ref(width):
    return max(q[1] for q in width)


def ringlathe(profile, seg=20, paint='metal', y=0., **kw):
    m = lathe([(r, h + y) for r, h in profile], seg, paint, **kw)
    ys = [p[1] + y for p in profile]
    return orient_out(m, np.array([[0, q, 0] for q in np.linspace(min(ys), max(ys), 12)]))


def tas(p, L=.10, col='#cf4250', deep='#8f2340', r=.013):
    p = np.asarray(p, float)
    a = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    R = np.stack([np.stack([k * np.cos(a), np.full(10, -y), k * np.sin(a)], 1) for k, y in zip((r * .35, r * .8, r * .95, r * 1.15), (0, L * .12, L * .4, L))]) + p
    return orient_out(loft(R, True, 'tassel', col=col, deep=deep), np.array([p, p + [0, -L, 0]]))


def hwando():
    P = []
    P.append(swept_blade([(0, .075, 0), (0, .30, -.004), (0, .55, .008), (0, .80, .040)], [(0, .034), (.5, .033), (.86, .030), (.95, .020), (1, .001)], .0046, .42, 30, glow='#8dffcf', runes='leaf'))
    P.append(ringlathe([(.016, .112), (.0185, .104), (.0185, .080), (.0165, .076)], 14))                       # habaki
    a = np.linspace(0, 2 * np.pi, 33)[:-1]
    rr = .040 * (1 + .10 * np.cos(4 * a))
    g = np.stack([np.stack([rr * k * np.sin(a) * .86, np.full(32, y), rr * k * np.cos(a)], 1) for k, y in ((.35, .0785), (.92, .0785), (1.0, .0745), (1.0, .0705), (.92, .0665), (.35, .0665))])
    P.append(orient_out(loft(g, True, 'metal', lines=0), np.array([[0, .0725, 0]])))
    P.append(ringlathe([(.0165, .066), (.0175, .060), (.0160, .056)], 14))
    P.append(ringlathe([(.0150, .058), (.0148, .0), (.0155, -.06), (.0165, -.112)], 14, 'cordwrap'))
    P.append(ringlathe([(.0175, -.108), (.0195, -.114), (.0185, -.134), (.010, -.142), (0, -.142)], 14))
    P.append(tube(np.array([[0, -.146 + .012 * np.cos(t), .012 * np.sin(t)] for t in np.linspace(0, 2 * np.pi, 13)]), .0024, 6, paint='metal', cap=False))
    P.append(tube(spline([(0, -.158, 0), (.004, -.185, .006), (0, -.205, .010)], 7), .0028, 6, paint='rope', turns=8, col='#e0586a', dark='#8f2340'))
    P.append(sphere((0, -.213, .010), .010, 10, 7, 'jade_gem'))
    P.append(tas((0, -.222, .010), .095))
    return P


def scabbard():
    path = spline([(0, .070, 0), (0, .30, -.004), (0, .55, .008), (0, .815, .042)], 18)
    T = tangents(path)
    E = np.stack([np.zeros(18), T[:, 2], -T[:, 1]], 1)
    a = np.linspace(0, 2 * np.pi, 14, endpoint=False)
    w = np.interp(np.linspace(0, 1, 18), [0, .9, 1], [.0245, .0225, .018])
    R = np.array([p + e * (np.cos(a) * k)[:, None] + np.array([1., 0, 0]) * (np.sin(a) * k * .52)[:, None] for p, e, k in zip(path, E, w)])
    R = np.concatenate([R, np.repeat(path[-1:][None] + [[[0, .004, 0]]], 14, 1)])
    P = [orient_out(loft(R, True, 'lacquer', col='#173a38', pat='#e7c069', kind='leaf'), path)]
    for i0, i1, k in ((0, 1, 1.14), (4, 5, 1.16), (8, 9, 1.16), (16, 17, 1.14)):
        q = np.array([lerp(path[i0], path[i1], f) for f in (0, .15, .85, 1)])
        e, ww = E[i0], w[i0]
        Rr = np.array([p + e * (np.cos(a) * ww * kk)[:, None] + np.array([1., 0, 0]) * (np.sin(a) * ww * .52 * (kk + .1))[:, None] for p, kk in zip(q, (1.0, k, k, 1.0))])
        P.append(orient_out(loft(Rr, True, 'metal'), q))
    P.append(tube(spline([path[4] + [.014, 0, .02], path[5] + [.03, .02, .05], path[7] + [.03, .0, .06], path[8] + [.014, 0, .02]], 12), .0036, 6, paint='rope', turns=16, col='#e0586a', dark='#8f2340'))
    P.append(tas(path[7] + [.03, -.004, .062], .12))
    return P


def woldo():
    P = [ringlathe([(.0165, .62), (.0165, .40), (.0168, .0), (.0168, -.50), (.0165, -.84)], 14, 'lacquer', col='#4a1c1a', pat='#d99a4a', kind='rhomb')]
    P.append(ringlathe([(.0172, .16), (.0180, .15), (.0180, -.15), (.0172, -.16)], 14, 'cordwrap', col='#2c2329', dark='#120d10', under='#d9643a', n=16))
    for y in (.63, .20, -.20, -.52):
        P.append(ringlathe([(.0168, y + .014), (.0225, y + .009), (.0235, y), (.0225, y - .009), (.0168, y - .014)], 14, 'metal', col='#e6b264', dark='#7a4520'))
    # dragon jaw collar
    P.append(ringlathe([(.012, .735), (.024, .725), (.034, .70), (.030, .672), (.022, .645), (.018, .632)], 16, 'metal', col='#e6b264', dark='#7a4520', lines=4))
    for sg in (-1, 1):
        P.append(tube(spline([(sg * .022, .695, .018), (sg * .040, .720, .040), (sg * .050, .765, .046), (sg * .044, .800, .034)], 8), np.linspace(.0075, .0012, 8), 7, paint='metal', col='#e6b264', dark='#7a4520'))
        P.append(sphere((sg * .027, .700, -.018), .0080, 9, 6, 'ember_gem'))
    # big crescent blade
    P.append(swept_blade([(0, .71, .010), (0, .84, -.020), (0, 1.00, -.028), (0, 1.16, .006), (0, 1.27, .075)], [(0, .060), (.18, .105), (.45, .135), (.75, .110), (.92, .058), (1, .001)], .0080, .36, 34, glow='#ff7a2a', runes='flame', dark='#5a4048', col='#f3e6e0', edge='#fff4d8'))
    # flame barbs on the back
    for y, z, L, up in ((.86, .022, .075, .055), (.94, .022, .092, .070), (1.03, .026, .070, .062)):
        q = [(0, y, z - .02), (0, y + up * .35, z + L * .55), (0, y + up * 1.3, z + L)]
        P.append(tube(spline(q, 9), np.array([.020, .018, .016, .0135, .011, .0085, .006, .0035, .0006]), 8, up=(1, 0, 0), flat=.30, paint='ember_metal'))
    # tassel and butt spike
    P.append(tas((0, .632, 0), .15, '#e0472b', '#7d1d1c', .030))
    P.append(ringlathe([(.0165, -.83), (.0230, -.845), (.0215, -.875), (.012, -.93), (0, -.975)], 12, 'metal', col='#e6b264', dark='#7a4520'))
    return P


@painter
def ember_metal(c):
    r = lerp(C('#4a2a2c'), C('#ff9a3c'), smooth(.25, 1., c.t)[:, None])
    r = over(r, '#ffe0a0', smooth(.8, 1., c.t))
    return r, np.where(c.t > .45, .75, 1.)


def gakgung():
    P = []
    up = [(0, 0, 0), (0, .10, -.012), (0, .24, -.050), (0, .40, -.050), (0, .53, .010), (0, .62, .070), (0, .675, .060), (0, .70, .025)]
    for sg in (-1, 1):
        q = spline(np.array(up) * [1, sg, 1], 26)
        t = np.linspace(0, 1, 26)
        w = interp(t, [(0, .0150), (.12, .0150), (.35, .0200), (.75, .0150), (1, .0075)])
        P.append(tube(q, w, 10, up=(1, 0, 0), flat=1.0, paint='horn', cap=True))
        k = q[-3]
        for ang, L in ((25, .080), (70, .060), (-15, .052)):
            d = np.array([0, np.sin(np.radians(ang)) * sg, -np.cos(np.radians(ang))])
            c_ = tube(np.array([k, k + d * L * .45, k + d * L]), np.array([.0070, .0085, .0004]), 6, up=(1, 0, 0), paint='icegem')
            P.append(c_)
        P.append(ringlathe([(.0165, .078), (.0205, .073), (.0205, .063), (.0165, .058)], 12, 'metal', col='#f4f8ff', dark='#7d8cae').xform(s=np.array([1, sg, 1])).xform(t=[0, 0, -.008]))
        P[-1] = orient_out(P[-1], np.array([[0, sg * y, -.008] for y in np.linspace(.058, .078, 5)]))
        f = extrude_poly([(-.012, 0), (-.016, .07), (0, .105), (.016, .07), (.012, 0)], .002, .1, paint='feather2', share='f2')
        P.append(f.xform(R=rot([1, 0, 0], 12 if sg > 0 else 168) @ rot([0, 1, 0], 90), t=q[8] + [0, 0, .016]))
    P.append(tube([(0, .062, -.006), (0, 0, -.001), (0, -.062, -.006)], .0172, 12, paint='cordwrap', col='#31438a', dark='#161d3f', under='#dfe9f8', n=6))
    P.append(sphere((0, 0, -.020), .0095, 10, 7, 'icegem', (1, 1.4, .8)))
    P.append(tas((.010, -.080, -.018), .10, '#4f86d6', '#161d3f', .011))
    return P


def bowstring():
    a = spline(np.array([(0, .70, .025), (0, .655, .074), (0, .60, .080)]), 6)
    s = np.vstack([a, [[0, .3, .080], [0, 0, .080], [0, -.3, .080]], a[::-1] * [1, -1, 1]])
    return [tube(s, .0016, 5, paint='plain', col='#e9f4ff')]


@painter
def horn(c):
    t, s = c.t, c.s
    r = lerp(np.tile(C('#2a3670'), (len(t), 1)), C('#e6eefb'), smooth(.45, .95, t)[:, None])
    q = np.abs(((t * 18) % 1) - .5) * 2
    r = r * (1 - .20 * smooth(.85, .97, q) * (t > .3))[:, None]
    g = pat_cloud(c.x, c.y, .05, lw=.0008) * (t > .16) * (t < .62)
    return lerp(shade_ao(c, r, .4), C('#f4f8ff'), g[:, None] * .9), np.maximum(g, .3)


@painter
def icegem(c):
    n = c.n[:, 1] * .5 + .5
    r = lerp(C('#2f7fd0'), C('#c9f2ff'), smooth(.0, .9, n * .5 + c.t * .5)[:, None])
    return over(r, '#ffffff', smooth(.70, .85, n) * .7), .75


@painter
def feather2(c):
    r = lerp(np.tile(C('#ffffff'), (len(c.s), 1)), C('#27305c'), smooth(.60, .66, c.t)[:, None])
    q = np.abs((((c.t * 14 + np.abs(c.s - .5) * 3) % 1)) - .5)
    return r * (1 - .18 * smooth(.38, .48, q))[:, None], 0.


def arrow():
    P = [tube([(0, -.42, 0), (0, .40, 0)], .0036, 6, paint='bamboo', n=7)]
    P.append(orient_out(loft(np.array([[(np.sin(a) * r, y, np.cos(a) * r * .6) for a in np.linspace(0, 2 * np.pi, 4, endpoint=False)] for r, y in ((.004, .39), (.014, .405), (.010, .44), (0, .49))]), True, 'icegem'), np.array([[0, .43, 0]])))
    for an in (0, 120, 240):
        f = extrude_poly([(.002, 0), (.022, .012), (.020, .080), (.002, .105)], .0014, .1, paint='feather2', share='f2')
        P.append(f.xform(R=rot([0, 1, 0], an), t=[0, -.41, 0]))
    return P


def mallet():
    P = [ringlathe([(.0170, .44), (.0165, .20), (.0170, 0), (.0170, -.40), (.0175, -.46)], 14, 'lacquer', col='#e88aa6', pat='#ffe9b0', kind='star', mask=.2)]
    P.append(ringlathe([(.0185, .11), (.0190, .10), (.0190, -.10), (.0185, -.11)], 14, 'cordwrap', col='#4a4d96', dark='#1b1c42', under='#ffe9b0', n=10))
    for y in (.36, .13, -.13, -.44):
        P.append(ringlathe([(.0170, y + .014), (.0235, y + .008), (.0245, y), (.0235, y - .008), (.0170, y - .014)], 14, 'metal'))
    # drum-shaped head along Z
    prof = [(.0, .185), (.108, .185), (.118, .180), (.122, .165), (.116, .150), (.110, .140), (.128, .070), (.134, 0), (.128, -.070), (.110, -.140), (.116, -.150), (.122, -.165), (.118, -.180), (.108, -.185), (.0, -.185)]
    a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    mk = lambda pr, pa, **kw: orient_out(loft(np.array([[(np.sin(t) * r, .555 + np.cos(t) * r, z) for t in a] for r, z in pr]), True, pa, **kw), np.array([[0, .555, z] for z in np.linspace(pr[0][1], pr[-1][1], 9)]))
    P.append(mk([(.112, .142), (.128, .070), (.134, 0), (.128, -.070), (.112, -.142)], 'headwood'))
    for sg in (-1, 1):
        P.append(mk([(.104, sg * .186), (.119, sg * .181), (.124, sg * .165), (.119, sg * .149), (.110, sg * .140)], 'metal'))
        d = disc((0, .555, sg * .183), (0, 0, sg), .107, 28, .006, 'moonface', dome=.2, share='mf')
        P.append(d)
        P.append(mk([(.133, sg * .050), (.1385, sg * .046), (.1385, sg * .034), (.133, sg * .030)], 'metal'))
    # crescent on top
    th = np.linspace(np.radians(-148), np.radians(148), 22)
    c0 = np.array([0, .775, 0])
    q = c0 + np.stack([np.zeros(22), -np.cos(th) * .070, np.sin(th) * .070], 1)
    P.append(tube(q, .0165 * np.sqrt(np.clip(np.cos(th / 2 * .99) ** 1.1, .02, 1)), 9, up=(1, 0, 0), flat=.8, paint='metal'))
    from characters.eunbyeol import star_plate
    P.append(star_plate(.034, .016).xform(R=rot([0, 1, 0], 90), t=c0 + [0, .016, 0]))
    P.append(tas((0, -.475, 0), .10, '#f28ba6', '#b9476e', .013))
    P.append(ringlathe([(.0175, -.455), (.0215, -.462), (.0190, -.474), (0, -.478)], 12, 'metal'))
    return P


@painter
def headwood(c):
    r = np.tile(C('#3a3d80'), (len(c.s), 1))
    r = r * (.92 + .14 * ridge(c.s * 24, c.t * 3, 3, 2))[:, None]
    from characters.eunbyeol import stars
    g = stars(c, c.x, c.y, 2, .6)
    d = np.abs(c.t - .5)
    r = over(r, '#f28ba6', band(d, -.1, .105, .004))
    g2 = pat_star(c.x, c.y - c.dim[1] / 2 + .030, .060, .020, 5, 0, .42) * (d < .10)
    g = np.where(d < .115, g2, g)
    return lerp(r, np.tile(GOLD, (len(d), 1)), g[:, None]), np.maximum(g * .9, .15)


def brush():
    P = [ringlathe([(.0165, .60), (.0170, .30), (.0175, 0), (.0180, -.50), (.0185, -.72)], 14, 'lacquer', col='#2a1d18', pat='#d9a95a', kind='cloud')]
    P.append(ringlathe([(.0190, .15), (.0195, .14), (.0195, -.15), (.0190, -.16)], 14, 'cordwrap', col='#b9813a', dark='#5a3a18', under='#2a1d18', n=16))
    for y in (.58, .19, -.20, -.50, -.70):
        P.append(ringlathe([(.0175, y + .015), (.0240, y + .009), (.0255, y), (.0240, y - .009), (.0175, y - .015)], 14, 'metal'))
    P.append(ringlathe([(.050, .755), (.056, .745), (.052, .70), (.036, .635), (.022, .598), (.018, .590)], 18, 'lacquer', col='#1f1518', pat='#e7c069', kind='cloud', mask=.4))
    P.append(ringlathe([(.046, .772), (.0585, .764), (.0595, .750), (.0560, .738)], 18, 'metal'))
    pr = [(.0, 1.115), (.010, 1.085), (.026, 1.045), (.045, .990), (.062, .925), (.0665, .870), (.062, .815), (.052, .765), (.044, .745)]
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    R = []
    for i, (r, y) in enumerate(pr):
        k = 1 + .05 * np.sin(a * 7 + i) * (i > 0)
        R.append(np.stack([np.sin(a) * r * k, np.full(20, y), np.cos(a) * r * k - .030 * smooth(.9, 1.115, y) ** 1.5], 1))
    m = orient_out(loft(np.array(R)[::-1], True, 'bristle'), np.array([[0, y, -.03 * float(smooth(.9, 1.115, y)) ** 1.5] for y in np.linspace(.75, 1.11, 16)]))
    P.append(m)
    P.append(tube(np.array([[0, -.745 + .015 * np.cos(t), .015 * np.sin(t)] for t in np.linspace(0, 2 * np.pi, 13)]), .0028, 6, paint='metal', cap=False))
    P.append(ringlathe([(.0185, -.70), (.0215, -.715), (.0185, -.730), (0, -.735)], 12, 'metal'))
    P.append(tube(spline([(0, -.760, 0), (.004, -.79, .008), (0, -.82, .012)], 7), .0032, 6, paint='rope', turns=9, col='#e8cf8e', dark='#5d6b45'))
    P.append(sphere((0, -.830, .012), .012, 10, 7, 'ember_gem', col='#ffc04a', dark='#a14e12'))
    P.append(tas((0, -.840, .012), .12, '#5d6b45', '#2f3a26', .014))
    return P


def kite():
    """origin at the handle bar below the sail; sail tilted, seen from below in flight"""
    W, H = 1.50, 1.90
    n, k = 13, 13
    P = []
    ang = np.radians(74)
    org = np.array([0, .78, -.10])
    X = np.array([1., 0, 0])
    U = np.array([0, np.cos(ang), -np.sin(ang)])   # sail "up" points forward
    N = np.array([0, np.sin(ang), np.cos(ang)])
    hole = .185
    # radial grid between the hole and the rectangle
    seg = 48
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    d = np.stack([np.sin(a), np.cos(a)], 1)
    rmax = np.minimum(W / 2 / np.maximum(np.abs(d[:, 0]), 1e-6), H / 2 / np.maximum(np.abs(d[:, 1]), 1e-6))
    rings = []
    for t in (0, .12, .35, .62, .85, 1.0):
        r = lerp(hole, rmax, t)
        p = d * r[:, None]
        bow_ = .13 * (1 - (p[:, 0] / (W / 2)) ** 2) + .03 * (1 - (p[:, 1] / (H / 2)) ** 2)
        rings.append(org + X * p[:, :1] + U * p[:, 1:] + N * bow_[:, None])
    for sd in (0, 1):
        m = loft(np.array(rings), True, 'kite_sail', back=bool(sd), size=(620, 780), share=f'ks{sd}')
        q = np.concatenate([np.concatenate([d, d[:1]]) * np.append(lerp(hole, rmax, t), lerp(hole, rmax[0], t))[:, None] for t in (0, .12, .35, .62, .85, 1.0)])
        m.st = np.stack([q[:, 0] / W + .5, .5 - q[:, 1] / H], 1)
        m.dim_force = (W, H)
        fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
        if ((fn @ N).sum() < 0) != bool(sd):
            m.f = m.f[:, ::-1]
        if sd:
            m.v = m.v - N * .004
        P.append(m)
    sf = lambda x, y: org + X * x + U * y + N * (.13 * (1 - (x / (W / 2)) ** 2) + .03 * (1 - (y / (H / 2)) ** 2) - .012)
    for p, q in (((-W / 2, H / 2), (W / 2, -H / 2)), ((W / 2, H / 2), (-W / 2, -H / 2)), ((0, H / 2), (0, -H / 2)), ((-W / 2, H / 2), (W / 2, H / 2)), ((-W / 2, 0), (W / 2, 0))):
        L = np.linspace(0, 1, 13)[:, None]
        P.append(tube(np.array([sf(*(np.array(p) * (1 - t) + np.array(q) * t)) for t in L[:, 0]]), .0085, 6, paint='bamboo', n=9, share='spar'))
    hb = np.array([[-.27, 0, 0], [.27, 0, 0]])
    P.append(tube(np.linspace(hb[0], hb[1], 5), .0135, 10, up=(0, 1, 0), paint='cordwrap', col='#b9476e', dark='#5a1c38', under='#f7efdd', n=22))
    for sg in (-1, 1):
        P.append(sphere((sg * .278, 0, 0), .020, 10, 7, 'metal'))
        for x, y in ((sg * W * .36, H * .36), (sg * W * .36, -H * .34)):
            P.append(tube([(sg * .24, .010, 0), sf(x, y)], .0032, 5, paint='rope', turns=60, share='ln'))
    for sg in (-1, 0, 1):
        s0 = sf(sg * W * .36, -H / 2)
        L = 1.5 if sg == 0 else 1.0
        path = [s0, s0 + [0, -.06, L * .3], s0 + [.03 * sg, -.02, L * .65], s0 + [.05 * sg, -.10, L]]
        P.append(ribbon(spline(path, 16), (0, 1, .1), .085, .003, 'kite_tail', share=f'kt{abs(sg)}'))
    return P


@painter
def kite_tail(c):
    k = (c.t * 9).astype(int) % 5
    cols = np.array([C('#d9483b'), C('#f7efdd'), C('#3f8f9d'), C('#f0ad3c'), C('#2c3a72')])
    r = cols[k] * (1 - .15 * smooth(.9, 1., (c.t * 9) % 1))[:, None]
    d = np.minimum(c.x, c.dim[0] - c.x)
    return over(r, '#f3cf7a', band(d, .004, .007, .0008)), 0.


# ---------------------------------------------------------------- weapons of the later lands, each with its own atlas
@painter
def tide(c, dark='#1d5f86', mid='#8fe0e0', edge='#ffffff', glow='#7ffff0'):
    """steel the colour of shallow water; s runs from edge to edge, t to the point"""
    d = np.abs(c.s - .5) * 2
    r = lerp(C(dark), C(mid), smooth(.0, .85, c.t * .55 + d * .6)[:, None])
    r = r * (.93 + .12 * vnoise(c.x * 60, c.y * 500, 3))[:, None]
    r = over(r, edge, smooth(.72, .86, d) * .85)
    x, y = (c.s - .5) * c.dim[0], c.y                                 # a current runs up the middle, drops beside it
    w = aa(np.abs(x - .0042 * np.sin(y * 62)) - .0017, .0006)
    for sg in (-1, 1):
        v = ((y / .1013) + (.25 if sg > 0 else .75)) % 1
        w = np.maximum(w, aa(np.hypot(x - sg * .0052, (v - .5) * .1013) - .0028, .0006))
    w = w * (d < .72) * band(c.t, .04, .86, .02)
    r = lerp(r, C(glow), (w * .95)[:, None])
    return r, np.where(w > .4, .75, 1.)


@painter
def curl_glow(c):
    r = lerp(C('#1c7fa6'), C('#a8fff2'), smooth(.15, .95, c.t)[:, None])
    return over(r, '#ffffff', smooth(.55, .9, c.n[:, 1] * .5 + .5) * .5), np.where(c.t > .35, .75, 1.)


def prong(path, width, thick, n=14, paint='tide', **kw):
    """double-edged spike along a path in the YZ plane: diamond section, edges to -Z and +Z"""
    P = spline(path, n)
    T = tangents(P)
    E = np.stack([np.zeros(n), T[:, 2], -T[:, 1]], 1)
    w = interp(np.linspace(0, 1, n), width)
    k = np.minimum(1, w / max(w.max(), 1e-6) * 1.3)
    R = np.array([[p + e * a, p + np.array([thick * b, 0, 0]), p - e * a, p - np.array([thick * b, 0, 0])] for p, e, a, b in zip(P, E, w, k)])
    m = loft(R, True, paint, **kw)
    m.st[:, 0] = np.tile([0, .5, 1, .5, 0], n)
    return orient_out(m, P)


def jaksal():
    from characters.yeoul import fan_shell, seastar3
    P = [ringlathe([(.0150, .66), (.0155, .30), (.0160, .0), (.0160, -.50), (.0150, -.86)], 12, 'lacquer', col='#123f58', pat='#a8ece3', kind='tide', mask=.35)]
    P.append(ringlathe([(.0172, .17), (.0180, .16), (.0180, -.16), (.0172, -.17)], 12, 'cordwrap', col='#2bb3bb', dark='#14586a', under='#fbf6ea', n=16))
    for y in (.60, .205, -.205, -.50, -.80):
        P.append(ringlathe([(.0160, y + .013), (.0210, y + .008), (.0222, y), (.0210, y - .008), (.0160, y - .013)], 12, 'metal', col='#f4f8ff', dark='#6f88ac'))
    # the line, coiled below the head, with a little float
    a = np.linspace(0, 2 * np.pi * 7, 92)
    P.append(tube(np.stack([np.sin(a) * .0215, np.linspace(.290, .385, 92), np.cos(a) * .0215], 1), .0066, 5, paint='rope', turns=70, col='#f6ead0', dark='#a58552', cap=False))
    hk = np.array([.0, .285, .030])
    P.append(tube(spline([(0, .300, .022), hk + [0, -.012, .012], hk + [0, -.060, .020]], 8), .0040, 5, paint='rope', turns=12, col='#f6ead0', dark='#a58552'))
    P.append(sphere(hk + [0, -.086, .020], .0270, 14, 9, 'ye_float', (1, .92, 1)))
    P.append(fan_shell(.022, share='fsh').xform(R=rot([0, 1, 0], 90) @ rot([1, 0, 0], 180), t=hk + [.006, -.108, .020]))
    P.append(tas(hk + [0, -.110, .020], .11, '#2fb6bd', '#1a5f8c', .012))
    # head: collar of two shells, three prongs, curling surf
    P.append(ringlathe([(.0155, .755), (.0235, .745), (.0265, .722), (.0225, .695), (.0200, .668), (.0165, .655)], 14, 'metal', col='#f4f8ff', dark='#6f88ac', lines=3))
    for sg in (-1, 1):
        P.append(fan_shell(.060, n=9, share='fsb').xform(R=rot([0, 1, 0], sg * 90), t=(sg * .0165, .705, 0)))
        P.append(sphere((sg * .030, .716, 0), .0092, 9, 6, 'ye_pearl', share='prl'))
    P.append(prong([(0, .74, 0), (0, .90, 0), (0, 1.06, 0), (0, 1.235, 0)], [(0, .014), (.25, .022), (.55, .030), (.72, .026), (1, .0006)], .0085, 16))
    for sg in (-1, 1):
        P.append(prong([(0, .735, sg * .006), (0, .775, sg * .052), (0, .850, sg * .078), (0, .950, sg * .078), (0, 1.085, sg * .066)], [(0, .012), (.3, .016), (.6, .019), (.78, .017), (1, .0006)], .0075, 18))
        P.append(prong([(0, .985, sg * .070), (0, .962, sg * .050), (0, .925, sg * .034)], [(0, .012), (.5, .009), (1, .0005)], .005, 7))      # barbs
        P.append(prong([(0, 1.120, sg * .010), (0, 1.095, sg * .034), (0, 1.050, sg * .052)], [(0, .014), (.5, .010), (1, .0005)], .005, 7))
        q = [(0, .760, sg * .046), (0, .778, sg * .088), (0, .822, sg * .112), (0, .862, sg * .104), (0, .868, sg * .080), (0, .846, sg * .074), (0, .838, sg * .088)]
        P.append(tube(spline(q, 15), interp(np.linspace(0, 1, 15), [(0, .0105), (.4, .0120), (.8, .0075), (1, .0035)]), 7, up=(1, 0, 0), flat=.8, paint='curl_glow'))
        q = [(0, .700, sg * .016), (0, .672, sg * .048), (0, .640, sg * .058), (0, .622, sg * .042), (0, .634, sg * .030)]
        P.append(tube(spline(q, 11), interp(np.linspace(0, 1, 11), [(0, .0095), (.5, .0090), (1, .0030)]), 7, up=(1, 0, 0), flat=.8, paint='curl_glow'))
    P.append(ringlathe([(.0150, -.84), (.0205, -.852), (.0195, -.876), (.0105, -.918), (0, -.955)], 10, 'metal', col='#f4f8ff', dark='#6f88ac'))
    return P


@painter
def stock(c, col='#4a1f22', dark='#241016'):
    """dark red wood polished by three generations of hands, silver stripes let into it"""
    from characters.hojin import tiger
    r = lerp(np.tile(C(col), (len(c.s), 1)), C(dark), smooth(.25, .8, fbm(c.s * 7, c.t * 46, 4, 3))[:, None])
    r = r * (.92 + .16 * vnoise(c.s * 22, c.t * 90, 5))[:, None]
    r = over(r, '#ffd9b8', smooth(.45, .95, c.n[:, 0] * .5 + c.n[:, 2] * .5) * .10)
    st = tiger((c.s * 2 % 1) * .11, c.y, .11, .034, 2, .26, .9, .62, .0005) * (band(c.t, .035, .30, .01) + band(c.t, .62, .90, .02))
    sh = shade_ao(c, r, .5)
    return lerp(sh, np.array([.90, .95, 1.0]) * (.84 + .2 * vnoise(c.x * 300, c.y * 300, 5))[:, None], st[:, None]), np.maximum(st, .2)


@painter
def gunmetal(c):
    """blued steel, clouds of silver along it"""
    n = c.n[:, 2] * .5 + .5
    r = lerp(C('#1d2435'), C('#7486a8'), smooth(.1, 1., n * .7 + .3 * vnoise(c.s * 8, c.t * 3, 2))[:, None])
    k = pat_cloud(c.x, c.y, .046, lw=.0009) * (band(c.t, .03, .20, .01) + band(c.t, .46, .60, .01) + band(c.t, .84, .97, .01))
    for q in (.012, .215, .445, .615, .825, .985):
        k = np.maximum(k, band(c.t, q - .0035, q + .0035, .0012))
    return lerp(r, C('#f2f6ff'), np.clip(k, 0, 1)[:, None]), np.where(k > .5, 1., .6)


@painter
def match(c):
    """slow match: grey cord, its end alive"""
    k = smooth(.80, .93, c.t)
    r = lerp(np.tile(C('#b9ab93'), (len(c.s), 1)), C('#ff7a22'), k[:, None])
    r = lerp(r, C('#ffd070'), (smooth(.93, 1., c.t))[:, None])
    return r * (1 - .25 * smooth(.5, 1., np.abs(((c.t * 26 + c.s) % 1) - .5) * 2) * (1 - k))[:, None], np.where(k > .3, .75, .1)


def chong():
    """a matchlock: the muzzle looks along +Y, its top along +Z, the right hand lies at the origin"""
    from characters.hojin import hj_claw, hj_plate                       # registers their painters
    SV = dict(col='#f2f6ff', dark='#6b7c9e')
    P = []
    ys = np.array([-.392, -.385, -.35, -.30, -.25, -.20, -.15, -.10, -.05, .0, .05, .10, .16, .30, .45, .60, .70, .715])
    zc = np.array([-.088, -.088, -.083, -.073, -.061, -.047, -.033, -.022, -.015, -.012, -.010, -.009, -.008, -.006, -.005, -.004, -.004, -.004])
    hh = np.array([.020, .037, .041, .042, .040, .034, .027, .0215, .0190, .0185, .0205, .0225, .0215, .0190, .0175, .0165, .0155, .008])
    ww = np.array([.010, .019, .021, .0215, .0205, .0190, .0175, .0165, .0160, .0160, .0175, .0190, .0185, .0170, .0160, .0150, .0142, .007])
    a = np.linspace(0, 2 * np.pi, 14, endpoint=False)
    R = np.stack([np.stack([np.sin(a) * w * (1 + .10 * np.abs(np.cos(a * 2))), np.full(14, y), z + np.cos(a) * h], 1) for y, z, h, w in zip(ys, zc, hh, ww)])
    P.append(orient_out(loft(R, True, 'stock', share='stk'), np.stack([0 * ys, ys, zc], 1)))
    a8 = np.linspace(0, 2 * np.pi, 8, endpoint=False) + np.pi / 8
    by = np.array([.000, .004, .03, .30, .60, .90, .955, .960])
    br = np.array([.0090, .0168, .0172, .0156, .0142, .0134, .0134, .0100])
    R = np.stack([np.stack([np.sin(a8) * r, np.full(8, y), .0185 + np.cos(a8) * r], 1) for y, r in zip(by + .03, br)])
    P.append(orient_out(loft(R, True, 'gunmetal'), np.stack([0 * by, by + .03, 0 * by + .0185], 1)))
    # the muzzle is a tiger's mouth: rings, four fangs, dark inside
    P.append(ringlathe([(.0140, 1.072), (.0205, 1.070), (.0235, 1.056), (.0215, 1.034), (.0250, 1.016), (.0225, .992), (.0165, .972), (.0145, .955)], 16, 'metal', lines=3, **SV).xform(t=(0, 0, .0185)))
    P.append(ringlathe([(0, 1.040), (.0120, 1.041), (.0138, 1.0715)], 12, 'plain', col='#0d1018').xform(t=(0, 0, .0185)))
    for i in range(4):
        q = np.pi / 4 + i * np.pi / 2
        d = np.array([np.sin(q), 0, np.cos(q)])
        o = np.array([0, 1.066, .0185]) + d * .0180
        P.append(tube(spline([o, o + d * .004 + [0, .014, 0], o - d * .003 + [0, .030, 0]], 6), np.array([.0054, .0050, .0040, .0027, .0015, .0004]), 6, paint='hj_claw', share='fng'))
    for sg in (-1, 1):                                                   # ears on the collar behind it
        P.append(extrude_poly([(-.010, 0), (.010, 0), (.006, .016), (0, .024), (-.006, .016)], .006, .2, paint='metal', share='ear', **SV).xform(R=rot([0, 0, 1], -sg * 38) @ rot([1, 0, 0], 20), t=(sg * .0155, .985, .034)))
    # bands that hold barrel and wood together
    for y, rz in ((.205, .0245), (.475, .0225), (.690, .0210)):
        b = np.stack([np.sin(a) * (.0205 if y < .3 else .0190), np.zeros(14), .0065 + np.cos(a) * (rz + .0065)], 1)
        R = np.stack([b * [k, 1, 1] + [0, y + d, (k - 1) * 0] for k, d in ((.96, .014), (1.06, .010), (1.06, -.010), (.96, -.014))])
        P.append(orient_out(loft(R, True, 'metal', share='bnd', lines=2, **SV), np.array([[0, y, .0065]])))
    # a sleeve of white fur for the left hand, tied with a crimson ribbon
    for i, y in enumerate(np.linspace(.335, .425, 5)):
        rn = np.random.RandomState(20 + i)
        b = np.array([np.stack([np.sin(a) * (.0235 + .0045 * rn.rand(14) + f), np.full(14, y + d), .0055 + np.cos(a) * (.0300 + .0045 * rn.rand(14) + f)], 1) for d, f in ((.016, -.008), (.007, .001), (-.007, .003), (-.018, -.006))])
        P.append(orient_out(loft(b, True, 'fur', share='fr%d' % (i % 2), col='#f7f9fd', deep='#a3aec8'), np.array([[0, y, .0055]])))
    b = np.stack([np.sin(a) * .0265, np.full(14, .300), .0055 + np.cos(a) * .0330], 1)
    P.append(tube(np.vstack([b, b[:1]]), .0058, 6, paint='rope', turns=34, col='#d8485a', dark='#7a1a2c', cap=False))
    for L, dx in ((.13, .006), (.10, -.004)):
        P.append(tas(np.array([.022 + dx, .300, -.010]), L, '#d8485a', '#7a1a2c', .0115))
    # cord round the grip
    P.append(ringlathe([(.0172, .030), (.0190, .026), (.0200, -.040), (.0184, -.046)], 14, 'cordwrap', col='#c22f40', dark='#6a1526', under='#e9edf6', n=9).xform(s=(1., 1., 1.18), t=(0, -.032, -.018)))
    # butt: silver cap with three ridges
    for k, (y, z) in enumerate(((-.366, -.085),)):
        R = np.stack([np.stack([np.sin(a) * w, np.full(14, yy), z + np.cos(a) * h], 1) for yy, w, h in ((-.404, .004, .012), (-.400, .018, .034), (-.385, .0225, .0405), (-.345, .0235, .0440), (-.335, .0215, .0420))])
        P.append(orient_out(loft(R, True, 'metal', lines=2, **SV), np.array([[0, -.37, z]])))
    # side plate with an amber eye, pan, serpentine holding the burning match, trigger and guard
    P.append(extrude_poly([(-.060, -.010), (-.050, .012), (.030, .016), (.066, .006), (.060, -.010), (.010, -.018)], .0060, .14, paint='metal', **SV).xform(R=rot([0, 1, 0], 90) @ rot([0, 0, 1], 90), t=(.0195, .060, -.002)))
    P.append(sphere((.0235, .046, -.001), .0080, 12, 8, 'ember_gem', (.7, 1, 1), col='#ffd27a', dark='#c25a1a'))
    P.append(extrude_poly([(-.016, -.009), (.016, -.009), (.020, .008), (-.020, .008)], .020, .2, paint='metal', **SV).xform(R=rot([0, 1, 0], 90) @ rot([0, 0, 1], 90), t=(.026, .100, .017)))
    q = spline([(.0285, .018, -.004), (.0300, .034, .016), (.0300, .018, .036), (.0300, .030, .056), (.0300, .060, .060), (.0300, .080, .048)], 16)
    P.append(tube(q, interp(np.linspace(0, 1, 16), [(0, .0058), (.3, .0050), (.7, .0044), (1, .0052)]), 7, paint='metal', **SV))
    P.append(tube(spline([q[-1] + [0, -.024, .010], q[-1] + [0, -.006, .002], q[-1] + [0, .012, -.012]], 10), .0042, 6, paint='match'))
    P.append(tube(spline([q[-1] + [0, -.024, .010], (.034, .010, .050), (.030, -.060, .030), (.022, -.110, .004), (.0185, -.140, -.020)], 20), .0036, 5, paint='rope', turns=40, col='#cfc2a8', dark='#7d6a50'))
    P.append(tube(spline([(0, .060, -.028), (0, .052, -.050), (0, .020, -.060), (0, -.012, -.050), (0, -.024, -.034)], 14), .0036, 6, paint='metal', **SV))
    P.append(tube(spline([(0, .018, -.026), (0, .012, -.040), (0, .018, -.052)], 7), .0030, 6, paint='metal', **SV))
    # sights, ramrod
    P.append(extrude_poly([(-.006, 0), (.006, 0), (.0025, .012), (-.0025, .012)], .012, .2, paint='metal', **SV).xform(R=rot([1, 0, 0], 90), t=(0, .170, .033)))
    P.append(tube([(0, .17, -.0285), (0, .80, -.0200)], .0042, 7, paint='bamboo', n=5))
    P.append(tube([(0, .80, -.0200), (0, .835, -.0195)], .0062, 8, paint='metal', **SV))
    return P


def gawi():
    """the silver scissors of the young king: they cut the wind"""
    SV = dict(col='#f0f5ff', dark='#66789f')
    P = []
    for sg in (1, -1):
        R = rot([0, 0, 1], -9. * sg)
        q = np.array([(-.0020, -.012), (.0085, -.012), (.0120, .008), (.0136, .034), (.0118, .075), (.0074, .115), (.0004, .153), (-.0020, .150)]) * [sg, 1]
        P.append(extrude_poly(q, .0036, .14, paint='metal', **SV).xform(R=R, t=[0, 0, .0021 * sg]))
        a = np.radians(np.linspace(62, 62 + 352, 20))
        lp = np.c_[-.037 + .027 * np.cos(a), -.080 + .038 * np.sin(a)]
        h = np.vstack([[(0., -.004), (-.0060, -.018), (-.0150, -.034)], lp]) * [sg, 1]
        P.append(tube(spline(np.c_[h, np.zeros(len(h))], 60), .0038, 8, paint='metal', **SV).xform(R=R, t=[0, 0, .0021 * sg]))
    P.append(ringlathe([(.0001, .0052), (.0052, .0046), (.0066, .0), (.0052, -.0046), (.0001, -.0052)], 14, 'metal', col='#ffd88a', dark='#8a5a1c').xform(R=rot([1, 0, 0], 90)))
    return P


LATER = dict(jaksal=jaksal, chong=chong, gawi=gawi)
ALL = dict(hwando=hwando, scabbard=scabbard, woldo=woldo, gakgung=gakgung, bowstring=bowstring, arrow=arrow, mallet=mallet, brush=brush, kite=kite)


def bake_ao(m_all, rays=20, dist=.12):
    from mathutils import Vector
    v = np.vstack([m.v for m in m_all])
    o = np.cumsum([0] + [len(m.v) for m in m_all])
    f = np.vstack([m.f + k for m, k in zip(m_all, o)])
    n = np.vstack([m.n for m in m_all])
    t = Bvh(v, f).t
    k = np.arange(rays)
    phi, ct = k * 2.399963, np.sqrt(1 - (k + .5) / rays)
    st = np.sqrt(1 - ct ** 2)
    loc = np.stack([np.cos(phi) * st, np.sin(phi) * st, ct], 1)
    out = np.zeros(len(v))
    for i in range(len(v)):
        N = n[i]
        a = np.array([0, 1, 0.]) if abs(N[1]) < .9 else np.array([1., 0, 0])
        B = nz(np.cross(a, N))
        D = loc @ np.stack([B, np.cross(N, B), N])
        p = Vector(v[i] + N * .003)
        s = 0
        for d in D:
            h = t.ray_cast(p, Vector(d), dist)
            if h[0] is not None:
                s += 1 - h[3] / dist * .75
        out[i] = 1 - s / rays
    for m, a, b in zip(m_all, o[:-1], o[1:]):
        m.ao = out[a:b]


def one(out, name, size=1024, density=1700):
    """a later weapon in files of its own"""
    import importlib
    ps = LATER[name]()
    for m in ps:
        m.normals()
    bake_ao(ps)
    for m in ps:
        m.dim = getattr(m, 'dim_force', None) or paint.mesh_dim(m)
    k = paint.pack(ps, size, size, density)
    img, _ = paint.render(ps, size, size)
    paint.save_rgba(img, f'{out}/{name}.png')
    w = Writer()
    m = concat(ps)
    ao = np.concatenate([p.ao for p in ps])
    c = np.stack([ao, np.full(len(ao), .55), np.zeros(len(ao)), np.ones(len(ao))], 1)
    d = dict(v=m.v, n=np.vstack([p.n for p in ps]), uv=np.vstack([p.uv for p in ps]), f=m.f, c=c)
    w.j['scenes'][0]['nodes'] = [w.node(name=name, mesh=w.mesh(name, [w.primitive(d, w.material(name))], None))]
    w.save(f'{out}/{name}.glb')
    print(name, 'tris', len(m.f), 'atlas scale', round(k, 2))


def main(out):
    os.makedirs(out, exist_ok=True)
    allp, groups = [], {}
    for name, fn in ALL.items():
        ps = fn()
        for m in ps:
            m.normals()
            if m.share:
                m.share = name + m.share if m.share not in ('f2',) else m.share
        bake_ao(ps)
        groups[name] = ps
        allp += ps
    for m in allp:
        m.dim = getattr(m, 'dim_force', None) or paint.mesh_dim(m)
    k = paint.pack(allp, 2048, 2048, 1500)
    img, _ = paint.render(allp, 2048, 2048)
    paint.save_rgba(img, f'{out}/weapons.png')
    w = Writer()
    nodes = []
    mat = w.material('weapons')
    for name, ps in groups.items():
        m = concat(ps)
        uv = np.vstack([p.uv for p in ps])
        ao = np.concatenate([p.ao for p in ps])
        c = np.stack([ao, np.full(len(ao), .55), np.zeros(len(ao)), np.ones(len(ao))], 1)
        d = dict(v=m.v, n=np.vstack([p.n for p in ps]), uv=uv, f=m.f, c=c)
        nodes.append(w.node(name=name, mesh=w.mesh(name, [w.primitive(d, mat)], None)))
        print(name, len(m.f))
    w.j['scenes'][0]['nodes'] = nodes
    w.save(f'{out}/weapons.glb')
    print('atlas scale', round(k, 2))


if __name__ == '__main__':
    if len(sys.argv) > 2:
        for n_ in sys.argv[2].split(','):
            one(sys.argv[1], n_, 512 if n_ == 'gawi' else 1024)
    else:
        main(sys.argv[1])
