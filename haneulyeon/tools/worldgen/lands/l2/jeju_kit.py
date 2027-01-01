"""Pieces of the second land: black stone that holds the wind off, thatch tied down with rope, guardians with round eyes."""
import numpy as np
from kit import *
import arch as A
import extra as E
from harbour import beam, rope
from ground import noise

B0, B1, B2, B3 = (np.array([1.02, 1., 1.02]) * k for k in (1.0, 1.25, 1.5, 1.8))          # basalt: as painted, and lighter
DRY = '#3d3b42'                         # tint that turns the field stones of the first land black
WOOD, DARK = '#a9805c', '#6b4a38'
FIVE = ['#f7f4ea', '#d8432f', '#3f9a78', '#f2c23c', '#3b62b8']


def batter(w, h, d, x=0, z=0, y=0, k=.10):
    """a wall that leans into itself"""
    a, b = w / 2, d / 2
    c, e = a - k * (w > d) * 1.0, b - k
    v = np.array([(-a, 0, -b), (a, 0, -b), (a, 0, b), (-a, 0, b), (-c, h, -e), (c, h, -e), (c, h, e), (-c, h, e)], float) + [x, y, z]
    f = np.array([(0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 2), (2, 6, 7), (2, 7, 3), (3, 7, 4), (3, 4, 0), (4, 7, 6), (4, 6, 5)])
    return v, f


def pebble(seed, r=.2, flat=.75, n=9):
    return A.rock(seed + 500, r, flat, n)


def crown_stones(K, x0, x1, y, z, seed, size=.19, gap=.34):
    """loose stones along the top of a wall"""
    r = np.random.default_rng(seed)
    x = x0
    while x < x1:
        s = size * (.75 + .6 * r.random())
        K.add(pebble(int(r.integers(0, 24)), s, .8, 8), BASALT, B1 * (.9 + .35 * r.random()), 20, xf=T(x, y - s * .15, z + r.normal() * .03, r.random() * 360), coll=False)
        x += gap * (.8 + .5 * r.random())


def doldam(L, h=1.1, seed=0):
    """a straight piece of field wall along x"""
    K = Kit()
    K.add(batter(L, h, .62, k=.07), STONES, DRY, 0, scale=1.25)
    crown_stones(K, -L / 2 + .15, L / 2, h, 0, seed)
    return K


def doldam_run(W, P, h=1.05, seed=0, step=2.6):
    """a field wall that follows the ground along points P (x, z), in world space"""
    K = Kit()
    r = np.random.default_rng(seed)
    P = np.asarray(P, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(int(L[-1] / step), 1)
    t = np.linspace(0, L[-1], n + 1)
    Q = np.stack([np.interp(t, L, P[:, i]) for i in (0, 1)], 1)
    d = nz(np.gradient(Q, axis=0))
    s = np.stack([-d[:, 1], d[:, 0]], 1)
    y = np.array([W.y(*q) for q in Q])
    hh = h * (1 + r.normal(size=n + 1) * .05)
    prof = [(-.31, -.35), (-.24, 1.), (.24, 1.), (.31, -.35)]
    V = np.array([[(q[0] + e[0] * a, yy + (b * hj if b > 0 else b), q[1] + e[1] * a) for a, b in prof] for q, e, yy, hj in zip(Q, s, y, hh)])
    f = []
    for i in range(n):
        for k in range(3):
            a, b, c, e = i * 4 + k, i * 4 + k + 1, (i + 1) * 4 + k + 1, (i + 1) * 4 + k
            f += [(a, b, c), (a, c, e)]
    f = np.array(f)
    v = V.reshape(-1, 3)
    cen = (v[f].mean(1) - np.repeat(np.c_[(Q[:-1] + Q[1:])[:, :1] / 2, (y[:-1] + y[1:])[:, None] / 2, (Q[:-1] + Q[1:])[:, 1:] / 2], 6, 0))
    bad = (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * cen).sum(1) < 0
    f[bad] = f[bad][:, ::-1]
    for j, (a, b) in enumerate(((0, 2), (2, 4), (4, 6))):
        pass
    K.add((v, f), STONES, DRY, 0, scale=1.25)
    for i in range(n):
        m = 3
        for k in range(m):
            u = (k + r.random() * .7) / m
            sz = .17 * (.8 + .7 * r.random())
            c = lerp(Q[i], Q[i + 1], u)
            K.add(pebble(int(r.integers(0, 24)), sz, .8, 8), BASALT, B1 * (.85 + .4 * r.random()), 20, xf=T(c[0], lerp(y[i] + hh[i], y[i + 1] + hh[i + 1], u) - sz * .12, c[1], r.random() * 360), coll=False)
    return K


def house(w=7.6, d=4.6, seed=0, lit=True, goods=True):
    """low house of black stone; the front is wood and paper, the straw roof is tied with a net of rope"""
    K = Kit()
    r = np.random.default_rng(seed + 40)
    h, t = 2.0, .55
    K.add(batter(w + 1.1, .28, d + 1.7, k=.04), BASALT, B1, 20)
    y = .28
    K.add(batter(w, h, t, 0, -d / 2 + t / 2, y), STONES, DRY, 0, scale=1.25)
    for s in (-1, 1):
        K.add(batter(t, h, d, s * (w / 2 - t / 2), 0, y), STONES, DRY, 0, scale=1.25)
        a = w * .24
        K.add(batter(a, h, t, s * (w / 2 - a / 2), d / 2 - t / 2, y), STONES, DRY, 0, scale=1.25)
        K.add(bx(.62, .52, .05, s * (w / 2 - a / 2), y + .95, d / 2 + .0), DOOR, '#ffffff', 0, glow=lit, coll=False, uv=np.array([(0, .5), (0, .5), (0, .2), (0, .2), (.5, .5), (.5, .5), (.5, .2), (.5, .2)]))
        for k in (-1, 1):
            K.add(bx(.06, .62, .10, s * (w / 2 - a / 2) + k * .34, y + .90, d / 2), PILLAR, DARK, 0, coll=False)
        K.add(bx(.78, .07, .12, s * (w / 2 - a / 2), y + 1.50, d / 2), PILLAR, DARK, 0, coll=False)
    o = w * .52                                                        # the open middle: a step, a porch, two doors
    K.add(bx(o, .30, 1.3, 0, y, d / 2 - .45, .03), PLANK, '#c9a27c', 20)
    K.add(bx(1.5, .16, .45, 0, y, d / 2 + .46, .03), BASALT, B2, 20)
    zz = d / 2 - 1.02
    K.add(bx(o, h, .10, 0, y, zz), PLANK, '#a67f5f', 0)
    for s in (-1, 1):
        A.door(K, .98, 1.50, s * .56, y + .32, zz + .07, glow=lit)
        K.add(bx(.16, h, .16, s * o / 2, y, d / 2 - .10), PILLAR, WOOD, 20)
        K.add(bx(.12, h, .12, s * 1.16, y, zz + .06), PILLAR, WOOD, 20, coll=False)
    K.add(bx(o + .3, .16, .18, 0, y + h - .12, d / 2 - .10), PILLAR, WOOD, 20, coll=False)
    K.add(bx(w - .3, .12, d - .3, 0, y + h - .04, 0), PLANK, '#6b4f3c', 0, coll=False)
    A.thatch(K, w + 1.5, d + 1.7, y + h - .02, 1.75, 0, seed)
    a = np.linspace(-1, 1, 15)                                        # stones on ropes hold the eaves down
    for s in (-1, 1):
        for u in a:
            x = u * w * .5
            K.add(pebble(int(abs(u) * 30), .085, .9, 7), BASALT, B2, 20, xf=T(x, y + h - .62 + .05 * np.cos(u * 5), s * (d / 2 + .86)), coll=False)
            K.add(tube(np.array([(x, y + h - .55, s * (d / 2 + .86)), (x, y + h - .02, s * (d / 2 + .80))]), .012, 3, up=(1, 0, 0), cap=False), WHITE, '#b38d55', 0, coll=False)
    if goods:
        k = seed % 4
        if k == 0:
            A.jar(K, -w * .36, d / 2 + .75, .85, 1), A.jar(K, -w * .36 + .55, d / 2 + .9, .62, 2)
        elif k == 1:
            for i in range(6):                                        # fish on a line under the eaves
                fish(K, T(w * .30 + i * .17 - .4, y + 1.66, d / 2 + .18, 90, .8, 0, 90), i)
        elif k == 2:
            basket(K, -w * .35, d / 2 + .8, 1.1), basket(K, -w * .35 + .6, d / 2 + .95, .8)
        else:
            floats(K, T(w * .36, y + .9, d / 2 + .12), 3)
        lantern_ = (o / 2 + .28) * (1 if seed % 2 else -1)
        A.lantern(K, lantern_, y + h - .62, d / 2 + .42, .8, '#3aa7b8', '#f4f0e4')
    return K


def fish(K, xf, k=0):
    c = ['#9fb4c4', '#c9a27c', '#8fa6b0'][k % 3]
    v = np.array([(-.26, 0, 0), (-.05, .085, 0), (-.05, -.085, 0), (.18, 0, 0), (.30, .09, 0), (.30, -.09, 0), (-.04, 0, .045), (-.04, 0, -.045)], float)
    f = np.array([(0, 6, 1), (0, 2, 6), (1, 6, 3), (2, 3, 6), (0, 1, 7), (0, 7, 2), (1, 3, 7), (2, 7, 3), (3, 4, 5), (3, 5, 4)])
    K.add((v, f), WHITE, c, 20, xf=xf, coll=False, var=.2, wind=.10)


def squid(K, xf, k=0):
    """opened and hung out to dry"""
    s = np.array([(0, .30), (.15, .20), (.10, .16), (.11, -.10), (.13, -.34), (.06, -.18), (.03, -.38), (-.01, -.19), (-.05, -.36), (-.07, -.17), (-.14, -.33), (-.11, -.10), (-.10, .16), (-.15, .20)], float)
    v = np.c_[s, np.zeros(len(s))]
    v = np.vstack([[(0, 0, 0)], v])
    f = np.array([(0, i + 1, (i + 1) % 14 + 1) for i in range(14)])
    for fl in (f, f[:, ::-1]):
        K.add((v, fl), WHITE, ['#f3ddc4', '#ecd0b4', '#f8e8d4'][k % 3], 0, xf=xf, coll=False, wind=np.clip((.3 - v[:, 1]) * .5, 0, .3))


def rack(n=7, seed=0):
    """squid in the sea wind"""
    K = Kit()
    L = n * .46 + .4
    for s in (-1, 1):
        beam(K, (s * L / 2, -.1, -.35), (s * L / 2, 2.05, .02), .05, 5), beam(K, (s * L / 2, -.1, .35), (s * L / 2, 2.05, -.02), .05, 5)
    for y, z in ((1.92, 0.), (1.25, .18)):
        beam(K, (-L / 2 - .2, y, z), (L / 2 + .2, y, z), .032, 5, coll=False)
        for i in range(n):
            squid(K, T(-L / 2 + .42 + i * .46, y - .33, z, 0, 1., 0, (i * 37 % 11 - 5)), i + seed)
    return K


def basket(K, x, z, s=1., y=0., full='shell'):
    K.add(lath([(.24, 0), (.33, .16), (.34, .30), (.30, .30), (.28, .12), (0, .10)], 12), WEAVE, '#d9b87e', 40, xf=T(x, y, z, 0, s), coll=False)
    K.add(tube(spline([(-.32, .28, 0), (-.22, .58, 0), (.22, .58, 0), (.32, .28, 0)], 9), .018, 4, up=(0, 0, 1)), WHITE, '#a8824c', 50, xf=T(x, y, z, x * 90, s), coll=False)
    r = np.random.default_rng(int(abs(x * 31 + z * 17)) + 3)
    for i in range(7):
        a, d = i * 2.4, .17 * (i / 7) ** .5
        c = {'shell': ['#8a7d74', '#b9a596', '#6f8f96', '#d8c4b0'], 'fruit': ['#ff9a2a', '#ffae38', '#f78a1e', '#ffa43a'], 'urchin': ['#3a2c40', '#4a3450', '#2c2434', '#3a2c40']}[full][i % 4]
        K.add(sphere((np.cos(a) * d, .25 + .05 * (i == 0), np.sin(a) * d), .085 + .02 * r.random(), 7, 5, scale=(1, .7 if full == 'shell' else .95, 1)), WHITE, c, 50, xf=T(x, y, z, 0, s), coll=False)


def floats(K, xf, n=3):
    """the divers' gourds with their nets, hung on the wall"""
    for i in range(n):
        q = xf @ T(-.45 * i, .1 * (i % 2), .05)
        K.add(sphere((0, 0, 0), .20, 11, 8, scale=(1, 1, .9)), WHITE, ['#f2a33a', '#f4f0e4', '#e8573a'][i % 3], 60, xf=q, coll=False)
        K.add(tube(np.stack([.19 * np.cos(np.linspace(0, 6.283, 11)), np.zeros(11), .19 * np.sin(np.linspace(0, 6.283, 11))], 1), .016, 4, up=(0, 1, 0), cap=False), WHITE, '#8a6a42', 60, xf=q, coll=False)
        v = np.array([[(np.cos(a) * rr, -.16 - yy, np.sin(a) * rr * .6) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)] for rr, yy in ((.17, 0), (.20, .18), (.13, .38), (.02, .48))])
        K.add(loft(v, True), WEAVE, '#4f8f8a', 60, xf=q, coll=False, uv='st', scale=(4, 2))


def hareubang(h=2.5, seed=0, mood=0):
    """stone grandfather: soft cap, round eyes, big hands on the belly"""
    K = Kit()
    g = B2 * (1 + .08 * np.sin(seed * 2.1))
    k = h / 2.5
    X_ = T(0, 0, 0, 0, k)
    add = lambda m, t=g, a=45, **q: K.add(m, BASALT, t, a, xf=X_, scale=1.5, **q)
    add(lath([(0, 1.62), (.30, 1.60), (.40, 1.46), (.50, 1.22), (.54, .80), (.52, .42), (.47, .12), (.47, -.20), (0, -.20)], 16))
    add(lath([(0, 2.30), (.20, 2.28), (.33, 2.14), (.38, 1.92), (.37, 1.70), (.30, 1.50), (.27, 1.40)], 16))
    add(lath([(0, 2.60), (.16, 2.57), (.27, 2.47), (.31, 2.32), (.36, 2.22), (.50, 2.15), (.49, 2.08), (.36, 2.10), (.30, 2.10)], 16), g * .92)
    for s in (-1, 1):
        a = np.linspace(0, 2 * np.pi, 11)                                   # eye: a ring around a ball
        add(tube(np.stack([s * .155 + np.cos(a) * .098, 1.975 + np.sin(a) * .098, np.full(11, .335)], 1), .024, 5, up=(0, 0, 1), cap=False), g * .9, 60, coll=False)
        add(sphere((s * .155, 1.975, .318), .078, 10, 7, scale=(1, 1, .75)), g * 1.18, 60, coll=False)
        add(sphere((s * .385, 1.90, -.01), .10, 8, 6, scale=(.42, 1.35, .8)), g, 60, coll=False)
        y = (1.05, .78)[int(s > 0) ^ (seed & 1)]                                # one hand higher than the other
        P = spline([(s * .47, 1.36, -.04), (s * .60, 1.08, .10), (s * .50, y, .36), (s * .17, y - .02, .53)], 9)
        add(tube(P, np.linspace(.145, .105, len(P)), 8, up=(0, 1, 0)), g * 1.02, 60, coll=False)
        for i in range(4):
            add(tube(np.array([(s * .20, y + .085 - i * .055, .545), (s * .02, y + .075 - i * .05, .565)]), .030, 5, up=(0, 1, 0)), g * 1.08, 60, coll=False)
    add(tube(spline([(0, 2.02, .36), (0, 1.90, .405), (0, 1.79, .425)], 7), np.linspace(.040, .078, 7), 7, up=(1, 0, 0)), g * 1.1, 60, coll=False)
    m = spline([(-.11, 1.675 - .02 * mood, .352), (0, 1.66 + .02 * mood, .372), (.11, 1.675 - .02 * mood, .352)], 7)
    add(tube(m, .024, 5, up=(0, 1, 0)), g * .72, 60, coll=False)
    r = np.random.default_rng(abs(seed))                                      # moss on the cap and the shoulders
    for i in range(9):
        a = r.random() * 6.28
        y, q = ((2.46, .27) if i % 2 else (1.44, .40))
        K.add(pebble(i, .10, .4, 7), MOSS, '#8fae58', 30, xf=X_ @ T(np.cos(a) * q, y, np.sin(a) * q, r.random() * 360), coll=False)
    return K


def cairn(h=3.4, seed=0):
    """a tower of field stones that turns bad luck away, a long stone looking out from the top"""
    K = Kit()
    r = np.random.default_rng(abs(seed) + 9)
    n = int(h / .36)
    for i in range(n):
        R = lerp(1.38, .58, i / (n - 1))
        m = max(int(R * 2 * np.pi / .50), 5)
        for j in range(m):
            a = (j + (i % 2) * .5 + r.normal() * .08) / m * 2 * np.pi
            s = .27 * (.85 + .3 * r.random())
            K.add(A.rock(int(r.integers(0, 24)) + 700, s, .95, 15), BASALT, B1 * (.80 + .55 * r.random()), 34, xf=T(np.cos(a) * (R - .17), i * .36 + .05, np.sin(a) * (R - .17), np.degrees(-a) + r.normal() * 15, (.8, 1.0, 1.15)), coll=False)
    K.add(cyl(1.28, .55, h, 9, 0, 0, 0), BASALT, B0 * .7, 20)
    K.add(lath([(0, .95), (.10, .93), (.15, .78), (.12, .60), (.20, .44), (.19, .10), (.16, 0)], 9), BASALT, B2, 50, xf=T(0, h, 0), coll=False)
    for s in (-1, 1):
        K.add(sphere((s * .055, .77, .125), .028, 7, 5), WHITE, '#1e2026', 60, xf=T(0, h, 0), coll=False)
    return K


def bulteok(seed=0):
    """where the divers warm themselves: a ring of stone against the wind with a fire in the middle"""
    K = Kit()
    n = 13
    for i in range(n):
        a = (i + .5) / (n + 2) * 2 * np.pi
        q = T(np.sin(a) * 3.2, 0, np.cos(a) * 3.2, np.degrees(a))
        K.add(batter(1.48, 1.45, .6, k=.08), STONES, DRY, 0, xf=q, scale=1.25)
        for j in range(4):
            K.add(pebble(i * 4 + j, .19 + .05 * (j % 2), .8, 8), BASALT, B1 * (.9 + .1 * (j % 3)), 20, xf=q @ T(-.55 + j * .36, 1.43, 0, j * 70), coll=False)
    for i in range(6):
        a = .7 + i * .82
        K.add(pebble(i + 3, .42, .7, 10), BASALT, B1, 20, xf=T(np.sin(a) * 2.0, -.06, np.cos(a) * 2.0, i * 50))
    K.merge(E.campfire(), T(0, 0, 0))
    basket(K, -1.3, 1.9, 1.), basket(K, 2.35, .5, .8)
    floats(K, T(1.9, 1.1, -2.1, -42), 3)
    return K


def raft(seed=0, sail=True):
    """테우: a raft of cedar logs with a rack and a low mast"""
    K = Kit()
    r = np.random.default_rng(seed)
    for i in range(9):
        x = (i - 4) * .30
        L = 5.2 - abs(i - 4) * .22 + r.normal() * .08
        K.add(cyl(.15, .13, L, 8), BARK, ['#d9bf9c', '#cfae86', '#e2caa6'][i % 3], 50, xf=T(x, .15, -L / 2, 0, 1, 90), uv='st', scale=(1, L))
    for z in (-1.7, 0, 1.7):
        beam(K, (-1.4, .33, z), (1.4, .33, z), .06, 6)
    K.add(bx(1.9, .05, 1.5, 0, .74, .2), PLANK, '#d2ab82', 0)
    for s in (-1, 1):
        for z in (-.45, .85):
            beam(K, (s * .88, .30, z), (s * .88, .76, z), .045, 5)
    basket(K, -.45, .1, .9, .79), basket(K, .35, .55, .7, .79, 'urchin')
    beam(K, (0, .2, -1.25), (0, 3.6, -1.3), .065, 7)
    if sail:
        beam(K, (-.95, 3.15, -1.24), (.95, 3.15, -1.24), .035, 5, coll=False)
        K.add(tube(np.array([(-.9, 3.02, -1.2), (0, 2.94, -1.17), (.9, 3.02, -1.2)]), .13, 8, up=(0, 1, 0)), CLOTH, '#f2e6cc', 60, coll=False)
        for x in (-.6, 0, .6):
            K.add(cyl(.145, .145, .05, 8, 0, 0, 0), WHITE, '#a8824c', 40, xf=T(x, 2.98, -1.19, 0, 1, 0, 90), coll=False)
    beam(K, (.5, .5, 2.2), (.9, 1.0, 3.9), .035, 5, coll=False)                 # the long oar
    K.add(bx(.20, .04, .9, 0, 0, 0), PLANK, '#c29a70', 0, xf=T(.95, 1.02, 4.1, 12, 1, -16), coll=False)
    rope(K, (0, 3.5, -1.3), (-1.2, .35, 1.6), .15, .012), rope(K, (0, 3.5, -1.3), (1.2, .35, 1.6), .15, .012)
    return K


def jeongnang(n=3):
    """gate of the island: two stones with holes, and poles that say whether somebody is home"""
    K = Kit()
    for s in (-1, 1):
        K.add(bx(.34, 1.35, .30, s * 1.35, 0, 0, .05), BASALT, B2, 20)
        for i in range(3):
            K.add(cyl(.085, .085, .02, 9), WHITE, '#1e2026', 40, xf=T(s * 1.35 - s * .175, .32 + i * .36, 0, 0, 1, 0, 90), coll=False)
    for i in range(3):
        if i < n:
            beam(K, (-1.55, .32 + i * .36, 0), (1.50, .32 + i * .36, 0), .052, 7, BARK, '#d6b78c')
        else:
            beam(K, (-1.3, .32 + i * .36, 0), (.8, .05, .5 + i * .1), .052, 7, BARK, '#d6b78c', coll=False)
    return K


def lamp_tower(lit=True):
    """도대불: the light that calls the boats home"""
    K = Kit()
    for i, (w, h) in enumerate(((2.6, .7), (2.0, .7), (1.45, .7), (1.0, .55))):
        y = sum((.7, .7, .7, .55)[:i])
        K.add(batter(w, h, w, 0, 0, y, .10), STONES, DRY, 0, scale=1.25)
        K.add(bx(w + .06, .09, w + .06, 0, y + h - .05, 0, .03), BASALT, B2, 20)
    y = 2.65
    for a in range(4):
        b = np.radians(45 + 90 * a)
        beam(K, (np.cos(b) * .34, y, np.sin(b) * .34), (np.cos(b) * .30, y + .82, np.sin(b) * .30), .045, 5, coll=False)
    K.add(cyl(.20, .24, .55, 9, 0, y + .08, 0), WHITE, '#ffe2a0', 60, glow=True, coll=False)
    K.add(lath([(0, 1.32), (.06, 1.28), (.14, 1.12), (.56, .84), (.54, .78), (0, .80)], 8), BASALT, B2, 25, xf=T(0, y, 0), coll=False)
    for i in range(5):
        K.add(bx(.55, .14, .30, 0, i * .28, 1.55 - i * .14, .02), BASALT, B2, 20)
    return K


def cloths(P, Q, n=9, sag=.5, seed=0, L=1.25):
    """wishes: strips of dyed cloth on a rope between two points"""
    K = Kit()
    P, Q = np.asarray(P, float), np.asarray(Q, float)
    rope(K, P, Q, sag, .018)
    r = np.random.default_rng(seed)
    ry = np.degrees(np.arctan2(Q[0] - P[0], Q[2] - P[2])) - 90
    for i in range(n):
        t = (i + .6) / (n + .2)
        c = lerp(P, Q, t) - [0, sag * 4 * t * (1 - t), 0]
        l = L * (.75 + .5 * r.random())
        yy = np.linspace(0, 1, 4)
        v = np.array([(x, -l * u, .05 * np.sin(u * 5 + i)) for u in yy for x in (-.13, .13)])
        f = np.array([t_ for k in range(3) for t_ in ((2 * k, 2 * k + 2, 2 * k + 3), (2 * k, 2 * k + 3, 2 * k + 1))])
        uv = np.array([(x, u * l) for u in yy for x in (0, .26)])
        for fl in (f, f[:, ::-1]):
            K.add((v, fl), CLOTH, FIVE[(i + seed) % 5], 0, xf=T(*c, ry), uv=uv, wind=np.repeat(yy, 2) ** 1.3 * .9, coll=False)
    return K


def altar(seed=0):
    """table of the wind grandmother: cakes, fruit, rice, candles"""
    K = Kit()
    K.add(bx(2.7, .24, 1.2, 0, .52, 0, .04), BASALT, B3, 20)
    for s in (-1, 1):
        K.add(bx(.42, .54, .9, s * .92, 0, 0, .04), BASALT, B2, 20)
    y = .76
    for i in range(3):
        K.add(cyl(.17, .20, .09, 10, -.95 + i * .42, y, .15), WHITE, '#e8dcc4', 40, coll=False)
        c = ['#ff9a2a', '#f7f2e6', '#e86a7a'][i]
        for j in range(4):
            a = j * 2.1
            K.add(sphere((-.95 + i * .42 + np.cos(a) * .07 * (j > 0), y + .15 + .10 * (j == 0), .15 + np.sin(a) * .07 * (j > 0)), .068, 7, 5), WHITE, c, 60, coll=False)
    for i in range(3):
        for j in range(3 - i):
            K.add(bx(.20, .07, .20, .42 + i * .0 + j * .22 + i * .11, y + i * .075, .10, .015), WHITE, ['#f6e3ea', '#dcecc8', '#f7f2e6'][(i + j) % 3], 20, coll=False)
    for s in (-1, 1):
        K.add(cyl(.05, .05, .30, 8, s * 1.18, y, -.25), WHITE, '#f6efe0', 50, coll=False)
        K.add(lath([(0, .13), (.03, .05), (0, 0)], 6, s * 1.18, y + .30, -.25), WHITE, '#ffd27a', 60, glow=True, coll=False)
    K.add(lath([(0, .18), (.10, .17), (.12, .05), (.08, 0), (0, 0)], 10, 0, y, -.18), WHITE, '#8a7a5a', 40, coll=False)
    for i in range(3):
        K.add(cyl(.007, .007, .34, 4, -.03 + i * .03, y + .14, -.18), WHITE, '#c96a4a', 0, coll=False)
    return K


def _pillar(K, x, z, b, h, a, r, tint, green=False, step=2.6):
    """one six-sided column of basalt from b up to h"""
    q = np.arange(6) * np.pi / 3 + r.normal(size=6) * .03
    R = a * (1.0 + r.normal(size=6) * .025)
    px, pz = x + np.cos(q) * R, z + np.sin(q) * R
    tilt = r.normal(size=2) * .035
    yt = h + (px - x) * tilt[0] + (pz - z) * tilt[1]
    m = max(int((h - b) / step), 1)
    side = [np.stack([px + r.normal() * .03, lerp(np.full(6, b), yt, k / m), pz + r.normal() * .03], 1) for k in range(m + 1)]
    f = np.array([t_ for u in range(6) for t_ in ((u, (u + 1) % 6 + 6, (u + 1) % 6), (u, u + 6, (u + 1) % 6 + 6))])
    for k in range(m):
        K.add((np.vstack([side[k], side[k + 1]]), f), BASALT, tint * (.86 + .16 * (k / m) + .05 * r.random()), 0)
    K.add((np.vstack([side[m], [(x, h + .015, z)]]), np.array([(u, 6, (u + 1) % 6) for u in range(6)])), MOSS if green else BASALT, hexc('#9db066') if green else tint * 1.45, 30)


def organ(W, c, rr, falls, notch, seed=9):
    """pillars around the floor of the crater, in groups like the pipes of an organ; world space"""
    r = np.random.default_rng(seed)
    K = Kit()
    a = 1.12
    dx, dz = a * 1.5, a * np.sqrt(3)
    F_ = np.vstack([q[:, :2] for q in falls])
    C_ = []
    for i in range(-24, 25):
        for j in range(-20, 21):
            x, z = c[0] + i * dx, c[1] + (j + .5 * (i % 2)) * dz
            d, th = np.hypot(x - c[0], z - c[1]), np.arctan2(z - c[1], x - c[0])
            if rr[0] < d < rr[1] and np.hypot(*(F_ - (x, z)).T).min() > 4.4 and abs(np.angle(np.exp(1j * (th - notch)))) > .20:
                C_.append((d, th, x, z))
    top, n = {}, 0
    for d, th, x, z in sorted(C_):                                                   # from the floor outwards: nobody stands without a row before him
        g = noise(np.array([np.cos(th) * 2.3 + 9]), np.array([np.sin(th) * 2.3]), 71)[0]              # where the groups stand
        if g < -.12:
            continue
        u = np.array([c[0] - x, c[1] - z]) / d
        face_ = W.y(x + u[0] * a, z + u[1] * a)                                       # the wall where his front leaves it
        before = [t for (px, pz), t in top.items() if (px - x) * u[0] + (pz - z) * u[1] > .5 and np.hypot(px - x, pz - z) < 2.4]
        if face_ > 74.8 and sum(t > face_ - .3 for t in before) < (2 if face_ > 76.5 else 1):
            continue
        k = (d - rr[0]) / (rr[1] - rr[0])
        t = 74 + 2.0 + k * 17 + (g + .12) * 15 * (1 - .3 * k) + r.normal() * 1.0
        t = np.round(max(t, face_ + 1.2) / .45) * .45
        if before:
            t = min(t, max(before) + 7.)
        top[(x, z)] = t
        _pillar(K, x, z, min(face_ - 1.4, 73.4), t, a, r, np.array([1.16, .95, .92]) * (.98 + .30 * r.random()), step=5.)
        n += 1
    print('organ pillars', n)
    return K


def columns(W, lo=(92, -6), hi=(222, 122), seed=5):
    """the coast of black pillars: every cell of a honeycomb rises on its own. world space"""
    r = np.random.default_rng(seed)
    a = 1.02                                        # outer radius
    dx, dz = a * 1.5, a * np.sqrt(3)
    K = Kit()
    V, Fc, Cc, n = [], [], [], 0
    top_of = {}
    cells = []
    for i in range(int((hi[0] - lo[0]) / dx)):
        for j in range(int((hi[1] - lo[1]) / dz)):
            x, z = lo[0] + i * dx, lo[1] + (j + .5 * (i % 2)) * dz
            e = float(W.at('sea', x, z))
            if not (.90 < e < 1.42) or W.at('beach', x, z) > .45 or W.at('rim', x, z) < 5 or W.at('lava', x, z) < 9:
                continue
            g = W.y(x, z)
            ring = [W.y(x + np.cos(t) * 2.4, z + np.sin(t) * 2.4) for t in np.arange(6) * np.pi / 3]
            steep = max(ring) - min(ring)
            if e > 1.0 and steep < 1.5:
                continue
            if e <= 1.0 and r.random() < .25 + 5 * (1.0 - e):
                continue
            cells.append((x, z, g, min(ring), max(ring), e))
    for x, z, g, lo_, hi_, e in cells:
        h = (14.0 - .6 + r.random() ** 1.6 * 3.4) if e <= 1.0 else max(lerp(g, hi_, .55) + r.normal() * .55 + .35, 14.8 + r.random())
        h = np.round(h / .42) * .42
        b = min(lo_, g) - 1.2
        q = np.arange(6) * np.pi / 3 + r.normal(size=6) * .03
        R = a * (1.0 + r.normal(size=6) * .025)
        px, pz = x + np.cos(q) * R, z + np.sin(q) * R
        tilt = r.normal(size=2) * .035
        yt = h + (px - x) * tilt[0] + (pz - z) * tilt[1]
        t = np.array([1.02, 1., 1.015]) * (1.08 + .30 * r.random())
        m = max(int((h - b) / 2.6), 1)
        side = [np.stack([px + r.normal() * .03, lerp(np.full(6, b), yt, k / m), pz + r.normal() * .03], 1) for k in range(m + 1)]
        for k in range(m):
            v = np.vstack([side[k], side[k + 1]])
            f = np.array([t_ for u in range(6) for t_ in ((u, (u + 1) % 6 + 6, (u + 1) % 6), (u, u + 6, (u + 1) % 6 + 6))])
            K.add((v, f), BASALT, t * (.86 + .16 * (k / m) + .05 * r.random()), 0)
        v = np.vstack([side[m], [(x, h + .015, z)]])
        f = np.array([(u, 6, (u + 1) % 6) for u in range(6)])
        green = e > 1.12 and r.random() < .55
        K.add((v, f), MOSS if green else BASALT, (hexc('#9db066') if green else t * 1.45), 30)
    print('basalt columns', len(cells))
    return K


def rock_arch(L=17., w=6., t=2.6, rise=2.2, seed=0):
    """what is left of a roof: a bridge of lava along z"""
    K = Kit()
    r = np.random.default_rng(seed + 77)
    n, m = 15, 14
    V = []
    for i in range(n):
        u = i / (n - 1) * 2 - 1
        yc = rise * (1 - u * u) - 1.4 * abs(u) ** 3
        th = t * (1 + .9 * u * u)
        ww = w * (.80 + .35 * u * u)
        a = np.arange(m) / m * 2 * np.pi
        e = np.stack([np.cos(a) * ww / 2, np.where(np.sin(a) > 0, np.sin(a) * .42, np.sin(a) * th), np.zeros(m)], 1)
        e *= 1 + r.normal(size=(m, 1)) * .13 * (.4 + (np.sin(a) < .2)[:, None])
        e[:, 0] += .35 * np.sin(u * 4.1 + seed)
        V.append(e + [0, yc, u * L / 2])
    V = np.array(V)
    g = loft(V, True)
    c = g.v[g.f].mean(1)
    u = c[:, 2] / (L / 2)
    o = c - np.stack([np.zeros(len(c)), rise * (1 - u * u) - 1.4 * np.abs(u) ** 3 - .5, c[:, 2]], 1)
    if (np.cross(g.v[g.f[:, 1]] - g.v[g.f[:, 0]], g.v[g.f[:, 2]] - g.v[g.f[:, 0]]) * o).sum() < 0:
        g.f = g.f[:, ::-1]
    up_ = np.clip(nz(vnormals(g.v, g.f))[:, 1], -1, 1)
    K.add(g, BASALT, B1[None] * (1 + .25 * up_[:, None]), 42)
    for i in range(14):                                                           # growth on the back, roots hanging through
        x, z = r.normal() * w * .20, (r.random() - .5) * L * .9
        yy = rise * (1 - (z / (L / 2)) ** 2) - 1.4 * abs(z / (L / 2)) ** 3 + .36
        K.add(pebble(i, .8 + .5 * r.random(), .16, 12), MOSS, ['#8fae58', '#a6bd62', '#7a9e50'][i % 3], 60, xf=T(x, yy - .06, z, r.random() * 360), coll=False)
    for i in range(12):
        x, z = (r.random() - .5) * w * .8, (r.random() - .5) * L * .55
        y0 = rise * (1 - (z / (L / 2)) ** 2) - t * .55
        l = .9 + 1.8 * r.random()
        K.add(tube(spline([(x, y0, z), (x + r.normal() * .15, y0 - l * .5, z + r.normal() * .15), (x + r.normal() * .2, y0 - l, z)], 7), np.linspace(.035, .012, 7), 4, up=(1, 0, 0)), BARK, '#c9b79c', 50, coll=False, wind=.15)
    return K


def bridge_stub(seed=0, L=4.6):
    """one end of the old bridge; the fire took the middle. it starts at z=0 and breaks off towards +z"""
    K = Kit()
    r = np.random.default_rng(seed)
    for i in range(6):
        z = i * .78
        y = .42 * np.sin(z / 9.5 * np.pi) * 2.1
        w = 3.1 - (.5 * r.random() if i > 3 else 0)
        K.add(bx(w, .42, .76, r.normal() * .04, y - .42, z + .39, .05), BASALT, B2 * (.9 + .2 * r.random()), 20)
        if i < 5:
            for s in (-1, 1):
                K.add(bx(.30, .62 if i % 2 == 0 else .44, .74, s * 1.45, y, z + .39, .05), BASALT, B2 * (.85 + .25 * r.random()), 20)
    for s in (-1, 1):
        K.add(bx(.55, 1.5, .55, s * 1.5, -.1, -.1, .07), BASALT, B3, 20)
        K.add(sphere((s * 1.5, 1.58, -.1), .24, 10, 7), BASALT, B3, 60, coll=False)
    K.add(batter(3.0, 3.2, 1.6, 0, .7, -3.4, .15), STONES, DRY, 0, scale=1.25)
    for i in range(5):
        K.add(pebble(i + 8, .28 + .2 * r.random(), .8, 10), BASALT, B2, 20, xf=T(r.normal() * .9, -1.2 - r.random(), 4.4 + r.random() * .9, r.random() * 360), coll=False)
    return K


def vent(seed=0, hot=True):
    """a breathing hole of the mountain: warm wind rises from it"""
    K = Kit()
    r = np.random.default_rng(seed + 3)
    for i in range(11):
        a = i / 11 * 2 * np.pi
        s = .48 + .35 * r.random()
        K.add(pebble(i + seed, s, .95, 11), BASALT, B1 * (.8 + .35 * r.random()), 20, xf=T(np.cos(a) * 2.25, -.10, np.sin(a) * 2.25, r.random() * 360))
    for i in range(9):
        a = i / 9 * 2 * np.pi + .3
        K.add(pebble(i + seed + 5, .30 + .15 * r.random(), .8, 9), BASALT, B0 * .9, 20, xf=T(np.cos(a) * 1.45, -.12, np.sin(a) * 1.45, r.random() * 360), coll=False)
    if hot:
        a = np.linspace(0, 2 * np.pi, 15)[:-1]
        v = np.vstack([[(0, .05, 0)], np.stack([np.cos(a) * 1.5, np.full(14, .03), np.sin(a) * 1.5], 1)])
        f = np.array([(0, (i + 1) % 14 + 1, i + 1) for i in range(14)])
        K.add((v, f), LAVA_, '#ffffff', 180, glow=True, coll=False, uv=v[:, [0, 2]] * .3)
    return K


def squat_lantern():
    """a lamp for the lanes: a hollow stone with a flame"""
    K = Kit()
    K.add(bx(.46, .20, .46, 0, 0, 0, .04), BASALT, B2, 20)
    K.add(cyl(.13, .11, .62, 8, 0, .18, 0), BASALT, B2, 40)
    K.add(bx(.44, .12, .44, 0, .78, 0, .03), BASALT, B2, 20)
    for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        K.add(bx(.08, .30, .08, s * .16, .90, t * .16), BASALT, B2, 0, coll=False)
    K.add(bx(.22, .24, .22, 0, .92, 0), WHITE, '#ffd27a', 0, glow=True, coll=False)
    K.add(lath([(0, 1.52), (.09, 1.48), (.20, 1.38), (.34, 1.26), (.33, 1.20), (0, 1.20)], 9), BASALT, B2, 30)
    return K


def fruit_stall():
    K = A.stall(3, '#f2a33a')
    for i in range(3):
        basket(K, -1.1 + i * 1.1, 1.35, 1.05, 0, 'fruit')
    return K


def kelp(n=7):
    """seaweed over a pole"""
    K = Kit()
    beam(K, (-1.6, -.1, 0), (-1.6, 1.5, 0), .05, 5), beam(K, (1.6, -.1, 0), (1.6, 1.5, 0), .05, 5), beam(K, (-1.8, 1.45, 0), (1.8, 1.45, 0), .04, 5)
    r = np.random.default_rng(4)
    for i in range(n * 2):
        x = -1.45 + i * 2.9 / (n * 2 - 1)
        l = .8 + .5 * r.random()
        s = 1 if i % 2 else -1
        yy = np.linspace(0, 1, 4)
        v = np.array([(x + k * .07 * (1 - .4 * u) + .03 * np.sin(u * 9 + i), 1.47 - l * u, s * (.05 + .05 * np.sin(u * 3.1))) for u in yy for k in (-1, 1)])
        f = np.array([t_ for k in range(3) for t_ in ((2 * k, 2 * k + 2, 2 * k + 3), (2 * k, 2 * k + 3, 2 * k + 1))])
        for fl in (f, f[:, ::-1]):
            K.add((v, fl), WHITE, ['#3f5a34', '#54683a', '#2f4a34'][i % 3], 0, wind=np.repeat(yy, 2) * .35, coll=False)
    return K


def paving(R=9., n=64, seed=0):
    """flat slabs of lava laid in a whorl"""
    K = Kit()
    r = np.random.default_rng(seed + 60)
    for i in range(n):
        d, a = R * ((i + .5) / n) ** .5, i * 2.39996
        m = int(r.integers(5, 8))
        q = np.sort(r.random(m) * .5 + np.arange(m)) / m * 2 * np.pi
        s = R / n ** .5 * (.80 + .22 * r.random())
        p = np.stack([np.cos(q) * s, np.sin(q) * s * (.85 + .2 * r.random())], 1)
        K.add(extrude_poly(p, .16, .03), BASALT, B2 * (.85 + .35 * r.random()), 20, xf=T(np.cos(a) * d, .0, np.sin(a) * d, r.random() * 360, 1, -90), scale=1.6)
    return K


def jetty(L=16., w=3.2, h=5.):
    """a mole of fitted black stone along +z, its top at y = 0"""
    K = Kit()
    K.add(batter(w, h, L, 0, L / 2, -h, .45), STONES, DRY, 0, scale=1.25)
    r = np.random.default_rng(6)
    n = int(L / 1.1)
    for i in range(n):
        for s in (-1, 0, 1):
            K.add(bx(w / 3 - .05, .14, 1.05, s * (w - .7) / 3, -.02 + r.normal() * .015, (i + .5) * L / n, .03), BASALT, B2 * (.85 + .3 * r.random()), 20)
    for i in range(3):
        for s in (-1, 1):
            K.add(cyl(.17, .14, .55, 8, s * (w / 2 - .55), .1, 2. + i * (L - 3) / 2), BASALT, B3, 40)
    return K


def landing(up=1.55, w=3.5, L=2.5, h=4.2, seed=0):
    """a small quay of fitted stone: the water lies at z < 0, its floor is y = 0, broad steps climb `up` metres inland along +z"""
    K = Kit()
    r = np.random.default_rng(seed + 90)
    K.add(batter(w, h, L, 0, L / 2, -h, .32), STONES, DRY, 0, scale=1.25)
    for i in range(3):                                                                # slabs of the floor, a broad curb at the water
        for j in range(3):
            K.add(bx(w / 3 - .07, .16, (L - .55) / 3 - .05, (j - 1) * (w - .55) / 3, -.03 + r.normal() * .012, .62 + (i + .5) * (L - .62) / 3, .035), BASALT, B2 * (.85 + .3 * r.random()), 20)
    for j in range(4):
        K.add(bx(w / 4 - .05, .26, .52, (j - 1.5) * (w - .42) / 4, -.06, .34, .05), BASALT, B3 * (.85 + .2 * r.random()), 20)
    n = max(int(round(up / .26)), 2)
    for i in range(n):                                                                # steps between two low cheeks
        K.add(bx(w - 1.15, 1.2, .62, r.normal() * .03, (i + 1) * up / n - 1.2, L + (i + .5) * .44, .04), BASALT, B2 * (.9 + .25 * r.random()), 20)
    for s in (-1, 1):
        for i in range(5):
            z = L - .1 + i * n * .44 / 4
            q = .25 + .08 * r.random()
            K.add(pebble(int(r.integers(0, 24)), q, .95, 10), BASALT, B1 * (.9 + .4 * r.random()), 20, xf=T(s * (w / 2 - .46), max(0, (i - .6) * up / 4) + .02, z, r.random() * 360))
        for i in range(6):                                                            # the foot stands in rough blocks, wet and green at the waterline
            z = -.10 + i * L / 5
            q = .50 + .28 * r.random()
            K.add(pebble(int(r.integers(0, 24)), q, .8, 9), BASALT, B0 * (.8 + .3 * r.random()), 20, xf=T(s * (w / 2 + .05), -.95 + r.normal() * .1, z, r.random() * 360))
    for i in range(5):
        q = .46 + .30 * r.random()
        K.add(pebble(int(r.integers(0, 24)), q, .8, 9), BASALT, B0 * (.8 + .3 * r.random()), 20, xf=T((i - 2) * w / 4.4, -1.05 + r.normal() * .1, -.18, r.random() * 360))
    for s in (-1, 1):                                                                 # mooring posts with a turn of rope, and what belongs to a quay
        K.add(cyl(.15, .12, .62, 9, s * (w / 2 - .42), .1, .36), BARK, '#a98c6c', 40)
        K.add(lath([(.155, 0), (.20, .03), (.155, .06)], 10), WHITE, '#cfae78', 40, xf=T(s * (w / 2 - .42), .34, .36), coll=False)
        K.add(lath([(.15, 0), (.195, .03), (.15, .06)], 10), WHITE, '#c4a06a', 40, xf=T(s * (w / 2 - .42), .41, .36), coll=False)
    K.merge(squat_lantern(), T(w / 2 - .42, .12, L - .25, 8, .86))
    K.add(lath([(.34, 0), (.37, .05), (.34, .10), (.22, .10), (.20, .05), (.22, 0)], 16), WHITE, '#d2b27c', 50, xf=T(-w / 2 + .62, .12, 1.25), coll=False)
    K.add(lath([(.30, 0), (.33, .05), (.30, .10), (.19, .10), (.17, .05), (.19, 0)], 16), WHITE, '#c6a46c', 50, xf=T(-w / 2 + .64, .21, 1.27), coll=False)
    basket(K, -w / 2 + .62, 1.98, .95, .12, 'urchin')
    return K


def bigwall(L=8., h=3.4, seed=0):
    """old rampart against the pirates, fallen in places"""
    K = Kit()
    r = np.random.default_rng(seed + 300)
    n = 4
    hh = h * np.clip(.45 + .75 * r.random(n), .3, 1.)
    for i in range(n):
        K.add(batter(L / n + .12, hh[i] + .5, 1.5, (i - (n - 1) / 2) * L / n, 0, -.5, .16), STONES, DRY, 0, scale=1.25)
        for j in range(3):
            s = .30 + .22 * r.random()
            K.add(pebble(int(r.integers(0, 24)), s, .9, 9), BASALT, B1 * (.85 + .4 * r.random()), 20, xf=T((i - (n - 1) / 2) * L / n + (j - 1) * L / n * .32, hh[i] - s * .1, r.normal() * .25, r.random() * 360))
    for i in range(5):
        s = .35 + .35 * r.random()
        K.add(pebble(int(r.integers(0, 24)), s, .9, 9), BASALT, B1, 20, xf=T((r.random() - .5) * L, -.05, (1.3 + r.random()) * (1 if i % 2 else -1), r.random() * 360))
    K.add(pebble(3, .8, .2, 10), MOSS, '#9db45e', 50, xf=T(L * .2, hh[2] + .05, 0), coll=False)
    return K


def shrine_wood(seed=0):
    """the hall of the wind grandmother: a low roof on crooked posts over a stone with a face"""
    K = Kit()
    K.add(batter(5.2, .40, 4.2, k=.08), BASALT, B1, 20)
    for x, z in ((-1.9, 1.4), (1.9, 1.4), (-1.9, -1.4), (1.9, -1.4)):
        K.add(tube(spline([(x, .3, z), (x * 1.05, 1.3, z * .97), (x * .97, 2.5, z)], 6), np.linspace(.17, .12, 6), 7, up=(0, 0, 1)), BARK, '#c9a98a', 50)
    A.thatch(K, 6.2, 5.2, 2.42, 1.7, 0, seed + 3)
    K.add(bx(4.3, .16, .2, 0, 2.3, 1.4), PILLAR, DARK, 20, coll=False), K.add(bx(4.3, .16, .2, 0, 2.3, -1.4), PILLAR, DARK, 20, coll=False)
    K.add(lath([(0, 1.55), (.25, 1.5), (.45, 1.2), (.52, .6), (.5, 0)], 12), BASALT, B3, 45, xf=T(0, .4, -.95))
    for s in (-1, 1):
        a = np.linspace(.2, np.pi - .2, 6)
        K.add(tube(np.stack([s * .17 + np.cos(a) * .09, 1.52 + np.sin(a) * .045, np.full(6, -.455 + .02)], 1), .018, 5, up=(0, 0, 1)), BASALT, B0 * .5, 40, coll=False)
    K.add(tube(spline([(-.12, 1.28, -.42), (0, 1.245, -.40), (.12, 1.28, -.42)], 5), .018, 5, up=(0, 0, 1)), BASALT, B0 * .5, 40, coll=False)
    K.merge(altar(), T(0, .40, .15, 0, .9))
    for i in range(7):
        K.merge(cloths((-2.0 + .0 * i, 2.25, 1.45), (2.0, 2.25, 1.45), 11, .12, seed, .75), np.eye(4)) if i == 0 else None
    for s in (-1, 1):
        K.add(cyl(.02, .02, 3.6, 5, s * 2.9, 0, 1.9), PILLAR, '#d9c08a', 40, coll=False)
        for j in range(3):
            yy = 3.3 - j * .9
            v = np.array([(0, yy, 0), (0, yy - .75, 0), (.55, yy - .15, .1), (.5, yy - .85, .05)], float) + [s * 2.9, 0, 1.9]
            f = np.array([(0, 1, 3), (0, 3, 2)])
            for fl in (f, f[:, ::-1]):
                K.add((v, fl), CLOTH, FIVE[(j + (s > 0)) % 5], 0, wind=np.array([0, 0, .8, .8]), coll=False)
    return K


def sculptor(seed=0):
    """yard of the stonemason: guardians on their way out of the rock"""
    K = Kit()
    for i, (x, z, h, ry) in enumerate(((-2.6, -1.2, 2.2, 10), (-.9, -1.9, 1.7, -8), (2.7, -1.4, 2.5, -14))):
        K.merge(hareubang(h, i + 5, i - 1), T(x, 0, z, ry))
    K.add(bx(.95, 1.9, .85, .9, 0, -1.8, .09), BASALT, B1, 20)                       # a block, only the cap is done
    K.add(lath([(0, .5), (.16, .47), (.27, .37), (.31, .22), (.5, .05), (.48, 0), (0, 0)], 14), BASALT, B2, 45, xf=T(.9, 1.88, -1.8))
    for i, (x, z, s) in enumerate(((1.7, .9, .55), (-1.9, 1.1, .7), (.1, 1.6, .45), (3.4, .7, .6))):
        K.add(bx(s, s * .8, s * 1.1, x, 0, z, .05), BASALT, B1, 20)
    r = np.random.default_rng(3)
    for i in range(12):
        K.add(pebble(i, .07 + .05 * r.random(), .7, 7), BASALT, B2, 20, xf=T(r.normal() * 1.5, 0, r.normal() * 1.1, i * 50), coll=False)
    K.add(cyl(.03, .03, .7, 6), PILLAR, WOOD, 40, xf=T(-1.9, .62, 1.0, 30, 1, 80), coll=False)
    K.add(bx(.12, .12, .28, 0, 0, 0, .02), WHITE, '#5a6070', 20, xf=T(-1.9 + .0, .60, 1.05, 30), coll=False)
    for s in (-1, 1):
        K.add(cyl(.07, .06, 2.7, 6, s * 3.6, 0, -2.6), PILLAR, WOOD, 40), K.add(cyl(.07, .06, 2.3, 6, s * 3.6, 0, .6), PILLAR, WOOD, 40)
    v = np.array([[(x, 2.72 - .42 * u - .22 * np.sin((x / 7.2 + .5) * np.pi) * np.sin(u * np.pi), lerp(-2.6, .6, u)) for x in np.linspace(-3.7, 3.7, 7)] for u in np.linspace(0, 1, 5)])
    g = sheet(v)
    for q in (g, flip(g)):
        K.add(q, CLOTH, '#f0e2c4', 60, coll=False, uv='st', scale=(5, 3), wind=.10)
    return K


def pyeongsang(w=2.6, d=1.8):
    K = Kit()
    K.add(bx(w, .09, d, 0, .36, 0, .02), PLANK, '#d2ab82', 20)
    for x in (-1, 1):
        for z in (-1, 1):
            K.add(bx(.13, .36, .13, x * (w / 2 - .15), 0, z * (d / 2 - .15)), PILLAR, DARK, 0)
    return K


def buoy_line(n=6):
    """net floats drying on a pole"""
    K = Kit()
    beam(K, (-1.5, -.1, 0), (-1.5, 1.7, 0), .05, 6), beam(K, (1.5, -.1, 0), (1.5, 1.7, 0), .05, 6), beam(K, (-1.7, 1.66, 0), (1.7, 1.66, 0), .04, 6)
    v = np.array([[(x, 1.64 - u * 1.15 - .12 * np.sin((x + 1.4) / 2.8 * np.pi * 2) * u, .04 + .05 * np.sin(x * 4 + u * 3)) for x in np.linspace(-1.4, 1.4, 9)] for u in (0, .33, .66, 1.)])
    g = sheet(v)
    for q in (g, flip(g)):
        K.add(q, WEAVE, '#6aa39a', 60, coll=False, uv='st', scale=(9, 4), wind=np.repeat([0, .1, .2, .3], 9))
    for i in range(n):
        K.add(sphere((-1.2 + i * 2.4 / (n - 1), .50 - .05 * (i % 2), .09), .12, 8, 6), WHITE, ['#f2a33a', '#f4f0e4', '#e8573a'][i % 3], 60, coll=False)
    return K
