"""The picture of lake ice: python ice_tex.py <out.png>.  R = open cracks, G = the walls of ice that go down from them, B = old cracks and bubbles below, A = frost and scratches of the wind. Tiles."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates

N, Q = 1024, 2
S = N * Q
r = np.random.default_rng(21)
OFF = [(i * S, j * S) for i in (-1, 0, 1) for j in (-1, 0, 1)]


def soft(n, seed, oct_=4):
    """clouds that tile"""
    k = np.random.default_rng(seed)
    o = np.zeros((N, N))
    for i in range(oct_):
        g = k.random((n << i, n << i))
        q = np.linspace(0, n << i, N, endpoint=False)
        o += map_coordinates(g, np.meshgrid(q, q, indexing='ij'), order=3, mode='grid-wrap') / 2 ** i
    o -= o.min()
    return o / o.max()


def crack(p, a, length, bend=.13, step=(22, 80)):
    """a line that runs straight, then thinks again"""
    P, L = [p], 0.
    while L < length:
        d = r.uniform(*step) * Q
        a += r.normal() * bend
        P.append(P[-1] + d * np.array([np.cos(a), np.sin(a)]))
        L += d
    P = np.array(P)
    return P


def rough(P, k=1.6):
    """small teeth on the way"""
    o = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        n = max(int(np.hypot(*(b - a)) / (11 * Q)), 1)
        d = (b - a) / max(np.hypot(*(b - a)), 1e-6)
        for t in np.linspace(0, 1, n + 1)[1:]:
            o.append(a + (b - a) * t + np.array([-d[1], d[0]]) * r.normal() * k * Q * .5)
    return np.array(o)


def draw(im, P, w, v):
    d = ImageDraw.Draw(im)
    for o in OFF:
        q = [tuple(x) for x in (P + o)]
        if max(x for x, _ in q) < 0 or min(x for x, _ in q) > S or max(y for _, y in q) < 0 or min(y for _, y in q) > S:
            continue
        m = len(q)
        for i in range(m - 1):                             # thinner towards the end
            t = 1 - .75 * i / m
            d.line([q[i], q[i + 1]], fill=int(v * (.55 + .45 * t)), width=max(int(round(w * t)), 1))


def down(im, s=0.):
    a = np.asarray(im, float) / 255
    a = a.reshape(N, Q, N, Q).mean((1, 3))
    return gaussian_filter(a, s, mode='wrap') if s else a


def family(n, length, w, kids, bend=.10):
    o = []
    for i in range(n):
        a = r.choice([.35, 1.25, 2.3, 2.9]) + r.normal() * .22
        P = crack(r.random(2) * S, a, length * r.uniform(.6, 1.2) * Q, bend)
        o.append((P, w * r.uniform(.7, 1.2)))
        for k in range(r.poisson(kids)):
            j = r.integers(1, len(P) - 1)
            b = np.arctan2(*(P[j + 1] - P[j])[::-1]) + r.choice([-1, 1]) * r.uniform(.45, 1.05)
            c = crack(P[j], b, length * r.uniform(.12, .40) * Q, bend * 1.3, (14, 46))
            o.append((c, w * .55))
            if r.random() < .5 and len(c) > 3:
                o.append((crack(c[2], b + r.choice([-1, 1]) * .7, length * .1 * Q, bend, (10, 30)), w * .4))
    return o


big = family(9, 900, 3.4 * Q, 3.2)
R = Image.new('L', (S, S))
G = np.zeros((N, N))
for P, w in big:
    draw(R, rough(P), w, 255)
fine = Image.new('L', (S, S))
for P, w in family(26, 260, 1.5 * Q, 1.6, .2):
    draw(fine, rough(P, 1.), w, 200)
# the wall below a crack leans to one side and fades into the dark
for P, w in big[::1]:
    if w < 2.0 * Q:
        continue
    d = P[-1] - P[0]
    n = np.array([-d[1], d[0]]) / max(np.hypot(*d), 1) * r.choice([-1, 1])
    deep = r.uniform(26, 74) * Q
    im = Image.new('L', (S, S))
    K = 26
    Z = rough(P)
    jag = np.interp(np.arange(len(Z)), np.linspace(0, len(Z), 14), r.uniform(.25, 1., 14))[:, None]
    for i in range(K, 0, -1):
        t = i / K
        draw2 = ImageDraw.Draw(im)
        q = Z + n * deep * t * jag
        for o in OFF:
            u = [tuple(x) for x in q + o]
            if max(x for x, _ in u) < 0 or min(x for x, _ in u) > S or max(y for _, y in u) < 0 or min(y for _, y in u) > S:
                continue
            for j in range(len(u) - 1):                    # it thins out at both ends
                e = np.sin(np.pi * np.clip((j + .5) / (len(u) - 1), 0, 1)) ** .7 * (.72 + .28 * np.sin(j * 1.9 + len(u)))
                draw2.line([u[j], u[j + 1]], fill=int(235 * e * (1 - t) ** 1.5), width=int(deep / K * 2.2) + 1)
    G = np.maximum(G, down(im, 1.1))
st = soft(7, 5, 5)
G *= .45 + .9 * np.clip((st - .3) * 2, 0, 1)
# below: a net of old cracks, and breath that froze on its way up
B = Image.new('L', (S, S))
for P, w in family(16, 420, 2.2 * Q, 2.6, .16):
    draw(B, rough(P), w, 170)
b = down(B, 1.0)
bub = Image.new('L', (S, S))
d = ImageDraw.Draw(bub)
for i in range(26):
    c = r.random(2) * S
    for k in range(r.integers(5, 16)):
        q = c + r.normal(size=2) * 34 * Q
        e = r.uniform(2.2, 9.5) * Q
        for o in OFF:
            x, y = q + o
            d.ellipse([x - e, y - e * .92, x + e, y + e * .92], fill=int(r.uniform(90, 215)))
            d.ellipse([x - e * .62, y - e * .60, x + e * .62, y + e * .60], fill=int(r.uniform(40, 120)))
b = np.maximum(b, down(bub, .6))
# frost: feathers in patches, and straight scratches
f = soft(5, 9, 6)
h = soft(40, 11, 3)
A = np.clip((f - .52) * 3.4, 0, 1) * (.45 + .8 * np.clip((h - .35) * 2.2, 0, 1)) * .8
sc = Image.new('L', (S, S))
for i in range(150):
    a = .35 + r.normal() * .30
    p = r.random(2) * S
    L = r.uniform(20, 150) * Q
    draw(sc, np.array([p, p + L * np.array([np.cos(a), np.sin(a)])]), 1.2 * Q, int(r.uniform(60, 170)))
A = np.maximum(A, down(sc) * .8)
R = np.maximum(down(R), down(fine) * .75)
out = np.stack([R, G, b, A], -1)
Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(sys.argv[1])
print('ice', [round(float(x), 3) for x in out.mean((0, 1))])
