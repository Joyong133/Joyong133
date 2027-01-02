"""Painted island map in the manner of old Korean landscape maps.  python map.py <land> <work dir> <inst.json> <out.png>"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, zoom, map_coordinates, binary_dilation
LAND, WORK, INST, OUT = sys.argv[1:5]
_h = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'worldgen')
sys.path[:0] = [os.path.join(_h, 'lands', LAND), _h]
from plan import *
import layout as L
from kit import TILE, THATCH

R = 2048
P = lambda x, z: ((x + 320) / 640 * R, (z + 320) / 640 * R)
rg = np.random.default_rng(3)


def fbm(n, o, seed, base=6):
    r = np.random.default_rng(seed)
    out = np.zeros((n, n))
    for k in range(o):
        m = base * 2 ** k
        g = r.random((m + 3, m + 3))
        y, x = np.mgrid[:n, :n] / n * m
        out += map_coordinates(g, [y + 1, x + 1], order=3, mode='wrap') / 2 ** k
    return (out - out.mean()) / out.std()


hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255.
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, k: a + (b - a) * k[..., None]

z = np.load(WORK + '/terrain.npz')
up = lambda a: zoom(a, R / a.shape[0], order=1)
h, rim = up(z['h']), up(z['rim'])
inside = rim > 0
ISLE = LAND == 'l2'                                # the island with a sea and a fire of its own
NORTH = LAND == 'l3'                               # snow, ice and one warm valley
if ISLE:
    lake, stream = np.full_like(h, 9.), np.full_like(h, 9.)
    deep = np.where(inside, SEA - h, -9.)
elif NORTH:
    lake, stream = up(z['lake']), up(z['brook']) * 1.5 + np.where(up(z['rift']) > .3, 9, 0)
else:
    lake, stream = up(z['lake']), up(z['stream'])
rd = up(z['rd'])
c = np.stack([up(gaussian_filter(z['col'][..., k], 3)) for k in range(3)], -1)
grain, wash = fbm(R, 7, 1), fbm(R, 3, 2)
paper = hx('#efe2c4') * (1 + .025 * grain + .03 * wash)[..., None]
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
if ISLE:
    land = np.clip(land * 1.06 + .02, 0, 1)
    sand = gaussian_filter(up(z['beach']), 2) * ss(.02, .22, gaussian_filter((deep > .15).astype(float), 22)) * ss(19., 17.2, h)
    land = mix(land, hx('#f6e7bd') * (1 + .03 * grain)[..., None], np.clip(sand, 0, 1) * .8)
    rock = ss(56, 84, h) + ss(1.0, 2.0, np.hypot(gx, gy)) * .7
    scoria = mix(np.broadcast_to(hx('#a99c98'), land.shape), np.broadcast_to(hx('#c07a5c'), land.shape), ss(62, 92, h))
    land = mix(land, scoria * (.58 + .50 * np.clip(sh / SUN[1], 0, 1.3))[..., None], np.clip(rock, 0, 1) * .72)
elif NORTH:
    lit = np.clip(sh / SUN[1], .1, 1.35)
    snow = np.clip((c * .5 + .5) * 1.0, 0, 1); warm = up(gaussian_filter(z['warm'], 2))
    snow = mix(snow, np.clip(c * .86 + paper * .22, 0, 1), np.clip(warm, 0, 1))
    k = ss(1.02, .55, lit)
    land = mix(snow, snow * hx('#8ea4da') * 1.02, k * .78); land = mix(land, np.clip(land * 1.05 + hx('#fff3da') * .05, 0, 1), ss(1.02, 1.25, lit))
    steep = ss(.95, 1.75, np.hypot(gx, gy) + .10 * grain + .12 * wash)
    brush = np.abs((fbm(R, 6, 21, 40) * .8 + fbm(R, 4, 22, 9)) % 1 - .5) * 2
    stone = mix(np.broadcast_to(hx('#55618f'), land.shape), np.broadcast_to(hx('#a9b3d2'), land.shape), np.clip(.25 + .6 * brush * lit, 0, 1))
    land = mix(land, stone, steep * (.66 + .26 * brush) * (1 - ss(.15, .6, up(gaussian_filter(z['gl'], 3)))))
    # the river of ice and the ways down it
    yy, xx = np.mgrid[:R, :R] / R * 640 - 320; way_ = lambda q: np.sqrt(np.min([(xx[::4, ::4] - a) ** 2 + (yy[::4, ::4] - b) ** 2 for a, b in q], 0)); edge_ = 2.2 * fbm(R, 5, 25, 14) + .8 * grain
    gl = np.maximum(ss(13.5, 9.5, zoom(way_([(g_[0], g_[1]) for g_ in spline([tuple(v[:4]) for v in GLACIER], 8)]), 4, order=1)[:R, :R] + edge_), .8 * ss(13, 5, zoom(way_([(g_[0], g_[1]) for g_ in spline([tuple(v[:2]) for v in RIFT], 8)]), 4, order=1)[:R, :R] + 1.6 * edge_)); run = up(gaussian_filter(z['run'].astype(float), 2))
    gx2, gy2 = np.gradient(gaussian_filter(h, 6))[::-1]; flow = fbm(R, 5, 23, 24) + .9 * fbm(R, 3, 24, 60)
    ice = mix(np.broadcast_to(hx('#8fcfe8'), land.shape), np.broadcast_to(hx('#e6f8fd'), land.shape), np.clip(.45 + .42 * flow, 0, 1)) * (.66 + .36 * lit)[..., None]
    land = mix(land, ice, ss(.25, .75, gl) * .92); land = mix(land, np.broadcast_to(hx('#5fb6d8'), land.shape) * (.75 + .27 * lit)[..., None] + .05 * np.clip(flow, 0, 2)[..., None], np.clip(run, 0, 1) * .85)
    rf = up(gaussian_filter(z['rift'].astype(float), 1.5)); land = mix(land, mix(np.broadcast_to(hx('#2f5f9e'), land.shape), np.broadcast_to(hx('#9fdcf2'), land.shape), np.clip(.35 + .5 * flow, 0, 1)), np.clip(rf * 1.3, 0, 1) * .9)
    for a_, b_ in ((.5, .20),): land = land * (1 - np.clip(1 - np.abs(rf - a_) / b_, 0, 1) * .45)[..., None]
else:
    rock = ss(60, 112, h) + ss(1.1, 2.2, np.hypot(gx, gy)) * .6
    land = mix(land, np.broadcast_to(hx('#d8d2c2'), land.shape) * (.62 + .46 * np.clip(sh / SUN[1], 0, 1.3))[..., None], np.clip(rock, 0, 1) * .75)
# trodden ground: yards and market places
land = mix(land, hx('#d8cfd0' if NORTH else '#f0dcb4') * (.97 + .03 * grain)[..., None], ss(.45, .95, gaussian_filter(rd, 2)) * (.55 if NORTH else .8))
# contour strokes on slopes
st_ = np.hypot(gx, gy)
f = hs / 7.0
e = np.abs((f % 1) - .5) / np.maximum(np.hypot(*np.gradient(f)), 1e-4)
land = land * (1 - np.clip(1.6 - np.abs(e - 0), 0, 1) * .0)[..., None]
iso = np.abs(((f + .5) % 1) - .5) / np.maximum(np.hypot(*np.gradient(f)), 1e-4)
land = land * (1 - np.clip(1.5 - iso, 0, 1) * ss(.10, .35, st_) * .42 * ((1 - .8 * steep) * (1 - .9 * np.clip(gl * 1.6, 0, 1)) if NORTH else 1))[..., None]
# water
w = deep > .15 if ISLE else (lake < 1.0) | (stream < 1.5)
wf = gaussian_filter(w.astype(float), 1.0)
wat = hx('#7db4d8') * (1 + .05 * wash + .02 * grain)[..., None]
rip = np.abs(((np.where(lake < 1.2, lake * 9, 0) + .15 * wash) % 1) - .5)
wat = mix(wat, np.broadcast_to(hx('#cfe6f2'), wat.shape), np.clip(1 - rip / .06, 0, 1) * (lake < 1) * .5)
if ISLE:
    # shallow water is jade, deep water blue; waves as fish scales, the way they stand on old screens
    k = ss(.3, 5.5, gaussian_filter(np.maximum(deep, 0), 5))
    wat = mix(np.broadcast_to(hx('#a5e4d8'), wat.shape), np.broadcast_to(hx('#4f9fd0'), wat.shape), k) * (1 + .04 * wash + .015 * grain)[..., None]
    yy, xx = np.mgrid[:R, :R].astype(float)
    Sx, Sy = 38., 15.
    yy = yy + 3.5 * wash
    arc = np.zeros((R, R))
    for row in (0, 1, 2):                           # the nearest scale in front wins
        j = np.floor(yy / Sy) + row
        cx = (np.round((xx - (j % 2) * Sx / 2) / Sx)) * Sx + (j % 2) * Sx / 2
        q = np.hypot(xx - cx, (yy - j * Sy) * 1.25) / (Sx * .5)
        new = (q < 1) & (arc == 0)
        arc = np.where(new, np.maximum(np.clip(1 - np.abs(q - .93) / .07, 0, 1), np.clip(1 - np.abs(q - .62) / .07, 0, 1) * .6) + 1e-3, arc)
    wat = mix(wat, np.broadcast_to(hx('#e8fbf6'), wat.shape), arc * (.18 + .42 * k) * ss(.4, 1.6, deep))
    foam = np.clip(1 - np.abs(gaussian_filter(np.where(inside, h - SEA, 0), 2) + .45) / .30, 0, 1)
    wat = mix(wat, np.broadcast_to(hx('#ffffff'), wat.shape), foam * .55)
if NORTH:
    # a floor of old ice: clear dark panes, white cracks; the brook below is free and warm
    k = ss(.1, 1.0, lake); pane = mix(np.broadcast_to(hx('#5ea7c8'), wat.shape), np.broadcast_to(hx('#bfe6f2'), wat.shape), np.clip(k ** 2 * .8 + .16 * wash + .10 * grain + .12, 0, 1))
    wat = np.where((lake < 1.02)[..., None], pane, mix(np.broadcast_to(hx('#58b9c8'), wat.shape), np.broadcast_to(hx('#a6e2dc'), wat.shape), np.clip(.4 + .3 * grain, 0, 1)))
land = mix(land, wat, wf)
edge = np.clip(1 - np.abs(wf - .5) / .28, 0, 1)
land = land * (1 - .55 * edge)[..., None]
if ISLE:
    # fire: the stream, the tunnel's mouth and the mountain's throat
    fl = gaussian_filter(np.clip(.9 - up(z['lava']), 0, 1) * (up(z['lava']) < 1), 1.5)
    yy, xx = np.mgrid[:R, :R] / R * 640 - 320
    fl = np.maximum(fl, ss(25.5, 23.5, np.hypot(xx - FIRE[0], yy - FIRE[1]) + 1.2 * wash))
    gl = gaussian_filter(fl, 16)
    land = mix(land, np.broadcast_to(hx('#ff8a3c'), land.shape), np.clip(gl * 1.1, 0, .55))
    fire = mix(np.broadcast_to(hx('#e2481e'), land.shape), np.broadcast_to(hx('#ffd467'), land.shape), ss(-.2, 1.5, np.abs(fbm(R, 4, 5, 34)) * -1.3 + 1.2))
    land = mix(land, fire, np.clip(fl * 1.6, 0, 1))
    land = land * (1 - .6 * np.clip(1 - np.abs(fl - .35) / .22, 0, 1))[..., None]
if NORTH:
    yy, xx = np.mgrid[:R, :R] / R * 640 - 320
    for x, zz, rr, y in POOLS:                       # hot springs: lime, then green glass
        q = np.hypot(xx - x, yy - zz) + .35 * wash
        land = mix(land, np.broadcast_to(hx('#fff1d2'), land.shape), ss(rr + 3.4, rr + 1.6, q)); land = mix(land, mix(np.broadcast_to(hx('#9fe6cf'), land.shape), np.broadcast_to(hx('#35a5a4'), land.shape), ss(rr, rr * .3, q)), ss(rr + .6, rr - .2, q)); land = land * (1 - .5 * np.clip(1 - np.abs(q - rr - .2) / .45, 0, 1))[..., None]
im = mix(sea, land, gaussian_filter(inside.astype(float), 1.2))
# coast line in ink
im = im * (1 - np.clip(1 - np.abs(rim) / 1.7, 0, 1) * .75)[..., None]
im = im * (1 - ss(9, 0, d) * (d > 0) * .28)[..., None]
I = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
D = ImageDraw.Draw(I, 'RGBA')
if NORTH:
    # cracks run over the lake
    r7 = np.random.default_rng(12)
    def crack(x, y, a, L_, w_):
        q = [(x, y)]
        for _ in range(int(L_ / 14)):
            a += r7.normal() * .33; x += np.cos(a) * 14; y += np.sin(a) * 14; i_, j_ = int(np.clip(y, 0, R - 1)), int(np.clip(x, 0, R - 1))
            if lake[i_, j_] > .97: break
            q.append((x, y))
            if w_ > 2 and r7.random() < .22: crack(x, y, a + r7.choice([-1, 1]) * r7.uniform(.5, 1.1), L_ * .35, w_ - 1)
        if len(q) > 1: D.line(q, fill=(250, 254, 255, 215 if w_ > 2 else 150), width=w_, joint='curve')
    for k in range(13):
        a = r7.uniform(0, 6.28); px, py = P(MERE[0][0] + MERE[1][0] * .55 * np.cos(a) * r7.random(), MERE[0][1] + MERE[1][1] * .55 * np.sin(a) * r7.random()); crack(px, py, r7.uniform(0, 6.28), r7.uniform(160, 420), 4 if k < 6 else 3)
# roads: thin cinnabar line with ticks
for nm, pts in ROADS.items():
    q = spline(pts, 30)
    qq = [P(*a) for a in q]
    if NORTH:
        D.line(qq, fill=(84, 92, 140, 120), width=9, joint='curve'); D.line(qq, fill=(250, 238, 214, 255), width=5, joint='curve'); continue
    D.line(qq, fill=(120, 70, 44, 120), width=9, joint='curve')
    D.line(qq, fill=(240, 222, 178, 255), width=5, joint='curve')
# trees
INK = (44, 40, 52)
T_ = dict(ginkgo='#eebc3c', maple='#d9522f', maple2='#e58238', zelk='#6aa24a', pine='#3f7a56', plum='#ef9cb6', poplar='#d5d98a', willow='#a3c46a', persimmon='#dc8c3c', bamboo='#5fa862',
          cherry='#f5a8c4', camellia='#3f8452', tangerine='#5da24c', windy='#5c9a5e', palm='#63ae58', low_canola='#f7cf2e',
          fir='#3c7466', snowpine='#4d8a5a', birch='#f0b93a', rimed='#dfe8fb', bush_berry='#c8313a')
FRUIT = dict(camellia=(214, 44, 52), tangerine=(250, 150, 34))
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
    col = tuple(int(min(v, 1) * 255) for v in hx(T_[kd]) * (.90 + .2 * rg.random()))
    if kd == 'low_canola':
        for _ in range(3):
            a, b = rg.normal(size=2) * 7
            D2.ellipse([px + a - 2.6, py + b - 2.6, px + a + 2.6, py + b + 2.6], fill=col + (235,), outline=(190, 140, 20, 120))
        continue
    if kd in ('camellia', 'windy') and rg.random() < .30:
        continue
    r = (7.5 if kd != 'bamboo' else 6) * (.8 + .3 * s)
    if NORTH:
        if kd == 'bush_berry':
            for _ in range(3):
                a, b = rg.normal(size=2) * 4
                D2.ellipse([px + a - 2, py + b - 2, px + a + 2, py + b + 2], fill=col + (255,))
            continue
        D2.ellipse([px - r * 1.1, py + r * .5, px + r * 1.3, py + r * 1.1], fill=(92, 108, 168, 70)); WH, BL = (250, 252, 255, 255), (176, 194, 236, 255)
        if kd == 'fir':
            r *= 1.12; D2.line([(px, py + r * .4), (px, py + r)], fill=INK + (200,), width=3)
            for q in (0, 1, 2):
                w_, y_, t_ = r * (1.05 - .24 * q), py + r * (.55 - .72 * q), r * (1.05 + .05 * q)
                D2.polygon([(px - w_, y_), (px + w_, y_), (px, y_ - t_)], fill=col + (255,), outline=INK + (130,))
                D2.polygon([(px - w_ * .62, y_ - t_ * .30), (px - w_ * .20, y_ - t_ * .20), (px + w_ * .10, y_ - t_ * .36), (px + w_ * .42, y_ - t_ * .28), (px, y_ - t_)], fill=WH)
        elif kd == 'snowpine':
            D2.line([(px + r * .1, py + r), (px - r * .15, py), (px, py - r * .9)], fill=(120, 74, 62, 255), width=3, joint='curve')
            for a, b, q in ((-.75, -.35, .75), (.7, -.7, .8), (-.05, -1.35, .85)):
                D2.ellipse([px + (a - q) * r, py + (b - q * .42) * r, px + (a + q) * r, py + (b + q * .42) * r], fill=col + (255,), outline=INK + (130,)); D2.ellipse([px + (a - q * .78) * r, py + (b - q * .46) * r, px + (a + q * .74) * r, py + (b + q * .04) * r], fill=WH)
        else:
            tr = (236, 232, 226, 255) if kd == 'birch' else (110, 92, 110, 255)
            D2.line([(px, py + r), (px, py - r * .5)], fill=INK + (190,), width=5); D2.line([(px, py + r), (px, py - r * .5)], fill=tr, width=3); up_ = .55 if kd == 'birch' else .3
            D2.ellipse([px - r, py - r * (1.55 + up_), px + r, py + r * (.25 - up_)], fill=col + (255,), outline=INK + (130,))
            hi = WH if kd == 'rimed' else (255, 222, 120, 210) if kd == 'birch' else (244, 120, 84, 200); D2.ellipse([px - r * .72, py - r * (1.45 + up_), px + r * .25, py - r * (.70 + up_)], fill=hi)
            if kd == 'rimed': D2.arc([px - r * .7, py - r * (1.1 + up_), px + r * .8, py + r * (.1 - up_)], 20, 150, fill=BL, width=3)
        continue
    D2.line([(px, py), (px, py + r * .9)], fill=INK + (170,), width=2)
    if kd == 'pine':
        for q in (0, 1):
            D2.polygon([(px - r * (1 - .3 * q), py - q * r * .7), (px + r * (1 - .3 * q), py - q * r * .7), (px, py - r * (1.3 + .7 * q))], fill=col + (255,), outline=INK + (150,))
    elif kd == 'palm':
        D2.line([(px, py + r * .8), (px + r * .2, py - r * 1.2)], fill=(122, 92, 66, 255), width=4)
        for a in (-2.7, -2.1, -1.2, -.5, .1, 3.0):
            e_ = (px + r * .2 + np.cos(a) * r * 1.25, py - r * 1.2 + np.sin(a) * r * .75 + r * .25)
            D2.line([(px + r * .2, py - r * 1.25), ((px + r * .2 + e_[0]) / 2, py - r * 1.55 + np.sin(a) * r * .3), e_], fill=col + (255,), width=5, joint='curve')
    elif kd == 'windy':
        D2.polygon([(px - r * 1.3, py - r * .5), (px - r * .2, py - r * 1.25), (px + r * 1.5, py - r * 1.05), (px + r * 1.2, py - r * .35), (px, py)], fill=col + (255,), outline=INK + (140,))
    elif kd == 'bamboo':
        D2.ellipse([px - r * .6, py - r * 1.7, px + r * .6, py + r * .4], fill=col + (255,), outline=INK + (130,))
    else:
        D2.ellipse([px - r, py - r * 1.5, px + r, py + r * .3], fill=col + (255,), outline=INK + (150,))
        D2.ellipse([px - r * .7, py - r * 1.35, px + r * .1, py - r * .7], fill=tuple(min(255, int(v * 1.12) + 10) for v in col) + (190,))
        if kd in FRUIT:
            for a, b in ((-.45, -.9), (.35, -1.0), (0, -.35), (.5, -.35)):
                D2.ellipse([px + a * r - 2.6, py + b * r - 2.6, px + a * r + 2.6, py + b * r + 2.6], fill=FRUIT[kd] + (255,))
# roofs
W = L.World(WORK + '/terrain.npz')
static, dyn, inst, mk = L.build(W)
n_ = 0


def hut(px, py, q, store=False, temple=False):
    """a house under a hat of snow"""
    wall = (150, 62, 50, 255) if temple else (122, 86, 66, 255)
    D2.ellipse([px - q * 1.3, py + q * .35, px + q * 1.6, py + q * .85], fill=(92, 108, 168, 80))
    b = q * (.75 if store else .6); D2.polygon([(px - q, py - q * .1), (px + q, py - q * .1), (px + q * .96, py + b), (px - q * .96, py + b)], fill=wall, outline=INK + (230,))
    for k in range(1, 4):
        y_ = py - q * .1 + (b + q * .1) * k / 4
        if not temple: D2.line([(px - q * .97, y_), (px + q * .97, y_)], fill=(84, 56, 50, 200), width=2)
    D2.rectangle([px - q * .2, py + q * .08, px + q * .22, py + b], fill=(255, 196, 104, 255), outline=INK + (220,))
    roof = [(px - q * 1.38, py + q * .06), (px - q * 1.28, py - q * .14), (px - q * .66, py - q * .86), (px - q * .5, py - q * .98), (px + q * .5, py - q * .98), (px + q * .66, py - q * .86), (px + q * 1.28, py - q * .14), (px + q * 1.38, py + q * .06), (px + q * .9, py + q * .14), (px + q * .3, py + q * .06), (px - q * .35, py + q * .15), (px - q * .9, py + q * .08)]
    D2.polygon(roof, fill=(250, 251, 255, 255), outline=INK + (230,)); D2.polygon([(px + q * .1, py - q * .9), (px + q * .5, py - q * .9), (px + q * 1.2, py - q * .1), (px + q * 1.26, py + q * .03), (px + q * .88, py + q * .08), (px + q * .3, py + q * .0)], fill=(194, 208, 242, 255))
    D2.line(roof + roof[:1], fill=INK + (230,), width=2, joint='curve')
    if temple: D2.line([(px - q * .55, py - q * 1.0), (px + q * .55, py - q * 1.0)], fill=(70, 78, 104, 255), width=5)


def tower(px, py, q, flame=False):
    D2.polygon([(px - q * .62, py - q * .7), (px + q * .62, py - q * .7), (px + q * .9, py + q * .6), (px - q * .9, py + q * .6)], fill=(132, 138, 166, 255), outline=INK + (230,))
    for a, b in ((-.5, .2), (.2, .3), (-.1, -.15), (.4, -.25), (-.45, -.35)): D2.line([(px + a * q - 4, py + b * q), (px + a * q + 5, py + b * q)], fill=(86, 92, 126, 200), width=2)
    D2.polygon([(px - q * .7, py - q * .62), (px + q * .7, py - q * .62), (px + q * .6, py - q * .86), (px - q * .6, py - q * .86)], fill=(250, 252, 255, 255), outline=INK + (200,))
    if flame:
        for g_, col in ((1.0, (232, 84, 36, 255)), (.62, (255, 190, 74, 255)), (.3, (255, 244, 190, 255))): D2.polygon([(px - q * .42 * g_, py - q * .82), (px - q * .30 * g_, py - q * (.82 + .55 * g_)), (px - q * .05 * g_, py - q * (.82 + .42 * g_)), (px + q * .06 * g_, py - q * (.82 + 1.05 * g_)), (px + q * .34 * g_, py - q * (.82 + .40 * g_)), (px + q * .42 * g_, py - q * .82)], fill=col)


if NORTH:
    jobs = []
    for K, M_ in static:
        s = K.soup(); l_ = s['l'].astype(int); v = s['v'] @ M_[:3, :3].T + M_[:3, 3]; ex = v.max(0) - v.min(0); px, py = P(*(v.max(0) + v.min(0))[[0, 2]] / 2); n, bark, red = len(v), (l_ == 11).sum(), (l_ == 13).sum()
        if 3.9 < ex[1] < 6.5 and n > 1400 and max(ex[0], ex[2]) < 16 and not ((l_ == 15).sum() > 300):
            if (l_ == 14).sum() > 1000: jobs.append((py, tower, (px, py, 20, True)))
            elif red > 100 and n > 12000: jobs.append((py, hut, (px, py, 27, False, True)))
            elif bark > 2000 or n > 30000: jobs.append((py, hut, (px, py, 30 if n > 30000 else 24)))
            elif bark > 1000 and ex[1] > 5: jobs.append((py, hut, (px, py, 16, True)))
            elif bark > 200 and ex[1] < 4.5 and max(ex[0], ex[2]) > 5: jobs.append((py, hut, (px, py, 15)))
    # the fortress of the tiger's floor: a ring of stone with merlons
    fx, fy = P(-132, -118); q = 25 / 640 * R; ring = [(fx + np.cos(a) * q * 1.04, fy + np.sin(a) * q * .96) for a in np.linspace(0, 2 * np.pi, 61)]
    for off, col, w_ in ((7, (58, 62, 92, 255), 17), (4, (120, 126, 156, 255), 13), (-3, (246, 249, 255, 255), 8)): D2.line([(x, y + off) for x, y in ring], fill=col, width=w_, joint='curve')
    for x, y in ring[::2]: D2.rectangle([x - 4, y - 9, x + 4, y + 2], fill=(226, 232, 248, 255), outline=INK + (200,))
    gx_, gy_ = P(-137, -93); jobs.append((gy_ + 9, hut, (gx_, gy_, 21, False, True)))
    for a in ((-118, -101), (-152, -106.5)): jobs.append((P(*a)[1], tower, (*P(*a), 15)))
    for y, f, a in sorted(jobs, key=lambda a: a[0]): f(*a); n_ += 1
    static = []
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
if ISLE:
    # pillars of basalt, and the breath of the mountain
    for (x, zz), n in (((178, 24), 9), ((206, -74), 7), ((96, 92), 4), ((158, -152), 5)):
        for k in range(n):
            px, py = P(x + (k - n / 2) * 3.1, zz + 2.2 * (k % 2))
            q = 30 + 16 * np.sin(k * 2.1) ** 2
            D2.polygon([(px - 5, py), (px - 5, py - q), (px, py - q - 4), (px + 5, py - q), (px + 5, py)], fill=(112, 106, 118, 255), outline=INK + (200,))
            D2.polygon([(px, py), (px, py - q - 1), (px + 5, py - q), (px + 5, py)], fill=(78, 74, 88, 255))
            D2.polygon([(px - 5, py - q), (px, py - q - 4), (px + 5, py - q), (px, py - q + 4)], fill=(150, 146, 152, 255), outline=INK + (120,))
    px, py = P(FIRE[0], FIRE[1] - 6)
    puffs = ((0, 0, 30), (26, -30, 34), (-22, -46, 38), (20, -78, 44), (-26, -104, 46), (30, -132, 52), (-18, -160, 50), (74, -160, 42), (-70, -146, 36), (112, -184, 32), (30, -196, 46), (-58, -196, 34))
    for grow, col in ((3.5, (70, 58, 70, 235)), (0, (236, 228, 224, 255))):
        for a, b, q in puffs:
            D2.ellipse([px + a - q - grow, py + b - q * .78 - grow, px + a + q + grow, py + b + q * .78 + grow], fill=col)
    for a, b, q in puffs:
        D2.ellipse([px + a - q * .95, py + b - q * .30, px + a + q * .95, py + b + q * .74], fill=(206, 194, 200, 90))
        D2.ellipse([px + a - q * .70, py + b - q * .70, px + a + q * .45, py + b + q * .10], fill=(255, 250, 244, 190))
        D2.arc([px + a - q * .62, py + b - q * .46, px + a + q * .62, py + b + q * .50], 150, 395, fill=(116, 100, 112, 170), width=3)
        D2.arc([px + a - q * .26, py + b - q * .22, px + a + q * .30, py + b + q * .24], 190, 450, fill=(116, 100, 112, 150), width=2)
    # the sea pours over the edge
    for k in range(26):
        f = k / 25
        x, zz = 226 + (163 - 226) * f, 134 + (182 - 134) * f
        px, py = P(x, zz)
        q = 1 + .35 * np.sin(k * 2.4)
        D2.line([(px - 8, py - 9), (px + 8, py + 9), (px + 16, py + 26 * q), (px + 19, py + 62 * q)], fill=((238, 251, 250, 235) if k % 3 else (150, 205, 222, 235)), width=7 if k % 3 else 5, joint='curve')
    for k in range(9):
        px, py = P(226 - 63 * k / 8 + 7, 134 + 48 * k / 8 + 16)
        D2.ellipse([px - 20, py - 8, px + 20, py + 12], fill=(244, 250, 250, 150))
elif NORTH:
    # mountains under snow: a bright side, a blue side, ridges in ink
    PK = [((-18, -206), 2.5), ((-60, -214), 1.35), ((26, -222), 1.5), ((-92, -206), 1.15), ((66, -208), 1.15), ((-146, -176), 1.1), ((-176, -140), .9), ((128, -206), 1.05), ((176, -168), .95), ((222, -60), .7), ((-214, -74), .85), ((-240, -30), .6)]
    for (x, zz), s in PK:
        px, py = P(x, zz); q = 46 * s; r8 = np.random.default_rng(int(x * 7 + 4000)); j_ = lambda: r8.uniform(-.06, .06)
        A_ = [(px - q * 1.05, py + q * .52), (px - q * .74, py - q * (.10 + j_())), (px - q * .58, py - q * .02), (px - q * .34, py - q * (.72 + j_())), (px - q * .22, py - q * .60), (px, py - q * 1.45)]; B_ = [(px + q * .24, py - q * (.74 + j_())), (px + q * .36, py - q * .80), (px + q * .62, py - q * (.16 + j_())), (px + q * .76, py - q * .20), (px + q * 1.08, py + q * .52)]
        D2.polygon(A_ + B_, fill=(247, 250, 255, 255)); D2.polygon([(px, py - q * 1.45)] + B_ + [(px + q * .30, py + q * .52), (px + q * .16, py + q * .05), (px + q * .24, py - q * .28), (px + q * .04, py - q * .62)], fill=(150, 170, 220, 255))
        for a, b, c_, d_ in ((-.30, -.50, -.52, .18), (-.10, -.92, -.22, -.12), (.30, -.62, .58, .22), (-.66, .0, -.80, .36), (.12, -.05, .04, .40)): D2.polygon([(px + a * q, py + b * q), (px + (a + c_) / 2 * q + q * .07, py + (b + d_) / 2 * q), (px + c_ * q, py + d_ * q), (px + (a + c_) / 2 * q - q * .05, py + (b + d_) / 2 * q)], fill=(86, 98, 146, 235))
        D2.line(A_ + B_, fill=INK + (235,), width=max(3, int(3.4 * s ** .5)), joint='curve')
    for x, zz, rr, hh in STACKS:                     # towers of rock with a white hat
        px, py = P(x, zz); w_, t_ = rr * 2.2 + 5, hh * 2.0 + 8; py += rr * 1.6
        D2.polygon([(px - w_, py), (px - w_ * .9, py - t_ * .55), (px - w_ * .7, py - t_ * .9), (px - w_ * .2, py - t_ * 1.04), (px + w_ * .45, py - t_ * .98), (px + w_ * .8, py - t_ * .7), (px + w_ * .9, py - t_ * .3), (px + w_, py)], fill=(112, 122, 164, 255), outline=INK + (235,))
        D2.polygon([(px + w_ * .15, py), (px + w_ * .25, py - t_ * .5), (px + w_ * .45, py - t_ * .98), (px + w_ * .8, py - t_ * .7), (px + w_ * .9, py - t_ * .3), (px + w_, py)], fill=(78, 88, 134, 255))
        for a in (-.55, -.15): D2.line([(px + a * w_, py - t_ * .12), (px + (a - .05) * w_, py - t_ * .5), (px + (a + .05) * w_, py - t_ * .78)], fill=(66, 74, 116, 200), width=2)
        D2.polygon([(px - w_ * 1.0, py - t_ * .62), (px - w_ * .74, py - t_ * .96), (px - w_ * .2, py - t_ * 1.14), (px + w_ * .48, py - t_ * 1.06), (px + w_ * .92, py - t_ * .68), (px + w_ * .5, py - t_ * .74), (px + w_ * .1, py - t_ * .86), (px - w_ * .4, py - t_ * .72)], fill=(250, 252, 255, 255), outline=INK + (220,))
    # the court of stones, the old tree at the grave, breath over the springs
    px, py = P(*TOP)
    for k in range(10): a = k / 10 * 6.283 + .3; x, y = px + np.cos(a) * 46, py + np.sin(a) * 34; D2.polygon([(x - 5, y + 8), (x - 4, y - 15), (x + 1, y - 19), (x + 5, y - 13), (x + 6, y + 8)], fill=(112, 124, 164, 255), outline=INK + (230,))
    px, py = P(-102, -171); D2.line([(px, py + 22), (px - 3, py - 4)], fill=(92, 62, 56, 255), width=10)
    for a, b, q in ((-20, -6, 20), (18, -10, 21), (0, -26, 24)): D2.ellipse([px + a - q, py + b - q * .72, px + a + q, py + b + q * .72], fill=(52, 104, 84, 255), outline=INK + (220,)); D2.ellipse([px + a - q * .8, py + b - q * .74, px + a + q * .7, py + b], fill=(248, 251, 255, 255))
    for x, zz, rr, y in POOLS:
        for k in range(3):
            px, py = P(x + (k - 1) * rr * .7, zz - rr * .3); w_ = [(px + 4.5 * np.sin(t * 1.25 + k), py - t * 10) for t in np.linspace(0, 4, 12)]; D2.line(w_, fill=(255, 255, 255, 190), width=5, joint='curve')
else:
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
