"""Leaf cluster cards with a cut-out alpha.  python cards.py <out.png>   layers stacked vertically, nearly neutral colour (vertex colour decides the hue)"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter

NAMES = ['leaf', 'fan', 'star', 'needle', 'blossom', 'bamboo', 'willow', 'birch', 'canola', 'camellia', 'palm', 'glow', 'fir', 'frost', 'berry', 'plume']
T, SS = 512, 2
N = T * SS


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Paint:
    def __init__(self, seed):
        self.c = np.full((N, N, 3), .5)
        self.a = np.zeros((N, N))
        self.r = np.random.default_rng(seed)

    def put(self, x, y, s, ang, fn, bright, hue=0., tint=(1, 1, 1)):
        """fn(X, Y) -> mask, tone  in the leaf's own frame, X along the leaf (0 root .. 1 tip)"""
        R = int(s * N * 1.15) + 2
        cx, cy = x * N, y * N
        x0, x1, y0, y1 = max(int(cx - R), 0), min(int(cx + R), N), max(int(cy - R), 0), min(int(cy + R), N)
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1] + .5
        dx, dy = (xx - cx) / (s * N), (yy - cy) / (s * N)
        X, Y = dx * np.cos(ang) + dy * np.sin(ang), -dx * np.sin(ang) + dy * np.cos(ang)
        m, tone = fn(X, Y)
        g = np.s_[y0:y1, x0:x1]
        sh = np.roll(np.roll(m, 7, 0), 4, 1)
        self.c[g] *= (1 - .16 * sh * self.a[g])[..., None]                     # soft shadow on the leaves below
        b = np.clip(bright + tone, .12, 1.12)
        col = np.stack([b * (1 + hue), b, b * (1 - hue * 1.2)], -1) * np.asarray(tint)
        self.c[g] = self.c[g] * (1 - m[..., None]) + col * m[..., None]
        self.a[g] = np.maximum(self.a[g], m)

    def done(self):
        a = self.a
        _, (iy, ix) = distance_transform_edt(a < .5, return_indices=True)
        c = self.c[iy, ix]
        c = np.where((a > .5)[..., None], self.c, c)
        q = lambda z: z.reshape(T, SS, T, SS, -1).mean((1, 3))
        c, a = q(c), q(a[..., None])
        a[:3], a[-3:], a[:, :3], a[:, -3:] = 0, 0, 0, 0
        w = (a > .5)[..., 0]
        return np.concatenate([np.clip(c * .74 / c[w].mean(), 0, 1), a], -1)


def leaf(X, Y):
    q = np.clip(X, 0, 1)
    w = .24 * np.sin(np.pi * q ** .75) ** .85
    m = ss(.02, -.02, np.abs(Y) - w) * (X > 0) * (X < 1)
    rib = ss(.026, .0, np.abs(Y)) * .10 + ss(.8, 1., np.cos(q * 46 + np.abs(Y) * 60)) * .05
    return m, q * .14 + np.where(Y < 0, .08, -.05) - rib


def fan(X, Y):
    q, th = np.hypot(X, Y), np.arctan2(Y, X)
    e = .92 + .04 * np.cos(th * 9) - .34 * ss(.14, .0, np.abs(th))
    m = np.maximum(ss(.02, -.02, q - e) * ss(.03, -.03, np.abs(th) - .95 * ss(.10, .42, q)) * (X > .08), ss(.022, .0, np.abs(Y)) * (X > -.05) * (X < .3))
    return m, q * .24 - .10 - ss(.35, .0, np.abs(np.sin(th * 13))) * .07 * (q > .25)


def star(X, Y):
    q, th = np.hypot(X - .45, Y) * 1.85, np.arctan2(Y, X - .45)
    p = np.abs((th / (2 * np.pi / 7) + .5) % 1 - .5) * 2
    m = np.maximum(ss(.03, -.03, q - (1.05 - .70 * p ** .7) * (.72 + .28 * np.cos(th * .5) ** 2)), ss(.02, .0, np.abs(Y)) * (X > -.1) * (X < .45))
    return m, q * .16 + np.where(Y < 0, .05, -.05) - ss(.14, .0, p) * (q > .05) * .09


def tuft(X, Y):
    q, th = np.hypot(X, Y), np.arctan2(Y, X)
    p = np.abs((th * 6.2) % 1 - .5) * 2
    e = .90 + .10 * np.cos(np.floor(th * 6.2) * 5.1)
    m = ss(.35, .72, p + (1 - q) * .55) * ss(.02, -.05, q - e) * (np.abs(th) < 1.25)
    return m, q * .30 - .16 + .08 * np.cos(np.floor(th * 6.2) * 3.7)


def flower(X, Y):
    q, th = np.hypot(X, Y), np.arctan2(Y, X)
    p = np.abs((th / (2 * np.pi / 5) + .5) % 1 - .5) * 2
    m = ss(.03, -.03, q - .62 * (1 - .42 * p ** 2.2) * (1 - .10 * ss(.10, .0, p)))
    return m, .12 - .34 * ss(.20, .10, q) - .10 * ss(.16, .0, np.abs(p - 1)) + .12 * ss(.05, .0, np.abs(q - .24)) * ss(.5, .9, np.cos(th * 11))


def lance(X, Y):
    q = np.clip(X, 0, 1)
    w = .085 * np.sin(np.pi * q ** .55) ** .8
    return ss(.012, -.012, np.abs(Y) - w) * (X > 0) * (X < 1), q * .12 + np.where(Y < 0, .07, -.05)


def small(X, Y):
    """plain pointed leaf, lit half and dark half"""
    q = np.clip(X, 0, 1)
    w = .30 * np.sin(np.pi * q ** .72) ** .9
    m = ss(.03, -.03, np.abs(Y) - w) * (X > 0) * (X < 1)
    return m, q * .10 + np.where(Y < 0, .035, -.035) - ss(.05, .0, np.abs(Y)) * .04


#            leaves, length, shape, spread of the middle, brightness from .. to
SPEC = dict(leaf=(470, .088, small, .40, .60, .90), fan=(300, .098, fan, .40, .62, .92), star=(280, .112, star, .39, .60, .90), needle=(150, .140, tuft, .38, .52, .92), blossom=(560, .046, flower, .42, .66, .96), bamboo=(96, .27, lance, .385, .50, .88), willow=(0, 0, None, 0, 0, 0),
            birch=(520, .066, small, .41, .62, .94), canola=(620, .036, flower, .40, .66, 1.0), camellia=(300, .110, small, .39, .50, .80), palm=(0, 0, None, 0, 0, 0), glow=(420, .058, flower, .42, .62, 1.0))


def frond(P, x0, y0, ang, L, bend, n, wid, r, b0):
    """one feathered leaf: a bent rib with narrow leaflets on both sides"""
    p = np.array([x0, y0], float)
    a = ang
    for i in range(n):
        t = i / n
        P.put(p[0], p[1], L / n * 1.6, a, lambda X, Y: (ss(.24, .10, np.abs(Y)) * (np.abs(X) < .9), Y * 0), .46)
        for s in (-1, 1):
            w = wid * np.sin(np.pi * min(.10 + t * .92, 1.)) ** .7
            P.put(p[0], p[1], w * (.9 + .2 * r.random()), a + s * (1.05 - .45 * t), lance2, b0 + .22 * t + (.05 if s < 0 else -.03) + r.random() * .05, (r.random() - .5) * .08)
        p = p + np.array([np.cos(a), np.sin(a)]) * L / n
        a += bend / n


def needle1(X, Y):
    """one short needle with a light back"""
    q = np.clip(X, 0, 1)
    w = .115 * np.sin(np.pi * (.12 + .80 * q)) ** .6
    return ss(.03, -.03, np.abs(Y) - w) * (X > 0) * (X < 1), q * .16 + ss(.05, .0, np.abs(Y)) * .10 - .04


def stick(X, Y):
    return ss(.055, .025, np.abs(Y)) * (X > -.01) * (X < 1.01), Y * 0


def spray(P, x0, y0, ang, L, r, b0, wid, step=.0105, size=.052, fat=.030):
    """a conifer twig seen from above: a stem with a dense comb of needles on both sides"""
    c, s_ = np.cos(ang), np.sin(ang)
    P.put(x0, y0, L, ang, lambda X, Y: (ss(fat, fat * .4, np.abs(Y)) * (X > 0) * (X < 1), Y * 0), .42, .10)
    n = int(L / step)
    for i in range(n):
        t = i / n
        w = size * (1.0 - .55 * t ** 3) * wid
        x, y = x0 + c * L * t, y0 + s_ * L * t
        for s in (-1, 1):
            P.put(x, y, w * (.85 + .3 * r.random()), ang + s * (1.02 - .42 * t) + r.normal() * .10, needle1, b0 + .16 * t + (.05 if s < 0 else -.04) + r.random() * .09, (r.random() - .5) * .10)
    P.put(x0 + c * L, y0 + s_ * L, size * wid * .8, ang, needle1, b0 + .20)


def rime(P, x0, y0, ang, L, r, lvl, b):
    """a frozen twig: dark wood inside, thick white frost that grew against the wind"""
    n = max(int(L / .020), 3)
    a, x, y = ang, x0, y0
    pts = []
    for i in range(n):
        pts.append((x, y, a))
        x, y = x + np.cos(a) * L / n, y + np.sin(a) * L / n
        a += r.normal() * .09
    for i, (x, y, a) in enumerate(pts):                                  # the feathery frost first, then the twig
        t = i / n
        for s in (-1, 1):
            P.put(x, y, (.040 + .012 * lvl) * (1.05 - .45 * t) * (.8 + .4 * r.random()), a + s * (.85 + .25 * r.random()), lambda X, Y: (ss(.20, .10, np.abs(Y) + .10 * X) * (X > -.05) * (X < 1), X * .10), b + .05 * (s < 0) + r.random() * .06, -.035)
    if lvl > 0:
        for i in range(2, n - 1, 2 if lvl == 2 else 3):
            x, y, a = pts[i]
            s = 1 if (i // 2) % 2 else -1
            rime(P, x, y, a + s * (.62 + .25 * r.random()), L * (.50 - .22 * i / n) * (.8 + .4 * r.random()), r, lvl - 1, b + .03)
    for x, y, a in pts[:-1]:
        P.put(x, y, L / n * 1.4, a, lambda X, Y: (ss(.13, .05, np.abs(Y)) * (X > -.1) * (X < 1), Y * 0), .64 if lvl == 2 else .72, -.03)


GA_ = np.pi * (3 - 5 ** .5)


def berry(X, Y):
    q = np.hypot(X, Y)
    return ss(.03, -.03, q - .5), .08 - .30 * ss(.22, .5, q) - .22 * ss(-.15, .5, Y) + .50 * ss(.20, .07, np.hypot(X + .16, Y + .20))


def cluster(name, seed):
    P = Paint(seed)
    r = P.r
    n, s, fn, mid, b0, b1 = SPEC.get(name, (0, 0, None, 0, 0, 0))
    if name == 'willow':
        for k in range(8):
            x = .09 + .82 * (k + .5) / 8 + (r.random() - .5) * .05
            L = .70 + .26 * r.random()
            pts = [(x + .035 * np.sin(t * 5 + k), t * L + .01) for t in np.linspace(0, 1, 58)]
            for i, (a, b) in enumerate(pts):
                P.put(a, b, .040, np.pi / 2, lambda X, Y: (ss(.10, .02, np.abs(Y)) * (np.abs(X) < .7), Y * 0), .50)
                P.put(a, b, .086 * (1 - .35 * i / 58), np.pi / 2 + (1 if i % 2 else -1) * (.38 + .3 * r.random()), lance2, .60 + .22 * r.random(), (r.random() - .5) * .10)
        return P.done()
    if name == 'palm':                                                   # one big frond, root at the left edge
        frond(P, .03, .62, -.42, 1.02, .95, 34, .30, r, .52)
        return P.done()
    if name == 'fir':                                                    # a flat bough, root at the left edge: two combs of twigs along one stem
        b = lambda t: .5 + .030 * np.sin(t * 3.0)
        tw = []
        for i in range(15):
            t = .05 + .84 * i / 14
            for s_ in (-1, 1):
                L = (.40 * np.sin(np.pi * min(.20 + t * .78, 1.)) ** .75) * (.90 + .16 * r.random())
                tw.append((.02 + .86 * t, b(t), s_ * (.98 - .42 * t) + r.normal() * .04, L, t))
        for k, (x, y, a, L, t) in enumerate(tw):
            spray(P, x, y, a, L, r, .50 + .16 * t + r.random() * .05, 1.)
        for i in range(24):
            t = i / 24
            P.put(.015 + .88 * t, b(t), .05, np.arctan(.09 * np.cos(t * 3.0)), stick, .40, .12)
        spray(P, .55, b(.62), .01, .42, r, .66, 1.05)
        return P.done()
    if name == 'frost':
        for k in range(17):                                               # twigs from several places, long and short: no doily
            a = k * GA_ + r.normal() * .3
            q = .17 * r.random() ** .5
            x, y = .5 + np.cos(a * 1.7) * q, .5 + np.sin(a * 1.7) * q
            rime(P, x, y, a, (.27 + .17 * r.random()) * (1.06 - .5 * max(np.cos(a) * (x - .5) + np.sin(a) * (y - .5), 0) / .17), r, 2, .78 + .08 * r.random())
        return P.done()
    if name == 'plume':                                                  # the silky head of silver grass: root at the left edge, strands that lean over to one side
        hair = lambda X, Y: (ss(.085, .02, np.abs(Y + .10 * X * X)) * (X > 0) * (X < 1), X * .10)
        P.put(.0, .5, .30, 0, lambda X, Y: (ss(.030, .012, np.abs(Y)) * (X > 0) * (X < 1), Y * 0), .62, .05)
        for k in range(30):
            t = k / 29
            x, y, a = .05 + .34 * t, .5 + .012 * r.normal(), (1 if k % 2 else -1) * (.62 - .48 * t) * (.65 + .5 * r.random())
            L = (.50 + .16 * r.random()) * (1 - .22 * t)
            n = int(L / .013)
            b = .78 + .16 * r.random()
            for i in range(n):
                q = i / n
                for s in (-1, 1):
                    P.put(x, y, .046 * (1.1 - .55 * q) * (.8 + .4 * r.random()), a + s * (.34 + .22 * r.random()), hair, b + .10 * q - .07 * (s > 0), .02)
                x, y = x + np.cos(a) * L / n, y + np.sin(a) * L / n
                a += (.10 - a * .9) * L / n * 3.4 + r.normal() * .03
        return P.done()
    if name == 'birch':                                                  # small leaves in loose sprays, light and dark mixed: no rosettes
        from scipy.ndimage import gaussian_filter as gf
        lum = gf(r.normal(size=(64, 64)), 5, mode='wrap')
        lum = lum / np.abs(lum).max()
        for k in range(9):
            a = r.random() * 6.28
            P.put(.5 + .06 * r.normal(), .5 + .06 * r.normal(), .38, a, lambda X, Y: (ss(.018, .006, np.abs(Y + .07 * np.sin(X * 5 + k))) * (X > 0) * (X < 1), Y * 0), .46, .10)
        bun = [(.5 + np.cos(k * GA_ + .4) * .275 * ((k + .5) / 15) ** .5, .5 + np.sin(k * GA_ + .4) * .275 * ((k + .5) / 15) ** .5, .07 + .075 * r.random(), r.random() * 6.28) for k in range(15)]
        for i in range(430):
            bx_, by_, br, a0 = bun[r.integers(0, 15)]
            a, q = r.random() * 6.28, br * r.random() ** .6 * 1.25
            x, y = bx_ + np.cos(a) * q, by_ + np.sin(a) * q
            b = .79 + .24 * lum[int(np.clip(y, 0, .99) * 64), int(np.clip(x, 0, .99) * 64)] + (r.random() - .5) * .20
            P.put(x, y, .060 * (.75 + .5 * r.random()), a0 + r.normal() * .9, small, b, (r.random() - .5) * .10)
        return P.done()
    if name == 'berry':                                                  # bunches like those of the rowan, on thin bare twigs
        C_ = [(.5 + np.cos(k * GA_) * .36 * ((k + .4) / 13) ** .5, .5 + np.sin(k * GA_) * .36 * ((k + .4) / 13) ** .5) for k in range(13)]
        for k, (x, y) in enumerate(C_):
            L, a = np.hypot(x - .5, y - .5), np.arctan2(y - .5, x - .5)
            P.put(.5, .5, max(L, .02), a, lambda X, Y: (ss(.040, .018, np.abs(Y + .10 * np.sin(X * 4))) * (X > 0) * (X < 1), Y * 0), .30, .05)
        for k in range(9):
            a = k * 2 * np.pi / 9 + r.normal() * .2
            P.put(.5, .5, .44, a, lambda X, Y: (ss(.026, .010, np.abs(Y + .08 * np.sin(X * 5 + k))) * (X > 0) * (X < 1), Y * 0), .32, .05)
        for x, y in reversed(C_):
            for j in range(11):
                a, d = j * GA_ + x * 9, .070 * ((10 - j + .3) / 11) ** .5
                P.put(x + np.cos(a) * d, y + np.sin(a) * d * .9, .050 + .010 * r.random(), 0, berry, .66 + .10 * r.random() + .10 * (j / 11), (r.random() - .5) * .10)
        return P.done()
    if name not in ('needle', 'canola'):                                 # thin twigs hold the cluster together
        for k in range(7):
            a = r.random() * 6.28
            P.put(.5, .5, .36, a, lambda X, Y: (ss(.020, .008, np.abs(Y + .05 * np.sin(X * 5))) * (X > 0) * (X < 1), Y * 0), .40, .12)
    # a handful of soft bunches: the rim of the card breaks up into tufts instead of one round disc
    m = 7
    bun = [(.5 + np.cos(k * 2 * np.pi / m + r.random() * .6) * (.20 + .06 * r.random()), .5 + np.sin(k * 2 * np.pi / m + r.random() * .6) * (.20 + .06 * r.random()), .215 * (.85 + .35 * r.random())) for k in range(m)] + [(.5, .5, .25)]
    for i in range(n):
        k = (i + .5) / n
        if name == 'bamboo':
            rad = .385 * r.random() ** .62 * (1.06 - .30 * k)
            a = r.random() * 2 * np.pi
            x, y = .5 + np.cos(a) * rad, .5 + np.sin(a) * rad * .96
            out = np.arctan2(np.sin(a) * .5 + .75, np.cos(a)) + r.normal() * .28
        else:
            bx_, by_, br = bun[r.integers(0, m + 1)] if k < .82 else bun[-1]
            rad = br * r.random() ** .55 * (1.10 - .25 * k)
            a = r.random() * 2 * np.pi
            x, y = bx_ + np.cos(a) * rad, by_ + np.sin(a) * rad
            out = np.arctan2(y - .5, x - .5) + r.normal() * .60 if np.hypot(x - .5, y - .5) > .13 else r.random() * 6.28
            if name == 'fan':                                             # these hang and turn every way: no rosettes
                out = np.pi / 2 + r.normal() * 1.5
            if name == 'needle':
                out = np.arctan2((y - .5) * 1.0 - .18, x - .5) + r.normal() * .30
        sz = s * (.78 + .42 * r.random())
        lim = .487 - max(abs(x + np.cos(out) * sz * .95 - .5), abs(y + np.sin(out) * sz * .95 - .5))
        if lim < 0:
            sz *= .72
            x, y = .5 + (x - .5) * .84, .5 + (y - .5) * .84
        b = b0 + (b1 - b0) * k ** .85 + (r.random() - .5) * .07
        if name in ('blossom', 'glow') and i % 9 == 4:
            P.put(x, y, sz * .5, 0, lambda X, Y: (ss(.03, -.03, np.hypot(X, Y) - .5), -.2 * np.hypot(X, Y)), b * .86)
            continue
        P.put(x, y, sz, out, fn, b, (r.random() - .5) * .08)
    return P.done()


def lance2(X, Y):
    q = np.clip(X, 0, 1)
    w = .12 * np.sin(np.pi * q ** .55) ** .8
    return ss(.015, -.015, np.abs(Y) - w) * (X > 0) * (X < 1), q * .12 + np.where(Y < 0, .07, -.05)


if __name__ == '__main__':                      # cards.py <out.png> [names]: with names only those pictures are painted again, the others stay
    from multiprocessing import Pool
    todo = sys.argv[2:] or NAMES
    with Pool(4) as p:
        new = dict(zip(todo, p.starmap(cluster, [(n, 11 + NAMES.index(n)) for n in todo])))
    old = np.asarray(Image.open(sys.argv[1]).convert('RGBA')) / 255. if len(sys.argv) > 2 else None
    L = [new[n] if n in new else old[i * T:(i + 1) * T] for i, n in enumerate(NAMES)]          # new names belong at the end of NAMES
    A = (np.vstack(L) * 255 + .5).astype(np.uint8)
    Image.fromarray(A, 'RGBA').save(sys.argv[1])
    bg = np.array([.52, .66, .80])
    tone = dict(fir=(.36, .62, .52), frost=(1.2, 1.24, 1.3), berry=(1.2, .30, .26), plume=(1.28, 1.20, 1.02))
    sheet = np.hstack([l[..., :3] * tone.get(n, [.62, .92, .42]) * l[..., 3:] + bg * (1 - l[..., 3:]) for n, l in zip(NAMES, L)])
    Image.fromarray((np.clip(sheet, 0, 1) * 255).astype(np.uint8)).resize((280 * len(L), 280), Image.LANCZOS).save(sys.argv[1].replace('.png', '_sheet.png'))
    print([round(float(l[..., 3].mean()), 2) for l in L])
