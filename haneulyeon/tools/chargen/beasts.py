"""The creatures of the second land: crab soldier, straw ghost, fire stone, the little stone child and his grandfather."""
import os
import sys
import numpy as np
from paint import (painter, C, over, band, gild, shade_ao, pat_dots, pat_cloud, pat_fret, vnoise, fbm, ridge, aa, lerp, smooth, metal)
from mesh import *
from sdf import *
from critters import FakeBase, Critter, rock, write_prop
from characters.common import rope, lamellar, fur_ring, ember_gem, jade_gem


def tri(c, k=1.):
    """two coordinates on any face of a stone: the plane is picked from the normal"""
    i = np.abs(c.n).argmax(1)
    p = c.p * k
    return np.where(i == 0, p[:, 2], p[:, 0]) + i * 13.7, np.where(i == 1, p[:, 2], p[:, 1]) + i * 7.1


def cells(x, y, seed=0):
    """distance to the nearest of scattered points and a random number of that point"""
    xi, yi = np.floor(x), np.floor(y)
    best, rid = np.full(len(x), 9.), np.zeros(len(x))

    def h(a, b, s):
        return np.abs(np.sin(a * 127.1 + b * 311.7 + s * 74.7 + seed * 19.3) * 43758.5453) % 1
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            a, b = xi + dx, yi + dy
            d = np.hypot(a + h(a, b, 1) - x, b + h(a, b, 2) - y)
            k = d < best
            best = np.where(k, d, best)
            rid = np.where(k, h(a, b, 3), rid)
    return best, rid


def _h3(i, j, k, s):
    return np.abs(np.sin(i * 127.1 + j * 311.7 + k * 74.7 + s * 19.3) * 43758.5453) % 1


def vn3(p, k=1., seed=0):
    """smooth noise in space: no seams anywhere on a stone"""
    q = p * k
    i = np.floor(q)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = 0.
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
                out = out + w * _h3(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c, seed)
    return out


def fbm3(p, k=1., oct=4, seed=0):
    r, a, n = 0., .5, 0.
    for o in range(oct):
        r = r + a * vn3(p, k * 2.03 ** o, seed + o * 7)
        n += a
        a *= .5
    return r / n


def ridge3(p, k=1., oct=3, seed=0):
    return 1 - np.abs(fbm3(p, k, oct, seed) - .5) * 2


def cells3(p, k, seed=0):
    q = p * k
    i = np.floor(q)
    best, rid = np.full(len(q), 9.), np.zeros(len(q))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                x, y, z = i[:, 0] + a, i[:, 1] + b, i[:, 2] + c
                d = np.sqrt((x + _h3(x, y, z, seed + 1) - q[:, 0]) ** 2 + (y + _h3(x, y, z, seed + 2) - q[:, 1]) ** 2 + (z + _h3(x, y, z, seed + 3) - q[:, 2]) ** 2)
                k_ = d < best
                best = np.where(k_, d, best)
                rid = np.where(k_, _h3(x, y, z, seed + 4), rid)
    return best, rid


def crack3(p, k, seed=0):
    """how far a point lies from the joint between two cells of a cooled crust"""
    q = p * k
    i = np.floor(q)
    d1, d2 = np.full(len(q), 9.), np.full(len(q), 9.)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                x, y, z = i[:, 0] + a, i[:, 1] + b, i[:, 2] + c
                d = np.sqrt((x + _h3(x, y, z, seed + 1) - q[:, 0]) ** 2 + (y + _h3(x, y, z, seed + 2) - q[:, 1]) ** 2 + (z + _h3(x, y, z, seed + 3) - q[:, 2]) ** 2)
                d2 = np.where(d < d1, d1, np.minimum(d2, d))
                d1 = np.minimum(d1, d)
    return d2 - d1


def basalt_rgb(c, col='#6f747e', deep='#343843', light='#a9adb4', moss='#7f9a4a', pore=46., mossy=.8, blotch=.30, hole=.55, many=.55):
    """lava stone: full of small holes, worn pale here and there, moss on top"""
    p = c.p
    f = fbm3(p, pore * .11, 4, 4)
    r = lerp(np.tile(C(deep), (len(p), 1)), C(col), smooth(.30, .66, f)[:, None])
    r = over(r, light, smooth(.52, .74, fbm3(p, pore * .21, 3, 8)) * blotch)
    for k, q, s in ((pore, .42, 1), (pore * .52, .40, 2)):
        d, i = cells3(p, k, s)
        rr = q * (.35 + .65 * (i - 1 + many) / many)
        on = i > 1 - many
        r = r * (1 - hole * smooth(rr, rr * .5, d) * on)[:, None]
        r = over(r, light, band(d, rr * 1.05, rr * 1.45, .06) * on * .28)
    if mossy:
        mo = smooth(.45, .95, c.n[:, 1] + .9 * (fbm3(p, pore * .13, 3, 6) - .5)) * mossy
        r = lerp(r, C(moss) * (.66 + .62 * vn3(p, pore * 1.3, 3))[:, None], mo[:, None])
    return r


# =================================================================== crab soldier
@painter
def b2_chitin(c, col='#d5502c', deep='#7a1c26', pale='#ffdfae', seed=1):
    f = fbm3(c.p, 6, 4, seed)
    r = lerp(np.tile(C(deep), (len(f), 1)), C(col), smooth(.22, .58, f)[:, None])
    r = lerp(r, C('#ff9a55'), (smooth(.35, .95, c.n[:, 1]) * .45)[:, None])
    r = lerp(r, C(pale), (smooth(-.30, -.90, c.n[:, 1]) * .75)[:, None])
    d, i = cells3(c.p, 22, seed)
    r = over(r, pale, smooth(.30 * i, .20 * i, d) * .75 * (i > .45))
    r = over(r, deep, band(d, .30 * i, .42 * i, .03) * .45 * (i > .45))
    return shade_ao(c, r, .5), .33


@painter
def b2_leg(c, col='#d5502c', deep='#7a1c26', pale='#ffdfae', tip=False):
    t = c.t
    u, v = tri(c)
    r = lerp(np.tile(C(col), (len(t), 1)), C('#ff9a55'), (smooth(.2, .9, c.n[:, 1]) * .5)[:, None])
    r = lerp(r, C(deep), (smooth(.12, .0, t) * .8 + smooth(.86, 1., t) * (.35 if tip else .8))[:, None])
    r = lerp(r, C(pale), (smooth(-.2, -.9, c.n[:, 1]) * .55)[:, None])
    d, i = cells(u * 30, v * 30, 4)
    r = over(r, pale, smooth(.26 * i, .18 * i, d) * .7 * (i > .5))
    if tip:
        r = lerp(r, C(pale), (band(t, .55, .70, .05) * .8)[:, None])
        r = lerp(r, C('#2b2230'), smooth(.80, .92, t)[:, None])
    return shade_ao(c, r, .45), np.where(tip & (t > .85), .2, .33)


@painter
def b2_back(c):
    """the shell: a piece of lava shore grown over the armour"""
    x, y, z = c.p.T
    r = basalt_rgb(c, '#56617a', '#262c3e', '#93a4b6', '#5f9a86', 34., .55, .4, .6, .6)
    ch, _ = b2_chitin(c)
    k = smooth(.655, .585, y + .045 * (fbm(x * 12, z * 12, 3, 5) - .5) * 2)
    r = lerp(r, ch, k[:, None])
    return r, np.where(k > .5, .33, .05)


@painter
def b2_shield(c, cx=0., cy=0.):
    """the great claw grows into the face of a guardian"""
    r, _ = b2_chitin(c, seed=3)
    x, y, z = c.p[:, 0] - cx, c.p[:, 1] - cy, c.p[:, 2]
    ax = np.abs(x)
    f = smooth(.1, -.35, c.n[:, 2])
    m = np.full(len(x), .33)
    # scrolls of cloud round the face, pale rim
    w = np.hypot(x / .28, (y - .27) / .318)
    r = lerp(r, C('#5c1422'), (smooth(.50, .72, w) * smooth(1., .9, w) * f * .55)[:, None])
    for (px, py, rr) in ((.205, .205, .050), (.215, .345, .046), (.15, .505, .050)):
        q = np.hypot(ax - px, y - py)
        a = np.arctan2(y - py, ax - px)
        sp = np.abs(((q / rr * 1.6 - a / (2 * np.pi)) % 1) - .5)
        r = over(r, '#ffe3b0', aa(.5 - sp - .16, .04) * aa(q - rr, .004) * f * .9)
    # eyes
    ey, ex = y - .352, ax - .105
    q = np.hypot(ex, ey)
    r = over(r, '#2a0c14', aa(q - .060, .005) * f)
    e = aa(q - .040, .003) * f
    r = over(r, '#fff3c0', e)
    r = over(r, '#ffb02e', aa(q - .030, .003) * f)
    r = over(r, '#200a0e', aa(np.hypot((ex + .006) / .62, ey) - .019, .003) * f)
    r = over(r, '#ffffff', aa(np.hypot(ex + .012, ey - .016) - .007, .002) * f)
    m = np.where(e > .5, .2, m)
    # brows, nose, grin full of teeth
    by = y - np.interp(ax, [.03, .11, .20], [.400, .455, .430])
    r = over(r, '#f2cf7c', aa(np.abs(by) - .020 * smooth(.235, .10, ax), .005) * (ax > .015) * (ax < .235) * f)
    r = over(r, '#8f1f2a', aa(np.hypot(ax - .030, y - .292) - .012, .003) * f)
    my = np.interp(ax, [0, .10, .18], [.168, .180, .222])
    hh = .036 * np.sqrt(np.clip(1 - (ax / .195) ** 2, 0, 1))
    mo = aa(np.abs(y - my) - hh, .003) * f * (ax < .195)
    r = over(r, '#3a0a16', mo)
    tq = np.abs(((ax / .040 + .5) % 1) - .5)
    up = (y > my)
    th = mo * aa((tq - .46) * .04, .002) * np.where(up, aa(my + .006 - y + 0 * y, .002), aa(y - my + .006, .002))
    fang = mo * aa(np.abs(ax - .100) - .020 * np.clip((y - my + hh) / (2 * hh + 1e-6), 0, 1), .002)
    r = over(r, '#fff6e0', np.maximum(th, fang))
    r = over(r, '#f2cf7c', band(np.abs(y - my) - hh, .002, .011, .002) * (ax < .205) * f * .9)
    return r, m


@painter
def b2_eye(c, iris='#ffd24a', c0=(0, 0, 0), r0=.05):
    q = (c.p - np.array(c0)) / r0
    d = np.hypot(q[:, 0], q[:, 1] + .05)
    f = q[:, 2] < 0
    r = np.tile(C('#1a0d18'), (len(d), 1))
    r = over(r, iris, aa(d - .78, .05) * f)
    r = over(r, '#fff6cf', aa(d - .78, .05) * f * smooth(.1, -.7, q[:, 1]) * .7)
    r = over(r, '#22060c', aa(np.hypot(q[:, 0] / .42, q[:, 1] + .05) - .62, .05) * f)
    r = over(r, '#ffffff', aa(np.hypot(q[:, 0] + .28, q[:, 1] - .34) - .17, .04) * f)
    return r, np.where((d < .78) & f, .75, .2)


@painter
def b2_helm(c, col='#33446e', dark='#171d33'):
    s, t = c.s, c.t
    r = lerp(np.tile(C(dark), (len(s), 1)), C(col), smooth(1., .15, t)[:, None])
    r = over(r, '#8fa4d0', smooth(.62, .95, np.cos((s - .5) * 2 * np.pi)) * smooth(.9, .3, t) * .30)
    q = np.abs(((s * 8) % 1) - .5)
    g = aa(.5 - q - .055, .012) * (t > .12)
    d = np.hypot((((s * 8 + .5) % 1) - .5) * .9, ((t * 4.2) % 1) - .5)
    g = np.maximum(g, aa(d - .09, .02) * (t > .2) * (t < .85))
    g = np.maximum(g, band(t, .86, 1.01, .006))
    r, _ = gild(shade_ao(c, r, .45), c, g)
    rv = aa(np.hypot((((s * 26) % 1) - .5) * .8, (t - .93) * 9) - .30, .05)
    return over(r, '#7a4a1c', rv * .8), np.where(g > .5, 1., .22)


@painter
def b2_flap(c, col='#8f2434', deep='#4a1020'):
    """quilted neck guard with brass studs"""
    r = lerp(np.tile(C(col), (len(c.s), 1)), C(deep), (smooth(.2, 1., c.t) * .6)[:, None])
    w = .034
    u, v = c.x / w, c.y / w
    d = np.hypot((u % 1) - .5, (v % 1) - .5) * w
    r = r * (1 - .25 * smooth(.38, .5, np.maximum(np.abs((u % 1) - .5), np.abs((v % 1) - .5))))[:, None]
    g = aa(d - .0078, .001)
    e = np.minimum(np.minimum(c.y, c.dim[1] - c.y), np.minimum(c.x, c.dim[0] - c.x))
    g = np.maximum(g, smooth(.0085, .0075, e))
    return gild(shade_ao(c, r, .45), c, g)[0], np.where(g > .5, 1., .1)


@painter
def b2_coral(c, col='#ff7f78', tip='#ffe6d2'):
    r = lerp(np.tile(C(col) * .72, (len(c.t), 1)), C(col), smooth(0, .4, c.t)[:, None])
    r = lerp(r, C(tip), smooth(.6, 1., c.t)[:, None])
    d, i = cells(c.x * 190, c.y * 190, 3)
    return over(r, tip, smooth(.3, .2, d) * .6), 0.


@painter
def b2_barn(c):
    r = np.tile(C('#d9d0bd'), (len(c.s), 1)) * (1 - .35 * smooth(.25, .5, np.abs(((c.s * 7) % 1) - .5)))[:, None]
    r = lerp(C('#3a2f33'), r, smooth(.18, .34, c.t)[:, None])
    return shade_ao(c, r, .5), 0.


@painter
def b2_plume(c, col='#b81f33', tip='#ff8a5e'):
    r = lerp(np.tile(C(col) * .8, (len(c.t), 1)), C(tip), smooth(.35, 1., c.t)[:, None])
    q = ridge(c.s * 9, c.t * 1.3, 3, 4)
    return r * (1 - .35 * smooth(.68, .96, q))[:, None], .5


def frame_to(n, up=(0, 1, 0)):
    """matrix whose y axis points along n"""
    n = nz(np.asarray(n, float))
    a = nz(np.cross(n, np.asarray([0, 0, 1.] if abs(n[2]) < .9 else [1., 0, 0])))
    return np.stack([a, n, np.cross(a, n)], 1)


def coral(p, n, h, seed, **kw):
    """a little tree of coral"""
    rng, out = np.random.RandomState(seed), []

    def grow(q, d, L, r, k):
        e = q + d * L
        out.append(tube(spline([q, q + d * L * .5 + rng.normal(size=3) * L * .08, e], 4), np.array([r, r * .9, r * .8, r * .62 if k else r * .5]), 5, paint='b2_coral', share='coral', **kw))
        if k:
            for _ in range(2 if k == 1 else 3):
                grow(e - d * L * .12, nz(d + rng.normal(size=3) * .55), L * .72, r * .68, k - 1)
    grow(np.asarray(p, float), nz(np.asarray(n, float)), h * .42, h * .085, 2)
    return out


def crab(out):
    W, Ws = np.array([.56, .47, -.64]), np.array([-.60, .50, -.64])
    hip = [(.38, .50, -.02), (.40, .50, .15), (.34, .50, .31)]
    knee = [(.80, .80, -.12), (.84, .82, .20), (.70, .78, .52)]
    foot = [(1.04, .0, -.20), (1.10, .0, .26), (.92, .0, .74)]
    b = [('Trunk', None, (0, .56, .04)), ('EyeL', 'Trunk', (-.155, .69, -.31)), ('EyeR', 'Trunk', (.155, .69, -.31)), ('Helm', 'Trunk', (0, .80, .0)), ('Plume', 'Helm', (0, 1.225, .0)), ('Plume2', 'Plume', (0, 1.25, .17)),
         ('MouthL', 'Trunk', (-.06, .505, -.37)), ('MouthR', 'Trunk', (.06, .505, -.37)),
         ('BigA', 'Trunk', (.36, .54, -.16)), ('BigB', 'BigA', (.70, .49, -.38)), ('BigC', 'BigB', tuple(W)), ('BigD', 'BigC', tuple(W + [-.13, .47, 0])),
         ('SmallA', 'Trunk', (-.36, .54, -.16)), ('SmallB', 'SmallA', (-.70, .55, -.38)), ('SmallC', 'SmallB', tuple(Ws)), ('SmallD', 'SmallC', tuple(Ws + [.02, .05, -.18]))]
    for S, sg in (('L', -1), ('R', 1)):
        for i in range(3):
            b += [(f'{S}{i}a', 'Trunk', np.array(hip[i]) * [sg, 1, 1]), (f'{S}{i}b', f'{S}{i}a', np.array(knee[i]) * [sg, 1, 1])]
    k = Critter('crab', FakeBase(b))
    ab = lambda p: np.abs(p[:, 0:1]) * [1, 0, 0] + p * [0, 1, 1]

    def shell(p):
        q = ab(p)
        d = sph(p, (0, .56, .06), .44, (1.10, .60, 1.00))
        d = -su(-d, p[:, 1] - .455, .05)                                # flat below
        for i, (x, z) in enumerate(((.40, -.20), (.465, -.02), (.46, .17), (.37, .34))):
            d = su(d, cap(q, (x * .9, .57, z * .9), (x * 1.24, .635, z * 1.28), .062, .006), .035)
        d = su(d, sph(p, (0, .57, .47), .07, (1, .7, 1.2)), .05)
        d = su(d, sph(q, (.16, .71, -.27), .085, (1.1, .8, .9)), .05)   # brow over the eyes
        for x, z, r in ((.17, .10, .085), (.10, .30, .07), (.28, .24, .06), (.30, -.05, .06)):
            d = su(d, sph(q, (x, .775 - .32 * x * x - .30 * max(z, 0) ** 2, z), r, (1.1, .6, 1.1)), .04)
        d = ss(d, sph(p, (0, .50, -.41), .105, (1.7, .75, .7)), .03)     # mouth hollow
        return d + .010 * (fbm(p[:, 0] * 14 + p[:, 1] * 6, p[:, 2] * 14, 3, 2) - .5)
    k.add(mesh_sdf(shell, (-.68, .38, -.52), (.68, .96, .66), .0165, 2900, 'b2_back'), 'Trunk')
    k.add(mesh_sdf(lambda p: su(sph(p, (0, .46, .05), .36, (1.05, .42, 1.05)), sph(p, (0, .46, -.28), .13, (1.5, .6, .8)), .05), (-.45, .28, -.45), (.45, .63, .48), .03, 420, 'b2_chitin', col='#f2b98a', deep='#a8483a', seed=5), 'Trunk')
    # lamellar skirt around the shell
    a = np.linspace(-np.pi * .80, np.pi * .80, 41)                      # open in front, 0 = back
    R = np.stack([np.stack([np.sin(a) * (.475 + e), np.full(41, y) - .02 * np.cos(a * 9) * (i == 2), .06 + np.cos(a) * (.445 + e)], 1) for i, (y, e) in enumerate(((.560, .012), (.47, .045), (.365, .062)))])
    sk = orient_out(loft(R, False, 'lamellar', col='#2f4066', dark='#151a2c', trim='#e9b85e', cord='#d8404a', nx=26, ny=3, size=(620, 90)), np.array([[0, y, .06] for y in (.35, .45, .56)]))
    sk.normals()
    k.add(sk, 'Trunk')
    ln = sk.copy()
    ln.f, ln.n, ln.v, ln.outline, ln.paint, ln.kw, ln.size = ln.f[:, ::-1], -sk.n, ln.v - sk.n * .008, ln.outline * 0 - 1, 'plain', dict(col='#2a1822'), (32, 16)
    k.add(ln, 'Trunk')
    # helmet with plume and neck guards
    Ht = rot([1, 0, 0], 7)
    hp = lambda q: np.asarray(q, float) @ Ht.T + [0, .775, .015]
    hl = [orient_out(lathe([(0, .392), (.010, .390), (.017, .345), (.034, .332), (.030, .315), (.060, .300), (.122, .245), (.172, .155), (.200, .060), (.212, .010), (.226, .004), (.226, -.018), (.205, -.016)], 24, 'b2_helm'), np.array([[0, y, 0] for y in np.linspace(0, .33, 9)]))]
    a = np.linspace(-.95, .95, 13)
    vis = loft(np.array([np.stack([np.sin(a) * r * 1.02, np.full(13, y) - .018 * np.abs(a) ** 2, -np.cos(a) * r], 1) for r, y in ((.208, .006), (.255, -.004), (.292, -.026), (.296, -.034), (.25, -.016), (.205, -.010))]), False, 'b2_helm')
    fn = np.cross(vis.v[vis.f[:, 1]] - vis.v[vis.f[:, 0]], vis.v[vis.f[:, 2]] - vis.v[vis.f[:, 0]])
    if fn[:48, 1].sum() < 0:
        vis.f = vis.f[:, ::-1]
    hl.append(vis)
    hl.append(extrude_poly(np.array([(0, .105), (.040, .075), (.052, .02), (.030, -.030), (0, -.045), (-.030, -.030), (-.052, .02), (-.040, .075)]), .022, .3, 'metal', lines=1).xform(R=rot([1, 0, 0], 16), t=(0, .070, -.205)))
    hl.append(sphere((0, .085, -.222), .024, 12, 8, 'jade_gem', (1, 1.2, .7)))
    for an in (0., 1.05, -1.05, 2.0, -2.0):
        o = np.array([np.sin(an), 0, np.cos(an)])
        P = np.array([o * .212 + [0, -.006, 0], o * .250 + [0, -.060, 0], o * .262 + [0, -.120, 0], o * .256 + [0, -.172, 0]])
        hl.append(ribbon(P, o, .165 if abs(an) < 1.5 else .11, .007, 'b2_flap', cross=3, bulge=.012, size=(110, 120), share='flap' + str(int(abs(an) > 1.5))))
    for m in hl:
        m.v = hp(m.v)
        k.add(m, 'Helm')
    rng = np.random.RandomState(3)
    top = hp((0, .385, 0))
    for i in range(13):
        an = (i - 6) / 6 * 1.0
        L = rng.uniform(.34, .50)
        d = np.array([np.sin(an) * .55, 0, np.cos(an) * .8 + .2])
        P = spline([top, top + d * .07 + [0, .085 + .03 * np.cos(an), 0], top + d * L * .55 + [0, .065, 0], top + d * L * .85 + [0, -.07, 0], top + d * L + [0, -.20 - .05 * (i % 3), 0]], 8)
        m = tube(P, np.array([.010, .020, .028, .030, .027, .020, .012, .001]), 5, flat=.45, paint='b2_plume', share='plm')
        z = m.v[:, 2] - top[2]
        m.W = np.zeros((len(m.v), len(k.rig.names)))
        w = smooth(.06, .26, z)
        m.W[:, k.rig.id('Plume')] = 1 - w
        m.W[:, k.rig.id('Plume2')] = w
        k.add(m)
    k.add(sphere(top, .026, 10, 7, 'metal'), 'Helm')
    # eyes on stalks with heavy lids
    for S, sg in (('L', -1), ('R', 1)):
        e = np.array([sg * .200, .925, -.415])
        k.add(tube(spline([(sg * .150, .685, -.305), (sg * .165, .80, -.355), e], 6), np.array([.046, .038, .032, .031, .034, .038]), 8, paint='b2_leg', share='stalk'), 'Eye' + S)
        k.add(sphere(e, .060, 14, 10, 'b2_eye', c0=tuple(e), r0=.060), 'Eye' + S)
        lid = sphere((0, 0, 0), .069, 14, 10, 'b2_chitin')
        lid.v = lid.v @ rot([1, 0, 0], 12).T
        nl = nz(np.array([-sg * .42, 1., .30]))
        lid = clip(lid, lambda v: v @ nl - .010)
        lid.v = lid.v + e
        k.add(lid, 'Eye' + S)
        k.add(mesh_sdf(lambda p: su(cap(p * [sg, 1, 1], (.062, .520, -.37), (.080, .375, -.455), .052, .026), cap(p * [sg, 1, 1], (.120, .515, -.35), (.150, .40, -.42), .034, .012), .02), (min(0, sg * .2), .33, -.51), (max(0, sg * .2), .59, -.29), .0125, 210, 'b2_chitin', col='#f0a070', deep='#a03c34', seed=6), 'Mouth' + S)
        # feelers
        k.add(tube(spline([(sg * .07, .62, -.36), (sg * .13, .68, -.50), (sg * .25, .66, -.66), (sg * .33, .56, -.72)], 7), np.linspace(.011, .002, 7), 4, paint='b2_leg', share='feel'), 'Mouth' + S)
        for i in range(3):
            h, kn, ft = (np.array(q[i]) * [sg, 1, 1] for q in (hip, knee, foot))
            d = nz(kn - h)
            up = nz(np.cross(d, [0, 0, 1]))
            P = spline([h - d * .05, h + (kn - h) * .5 + [0, .035, 0], kn], 6)
            k.add(tube(P, np.array([.050, .072, .080, .074, .064, .060]), 7, up=up, flat=.72, paint='b2_leg', share='upl'), f'{S}{i}a')
            k.add(sphere(kn, .066, 8, 6, 'b2_chitin', share='knee'), f'{S}{i}a')
            P = spline([kn, kn + (ft - kn) * .38 + np.array([sg * .07, .02, 0]), kn + (ft - kn) * .8 + np.array([sg * .035, 0, 0]), ft], 8)
            k.add(tube(P, np.array([.050, .062, .060, .050, .038, .026, .014, .002]), 7, up=up, flat=.66, paint='b2_leg', tip=True, share='lol'), f'{S}{i}b')
            k.add(tube([kn + [sg * .03, .03, 0], kn + [sg * .075, .115, 0]], np.array([.022, .001]), 5, paint='b2_leg', tip=True, share='thorn'), f'{S}{i}a')
    # arms
    h = {n: k.rig.head[i] for i, n in enumerate(k.rig.names)}
    for A, rr in (('Big', 1.25), ('Small', .92)):
        sg = 1 if A == 'Big' else -1
        a0, a1, a2 = h[A + 'A'], h[A + 'B'], h[A + 'C']
        d = nz(a1 - a0)
        k.add(tube(spline([a0 - d * .07, (a0 + a1) / 2 + [0, .02, 0], a1], 6), np.array([.062, .082, .090, .088, .080, .070]) * rr, 8, paint='b2_leg', share='arm'), A + 'A')
        k.add(sphere(a1, .084 * rr, 10, 7, 'b2_chitin', share='elb'), A + 'A')
        k.add(tube(spline([a1, (a1 + a2) / 2 + [sg * .03, .01, 0], a2], 6), np.array([.060, .084, .092, .088, .074, .060]) * rr, 8, paint='b2_leg', share='arm'), A + 'B')
        # shoulder guard: three rows of plates over the upper arm
        P = spline([a0 + d * .02, a1 - d * .02], 5)
        m = tube(P, np.array([.118, .128, .130, .124, .112]) * rr, 12, up=(0, 1, 0), flat=1., cap=False, paint='lamellar', col='#2f4066', dark='#151a2c', trim='#e9b85e', cord='#d8404a', nx=12, ny=4, size=(330, 130), share='pauld' + A)
        q = clip(m, lambda v: v[:, 1] - np.interp(np.abs(v[:, 0]), [.36, .72], [a0[1] - .035, a1[1] - .035]))
        q.normals()
        k.add(q, A + 'A')
        ln = q.copy()
        ln.f, ln.n, ln.v, ln.outline, ln.paint, ln.kw, ln.size, ln.share = ln.f[:, ::-1], -q.n, ln.v - q.n * .007, ln.outline * 0 - 1, 'plain', dict(col='#2a1822'), (24, 24), None
        k.add(ln, A + 'A')

    def big(p):
        q = p - W
        m = ab(q)
        d = sph(q, (0, .27, -.005), .30, (.94, 1.06, .44))
        d = su(d, curve(q, [(.13, .46, 0), (.275, .64, -.005), (.270, .83, -.015), (.13, .985, -.03)], (.110, .090, .056, .008)), .05)
        for y, x in ((.60, .175), (.685, .195), (.765, .205)):
            d = su(d, sph(q, (x, y, -.01), .030), .012)
        d = su(d, sph(q, (0, .01, .02), .088), .05)
        for an in (-70, -95, -120, 200, 225):                               # thorns on the rim
            o = np.array([np.cos(np.radians(an)), np.sin(np.radians(an)), 0])
            c0 = np.array([0, .27, 0]) + o * [.262, .300, 0]
            d = su(d, cap(q, c0, c0 + o * .075, .032, .005), .02)
        d = su(d, curve(m, [(.030, .400, -.128), (.11, .455, -.122), (.205, .430, -.088)], (.024, .034, .012)), .018)
        d = ss(d, sph(m, (.105, .352, -.152), .050, (1.15, 1., .8)), .014)
        d = su(d, sph(m, (.105, .352, -.112), .038), .006)
        d = su(d, sph(q, (0, .298, -.128), .040, (1.35, .85, 1.)), .02)
        d = ss(d, curve(m, [(0, .168, -.150), (.10, .180, -.138), (.18, .222, -.100)], (.030, .028, .010)), .01)
        return d

    def thumb(p):
        q = p - W
        d = curve(q, [(-.10, .43, .005), (-.27, .61, -.005), (-.265, .79, -.015), (-.135, .935, -.03)], (.088, .084, .052, .007))
        for y, x in ((.60, -.185), (.685, -.205), (.755, -.200)):
            d = su(d, sph(q, (x, y, -.01), .028), .012)
        return d
    k.add(mesh_sdf(big, W + [-.40, -.12, -.24], W + [.42, 1.03, .18], .0115, 2300, 'b2_shield', cx=W[0], cy=W[1]), 'BigC')
    k.add(mesh_sdf(thumb, W + [-.42, .30, -.14], W + [.04, .98, .14], .0125, 420, 'b2_chitin', seed=4), 'BigD')
    k.add(mesh_sdf(lambda p: su(su(sph(p - Ws, (.01, .01, -.13), .135, (.84, .86, 1.15)), sph(p - Ws, (0, 0, 0), .070), .05), curve(p - Ws, [(.02, -.03, -.23), (.05, -.055, -.36), (.055, -.01, -.49)], (.060, .046, .006)), .04), Ws + [-.20, -.18, -.56], Ws + [.20, .18, .12], .0125, 760, 'b2_chitin', seed=2), 'SmallC')
    k.add(mesh_sdf(lambda p: curve(p - Ws, [(.01, .065, -.17), (.05, .115, -.33), (.06, .045, -.49)], (.058, .046, .006)), Ws + [-.12, -.03, -.54], Ws + [.16, .20, -.08], .0125, 260, 'b2_chitin', seed=7), 'SmallD')
    # what grows on him
    rng = np.random.RandomState(7)
    for x, z, r in ((.33, .22, .050), (.27, .30, .036), (.40, .12, .032), (-.36, .05, .046), (-.42, .15, .034), (-.20, .40, .040), (.10, .43, .034)):
        y = .56 + .264 * np.sqrt(max(1 - (x / .484) ** 2 - ((z - .06) / .44) ** 2, .02))
        n = nz(np.array([x / .234, (y - .56) / .0697, (z - .06) / .1936]))
        m = orient_out(lathe([(0, r * .35), (r * .28, r * .45), (r * .40, r * 1.02), (r * .58, r * .98), (r * .98, r * .05), (r * 1.02, -r * .3)], 8, 'b2_barn', share='barn'), np.array([[0, y_, 0] for y_ in np.linspace(-r * .3, r * .3, 4)]))
        k.add(m.xform(R=frame_to(n), t=(x, y - .008, z)), 'Trunk')
    for p, n, hgt, s in (((-.27, .775, .20), (-.45, 1, .30), .30, 3), ((-.17, .79, .27), (-.1, 1, .55), .22, 5)):
        k.add(coral(p, n, hgt, s), 'Trunk')
    k.finish(out, 1024, 620)


# =================================================================== straw ghost
@painter
def b2_thatch(c, col='#d8b061', deep='#6a4722', tip='#f8e3a4', n=40, rows=3, seed=2):
    u = c.s * n
    i = np.floor(u)
    h = np.abs(np.sin(i * 91.7 + seed * 13.1) * 43758.5) % 1
    fu = np.abs(u - i - .5)
    r = lerp(C(deep), C(col), (.30 + .70 * h)[:, None])
    v = c.t * rows + .22 * h
    fv = v % 1
    r = lerp(r, C(tip), (smooth(.45, 1., fv) * (.35 + .4 * h))[:, None])
    r = r * (1 - .55 * smooth(.30, .5, fu))[:, None] * (1 - .42 * smooth(.16, .0, fv) * (v > 1))[:, None]
    q = ridge(c.s * n * .7, c.t * 3, 3, seed)
    r = r * (1 - .25 * smooth(.75, .97, q))[:, None]
    return shade_ao(c, r, .55), 0.


@painter
def b2_dark(c, col='#0d0b18'):
    return np.tile(C(col), (len(c.s), 1)), 0.


@painter
def b2_light(c, col='#2fb98a', core='#a6ffe0'):
    d = np.minimum(np.minimum(c.s, 1 - c.s), np.minimum(c.t, 1 - c.t))
    return lerp(np.tile(C(col), (len(c.s), 1)), C(core), smooth(.10, .32, d)[:, None]), .75


def blades(pts, paint='b2_thatch', **kw):
    """many pointed straws: (root, direction, outward, length, half width)"""
    out = []
    for i, (p, d, o, L, w) in enumerate(pts):
        p, d, o = np.asarray(p, float), nz(np.asarray(d, float)), np.asarray(o, float)
        out.append(tube(np.array([p, p + d * L * .55 + o * L * .07, p + d * L + o * L * .20]), np.array([w, w * .82, .0006]), 3, up=nz(o + 1e-9), flat=.35, cap=False, paint=paint, share=f'bl{i % 3}', **{**dict(n=3, rows=1, seed=i % 3), **kw}))
    return out


def straw(out):
    b = [('Low', None, (0, .95, 0)), ('Mid', 'Low', (0, 1.16, 0)), ('Top', 'Mid', (0, 1.42, 0)), ('Tuft', 'Top', (0, 1.98, .02)), ('EyeL', 'Top', (-.078, 1.535, -.235)), ('EyeR', 'Top', (.078, 1.535, -.235)), ('Mouth', 'Top', (0, 1.425, -.245))]
    AR = [(.26, 1.20, -.02), (.47, 1.08, -.07), (.60, .88, -.17), (.66, .66, -.27)]
    for S, sg in (('L', -1), ('R', 1)):
        for i in range(4):
            b.append((f'Arm{S}{i}', 'Mid' if i == 0 else f'Arm{S}{i - 1}', np.array(AR[i]) * [sg, 1, 1]))
    k = Critter('straw', FakeBase(b))
    rng = np.random.RandomState(5)
    S_ = 44
    a = np.linspace(0, 2 * np.pi, S_, endpoint=False)

    def tier(prof, bone, seed, nb, L, paint=None):
        R = []
        for i, (r, y) in enumerate(prof):
            t = i / (len(prof) - 1)
            w = r * (1 + .045 * np.sin(a * 11 + seed) * (.3 + t) + .03 * np.sin(a * 5 + seed * 2 + t * 2))
            R.append(np.stack([np.sin(a) * w, np.full(S_, y) + .018 * np.sin(a * 7 + seed) * t, np.cos(a) * w], 1))
        m = orient_out(loft(np.array(R), True, 'b2_thatch', seed=seed, n=44, rows=3), np.array([[0, y, 0] for y in np.linspace(prof[-1][1], prof[0][1], 9)]))
        m.normals()
        ln = m.copy()
        ln.f, ln.n, ln.v, ln.outline, ln.paint, ln.kw, ln.size = ln.f[:, ::-1], -m.n, ln.v - m.n * .012, ln.outline * 0 - 1, 'b2_dark', dict(col='#1a1220'), (16, 16)
        hem = np.array(R[-1])
        pts = []
        for i in range(nb):
            an = (i + rng.uniform(-.3, .3)) / nb * 2 * np.pi
            o = np.array([np.sin(an), 0, np.cos(an)])
            p = np.array([np.interp(an % (2 * np.pi), np.r_[a, 2 * np.pi], np.r_[hem[:, j], hem[0, j]]) for j in range(3)])
            pts.append((p + [0, .05, 0] - o * .008, [o[0] * .25, -1, o[2] * .25], o, L * rng.uniform(.65, 1.25), rng.uniform(.014, .022)))
        return m, ln, blades(pts)
    low, l1, b1 = tier([(.27, 1.12), (.345, .98), (.425, .80), (.505, .60), (.565, .44)], 'Low', 3, 46, .23)
    mid, l2, b2_ = tier([(.19, 1.40), (.285, 1.28), (.375, 1.12), (.445, .955), (.475, .87)], 'Mid', 5, 42, .18)
    top, l3, b3 = tier([(.034, 2.00), (.062, 1.93), (.125, 1.82), (.190, 1.70), (.240, 1.56), (.272, 1.42), (.335, 1.27), (.365, 1.20)], 'Top', 7, 38, .14)
    hole = lambda v: np.where(v[:, 2] < 0, np.hypot(v[:, 0] / .168, (v[:, 1] - 1.490) / .140) - 1, 1)
    for m, ln, bl, bone in ((low, l1, b1, 'Low'), (mid, l2, b2_, 'Mid'), (top, l3, b3, 'Top')):
        if bone == 'Top':
            m, ln = clip(m, hole), clip(ln, hole)
        k.add(m, bone)
        k.add(ln, bone)
        k.add(bl, bone)
    # darkness with two eyes
    k.add(sphere((0, 1.50, .015), .228, 16, 12, 'b2_dark', (1., 1.02, 1.)), 'Top')
    t = np.linspace(0, 2 * np.pi, 31)[:-1]
    rim = np.stack([np.sin(t) * .172, 1.490 + np.cos(t) * .144, np.zeros(30)], 1)
    rz = np.interp(rim[:, 1], [1.27, 1.42, 1.56, 1.70], [.335, .272, .240, .190])
    rim[:, 2] = -np.sqrt(np.maximum(rz ** 2 - rim[:, 0] ** 2, .001)) - .004
    k.add(tube(np.vstack([rim, rim[:1]]), .020, 7, cap=False, paint='rope', turns=24, col='#e9c67c', dark='#7a5426'), 'Top')
    fr = []
    for i in range(13):
        u = (i - 6) / 6
        x = u * .150
        y = 1.490 + .150 * np.sqrt(max(1 - (x / .176) ** 2, 0))
        zz = -np.sqrt(max(np.interp(y, [1.27, 1.42, 1.56, 1.70], [.335, .272, .240, .190]) ** 2 - x ** 2, .001)) - .026
        fr.append(((x, y + .022, zz), (u * .18, -1, -.10), (u * .3, .2, -1), .105 * (1.15 - .45 * (1 - abs(u)) * (i % 2)) * (1 + .25 * abs(u)), .0125))
    k.add(blades(fr), 'Top')
    for S, sg in (('L', -1), ('R', 1)):
        e = np.array([sg * .078, 1.535, -.226])
        poly = np.array([(-.056, -.020), (-.020, -.036), (.026, -.030), (.052, .004), (.046, .020), (.0, .012), (-.040, .0)]) * [sg * -1, 1]
        m = extrude_poly(poly, .016, .25, 'b2_light')
        k.add(m.xform(R=rot([0, 1, 0], -sg * 16), t=e), 'Eye' + S)
    z = np.linspace(-1, 1, 13)
    zig = np.where(np.arange(13) % 2 == 0, .012, -.012) * (1 - np.abs(z) ** 3)
    up = np.stack([z * .088, .022 * z ** 2 + zig + .011, 0 * z], 1)
    dn = np.stack([z * .088, .022 * z ** 2 + zig - .011, 0 * z], 1)
    R = np.array([up + [0, 0, .006], up + [0, 0, -.006], dn + [0, 0, -.006], dn + [0, 0, .006]])
    R[:, :, 2] += .030 * z ** 2
    mo = loft(R, False, 'b2_light')
    fn = np.cross(mo.v[mo.f[:, 1]] - mo.v[mo.f[:, 0]], mo.v[mo.f[:, 2]] - mo.v[mo.f[:, 0]])
    if fn[24:48, 2].sum() > 0:
        mo.f = mo.f[:, ::-1]
    k.add(mo.xform(t=(0, 1.425, -.246)), 'Mouth')
    # knot of straw on top with a red cloth, holy rope with paper
    tp = []
    for i in range(22):
        an = i * 2.4
        o = np.array([np.sin(an), 0, np.cos(an)])
        sp = np.sqrt((i + .5) / 22)
        tp.append(((0, 1.97, 0) + o * .020, nz(o * sp * .9 + [0, 1.05, .25]), o * (.6 + sp), rng.uniform(.22, .34), .015))
    k.add(blades(tp), 'Tuft')
    for y, r in ((1.965, .044), (1.985, .047), (2.005, .044)):
        k.add(tube(np.array([[np.sin(t_) * r, y, np.cos(t_) * r] for t_ in np.linspace(0, 2 * np.pi, 13)]), .014, 6, cap=False, paint='rope', turns=9, col='#d8404a', dark='#7a1626', share='redr'), 'Top')
    for sg in (-1, 1):
        q = np.array([0, 1.985, .05])
        k.add(ribbon(spline([q, q + [sg * .05, .02, .07], q + [sg * .09, -.08, .14], q + [sg * .08, -.22, .17]], 7), (0, .2, 1), .045, .003, 'plain', col='#d8404a', share='redt'), 'Tuft')
    ra = np.stack([np.sin(a) * .408, 1.085 + .022 * np.cos(a * 2), np.cos(a) * .408], 1)
    k.add(tube(np.vstack([ra, ra[:1]]), .030, 8, cap=False, paint='rope', turns=34, col='#f0d79a', dark='#8a6230'), 'Mid')
    for i in range(7):
        an = np.pi + (i - 3) * .62
        o = np.array([np.sin(an), 0, np.cos(an)])
        q = o * .432 + [0, 1.075, 0]
        z_ = [q, q + o * .02 + [0, -.05, 0], q + o * .035 + [.016 * (-1) ** i, -.10, 0], q + o * .040 + [-.012 * (-1) ** i, -.15, 0], q + o * .050 + [.012, -.21, 0]]
        k.add(ribbon(spline(z_, 7), o, .052, .002, 'plain', col='#fbf8ee', share='pap'), 'Mid')
    # arms of twisted straw with long fingers
    for S, sg in (('L', -1), ('R', 1)):
        P = np.array(AR) * [sg, 1, 1]
        Q = spline(np.vstack([P[0] - (P[1] - P[0]) * .5, P]), 15)
        m = tube(Q, np.interp(np.linspace(0, 1, 15), [0, .3, .9, 1], [.060, .066, .046, .052]), 8, paint='rope', turns=13, col='#d8b061', dark='#6a4722', share='sarm')
        seg = {f'Arm{S}{i}': (P[i], P[i + 1] if i < 3 else P[3] + [0, -.1, -.03], .6) for i in range(4)}
        k.add(m, seg=seg, power=5.)
        for i, u in ((1, .95), (2, .9)):
            k.add(fur_ring([P[i] + np.array([np.sin(t_) * .058, 0, np.cos(t_) * .058]) for t_ in np.linspace(0, 2 * np.pi, 9)[:-1]], .016, 6, 14, bump=.2, seed=i, paint='rope', turns=10, col='#d8404a', dark='#7a1626', share='wr'), f'Arm{S}{i}')
        d = nz(P[3] - P[2])
        sd = nz(np.cross(d, [0, 0, 1]))
        f = np.cross(sd, d)
        bl = []
        for i in range(11):
            u = (i - 5) / 5
            bl.append((P[3] + sd * u * .030, nz(d + sd * u * .55 + f * .15 * (i % 2)), f * -.8, .26 * (1 - .25 * abs(u)) * rng.uniform(.9, 1.1), .016))
        k.add(blades(bl), f'Arm{S}3')
    k.finish(out, 1024, 560)


# =================================================================== fire stone
@painter
def b2_magma(c, face=True, cy=.5, cr=3.0, half=.5, wide=1.):
    x, y, z = c.p.T
    p = c.p
    r = lerp(np.tile(C('#1d1a24'), (len(x), 1)), C('#534b57'), smooth(.30, .70, fbm3(p, cr * 1.9, 4, 3))[:, None])
    d, i = cells3(p, cr * 9, 2)
    r = r * (1 - .5 * smooth(.34, .18, d) * (i > .5))[:, None]
    r = over(r, '#938b94', smooth(.5, .95, c.n[:, 1]) * smooth(.45, .65, fbm3(p, cr * 3, 3, 7)) * .5)
    w_ = np.stack([fbm3(p, cr * 1.9, 3, 9), fbm3(p, cr * 1.9, 3, 19), fbm3(p, cr * 1.9, 3, 29)], 1) - .5
    e = crack3(p + w_ * .55 / cr, cr, 5)
    lo = smooth(.5, -.6, (y - cy) / half)
    w = (.035 + .075 * lo) * wide * smooth(.30, .62, fbm3(p, cr * .7, 3, 11) + .22 * lo)
    g = smooth(w, w * .55 - .004, e) * (w > .012)
    halo = smooth(w + .16, w, e) * smooth(.01, .04, w)
    r = lerp(r, C('#8f1f1a'), (halo * .80)[:, None])
    q = 1 - e / np.maximum(w, 1e-4)
    col = lerp(np.tile(C('#ff5a1e'), (len(x), 1)), C('#ffe27a'), smooth(.15, .80, q)[:, None])
    r = lerp(r, col, g[:, None])
    m = np.where(g > .4, .75, .08)
    if face:
        ax = np.abs(x)
        ff = smooth(-.10, -.25, z)
        sk = aa(np.hypot((ax - .175) / 1.25, y - .575) - .098, .02) * ff
        r = lerp(r, C('#160f18'), (sk * .9)[:, None])
        m = np.where(sk > .5, .08, m)
        my = .355 + .30 * ax ** 2 * 2.2 + .022 * np.where((np.floor(x / .052) % 2) == 0, 1, -1) * smooth(.24, .12, ax)
        h = .030 * np.sqrt(np.clip(1 - (ax / .25) ** 2, 0, 1)) + .004
        mo = aa(np.abs(y - my) - h, .006) * (ax < .25) * ff
        r = over(r, '#2a0a10', aa(np.abs(y - my) - h - .022, .012) * (ax < .27) * ff)
        r = lerp(r, lerp(np.tile(C('#ff7a26'), (len(x), 1)), C('#fff0a0'), smooth(h, 0, np.abs(y - my))[:, None]), mo[:, None])
        m = np.where(mo > .4, .75, m)
    return shade_ao(c, r, .4), m


@painter
def b2_lick(c):
    r = lerp(np.tile(C('#ffe98a'), (len(c.t), 1)), C('#ff4a1a'), smooth(.25, 1., c.t)[:, None])
    return r, .75


def buldol(out):
    b = [('Trunk', None, (0, .50, 0)), ('EyeL', 'Trunk', (-.175, .575, -.40)), ('EyeR', 'Trunk', (.175, .575, -.40)), ('LidL', 'Trunk', (-.175, .575, -.36)), ('LidR', 'Trunk', (.175, .575, -.36)), ('FootL', None, (-.20, .10, -.02)), ('FootR', None, (.20, .10, -.02)), ('Fire', 'Trunk', (0, .93, .03))]
    k = Critter('buldol', FakeBase(b))

    def body(p):
        q = np.abs(p[:, 0:1]) * [1, 0, 0] + p * [0, 1, 1]
        d = su(rock(p, (0, .50, .02), (.50, .47, .48), 21, .30, .05), sph(p, (0, .50, 0), .435), .05)
        d = np.maximum(d, sph(p, (0, .50, 0), .515))
        d = su(d, curve(q, [(.055, .640, -.415), (.17, .705, -.405), (.30, .735, -.30)], (.040, .062, .030)), .03)      # angry brow
        d = su(d, sph(q, (.265, .44, -.335), .085), .05)
        d = ss(d, sph(q, (.175, .575, -.455), .092, (1.1, .95, .9)), .02)
        d = ss(d, curve(q, [(0, .355, -.50), (.13, .378, -.47), (.24, .46, -.40)], (.042, .038, .012)), .015)
        return d
    k.add(mesh_sdf(body, (-.66, -.08, -.66), (.66, 1.1, .66), .019, 2600, 'b2_magma', cr=3.5), 'Trunk')
    for S, sg in (('L', -1), ('R', 1)):
        e = np.array([sg * .175, .575, -.372])
        k.add(sphere(e, .088, 14, 10, 'b2_eye', iris='#ffcf3a', c0=tuple(e), r0=.088, size=(160, 90)), 'Eye' + S)
        for up, q in ((1, .018), (-1, .060)):
            lid = sphere((0, 0, 0), .099, 14, 10, 'plain', col='#3a333e')
            nl = nz(np.array([-sg * .40 * up, up * 1., .10]))
            lid = clip(lid, lambda v: v @ nl - q)
            k.add(lid.xform(t=e), 'Lid' + S if up > 0 else 'Trunk')
        k.add(mesh_sdf(lambda p: rock(p, (sg * .20, .075, -.05), (.125, .085, .17), 31 + sg, .05, .03), (sg * .20 - .2, -.05, -.28), (sg * .20 + .2, .22, .18), .02, 200, 'b2_magma', face=False, cy=.1), 'Foot' + S)
    rng = np.random.RandomState(4)
    for i in range(8):
        an = i * 2.4
        o = np.array([np.sin(an), 0, np.cos(an)]) * np.sqrt((i + .5) / 8) * .15
        L = rng.uniform(.18, .32)
        p0 = np.array([0, .90, .03]) + o
        k.add(tube(spline([p0, p0 + o * .6 + [0, L * .4, .0], p0 + o * .4 + [.02, L * .75, .02], p0 + o * .8 + [0, L, .06]], 6), np.array([.050, .062, .052, .034, .016, .001]), 6, paint='b2_lick', share='lick'), 'Fire')
    k.finish(out, 1024, 560)


# =================================================================== the stone child
@painter
def b2_basalt(c, moss=.8, pore=74., col='#8e939c', deep='#70757f', blotch=.25):
    return shade_ao(c, basalt_rgb(c, col, deep, '#c6c9cd', '#8fb052', pore, moss, blotch, .42, .42), .5), .08


@painter
def b2_child(c):
    """his face: blush on stone, rings round the eyes"""
    r = basalt_rgb(c, '#999ea6', '#7d828c', '#cfd2d6', '#8fb052', 78., .0, .25, .36, .36)
    x, y, z = c.p.T
    ax, f = np.abs(x), smooth(-.02, -.10, z)
    r = lerp(r, C('#ff9a8a'), (smooth(.058, .020, np.hypot((ax - .152) / 1.25, y - .478)) * f * .62)[:, None])
    q = np.hypot(ax - .088, y - .548)
    r = r * (1 - .35 * smooth(.088, .070, q) * f)[:, None]
    return shade_ao(c, r, .5), .08


@painter
def b2_bigeye(c, c0=(0, 0, 0), r0=.05, sx=1.):
    q = (c.p - np.array(c0)) / r0
    x, y = q[:, 0], q[:, 1]
    d = np.hypot(x / .92, y)
    f = q[:, 2] < 0
    r = np.tile(C('#f7f3ea'), (len(d), 1))
    r = over(r, '#d5cfc6', smooth(.55, 1., y) * .6)
    k = aa(d - .74, .03) * f
    r = over(r, '#2a1a1c', k)
    r = lerp(r, lerp(np.tile(C('#5a2f22'), (len(d), 1)), C('#e9a24a'), smooth(.15, -.60, y)[:, None]), (aa(d - .66, .03) * f)[:, None])
    r = over(r, '#1a0f14', aa(np.hypot(x, y - .03) - .36, .03) * f)
    r = over(r, '#ffffff', aa(np.hypot(x + .24 * sx, y - .30) - .20, .03) * f)
    r = over(r, '#ffffff', aa(np.hypot(x - .26 * sx, y + .30) - .09, .03) * f * .85)
    return r, .2


@painter
def b2_mouth(c):
    y = c.p[:, 1]
    r = lerp(np.tile(C('#4a1420'), (len(y), 1)), C('#ff8a86'), smooth(y.min() + .020, y.min() + .012, y)[:, None])
    return r, 0.


def mongdol(out):
    from characters.isle import camellia, sprig, facing, knit
    b = [('Hips', None, (0, .17, 0)), ('Chest', 'Hips', (0, .26, 0)), ('Head', 'Chest', (0, .395, 0)), ('Sprout', 'Head', (0, .765, .0)), ('Mouth', 'Head', (0, .447, -.176)), ('Scarf', 'Chest', (.07, .375, -.13)), ('Scarf2', 'Scarf', (.085, .30, -.165))]
    for S, sg in (('Left', -1), ('Right', 1)):
        b += [(S + 'Arm', 'Chest', (sg * .155, .335, -.01)), (S + 'Hand', S + 'Arm', (sg * .205, .235, -.05)), (S + 'Leg', 'Hips', (sg * .075, .15, 0)), (S + 'Eye', 'Head', (sg * .088, .548, -.130)), (S + 'Lid', 'Head', (sg * .088, .548, -.130)), (S + 'Brow', 'Head', (sg * .088, .640, -.165))]
    k = Critter('mongdol', FakeBase(b))
    ab = lambda p: np.abs(p[:, 0:1]) * [1, 0, 0] + p * [0, 1, 1]
    n3 = lambda p, a: a * (fbm(p[:, 0] * 16 + p[:, 2] * 9, p[:, 1] * 16 + p[:, 2] * 5, 3, 3) - .5)

    def body(p):
        d = su(sph(p, (0, .20, .005), .17, (1.0, .86, .92)), sph(p, (0, .31, .0), .145, (1.05, .85, .9)), .06)
        d = su(d, cap(p, (0, .30, 0), (0, .41, 0), .085), .03)
        return d + n3(p, .012)
    k.add(mesh_sdf(body, (-.24, .02, -.24), (.24, .46, .24), .0125, 900, 'b2_basalt', moss=.2), 'Hips')

    def head(p):
        q = ab(p)
        d = sph(p, (0, .530, .0), .185, (1.06, .98, .98))
        d = su(d, sph(p, (0, .465, -.025), .150, (1.16, .72, 1.)), .05)
        d = su(d, sph(q, (.088, .548, -.108), .084), .018)                  # round frames of the eyes
        d = ss(d, sph(q, (.088, .548, -.190), .070, (1, 1, .9)), .008)
        d = su(d, sph(p, (0, .497, -.196), .040, (1.28, .82, .9)), .014)      # broad nose
        d = su(d, cap(q, (.0, .545, -.182), (.0, .505, -.200), .019), .013)
        d = su(d, sph(q, (.205, .520, .015), .042, (.6, 1.3, 1.)), .02)       # ears
        d = ss(d, sph(p, (0, .445, -.200), .030, (1.5, .5, 1.)), .012)
        return d + n3(p, .008)
    k.add(mesh_sdf(head, (-.28, .30, -.28), (.28, .74, .24), .0105, 2400, 'b2_child'), 'Head')
    # the round cap of a guardian with its brim, moss and a camellia shoot
    cap_ = lambda p: su(sph(p, (0, .665, .008), .150, (1.05, .92, 1.03)), sph(p, (0, .645, .003), .205, (1.02, .20, 1.)), .03) + n3(p, .012)
    k.add(mesh_sdf(lambda p: -su(-cap_(p), p[:, 1] - .622, .012), (-.25, .58, -.25), (.25, .84, .25), .0115, 1100, 'b2_basalt', moss=1., col='#7a808b', deep='#5a606c'), 'Head')
    st = np.array([0, .790, .0])
    k.add(tube(spline([st, st + [.006, .045, .004], st + [-.004, .085, .0]], 5), np.array([.0095, .008, .007, .0065, .006]), 6, paint='plain', col='#5f8a3c'), 'Sprout')
    e = st + [-.004, .085, 0]
    for d, L in (((.95, .55, -.10), .090), ((-.95, .60, .05), .098)):
        k.add(sprig(e - [0, .012, 0], d, (0, 1, -.35), L, .046, ('#3f8a3c', '#a8d86a')), 'Sprout')
    k.add(knit(camellia(.026, .4, inner=False), facing((0, .8, -.6)), e + [0, .010, -.006]), 'Sprout')
    k.add(tube(np.array([[np.sin(t) * .158, .700 + .0 * t, .008 + np.cos(t) * .154] for t in np.linspace(0, 2 * np.pi, 29)]), .0105, 6, cap=False, paint='rope', turns=30, col='#e9dcc0', dark='#8a7a5a'), 'Head')
    for S, sg in (('Left', -1), ('Right', 1)):
        e = np.array([sg * .088, .548, -.126])
        k.add(sphere(e, .0675, 18, 12, 'b2_bigeye', c0=tuple(e), r0=.0675, sx=1., size=(300, 170)), S + 'Eye')
        lid = sphere((0, 0, 0), .0735, 16, 10, 'plain', col='#a2a6ad')
        lid = clip(lid, lambda v: v @ nz(np.array([0, 1., .28])) - .004)           # rests open: turned back over the eye
        lid.v = lid.v @ rot([1, 0, 0], 52).T + e
        k.add(lid, S + 'Lid')
        k.add(tube(spline([(sg * .045, .634, -.172), (sg * .088, .646, -.176), (sg * .132, .630, -.158)], 6), np.array([.006, .0115, .0135, .0130, .010, .004]), 6, flat=.7, paint='plain', col='#4a4f5c'), S + 'Brow')
        k.add(mesh_sdf(lambda p: su(cap(p * [sg, 1, 1], (.150, .335, -.01), (.205, .240, -.05), .046, .042), sph(p * [sg, 1, 1], (.208, .228, -.055), .050, (1, .95, 1.1)), .02) + n3(p, .006), (min(sg * .08, sg * .30), .15, -.15), (max(sg * .08, sg * .30), .41, .08), .0125, 360, 'b2_basalt', moss=.3), S + 'Arm')
        k.add(mesh_sdf(lambda p: su(cap(p * [sg, 1, 1], (.078, .17, 0), (.082, .05, -.005), .062, .060), box(p * [sg, 1, 1], (.084, .035, -.030), (.058, .035, .082), .032), .03) + n3(p, .006), (min(0, sg * .17), -.02, -.14), (max(0, sg * .17), .25, .09), .0125, 360, 'b2_basalt', moss=.1), S + 'Leg')
    a = np.linspace(np.pi, 2 * np.pi, 9)
    shp = np.vstack([np.stack([np.cos(a) * .044, np.sin(a) * .032], 1), [[.030, .004], [0, .002], [-.030, .004]]])
    k.add(extrude_poly(shp, .030, .1, 'b2_mouth').xform(t=(0, .457, -.168)), 'Mouth')
    # knitted scarf the divers made for him
    t = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    P = np.stack([np.sin(t) * .132, .388 - .014 * np.cos(t) * -1, np.cos(t) * .128 - .006], 1)
    k.add(fur_ring(P, .036, 9, 30, bump=.05, seed=3, paint='b2_knit'), 'Chest')
    for i, (x, L) in enumerate(((.060, .17), (.100, .13))):
        q = np.array([x, .385, -.130])
        m = ribbon(spline([q, q + [.006, -.045, -.034], q + [.012, -L * .6, -.045], q + [.012, -L, -.042]], 8), (.1, .2, -1), .058, .014, 'b2_knit', cross=3, bulge=.006, share='sce', hem=True)
        m.W = np.zeros((len(m.v), len(k.rig.names)))
        w = smooth(.33, .27, m.v[:, 1])
        m.W[:, k.rig.id('Scarf')], m.W[:, k.rig.id('Scarf2')] = 1 - w, w
        k.add(m)
    k.extra = dict(puppet=True)
    k.finish(out, 1024, 1500)


@painter
def b2_knit(c, col='#f0604e', deep='#a82a34', pale='#ffe9cf', hem=False):
    u, v = c.x / .0115, c.y / .0095
    f = np.abs(((u + .5 * (np.floor(v) % 2)) % 1) - .5)
    k = smooth(.5, .1, f + .5 * np.abs((v % 1) - .6))
    r = lerp(np.tile(C(deep), (len(u), 1)), C(col), (.35 + .65 * k)[:, None])
    if hem:
        r = lerp(r, C(pale) * (.72 + .28 * k)[:, None], (band(c.t, .70, .80, .01) + band(c.t, .88, 1.1, .01))[:, None])
    else:
        r = lerp(r, C(pale) * (.72 + .28 * k)[:, None], band((c.t * 9) % 1, .0, .22, .02)[:, None] if c.dim[1] > c.dim[0] else band((c.s * 9) % 1, .0, .22, .02)[:, None])
    return shade_ao(c, r, .45), 0.


# =================================================================== the grandfather
@painter
def b2_giant(c, hot=1., y0=2.2, half=3., cr=.62, moss=.85, face=False, palm=False):
    x, y, z = c.p.T
    p = c.p
    r = basalt_rgb(c, '#868b94', '#5b616d', '#bcc0c5', '#83a548', 6.5, moss, .34, .50, .55)
    r = r * (.84 + .30 * fbm3(p, .9, 3, 31))[:, None]
    m = np.full(len(x), .08)
    if face:
        ax, f = np.abs(x), smooth(.1, -.4, c.n[:, 2]) * (z < -.3)
        q = np.hypot(ax - .62, y - 6.80)
        r = r * (1 - .45 * smooth(.66, .50, q) * f)[:, None]
        ang = np.arctan2(y - 6.80, ax - .62)
        for k, w in ((.82, .030), (.95, .026), (1.08, .022)):                       # old lines cut round the eyes and cheeks
            r = r * (1 - .42 * aa(np.abs(q - k) - w, .02) * f * smooth(.25, -.25, ang) * smooth(-2.9, -2.4, ang))[:, None]
        for k in (7.42, 7.56):
            r = r * (1 - .36 * aa(np.abs(y - k - .10 * np.cos(x * 2.6)) - .022, .02) * f * smooth(.95, .75, ax))[:, None]
        for k in (.0, .16):
            e = np.abs(np.hypot((ax - .10) / 1.0, (y - 5.95) / 1.15) - .86 - k) - .024
            r = r * (1 - .40 * aa(e, .02) * f * (y < 5.98) * (ax > .58))[:, None]
        r = over(r, '#d98a76', smooth(.34, .10, np.hypot((ax - .98) / 1.2, y - 6.08)) * f * .30)
    w_ = np.stack([fbm3(p, cr * 1.9, 3, 9), fbm3(p, cr * 1.9, 3, 19), fbm3(p, cr * 1.9, 3, 29)], 1) - .5
    e = crack3(p + w_ * .55 / cr, cr, 5)
    lo = (smooth(.55, .0, np.hypot(x, z + .9) / 1.4 - .2) * smooth(.3, -.6, c.n[:, 1])) if palm else smooth(y0 + half, y0 - half, y)
    w = (.012 + .085 * lo) * smooth(.34, .66, fbm3(p, cr * .7, 3, 11) + .30 * lo) * hot
    g = smooth(w, w * .55 - .004, e) * (w > .010)
    halo = smooth(w + .15, w, e) * smooth(.010, .035, w)
    r = r * (1 - .55 * smooth(.050, .012, e) * (w <= .010))[:, None]                 # cold joints are only dark lines
    r = lerp(r, C('#7c1c1a'), (halo * .78)[:, None])
    q = 1 - e / np.maximum(w, 1e-4)
    r = lerp(r, lerp(np.tile(C('#ff5a1e'), (len(x), 1)), C('#ffe27a'), smooth(.15, .80, q)[:, None]), g[:, None])
    return shade_ao(c, r, .55), np.where(g > .4, .75, m)


@painter
def b2_gianteye(c, c0=(0, 0, 0), r0=.5):
    """fire in the eye; when the heat goes the iris turns to still black water"""
    q = (c.p - np.array(c0)) / r0
    x, y = q[:, 0], q[:, 1]
    d, f = np.hypot(x, y), q[:, 2] < .1
    r = np.tile(C('#d9d4c8'), (len(d), 1))
    r = over(r, '#8f8a86', smooth(.60, 1., d) * .7)
    i = d < .72
    k = lerp(np.tile(C('#ff4a14'), (len(d), 1)), C('#ffe98a'), smooth(.72, .25, d)[:, None])
    r = np.where((i & f)[:, None], k, r)
    m = np.where(i & f, .75, .15)
    sl = (np.hypot(x / .30, y) < .60) & f
    r = np.where(sl[:, None], C('#1a0608'), r)
    m = np.where(sl, .1, m)
    hi = (np.hypot(x + .26, y - .30) < .17) & f
    r = np.where(hi[:, None], C('#fff8ea'), r)
    return r, np.where(hi, .2, m)


@painter
def b2_calmeye(c, c0=(0, 0, 0), r0=.5):
    """the eye of an old man: brown, round, wet"""
    q = (c.p - np.array(c0)) / r0
    x, y = q[:, 0], q[:, 1]
    d, f = np.hypot(x, y), q[:, 2] < .1
    r = over(np.tile(C('#efe8da'), (len(d), 1)), '#a89c94', smooth(.62, 1., d) * .7)
    i = (d < .70) & f
    k = lerp(np.tile(C('#4a2a18'), (len(d), 1)), C('#c98a48'), smooth(.45, -.62, y)[:, None])
    k = lerp(k, C('#f0c47c'), (smooth(.34, .0, np.hypot(x, y + .40)) * .75)[:, None])
    k = lerp(k, C('#2e1a12'), smooth(.56, .70, d)[:, None])
    r = np.where(i[:, None], k, r)
    r = np.where(((d < .30) & f)[:, None], C('#1b0f0c'), r)
    hi = ((np.hypot(x + .24, y - .28) < .19) | (np.hypot(x - .26, y + .26) < .09)) & f
    return np.where(hi[:, None], C('#fffaf0'), r), 0.


@painter
def b2_hot(c):
    n = fbm3(c.p * [1, 1, 1], 2.6, 3, 5)
    r = lerp(np.tile(C('#e0431a'), (len(n), 1)), C('#ffcf5e'), smooth(.36, .62, n)[:, None])
    return lerp(r, C('#5a1a18'), (smooth(.40, .30, n) * .8)[:, None]), .75


@painter
def b2_throat(c):
    t = smooth(-1.25, -.55, c.p[:, 2])
    return lerp(np.tile(C('#4a0f12'), (len(t), 1)), C('#ffb43a'), t[:, None]), .75


@painter
def b2_leafy(c, a='#1f5a34', b='#7fb84a'):
    r = lerp(np.tile(C(a), (len(c.t), 1)), C(b), smooth(.0, .9, c.t)[:, None])
    r = r * (1 - .25 * smooth(.10, .04, np.abs(c.s - .5)))[:, None]
    return shade_ao(c, r, .6), .12


def leafball(ctr, r, n, size, seed, flat=.8, **kw):
    """a shrub: folded leaves round a middle, shaded like one ball"""
    rng = np.random.RandomState(seed)
    V, F, ST, N = [], [], [], []
    for i in range(n):
        y = 1 - 1.55 * (i + .5) / n
        a = i * 2.39996 + rng.uniform(-.3, .3)
        q = np.sqrt(max(1 - y * y, 0))
        o = np.array([np.cos(a) * q, y * flat, np.sin(a) * q])
        p = np.asarray(ctr) + o * r * rng.uniform(.62, 1.)
        d = nz(o + rng.normal(size=3) * .55 + [0, .25, 0])
        s = nz(np.cross(d, rng.normal(size=3)))
        L, w = size * rng.uniform(.75, 1.25), size * .30
        nn = nz(np.cross(s, d))
        b = len(V)
        for v, st in ((p, (.5, 0)), (p + d * L * .45 + s * w + nn * w * .25, (1, .45)), (p + d * L * .45 - s * w + nn * w * .25, (0, .45)), (p + d * L, (.5, 1))):
            V.append(v)
            ST.append(st)
            N.append(nz(o + nn * .2))
        F += [[b, b + 1, b + 3], [b, b + 3, b + 2], [b, b + 3, b + 1], [b, b + 2, b + 3]]
    m = M(np.array(V), np.array(F), np.array(ST), paint='b2_leafy', **kw)
    m.n = np.array(N)
    m.outline = m.outline * .35
    return m


def boulder(p, c, h, seed, r=.3, amp=.3, f=.9, cut=.82, R=None):
    d = box(p, c, h, r, R)
    u = nz(np.random.RandomState(seed).normal(size=(9, 3)))
    k = np.max((p - np.asarray(c, float)) @ u.T - np.abs(u) @ np.asarray(h, float) * cut, axis=1)
    return np.maximum(d, k) + (fbm3(p, f, 3, seed) - .5) * amp


def harubang(out):
    from characters.isle import camellia, facing, knit
    b = [('Root', None, (0, 0, 0)), ('Trunk', 'Root', (0, .6, 0)), ('Chest', 'Trunk', (0, 2.7, .1)), ('Head', 'Chest', (0, 5.0, .05)), ('Jaw', 'Head', (0, 5.62, .15)), ('Tree0', 'Head', (-.70, 8.95, .35)), ('Tree1', 'Head', (.85, 8.70, .55))]
    for S, sg in (('L', -1), ('R', 1)):
        b += [('Eye' + S, 'Head', (sg * .62, 6.80, -1.02)), ('Calm' + S, 'Head', (sg * .62, 6.80, -1.02)), ('Lid' + S, 'Head', (sg * .62, 6.80, -1.02)), ('Low' + S, 'Head', (sg * .62, 6.80, -1.02)), ('Brow' + S, 'Head', (sg * .62, 7.36, -1.30))]
        b += [(f'Arm{S}{i}', 'Root', (sg * (7 + 3 * i), 3, 0)) for i in range(4)]
        b += [(f'Hot{S}{i}', 'Root', (sg * (7 + 3 * i), 0, 0)) for i in range(5)]
        b += [('Hand' + S, 'Root', (sg * 7, 7, 2)), ('Fing' + S, 'Hand' + S, (sg * 7, 7, 2 - 1.42)), ('Thumb' + S, 'Hand' + S, (sg * (7 - .72), 7, 2 - .45))]
    k = Critter('harubang', FakeBase(b))
    st = .085
    ab = lambda p: np.abs(p[:, 0:1]) * [1, 0, 0] + p * [0, 1, 1]

    def part(fn, lo, hi, n, bone, step=st, paint='b2_giant', **kw):
        return k.add(mesh_sdf(fn, lo, hi, step, n, paint, **kw), bone)
    part(lambda p: su(boulder(p, (0, .55, .1), (2.35, 2.1, 1.95), 3, .7, .55), boulder(p, (0, 1.9, .1), (1.95, 1.3, 1.6), 4, .6, .4), .5), (-3.1, -1.7, -2.7), (3.1, 3.5, 2.9), 1300, 'Trunk', .11, y0=1.4, half=2.2)
    part(lambda p: su(su(boulder(p, (0, 3.35, .10), (2.25, 1.25, 1.55), 5, .7, .45), sph(ab(p), (1.95, 3.95, .15), 1.02, (1.15, .95, 1.)), .45), cap(p, (0, 4.1, .05), (0, 5.2, .05), 1.05, .92), .5), (-3.5, 1.7, -2.2), (3.5, 5.5, 2.2), 1700, 'Chest', .10, y0=2.6, half=1.9)

    def skull(p):
        q = ab(p)
        d = su(sph(p, (0, 6.55, .05), 1.50, (.95, 1.12, .88)), box(p, (0, 6.05, .08), (1.28, .72, 1.10), .55), .5)
        d = su(d, sph(q, (.88, 6.02, -.72), .48, (1, .95, .8)), .28)                       # cheeks
        d = su(d, sph(q, (.62, 6.80, -1.00), .60, (1, 1, .72)), .10)                     # raised rings of the eyes
        d = ss(d, sph(q, (.62, 6.80, -1.42), .50, (1, 1, .9)), .05)
        d = su(d, curve(p, [(0, 7.25, -1.15), (0, 6.60, -1.46), (0, 6.12, -1.60)], (.16, .22, .30)), .16)   # the long nose
        d = su(d, sph(q, (.24, 6.02, -1.42), .22, (1.1, .85, 1.)), .10)
        d = su(d, curve(q, [(.0, 5.72, -1.24), (.34, 5.72, -1.20), (.60, 5.66, -1.02)], (.12, .12, .07)), .10)  # upper lip
        d = su(d, box(q, (1.44, 6.50, .12), (.17, .74, .34), .15), .10)                   # long ears
        d = ss(d, box(q, (1.60, 6.50, .06), (.07, .50, .18), .06), .05)
        d = np.maximum(d, -(p[:, 1] - 5.60 - .02 * np.sin(p[:, 0] * 7)))
        return d + (fbm3(p, 1.6, 3, 7) - .5) * .11
    part(skull, (-1.9, 5.3, -2.05), (1.9, 8.4, 1.7), 3600, 'Head', .062, face=True, y0=4.6, half=1.6, hot=.8, moss=.45)
    part(lambda p: np.maximum(su(su(box(p, (0, 5.30, .0), (1.08, .46, 1.02), .42), sph(p, (0, 5.18, -.78), .46, (1.25, .8, .8)), .2), curve(ab(p), [(.0, 5.50, -1.20), (.32, 5.50, -1.16), (.56, 5.52, -.98)], (.13, .12, .07)), .10), p[:, 1] - 5.58) + (fbm3(p, 1.6, 3, 9) - .5) * .09, (-1.4, 4.6, -1.6), (1.4, 5.8, 1.3), 800, 'Jaw', .065, y0=4.4, half=1.3, moss=.2)
    k.add(sphere((0, 5.62, -.30), .74, 14, 8, 'b2_throat', (1.05, .34, 1.)), 'Head')
    brim = lambda p: su(sph(p, (0, 7.92, .08), 1.50, (1.02, .98, .98)), sph(p, (0, 7.80, .06), 2.02, (1.0, .17, .98)), .28)
    part(lambda p: -su(-brim(p), p[:, 1] - 7.66, .12) + (fbm3(p, 1.1, 3, 12) - .5) * .20, (-2.3, 7.35, -2.3), (2.3, 9.8, 2.4), 1700, 'Head', .085, hot=.0, moss=1.1)
    for S, sg in (('L', -1), ('R', 1)):
        e = np.array([sg * .62, 6.80, -1.02])
        k.add(sphere(e, .50, 20, 12, 'b2_gianteye', c0=tuple(e), r0=.50, size=(300, 170)), 'Eye' + S)
        k.add(sphere(e, .50, 20, 12, 'b2_calmeye', c0=tuple(e), r0=.50, size=(300, 170)), 'Calm' + S)
        lid = sphere((0, 0, 0), .545, 18, 12, 'plain', col='#7a7f8a')
        up = clip(lid, lambda v: v @ nz(np.array([-sg * .10, 1., .20])) - .02)
        up.v = up.v @ rot([1, 0, 0], 48).T + e
        k.add(up, 'Lid' + S)
        lo = clip(lid, lambda v: v @ nz(np.array([0, -1., .20])) - .02)
        lo.v = lo.v @ rot([1, 0, 0], -50).T + e
        k.add(lo, 'Low' + S)
        part(lambda p: curve(p * [sg, 1, 1], [(.14, 7.30, -1.36), (.55, 7.42, -1.36), (1.12, 7.30, -1.00)], (.15, .24, .14)) + (fbm3(p, 2., 3, 15) - .5) * .12, (min(-sg * .1, sg * 1.5), 6.95, -1.75), (max(-sg * .1, sg * 1.5), 7.85, -.7), 260, 'Brow' + S, .06, hot=.0, moss=.9)
        for i, h in enumerate(((.92, .80, .98), (.74, .70, .92), (.80, .74, .96), (.66, .62, .86))):
            c0 = np.array([sg * (7 + 3 * i), 3, 0])
            part(lambda p: boulder(p, c0, h, 40 + i + (7 if sg > 0 else 0), .30, .30, 1.2), c0 - np.array(h) * 1.35, c0 + np.array(h) * 1.35, 430, f'Arm{S}{i}', .085, y0=2.6, half=.9, hot=1. if i else .7, moss=.9 if i < 2 else .5)
        for i in range(5):                                                   # what holds the rocks of an arm together
            c0 = np.array([sg * (7 + 3 * i), 0, 0])
            k.add(sphere(c0, .50, 9, 6, 'b2_hot'), f'Hot{S}{i}')
        H = np.array([sg * 7, 7, 2])
        mir = np.array([sg, 1, 1.])
        loc = lambda p: (p - H) * mir                                        # thumb side is -x here for both hands

        def palm(p):
            q = loc(p)
            d = su(box(q, (0, 0, -.80), (.88, .33, .78), .24), sph(q, (0, .0, .0), .48, (1.1, .85, 1.)), .25)
            d = su(d, sph(q, (-.50, -.12, -.45), .40, (1., .8, 1.1)), .15)
            for x in (-.62, -.21, .21, .62):
                d = su(d, sph(q, (x, .16, -1.44), .24), .10)
            return d + (fbm3(p, 1.7, 3, 21) - .5) * .12
        part(palm, H - [1.15, .62, 1.95], H + [1.15, .62, .62], 1000, 'Hand' + S, .068, palm=False, y0=6.75, half=.45, hot=1., moss=.7)

        def fingers(p):
            q = loc(p)
            d = None
            for x, L in ((-.63, .98), (-.21, 1.14), (.21, 1.10), (.63, .90)):
                u = curve(q, [(x, .02, -1.42), (x * 1.04, .04, -1.42 - L * .5), (x * 1.06, -.05, -1.42 - L)], (.225, .215, .175))
                d = u if d is None else np.minimum(d, u)
            return d + (fbm3(p, 2.2, 3, 22) - .5) * .09
        part(fingers, H - [1.05, .42, 2.85], H + [1.05, .42, -1.05], 1000, 'Fing' + S, .062, y0=6.75, half=.45, hot=1., moss=.5)
        part(lambda p: curve(loc(p), [(-.70, -.06, -.42), (-1.10, -.08, -.82), (-1.22, -.14, -1.24)], (.25, .235, .175)) + (fbm3(p, 2.2, 3, 23) - .5) * .08, H + np.array([-1.6, -.5, -1.6]) * [1, 1, 1] if sg > 0 else H + np.array([.3, -.5, -1.6]), H + np.array([-.3, .4, .0]) if sg > 0 else H + np.array([1.6, .4, .0]), 280, 'Thumb' + S, .06, y0=6.75, half=.45, moss=.5)
    # camellias took root on his hat and his shoulder; a nest lies there too
    rng = np.random.RandomState(8)
    for (c0, r, n, sd, bone) in (((-.70, 9.30, .35), .62, 74, 1, 'Tree0'), ((.85, 9.02, .55), .46, 48, 2, 'Tree1'), ((-.15, 9.42, .85), .40, 36, 3, 'Tree0'), ((1.45, 8.15, -.55), .30, 26, 4, 'Head'), ((-1.55, 8.10, .55), .32, 26, 5, 'Head'), ((-2.35, 4.95, .35), .44, 44, 6, 'Chest')):
        k.add(leafball(c0, r, n, .36, sd, share='leafy'), bone)
        for i in range(max(3, int(r * 11))):
            a_, y_ = rng.uniform(0, 2 * np.pi), rng.uniform(-.1, .85)
            o = nz(np.array([np.cos(a_), y_, np.sin(a_) - .35]))
            k.add(knit(camellia(rng.uniform(.13, .18), i * .7, inner=False), facing(nz(o + [0, .1, -.2])), np.array(c0) + o * r * 1.0), bone)
    for c0, c1 in (((-.62, 8.75, .35), (-.72, 9.25, .35)), ((.85, 8.60, .55), (.86, 9.0, .55))):
        k.add(tube(spline([c0, (np.array(c0) + c1) / 2 + [.05, 0, .03], c1], 5), np.array([.10, .08, .07, .06, .05]), 6, paint='plain', col='#6a5444', share='trk'), 'Head')
    nc = np.array([.30, 9.34, -.50])
    nn = facing(nz(np.array([.18, 1., -.42])), (0, 0, 1))
    t = np.linspace(0, 2 * np.pi, 13)[:-1]
    for r, h, s in ((.36, .02, 1), (.33, .11, 2), (.37, .17, 3)):
        m = fur_ring(np.stack([np.cos(t) * r, np.sin(t) * r, 0 * t + h], 1), .075, 6, 22, bump=.45, seed=s, paint='rope', turns=40, col='#a5804a', dark='#5a3d22', share='nest')
        k.add(m.xform(R=nn, t=nc), 'Head')
    for i in range(3):
        a_ = i * 2.1 + .4
        k.add(sphere((0, 0, 0), .105, 10, 7, 'plain', (1, 1, 1.3), col='#dff0ea', share='egg').xform(R=nn, t=nc + nn @ np.array([np.cos(a_) * .13, np.sin(a_) * .13, .14])), 'Head')
    # straw rope round the hat
    t = np.linspace(0, 2 * np.pi, 41)
    k.add(tube(np.stack([np.sin(t) * 1.56, 8.10 + .03 * np.sin(t * 3), .07 + np.cos(t) * 1.52], 1), .085, 7, cap=False, paint='rope', turns=52, col='#dcc48a', dark='#7c6236'), 'Head')
    for i in range(5):
        an = np.pi + (i - 2) * .50
        o = np.array([np.sin(an), 0, np.cos(an)])
        q = o * 1.62 + [0, 8.06, .07]
        k.add(ribbon(spline([q, q + o * .07 + [0, -.16, 0], q + o * .22 + [.05 * (-1) ** i, -.30, 0], q + o * .34 + [-.04 * (-1) ** i, -.56, 0]], 6), o, .19, .008, 'plain', col='#fbf8ee', share='pap'), 'Head')
    k.finish(out, 2048, 118, outline=1., grain=2.4, ao=1.3)


ALL = dict(crab=crab, straw=straw, buldol=buldol, mongdol=mongdol, harubang=harubang)

if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for n in (sys.argv[2].split(',') if len(sys.argv) > 2 else ALL):
        ALL[n](sys.argv[1])
