"""하늘나루: a pier that runs out into the air, and 하늘배, the ship that sails from land to land."""
import numpy as np
from kit import *
import arch as A
import extra as E

WOOD, DARK, RED, IVORY = '#d9a878', '#a87552', '#c2452f', '#f6eeda'
FIVE = ('#3fae86', '#e2492f', '#f2c23c', '#f4f2ea', '#3a66c4')


def beam(K, a, b, r, seg=6, layer=PILLAR, c=DARK, coll=True):
    K.add(tube(np.array([a, b], float), r, seg, up=(.13, 1, .07)), layer, c, 50, uv='st', scale=(.5, max(1., np.linalg.norm(np.subtract(a, b)) / 1.2)), coll=coll)


def rope(K, a, b, sag=.4, r=.020, n=9, c='#b89668'):
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, n)[:, None]
    K.add(tube(a + (b - a) * t - np.array([0, 4 * sag, 0]) * t * (1 - t), r, 4, up=(.1, 1, .05)), WHITE, c, 60, coll=False)


def taegeuk(K, xf, r, cs, layer=WHITE):
    """the three powers, turning into each other"""
    q = np.linspace(0, 1, 9)
    for k, c in enumerate(cs):
        a = np.linspace(0, 2 * np.pi / 3, 7)[None] + k * 2 * np.pi / 3 + np.arccos(q)[:, None]
        P = np.stack([np.cos(a) * q[:, None] * r, np.sin(a) * q[:, None] * r, np.zeros_like(a)], -1)
        g = sheet(P)
        n = np.cross(g.v[g.f[:, 1]] - g.v[g.f[:, 0]], g.v[g.f[:, 2]] - g.v[g.f[:, 0]])
        K.add(g if n[:, 2].sum() > 0 else flip(g), layer, c, 0, xf=xf, coll=False, uv='st', scale=(1, 1))


def hongsal(w=3.2, h=4.4):
    """red gate of two posts and a row of arrows"""
    K = Kit()
    for s in (-1, 1):
        K.add(cyl(.17, .15, h, 10, s * w / 2), PILLAR, RED, 50, uv='st', scale=(1, 3))
        K.add(cyl(.27, .24, .45, 10, s * w / 2), GRANITE, '#efe6d6', 40)
        K.add(cyl(.18, .03, .26, 10, s * w / 2, h), WHITE, '#f2c23c', 40, coll=False)
    for y in (h - .35, h - .95):
        K.add(bx(w + .7, .13, .13, 0, y, 0, .02), PILLAR, RED, 20, coll=False)
    for i in range(11):
        x = (i - 5) * w / 11.6
        K.add(cyl(.028, .028, 1.25, 5, x, h - 1.1), WHITE, RED, 40, coll=False)
        K.add(cyl(.055, .004, .24, 5, x, h + .15), WHITE, '#f2c23c', 40, coll=False)
    for s in (0, 1):                                    # the round sign of the three powers
        taegeuk(K, T(0, h - .60, 0, 180 * s) @ T(0, 0, .072), .30, ('#e2492f', '#3a66c4', '#f2c23c'))
    K.add(lath([(0, .06), (.35, .06), (.35, -.06), (0, -.06)], 20), PILLAR, RED, 20, xf=T(0, h - .60, 0, 0, 1, 90), coll=False)
    return K


def pier(L=18., w=2.8, drop=None, seed=0):
    """planks along +z that end in a landing stage; drop(z) tells how deep the ground lies under it"""
    K = Kit()
    r = np.random.default_rng(seed + 5)
    drop = drop or (lambda z: 5.)
    n = int(L / .42)
    for i in range(n):
        z = (i + .5) * L / n
        K.add(bx(w + r.uniform(-.10, .10), .075, L / n - .018, r.uniform(-.03, .03), -.075 + r.uniform(-.008, .008), z), PLANK, WOOD, 0, var=.22, uv='box')
    e = 5.4                                             # the stage at the end
    for i in range(int(e / .42)):
        x = -e / 2 + (i + .5) * .42
        K.add(bx(.408, .085, 4.2, x, -.075 + r.uniform(-.008, .008), L + 2.1 + r.uniform(-.05, .05)), PLANK, WOOD, 0, var=.22)
    for s in (-1, 1):
        beam(K, (s * w * .36, -.20, 0), (s * w * .36, -.20, L + 4), .12)
        zs = np.arange(2.6, L + 1, 3.6)
        for z in zs:
            d = max(1.2, min(drop(z) + .6, 16.))
            beam(K, (s * w * .44, .0, z), (s * (w * .44 + d * .045), -d, z), .13, 7)
            if d > 2.2:
                beam(K, (s * w * .44, -.25, z), (0, -min(d * .5, 2.6), z), .065, 5)
        for z in (L + .3, L + 3.9):
            d = max(1.2, min(drop(z) + .6, 16.))
            beam(K, (s * e * .45, .0, z), (s * (e * .45 + d * .05), -d, z), .15, 7)
            beam(K, (s * e * .45, -.25, z), (0, -min(d * .5, 3.2), z), .075, 5)
        q = [np.array([s * (w / 2 - .06), 0, z]) for z in np.arange(.6, L - .4, 2.35)]
        for p in q:
            K.add(cyl(.065, .055, 1.02, 7, *p), PILLAR, DARK, 50)
            K.add(sphere(p + [0, 1.05, 0], .075, 7, 5), WHITE, '#f2c23c', 60, coll=False)
        for a, b in zip(q[:-1], q[1:]):
            rope(K, a + [0, .92, 0], b + [0, .92, 0], .10, .026)
            rope(K, a + [0, .50, 0], b + [0, .50, 0], .08, .020)
        c = [np.array([s * e / 2 * .96, 0, z]) for z in (L + .1, L + 2.1, L + 4.0)]
        for p in c[:2]:
            K.add(cyl(.075, .06, 1.02, 7, *p), PILLAR, DARK, 50)
        rope(K, c[0] + [0, .92, 0], c[1] + [0, .92, 0], .08, .026)
        K.add(cyl(.17, .14, .62, 9, s * 2.35, 0, L + 3.85), PILLAR, DARK, 40)                 # bollards
        K.add(lath([(.15, .36), (.20, .33), (.20, .24), (.15, .21)], 9), CLOTH, '#c9a878', 40, xf=T(s * 2.35, .05, L + 3.85), coll=False)
        # a tall lamp on both sides
        x, z = s * 2.45, L + .25
        K.add(cyl(.085, .06, 3.5, 7, x, 0, z), PILLAR, DARK, 50)
        K.add(bx(.8, .07, .07, x - s * .30, 3.3, z), PILLAR, DARK, 0, coll=False)
        A.lantern(K, x - s * .62, 2.75, z, 1.25)
    # wares waiting for the ship, a bell to call it
    K.merge(E.crate(.8), T(-1.75, 0, L + 1.2, 12))
    K.merge(E.crate(.6), T(-1.65, .8, L + 1.25, 40))
    K.merge(E.crate(.55), T(-1.05, 0, L + .75, -20))
    A.jar(K, 1.85, L + 1.05, .62, 3)
    A.jar(K, 1.35, L + .65, .46, 5)
    return K


def bell():
    K = Kit()
    for s in (-1, 1):
        K.add(cyl(.09, .07, 2.3, 7, s * .62), PILLAR, RED, 50)
    K.add(bx(1.7, .12, .16, 0, 2.2, 0, .03), PILLAR, RED, 20)
    A.roof(K, 1.9, .9, 2.32, .42, 'gable', rows=True, rafters=False)
    K.add(lath([(0, .72), (.10, .72), (.17, .66), (.21, .40), (.24, .10), (.25, 0), (.21, 0), (.17, .3)], 14), WHITE, '#9a8448', 40, xf=T(0, 1.42, 0), coll=False)
    K.add(cyl(.02, .02, .14, 5, 0, 2.12, 0), WHITE, '#4a3526', 0, coll=False)
    K.add(tube(np.array([(-.5, 1.62, .45), (.5, 1.62, .45)]), .055, 7, up=(0, 1, 0)), PILLAR, DARK, 40, coll=False)
    return K


def sail(K, x, y0, W, H, ry, belly=.55, stripe=True, seed=0):
    """a battened sail: cloth between bamboo ribs, five colours along its foot"""
    n, m = 7, 7
    R, S_ = n * 2 + 1, m
    P = np.zeros((R, S_, 3))
    for i in range(R):
        t = i / (R - 1)
        for k in range(S_):
            u = k / (S_ - 1)
            wd = W * (1 - .16 * t ** 1.5)
            P[i, k] = ((u - .42) * wd, y0 + t * H + .10 * u * t, np.sin(u * np.pi) * belly * (.6 + .4 * np.sin(t * np.pi)) + (.05 if i % 2 else 0.) + .02 * np.sin(k * 2 + seed))
    xf = T(x, 0, 0, ry)
    st = np.stack(np.meshgrid(np.linspace(0, W / 1.2, S_), np.linspace(0, H / 1.2, R)), -1).reshape(-1, 2)
    m0 = sheet(P)
    t = np.repeat(np.linspace(0, 1, R), S_)
    u = np.tile(np.linspace(0, 1, S_), R)
    col = np.tile(hexc(IVORY), (R * S_, 1)) * (1 - .10 * (np.arange(R) % 2 == 0).repeat(S_)[:, None])
    wnd = .30 * np.sin(u * np.pi) * np.sin(np.clip(t, .05, .95) * np.pi)
    for f_ in (m0, flip(m0)):
        K.add(f_, CLOTH, col, 60, xf=xf, wind=wnd, coll=False, uv=st)
    for i in range(0, R, 2):                              # ribs
        for s in (-1, 1):
            K.add(tube(P[i] + [0, 0, s * .035], .038 if i in (0, R - 1) else .024, 5, up=(0, 1, 0)), PILLAR, '#c99a5c', 50, xf=xf, coll=False, uv='st', scale=(.4, 4))
    if stripe:                                            # five coloured panels on the lowest field, a round mark above
        for i, c in enumerate(FIVE):
            a, b = i / 5, (i + 1) / 5
            j = lambda u_, i_: np.array([np.interp(u_, np.linspace(0, 1, S_), P[i_, :, q]) for q in range(3)])
            for s in (-1, 1):
                o = np.array([0, 0, s * .022])
                q = np.array([[j(a + (b - a) * e, i_) + o for e in (0, .5, 1)] for i_ in (0, 1, 2)])
                g = sheet(q)
                K.add(g if s < 0 else flip(g), CLOTH, c, 60, xf=xf, coll=False, uv='st', scale=(1, 1))
        c = np.array([np.interp(.5, np.linspace(0, 1, S_), P[8, :, q]) for q in range(3)])
        for s in (-1, 1):
            taegeuk(K, xf @ T(c[0], c[1], c[2] + s * .07, 0 if s > 0 else 180), W * .18, ('#d8412f', '#3a66c4', '#f2c23c'), CLOTH)


def fan(K, o, ry, tilt, R=3.4, spread=100., n=8, c=IVORY, edge='#3fae86'):
    """a wing of paper on bamboo ribs, spread like a folding fan"""
    a = np.radians(np.linspace(-spread / 2, spread / 2, n * 2 + 1))
    ring = []
    for q, rr in enumerate((.55, R * .55, R * .84, R)):
        z = np.array([.06 if i % 2 else 0. for i in range(len(a))])
        ring.append(np.stack([np.cos(a) * rr, np.sin(a) * rr, z - .10 * (rr / R) ** 2 * np.cos(a * 2)], 1))
    P = np.array(ring)
    xf = T(*o, ry) @ T(0, 0, 0, 0, 1, tilt)
    m = sheet(P)
    wnd = np.repeat([0, .1, .2, .3], len(a))
    col = np.repeat([hexc(c), hexc(c), hexc(edge), hexc(edge)], len(a), 0)
    for f_ in (m, flip(m)):
        K.add(f_, CLOTH, col, 60, xf=xf, wind=wnd, coll=False, uv='st', scale=(4, 2))
    for i in range(0, len(a), 2):
        K.add(tube(np.array([(0, 0, 0), P[3, i] * 1.03]), [.045, .020], 5, up=(.1, .2, 1)), PILLAR, '#b98a4c', 50, xf=xf, coll=False)
    K.add(sphere((0, 0, 0), .16, 9, 7), WHITE, '#d8a53c', 60, xf=xf, coll=False)


def ship():
    """the ship lies along x, bow at +x, deck at y = 0; people come aboard over the side at -z"""
    K = Kit()
    n = 23
    x = np.linspace(-7.4, 7.4, n)
    u = x / 7.4
    top = np.interp(u, (-1, -.7, -.3, .3, .7, 1), (1.75, 1.55, 1.5, 1.5, 1.42, 1.15)) + .55            # half width at the rail
    bot = np.interp(u, (-1, -.6, 0, .6, 1), (.95, 1.15, 1.25, 1.10, .60))
    hi = .80 + 1.25 * np.abs(u) ** 2.6 + .35 * np.clip(-u, 0, 1) ** 4                                   # rail
    lo = -1.85 + 1.55 * np.abs(u) ** 3.0
    x2 = x + .9 * np.sign(u) * 0
    # strakes: overlapping planks from the keel to the rail
    m = 6
    for s in (-1, 1):
        for j in range(m):
            t0, t1 = j / m, (j + 1.12) / m
            prof = lambda t: (np.sin(np.clip(t, 0, 1) * np.pi / 2) ** .8)
            P = []
            for t, o in ((t0, .075), (t0, .0), (t1, .0)):
                w_ = bot + (top - bot) * prof(t) + o
                P.append(np.stack([x2 * (1 + .055 * t), lo + (hi - lo) * t, s * w_], 1))
            q = sheet(np.array(P))
            c = WOOD if j < m - 1 else '#8f3a2a'
            K.add(q if s < 0 else flip(q), PLANK, c, 25, uv=np.stack([np.tile(x / 1.0, 3), np.repeat([.0, .05, .45], n) + j * .37], 1), var=.16)
        # inside of the bulwark and the rail
        P = np.array([np.stack([x2 * 1.05, hi, s * (top - .02)], 1), np.stack([x2 * 1.03, np.minimum(hi - .1, 0 * hi - .02), s * (top - .22)], 1)])
        q = sheet(P)
        K.add(q if s < 0 else flip(q), PLANK, '#c59468', 25, uv=np.stack([np.tile(x, 2), np.repeat([0, .8], n)], 1))
        gap = np.abs(x + .2) < 1.2
        for a, b in ((0, n),) if s > 0 else ((0, int(np.flatnonzero(gap)[0]) + 1), (int(np.flatnonzero(gap)[-1]), n)):
            K.add(tube(np.stack([x2 * 1.055, hi + .05, s * (top + .02)], 1)[a:b], .085, 6, up=(0, 1, 0)), PILLAR, RED, 40, uv='st', scale=(.4, 6))
        # stanchions
        for i in range(1, n - 1, 2):
            K.add(tube(np.array([(x2[i] * 1.03, .0, s * (top[i] - .16)), (x2[i] * 1.05, hi[i], s * (top[i] - .03))]), .045, 5, up=(1, 0, 0)), PILLAR, DARK, 40, coll=False)
        # eyes of the ship: gold studs along the top plank
        for i in range(2, n - 2, 2):
            K.add(sphere((x2[i] * 1.05, hi[i] - .20, s * (top[i] + .02)), .055, 7, 5), WHITE, '#e8b84a', 60, coll=False)
    # bottom, bow and stern boards
    q = np.array([np.stack([x2, lo, bot], 1), np.stack([x2, lo - .12 * (1 - u ** 2), bot * 0], 1), np.stack([x2, lo, -bot], 1)])
    K.add(flip(up(sheet(q))), PLANK, '#a87552', 25, uv='st', scale=(12, 2))
    for i, e in ((-1, 1), (0, -1)):
        t = np.linspace(0, 1, 6)
        w_ = bot[i] + (top[i] - bot[i]) * np.sin(t * np.pi / 2) ** .8
        yy = lo[i] + (hi[i] - lo[i]) * t
        P = np.array([[(x2[i] * (1 + .055 * a) + e * .10 * np.sin(a * np.pi), y, z * w) for z in (-1, -.5, 0, .5, 1)] for a, y, w in zip(t, yy, w_)])
        g = sheet(P)
        fn = np.cross(g.v[g.f[:, 1]] - g.v[g.f[:, 0]], g.v[g.f[:, 2]] - g.v[g.f[:, 0]])
        g = g if fn[:, 0].sum() * e > 0 else flip(g)
        K.add(g, PLANK, '#b8402c', 25, uv='st', scale=(3, 2))
        K.add(flip(g), PLANK, '#8a5a3c', 25, uv='st', scale=(3, 2))
        K.add(tube(P[-1] + [0, .05, 0], .10, 6, up=(0, 1, 0)), PILLAR, '#e0a83a', 40)
        taegeuk(K, T(x2[i] * 1.035 + e * .14, (lo[i] + hi[i]) / 2 + .15, 0, 90 * e), .46, ('#f2c23c', '#3a66c4', '#f4f2ea'))
    # deck
    k = np.abs(x) < 6.9
    D = np.array([np.stack([x2[k], np.zeros(k.sum()), s * (top[k] - .20)], 1) for s in (-1, 1)])
    K.add(up(sheet(D)), PLANK, '#e2b98d', 20, uv=np.stack([np.tile(x[k], 2), np.concatenate([-(top[k]), top[k]])], 1))
    K.add(flip(up(sheet(D - [0, .12, 0]))), PLANK, '#8a5a3c', 20, uv='st', scale=(8, 3), coll=False)
    # poop with a small cabin
    K.add(bx(3.0, .55, 3.1, -5.35, 0, 0, .04), PLANK, '#cf9a6c', 10)
    for x0, z0 in ((-6.55, 1.15), (-6.55, -1.15), (-4.2, 1.15), (-4.2, -1.15)):
        K.add(cyl(.10, .09, 2.35, 8, x0, .5, z0), PILLAR, RED, 50)
    K.add(bx(2.1, 1.0, .07, -5.4, .55, 1.15), DOOR, '#ffffff', 0, glow=True)
    K.add(bx(2.1, 1.0, .07, -5.4, .55, -1.15), DOOR, '#ffffff', 0, glow=True)
    K.add(bx(2.5, .10, 2.5, -5.4, 2.75, 0), PLANK, DARK, 0)
    R = Kit()
    A.roof(R, 3.5, 3.3, 2.85, .95, 'mix', dan=True)
    K.merge(R, T(-5.4, 0, 0))
    K.add(bx(.45, .28, 1.2, -3.65, 0, 0), PLANK, DARK, 0)
    # masts, sails, ropes
    for xm, h, W, H, ry, y0 in ((-.9, 10.2, 5.2, 6.6, 24, 2.5), (4.3, 7.6, 3.7, 4.7, 24, 2.0)):
        K.add(cyl(.17, .09, h, 9, xm), PILLAR, '#b98458', 50, uv='st', scale=(1, 6))
        K.add(cyl(.27, .24, .5, 9, xm), PILLAR, RED, 40)
        K.add(sphere((xm, h + .05, 0), .15, 8, 6), WHITE, '#e8b84a', 60, coll=False)
        sail(K, xm + .15, y0, W, H, ry, seed=int(xm))
        for s in (-1, 1):
            rope(K, (xm, h - .3, 0), (xm - 1.7, np.interp(xm - 1.7, x, hi), s * np.interp(xm - 1.7, x, top)), .05)
            rope(K, (xm, h - .3, 0), (xm + 1.3, np.interp(xm + 1.3, x, hi), s * np.interp(xm + 1.3, x, top)), .05)
        for i, c in enumerate(FIVE[:3]):                 # streamers
            z = np.linspace(0, 1, 7)
            P = np.array([[(xm - .05 - q * 1.6, h - .1 - i * .22 - .10 * np.sin(q * 5 + i) - w_ * .13, .12 * np.sin(q * 6 + i)) for w_ in (0, 1)] for q in z])
            g = sheet(P)
            for f_ in (g, flip(g)):
                K.add(f_, CLOTH, c, 60, coll=False, wind=np.repeat(z * .8, 2), uv='st', scale=(.2, 1.4))
    # wings of paper
    for s in (-1, 1):
        fan(K, (2.6, .25, s * 2.05), -90 * s + 62 * s, 22 * s, 3.3, 92, c=IVORY, edge='#3fae86')
        fan(K, (-3.4, .15, s * 2.10), -90 * s + 76 * s, 14 * s, 2.7, 86, c=IVORY, edge='#d8412f')
    # rudder, birds at the bow, lanterns
    K.add(extrude_poly([(-.45, -2.0), (.35, -2.2), (.42, .2), (.10, 1.6), (-.12, 1.6), (-.18, .2)], .12, .04), PLANK, '#a87552', 10, xf=T(-7.95, .2, 0), coll=False)
    for s in (-1, 1):
        K.add(cyl(.05, .04, 1.1, 6, 7.35, hi[-1] - .1, s * .62), PILLAR, '#b98458', 40, coll=False)
        A.bird(K, T(7.35, hi[-1] + 1.05, s * .62, -90, 2.0), '#c99a6a')
    K.merge(E.lantern_line((-1.0, 9.4, .0), (7.3, hi[-1] + .4, 0), 7, .8))
    K.merge(E.lantern_line((-1.0, 9.4, .0), (-7.2, hi[0] + .9, 0), 5, .7))
    for s in (-1, 1):
        K.add(cyl(.04, .03, 1.5, 6, -7.2, hi[0], s * 1.3), PILLAR, DARK, 40, coll=False)
        A.lantern(K, -7.2, hi[0] + .95, s * 1.3, 1.3)
    # goods on board, gangway
    K.merge(E.crate(.75), T(1.5, 0, 1.1, 14))
    K.merge(E.crate(.6), T(2.3, 0, 1.2, -8))
    A.jar(K, .6, 1.45, .55, 7)
    K.add(tube(np.array([(3.0, .13, -.9), (3.05, .13, -.9)]), .28, 10, up=(0, 1, 0)), CLOTH, '#c9a878', 40, coll=False)
    K.add(bx(1.5, .07, 1.9, -.2, -.06, -2.55), PLANK, '#d9a878', 0)
    for s in (-1, 1):
        rope(K, (s * 5.4, .9, -1.9), (s * 2.35, .37, -3.25), .35, .035)
    return K


def dock(W, S, dyn, mk, free, a, b, y=None):
    """a harbour from the edge at a out to b: pier, gate, bell, ship, and the places people stand"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = float(np.linalg.norm(d))
    d /= L
    y = W.y(*a) + .06 if y is None else y
    ry = float(np.degrees(np.arctan2(d[0], d[1])))
    M_ = T(a[0], y, a[1], ry)
    at = lambda x, z, h=0.: (M_ @ [x, h, z, 1])[:3]

    def drop(z):
        p = at(0, z)
        g = W.y(p[0], p[2])
        return y - g if W.at('rim', p[0], p[2]) > 0 else 14.
    S.append((pier(L, drop=drop), M_))
    S.append((hongsal(), M_ @ T(0, 0, -.7)))
    S.append((bell(), M_ @ T(1.75, 0, L + 2.9, 90)))
    dyn['ship'] = (ship(), M_ @ T(0, 0, L + 7.1))
    for k in np.arange(-.4, 1.01, .2):                    # the way to the gate stays open too
        p = at(0, k * L)
        free.append((p[0], p[2], 9.))
    p = at(0, L + 7)
    free.append((p[0], p[2], 16.))
    q = at(-.9, L - 2.2)                                  # clear of the sails, so that a talk has room
    mk['npc']['maru'] = [round(float(v), 2) for v in (*q, (ry + 180) % 360)]
    mk['spot']['harbour'] = [round(float(v), 2) for v in at(0, L * .5)] + [round(ry, 1)]
    mk['spot']['ship'] = [round(float(v), 2) for v in at(0, L + 7.1)] + [round(ry, 1)]
