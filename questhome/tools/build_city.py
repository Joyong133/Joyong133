#!/usr/bin/env python3
"""Rooftop terrace plus the facade texture arrays used by the procedural skyline. usage: build_city.py CACHE OUT [quality]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pipeline import *
CACHE_, OUT = sys.argv[1], sys.argv[2]; Q = float(sys.argv[3]) if len(sys.argv) > 3 else 1
h = Hsc(); rng = np.random.default_rng(7)

# ---- facades: 8 x 8 windows per tile, albedo + gloss and a separate "someone is home" image ----
N, K = 1024, 128
yy, xx = np.mgrid[0:N, 0:N]; cx, cy = xx // K, yy // K; u, v = (xx % K + .5) / K, (yy % K + .5) / K   # v grows downwards
grain = np.kron(rng.random((256, 256)), np.ones((4, 4))) * .5 + rng.random((N, N)) * .5
def rect(a, b, c, d): return (u > a) & (u < b) & (v > c) & (v < d)
def interior():
    im = np.zeros((N, N, 3)); r = rng.random((8, 8, 8))
    R = lambda k: r[cy, cx, k]
    base = .35 + .55 * np.exp(-((v - .22) / .35) ** 2) + .15 * (1 - v)       # ceiling light falls off downwards
    lamp = np.exp(-(((u - (.25 + .5 * R(0))) / .16) ** 2 + ((v - .62) / .12) ** 2)) * (R(1) > .5)
    furn = ((v > .70 + .12 * R(2)) & (np.abs(u - .2 - .6 * R(3)) < .10 + .15 * R(4))); curtain = (u < .12 + .28 * R(5) * (R(6) > .35)) | (u > 1 - .12 - .25 * R(7) * (R(6) > .35))
    f = base + lamp * .6; f = np.where(furn, f * .35, f); f = np.where(curtain, .42 + .10 * np.sin(u * 90), f)
    im[:] = f[..., None]; im *= (.7 + .5 * R(3))[..., None]; return im
A, E = [], []
def style(wall, glassc, win, mull=None, extra=None, gloss=.55, wgloss=.02):
    a = np.zeros((N, N, 4)); a[..., :3] = np.array(wall) * (.88 + .22 * grain)[..., None]; a[..., 3] = wgloss; e = np.zeros((N, N, 3))
    if extra: extra(a)
    g = np.array(glassc) * (.75 + .5 * rng.random((8, 8)))[cy, cx][..., None] * (1.15 - .4 * v)[..., None]
    a[win, :3] = g[win]; a[win, 3] = gloss; e[win] = interior()[win]
    if mull is not None: a[mull, :3] = np.array(wall) * .55; a[mull, 3] = .1; e[mull] = 0
    A.append(np.dstack([to_srgb(np.clip(a[..., :3], 0, 1)), a[..., 3]])); E.append(e)
bar = lambda c, w: np.abs(u - c) < w
hb = lambda c, w: np.abs(v - c) < w
def slab(c, k): return lambda a: a.__setitem__(v > c, a[v > c] * np.array([k, k, k, 1]))
w = rect(.10, .90, .20, .72); style((.52, .46, .38), (.10, .13, .15), w, w & (bar(.5, .015) | hb(.60, .008)), slab(.93, .7))
def rail(a): a[(v > .72) & (v < .92), :3] = (.42, .43, .44); a[(v > .72) & (v < .92) & ((xx // 6) % 2 == 0), :3] *= .7
w = rect(.06, .94, .16, .72); style((.68, .67, .64), (.09, .12, .14), w, w & (bar(.36, .012) | bar(.66, .012)), rail)
def brick(a):
    b = ((yy % 8) < 1) | (((xx + (yy // 8 % 2) * 10) % 20) < 1); a[b, :3] *= .72; a[(v > .74) & (v < .79) & (u > .22) & (u < .78), :3] = (.5, .47, .42)
w = rect(.26, .74, .24, .74); style((.27, .125, .085), (.08, .10, .11), w, w & (bar(.5, .018) | hb(.46, .012)), brick)
w = rect(.16, .84, .10, .86); style((.34, .33, .32), (.10, .12, .13), w, w & bar(.33, .012), slab(.95, .6))
w = rect(.018, .982, .02, .80); style((.10, .16, .21), (.055, .12, .17), w, None, lambda a: a.__setitem__((v >= .80), a[v >= .80] * np.array([.8, .9, 1., 1]) + np.array([0, 0, 0, .35])), .85)
w = rect(.03, .97, .03, .86); style((.035, .04, .045), (.03, .042, .05), w, w & bar(.5, .008), None, .9)
w = (v > .22) & (v < .74); style((.58, .58, .57), (.06, .09, .11), w, w & (bar(.0, .012) | bar(1., .012) | bar(.5, .008)), None, .7)
w = rect(.22, .78, .14, .82); style((.48, .43, .36), (.07, .09, .10), w, w & bar(.5, .012), lambda a: a.__setitem__(bar(.04, .05), a[bar(.04, .05)] * np.array([1.15, 1.15, 1.15, 1])), .6)
u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
h.texture('fac_alb', [u8(a) for a in A], True, 6); h.texture('fac_emi', [np.dstack([u8(to_srgb(np.clip(e, 0, 1))), np.full((N, N), 255, np.uint8)])[::2, ::2] for e in E], True, 6)

# ---- terrace --------------------------------------------------------------------------------
reset(CACHE_)
T = lambda n, t, tile, **k: mat(tex_src(CACHE_, n, t, tile, **k)); C = lambda n, c, rough=.6, metal=0., **k: mat(Src(n, color=(*c, 1), rough=rough, metal=metal, **k))
deck = T('deck', 'oak_veneer_03', 1.4, mean=(.21, .135, .083), sat=.7, rough=.9); conc = T('conc', 'concrete_wall_008', 2.6, mean=(.42, .41, .39), sat=.5, size=512); floorc = T('floorc', 'concrete_floor_01', 2.4, mean=(.30, .30, .29), sat=.4, size=512)
fab = T('fab', 'hessian_230', .45, mean=(.46, .44, .40), sat=.3, contrast=.6, size=512); cushA = T('cushA', 'terry_cloth', .4, mean=(.62, .25, .10), sat=.2, contrast=.6, size=512); cushB = T('cushB', 'rough_linen', .4, mean=(.16, .27, .33), sat=.2, contrast=.6, size=512)
teak = T('teak', 'oak_veneer_03', 1.1, mean=(.32, .19, .10), size=512); rug = T('rugc', 'rough_linen', .6, mean=(.33, .30, .26), sat=.4, size=512)
black = C('blackp', (.02, .021, .023), .45); steel = C('steel', (.6, .61, .63), .3, 1.); planter = C('planter', (.16, .165, .17), .7); soil = C('soil', (.05, .035, .025), .95); dark = C('darkin', (.03, .032, .035), .5)
bulb = mat(Src('lampC_bulb', color=(1, .74, .42, 1), emissive=1.7, rough=.5)); wl = mat(Src('lampC_wall', color=(1, .80, .55, 1), emissive=2.6)); inn = mat(Src('lampC_room', color=(1, .74, .48, 1), emissive=.55, rough=.5)); lanternm = mat(Src('lampC_lantern', color=(1, .62, .26, 1), emissive=1.5))
glass = mat(Src('glass', color=(1, 1, 1, .8), rough=.04, flags=GLASS | NOLM | NOSHADOW)); glassd = mat(Src('glassdoor', color=(1, 1, 1, .9), rough=.05, flags=GLASS | NOLM | NOSHADOW))
hits, cols = [], []
X0, X1, Y0, Y1 = -5.2, 5.2, -3.6, 4.0
box('slab', (X0 - .3, Y0, -.4), (X1 + .3, Y1 + .3, -.06), floorc); n = 52
bw = (X1 - X0) / n
for i in range(n): box('plank', (X0 + i * bw + .003, Y0, -.06), (X0 + (i + 1) * bw - .003, Y1, 0), deck, .004, 1)
# parapet kerb and glass balustrade
box('kerb', (X0 - .3, Y1, -.4), (X1 + .3, Y1 + .3, .14), conc, .02)
for s in (-1, 1): box('kerbs', (s * (X1 + .15) - .15, Y0, -.4), (s * (X1 + .15) + .15, Y1 + .3, .14), conc, .02)
k = 6; pw = (X1 - X0) / k
for i in range(k):
    a = X0 + i * pw; box('glass_rail', (a + .03, Y1 + .14, .16), (a + pw - .03, Y1 + .152, 1.06), glass, group='glass_rail')
for i in range(k + 1): a = X0 + i * pw; box('post', (a - .02, Y1 + .12, .1), (a + .02, Y1 + .17, 1.08), black, .004)
box('hand', (X0 - .1, Y1 + .115, 1.07), (X1 + .1, Y1 + .175, 1.10), black, .01)
for s in (-1, 1):
    x = s * (X1 + .15)
    for i in range(5): y = Y0 + i * (Y1 + .14 - Y0) / 4; box('post', (x - .025, y - .02, .1), (x + .025, y + .02, 1.08), black, .004)
    for i in range(4): y = Y0 + i * (Y1 + .14 - Y0) / 4; box('glass_rail', (x - .006, y + .03, .16), (x + .006, y + (Y1 + .14 - Y0) / 4 - .03, 1.06), glass, group='glass_rail')
    box('hand', (x - .03, Y0, 1.07), (x + .03, Y1 + .17, 1.10), black, .01)
# penthouse behind
box('pw1', (X0 - .3, Y0 - .3, -.4), (-1.9, Y0, 3.1), conc); box('pw2', (1.9, Y0 - .3, -.4), (X1 + .3, Y0, 3.1), conc); box('pw3', (-1.9, Y0 - .3, 2.4), (1.9, Y0, 3.1), conc)
box('eave', (X0 - .3, Y0 - .3, 3.0), (X1 + .3, Y0 + .9, 3.12), conc, .01); box('eavet', (X0 - .28, Y0, 2.985), (X1 + .28, Y0 + .88, 3.0), teak)
box('inb', (-1.9, Y0 - 1.8, 0), (1.9, Y0 - 1.75, 2.4), inn); box('inf', (-1.9, Y0 - 1.8, -.02), (1.9, Y0 - .3, 0), teak); box('inl', (-1.92, Y0 - 1.8, 0), (-1.9, Y0 - .3, 2.4), inn); box('inr', (1.9, Y0 - 1.8, 0), (1.92, Y0 - .3, 2.4), inn); box('inc', (-1.9, Y0 - 1.8, 2.4), (1.9, Y0 - .3, 2.42), inn)
box('ins', (-1.2, Y0 - 1.6, 0), (.8, Y0 - 1.0, .45), dark, .05); box('insb', (-1.2, Y0 - 1.7, 0), (.8, Y0 - 1.5, .85), dark, .05); box('inp', (1.0, Y0 - 1.74, 1.0), (1.6, Y0 - 1.72, 1.8), dark)
for a, b in ((-1.9, 0), (0, 1.9)):
    for lo, hi in (((a, Y0 - .16, 0), (a + .05, Y0 - .10, 2.4)), ((b - .05, Y0 - .16, 0), (b, Y0 - .10, 2.4)), ((a, Y0 - .16, 2.33), (b, Y0 - .10, 2.4)), ((a, Y0 - .16, 0), (b, Y0 - .10, .06))): box('df', lo, hi, black, .004)
    box('glass_door', (a + .05, Y0 - .135, .06), (b - .05, Y0 - .128, 2.33), glassd, group='glass_door')
for x in (-3.4, 3.4): box('wlamp', (x - .05, Y0, 1.75), (x + .05, Y0 + .09, 2.10), black, .01); box('wll', (x - .04, Y0 + .01, 1.742), (x + .04, Y0 + .08, 1.749), wl); box('wlu', (x - .04, Y0 + .01, 2.101), (x + .04, Y0 + .08, 2.108), wl)
hits.append(('terrace', (-3.55, Y0, 1.6), (-3.25, Y0 + .15, 2.2))); hits.append(('terrace', (3.25, Y0, 1.6), (3.55, Y0 + .15, 2.2)))
# lounge: L sofa on the right, low table, rug
grid('rugo', lambda u, v: (1.05 + u * 3.2, .1 + v * 3.0, .006 + .006 * min(1, min(u, v, 1 - u, 1 - v) * 40)), 30, 30, rug)
def seat(x0, x1, y0, y1): box('sb', (x0, y0, .06), (x1, y1, .20), teak, .015); puff('sc', (x0 + .01, y0 + .01, .18), (x1 - .01, y1 - .01, .42), fab, amp=.006, seed=x0 + y0, power=.16)
for i in range(3): seat(3.75, 4.62, .15 + i * .92, 1.05 + i * .92); p = puff('bk', (-.10, -.44, -.23), (.10, .44, .23), fab, amp=.010, seed=20 + i, power=.28); p.location = (4.50, .60 + i * .92, .62); p.rotation_euler = (0, .20, 0)
seat(2.80, 3.70, 1.99, 2.89); p = puff('bk', (-.44, -.10, -.23), (.44, .10, .23), fab, amp=.010, seed=25, power=.28); p.location = (3.25, 2.78, .62); p.rotation_euler = (-.20, 0, 0)
box('sbk', (4.60, .15, .06), (4.66, 2.89, .58), teak, .015); box('sbk2', (2.80, 2.87, .06), (4.66, 2.93, .58), teak, .015)
for (x, y, m, r) in ((4.26, .45, cushA, .3), (4.27, 1.62, cushB, -.2), (3.2, 2.55, cushA, 1.4)): p = puff('cu', (-.07, -.21, -.21), (.07, .21, .21), m, amp=.012, seed=x * 7, power=.42); p.location = (x, y, .62); p.rotation_euler = (0, .34, r)
cols += [((3.7, .1, 0), (4.7, 2.95, 1)), ((2.75, 1.95, 0), (4.7, 2.95, 1))]
box('tt', (2.05, .75, .30), (3.05, 1.55, .335), teak, .012); [box('tl', (x - .02, y - .02, 0), (x + .02, y + .02, .30), black, .004) for x in (2.12, 2.98) for y in (.82, 1.48)]
cols.append(((2.05, .75, 0), (3.05, 1.55, 1)))
def lantern(x, y, z, s):
    box('lb', (x - .07 * s, y - .07 * s, z), (x + .07 * s, y + .07 * s, z + .02 * s), black, .003); box('lt', (x - .07 * s, y - .07 * s, z + .24 * s), (x + .07 * s, y + .07 * s, z + .26 * s), black, .003)
    for a in (-1, 1):
        for b in (-1, 1): box('lp', (x + a * .062 * s - .005, y + b * .062 * s - .005, z), (x + a * .062 * s + .005, y + b * .062 * s + .005, z + .25 * s), black)
    lathe('lc', [(0, 0), (.028 * s, 0), (.028 * s, .11 * s), (0, .115 * s)], lanternm, (x, y, z + .02 * s), 16); light('POINT', (x, y, z + .15 * s), 3.5 * s, 'lamp', (1, .75, .45), .03)
lantern(2.35, 1.2, .335, 1.); lantern(-4.7, 3.55, 0, 1.6); lantern(-4.35, 3.7, 0, 1.1); lantern(1.4, 3.6, 0, 1.4)
lathe('mug', [(.036, 0), (.04, .005), (.04, .085), (.036, .085), (.035, .012), (0, .01)], C('mug', (.7, .68, .62), .35), (2.75, .98, .335), 24, cap=False)
box('mag', (2.55, 1.2, .335), (2.77, 1.48, .35), C('mag', (.55, .22, .12), .5), .002, rotz=.3)
# left: lounge chair and side table
gltf('mid_century_lounge_chair', 4200, (-2.7, 1.5, 0), rot=math.pi + .75, scale=.95, size=512); cols.append(((-3.2, 1.0, 0), (-2.2, 2.0, 1)))
lathe('st', [(.20, 0), (.20, .01), (.015, .015), (.015, .46), (.24, .465), (.24, .485), (0, .485)], black, (-1.95, 1.75, 0), 36); lantern(-1.95, 1.75, .485, .8); cols.append(((-2.2, 1.5, 0), (-1.7, 2.0, 1)))
# planters with greenery
def planterbox(x0, x1, y0, y1, hh=.55): box('pl', (x0, y0, 0), (x1, y1, hh), planter, .012); box('so', (x0 + .03, y0 + .03, hh - .04), (x1 - .03, y1 - .03, hh + .002), soil); cols.append(((x0, y0, 0), (x1, y1, 1)))
planterbox(-5.1, -4.6, -.6, 2.6); planterbox(-5.1, -4.6, -3.4, -1.0); planterbox(4.75, 5.15, -2.6, -.3)
r2 = np.random.default_rng(3)
def plants(x0, x1, y0, y1, nn, hh=.55):
    for i in range(nn):
        x = r2.uniform(x0 + .12, x1 - .12); y = y0 + (i + .5) / nn * (y1 - y0); k = i % 4
        if k == 0: gltf('shrub_02', 2600, (x, y, hh - .02), r2.uniform(0, 6), r2.uniform(.42, .55), 512, pick=['shrub_02_' + 'abcd'[i // 4 % 4]], name='shr')
        elif k == 1: gltf('calathea_orbifolia_01', 1500, (x, y, hh - .02), r2.uniform(0, 6), 1.0, 512, pick=['orbifolia_01_' + 'abc'[i // 4 % 3]], name='cal')
        elif k == 2: gltf('fern_02', 1500, (x, y, hh - .02), r2.uniform(0, 6), .8, 512, pick=['fern_02_' + 'abcd'[i // 4 % 4]], name='fer')
        else: gltf('anthurium_botany_01', 1700, (x, y, hh - .02), r2.uniform(0, 6), 1.0, 512, pick=['botany_01_' + 'abc'[i // 4 % 3]], name='ant')
def recentre():  # picked parts carry their catalogue offset; bring each back over its own origin
    update()
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.split('.')[0] in ('shr', 'cal', 'fer', 'ant', 'pach') and not o.get('rc'):
            c = np.array([v.co[:] for v in o.data.vertices]); low = c[c[:, 2] < c[:, 2].min() + .05].mean(0); o.data.transform(Matrix.Translation((-low[0], -low[1], -c[:, 2].min()))); o['rc'] = 1
plants(-5.1, -4.6, -.6, 2.6, 9); plants(-5.1, -4.6, -3.4, -1.0, 7); plants(4.75, 5.15, -2.6, -.3, 6)
box('pot', (3.95, 3.25, 0), (4.45, 3.75, .5), planter, .015); box('pots', (3.98, 3.28, .47), (4.42, 3.72, .485), soil); gltf('pachira_aquatica_01', 6500, (4.2, 3.5, .48), .4, .95, 512, pick=['01_bark_d', '01_leaves_d'], name='pach'); cols.append(((3.9, 3.2, 0), (4.5, 3.8, 1)))
box('pot2', (-3.9, -3.3, 0), (-3.45, -2.85, .45), planter, .015); box('pots2', (-3.87, -3.27, .42), (-3.48, -2.88, .435), soil); gltf('pachira_aquatica_01', 5200, (-3.67, -3.07, .43), 2., .8, 512, pick=['01_bark_c', '01_leaves_c'], name='pach'); recentre()
# string lights on slim poles
poles = [(-5.05, 3.8), (5.05, 3.8), (-5.05, Y0 + .1), (5.05, Y0 + .1)]
for x, y in poles[:2]: tube('pole', [(x, y, 0), (x, y, 2.95)], .022, black, 10)
runs = [((-5.05, 3.8, 2.9), (0, Y0 + .85, 2.98)), ((5.05, 3.8, 2.9), (0, Y0 + .85, 2.98)), ((-5.05, 3.8, 2.9), (-5.05, Y0 + .85, 2.98)), ((5.05, 3.8, 2.9), (5.05, Y0 + .85, 2.98))]
for a, b in runs:
    a, b = Vector(a), Vector(b); L = (b - a).length; n = int(L / .52)
    P = lambda t: a.lerp(b, t) - Vector((0, 0, .38 * 4 * t * (1 - t) * L / 9)); tube('wire', [P(i / 24) for i in range(25)], .005, black, 6)
    for i in range(1, n):
        p = P(i / n); lathe('sock', [(.012, 0), (.012, -.035)], black, p, 8); o = lathe('bulb', [(.004, -.115), (.022, -.100), (.030, -.078), (.022, -.050), (.012, -.035)], bulb, p, 10)
        if i % 2: light('POINT', p - Vector((0, 0, .09)), 4.2, 'lamp', (1, .80, .55), .03)
for x in (-3.4, 3.4): light('SPOT', (x, Y0 + .05, 1.73), 16, 'lamp', (1, .85, .65), .03); s = light('SPOT', (x, Y0 + .05, 2.12), 9, 'lamp', (1, .85, .65), .03); s.rotation_euler = (math.pi, 0, 0)
light('AREA', (0, Y0 - .4, 1.3), 22, 'lamp', (1, .82, .6), 3.4, (math.pi / 2, 0, 0), 2.0)
finish(h, 'city', OUT + '/city.hsc', [('sky', 90, 1.), ('lamp', 130, 0.), ('glow', 60, 1.)] if False else [('sky', 90, 1.), ('lamp', 140, 0.)], 1536 if Q >= .15 else 1024, ('glass_rail', 'glass_door'), hits, cols, Q, sky_world)
