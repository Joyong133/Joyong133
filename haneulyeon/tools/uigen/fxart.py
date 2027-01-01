"""Hand-drawn shapes for spells.  fxart.py <out dir>
fx_shapes.png   12 layers 512x256: 0-5 strokes (x tail to head, y inner to outer edge), 6-11 crowns (tile in x, y top to bottom); wood, fire, earth, metal, water, plain
fx_circles.png  6 layers 512x512: seals on the ground
fx_spirits.png  7 layers 1024x1024: dragon wheel, vermilion bird, brush circle, moon with the rabbit, frost flower, three claws, the lord of the mountain
R cover, G heat (0 deep colour .. .5 colour .. 1 white core), B order in which it dissolves (0 first)"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
OUT = sys.argv[1]
SS = 3
rng = np.random.RandomState(4)


def noise(w, h, fx, fy, oct=4, seed=0, tile=True):
    r = np.random.RandomState(seed)
    out, a = np.zeros((h, w)), .5
    x, y = (np.arange(w) + .5) / w, (np.arange(h) + .5) / h
    for _ in range(oct):
        g = r.rand(fy + 2, fx)
        g = np.concatenate([g, g[:, :2]], 1) if tile else np.concatenate([g, r.rand(fy + 2, 2)], 1)
        X, Y = np.meshgrid(x * fx, y * fy)
        out += a * map_coordinates(g, [Y, X], order=1)
        a *= .5
        fx, fy = fx * 2, fy * 2
    out -= out.min()
    return out / out.max()


def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Art:
    """two sheets drawn together: cover and heat"""
    def __init__(self, w, h, wrap=False):
        self.w, self.h, self.wrap = w, h, wrap
        self.a = Image.new('L', (w * SS, h * SS))
        self.g = Image.new('L', (w * SS, h * SS))
        self.da, self.dg = ImageDraw.Draw(self.a), ImageDraw.Draw(self.g)

    def poly(self, p, heat=.5, cover=1.):
        p = np.asarray(p, float) * SS
        for o in ((-self.w * SS, 0, self.w * SS) if self.wrap else (0,)):
            q = [(x + o, y) for x, y in p]
            if cover is not None:
                self.da.polygon(q, fill=int(255 * cover))
            self.dg.polygon(q, fill=int(255 * heat))

    def disc(self, q, r, heat=.5, cover=1.):
        a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
        self.poly(np.stack([q[0] + np.cos(a) * r, q[1] + np.sin(a) * r], 1), heat, cover)

    def ribbon(self, p, w, heat=.5, cover=1.):
        """line through p whose width follows w (array or number)"""
        p = np.asarray(p, float)
        w = np.broadcast_to(np.asarray(w, float), (len(p),))
        d = np.gradient(p, axis=0)
        n = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        a, b = p + n * w[:, None] / 2, p - n * w[:, None] / 2
        self.poly(np.vstack([a, b[::-1]]), heat, cover)

    def leaf(self, q, ang, L, W, heat=.55, vein=.95):
        t = np.linspace(0, 1, 14)
        w = W * np.sin(np.pi * t ** .8)
        c, s = np.cos(ang), np.sin(ang)
        f = lambda x, y: np.stack([q[0] + x * c - y * s, q[1] + x * s + y * c], 1)
        bend = .16 * L * t * t
        self.poly(np.vstack([f(t * L, w + bend), f(t * L, bend - w)[::-1]]), heat)
        self.ribbon(f(t * L * .92, bend), np.linspace(W * .22, .4, 14), vein, None)

    def star(self, q, r, n=4, inner=.16, rot=0., heat=1.):
        a = rot + np.arange(n * 2) * np.pi / n
        k = np.where(np.arange(n * 2) % 2 == 0, r, r * inner)
        self.poly(np.stack([q[0] + np.cos(a) * k, q[1] + np.sin(a) * k], 1), heat)

    def get(self):
        f = lambda im: np.asarray(im.resize((self.w, self.h), Image.LANCZOS), float) / 255
        a, g = f(self.a), f(self.g)
        return a, np.where(a > .02, np.clip(g / np.maximum(a, .25) * np.minimum(a * 4, 1), 0, 1), 0)


def wave_line(x0, x1, y, amp, k, ph, n=60):
    x = np.linspace(x0, x1, n)
    return np.stack([x, y + amp * np.sin(x * k + ph)], 1)


def flame(A, q, ang, L, W, heat, curl=.25):
    """one tongue: round foot, whipped tip"""
    t = np.linspace(0, 1, 22)
    w = W * (np.sin(np.pi * np.clip(t, 0, 1) ** .55) ** .9) * (1 - t) ** .25
    c, s = np.cos(ang), np.sin(ang)
    bend = curl * L * (t ** 2) * np.sin(t * 3.6)
    f = lambda x, y: np.stack([q[0] + x * c - y * s, q[1] + x * s + y * c], 1)
    A.poly(np.vstack([f(t * L, bend + w), f(t * L, bend - w)[::-1]]), heat)


# ---------------------------------------------------------------- strokes: 512 x 256, x tail -> head, y inner -> outer
W, H = 512, 256


def prof(n, a=.55, b=.35):
    t = np.linspace(0, 1, n)
    return np.sin(np.pi * t ** a) ** b * sm(0, .12, 1 - t) ** .5


def st_wood():
    A = Art(W, H)
    for k in range(12):
        z = k / 11
        y = 26 + 208 * z ** .85
        x0, x1 = rng.uniform(0, 190) * (1 - z * .85), 508 - rng.uniform(0, 60) * (1 - z)
        w = (3 + 17 * z ** 3) * np.linspace(0, 1, 60) ** .7 * sm(0, .10, np.linspace(1, 0, 60))
        A.ribbon(wave_line(x0, x1, y, 5 * (1 - z), .012, k), w, .30 + .55 * z ** 2)
    A.ribbon(wave_line(30, 510, 236, 1, .01, 0), 7 * np.linspace(0, 1, 60) ** .8 * sm(0, .08, np.linspace(1, 0, 60)), 1.)
    for x, y, a, L in ((60, 206, 3.4, 54), (128, 150, 2.9, 50), (196, 214, 3.35, 62), (268, 120, 2.8, 48), (330, 196, 3.2, 60), (404, 150, 3.0, 50), (150, 86, 3.0, 40), (300, 60, 3.1, 36)):
        A.leaf((x, y), a, L, L * .20, .55)
    return A.get()


def st_fire():
    A = Art(W, H)
    for k in range(34):                         # dark outer tongues, then bright inner ones
        x = rng.uniform(70, 490)
        flame(A, (x, 226 - rng.uniform(0, 16)), np.pi + rng.uniform(.25, .75), rng.uniform(70, 190) * (.5 + .5 * x / 512), rng.uniform(9, 20), .22)
    for k in range(26):
        x = rng.uniform(130, 500)
        flame(A, (x, 232 - rng.uniform(0, 10)), np.pi + rng.uniform(.18, .55), rng.uniform(50, 130) * (.4 + .6 * x / 512), rng.uniform(6, 13), .52)
    t = np.linspace(0, 1, 60)
    A.ribbon(wave_line(20, 508, 228, 3, .02, 0), 34 * t ** 1.2 * sm(0, .10, 1 - t), .60)
    for k in range(12):
        x = rng.uniform(240, 500)
        flame(A, (x, 236), np.pi + rng.uniform(.12, .32), rng.uniform(40, 90), rng.uniform(4, 8), .84)
    A.ribbon(wave_line(110, 508, 236, 2, .02, 0), 14 * t ** 1.1 * sm(0, .08, 1 - t), 1.)
    for k in range(16):
        A.disc((rng.uniform(10, 300), rng.uniform(30, 190)), rng.uniform(1.5, 5), .6)
    return A.get()


def st_earth():
    """a dry brush loaded with ink, edged with gold"""
    A = Art(W, H)
    for k in range(120):
        z = rng.rand()
        y = 34 + 190 * z
        end = 505 - 26 * abs(z - .5) * 2 - rng.uniform(0, 10)
        dry = rng.uniform(.15, .75) * (1.15 - .5 * np.sin(np.pi * z))
        x0 = 512 * dry * rng.uniform(.3, 1)
        n = 60
        A.ribbon(wave_line(x0, end, y, 4, .009, z * 6), rng.uniform(2.0, 5.5) * sm(0, .25, np.linspace(0, 1, n)) * sm(0, .02, np.linspace(1, 0, n)), .02 + .10 * rng.rand())
    for k in range(16):                         # bristles that ran dry
        y = 30 + 200 * rng.rand()
        x0 = rng.uniform(0, 160)
        A.ribbon(wave_line(x0, x0 + rng.uniform(60, 220), y, 4, .009, y), rng.uniform(1, 2.4), .06)
    t = np.linspace(0, 1, 60)
    A.ribbon(wave_line(70, 506, 232, 3, .009, 1), 9 * t ** .7 * sm(0, .06, 1 - t), .97)
    A.ribbon(wave_line(200, 500, 30, 3, .009, 1), 4 * t ** .7 * sm(0, .06, 1 - t), .92)
    for k in range(30):
        x, r = rng.uniform(0, 420), rng.uniform(1.5, 7) ** 1.0
        A.disc((x, rng.choice([rng.uniform(4, 40), rng.uniform(226, 252)])), r, .05 if rng.rand() < .7 else .95)
    return A.get()


def st_metal():
    A = Art(W, H)
    t = np.linspace(0, 1, 60)
    for y, w, x0, h in ((226, 46, 0, .34), (150, 12, 90, .40), (96, 7, 170, .36), (232, 24, 60, .62), (238, 11, 20, 1.)):
        A.ribbon(wave_line(x0, 510, y, 0, 0, 0), w * np.sin(np.pi * t ** 1.5) ** .8, h)
    for x, y, r in ((70, 120, 16), (130, 190, 24), (205, 70, 14), (262, 176, 30), (330, 108, 18), (392, 54, 12), (430, 180, 22), (24, 210, 12), (300, 30, 10)):
        A.star((x, y), r, 4, .14, 0, 1.)
    for k in range(26):
        A.disc((rng.uniform(0, 460), rng.uniform(20, 216)), rng.uniform(1, 2.6), .8)
    return A.get()


def curl(A, q, r, sg, heat, n=30):
    a = np.linspace(-.4, 3.9, n) * sg
    k = np.linspace(1, .22, n)
    A.ribbon(np.stack([q[0] + np.sin(a) * r * k, q[1] - np.cos(a) * r * k], 1), np.linspace(r * .42, r * .10, n), heat)


def st_water():
    A = Art(W, H)
    t = np.linspace(0, 1, 60)
    A.ribbon(wave_line(0, 508, 176, 9, .018, 1), 110 * t ** .9 * sm(0, .12, 1 - t), .26)
    A.ribbon(wave_line(40, 508, 206, 6, .022, 0), 58 * t ** .9 * sm(0, .12, 1 - t), .50)
    for y, w, x0 in ((132, 5, 170), (160, 6, 110), (186, 5, 200)):
        A.ribbon(wave_line(x0, 490, y, 7, .020, y), w * np.sin(np.pi * t), .78)
    for x, r in ((92, 13), (138, 17), (190, 20), (246, 24), (308, 27), (376, 30), (444, 30)):
        curl(A, (x, 226 - r * .30), r, -1, .98)
    A.ribbon(wave_line(60, 508, 240, 3, .03, 0), 9 * t ** .7 * sm(0, .06, 1 - t), 1.)
    for k in range(24):
        r = rng.uniform(1.6, 6.5)
        A.disc((rng.uniform(0, 420), rng.uniform(30, 250)), r, .85)
        if r > 4:
            pass
    return A.get()


def st_plain():
    A = Art(W, H)
    t = np.linspace(0, 1, 60)
    for k in range(10):
        z = k / 9
        A.ribbon(wave_line(rng.uniform(0, 160) * (1 - z), 508 - rng.uniform(0, 50) * (1 - z), 40 + 192 * z ** .8, 0, 0, 0), (3 + 24 * z ** 2.4) * t ** .8 * sm(0, .1, 1 - t), .25 + .4 * z)
    A.ribbon(wave_line(20, 510, 236, 0, 0, 0), 10 * t ** .8 * sm(0, .08, 1 - t), 1.)
    return A.get()


# ---------------------------------------------------------------- crowns: tile in x, y top -> bottom
def cr_wood():
    A = Art(W, H, True)
    for k in range(15):
        x, y, L = k * 512 / 15 + rng.uniform(-10, 10), rng.uniform(170, 262), rng.uniform(150, 300)
        t = np.linspace(0, 1, 40)
        p = np.stack([x + L * t, y - L * .62 * t - 18 * np.sin(t * 3)], 1)
        A.ribbon(p, rng.uniform(7, 17) * np.sin(np.pi * t ** .7), .28 + .3 * rng.rand())
        A.ribbon(p + [6, 3], rng.uniform(2, 4.5) * np.sin(np.pi * t ** .7), .95)
    for k in range(22):
        A.leaf((rng.uniform(0, 512), rng.uniform(20, 230)), -.55 + rng.uniform(-.6, .4), rng.uniform(22, 44), rng.uniform(5, 9), .55)
    return A.get()


def cr_fire():
    A = Art(W, H, True)
    for n, (a, b), (w0, w1), h in ((15, (150, 235), (26, 40), .20), (17, (105, 175), (17, 27), .48), (15, (60, 115), (10, 17), .78), (13, (30, 70), (6, 10), 1.)):
        for k in range(n):
            x = (k + rng.uniform(-.25, .25)) * 512 / n
            flame(A, (x, 262), -np.pi / 2 + rng.uniform(-.12, .12), rng.uniform(a, b), rng.uniform(w0, w1), h, rng.choice([-1, 1]) * rng.uniform(.10, .26))
    for k in range(26):
        x, y, r = rng.uniform(0, 512), rng.uniform(4, 130), rng.uniform(1.5, 5.5)
        flame(A, (x, y), -np.pi / 2, r * 4, r, .6)
    return A.get()


def cr_earth():
    A = Art(W, H, True)
    for k in range(16):
        x, h, w = k * 512 / 16 + rng.uniform(-9, 9), rng.uniform(70, 236) * (1 if k % 3 else .62), rng.uniform(15, 30)
        tip = (x + rng.uniform(-16, 16), 256 - h)
        A.poly([(x - w, 258), tip, (x + w * .1, 258)], .30)
        A.poly([(x + w * .1, 258), tip, (x + w, 258)], .08)
        A.ribbon([(x + w * .1, 256), ((x + w * .1 + tip[0]) / 2, 256 - h / 2), tip], [3.4, 2.6, .6], .98)
    for k in range(34):
        x, y, r = rng.uniform(0, 512), rng.uniform(10, 190), rng.uniform(2, 8)
        a = rng.uniform(0, 6.28, 5)
        a.sort()
        A.poly(np.stack([x + np.cos(a) * r, y + np.sin(a) * r], 1), rng.choice([.08, .3, .95]))
    return A.get()


def cr_metal():
    A = Art(W, H, True)
    for k in range(40):
        x, h, w = k * 512 / 40 + rng.uniform(-5, 5), rng.uniform(60, 250), rng.uniform(2, 11)
        A.poly([(x - w, 258), (x + rng.uniform(-3, 3), 256 - h), (x + w, 258)], .28 + .5 * rng.rand())
    for k in range(18):
        x, h, w = rng.uniform(0, 512), rng.uniform(40, 160), rng.uniform(1.5, 4)
        A.poly([(x - w, 258), (x, 256 - h), (x + w, 258)], 1.)
    for k in range(22):
        A.star((rng.uniform(0, 512), rng.uniform(16, 190)), rng.uniform(6, 19), 4, .15, 0, 1.)
    return A.get()


def cr_water():
    A = Art(W, H, True)
    n = 11
    for heat, s, up in ((.24, 1., 0), (.52, .72, 10), (.92, .28, 18)):
        r = np.random.RandomState(9)
        for k in range(n):
            x, h, w, lean = (k + r.uniform(-.2, .2)) * 512 / n, r.uniform(110, 215), r.uniform(17, 25), r.uniform(-26, 26)
            t = np.linspace(0, 1, 24)
            p = np.stack([x + lean * t ** 1.6, 262 - (h - up) * t], 1)
            wd = (w * 2.1 * (1 - t) ** 1.5 + 13 * np.exp(-((t - .93) / .10) ** 2) + 7) * s
            A.ribbon(p, wd, heat)
            A.disc(p[-1], 7.5 * s, heat)
            if s == 1:
                for j in range(3):
                    A.disc((p[-1][0] + r.uniform(-22, 22), p[-1][1] - r.uniform(8, 40)), r.uniform(2, 6), .7)
        A.poly([(-5, 262), (-5, 262 - 34 * s), (517, 262 - 34 * s), (517, 262)], heat)
    return A.get()


def cr_plain():
    A = Art(W, H, True)
    for k in range(20):
        x, h = k * 512 / 20 + rng.uniform(-8, 8), rng.uniform(80, 240)
        t = np.linspace(0, 1, 30)
        A.ribbon(np.stack([x + 14 * np.sin(t * 5 + k), 260 - h * t], 1), rng.uniform(12, 26) * (1 - t) ** .8, .25 + .4 * rng.rand())
        A.ribbon(np.stack([x + 14 * np.sin(t * 5 + k), 260 - h * .7 * t], 1), rng.uniform(3, 7) * (1 - t) ** .8, .95)
    return A.get()


def order(kind, s):
    n = noise(W, H, 6, 4, 4, s + 40)
    y, x = np.mgrid[0:H, 0:W]
    if kind == 'stroke':
        o = .42 * n + .40 * x / W + .18 * y / H
    else:
        o = .50 * n + .50 * y / H
    o = (o - o.min()) / (o.max() - o.min())
    return .04 + .96 * o


L = []
for i, f in enumerate((st_wood, st_fire, st_earth, st_metal, st_water, st_plain)):
    a, g = f()
    L.append(np.dstack([a, g, order('stroke', i)]))
for i, f in enumerate((cr_wood, cr_fire, cr_earth, cr_metal, cr_water, cr_plain)):
    a, g = f()
    L.append(np.dstack([a, g, order('crown', i + 9)]))
Image.fromarray((np.vstack(L) * 255 + .5).astype(np.uint8), 'RGB').save(f'{OUT}/fx_shapes.png')

# ---------------------------------------------------------------- seals
N = 512
c0 = (N / 2, N / 2)
TRI = ((1, 1, 1), (0, 1, 1), (1, 0, 1), (0, 0, 1), (1, 1, 0), (0, 1, 0), (1, 0, 0), (0, 0, 0))


def P(r, a):
    """polar, a in turns from the top, clockwise; r in 0..1"""
    a = np.asarray(a) * 2 * np.pi
    return np.stack(np.broadcast_arrays(c0[0] + np.sin(a) * np.asarray(r) * N * .49, c0[1] - np.cos(a) * np.asarray(r) * N * .49), -1)


def ring(A, r, w, heat=.6, a0=0., a1=1.):
    a = np.linspace(a0, a1, 181)
    A.poly(np.vstack([P(r + w / 2, a), P(r - w / 2, a)[::-1]]), heat)


def seg(A, p, w, heat=.6):
    A.ribbon(p, w, heat)


def trigrams(A, r=.755, heat=.75):
    for k, t in enumerate(TRI):
        a = k / 8
        for j, whole in enumerate(t):
            rr = r + (j - 1) * .042
            hw = .036 / rr * .80
            for s0, s1 in (((-1, 1),) if whole else ((-1, -.18), (.18, 1))):
                q = np.linspace(a + s0 * hw, a + s1 * hw, 8)
                A.poly(np.vstack([P(rr + .013, q), P(rr - .013, q)[::-1]]), heat)


def band(A, el):
    r0, r1 = .885, .955
    if el == 0:
        for k in range(24):
            a = k / 24
            q = P(.905 + .03 * (k % 2), a)
            A.leaf(q, 2 * np.pi * a + (.35 if k % 2 else -.35), 26, 5.5, .7, 1.)
    elif el == 1:
        for k in range(36):
            a = np.linspace(k / 36, (k + 1) / 36, 6)
            A.poly(np.vstack([P(r0, a), P([r1 + .02], a[1:2])]), .55 if k % 2 else .85)
    elif el == 2:
        for k in range(20):
            a = k / 20
            f = lambda u, v: P(r0 + .008 + v * .055, a + u / 20)
            seg(A, np.array([f(.06, 0), f(.06, 1), f(.80, 1), f(.80, .30), f(.36, .30), f(.36, .62), f(.58, .62)]).reshape(-1, 2), 2.4, .7)
    elif el == 3:
        for k in range(28):
            q = P(.92, k / 28)
            A.star(q, 9 if k % 2 == 0 else 5, 4, .22, 2 * np.pi * k / 28, .95) if k % 2 == 0 else A.disc(q, 2.6, .8)
    elif el == 4:
        for k in range(30):
            for j, rr in enumerate((.030, .019, .009)):
                a = np.linspace(-1, 1, 14)
                p = np.array([P(.888 + rr * 2.1 * np.sqrt(max(1 - u * u, 0)), k / 30 + u * rr * .55) for u in a]).reshape(-1, 2)
                seg(A, p, 1.8, .7)
    else:
        for k in range(60):
            seg(A, P([r0, r0 + (.06 if k % 5 == 0 else .03)], k / 60), 2.2, .7)


def heart(A, el):
    if el == 0:                                  # lotus of eight, three winds in the middle
        for n, r0, r1, w, h in ((8, .30, .60, .070, .45), (8, .18, .42, .050, .75)):
            for k in range(n):
                a = (k + (.5 if r1 < .5 else 0)) / n
                t = np.linspace(0, 1, 16)
                rr = r0 + (r1 - r0) * t
                d = w * np.sin(np.pi * t ** .75) / np.maximum(rr, .1) * .5
                A.ribbon(np.vstack([P(rr, a - d), P(rr, a + d)[::-1]]), 2.6, h)
        for k in range(3):
            t = np.linspace(0, 1, 30)
            A.ribbon(P(.03 + .13 * t, k / 3 + .55 * t), 9 * np.sin(np.pi * t ** .6), .9)
    elif el == 1:                                # wheel of flames
        for k in range(12):
            q = P(.36, k / 12)
            flame(A, q, 2 * np.pi * k / 12 - np.pi / 2 + .35, 62, 12, .40, .3)
            flame(A, q, 2 * np.pi * k / 12 - np.pi / 2 + .35, 38, 6, .9, .3)
        ring(A, .34, .016, .8)
        for k in range(3):
            t = np.linspace(0, 1, 30)
            A.ribbon(P(.02 + .27 * t, k / 3 + .42 * t), 24 * np.sin(np.pi * t ** .5) * (1 - t * .4), .5 + .2 * k)
    elif el == 2:                                # tortoise shell and a mountain
        s = .150
        for i in range(-3, 4):
            for j in range(-3, 4):
                x, y = s * 1.5 * i, s * np.sqrt(3) * (j + .5 * (i % 2))
                if np.hypot(x, y) < .50:
                    a = np.arange(7) * np.pi / 3
                    for kk, w, h in ((.92, 2.6, .6), (.60, 1.8, .85)):
                        A.ribbon(np.stack([c0[0] + (x + np.cos(a) * s * kk) * N * .49, c0[1] + (y + np.sin(a) * s * kk) * N * .49], 1), w, h)
    elif el == 3:                                # star of eight and two crescents
        for k in range(8):
            a = k / 8
            A.ribbon(np.vstack([P(.56, a), P(.22, a + 1 / 16), P(.56, a + 1 / 8)]), 2.4, .6)
            A.ribbon(np.vstack([P(.38, a), P(.12, a + 1 / 16), P(.38, a + 1 / 8)]), 1.8, .9)
        a = np.linspace(.08, .92, 60)
        A.ribbon(P(.30, a), 11 * np.sin(np.pi * np.linspace(0, 1, 60)), .95)
    elif el == 4:                                # frost flower on ripples
        for r, w in ((.55, .010), (.47, .006), (.16, .008)):
            ring(A, r, w, .5)
        for k in range(6):
            a = k / 6
            seg(A, P(np.array([.05, .53]), a), 4, .9)
            for rr, l in ((.20, .10), (.31, .13), (.42, .09)):
                for sg in (-1, 1):
                    q = P(rr, a)
                    b = 2 * np.pi * a + sg * np.pi / 3
                    A.ribbon(np.stack([q, q + np.array([np.sin(b), -np.cos(b)]) * l * N * .49]), [3.4, 1.2], .8)
    else:
        for k in range(5):
            a = np.linspace(0, 1, 12)
            A.ribbon(np.vstack([P(.55, k / 5), P(.55, (k + 2) / 5)]), 2.4, .6)
        ring(A, .20, .010, .9)


L = []
for el in range(6):
    A = Art(N, N)
    ring(A, .975, .016, .75)
    ring(A, .872, .006, .55)
    ring(A, .640, .012, .75)
    ring(A, .605, .005, .5)
    trigrams(A)
    band(A, el)
    heart(A, el)
    for k in range(8):                           # small beads between the signs
        A.disc(P(.755, (k + .5) / 8), 4.2, .95)
    a, g = A.get()
    y, x = np.mgrid[0:N, 0:N]
    u, v = (x + .5 - N / 2) / (N * .49), (N / 2 - y - .5) / (N * .49)
    r, an = np.hypot(u, v), (np.arctan2(u, v) / (2 * np.pi)) % 1
    glow = gaussian_filter(a, 5) * .55
    a2 = np.clip(np.maximum(a, glow) + .10 * sm(1.0, .2, r) * (r < .98), 0, 1)
    g2 = np.where(a > .25, g, .25)
    o = .06 + .90 * np.where(r > .62, an, (an * 6) % 1 * .5 + .5 * (1 - r))
    L.append(np.dstack([a2, g2, o]))
Image.fromarray((np.vstack(L) * 255 + .5).astype(np.uint8), 'RGB').save(f'{OUT}/fx_circles.png')

# ---------------------------------------------------------------- guardian spirits, 1024
N2 = 1024


def feather(A, q, ang, L, W, h0, h1, eye=False):
    """a plume with a rib and barbs"""
    t = np.linspace(0, 1, 26)
    w = W * np.sin(np.pi * np.clip(t, 0, 1) ** .62) ** .7
    c, s = np.cos(ang), np.sin(ang)
    bend = .10 * L * t * t
    f = lambda x, y: np.stack([q[0] + x * c - y * s, q[1] + x * s + y * c], 1)
    A.poly(np.vstack([f(t * L, bend + w), f(t * L, bend - w)[::-1]]), h0)
    A.poly(np.vstack([f(t * L * .92, bend + w * .55), f(t * L * .92, bend - w * .55)[::-1]]), h1)
    A.ribbon(f(t * L * .96, bend), np.linspace(W * .22, .8, 26), 1.)
    if eye:
        p = f(np.array([L * .80]), np.array([.10 * L * .64]))[0]
        A.disc(p, W * .80, .85)
        A.disc(p, W * .50, .15)
        A.disc(p, W * .26, 1.)


def bird():
    """vermilion bird rising with spread wings"""
    A = Art(N2, N2)
    c = np.array([512, 500.])
    for k, (dx, sw, L) in enumerate(((-150, -.55, 420), (150, .55, 420), (-84, -.30, 470), (84, .30, 470), (0, 0, 500))):       # tail plumes
        t = np.linspace(0, 1, 40)
        p = np.stack([512 + dx * t ** 1.3 + 46 * np.sin(t * 5 + k) * t * (1 if dx <= 0 else -1), 600 + (L - 110) * t], 1)
        A.ribbon(p, 34 * (1 - t) ** .5 + 8, .25)
        A.ribbon(p, 16 * (1 - t) ** .5 + 4, .55)
        feather(A, p[-1] - [0, 70], np.pi / 2 + sw * .4, 96, 27, .35, .62, True)
    for sg in (-1, 1):
        for n, r0, L0, L1, W0, a0, a1, h in ((13, 210, 330, 200, 24, -1.12, .42, .22), (11, 150, 250, 150, 21, -1.02, .45, .42), (9, 90, 180, 110, 18, -.95, .5, .62)):
            for k in range(n):
                z = k / (n - 1)
                a = a0 + (a1 - a0) * z
                base = c + np.array([sg * (40 + r0 * np.cos(a * .8) * (1 - z * .55)), -60 + r0 * np.sin(a) * .72 + 30 * z])
                ang = a if sg > 0 else np.pi - a
                L = L0 + (L1 - L0) * z
                feather(A, base, ang, L, W0, h, min(h + .28, .95))
        t = np.linspace(0, 1, 40)                                                       # the arm of the wing
        p = np.stack([c[0] + sg * (30 + 235 * t), c[1] - 40 - 190 * np.sin(t * 1.9) ** 1.1], 1)
        A.ribbon(p, 46 * (1 - t * .75), .70)
        A.ribbon(p + [0, -6], 14 * (1 - t * .6), 1.)
    t = np.linspace(0, 1, 40)
    body = np.stack([512 + 16 * np.sin(t * 5), 636 - 330 * t], 1)
    A.ribbon(body, 10 + 104 * np.sin(np.pi * np.clip(1 - t, 0, 1) ** 1.5) ** .9 + 26 * t, .60)
    A.ribbon(body + [-10, 0], 34 * np.sin(np.pi * (1 - t) ** 1.4) + 6, .95)
    h = body[-1]
    A.disc(h, 33, .72)
    A.poly([h + [20, -12], h + [76, 8], h + [18, 16]], 1.)
    A.disc(h + [10, -6], 6, .05)
    for k, a in enumerate((-2.3, -1.95, -1.62, -1.30)):
        feather(A, h + [-6, -16], a, 98 - 10 * abs(k - 1.5), 9, .45, .85, False)
        A.disc(h + [-6, -16] + np.array([np.cos(a), np.sin(a)]) * (98 - 10 * abs(k - 1.5)), 9, 1.)
    for k in range(44):
        a, r = rng.uniform(0, 6.28), rng.uniform(250, 500)
        flame(A, (512 + np.cos(a) * r, 520 + np.sin(a) * r * .9), -np.pi / 2 + rng.uniform(-.4, .4), rng.uniform(16, 44), rng.uniform(4, 9), .5)
    return A.get()


def moonrabbit():
    A = Art(N2, N2)
    c = np.array([512, 512.])
    A.disc(c, 400, .50)
    for x, y, r in ((330, 330, 70), (420, 250, 40), (690, 300, 88), (760, 470, 50), (300, 640, 60), (730, 690, 72)):
        A.disc((x, y), r, .34)
        A.disc((x + 5, y + 6), r * .82, .42)
    # a cassia tree on the right, the rabbit with its mortar on the left
    t = np.linspace(0, 1, 40)
    A.ribbon(np.stack([770 - 60 * np.sin(t * 2.2), 850 - 420 * t], 1), 42 * (1 - t) + 12, .16)
    for a, b, d in ((.42, -150, -70), (.62, 110, -80), (.80, -110, -90)):
        q = np.array([770 - 60 * np.sin(a * 2.2), 850 - 420 * a])
        A.ribbon(np.stack([q[0] + b * t, q[1] + d * t ** .8], 1), 18 * (1 - t) + 6, .16)
    for k in range(46):
        a, r = rng.uniform(0, 6.28), rng.uniform(0, 1) ** .5
        A.leaf((715 + np.cos(a) * r * 175, 400 + np.sin(a) * r * 95), rng.uniform(0, 6.28), 40, 9, .20 if k % 3 else .85, .5)
    o = np.array([420, 700.])
    E = lambda x, y, rx, ry, rot=0., h=.08: A.poly(np.stack([o[0] + x + np.cos(q_) * rx * np.cos(rot) - np.sin(q_) * ry * np.sin(rot), o[1] + y + np.cos(q_) * rx * np.sin(rot) + np.sin(q_) * ry * np.cos(rot)], 1), h)
    q_ = np.linspace(0, 2 * np.pi, 50, endpoint=False)
    E(0, 40, 88, 100, .25)                       # body
    E(30, -84, 58, 50, .1)                       # head
    E(66, -66, 26, 20, .2)
    E(-8, -178, 20, 74, -.32)
    E(38, -186, 20, 74, -.04)
    E(-96, 96, 30, 28)                           # tail
    E(10, 132, 92, 28)                           # foot
    A.ribbon(np.array([o + [40, -10], o + [96, -40], o + [150, -64]]), [34, 26, 20], .08)
    A.disc(o + [48, -96], 7, 1.)
    A.ribbon(np.array([o + [150, -200], o + [150, 40]]), [18, 18], .95)          # pestle
    A.poly([o + [112, -240], o + [188, -240], o + [180, -150], o + [120, -150]], .95)
    A.poly([o + [84, 40], o + [216, 40], o + [196, 100], o + [172, 118], o + [186, 160], o + [114, 160], o + [128, 118], o + [104, 100]], .95)
    a, g = A.get()
    y, x = np.mgrid[0:N2, 0:N2]
    r = np.hypot(x - 512, y - 512)
    halo = sm(512, 400, r) ** 2 * .55
    rim = sm(12, 0, np.abs(r - 404)) + .7 * sm(3.5, 0, np.abs(r - 436)) + .5 * sm(2.5, 0, np.abs(r - 458))
    a = np.clip(np.maximum(np.maximum(a * sm(404, 400, r), halo), rim), 0, 1)
    g = np.where(r < 400, g, .55)
    g = np.maximum(g, np.clip(rim, 0, 1))
    return a, g


def frost():
    A = Art(N2, N2)
    c = np.array([512, 512.])

    def arm(q, ang, L, w, depth):
        d = np.array([np.sin(ang), -np.cos(ang)])
        e = q + d * L
        A.ribbon(np.stack([q, q + d * L * .5, e]), [w, w * .8, w * .25], .35 + .2 * depth)
        A.ribbon(np.stack([q, e]), [w * .35, 1.], 1.)
        if depth < 2:
            n = 5 if depth == 0 else 3
            for k in range(n):
                z = (k + 1) / (n + .6)
                l = L * (.40 if depth == 0 else .34) * (1 - .55 * abs(z - .45))
                for sg in (-1, 1):
                    arm(q + d * L * z, ang + sg * np.pi / 3, l, w * .55, depth + 1)
        else:
            A.disc(e, w * .45, 1.)
    for k in range(6):
        arm(c, k * np.pi / 3, 418, 24, 0)
        a = k * np.pi / 3 + np.pi / 6
        d = np.array([np.sin(a), -np.cos(a)])
        n = np.array([-d[1], d[0]])
        for r, w, l in ((110, 24, 108), (170, 15, 86)):
            A.poly([c + d * (r - 60), c + d * r + n * w, c + d * (r + l), c + d * r - n * w], .55)
            A.ribbon(np.stack([c + d * (r - 50), c + d * (r + l - 6)]), [4, 1], 1.)
    A.star(c, 74, 6, .5, 0, 1.)
    return A.get()


def brush():
    """a circle in one breath, heavy where it began, dry where it ends"""
    A = Art(N2, N2)
    for k in range(230):
        z = rng.normal(0, .42)
        if abs(z) > 1:
            continue
        r = 372 + 70 * z
        a0 = -.30 + rng.uniform(0, .10)
        a1 = a0 + 5.75 - abs(z) * .7 - rng.uniform(0, 1.9) * rng.rand()
        a = np.linspace(a0, a1, 90)
        t = np.linspace(0, 1, 90)
        rr = r + 12 * np.sin(a * 2 + 1) - 26 * t * z
        A.ribbon(np.stack([512 + np.sin(a) * rr, 512 - np.cos(a) * rr * .97], 1), rng.uniform(3, 11) * (1 - .55 * t) * sm(0, .03, t) * sm(0, .03, 1 - t), .02 + .10 * rng.rand())
    a = np.linspace(-.2, 5.1, 120)
    t = np.linspace(0, 1, 120)
    A.ribbon(np.stack([512 + np.sin(a) * 446, 512 - np.cos(a) * 434], 1), 7 * np.sin(np.pi * t) ** .5, .97)
    A.ribbon(np.stack([512 + np.sin(a + .3) * 304, 512 - np.cos(a + .3) * 296], 1), 4 * np.sin(np.pi * t) ** .5, .92)
    for k in range(70):
        b, r = rng.uniform(0, 6.28), 372 + rng.choice([-1, 1]) * rng.uniform(80, 130)
        A.disc((512 + np.sin(b) * r, 512 - np.cos(b) * r), rng.uniform(2, 13) * rng.rand(), .05 if k % 4 else .95)
    # the sign for mountain in three strokes
    t = np.linspace(0, 1, 40)
    s = lambda p0, p1, w, lean=0: A.ribbon(np.stack([p0[0] + (p1[0] - p0[0]) * t + lean * np.sin(np.pi * t), p0[1] + (p1[1] - p0[1]) * t], 1), w * (1.15 - .55 * t) * sm(0, .06, t) * sm(0, .10, 1 - t) + 2, .06)
    s((516, 300), (506, 640), 62, -10)
    s((352, 440), (346, 668), 48, 8)
    s((340, 660), (690, 648), 46, 0)
    s((690, 420), (684, 690), 50, 8)
    return A.get()


def wheel():
    """winds chasing one another, for the wood spirit's ground"""
    A = Art(N2, N2)
    for k in range(6):
        for j in range(5):
            t = np.linspace(0, 1, 70)
            a = k * np.pi / 3 + j * .10 + 2.6 * t
            r = 60 + 420 * t ** .8 - j * 16
            A.ribbon(np.stack([512 + np.sin(a) * r, 512 - np.cos(a) * r], 1), (24 - 4 * j) * np.sin(np.pi * t ** .8), (.95, .3, .5, .35, .6)[j])
    for k in range(40):
        a, r = rng.uniform(0, 6.28), rng.uniform(150, 480)
        A.leaf((512 + np.sin(a) * r, 512 - np.cos(a) * r), a + .4, rng.uniform(34, 62), rng.uniform(8, 13), .55)
    return A.get()


def claws():
    """three cuts side by side, torn open from the upper right to the lower left"""
    A = Art(N2, N2)
    t = np.linspace(0, 1, 70)
    d = np.array([-.52, .855])
    n = np.array([-d[1], d[0]])
    for k, (off, L, w) in enumerate(((-190, 820, 62), (0, 930, 84), (190, 800, 58))):
        bow = 70 * np.sin(np.pi * t) - 20
        mid = np.array([512, 512]) + n * (off + 0 * t)[:, None] + d * ((t - .5) * L)[:, None] + n * bow[:, None]
        wd = w * np.sin(np.pi * t ** .72) ** 1.25
        tear = 1 + .22 * np.sin(t * 47 + k * 2) * np.sin(t * 19 + k)
        A.ribbon(mid, wd * 1.75 * tear + 1, .16)
        A.ribbon(mid + n * 4, wd * 1.15 * tear + 1, .55)
        A.ribbon(mid + n * 9, wd * .55 + .8, 1.)
        for j in range(16):                                                            # splinters torn off along the edges
            z = rng.uniform(.10, .92)
            q = mid[int(z * 69)]
            sg = rng.choice([-1, 1])
            a = np.arctan2(d[1], d[0]) + sg * rng.uniform(.25, .7)
            L1 = rng.uniform(26, 90) * np.sin(np.pi * z)
            e = q + n * sg * wd[int(z * 69)] * .8
            A.poly([e, e + np.array([np.cos(a), np.sin(a)]) * L1, e + d * 16], rng.choice([.3, .6, 1.]))
    for _ in range(36):
        A.star((rng.uniform(190, 840), rng.uniform(120, 900)), rng.uniform(5, 20), 4, .16, .4, 1.)
    return A.get()


def lord():
    """the tiger of the old screens, all in one brush: round eyes, the sign for king, a ruff like flames"""
    A = Art(N2, N2)
    c = np.array([512., 530.])
    t = np.linspace(0, 1, 40)

    def st(pts, w, heat=.95, both=True):
        """a stroke that swells and thins out; mirrored"""
        pts = np.asarray(pts, float)
        u = np.linspace(0, 1, len(pts))
        P_ = np.stack([np.interp(t, u, pts[:, 0]), np.interp(t, u, pts[:, 1])], 1)
        for _ in range(3):
            P_[1:-1] = .25 * P_[:-2] + .5 * P_[1:-1] + .25 * P_[2:]
        for sg in ((1, -1) if both else (1,)):
            A.ribbon(np.stack([c[0] + sg * P_[:, 0], c[1] + P_[:, 1]], 1), w * np.sin(np.pi * np.clip(t * .94 + .04, 0, 1)) ** .6 + 1.5, heat)
    for k in range(46):                                                                  # ruff
        a = -2.55 + 5.10 * k / 45 + np.pi / 2
        r = 318 + 18 * np.sin(k * 2.1)
        q = c + np.array([np.cos(a) * r * 1.02, np.sin(a) * r * .94 + 8])
        L = (118 if k % 2 else 84) * (1 + .2 * np.sin(k * 1.3))
        flame(A, q, a + .20 * np.sign(np.cos(a)) * np.sin(a), L, 21, .30 if k % 3 else .72, .20 * np.sign(np.cos(a)))
    a = np.linspace(0, 2 * np.pi, 90, endpoint=False)
    A.poly(np.stack([c[0] + np.cos(a) * 332 * (1 + .05 * np.cos(2 * a)), c[1] + np.sin(a) * 300 + 6], 1), .40)
    A.poly(np.stack([c[0] + np.cos(a) * 314 * (1 + .05 * np.cos(2 * a)), c[1] + np.sin(a) * 283 + 6], 1), .10)
    for sg in (-1, 1):                                                                   # ears
        q = c + np.array([sg * 236, -262])
        A.disc(q, 88, .45)
        A.disc(q, 66, .08)
        A.disc(q + [-sg * 6, 12], 40, .55)
        e = c + np.array([sg * 138, -52])                                                 # eyes as wide as moons
        A.disc(e, 92, .95)
        A.disc(e, 78, .30)
        A.disc(e, 66, .70)
        A.disc(e + [-sg * 8, 4], 33, .02)
        A.disc(e + [-sg * 20, -12], 11, 1.)
    # king
    for y, w, h in ((-262, 92, 27), (-208, 76, 24), (-150, 112, 30)):
        st([(-w, y + 5), (0, y - 6), (w, y + 4)], h, 1., False)
    st([(0, -268), (2, -210), (0, -146)], 24, 1., False)
    st([(58, -152), (128, -186), (212, -158), (246, -112)], 30, 1.)                          # brows
    st([(150, -216), (196, -246), (250, -226)], 22)
    for x, y, L, b in ((306, -66, 104, 30), (314, -2, 128, 20), (296, 64, 132, 2), (258, 126, 120, -22)):        # cheeks
        st([(x + 10, y - 10), (x - L * .5, y + b * .2), (x - L, y + b)], 27, .9)
    st([(26, -70), (36, 10), (56, 52)], 20, .8)                                              # nose
    A.poly([c + [-62, 40], c + [62, 40], c + [40, 86], c + [0, 104], c + [-40, 86]], 1.)
    for sg in (-1, 1):
        A.disc(c + [sg * 24, 68], 9, .02)
    st([(0, 104), (0, 130), (0, 146)], 13, .9, False)
    st([(0, 144), (62, 176), (128, 152), (158, 112)], 22, 1.)
    mo = np.stack([np.cos(a[:46]) * 104, np.sin(a[:46]) * 92 + 172], 1)                        # open mouth
    A.poly(c + mo, .62)
    A.poly(c + np.stack([np.cos(a[:46]) * 88, np.sin(a[:46]) * 76 + 176], 1), .02)
    A.poly(c + np.stack([np.cos(a[:46]) * 54, np.sin(a[:46]) * 30 + 214], 1), .55)
    for sg in (-1, 1):
        A.poly([c + [sg * 84, 166], c + [sg * 52, 168], c + [sg * 64, 236]], 1.)
        A.poly([c + [sg * 60, 262], c + [sg * 34, 266], c + [sg * 44, 212]], 1.)
        for i in range(4):                                                               # whiskers
            q = np.stack([c[0] + sg * (96 + 300 * t), c[1] + 96 + 18 * i + (34 * i - 66) * t - 40 * np.sin(np.pi * t)], 1)
            A.ribbon(q, 6.5 * (1 - t) + 1.5, 1.)
        for i in range(3):
            A.disc(c + [sg * (70 + 22 * i), 108 + 9 * i], 5.5, 1.)
    return A.get()


L = []
for i, f in enumerate((wheel, bird, brush, moonrabbit, frost, claws, lord)):
    a, g = f()
    y, x = np.mgrid[0:N2, 0:N2]
    r = np.hypot(x - 512, y - 512) / 512
    n = noise(N2, N2, 7, 7, 5, i + 70, False)
    o = .55 * n + .45 * (1 - np.clip(r, 0, 1))
    if i == 2:
        o = .35 * n + .65 * ((np.arctan2(x - 512, 512 - y) + .35) / (2 * np.pi) % 1)
    if i == 5:
        o = .25 * n + .75 * np.clip((.52 * (512 - x) + .855 * (y - 512)) / 900 + .5, 0, 1)
    o = .04 + .96 * (o - o.min()) / (o.max() - o.min())
    glow = gaussian_filter(a, 9) * (.42 if i != 2 else .0)
    L.append(np.dstack([np.maximum(a, glow), np.where(a > .2, g, .3 if i != 2 else g), o]))
Image.fromarray((np.clip(np.vstack(L), 0, 1) * 255 + .5).astype(np.uint8), 'RGB').save(f'{OUT}/fx_spirits.png')
