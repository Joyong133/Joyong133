"""Hand-painted style tiling textures for the world, stacked into one array texture (one 512 px layer each).  python tex.py <out.png>"""
import sys
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image

T = 512
u, v = np.meshgrid((np.arange(T) + .5) / T, (np.arange(T) + .5) / T)      # v grows downwards in the image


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


def voro(n, seed, jit=.8, warp=0.):
    """periodic cells: id, distance to centre, distance to border, offset from the centre"""
    r = np.random.default_rng(seed)
    k = int(round(n ** .5))
    p = np.array([((i + .5 + (r.random() - .5) * jit + (j % 2) * .5) / k, (j + .5 + (r.random() - .5) * jit) / k) for j in range(k) for i in range(k)]) % 1
    al = np.vstack([p + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    q = np.stack([u + warp * fb(5, 5, seed + 7, 2), v + warp * fb(5, 5, seed + 9, 2)], -1).reshape(-1, 2)
    d, i = cKDTree(al).query(q, 2, workers=-1)
    a, b = al[i[:, 0]], al[i[:, 1]]
    e = ((q - (a + b) / 2) * (b - a)).sum(1) / np.linalg.norm(b - a, axis=1)
    return (i[:, 0] % len(p)).reshape(T, T), d[:, 0].reshape(T, T), -e.reshape(T, T), (q - a).reshape(T, T, 2)


def wood(c0, c1, planks, seed):
    r = np.random.default_rng(seed)
    k = np.floor(u * max(planks, 1)).astype(int)
    off = r.random(max(planks, 1))[k]
    warp = tn(3, 2, seed + 3, u, (v + off) % 1) * .02
    g = fb(26, 2, seed, 3, (u + warp) % 1, (v + off) % 1)
    rings = .5 + .5 * np.sin((u * 14 + 1.3 * tn(4, 2, seed + 5, u, (v + off) % 1)) * 2 * np.pi)
    col = mix(full(c0), full(c1), np.clip(.5 + g * .9 + (rings - .5) * .35 + (off - .5) * .55, 0, 1))
    col = mix(col, col * .62, ss(.30, .55, g) * .5)
    if planks > 1:
        f = np.abs(u * planks % 1 - .5) * 2
        col = mix(col, full('#3a2418'), ss(.925, .99, f) * .85)
        col = mix(col, col * 1.18, ss(.80, .88, f) * ss(.93, .89, f) * .6)
    return col


def stones(n, seed, pal, mortar, gap=.010, warp=.03, rnd=.022):
    i, d, e, o = voro(n, seed, .75, warp)
    r = np.random.default_rng(seed + 1)
    c = np.array([hx(p) for p in pal])[r.integers(0, len(pal), n * 2)][i] * (1 + (r.random(n * 2)[i][..., None] - .5) * .16)
    s = ss(gap * .55, gap + rnd, e)
    li = -(o[..., 1] * 1.0 + o[..., 0] * .55) * n ** .5
    c = c * (1 + li * .16 + fb(16, 16, seed + 4, 3) * .16)[..., None]
    gy, gx = np.gradient(ndi.gaussian_filter(np.minimum(e, gap + rnd), 1.2, mode='wrap'))
    rim = np.clip((-gy - gx * .6) * -420, -1, 1)
    c = c + np.clip(rim, 0, 1)[..., None] * .10 - np.clip(-rim, 0, 1)[..., None] * .13
    return mix(full(mortar) * (1 + fb(24, 24, seed + 8, 2) * .2)[..., None], c, s)


def layers():
    n = lambda a, b, s, o=4: fb(a, b, s, o)
    L = {}
    L[0] = full('#ffffff') * (1 - .03 * np.clip(n(6, 6, 1), 0, 1))[..., None]
    L[1] = wood('#b98654', '#8a5a34', 4, 11)
    L[2] = wood('#a8713f', '#7d4d2a', 1, 21)
    p = n(4, 4, 31)
    L[3] = mix(mix(full('#f6efdf'), full('#e6d9c0'), np.clip(.5 + p * .8, 0, 1)), full('#cdb996'), ss(.38, .62, n(9, 9, 35)) * .28)
    # roof tiles, four rows
    a = (u * 4) % 1
    row = np.sqrt(np.clip(1 - ((a - .5) / .30) ** 2, 0, 1))
    k = np.floor(v * 6 + np.where(np.abs(a - .5) < .30, 0, .5))
    lap = (v * 6 + np.where(np.abs(a - .5) < .30, 0, .5)) % 1
    r = np.random.default_rng(41).random((4, 7))
    t = mix(full('#3d4852'), full('#76858f'), np.clip(row * .75 + (a - .5 < 0) * row * .25, 0, 1))
    t = t * (.86 + .28 * r[np.floor(u * 4).astype(int), k.astype(int) % 6])[..., None] * (1 + n(10, 10, 43) * .16)[..., None]
    L[4] = mix(t, t * .45, ss(.88, .98, lap)) * (1 - .30 * ss(.10, .0, row))[..., None]
    # thatch
    g = fb(60, 5, 51, 3, (u + tn(3, 4, 52) * .02) % 1)
    t = mix(full('#d8b36a'), full('#a67c40'), np.clip(.45 + g * 1.1 + n(5, 4, 53) * .5, 0, 1))
    L[5] = mix(mix(t, full('#f0d592'), ss(.28, .5, g) * .55), full('#6b4a26'), ss(.30, .55, -g) * .5)
    L[6] = stones(36, 61, ['#a59a8a', '#8f8a84', '#b9ab95', '#7e8186', '#c4b7a0', '#998671'], '#5f5144')
    # cut granite, running bond
    ro = np.floor(v * 4)
    bx = (u * 2 + (ro % 2) * .5) % 1
    e = np.minimum(np.minimum(bx, 1 - bx) * .5, np.minimum(v * 4 % 1, 1 - v * 4 % 1) * .25)
    b = np.random.default_rng(71).random((4, 3))[ro.astype(int), np.floor(u * 2 + (ro % 2) * .5).astype(int) % 2]
    t = full('#c3beb4') * (.90 + .18 * b + n(6, 6, 72) * .12 + tn(90, 90, 73) * .05)[..., None]
    t = mix(t, t * 1.13, ss(.022, .012, e) * ss(.004, .010, e) * .8)
    L[7] = mix(t, full('#6f6860'), ss(.0065, .002, e) * .85)
    # cliff rock: warped strata with cracks
    w = n(3, 3, 81) * .10
    y = (v + w) % 1
    st = fb(2, 7, 82, 3, u, y)
    i, d, e, o = voro(25, 83, .95, .07)
    pl = np.random.default_rng(84).random(80)[i]
    t = mix(full('#93897b'), full('#c3b7a3'), np.clip(.5 + st * .8 + (pl - .5) * .55, 0, 1))
    t = t * (1 - (o[..., 1] * 1.6 + o[..., 0]) * .55)[..., None]
    cr = ss(.012, .002, e)
    t = mix(t, full('#5e554c'), cr * .62)
    t = mix(t, t * 1.22, ss(.028, .014, e) * (1 - cr) * (o[..., 1] < 0) * .55)
    t = mix(t, full('#5e554c'), ss(.36, .50, np.abs(fb(3, 9, 85, 4, u, y)) * 2.2 - .75) * .35)
    L[8] = t * (1 + n(20, 20, 86, 3) * .10)[..., None]
    # lattice door: one panel per tile
    P = full('#fbf1d8') * (1 + n(5, 5, 91) * .05)[..., None]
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
    sh = ndi.shift(lat.astype(float), (3, 3), mode='wrap')
    P = P * (1 - .22 * sh * (~lat) * (v < .73))[..., None]
    P = np.where((lat | fr)[..., None], wd, P)
    pn = (np.abs(u - .5) < .34) & (v > .79) & (v < .93)
    P = np.where((pn & ~((np.abs(u - .5) < .325) & (v > .797) & (v < .923)))[..., None], P * .6, P)
    L[9] = P
    we = .5 + .25 * np.sin(u * 2 * np.pi * 64) * np.sign(np.sin(v * 2 * np.pi * 64)) + .25 * np.sin(v * 2 * np.pi * 64)
    L[10] = full('#ffffff') * (.90 + .08 * we + .05 * n(4, 3, 101))[..., None]
    # bark
    i, d, e, o = voro(49, 111, .9, .05)
    e2 = np.abs(fb(9, 2, 112, 4, (u + tn(4, 4, 113) * .04) % 1)) * 2
    t = mix(full('#9a7b5e'), full('#6d523d'), np.clip(.5 + n(12, 4, 114) * .9, 0, 1))
    t = mix(t, full('#3e2c22'), ss(.22, .03, e2) * .75)
    L[11] = mix(t, full('#c0a07c'), ss(.30, .42, e2) * ss(.62, .46, e2) * .45)
    g = n(8, 8, 121)
    t = mix(full('#5f9a44'), full('#a6c455'), np.clip(.5 + g * .9 + n(3, 3, 125) * .5, 0, 1))
    L[12] = mix(t, full('#3f7a3c'), ss(.18, .5, n(26, 26, 126, 2)) * .6)
    # dancheong beam: green ground, layered petals and stripes
    t = full('#2f7f74')
    x = u * 2 % 1
    for c0, r0 in (('#f7ecd2', .46), ('#d4503a', .42), ('#f2a93b', .34), ('#f7ecd2', .27), ('#2b5fa0', .23), ('#8fd0c0', .14), ('#d4503a', .075)):
        ang = np.arctan2(v - .5, x - .5)
        rr = np.hypot((x - .5), (v - .5)) / (1 + .13 * np.abs(np.cos(4 * ang)))
        t = mix(t, full(c0), ss(r0 + .008, r0 - .008, rr))
    t = np.where((np.abs(v - .5) > .47)[..., None], hx('#1f2a30'), t)
    t = np.where(((np.abs(v - .5) > .43) & (np.abs(v - .5) <= .47))[..., None], hx('#f2a93b'), t)
    L[13] = t * (1 + n(16, 16, 131) * .07)[..., None]
    ro = np.floor(v * 8)
    bx = (u * 4 + (ro % 2) * .5) % 1
    e = np.minimum(np.minimum(bx, 1 - bx) * .25, np.minimum(v * 8 % 1, 1 - v * 8 % 1) * .125)
    b = np.random.default_rng(141).random((8, 4))[ro.astype(int), np.floor(u * 4 + (ro % 2) * .5).astype(int) % 4]
    t = mix(full('#c98253'), full('#9a5536'), np.clip(b + n(7, 7, 142) * .5, 0, 1))
    L[14] = mix(t * (1 + n(30, 30, 143, 2) * .12)[..., None], full('#5a3626'), ss(.0085, .003, e) * .8)
    c = 16
    ci, ri = np.floor(u * c), np.floor(v * c)
    over = (ci + ri) % 2 == 0
    fu, fv = np.abs(u * c % 1 - .5) * 2, np.abs(v * c % 1 - .5) * 2
    q = np.where(over, 1 - fu ** 2 * .55, 1 - fv ** 2 * .55)
    t = full('#d9b878') * q[..., None] * (1 + n(20, 20, 151) * .14)[..., None]
    L[15] = mix(t, full('#6d4d28'), np.where(over, ss(.82, 1., fv), ss(.82, 1., fu)) * .7)
    # terrain detail, neutral grey = no change
    g = fb(40, 18, 161, 3) * .5 + n(7, 7, 164) * .6
    L[16] = full('#808080') * (1 + g * .55)[..., None]
    i, d, e, o = voro(196, 171, .95, .02)
    big = np.random.default_rng(172).random(400)[i]
    pb = ss(.004, .014, e) * (big > .70)
    t = full('#808080') * (1 + n(12, 12, 173) * .30)[..., None]
    peb = full('#808080') * (1.12 + (big[..., None] - .85) * 1.6) * (1 - (o[..., 1] + o[..., 0] * .5) * 6)[..., None]
    L[17] = mix(mix(t, t * .72, ss(.022, .0, e) * (big > .70) * .8), peb, pb)
    L[18], L[19], L[20], L[21] = foliage('leaf', 1500, 54, 5), foliage('fan', 1100, 56, 6), foliage('star', 1000, 58, 7), foliage('needle', 900, 74, 8)
    return [np.clip(L[k], 0, 1) for k in range(len(L))]


def foliage(kind, n, size, seed):
    """overlapping painted leaves, dark below and bright on top; mean brightness .72, nearly neutral so the vertex colour decides the hue"""
    r = np.random.default_rng(seed)
    t = np.full((T, T, 3), .34)
    R = int(size * 1.15)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(float)
    for i in range(n):
        k = i / n
        a, s = r.random() * 2 * np.pi, size * (.75 + .45 * r.random())
        cx, cy = r.random(2) * T
        X, Y = (xx * np.cos(a) + yy * np.sin(a)) / s, (-xx * np.sin(a) + yy * np.cos(a)) / s
        if kind == 'leaf':
            q = np.clip(X + .5, 0, 1)
            w = .27 * np.sin(np.pi * q ** .8) ** .9
            m = ss(.02, -.02, np.abs(Y) - w) * (np.abs(X) < .5)
            rib = ss(.030, .0, np.abs(Y))
            tone = q * .20 + np.where(Y < 0, .10, -.06) + .05 * np.cos((X * 14 + np.abs(Y) * 16))
        elif kind == 'fan':
            q = np.hypot(X + .45, Y)
            th = np.arctan2(Y, X + .45)
            edge = .86 + .05 * np.cos(th * 9) - .34 * ss(.16, .0, np.abs(th))
            m = ss(.02, -.02, q - edge) * ss(.03, -.03, np.abs(th) - .92 * ss(.02, .30, q)) * (X > -.45)
            rib = ss(.25, .0, np.abs(np.sin(th * 11))) * .5 * (q > .15)
            tone = q * .24 - .05
        elif kind == 'star':
            q, th = np.hypot(X, Y) * 2, np.arctan2(Y, X)
            p = np.abs((th / (2 * np.pi / 7) + .5) % 1 - .5) * 2
            m = ss(.03, -.03, q - (1.0 - .66 * p ** .75) * (.72 + .28 * np.cos(th * .5) ** 2))
            rib = ss(.16, .0, p) * (q > .05) * .8
            tone = q * .22 + np.where(Y < 0, .05, -.05)
        else:
            q, th = np.hypot(X + .4, Y), np.arctan2(Y, X + .4)
            p = np.abs((th * 7) % 1 - .5) * 2
            m = ss(.35, .75, p) * ss(.98, .80, q + .1 * np.cos(th * 31)) * (np.abs(th) < 1.05)
            rib = np.zeros_like(X)
            tone = q * .34 - .06
        b = .40 + .52 * k ** .8 + tone + (r.random() - .5) * .14
        hue = (r.random() - .5) * .12
        c = np.stack([b * (1 + hue), b, b * (1 - hue * 1.3)], -1) * (1 - rib * .16)[..., None]
        iy, ix = (int(cy) + np.arange(-R, R + 1)) % T, (int(cx) + np.arange(-R, R + 1)) % T
        g = np.ix_(iy, ix)
        sh = np.roll(m, (3, 3), (0, 1))[..., None]
        old = t[g] * (1 - sh * .22)
        t[g] = old * (1 - m[..., None]) + c * m[..., None]
    return np.clip(t * .72 / t.mean(), 0, 1)


if __name__ == '__main__':
    L = layers()
    Image.fromarray((np.vstack(L) * 255 + .5).astype(np.uint8)).save(sys.argv[1])
    w = 6
    sheet = np.vstack([np.hstack((L + [L[0]] * w)[r * w:r * w + w]) for r in range(-(-len(L) // w))])
    Image.fromarray((sheet * 255).astype(np.uint8)).resize((1536, 1024), Image.LANCZOS).save(sys.argv[1].replace('.png', '_sheet.png'))
    print(len(L), 'layers')
