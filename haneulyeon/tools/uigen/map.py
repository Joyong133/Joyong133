"""Painted island map in the manner of old Korean landscape maps.  python map.py <work dir> <inst.json> <out.png>"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, zoom, map_coordinates, binary_dilation
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'worldgen'))
from plan import *
import layout as L
from kit import TILE, THATCH

WORK, INST, OUT = sys.argv[1:4]
R = 2048
P = lambda x, z: ((x + 320) / 640 * R, (z + 320) / 640 * R)
rg = np.random.default_rng(3)


def fbm(n, o, seed):
    r = np.random.default_rng(seed)
    out = np.zeros((n, n))
    for k in range(o):
        m = 6 * 2 ** k
        g = r.random((m + 3, m + 3))
        y, x = np.mgrid[:n, :n] / n * m
        out += map_coordinates(g, [y + 1, x + 1], order=3, mode='wrap') / 2 ** k
    return (out - out.mean()) / out.std()


hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255.
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, k: a + (b - a) * k[..., None]

z = np.load(WORK + '/terrain.npz')
up = lambda a: zoom(a, R / a.shape[0], order=1)
h, rim, lake, stream = up(z['h']), up(z['rim']), up(z['lake']), up(z['stream'])
rd = up(z['rd'])
c = np.stack([up(gaussian_filter(z['col'][..., k], 3)) for k in range(3)], -1)
grain, wash = fbm(R, 7, 1), fbm(R, 3, 2)
paper = hx('#efe2c4') * (1 + .025 * grain + .03 * wash)[..., None]
inside = rim > 0
# sea of clouds: rolling line pattern
sea = hx('#d5dfe3') * (1 + .02 * grain)[..., None]
d = -rim
wob = d + 7 * wash
ln = np.abs(((wob / 17) % 1) - .5) * 17 * 3.2
k = np.clip(1.5 - ln / 1.6, 0, 1) * ss(150, 6, d) * .55
sea = mix(sea, np.broadcast_to(hx('#7f98a8'), sea.shape), k)
sea = mix(sea, paper, ss(40, 170, d) * .85)
# land wash
g = c.mean(-1, keepdims=True)
land = np.clip((c * .80 + g * .20) * .74 + paper * .32, 0, 1)
hs = gaussian_filter(h, 2.2)
gy, gx = np.gradient(hs, 640 / R)
n = np.stack([-gx, np.ones_like(gx), -gy], -1)
n /= np.linalg.norm(n, axis=-1, keepdims=True)
sh = (n * SUN).sum(-1)
land = land * (.74 + .42 * np.clip(sh / SUN[1], .1, 1.35))[..., None]
rock = ss(60, 112, h) + ss(1.1, 2.2, np.hypot(gx, gy)) * .6
land = mix(land, np.broadcast_to(hx('#d8d2c2'), land.shape) * (.62 + .46 * np.clip(sh / SUN[1], 0, 1.3))[..., None], np.clip(rock, 0, 1) * .75)
# contour strokes on slopes
st_ = np.hypot(gx, gy)
f = hs / 7.0
e = np.abs((f % 1) - .5) / np.maximum(np.hypot(*np.gradient(f)), 1e-4)
land = land * (1 - np.clip(1.6 - np.abs(e - 0), 0, 1) * .0)[..., None]
iso = np.abs(((f + .5) % 1) - .5) / np.maximum(np.hypot(*np.gradient(f)), 1e-4)
land = land * (1 - np.clip(1.5 - iso, 0, 1) * ss(.10, .35, st_) * .42)[..., None]
# water
w = (lake < 1.0) | (stream < 1.5)
wf = gaussian_filter(w.astype(float), 1.0)
wat = hx('#7db4d8') * (1 + .05 * wash + .02 * grain)[..., None]
rip = np.abs(((np.where(lake < 1.2, lake * 9, 0) + .15 * wash) % 1) - .5)
wat = mix(wat, np.broadcast_to(hx('#cfe6f2'), wat.shape), np.clip(1 - rip / .06, 0, 1) * (lake < 1) * .5)
land = mix(land, wat, wf)
edge = np.clip(1 - np.abs(wf - .5) / .28, 0, 1)
land = land * (1 - .55 * edge)[..., None]
im = mix(sea, land, gaussian_filter(inside.astype(float), 1.2))
# coast line in ink
im = im * (1 - np.clip(1 - np.abs(rim) / 1.7, 0, 1) * .75)[..., None]
im = im * (1 - ss(9, 0, d) * (d > 0) * .28)[..., None]
I = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
D = ImageDraw.Draw(I, 'RGBA')
# roads: thin cinnabar line with ticks
for nm, pts in ROADS.items():
    q = spline(pts, 30)
    qq = [P(*a) for a in q]
    D.line(qq, fill=(120, 70, 44, 120), width=9, joint='curve')
    D.line(qq, fill=(240, 222, 178, 255), width=5, joint='curve')
# trees
INK = (44, 40, 52)
T_ = dict(ginkgo='#eebc3c', maple='#d9522f', maple2='#e58238', zelk='#6aa24a', pine='#3f7a56', plum='#ef9cb6', poplar='#d5d98a', willow='#a3c46a', persimmon='#dc8c3c', bamboo='#5fa862')
I2 = Image.new('RGBA', (R, R), (0, 0, 0, 0))
D2 = ImageDraw.Draw(I2)
J = json.load(open(INST))
at = [(J['names'][int(a[0])], a[1], a[3], a[4]) for a in J['at']]
at = [a for a in at if a[0].rsplit('_', 1)[0] in T_]
at.sort(key=lambda a: a[2])
last = []
for nm, x, y, s in at:
    kd = nm.rsplit('_', 1)[0]
    if kd in ('bamboo', 'maple', 'maple2', 'zelk', 'pine') and rg.random() < .42:
        continue
    px, py = P(x, y)
    col = tuple(int(v * 255) for v in hx(T_[kd]) * (.90 + .2 * rg.random()))
    r = (7.5 if kd != 'bamboo' else 6) * (.8 + .3 * s)
    D2.line([(px, py), (px, py + r * .9)], fill=INK + (170,), width=2)
    if kd == 'pine':
        for q in (0, 1):
            D2.polygon([(px - r * (1 - .3 * q), py - q * r * .7), (px + r * (1 - .3 * q), py - q * r * .7), (px, py - r * (1.3 + .7 * q))], fill=col + (255,), outline=INK + (150,))
    elif kd == 'bamboo':
        D2.ellipse([px - r * .6, py - r * 1.7, px + r * .6, py + r * .4], fill=col + (255,), outline=INK + (130,))
    else:
        D2.ellipse([px - r, py - r * 1.5, px + r, py + r * .3], fill=col + (255,), outline=INK + (150,))
        D2.ellipse([px - r * .7, py - r * 1.35, px + r * .1, py - r * .7], fill=tuple(min(255, int(v * 1.12) + 10) for v in col) + (190,))
# roofs
W = L.World(WORK + '/terrain.npz')
static, dyn, inst, mk = L.build(W)
n_ = 0
for K, M_ in static:
    s = K.soup()
    a = (s['l'].astype(int) == TILE) | (s['l'].astype(int) == THATCH)
    if a.sum() < 300:
        continue
    v = s['v'][a] @ M_[:3, :3].T + M_[:3, 3]
    ex = v.max(0) - v.min(0)
    if ex[0] * ex[2] < 9 or ex[1] < .5 or max(ex[0], ex[2]) > 30:
        continue
    px, py = P(*(v.max(0) + v.min(0))[[0, 2]] / 2)
    th = (s['l'].astype(int) == THATCH).sum() > (s['l'].astype(int) == TILE).sum()
    q = np.clip(ex[[0, 2]].mean(), 3, 12) / 640 * R * .62
    col, hi = ((206, 170, 104), (232, 204, 140)) if th else ((74, 84, 104), (120, 134, 158))
    D2.polygon([(px - q * 1.15, py + 1), (px + q * 1.15, py + 1), (px + q * .8, py + q * .55), (px - q * .8, py + q * .55)], fill=(244, 232, 206, 255), outline=INK + (200,))
    D2.polygon([(px - q * 1.35, py + 3), (px - q * .72, py - q * .62), (px + q * .72, py - q * .62), (px + q * 1.35, py + 3)], fill=col + (255,), outline=INK + (230,))
    D2.line([(px - q * .72, py - q * .62), (px + q * .72, py - q * .62)], fill=hi + (255,), width=4)
    n_ += 1
# the summit gets painted ridges
for (x, zz), s in (((-122, -172), 1.5), ((-150, -186), 1.0), ((-96, -160), .95), ((-134, -148), .8), ((160, -196), .55), ((232, 60), .5)):
    px, py = P(x, zz)
    q = 46 * s
    D2.polygon([(px - q, py + q * .5), (px - q * .45, py - q * .55), (px - q * .2, py - q * .3), (px, py - q * 1.35), (px + q * .3, py - q * .5), (px + q * .5, py - q * .75), (px + q, py + q * .5)], fill=(226, 220, 204, 235), outline=INK + (230,))
    D2.polygon([(px, py - q * 1.35), (px + q * .3, py - q * .5), (px + q * .5, py - q * .75), (px + q, py + q * .5), (px + q * .1, py + q * .5), (px + q * .12, py - q * .4)], fill=(146, 142, 150, 235))
    D2.line([(px - q * .2, py - q * .3), (px - q * .28, py + q * .3)], fill=INK + (150,), width=3)
sh = I2.split()[3].filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * .35))
I.paste((40, 36, 60), (3, 4), sh)
I.paste(I2, (0, 0), I2)
A = np.asarray(I, float) / 255
A = A * (1 + .02 * grain)[..., None]
vy, vx = np.mgrid[:R, :R] / R - .5
A = A * (1 - .10 * ss(.40, .72, np.hypot(vx, vy)))[..., None]
im = Image.fromarray((np.clip(A, 0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)
im.save(OUT)
print('roofs', n_, 'trees', len(at))
