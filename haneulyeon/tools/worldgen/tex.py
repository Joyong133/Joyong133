"""Hand-painted style tiling textures for all lands, stacked into one array texture (one 1024 px layer each).  python tex.py <out.png> [layer ...]   (with layer numbers: only those are painted again)"""
import sys
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image

T = 1024
K = T / 512                    # sizes given in pixels were chosen at 512
u, v = np.meshgrid((np.arange(T) + .5) / T, (np.arange(T) + .5) / T)      # v grows downwards in the image
TAU = 2 * np.pi


def hx(s):
    return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255.


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, k):
    k = np.asarray(k)
    return a * (1 - k[..., None]) + b * k[..., None]


def tn(fu, fv, seed=0, x=None, y=None):
    """periodic gradient noise, fu x fv cells per tile"""
    r = np.random.default_rng(seed)
    g = r.random((fv, fu)) * 2 * np.pi
    gx, gy = np.cos(g), np.sin(g)
    x, y = (u if x is None else x) * fu, (v if y is None else y) * fv
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - xi, y - yi
    a, b = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10)
    d = lambda i, j: gx[(yi + j) % fv, (xi + i) % fu] * (fx - i) + gy[(yi + j) % fv, (xi + i) % fu] * (fy - j)
    return ((d(0, 0) * (1 - a) + d(1, 0) * a) * (1 - b) + (d(0, 1) * (1 - a) + d(1, 1) * a) * b) * 1.5


def fb(fu, fv, seed=0, o=4, x=None, y=None):
    s, a, t = 0, 1., 0
    for k in range(o):
        s = s + a * tn(fu * 2 ** k, fv * 2 ** k, seed + k, x, y)
        t += a
        a *= .5
    return s / t


def full(c):
    return np.ones((T, T, 3)) * (hx(c) if isinstance(c, str) else c)


def n(a, b, s, o=4):
    return fb(a, b, s, o)


def soft(a, s):
    return ndi.gaussian_filter(a, s * K, mode='wrap')


def voro(m, seed, jit=.8, warp=0., sy=1.):
    """periodic cells: id, distance to centre, distance to border, offset from the centre"""
    r = np.random.default_rng(seed)
    k = int(round(m ** .5))
    p = np.array([((i + .5 + (r.random() - .5) * jit + (j % 2) * .5) / k, (j + .5 + (r.random() - .5) * jit) / k) for j in range(k) for i in range(k)]) % 1
    al = np.vstack([p + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)]) * [1, sy]
    q = np.stack([u + warp * fb(5, 5, seed + 7, 2), (v + warp * fb(5, 5, seed + 9, 2)) * sy], -1).reshape(-1, 2)
    d, i = cKDTree(al).query(q, 2)
    a, b = al[i[:, 0]], al[i[:, 1]]
    e = ((q - (a + b) / 2) * (b - a)).sum(1) / np.linalg.norm(b - a, axis=1)
    return (i[:, 0] % len(p)).reshape(T, T), d[:, 0].reshape(T, T), -e.reshape(T, T), (q - a).reshape(T, T, 2)


def relief(e, k=1.):
    """light from the upper left over a height field given in tile units"""
    gy, gx = np.gradient(e)
    return np.clip((-gy - gx * .6) * -T * k, -1, 1)


def wood(c0, c1, planks, seed):
    r = np.random.default_rng(seed)
    k = np.floor(u * max(planks, 1)).astype(int)
    off = r.random(max(planks, 1))[k]
    warp = tn(3, 2, seed + 3, u, (v + off) % 1) * .02
    g = fb(26, 2, seed, 4, (u + warp) % 1, (v + off) % 1)
    rings = .5 + .5 * np.sin((u * 14 + 1.3 * tn(4, 2, seed + 5, u, (v + off) % 1)) * TAU)
    col = mix(full(c0), full(c1), np.clip(.5 + g * .8 + (rings - .5) * .30 + (off - .5) * .55, 0, 1))
    col = mix(col, col * .66, ss(.30, .55, g) * .42)
    col = mix(col, col * 1.16, ss(.28, .5, -g) * .35)
    # a few knots
    for _ in range(3 if planks > 1 else 2):
        x, y, s = r.random(), r.random(), .010 + .010 * r.random()
        dx, dy = (u - x + .5) % 1 - .5, (v - y + .5) % 1 - .5
        q = np.hypot(dx / s, dy / s / 2.1)
        col = mix(col, col * .55, ss(1.5, .4, q) * .8)
    if planks > 1:
        f = np.abs(u * planks % 1 - .5) * 2
        col = mix(col, full('#3a2418'), ss(.945, .99, f) * .85)
        col = mix(col, col * 1.22, ss(.84, .91, f) * ss(.945, .915, f) * .6)
    return col


def stones(m, seed, pal, mortar, gap=.010, warp=.03, rnd=.022, moss=None):
    i, d, e, o = voro(m, seed, .75, warp)
    r = np.random.default_rng(seed + 1)
    c = np.array([hx(p) for p in pal])[r.integers(0, len(pal), m * 2)][i] * (1 + (r.random(m * 2)[i][..., None] - .5) * .16)
    s = ss(gap * .55, gap + rnd, e)
    li = -(o[..., 1] * 1.0 + o[..., 0] * .55) * m ** .5
    c = c * (1 + li * .18 + fb(16, 16, seed + 4, 4) * .13)[..., None]
    rim = relief(soft(np.minimum(e, gap + rnd), 1.2), .82)
    c = c + np.clip(rim, 0, 1)[..., None] * .10 - np.clip(-rim, 0, 1)[..., None] * .13
    c = mix(c, c * .80, ss(.30, .46, fb(22, 22, seed + 6, 3)) * .5)                       # worn patches
    b = full(mortar) * (1 + fb(24, 24, seed + 8, 2) * .2)[..., None]
    if moss:
        b = mix(b, full(moss), ss(-.10, .25, fb(5, 5, seed + 11, 3)) * .8)
    return mix(b, c, s)


# ------------------------------------------------------------------ one function per layer
def l0():
    return full('#ffffff') * (1 - .03 * np.clip(n(6, 6, 1), 0, 1))[..., None]


def l1():
    return wood('#bb8a5a', '#8d5d38', 4, 11)


def l2():
    return wood('#a8713f', '#7d4d2a', 1, 21)


def l3():
    p = n(4, 4, 31)
    t = mix(mix(full('#f7f1e2'), full('#e9dcc4'), np.clip(.5 + p * .8, 0, 1)), full('#d2bd99'), ss(.38, .62, n(9, 9, 35)) * .24)
    return t * (1 + tn(70, 70, 36) * .018 + ss(.25, .6, n(3, 14, 37)) * -.05)[..., None]


def l4():       # roof tiles, four rows
    a = (u * 4) % 1
    row = np.sqrt(np.clip(1 - ((a - .5) / .30) ** 2, 0, 1))
    top = np.abs(a - .5) < .30
    y = v * 6 + np.where(top, 0, .5)
    k, lap = np.floor(y), y % 1
    r = np.random.default_rng(41).random((4, 7))
    t = mix(full('#3f4b57'), full('#7f909c'), np.clip(row * .75 + (a - .5 < 0) * row * .25, 0, 1))
    t = t * (.86 + .28 * r[np.floor(u * 4).astype(int), k.astype(int) % 6])[..., None] * (1 + n(10, 10, 43) * .12 + n(40, 40, 44, 2) * .05)[..., None]
    t = mix(t, t * 1.30, ss(.80, .86, lap) * ss(.90, .87, lap) * .7)                      # lip of the overlapping tile
    t = mix(t, t * .42, ss(.90, .97, lap)) * (1 - .32 * ss(.12, .0, row))[..., None]
    return mix(t, full('#6f8a72') * (.8 + .4 * row)[..., None], ss(.30, .55, n(6, 6, 45)) * .22)       # a breath of lichen


def l5():       # thatch
    g = fb(60, 5, 51, 4, (u + tn(3, 4, 52) * .02) % 1)
    t = mix(full('#dcb870'), full('#ab8246'), np.clip(.45 + g * 1.0 + n(5, 4, 53) * .5, 0, 1))
    t = mix(mix(t, full('#f4dc9c'), ss(.28, .5, g) * .55), full('#73512b'), ss(.30, .55, -g) * .45)
    return t * (1 - ss(.72, .98, (v * 3 + tn(12, 3, 54) * .10) % 1) * .16)[..., None]


def l6():
    return stones(36, 61, ['#a89d8d', '#938e88', '#bcae98', '#82868b', '#c6b9a3', '#9c8a75'], '#63564a', moss='#5f6f45')


def l7():       # cut granite, running bond
    ro = np.floor(v * 4)
    b_ = (u * 2 + (ro % 2) * .5) % 1
    e = np.minimum(np.minimum(b_, 1 - b_) * .5, np.minimum(v * 4 % 1, 1 - v * 4 % 1) * .25)
    b = np.random.default_rng(71).random((4, 3))[ro.astype(int), np.floor(u * 2 + (ro % 2) * .5).astype(int) % 2]
    t = full('#c6c1b7') * (.90 + .17 * b + n(6, 6, 72) * .11 + tn(120, 120, 73) * .035)[..., None]
    rim = relief(soft(np.minimum(e, .018), 1.0), .8)
    t = t + (np.clip(rim, 0, 1) * .09 - np.clip(-rim, 0, 1) * .10)[..., None]
    t = mix(t, t * .86, ss(.30, .5, n(14, 14, 74, 3)) * .5)
    return mix(t, full('#6f6860'), ss(.0062, .002, e) * .85)


def l8():       # cliff rock: tall chiselled slabs, each broken by a few ledges of its own
    i, d, e, o = voro(30, 83, .95, .06, .40)
    r = np.random.default_rng(84)
    pl, lean, off = r.random(120)[i], (r.random(120)[i] - .5) * 2.0, (r.random(120)[i] - .5) * .30
    t = mix(full('#93877b'), full('#c4b7a4'), np.clip(.5 + (pl - .5) * 1.15 + fb(3, 5, 85, 4) * .45, 0, 1))
    t = t * (1 - (o[..., 0] * lean + o[..., 1] * .45) * 1.7)[..., None]                      # every slab leans its own way
    # a second, smaller breaking inside the slabs: flat chipped planes
    i2, d2, e2, o2 = voro(95, 91, .9, .05, .8)
    t = t * (1 + (r.random(200)[i2 % 200] - .5) * .13 - (o2[..., 0] + o2[..., 1]) * .9 * ss(-.2, .4, fb(4, 4, 92, 3)))[..., None]
    w = fb(3, 3, 81, 3) * .06 + off
    st = np.zeros((T, T))
    for y0, a in ((.06, .9), (.29, .7), (.52, 1.), (.77, .6)):
        y = (v + w - y0 + .5) % 1 - .5
        st += a * (ss(.0, .010, y) * ss(.085, .010, y) * -.34 + ss(-.022, -.004, y) * ss(.004, -.004, y) * .36) * ss(-.30, .30, fb(5, 2, 86 + int(y0 * 100), 3))
    t = t * (1 + st)[..., None]
    on = ss(-.20, .25, fb(5, 4, 87, 3))
    cr = ss(.010, .002, e) * on
    t = mix(t, full('#5d5249'), cr * .72)
    t = mix(t, t * 1.28, ss(.024, .011, e) * (1 - cr) * (o[..., 0] < 0) * on * .6)
    b = strokes(88, 1500, 60, .22, (1.25, .35))
    t = t * (1 + b * .050 + n(18, 11, 89, 3) * .05)[..., None]
    return mix(t, full('#8a9674'), ss(.34, .62, n(4, 5, 90)) * .18)


def l9():       # lattice door: one panel per tile
    P = full('#fbf1d8') * (1 + n(5, 5, 91) * .05 + tn(90, 60, 94) * .012)[..., None]
    P = mix(P, full('#f3dcae'), ss(.0, .5, np.abs(u - .5)) * .5)
    fr = (u < .07) | (u > .93) | (v < .035) | (v > .965) | ((v > .72) & (v < .755))
    bars = (np.abs((u - .07) / .86 * 7 % 1 - .5) > .42)
    hz = np.zeros_like(u, bool)
    for y0 in (.07, .36, .65):
        for q in (-.022, 0, .022):
            hz |= np.abs(v - y0 - q) < .0055
    lat = (bars | hz) & (v < .73)
    wd = wood('#7b4a2a', '#5a3219', 1, 92)
    P = np.where((v > .73)[..., None], wood('#a56a3c', '#7d4b28', 1, 93), P)
    s = int(3 * K)
    sh = soft(ndi.shift(lat.astype(float), (s, s), order=0, mode='wrap'), .8)
    P = P * (1 - .26 * sh * (~lat) * (v < .73))[..., None]
    P = np.where((lat | fr)[..., None], wd, P)
    m = (lat | fr).astype(float)
    P = P * (1 + relief(soft(m, .7) * .004, 1.) * .22 * m)[..., None]
    pn = (np.abs(u - .5) < .34) & (v > .79) & (v < .93)
    return np.where((pn & ~((np.abs(u - .5) < .325) & (v > .797) & (v < .923)))[..., None], P * .6, P)


def l10():      # woven cloth
    we = .5 + .25 * np.sin(u * TAU * 96) * np.sign(np.sin(v * TAU * 96)) + .25 * np.sin(v * TAU * 96)
    return full('#ffffff') * (.90 + .06 * we + .06 * n(4, 3, 101))[..., None]


def l11():      # bark
    e2 = np.abs(fb(9, 2, 112, 4, (u + tn(4, 4, 113) * .04) % 1)) * 2
    t = mix(full('#a3856a'), full('#7a5f4a'), np.clip(.5 + n(12, 4, 114) * .9, 0, 1))
    t = mix(t, full('#4d3a2e'), ss(.20, .03, e2) * .62)
    t = mix(t, full('#c9ac8a'), ss(.30, .42, e2) * ss(.62, .46, e2) * .45)
    return mix(t, full('#7f9a5c'), ss(.32, .58, n(5, 5, 115)) * .30)


def l12():      # moss and short turf
    g = n(8, 8, 121)
    t = mix(full('#669f49'), full('#a4c257'), np.clip(.5 + g * .9 + n(3, 3, 125) * .5, 0, 1))
    return mix(t, full('#47803f'), ss(.18, .5, n(26, 26, 126, 3)) * .5) * (1 + strokes(127, 5200, 15, .30) * .30)[..., None]


def l13():      # dancheong beam: green ground, layered petals and stripes
    t = full('#2f7f74')
    x = u * 2 % 1
    for c0, r0 in (('#f7ecd2', .46), ('#d4503a', .42), ('#f2a93b', .34), ('#f7ecd2', .27), ('#2b5fa0', .23), ('#8fd0c0', .14), ('#d4503a', .075)):
        ang = np.arctan2(v - .5, x - .5)
        rr = np.hypot((x - .5), (v - .5)) / (1 + .13 * np.abs(np.cos(4 * ang)))
        t = mix(t, full(c0), ss(r0 + .005, r0 - .005, rr))
        t = mix(t, full('#1f2a30'), ss(.007, .003, np.abs(rr - r0)) * .7)
    t = np.where((np.abs(v - .5) > .47)[..., None], hx('#1f2a30'), t)
    t = np.where(((np.abs(v - .5) > .43) & (np.abs(v - .5) <= .47))[..., None], hx('#f2a93b'), t)
    return t * (1 + n(16, 16, 131) * .06)[..., None]


def l14():      # small bricks
    ro = np.floor(v * 8)
    b_ = (u * 4 + (ro % 2) * .5) % 1
    e = np.minimum(np.minimum(b_, 1 - b_) * .25, np.minimum(v * 8 % 1, 1 - v * 8 % 1) * .125)
    b = np.random.default_rng(141).random((8, 4))[ro.astype(int), np.floor(u * 4 + (ro % 2) * .5).astype(int) % 4]
    t = mix(full('#cb8757'), full('#9e5a3a'), np.clip(b + n(7, 7, 142) * .5, 0, 1)) * (1 + n(30, 30, 143, 3) * .11)[..., None]
    t = t * (1 + relief(soft(np.minimum(e, .012), .8), .8) * .10)[..., None]
    return mix(t, full('#5a3626'), ss(.0078, .003, e) * .8)


def l15():      # basket weave
    c = 16
    ci, ri = np.floor(u * c), np.floor(v * c)
    over = (ci + ri) % 2 == 0
    fu, fv = np.abs(u * c % 1 - .5) * 2, np.abs(v * c % 1 - .5) * 2
    q = np.where(over, 1 - fu ** 2 * .55, 1 - fv ** 2 * .55)
    t = full('#d9b878') * q[..., None] * (1 + n(20, 20, 151) * .12 + np.where(over, np.sin(v * TAU * c * 3), np.sin(u * TAU * c * 3)) * .04)[..., None]
    return mix(t, full('#6d4d28'), np.where(over, ss(.82, 1., fv), ss(.82, 1., fu)) * .7)


def strokes(seed, m, size, wid=.12, lean=None, tone=1.):
    """a carpet of short brush strokes, about -1..1: grass blades, straw, fur"""
    r = np.random.default_rng(seed)
    t = np.zeros((T, T))
    s0 = size * K
    R = int(s0 * .62) + 2
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(float)
    for i in range(m):
        k = i / m
        a = r.random() * TAU if lean is None else lean[0] + r.normal() * lean[1]
        s = s0 * (.65 + .6 * r.random())
        X_, Y_ = (xx * np.cos(a) + yy * np.sin(a)) / s, (-xx * np.sin(a) + yy * np.cos(a)) / s
        Y_ = Y_ - .22 * X_ * X_ * (1 if r.random() < .5 else -1)
        q = np.clip(X_ + .5, 0, 1)
        w = wid * (1 - q) ** .6 * ss(0, .12, q)
        m_ = ss(.6 / s, -.6 / s, np.abs(Y_) - w) * (np.abs(X_) < .5)
        b = -.55 + 1.15 * k + (r.random() - .5) * .5 + q * .35
        cx, cy = r.integers(0, T, 2)
        g = np.ix_((cy + np.arange(-R, R + 1)) % T, (cx + np.arange(-R, R + 1)) % T)
        t[g] = t[g] * (1 - m_) + b * m_
    return np.clip(t * tone, -1, 1)


def l16():      # turf seen from above, neutral grey = no change
    g = n(5, 5, 164) * .35
    return full('#808080') * (1 + strokes(161, 9000, 26, .085) * .26 + g * .30)[..., None]


def l17():      # trodden earth with fine gravel
    i, d, e, o = voro(1600, 171, .95, .01)
    q = np.random.default_rng(172).random(3600)[i]
    i2, d2, e2, o2 = voro(196, 175, .95, .02)
    q2 = np.random.default_rng(176).random(500)[i2]
    t = full('#808080') * (1 + n(8, 8, 173, 5) * .26 + tn(60, 60, 177) * .05)[..., None]
    for ii, dd, ee, oo, qq, lim, sc, gap in ((i, d, e, o, q, .80, 14, .0016), (i2, d2, e2, o2, q2, .90, 6, .0045)):
        s = ss(gap, gap * 2.6, ee) * (qq > lim)
        t = mix(t, t * .70, ss(gap * 3.4, 0, ee) * (qq > lim) * .75)
        t = mix(t, full('#808080') * (1.10 + (qq[..., None] - lim) * 1.1) * (1 - (oo[..., 1] + oo[..., 0] * .5) * sc * .8)[..., None], s)
    return t


def l18():
    return foliage('leaf', 5200, 30, 5)


def l19():
    return foliage('fan', 3600, 32, 6)


def l20():
    return foliage('star', 3600, 33, 7)


def l21():
    return foliage('needle', 2400, 48, 8)


def l22():      # basalt: dark broken faces with chipped edges; the gas left its holes in swarms, not everywhere
    i, d, e, o = voro(20, 221, .95, .07, .62)
    r = np.random.default_rng(222)
    pl, lean = r.random(120)[i], (r.random(120)[i] - .5) * 2.
    t = mix(full('#4d4b54'), full('#7d7980'), np.clip(.46 + (pl - .5) * 1.0 + fb(4, 4, 223, 4) * .55, 0, 1))
    t = t * (1 - (o[..., 0] * lean + o[..., 1] * .6) * 1.5)[..., None]                       # every face leans its own way
    i2, d2, e2, o2 = voro(110, 227, .95, .06, .8)
    t = t * (1 + (r.random(200)[i2 % 200] - .5) * .16 - (o2[..., 0] * .7 + o2[..., 1]) * 1.1 * ss(-.25, .35, fb(4, 4, 228, 3)))[..., None]        # chipped planes inside
    on = ss(-.25, .20, fb(5, 5, 229, 3))
    cr = ss(.009, .002, e + n(20, 20, 230, 2) * .004) * on
    t = mix(t, full('#26242d'), cr * .80)
    t = mix(t, t * 1.42, ss(.022, .010, e) * (1 - cr) * (o[..., 1] > 0) * on * .55)           # light on the upper edge of the next face
    sw = ss(-.05, .42, fb(5, 5, 231, 3))
    for m, s, lim, sz in ((420, 224, .60, 1.), (1900, 225, .48, .92), (6400, 232, .52, .80)):
        i, d, e, o = voro(m, s, .95, .012, 1.)
        q = np.random.default_rng(s + 5).random(m * 3)[i]
        rr = (.12 + .24 * ((q - lim) / (1 - lim)).clip(0, 1) ** 1.5) / m ** .5 * sz
        k = (q > lim) * sw
        h = ss(rr, rr * .5, d * (1 + .25 * n(40, 40, s + 9, 1)))
        t = mix(t, full('#29272f'), h * .78 * k)
        t = mix(t, t * 1.36, ss(rr * 1.6, rr * 1.05, d) * (1 - h) * k * (o[..., 1] > 0) * .5)
    b = strokes(233, 1500, 54, .22, (1.1, .5))
    t = t * (1 + b * .060 + n(20, 14, 226, 3) * .06)[..., None]
    return mix(t, full('#6f7566'), ss(.38, .66, n(4, 5, 234)) * .22)


def l23():      # wind-blown sand, neutral
    w = n(3, 3, 231) * .06
    y = (v * 14 + u * 0 + 1.1 * tn(4, 5, 232) + .35 * tn(11, 9, 233)) % 1
    r_ = ss(0, .72, y) * ss(1., .80, y)
    return full('#808080') * (1 + (r_ - .5) * .22 + n(5, 5, 234) * .16 + tn(160, 160, 235) * .06 + tn(90, 90, 236) * .04 + w)[..., None]


def l24():      # snow: combed by the wind into soft ripples, shallow hollows between, a few grains that glitter
    w = fb(2, 2, 241, 3) * .10 + fb(6, 6, 243, 2) * .018
    ph = (v + .28 * u * 0 + w) * 11 + .9 * np.sin(2 * np.pi * (u + fb(3, 3, 244, 2) * .12))
    rp = (.5 + .5 * np.sin(2 * np.pi * ph)) ** 1.6                       # sharp crest, long back
    rp = rp * ss(-.25, .35, fb(3, 4, 245, 3))                            # in places it lies smooth
    h = soft(fb(4, 4, 246, 4), 3) * .030 + rp * .0052 + soft(fb(20, 20, 247, 3), 1.5) * .0045
    t = full('#8a8a8a') * (1 + relief(h, 1.) * .17 + fb(3, 3, 248, 3) * .07)[..., None]
    r = np.random.default_rng(242).random((T, T))
    return t + (soft((r > .9993).astype(float), .55) * 1.8)[..., None]


def l25():      # ice: deep blue with white cracks
    i, d, e, o = voro(16, 251, .95, .10)
    i2, d2, e2, o2 = voro(64, 252, .95, .08)
    t = mix(full('#8cc7e6'), full('#c9ecf8'), np.clip(.5 + n(4, 4, 253) * 1.1, 0, 1))
    t = t * (1 - (o[..., 1] + o[..., 0] * .6) * .55)[..., None]
    t = mix(t, full('#f4fdff'), ss(.010, .001, e) * .85 + ss(.030, .0, e) * .20)
    t = mix(t, full('#eafaff'), ss(.004, .0005, e2) * .45)
    return mix(t, full('#5fa3cf'), ss(.25, .6, n(7, 7, 254)) * .35)


def l26():      # birch bark
    t = full('#f1ece2') * (1 + n(3, 9, 261) * .07)[..., None]
    t = mix(t, full('#d9cbb8'), ss(.15, .5, n(4, 3, 262)) * .5)
    r = np.random.default_rng(263)
    for _ in range(64):
        x, y, a, b = r.random(), r.random(), .02 + .10 * r.random() ** 2, .0028 + .0042 * r.random()
        dx, dy = (u - x + .5) % 1 - .5, (v - y + .5) % 1 - .5
        t = mix(t, full('#4a413c'), ss(1.15, .75, np.hypot(dx / a, dy / b) + tn(50, 9, 264) * .25) * .85)
    for _ in range(4):
        x, y, s = r.random(), r.random(), .022 + .02 * r.random()
        dx, dy = (u - x + .5) % 1 - .5, (v - y + .5) % 1 - .5
        q = np.hypot(dx / s, (dy + np.abs(dx) * .8) / s / .7)
        t = mix(t, full('#3a322e'), ss(1.1, .8, q))
    return t


def l27():      # worked gold: rows of beaded rings with a flower inside
    x, y = u * 4 % 1 - .5, v * 4 % 1 - .5
    q, a = np.hypot(x, y), np.arctan2(y, x)
    h = np.zeros((T, T))
    h = np.maximum(h, ss(.47, .445, q) * ss(.385, .41, q) * .8)
    beads = np.hypot(((a / TAU * 24) % 1 - .5) * TAU * .345 / 24, q - .345)
    h = np.maximum(h, np.sqrt(np.clip(1 - (beads / .036) ** 2, 0, 1)))
    pet = .25 * (.72 + .28 * np.abs(np.cos(a * 3)) ** .6)
    h = np.maximum(h, np.sqrt(np.clip(1 - (q / pet) ** 2, 0, 1)) * .9)
    h = np.maximum(h, np.sqrt(np.clip(1 - (q / .07) ** 2, 0, 1)) * 1.3)
    cx, cy = u * 4 % 1, v * 4 % 1
    c = np.hypot(np.minimum(cx, 1 - cx), np.minimum(cy, 1 - cy))
    h = np.maximum(h, np.sqrt(np.clip(1 - (c / .11) ** 2, 0, 1)) * .8)
    li = relief(soft(h, .9) * .012, 1.)
    t = mix(full('#c98f2e'), full('#f5cd62'), np.clip(.35 + h * .4, 0, 1))
    return np.clip(t + np.clip(li, 0, 1)[..., None] * [.30, .28, .20] - np.clip(-li, 0, 1)[..., None] * [.34, .30, .18], 0, 1) * (1 + n(8, 8, 271) * .06)[..., None]


def l28():      # floor tile with a lotus in relief
    x, y = u * 2 % 1 - .5, v * 2 % 1 - .5
    q, a = np.hypot(x, y), np.arctan2(y, x)
    k = np.floor(u * 2) + np.floor(v * 2) * 2
    h = np.zeros((T, T))
    for m, r0, r1, ph in ((8, .36, .16, 0), (8, .24, .10, .5)):
        b = np.abs((a / TAU * m + ph) % 1 - .5) * 2
        edge = r1 + (r0 - r1) * np.sqrt(np.clip(1 - b ** 2.2, 0, 1))
        h = np.maximum(h, ss(edge, edge - .035, q) * ss(r1 * .5, r1, q) * (1 - b * .35))
    h = np.maximum(h, ss(.085, .06, q) * 1.0)
    h = np.maximum(h, ss(.41, .42, q) * ss(.455, .445, q) * .8)
    e = .5 - np.maximum(np.abs(x), np.abs(y))
    li = relief(soft(h, 1.) * .011, 1.)
    t = full('#a4968a') * (.92 + .12 * np.array([.2, .8, .6, .35])[k.astype(int)])[..., None] * (1 + n(9, 9, 281, 4) * .10)[..., None]
    t = np.clip(t + np.clip(li, 0, 1)[..., None] * .17 - np.clip(-li, 0, 1)[..., None] * .19, 0, 1)
    return mix(t, full('#5a5048'), ss(.014, .005, e) * .85)


def l29():      # cooled lava over a glowing heart
    i, d, e, o = voro(25, 291, .95, .06)
    t = mix(full('#2e2830'), full('#4d434c'), np.clip(.5 + n(7, 7, 292) * .9, 0, 1)) * (1 - (o[..., 1] * 1.3 + o[..., 0]) * .8)[..., None]
    g = ss(.030, .002, e)
    t = mix(t, full('#c8371a'), g * .9)
    t = mix(t, full('#ff8a2a'), ss(.017, .002, e))
    return mix(t, full('#ffe27a'), ss(.007, .0, e))


def l30():      # loose cinder, neutral
    i, d, e, o = voro(1600, 301, .95, .01)
    q = np.random.default_rng(302).random(3600)[i]
    t = full('#808080') * (.78 + .42 * q + n(6, 6, 303) * .20 - (o[..., 1] + o[..., 0] * .5) * 9)[..., None]
    return mix(t, t * .45, ss(.005, .0008, e) * .85)


def l31():      # night stone: dark slate with fine veins of light
    i, d, e, o = voro(9, 311, .9, .10)
    t = mix(full('#3d3f63'), full('#5c5f8c'), np.clip(.5 + n(5, 5, 312) * .9, 0, 1)) * (1 - (o[..., 1] + o[..., 0] * .6) * .30)[..., None]
    w = np.abs(fb(4, 4, 313, 4))
    t = mix(t, full('#9fb2f2'), ss(.030, .004, w) * .55)
    r = np.random.default_rng(314).random((T, T))
    return t * (1 + n(26, 26, 315, 3) * .10)[..., None] + (soft((r > .9994).astype(float), .8) * 2.6)[..., None] * np.array([.9, .95, 1.1])


def foliage(kind, m, size, seed):
    """overlapping painted leaves, soft from dark to bright; mean brightness .72, nearly neutral so the vertex colour decides the hue"""
    r = np.random.default_rng(seed)
    t = np.full((T, T, 3), .52)
    size = size * K
    R = int(size * 1.15)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(float)
    for i in range(m):
        k = i / m
        a, s = r.random() * 2 * np.pi, size * (.75 + .45 * r.random())
        cx, cy = r.random(2) * T
        X, Y = (xx * np.cos(a) + yy * np.sin(a)) / s, (-xx * np.sin(a) + yy * np.cos(a)) / s
        if kind == 'leaf':
            q = np.clip(X + .5, 0, 1)
            w = .27 * np.sin(np.pi * q ** .8) ** .9
            m_ = ss(.03, -.03, np.abs(Y) - w) * (np.abs(X) < .5)
            tone = q * .12 + np.where(Y < 0, .05, -.04)
        elif kind == 'fan':
            q = np.hypot(X + .45, Y)
            th = np.arctan2(Y, X + .45)
            edge = .86 + .05 * np.cos(th * 9) - .34 * ss(.16, .0, np.abs(th))
            m_ = ss(.03, -.03, q - edge) * ss(.03, -.03, np.abs(th) - .92 * ss(.02, .30, q)) * (X > -.45)
            tone = q * .16 - .05
        elif kind == 'star':
            q, th = np.hypot(X, Y) * 2, np.arctan2(Y, X)
            p = np.abs((th / (2 * np.pi / 7) + .5) % 1 - .5) * 2
            m_ = ss(.04, -.04, q - (1.0 - .66 * p ** .75) * (.72 + .28 * np.cos(th * .5) ** 2))
            tone = q * .14 + np.where(Y < 0, .03, -.03)
        else:
            q, th = np.hypot(X + .4, Y), np.arctan2(Y, X + .4)
            p = np.abs((th * 7) % 1 - .5) * 2
            m_ = ss(.35, .75, p) * ss(.98, .80, q + .1 * np.cos(th * 31)) * (np.abs(th) < 1.05)
            tone = q * .22 - .06
        b = .56 + .30 * k ** .8 + tone + (r.random() - .5) * .07
        hue = (r.random() - .5) * .08
        c = np.stack([b * (1 + hue), b, b * (1 - hue * 1.3)], -1)
        iy, ix = (int(cy) + np.arange(-R, R + 1)) % T, (int(cx) + np.arange(-R, R + 1)) % T
        g = np.ix_(iy, ix)
        sh = np.roll(m_, (int(3 * K), int(3 * K)), (0, 1))[..., None]
        old = t[g] * (1 - sh * .14)
        t[g] = old * (1 - m_[..., None]) + c * m_[..., None]
    return np.clip(t * .72 / t.mean(), 0, 1)


COUNT = 32


def one(k):
    return (np.clip(globals()[f'l{k}'](), 0, 1) * 255 + .5).astype(np.uint8)


if __name__ == '__main__':
    from multiprocessing import Pool
    pick = [int(a) for a in sys.argv[2:]] or list(range(COUNT))
    with Pool(4) as p:
        L = p.map(one, pick, chunksize=1)
    Image.MAX_IMAGE_PIXELS = None
    A = np.vstack(L) if len(sys.argv) == 2 else np.array(Image.open(sys.argv[1]).convert('RGB'))
    if len(sys.argv) > 2:
        for k, l in zip(pick, L):
            A[k * T:(k + 1) * T] = l
    Image.fromarray(A).save(sys.argv[1], compress_level=4)
    w = 8 if len(L) > 8 else 4
    small = [np.asarray(Image.fromarray(l).resize((320, 320), Image.LANCZOS)) for l in L] + [np.zeros((320, 320, 3), np.uint8)] * (-len(L) % w)
    Image.fromarray(np.vstack([np.hstack(small[r:r + w]) for r in range(0, len(small), w)])).save(sys.argv[1].replace('.png', '_sheet.png'))
    print(len(L), 'layers')
