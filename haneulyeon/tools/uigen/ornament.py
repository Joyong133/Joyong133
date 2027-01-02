"""Lacquer and mother-of-pearl: the ornaments of the interface.  ornament.py <out dir> <title font.ttf> <latin font.ttf> [names]      fonts: GowunBatang-Bold, IBMPlexSansKR-SemiBold
board.png, ribbon.png   R nacre inlay, G which piece of shell (its angle to the light), B gold wire
starmap.png             R chart lines, G stars, B milky way        (after the old round star charts)
pedestal.png            R lines, G raised parts                     (after lotus roof tiles)
logo.png                the name of the game with its kite"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import binary_fill_holes, gaussian_filter
from scipy.spatial import cKDTree
OUT = sys.argv[1]
SS = 3


class Art:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new('L', (w * SS, h * SS))
        self.d = ImageDraw.Draw(self.im)

    def poly(self, p, v=255):
        self.d.polygon([(x * SS, y * SS) for x, y in p], fill=v)

    def stroke(self, p, w0, w1=None, v=255, ease=1.):
        """a brush line that changes its width"""
        p = np.asarray(p, float)
        t = np.linspace(0, 1, len(p)) ** ease
        w = w0 + ((w0 if w1 is None else w1) - w0) * t
        d = np.gradient(p, axis=0)
        n = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        a, b = p + n * w[:, None] / 2, p - n * w[:, None] / 2
        for i in range(len(p) - 1):
            self.poly([a[i], a[i + 1], b[i + 1], b[i]], v)
        for q, r in zip(p, w / 2):
            self.dot(q, r, v)

    def dot(self, q, r, v=255):
        self.d.ellipse([(q[0] - r) * SS, (q[1] - r) * SS, (q[0] + r) * SS, (q[1] + r) * SS], fill=v)

    def ring(self, q, r, w, v=255):
        self.d.ellipse([(q[0] - r - w / 2) * SS, (q[1] - r - w / 2) * SS, (q[0] + r + w / 2) * SS, (q[1] + r + w / 2) * SS], outline=v, width=max(1, int(round(w * SS))))

    def get(self):
        return np.asarray(self.im.resize((self.w, self.h), Image.LANCZOS), float) / 255


def spiral(c, r, turns, a0, sign=1, tight=.12, n=70):
    t = np.linspace(0, 1, n)
    a = a0 + sign * turns * 2 * np.pi * t
    q = r * (1 - t * (1 - tight))
    return np.stack([c[0] + np.cos(a) * q, c[1] + np.sin(a) * q], 1)


def xf(p, o, s=1., a=0., flip=False):
    p = np.asarray(p, float) * [(-1 if flip else 1), 1] * s
    c, d = np.cos(a), np.sin(a)
    return p @ np.array([[c, d], [-d, c]]) + o


def bez(*p, n=40):
    p = [np.asarray(q, float) for q in p]
    t = np.linspace(0, 1, n)[:, None]
    while len(p) > 1 and p[0].ndim == 1:
        p = [q[None] * np.ones((n, 1)) for q in p]
    while len(p) > 1:
        p = [a * (1 - t) + b * t for a, b in zip(p[:-1], p[1:])]
    return p[0]


def cloud(A, o, s, flip=False, a=0., v=255):
    """five curled heads and a long tail"""
    T = lambda p: xf(p, o, s, a, flip)
    w = .085 * s
    for c, r, tu, a0, sg in (((0, 0), .42, 1.55, np.pi * .55, 1), ((-.62, .20), .30, 1.45, np.pi * .9, 1), ((.60, .22), .32, 1.5, np.pi * .25, -1), ((-1.05, .42), .19, 1.3, np.pi, 1), ((1.06, .46), .20, 1.3, 0, -1)):
        A.stroke(T(spiral(c, r, tu, a0, sg)), w * (r / .42) ** .5, w * .45, v)
    A.stroke(T(bez((-1.25, .56), (-.5, .78), (.4, .40), (1.2, .66), (2.1, .50), (3.0, .74))), w * 1.0, w * .15, v)
    A.stroke(T(bez((-.9, .76), (-.2, .98), (.7, .64), (1.5, .90), (2.3, .82))), w * .8, w * .12, v)
    A.stroke(T(bez((-1.3, .60), (-1.9, .70), (-2.5, .52), (-3.0, .70))), w * .8, w * .1, v)


def petal(A, o, a, L, W, v=255, tip=.12, cut=True):
    """a pointed petal with a carved middle line"""
    t = np.linspace(0, 1, 18)
    k = np.sin(np.pi * t ** .72) ** .8 * W / 2
    e = np.stack([t * L, k], 1)
    p = np.vstack([e, (e * [1, -1])[::-1]])
    A.poly(xf(p, o, 1., a), v)
    if cut:
        A.stroke(xf([(L * .16, 0), (L * .80, 0)], o, 1., a), W * .07, W * .03, 0)


def blossom(A, o, r, n=8, a0=0., v=255):
    for k in range(n):
        petal(A, o, a0 + (k + .5) * 2 * np.pi / n, r, r * .62, int(v * .80), cut=False)
    A.dot(o, r * .66, 0)
    for k in range(n):
        petal(A, o, a0 + k * 2 * np.pi / n, r * .80, r * .46, v)
    A.dot(o, r * .27, 0)
    A.dot(o, r * .20, v)
    for k in range(6):
        A.dot((o[0] + np.cos(k * np.pi / 3) * r * .11, o[1] + np.sin(k * np.pi / 3) * r * .11), r * .032, 0)


def leaf(A, o, a, L, v=255):
    p = xf(bez((0, 0), (.25, -.42), (.75, -.34), (1, 0), n=14), o, L, a)
    q = xf(bez((1, 0), (.70, .10), (.30, .16), (0, 0), n=14), o, L, a)
    A.poly(np.vstack([p, q]), v)
    A.stroke(xf(bez((.08, -.02), (.4, -.16), (.88, -.04), n=12), o, L, a), L * .035, L * .02, 0)


def vine(A, x0, x1, y, amp, per, v=255, w=4., flower=1., seed=0):
    """a wandering stem: curls and blossoms in its bends, leaves along the way"""
    r = np.random.default_rng(seed)
    x = np.linspace(x0, x1, 400)
    k = 2 * np.pi / per
    f = np.clip(np.minimum((x - x0), (x1 - x)) / (per * .5), 0, 1)
    c = np.stack([x, y + np.sin((x - x0) * k) * amp * f], 1)
    A.stroke(c, w, w, v)
    n = int((x1 - x0) / (per / 2))
    for i in range(n):
        xm = x0 + (i + .5) * per / 2
        s = 1 if i % 2 == 0 else -1                 # which way this bend goes
        o = (xm, y + s * amp * .10)
        if i % 2 == 0 or flower > 1:
            blossom(A, o, amp * .62 * min(flower, 1), 8, .2 * i, v)
        else:
            A.stroke(spiral(o, amp * .62, 1.5, -s * np.pi / 2, s), w * .9, w * .5, v)
        for q in (-.30, .30):
            j = int(np.clip((xm + q * per / 2 * 1.5 - x0) / (x1 - x0), 0, .999) * 400)
            d = c[min(j + 1, 399)] - c[max(j - 1, 0)]
            a = np.arctan2(d[1], d[0])
            leaf(A, c[j], a + s * (.75 + .3 * r.random()) * (1 if q > 0 else 1), amp * .60, v)
            leaf(A, c[j], a - s * (.95 + .3 * r.random()), amp * .46, v)


def crane(A, o, s, flip=False, a=0., v=255):
    """a crane on the wing, seen from the side"""
    T = lambda p: xf(p, o, s, a, flip)
    # the far wing, then the near one: fans of feathers
    for hx, hy, a0, a1, L, n, vv in ((.10, -.05, -2.35, -1.35, 1.10, 11, int(v * .72)), (-.02, 0, -2.75, -1.62, 1.45, 14, v)):
        for i in range(n):
            q = i / (n - 1)
            an = a0 + (a1 - a0) * q
            l = L * (.62 + .38 * np.sin(np.pi * (.18 + .72 * q)))
            b = T([(hx, hy)])[0]
            t = np.linspace(0, 1, 14)
            bend = .20 * (1 - q)
            mid = np.stack([hx + np.cos(an + bend * t) * l * t, hy + np.sin(an + bend * t) * l * t], 1)
            k = (.030 + .040 * np.sin(np.pi * np.clip(t * 1.02, 0, 1)) ** .6) * (1 - t ** 6)
            nrm = np.stack([-np.sin(an + bend * t), np.cos(an + bend * t)], 1)
            A.poly(T(np.vstack([mid + nrm * k[:, None], (mid - nrm * k[:, None])[::-1]])), vv)
            A.stroke(T(mid[2:]), .010 * s, .008 * s, 0)
            if i < 5:                               # dark tips
                A.stroke(T(mid[-4:-1]), .035 * s, .02 * s, int(vv * .35))
    body = np.vstack([bez((.62, -.10), (.30, -.24), (-.25, -.16), (-.62, .10), n=24), bez((-.62, .10), (-.20, .22), (.30, .14), (.62, -.10), n=24)])
    A.poly(T(body), 0)
    A.poly(T(body * .94), v)
    A.stroke(T(bez((.52, -.10), (.88, -.18), (.92, .12), (1.22, -.10), (1.46, -.16), n=30)), .095 * s, .055 * s, v)       # neck
    A.dot(T([(1.49, -.17)])[0], .052 * s, v)
    A.poly(T([(1.51, -.21), (1.78, -.15), (1.51, -.135)]), v)
    for k in (0, .05):
        A.stroke(T(bez((-.45, .08 + k * .4), (-.9, .16 + k), (-1.45, .18 + k * 1.6), n=16)), .022 * s, .016 * s, v)
    for k in (-.10, .0, .10):
        petal(A, T([(-.50, .06)])[0], (np.pi - k * 2.2 - .1) if not flip else (k * 2.2 + .1), .40 * s, .10 * s, v, cut=False)


def shell(w, h, size, seed):
    """which piece of shell a pixel belongs to: small cut pieces, each turned a little differently"""
    r = np.random.default_rng(seed)
    m = int(w * h / size ** 2)
    P = r.random((m, 2)) * [w, h]
    y, x = np.mgrid[0:h, 0:w]
    q = np.stack([x + np.sin(y / 17.) * 3, y * 1.7], -1).reshape(-1, 2)
    i = cKDTree(P * [1, 1.7]).query(q)[1]
    v = r.random(m)[i].reshape(h, w)
    return np.clip(v * .8 + .2 * gaussian_filter(r.random((h, w)), 9) * 6 - .5, 0, 1) if False else v


def save(name, *ch):
    a = (np.clip(np.stack(ch, -1), 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(a).save(f'{OUT}/{name}.png', optimize=True)


def frame(G, w, h, m, band=0):
    """gold wire: a double line whose corners step inwards"""
    for k, (i, t) in enumerate(((m, 3.0), (m + 11, 1.2))):
        s = 34 - 6 * k
        P = [(i + s, i), (w - i - s, i), (w - i - s, i + s * .42), (w - i - s * .42, i + s * .42), (w - i - s * .42, i + s), (w - i, i + s), (w - i, h - i - s), (w - i - s * .42, h - i - s), (w - i - s * .42, h - i - s * .42), (w - i - s, h - i - s * .42), (w - i - s, h - i),
             (i + s, h - i), (i + s, h - i - s * .42), (i + s * .42, h - i - s * .42), (i + s * .42, h - i - s), (i, h - i - s), (i, i + s), (i + s * .42, i + s), (i + s * .42, i + s * .42), (i + s, i + s * .42), (i + s, i)]
        for a, b in zip(P[:-1], P[1:]):
            G.stroke([a, b], t, t)
    if band:
        for a, b in (((m + 40, band), (w - m - 40, band)),):
            G.stroke([a, b], 1.6, 1.6)
        for x in (m + 40, w - m - 40):
            G.poly([(x - 7, band), (x, band - 7), (x + 7, band), (x, band + 7)])


def board():
    w, h = 1560, 1000
    A, G, Z = Art(w, h), Art(w, h), Art(w, h)
    frame(G, w, h, 16, 128)
    vine(A, 330, w - 330, h - 50, 20, 150, 255, 2.6, 1., 1)
    for x, f in ((150, False), (w - 150, True)):
        cloud(A, (x, h - 78), 46, f)
    # faint pictures under the writing
    crane(Z, (1180, 420), 215, False, -.18)
    crane(Z, (420, 700), 150, True, .12)
    cloud(Z, (820, 610), 120, False)
    cloud(Z, (1240, 760), 92, True)
    cloud(Z, (330, 330), 100, False)
    save('board', np.maximum(A.get(), Z.get() * .20), shell(w, h, 15, 3), G.get())


def ribbon():
    w, h = 1440, 340
    A, G = Art(w, h), Art(w, h)
    for f in (False, True):
        o = (92, 172) if not f else (w - 92, 172)
        blossom(A, o, 44, 8, .2)
        cloud(A, (o[0] + (-8 if not f else 8), 66), 34, f)
        cloud(A, (o[0] + (-8 if not f else 8), 262), 34, f)
        for y, s in ((120, -1), (226, 1)):
            A.stroke(xf(bez((0, 0), (10, s * 22), (46, s * 26), (70, s * 6)), (o[0] + (20 if not f else -20), y), 1., 0, f), 3.2, 1.2)
            leaf(A, (o[0] + (40 if not f else -40), y + s * 18), (.3 * s if not f else np.pi - .3 * s), 26)
    for y in (16, h - 16):
        G.stroke([(36, y), (w - 36, y)], 2.6, 2.6)
        G.stroke([(60, y + (9 if y < h / 2 else -9)), (w - 60, y + (9 if y < h / 2 else -9))], 1.1, 1.1)
    x = np.linspace(0, 1, w)[None]
    fade = np.clip(np.minimum(x, 1 - x) * 22, 0, 1)
    save('ribbon', A.get(), shell(w, h, 13, 5), G.get() * fade)


def starmap():
    n = 1024
    A, S_ = Art(n, n), Art(n, n)
    c = np.array([n / 2, n / 2])
    r = np.random.default_rng(12)
    for q, t in ((488, 2.4), (470, 1.0), (440, 1.4), (160, 1.2), (300, 1.2)):
        A.ring(c, q, t)
    A.ring(c + [48, -30], 300, 1.0)                                          # the path of the sun
    for i in range(365):
        a = i * 2 * np.pi / 365
        l = 440 + (16 if i % 5 else 28)
        A.stroke([c + np.array([np.cos(a), np.sin(a)]) * 441, c + np.array([np.cos(a), np.sin(a)]) * l], .8, .8, 200)
    cuts = np.cumsum(r.uniform(.5, 1.6, 28))
    for a in cuts / cuts[-1] * 2 * np.pi:
        A.stroke([c + np.array([np.cos(a), np.sin(a)]) * 160, c + np.array([np.cos(a), np.sin(a)]) * 440], .9, .9, 170)
    P = []
    while len(P) < 300:                                                     # constellations: short chains of stars
        a, q = r.random() * 2 * np.pi, 425 * r.random() ** .6
        p = c + np.array([np.cos(a), np.sin(a)]) * q
        if all(np.hypot(*(p - o)) > 19 for o in P):
            P.append(p)
    P = np.array(P)
    free = set(range(len(P)))
    while free:
        i = free.pop()
        chain, d = [i], None
        for _ in range(r.integers(1, 7)):
            L = [(np.hypot(*(P[j] - P[chain[-1]])), j) for j in free]
            if not L or min(L)[0] > 46:
                break
            j = min(L)[1]
            free.discard(j)
            chain.append(j)
        if len(chain) > 1:
            A.stroke(P[chain], 1.3, 1.3, 235)
        for j in chain:
            S_.dot(P[j], r.choice([2.0, 2.6, 3.4], p=[.55, .33, .12]))
    for _ in range(900):
        a, q = r.random() * 2 * np.pi, 480 * r.random() ** .5
        S_.dot(c + np.array([np.cos(a), np.sin(a)]) * q, r.uniform(.5, 1.0), int(r.uniform(70, 200)))
    y, x = np.mgrid[0:n, 0:n] / n - .5
    band = np.exp(-((np.hypot(x - .34, y + .24) - .52) / .062) ** 2)
    f = gaussian_filter(r.random((n, n)), 14, mode='wrap')
    f = (f - f.mean()) / f.std()
    save('starmap', A.get(), S_.get(), np.clip(band * (.62 + .22 * f), 0, 1) * (np.hypot(x, y) < .47))


def pedestal():
    n = 768
    A, F = Art(n, n), Art(n, n)
    c = (n / 2, n / 2)
    for q, t in ((372, 5), (352, 1.6), (300, 2.2), (292, 1.2), (104, 3), (94, 1.2)):
        A.ring(c, q, t)
    for i in range(40):
        a = i * np.pi / 20
        F.dot((c[0] + np.cos(a) * 326, c[1] + np.sin(a) * 326), 9.5)
        A.ring((c[0] + np.cos(a) * 326, c[1] + np.sin(a) * 326), 10.5, 1.6)
    for i in range(8):
        a = i * np.pi / 4
        for s in (-1, 1):                       # every petal has two lobes
            p = xf(np.vstack([bez((112, s * 4), (170, s * 8), (240, s * 4), (284, s * 5), n=20), bez((284, s * 5), (292, s * 46), (232, s * 84), (150, s * 62), (112, s * 38), n=26)]), c, 1., a)
            F.poly(p, 150)
            A.stroke(p, 3.0, 3.0)
            A.stroke(xf(bez((136, s * 20), (190, s * 26), (240, s * 40), n=16), c, 1., a), 2.2, 1.0)
        b = a + np.pi / 8
        petal(A, xf([(150, 0)], c, 1., b)[0], b, 138, 30, 255)
    F.dot(c, 88, 120)
    for q, m in ((0, 1), (52, 6)):
        for i in range(m):
            a = i * 2 * np.pi / m
            F.dot((c[0] + np.cos(a) * q, c[1] + np.sin(a) * q), 13)
            A.ring((c[0] + np.cos(a) * q, c[1] + np.sin(a) * q), 14, 2)
    save('pedestal', A.get(), F.get(), A.get() * 0)


def logo():
    """three heavy brush letters in front of a star ring, a kite on a string that springs from the last stroke"""
    w, h = 1500, 860
    cx = w / 2
    def letters(size, grow):
        T = Image.new('L', (w * SS, h * SS))
        d = ImageDraw.Draw(T)
        f = ImageFont.truetype(sys.argv[2], size * SS)
        W = [d.textlength(c, font=f) for c in '하늘연']
        gap = .985
        x = cx * SS - sum(W) * gap / 2 - 38 * SS
        for c, q in zip('하늘연', W):
            d.text((x, 150 * SS), c, font=f, fill=255, stroke_width=int(grow * SS), stroke_fill=255)
            x += q * gap
        return T
    A = Art(w, h)
    A.im = letters(400, 4.2)
    A.d = ImageDraw.Draw(A.im)
    A.stroke(bez((1140, 612), (1270, 664), (1398, 560), (1334, 420), (1230, 330), (1312, 214), n=90), 5.0, 2.0)
    ko, kr = (1356, 136), .34
    A.poly(xf([(-66, -86), (66, -86), (66, 86), (-66, 86)], ko, 1., kr))
    m = A.get()
    # the ring behind the letters: two lines, hour marks, five stars for the five islands
    B = Art(w, h)
    c0, R = (cx - 30, 356), 330
    B.ring(c0, R, 3.2)
    B.ring(c0, R - 17, 1.5, 200)
    for k in range(72):
        q = k * np.pi / 36
        L = 11 if k % 6 else 0
        if L:
            B.stroke([(c0[0] + np.cos(q) * (R - 17), c0[1] + np.sin(q) * (R - 17)), (c0[0] + np.cos(q) * (R - 17 + L), c0[1] + np.sin(q) * (R - 17 + L))], 1.6, 1.6, 190)
    st = [(c0[0] + np.cos(q) * (R + 1), c0[1] + np.sin(q) * (R + 1)) for q in np.radians([-90, -18, 54, 126, 198])]
    for (x, y) in st:
        for k in range(4):
            q = k * np.pi / 2
            B.poly([(x + np.cos(q) * 25, y + np.sin(q) * 25), (x + np.cos(q + .78) * 6, y + np.sin(q + .78) * 6), (x + np.cos(q - .78) * 6, y + np.sin(q - .78) * 6)])
        B.dot((x, y), 7)
    ring = B.get()
    near = np.clip(gaussian_filter(binary_fill_holes(m > .5).astype(float), 8) * 9, 0, 1)
    ring *= 1 - near
    # clouds at both ends, lines and names below
    B = Art(w, h)
    cloud(B, (214, 214), 58, False)
    cl = B.get() * (1 - near)
    B = Art(w, h)
    y = 742
    for s in (-1, 1):
        B.stroke([(cx + s * 262, y), (cx + s * 640, y)], 3.4, .9)
        B.poly([(cx + s * 244 - 10, y), (cx + s * 244, y - 10), (cx + s * 244 + 10, y), (cx + s * 244, y + 10)])
    f2 = ImageFont.truetype(sys.argv[2], 66 * SS)
    t = '세 섬의 바람'
    B.d.text((cx * SS - B.d.textlength(t, font=f2) / 2, (y - 47) * SS), t, font=f2, fill=255, stroke_width=1, stroke_fill=255)
    f3 = ImageFont.truetype(sys.argv[3], 29 * SS)
    t = 'HANEULYEON'
    L = sum(B.d.textlength(c, font=f3) + 22 * SS for c in t) - 22 * SS
    x = cx * SS - L / 2
    for c in t:
        B.d.text((x, (y + 46) * SS), c, font=f3, fill=235)
        x += B.d.textlength(c, font=f3) + 22 * SS
    b = B.get()
    yy, xx = np.mgrid[0:h, 0:w]
    g = np.clip((yy - 200) / 400, 0, 1)[..., None]
    fill = np.array([1., .996, .97]) * (1 - g) + np.array([1., .80, .42]) * g
    # bevel: light from the upper left; mother-of-pearl flakes shimmer inside
    q = gaussian_filter(m, 3.0)
    gy, gx = np.gradient(q)
    fill = fill * (1 - np.clip((gx * .7 + gy) * 3.0, -.12, .34))[..., None]
    rng = np.random.default_rng(5)
    P = rng.uniform(0, 1, (2600, 2)) * [w, h]
    _, i = cKDTree(P).query(np.stack([xx, yy], -1).reshape(-1, 2))
    hue = rng.uniform(0, 1, 2600)[i].reshape(h, w)
    pearl = np.stack([.5 + .5 * np.cos(6.283 * (hue + o)) for o in (0, .33, .67)], -1)
    fill = np.clip(fill + (pearl - .5) * (.12 * np.clip(1 - np.abs(yy - 330) / 260, 0, 1) * (m > .95))[..., None], 0, 1)
    c, s_ = np.cos(-kr), np.sin(-kr)
    u, v = (xx - ko[0]) * c - (yy - ko[1]) * s_, (xx - ko[0]) * s_ + (yy - ko[1]) * c
    kite = (np.abs(u) < 67) & (np.abs(v) < 87)
    kc = np.ones((h, w, 3)) * [.995, .975, .91]
    kc[v > 50] = [.96, .76, .27]
    kc[(v > 50) & (u < -22)] = [.91, .30, .22]
    kc[(v > 50) & (u > 22)] = [.24, .43, .82]
    kc[(u ** 2 + (v + 87) ** 2) < 43 ** 2] = [.22, .68, .55]
    rr = np.hypot(u, v + 4)
    kc[rr < 38] = [.91, .30, .22]
    for e in (np.abs(u), np.abs(v), np.abs(u * 86 - v * 66) / 108, np.abs(u * 86 + v * 66) / 108):
        kc[e < 1.7] = [.48, .33, .24]
    fill = np.where(kite[..., None], kc, fill)
    m = np.where(kite & (rr < 20), 0, m)
    gold = np.array([1., .86, .56])
    line = np.maximum(ring * .95, cl)
    a = np.maximum(np.maximum(m, b), line)
    col = np.where((np.maximum(b, line) > m)[..., None], np.where((b >= line)[..., None], [1., .93, .74], gold), fill)
    # a firm deep blue edge round the letters, a soft one behind everything: it has to read on any sky
    firm = np.clip((gaussian_filter(np.maximum(m, 0), 4.6) - .10) * 5.5, 0, 1) * .97
    thin = np.clip(gaussian_filter(np.maximum(b, line), 2.4) * 2.6, 0, 1) * .80
    disc = np.clip((R + 6 - np.hypot(xx - c0[0], yy - c0[1])) / 60, 0, 1) * .20
    soft = np.clip(gaussian_filter(m, 30) * 1.5 + gaussian_filter(b, 16) * 1.6, 0, 1) * .60
    s2 = np.maximum.reduce([firm, thin, soft, disc]) * np.clip(np.minimum.reduce([yy, h - 1 - yy, xx, w - 1 - xx]) / 26, 0, 1)
    o = a + s2 * (1 - a)
    rgb = (col * a[..., None] + np.array([.055, .10, .26]) * (s2 * (1 - a))[..., None]) / np.maximum(o, 1e-6)[..., None]
    Image.fromarray((np.clip(np.dstack([rgb, o]), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{OUT}/logo.png', optimize=True)


if __name__ == '__main__':
    for k in (sys.argv[4].split(',') if len(sys.argv) > 4 else ['board', 'ribbon', 'starmap', 'pedestal', 'logo']):
        globals()[k]()
