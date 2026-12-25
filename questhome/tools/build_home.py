#!/usr/bin/env python3
"""The 8-pyeong (6.6 x 4.0 m) fully furnished studio. usage: build_home.py CACHE OUT_DIR [quality]
Blender axes: x right, y towards the window, z up."""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
import random
CACHE_, OUT = sys.argv[1], sys.argv[2]; Q = float(sys.argv[3]) if len(sys.argv) > 3 else 1
reset(CACHE_); random.seed(3)
HX, HY, H = 3.3, 2.0, 2.45
T = lambda n, t, tile, **k: mat(tex_src(CACHE_, n, t, tile, **k))
C = lambda n, c, rough=.6, metal=0., **k: mat(Src(n, color=(*c, 1), rough=rough, metal=metal, **k))
wall = T('wall', 'white_plaster_02', 2.4, mean=(.74, .71, .65), sat=.4, contrast=.35, size=512, nscale=.3)
ceil = C('ceil', (.86, .85, .82), .9)
floor = T('floor', 'laminate_floor_02', 1.9, mean=(.42, .30, .19), sat=.9, rough=.7, block=5)
tile_e = T('tile_e', 'granite_tile', 1.2, mean=(.36, .35, .33), sat=.5, size=512)
splash = T('splash', 'long_white_tiles', 1.2, mean=(.74, .73, .69), sat=.5, rough=.45, size=512)
marble = T('marble', 'marble_01', 1.6, mean=(.72, .70, .67), sat=.45, rough=.3, size=512, nscale=.25)
oak = T('oak', 'oak_veneer_01', 1.1, mean=(.47, .32, .19), rough=.75, size=512)
walnut = T('walnut', 'natural_walnut_veneer', 1.1, rough=.75, size=512)
linen = T('linen', 'rough_linen', .55, mean=(.60, .55, .47), sat=.4, contrast=.7, size=512)
sheet = T('sheet', 'cotton_jersey', .5, mean=(.78, .76, .72), sat=.3, contrast=.5, size=512, nscale=.5)
duvet = T('duvet', 'waffle_pique_cotton', .42, mean=(.30, .39, .44), sat=.2, contrast=.6, size=512)
sofaf = T('sofaf', 'hessian_230', .45, mean=(.44, .41, .36), sat=.35, contrast=.7, size=512)
cush = T('cush', 'terry_cloth', .4, mean=(.70, .30, .10), sat=.2, contrast=.7, size=512)
rugm = T('rug', 'curly_teddy_natural', .5, mean=(.62, .57, .49), sat=.5, size=512)
curt = T('curt', 'rough_linen', .5, mean=(.70, .66, .58), sat=.3, contrast=.6, size=512)
white = C('white', (.84, .84, .82), .42); matte = C('mattew', (.80, .79, .76), .65)
grey = C('greyp', (.30, .31, .33), .5); black = C('blackp', (.018, .019, .021), .35); steel = C('steel', (.66, .67, .69), .32, 1.); chrome = C('chrome', (.85, .86, .88), .12, 1.)
sage = C('sage', (.36, .43, .36), .55); glassk = C('cooktop', (.012, .012, .014), .08); brass = C('brass', (.83, .62, .32), .28, 1.)
frame = C('frame', (.88, .88, .87), .4); rubber = C('rubber', (.05, .05, .055), .8)
panelC = mat(Src('lampC_panel', color=(1, .93, .82, 1), emissive=2.6, rough=.6, flags=0))
panelD = mat(Src('lampC_down', color=(1, .90, .75, 1), emissive=3.4, rough=.6))
shadeM = mat(Src('lampM_shade', color=(1, .93, .84, 1), emissive=1.25, rough=.9))
stripM = mat(Src('lampM_strip', color=(1, 1, 1, 1), emissive=2.4, rough=.6))
fridgeL = mat(Src('fridgelit', color=(.80, .86, .90, 1), emissive=.55, rough=.5))
led = mat(Src('ledgreen', color=(.35, 1, .55, 1), emissive=1.4))
ledw = mat(Src('ledwhite', color=(.75, .9, 1, 1), emissive=1.1))
screen = mat(Src('screen', color=(.01, .01, .01, 1), flags=SCREEN | NOSHADOW))
glass = mat(Src('glass', color=(1, 1, 1, .55), rough=.03, flags=GLASS | NOLM | NOSHADOW))
glassd = mat(Src('glassdoor', color=(1, 1, 1, .9), rough=.05, flags=GLASS | NOLM | NOSHADOW))
HITS = []; COLS = []
def hit(n, lo, hi): HITS.append((n, lo, hi))
def col(lo, hi): COLS.append((lo, hi))

# ---- shell -----------------------------------------------------------------
W0, W1, Z0, Z1 = -2.55, 2.55, .06, 2.24        # window opening
box('floor', (-HX, -HY, -.05), (HX, HY, 0), floor, sub=0)
box('ceil', (-HX, -HY, H), (HX, HY, H + .05), ceil)
box('wl', (-HX - .1, -HY - .1, -.05), (-HX, HY + .1, H + .05), wall); box('wr', (HX, -HY - .1, -.05), (HX + .1, HY + .1, H + .05), wall)
box('wb', (-HX, -HY - .1, -.05), (HX, -HY, H + .05), wall)
D = .22
box('wf1', (-HX, HY, -.05), (W0, HY + D, H + .05), wall); box('wf2', (W1, HY, -.05), (HX, HY + D, H + .05), wall)
box('wf3', (W0, HY, Z1), (W1, HY + D, H + .05), wall); box('wf4', (W0, HY, -.05), (W1, HY + D, Z0), marble)
for lo, hi in [((-HX, -HY + 0, 0), (-3.1, -HY + .012, .07)), ((-2.2, -HY, 0), (HX, -HY + .012, .07)), ((-HX, -.86, 0), (-HX + .012, HY, .07)), ((HX - .012, -HY, 0), (HX, HY, .07)),
               ((-HX, HY - .012, 0), (W0, HY, .07)), ((W1, HY - .012, 0), (HX, HY, .07))]: box('skirt', lo, hi, white, .003)
for a, b in [((-HX, HY - .035, H - .035), (HX, HY, H)), ((-HX, -HY, H - .035), (HX, -HY + .035, H)), ((-HX, -HY, H - .035), (-HX + .035, HY, H)), ((HX - .035, -HY, H - .035), (HX, HY, H))]: box('cove', a, b, white, .008)
# entrance tiles and threshold
box('entry', (-HX, -HY, 0), (-2.12, -.98, .004), tile_e); box('thr', (-HX, -.985, 0), (-2.12, -.955, .02), oak, .004); box('thr2', (-2.125, -HY, 0), (-2.095, -.955, .02), oak, .004)
# sliding window: outer frame, three sashes
f = .055
for lo, hi in [((W0, HY + .06, Z0), (W0 + f, HY + .18, Z1)), ((W1 - f, HY + .06, Z0), (W1, HY + .18, Z1)), ((W0, HY + .06, Z1 - f), (W1, HY + .18, Z1)), ((W0, HY + .06, Z0), (W1, HY + .18, Z0 + f))]: box('wfr', lo, hi, frame, .006)
sx = [W0 + f, -.86, .86, W1 - f]
for i in range(3):
    a, b = sx[i] - (.03 if i else 0), sx[i + 1] + (.03 if i < 2 else 0); y = HY + (.075 if i == 1 else .125); s = .05
    for lo, hi in [((a, y, Z0 + f), (a + s, y + .035, Z1 - f)), ((b - s, y, Z0 + f), (b, y + .035, Z1 - f)), ((a + s, y, Z1 - f - s), (b - s, y + .035, Z1 - f)), ((a + s, y, Z0 + f), (b - s, y + .035, Z0 + f + s * 1.3))]: box('sash', lo, hi, frame, .005)
    box('glass_win%d' % i, (a + s, y + .016, Z0 + f + s), (b - s, y + .019, Z1 - f - s), glass, group='glass_win%d' % i)
box('handle', (-.80, HY + .055, .95), (-.775, HY + .08, 1.15), steel, .006)
# doors
def door(lo, hi, m, axis):
    t = .045
    if axis == 'y':  # on the back wall
        box('dframe', (lo[0] - .05, -HY, 0), (lo[0], -HY + .03, hi[1] + .05), white, .004); box('dframe', (hi[0], -HY, 0), (hi[0] + .05, -HY + .03, hi[1] + .05), white, .004); box('dframe', (lo[0] - .05, -HY, hi[1]), (hi[0] + .05, -HY + .03, hi[1] + .05), white, .004)
        box('door', (lo[0], -HY - .01, 0), (hi[0], -HY + .018, hi[1]), m, .003)
    else:
        box('dframe', (-HX, lo[0] - .05, 0), (-HX + .03, lo[0], hi[1] + .05), white, .004); box('dframe', (-HX, hi[0], 0), (-HX + .03, hi[0] + .05, hi[1] + .05), white, .004); box('dframe', (-HX, lo[0] - .05, hi[1]), (-HX + .03, hi[0] + .05, hi[1] + .05), white, .004)
        box('door', (-HX - .01, lo[0], 0), (-HX + .018, hi[0], hi[1]), m, .003)
door((-3.12, 0), (-2.24, 2.05), grey, 'y')
box('lockp', (-2.36, -HY + .018, .92), (-2.29, -HY + .045, 1.22), black, .01); box('lockh', (-2.42, -HY + .05, 1.0), (-2.29, -HY + .07, 1.03), steel, .008)
door((-1.86, 0), (-1.10, 2.02), oak, 'x')
box('dh', (-HX + .02, -1.20, 1.0), (-HX + .06, -1.18, 1.02), steel, .004); box('dh', (-HX + .05, -1.32, .995), (-HX + .07, -1.18, 1.02), steel, .008)
box('intercom', (-1.98, -HY, 1.38), (-1.80, -HY + .025, 1.52), white, .006, group='x'); box('intercoms', (-1.965, -HY + .025, 1.40), (-1.865, -HY + .027, 1.50), black)

# ---- entrance: shoe cabinet + wardrobe --------------------------------------
box('shoe', (-2.09, -HY, .16), (-1.74, -HY + .34, 1.06), matte, .004)
box('shoebase', (-2.06, -HY, .0), (-1.77, -HY + .28, .16), black)
box('shoetop', (-2.10, -HY, 1.06), (-1.73, -HY + .35, 1.085), oak, .004)
box('shoeline', (-1.918, -HY + .335, .18), (-1.912, -HY + .3415, 1.04), grey)
wx0, wx1 = -1.70, -.62
box('wardb', (wx0, -HY, 0), (wx1, -HY + .52, .07), grey)
box('ward', (wx0, -HY, .07), (wx1, -HY + .56, 2.32), matte, .003)
box('wardt', (wx0, -HY, 2.32), (wx1, -HY + .55, H), white)
for i in range(2):
    a = wx0 + .006 + i * (wx1 - wx0) / 2; box('wdoor', (a, -HY + .56, .085), (a + (wx1 - wx0) / 2 - .012, -HY + .58, 2.305), matte, .003)
for s in (-1, 1): box('wh', (-1.16 + s * .035 - .008, -HY + .58, .95), (-1.16 + s * .035 + .008, -HY + .605, 1.35), brass, .005)
col((wx0, -HY, 0), (wx1, -HY + .6, 1)); col((-2.09, -HY, 0), (-1.74, -HY + .35, 1))

# ---- kitchen -----------------------------------------------------------------
kx0, kx1, kd = -.58, 2.48, .60; ky = -HY + kd
box('kbase', (kx0, -HY, 0), (kx1, ky - .07, .10), black)
box('kbody', (kx0, -HY, .10), (kx1, ky - .02, .845), white)
box('ktop', (kx0 - .005, -HY, .845), (kx1, ky + .015, .875), marble, .005)
box('splash', (kx0, -HY, .875), (kx1, -HY + .012, 1.50), splash)
wash0, wash1 = .56, 1.16
edges = [kx0, -.12, .56, 1.16, 1.80, kx1]
for i in range(5):
    a, b = edges[i] + .004, edges[i + 1] - .004
    if i == 2: continue
    if i == 3:
        for z0, z1 in [(.112, .36), (.366, .61), (.616, .82)]:
            box('drawer', (a, ky - .02, z0), (b, ky, z1), sage, .003); box('dgr', (a + .05, ky - .001, z1 - .022), (b - .05, ky + .010, z1 - .010), brass, .003)
    else: box('kdoor', (a, ky - .02, .112), (b, ky, .82), sage, .003); box('kgr', (a + .05, ky - .001, .798), (b - .05, ky + .010, .81), brass, .003)
box('kend', (kx0 - .018, -HY, 0), (kx0, ky, .845), oak, .002)
# drum washer
box('wm', (wash0 + .003, -HY, .02), (wash1 - .003, ky - .005, .842), white, .006)
box('wmp', (wash0 + .012, ky - .006, .735), (wash1 - .012, ky + .003, .832), white, .003); box('wmdisp', (.90, ky + .003, .755), (1.10, ky + .005, .812), black); lathe('wmknob', [(.026, 0), (.026, .018), (.022, .022)], steel, (.80, ky + .003, .784)).rotation_euler = (-math.pi / 2, 0, 0)
for i in range(4): box('wmd', (.92 + i * .035, ky + .005, .775), (.935 + i * .035, ky + .006, .79), ledw)
wc = Vector((.86, ky, .41))
def ringY(name, prof, m, c, seg=40, group='static'):
    o = lathe(name, prof, m, c, seg, group, cap=False); o.rotation_euler = (math.pi / 2, 0, math.pi); return o
ringY('wmring', [(.235, -.004), (.235, .022), (.225, .034), (.185, .034), (.170, .020), (.165, -.06)], chrome, wc)
ringY('wmdrum', [(.165, -.06), (.200, -.07), (.215, -.10), (.215, -.40), (.02, -.42), (0, -.42)], steel, wc)
for k in range(3):
    a = k * 2 * math.pi / 3; b = box('drumfin', (-.018, -.13, .165), (.018, .13, .212), steel, .008, group='drum'); b.location = wc + Vector((0, -.24, 0)); b.rotation_euler = (0, a, 0)
    b.data.transform(Matrix.Translation((0, 0, .188)))
random.seed(5)
for k in range(5):  # tumbling laundry
    a = k * 1.25; cc = [(.62, .2, .15), (.8, .8, .78), (.2, .35, .55), (.85, .7, .3), (.5, .55, .5)][k]
    o = lathe('cloth', [(.0, -.05), (.05, -.045), (.075, 0), (.05, .045), (0, .05)], C('cloth%d' % k, cc, .95), wc + Vector((math.sin(a) * .115, -.17 - .03 * k, math.cos(a) * .115)), 12, 'drum'); o.scale = (1.1, 1.5, .8); o.rotation_euler = (k, k * 2, 0)
gw = lathe('glass_wash', [(0, .036), (.10, .030), (.17, .012)], glassd, wc, 32, 'glass_wash', cap=False); gw.rotation_euler = (math.pi / 2, 0, math.pi)
hit('washer', (wash0, ky - .1, .05), (wash1, ky + .06, .84))
# sink, tap, induction, hood
box('sinkrim', (1.28, -HY + .10, .872), (1.82, -HY + .50, .879), steel, .003)
box('sinkbowl', (1.31, -HY + .13, .8785), (1.79, -HY + .47, .8800), C('sinkin', (.30, .31, .32), .35, 1.))
tube('tap', [(1.55, -HY + .07, .875), (1.55, -HY + .07, 1.13), (1.55, -HY + .085, 1.165), (1.55, -HY + .12, 1.18), (1.55, -HY + .20, 1.18), (1.55, -HY + .235, 1.165), (1.55, -HY + .245, 1.11)], .012, chrome, 12)
box('taph', (1.565, -HY + .062, .94), (1.62, -HY + .078, .952), chrome, .004)
box('hob', (-.04, -HY + .08, .874), (.52, -HY + .52, .882), glassk, .003)
for cx, cy, r in [(.10, -HY + .20, .075), (.10, -HY + .39, .06), (.37, -HY + .30, .10)]:
    ringY('hobr', [(r, 0), (r + .0025, 0)], ledw, (cx, cy, .8826)).rotation_euler = (0, 0, 0)
box('up', (kx0, -HY, 1.50), (-.04, -HY + .33, 2.30), matte, .003); box('up2', (.52, -HY, 1.50), (kx1, -HY + .33, 2.30), matte, .003)
for a, b in [(kx0, -.04), (.52, 1.01), (1.01, 1.50), (1.50, 1.99), (1.99, kx1)]: box('updoor', (a + .003, -HY + .33, 1.503), (b - .003, -HY + .348, 2.297), matte, .003)
box('hoodup', (-.04, -HY, 1.72), (.52, -HY + .33, 2.30), matte, .003); box('hood', (-.04, -HY, 1.56), (.52, -HY + .46, 1.72), steel, .008); box('hoodl', (.10, -HY + .32, 1.556), (.38, -HY + .38, 1.561), panelD)
box('uptop', (kx0, -HY, 2.30), (kx1, -HY + .33, H), white)
box('strip', (.54, -HY + .30, 1.492), (2.46, -HY + .312, 1.500), stripM); box('strip', (-.57, -HY + .30, 1.492), (-.05, -HY + .312, 1.500), stripM)
col((kx0 - .02, -HY, 0), (kx1, ky + .02, 1))
# microwave on the counter
box('mw', (2.0, -HY + .10, .876), (2.45, -HY + .42, 1.13), black, .008); box('mwd', (2.01, -HY + .42, .886), (2.33, -HY + .432, 1.12), glassk, .004); box('mwh', (2.312, -HY + .432, .91), (2.322, -HY + .452, 1.10), steel, .004); box('mwt', (2.355, -HY + .421, 1.07), (2.43, -HY + .423, 1.105), ledw)
# fridge (door swings, inside is lit)
fx0, fx1, fy = 2.52, 3.27, -HY + .70
box('fbody_l', (fx0, -HY + .02, .03), (fx0 + .035, fy - .07, 1.83), matte, .004); box('fbody_r', (fx1 - .035, -HY + .02, .03), (fx1, fy - .07, 1.83), matte, .004)
box('fbody_t', (fx0, -HY + .02, 1.79), (fx1, fy - .07, 1.83), matte, .004); box('fbody_b', (fx0, -HY + .02, .03), (fx1, fy - .07, .60), matte, .004)
box('fin', (fx0 + .035, -HY + .05, .60), (fx1 - .035, -HY + .06, 1.79), fridgeL); box('finl', (fx0 + .035, -HY + .06, .60), (fx0 + .04, fy - .075, 1.79), fridgeL); box('finr', (fx1 - .04, -HY + .06, .60), (fx1 - .035, fy - .075, 1.79), fridgeL)
box('fint', (fx0 + .035, -HY + .06, 1.785), (fx1 - .035, fy - .075, 1.79), fridgeL); box('finb', (fx0 + .035, -HY + .06, .60), (fx1 - .035, fy - .075, .605), fridgeL)
for z in (.88, 1.16, 1.44): box('fshelf', (fx0 + .04, -HY + .06, z), (fx1 - .04, fy - .12, z + .008), fridgeL)
fc = [(.75, .1, .08), (.12, .4, .2), (.9, .75, .2), (.85, .85, .82), (.2, .3, .6), (.8, .4, .15)]
for i, z in enumerate((.608, .608, .608, .888, .888, .888, .888, 1.168, 1.168, 1.168, 1.448, 1.448)):
    x = fx0 + .11 + (i * 37 % 11) * .052; y = -HY + .30 + (i % 3) * .05; r = .028 + .012 * (i % 3); h = .11 + .04 * (i % 4)
    m = mat(Src('food%d' % (i % 6), color=(*fc[i % 6], 1), rough=.35, emissive=.22))
    if i % 2: lathe('fitem', [(r, 0), (r, h * .7), (r * .45, h * .86), (r * .45, h)], m, (x, y, z), 16)
    else: box('fitem', (x - r * 1.5, y - .05, z), (x + r * 1.5, y + .05, z + h * .7), m, .01)
box('fdoor', (fx0, fy - .065, .615), (fx1, fy, 1.83), sage, .008, group='fridgedoor'); box('fdoori', (fx0 + .03, fy - .075, .64), (fx1 - .03, fy - .064, 1.80), white, .004, group='fridgedoor')
box('fdh', (fx0 + .018, fy + .0, .70), (fx0 + .034, fy + .022, 1.10), brass, .005, group='fridgedoor')
for z in (.75, 1.1, 1.45): box('fdb', (fx0 + .06, fy - .15, z), (fx1 - .06, fy - .075, z + .06), fridgeL, .004, group='fridgedoor')
box('ffreez', (fx0, fy - .065, .04), (fx1, fy, .605), sage, .008); box('ffh', (fx0 + .06, fy, .57), (fx1 - .06, fy + .014, .584), brass, .004)
box('ftop', (fx0 - .02, -HY, 1.86), (HX, -HY + .56, 2.30), matte, .003); box('ftop2', (fx0 - .02, -HY, 2.30), (HX, -HY + .55, H), white)
hit('fridge', (fx0, fy - .3, .05), (fx1, fy + .05, 1.85)); col((fx0, -HY, 0), (HX, fy + .02, 1))

# ---- bed ---------------------------------------------------------------------
bx0, bx1, by0, by1 = -3.26, -1.22, .33, 1.80
box('bedfr', (bx0, by0, .10), (bx1, by1, .30), oak, .02); box('bedleg', (bx0 + .1, by0 + .08, 0), (bx1 - .1, by1 - .08, .10), black)
box('headb', (-3.285, by0 - .03, .10), (-3.21, by1 + .03, .98), linen, .03, 4)
for k in range(1, 4): box('hbline', (-3.212, by0 + k * .3675 - .004, .32), (-3.2045, by0 + k * .3675 + .004, .96), oak)
def puff(name, lo, hi, m, r=.09, amp=.012, seed=0, n=26, group='static', sag=0., power=.38):
    """soft cushion: superellipsoid with broad noise and a pinched seam"""
    c = (Vector(lo) + Vector(hi)) / 2; s = (Vector(hi) - Vector(lo)) / 2
    def sp(v, p): return math.copysign(abs(v) ** p, v)
    def fn(u, v):
        a = u * 2 * math.pi; b = (v - .5) * math.pi; cb, sb = math.cos(b), math.sin(b)
        x = sp(cb, power) * sp(math.cos(a), power); y = sp(cb, power) * sp(math.sin(a), power); z = sp(sb, .62)
        k = 1 + amp / max(s) * 6 * noise.noise(Vector((x * 1.6 + seed, y * 1.6, z)))
        w = noise.noise(Vector((x * s.x * 9 + seed * 3, y * s.y * 9, seed))) * amp
        return (c.x + x * s.x * k, c.y + y * s.y * k, c.z + z * s.z + w * (1 if z > 0 else .3) - sag * (1 - min(1, x * x + y * y)) * (z > 0))
    o = grid(name, fn, n * 2, n, m, group); boxuv(o.data, SRC[m.name].tile); return o
puff('matt', (bx0 + .05, by0 + .03, .28), (bx1 - .03, by1 - .03, .52), sheet, amp=.004, power=.16)
puff('pil1', (-3.17, by0 + .10, .50), (-2.76, by0 + .70, .67), sheet, amp=.016, seed=2, power=.5).rotation_euler = (0, 0, 0)
puff('pil2', (-3.17, by0 + .77, .50), (-2.76, by0 + 1.38, .67), sheet, amp=.016, seed=5, power=.5)
puff('pil3', (-2.93, by0 + .42, .56), (-2.66, by0 + .92, .80), cush, amp=.014, seed=8, power=.5, n=20)
# duvet: a cloth draped over the mattress by the simulator
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=84, y_segments=84, size=.5); me = bpy.data.meshes.new('duv'); bm.to_mesh(me); bm.free()
dv = link(me, 'duvet', duvet, (0, 0, 0)); L, Wd = 1.42, 2.02
for v in me.vertices: v.co = (v.co.x * L - 1.86, v.co.y * Wd + (by0 + by1) / 2, .60 + .012 * noise.noise(Vector((v.co.x * 9, v.co.y * 9, 1))))
uvl = me.uv_layers.new(name='UVMap')
for lp in me.loops: p = me.vertices[lp.vertex_index].co; uvl.data[lp.index].uv = (p.x / .42, p.y / .42)
colliders = [o for o in bpy.data.objects if o.name.split('.')[0] in ('matt', 'bedfr', 'floor')]
cb = box('simbox', (bx0 + .05, by0 + .03, .2), (bx1 - .03, by1 - .03, .515), white, .05, 4); colliders.append(cb)
for o in colliders: o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = .012; o.collision.cloth_friction = 12
cl = dv.modifiers.new('cl', 'CLOTH'); st = cl.settings; st.quality = 8; st.mass = .6; st.tension_stiffness = st.compression_stiffness = 12; st.shear_stiffness = 6; st.bending_stiffness = 6; st.air_damping = 2
cl.collision_settings.distance_min = .012; cl.collision_settings.use_self_collision = True; cl.collision_settings.self_distance_min = .008; cl.point_cache.frame_end = 45
for fr in range(1, 46): bpy.context.scene.frame_set(fr)
nm = bpy.data.meshes.new_from_object(dv.evaluated_get(bpy.context.evaluated_depsgraph_get())); dv.modifiers.clear(); dv.data = nm; bpy.data.objects.remove(cb)
for o in colliders[:-1]: o.modifiers.clear()
for v in nm.vertices: v.co.z = max(v.co.z, .012)
so = dv.modifiers.new('s', 'SOLIDIFY'); so.thickness = .045; so.offset = 1
nm = bpy.data.meshes.new_from_object(dv.evaluated_get(bpy.context.evaluated_depsgraph_get())); dv.modifiers.clear(); dv.data = nm; smooth(dv, 80)
def fold(u, v): y = by0 + .015 + v * (by1 - by0 - .03); a = u * math.pi; return (-2.60 + .13 * u + .012 * math.sin(v * 9), y, .575 + .035 * math.sin(a) + .008 * math.sin(v * 14 + 1))
grid('fold', fold, 12, 40, sheet)
col((bx0, by0, 0), (bx1 + .02, by1 + .1, 1))
# shelf and pictures above the bed
box('shelf', (-3.29, .55, 1.42), (-3.12, 1.58, 1.445), oak, .003)
gltf('potted_plant_04', 2500, (-3.2, 1.44, 1.445), size=256); gltf('ceramic_vase_03', 700, (-3.2, .68, 1.445), scale=.6, size=256)
gltf('book_encyclopedia_set_01', 5200, (-3.2, 1.02, 1.445), rot=math.pi / 2, scale=.75, size=512)
# air conditioner above the door side, vents
box('ac', (-3.29, .62, 2.02), (-3.08, 1.50, 2.31), white, .035, 4); box('acv', (-3.12, .68, 2.028), (-3.075, 1.44, 2.045), grey, .004); box('acl', (-3.082, 1.34, 2.12), (-3.078, 1.37, 2.127), led)
# bedside pendant
tube('pc', [(-2.98, .16, H), (-2.98, .16, 1.34)], .0035, black, 6)
lathe('pshade', [(.02, .16), (.05, .15), (.095, .07), (.10, 0), (.094, 0), (.088, .066), (.045, .142)], shadeM, (-2.98, .16, 1.18), 28, cap=False)

# ---- desk --------------------------------------------------------------------
dx0, dx1, dy0, dy1 = -3.28, -2.70, -.82, .10
box('desk', (dx0, dy0, .715), (dx1, dy1, .745), oak, .005)
for x in (dx0 + .04, dx1 - .04):
    for y in (dy0 + .04, dy1 - .04): box('dleg', (x - .015, y - .015, 0), (x + .015, y + .015, .715), black, .003)
box('dbar', (dx0 + .03, dy0 + .03, .67), (dx0 + .05, dy1 - .03, .715), black)
lathe('monst', [(.10, 0), (.10, .008), (.012, .012), (.012, .16)], black, (-3.14, -.38, .745), 28); box('mon', (-3.125, -.69, .87), (-3.10, -.07, 1.24), black, .006)
def wallpaper():
    y, x = np.mgrid[0:256, 0:448] / np.array([256, 448])[:, None, None]; im = np.zeros((256, 448, 3)); t = y[..., None]
    im[:] = (1 - t) * np.array([.16, .20, .48]) + t * np.array([.98, .58, .42])
    im += (np.hypot((x - .68) * 1.75, y - .55) < .10)[..., None] * np.array([.3, .3, .25])
    for i, (b0, c) in enumerate([(.62, (.50, .30, .46)), (.72, (.30, .20, .38)), (.84, (.13, .11, .24))]):
        r = b0 + .07 * np.sin(x * 9 + i * 2) + .03 * np.sin(x * 23 + i * 5) + .012 * np.sin(x * 61 + i); im[y > r] = c
    return np.dstack([(np.clip(im, 0, 1) * 255).astype(np.uint8), np.full((256, 448), 255, np.uint8)])
wallp = mat(Src('wallpaperscr', wallpaper(), emissive=.8, rough=.4, size=256, block=5))
ms = grid('monscr', lambda u, v: (-3.099, -.68 + u * .60, .88 + v * .35), 1, 1, wallp, tile=1)
for i, uv in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]): ms.data.uv_layers['UVMap'].data[i].uv = uv
box('kb', (-2.93, -.57, .745), (-2.80, -.19, .760), white, .004)
for r in range(5):
    for q in range(14): box('key', (-2.924 + r * .0245, -.562 + q * .0262, .759), (-2.902 + r * .0245, -.539 + q * .0262, .764), matte if (r + q) % 9 else sage)
puff('mouse', (-2.92, -.72, .748), (-2.82, -.66, .782), white, amp=.0, n=10, power=.7)
gltf('desk_lamp_arm_01', 3800, (-3.17, -.02, .745), rot=2.4, scale=.8, size=256)
gltf('ceramic_vase_02', 500, (-3.17, -.72, .745), scale=.28, size=256)
box('mousep', (-2.98, -.78, .745), (-2.76, -.60, .748), rubber, .001); lathe('mug', [(.036, 0), (.04, .005), (.04, .09), (.036, .09), (.035, .012), (0, .01)], C('mug', (.75, .32, .2), .35), (-2.86, -.10, .745), 24, cap=False)
gltf('modern_arm_chair_01', 3200, (-2.42, -.36, 0), rot=math.pi / 2, scale=.80, size=512)
box('pin', (-3.297, -.66, 1.12), (-3.285, -.06, 1.62), linen, .004); box('pinf', (-3.299, -.675, 1.105), (-3.29, -.045, 1.635), oak)
for i, (y, z, w, h, c) in enumerate([(-.52, 1.44, .13, .10, (.85, .6, .3)), (-.34, 1.47, .10, .14, (.3, .5, .6)), (-.18, 1.42, .12, .12, (.8, .8, .75)), (-.48, 1.25, .12, .12, (.45, .6, .4)), (-.26, 1.24, .16, .11, (.8, .45, .4))]): box('memo', (-3.2845, y - w / 2, z - h / 2), (-3.283, y + w / 2, z + h / 2), C('memo%d' % i, c, .8), rotz=0)
col((dx0, dy0, 0), (dx1, dy1, 1)); col((-2.72, -.66, 0), (-2.1, -.06, 1))
gltf('wicker_basket_01', 1500, (-3.05, -.62, 0), scale=.75, size=256)

# ---- living ------------------------------------------------------------------
def rug(u, v): x, y = .15 + u * 2.15, -.35 + v * 2.0; e = min(u, v, 1 - u, 1 - v); return (x, y, .004 + .014 * min(1, e * 30) + .002 * noise.noise(Vector((x * 9, y * 9, 0))))
grid('rug', rug, 60, 56, rugm)
sx0, sx1, sy0, sy1 = -.22, .66, -.18, 1.46
box('sbase', (sx0 + .02, sy0 + .02, .12), (sx1 - .03, sy1 - .02, .30), sofaf, .03, 3)
for y in (sy0 + .10, sy1 - .10):
    for x in (sx0 + .08, sx1 - .10): lathe('sleg', [(.014, 0), (.022, .13)], walnut, (x, y, 0), 14)
puff('sback', (sx0 - .01, sy0 + .02, .22), (sx0 + .24, sy1 - .02, .80), sofaf, amp=.006, seed=1, power=.22)
for i, y in enumerate((sy0, sy1 - .17)): puff('sarm%d' % i, (sx0 + .01, y, .16), (sx1 - .02, y + .17, .60), sofaf, amp=.004, seed=3 + i, power=.24)
ym = (sy0 + sy1) / 2
for i, (a, b) in enumerate([(sy0 + .16, ym), (ym, sy1 - .16)]):
    puff('sseat%d' % i, (sx0 + .14, a, .27), (sx1 + .01, b, .47), sofaf, amp=.006, seed=6 + i, power=.2)
    p = puff('sbk%d' % i, (-.085, a + .01, -.21), (.085, b - .01, .21), sofaf, amp=.010, seed=9 + i, power=.3); p.location = (sx0 + .29, 0, .66); p.rotation_euler = (0, -.20, 0)
p = puff('scu', (-.06, -.21, -.21), (.06, .21, .21), cush, amp=.012, seed=14, power=.42); p.location = (sx0 + .44, sy0 + .40, .66); p.rotation_euler = (.10, -.34, .25)
p = puff('scu2', (-.055, -.19, -.19), (.055, .19, .19), linen, amp=.012, seed=17, power=.42); p.location = (sx0 + .45, sy1 - .42, .65); p.rotation_euler = (-.15, -.36, -.3)
col((sx0, sy0, 0), (sx1, sy1, 1))
tx, ty, tz = 1.42, .64, .38
lathe('ctop', [(0, tz - .028), (.36, tz - .028), (.385, tz - .018), (.385, tz - .006), (.378, tz), (0, tz)], oak, (tx, ty, 0), 56)
for k in range(3): a = k * 2 * math.pi / 3 + .4; tube('cleg', [(tx + math.cos(a) * .30, ty + math.sin(a) * .30, .012), (tx + math.cos(a) * .17, ty + math.sin(a) * .17, tz - .02)], .014, walnut, 10)
col((tx - .36, ty - .36, 0), (tx + .36, ty + .36, 1))
lathe('mug2', [(.036, 0), (.04, .005), (.04, .085), (.036, .085), (.035, .012), (0, .01)], C('mug2', (.18, .30, .36), .35), (tx + .06, ty + .20, tz), 24, cap=False); lathe('coffee', [(0, .07), (.036, .07)], C('coffeel', (.06, .025, .01), .1), (tx + .06, ty + .20, tz), 24, cap=False)
for i, (c, w, d, r) in enumerate([((.70, .66, .58), .21, .28, .2), ((.18, .28, .30), .19, .25, .45)]): box('mag', (tx - .10 - w / 2, ty - .06 - d / 2, tz + i * .018), (tx - .10 + w / 2, ty - .06 + d / 2, tz + .017 + i * .018), C('mag%d' % i, c, .5), .002, rotz=r)
gltf('potted_plant_04', 2200, (tx + .16, ty - .12, tz), scale=.7, size=256, name='succ2'); box('remote', (-.02, -.085, 0), (.02, .085, .016), black, .006, rotz=.7).location = (tx - .12, ty + .22, tz + .008)
# TV wall
gltf('modern_wooden_cabinet', 4200, (3.02, .62, 0), rot=-math.pi / 2, scale=.70, size=512)
update(); cbn = [o for o in bpy.data.objects if o.name.startswith('modern_wooden')][0]; cl_, ch_ = bounds(cbn); print('cabinet', cl_, ch_)
col((cl_.x, cl_.y, 0), (HX, ch_.y, 1)); cz = ch_.z
ty0, ty1, tz0, tz1 = -.10, 1.34, .98, 1.79
box('tvb', (3.235, ty0, tz0), (3.272, ty1, tz1), black, .006); box('tvm', (3.272, .4, 1.2), (3.3, .84, 1.6), black)
sc_ = grid('tv_screen', lambda u, v: (3.2345, ty1 - .008 - u * (ty1 - ty0 - .016), tz0 + .012 + v * (tz1 - tz0 - .020)), 1, 1, screen, 'tv_screen', tile=1, flip=False)
for i, uv in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]): sc_.data.uv_layers['UVMap'].data[i].uv = uv
for a, b in [((3.285, ty0 + .06, tz0 + .06), (3.293, ty1 - .06, tz0 + .07)), ((3.285, ty0 + .06, tz1 - .07), (3.293, ty1 - .06, tz1 - .06)), ((3.285, ty0 + .06, tz0 + .06), (3.293, ty0 + .07, tz1 - .06)), ((3.285, ty1 - .07, tz0 + .06), (3.293, ty1 - .06, tz1 - .06))]: box('tvstrip', a, b, stripM)
hit('tv', (3.2, ty0, tz0), (3.3, ty1, tz1))
box('sbar', (3.02, .26, cz), (3.10, .98, cz + .055), black, .012)
box('router', (3.03, -.06, cz), (3.13, .06, cz + .03), white, .006); box('rled', (3.029, -.02, cz + .012), (3.0295, -.01, cz + .017), led)
gltf('ceramic_vase_01', 900, (3.10, 1.36, cz), scale=.62, size=256)
gltf('standing_picture_frame_01', 700, (3.08, 1.12, cz), rot=-math.pi / 2 - .2, scale=.8, size=256)
gltf('potted_plant_01', 9000, (2.92, 1.68, 0), rot=.6, scale=.98, size=512)
col((2.65, 1.45, 0), (3.2, 2.0, 1))
gltf('potted_plant_02', 6500, (.15, 1.74, 0), rot=1., scale=.62, size=512)
# floor lamp beside the sofa
lx, ly = -.55, 1.72
lathe('flb', [(.14, 0), (.14, .015), (.02, .025), (.012, .03)], black, (lx, ly, 0), 32); lathe('flp', [(.011, .02), (.011, 1.36)], black, (lx, ly, 0), 12)
lathe('flsh', [(.20, 1.24), (.155, 1.55), (.150, 1.55), (.195, 1.24)], shadeM, (lx, ly, 0), 36, cap=False)
hit('mood', (lx - .22, ly - .2, 1.15), (lx + .22, ly + .2, 1.62)); hit('mood', (-3.1, .04, 1.14), (-2.86, .28, 1.4)); col((lx - .14, ly - .14, 0), (lx + .14, ly + .14, 1))
# pictures
def art(k):
    n = 256; y, x = np.mgrid[0:n, 0:n] / n; im = np.zeros((n, n, 3)) + np.array([.93, .89, .81]); b = lambda m, c: im.__setitem__(m, np.array(c))
    if k == 0: b(np.hypot(x - .5, y - .36) < .20, (.86, .42, .24)); b(y > .62 + .05 * np.sin(x * 7), (.34, .47, .46)); b(y > .76 + .06 * np.sin(x * 5 + 2), (.15, .25, .30))
    else: b((np.hypot(x - .38, y - .42) < .24), (.45, .55, .42)); b((np.hypot(x - .62, y - .58) < .20), (.90, .66, .36)); b(np.abs(np.hypot(x - .5, y - .5) - .36) < .012, (.25, .22, .20))
    im *= .97 + .03 * np.random.default_rng(k).random((n, n, 1)); return np.dstack([(np.clip(im, 0, 1) * 255).astype(np.uint8), np.full((n, n), 255, np.uint8)])
for k, (yy, zz, w, h_) in enumerate([(-.60, 1.50, .46, .62), (-1.02, 1.62, .26, .34)]):
    box('pf', (3.275, yy - w / 2 - .018, zz - h_ / 2 - .018), (3.3, yy + w / 2 + .018, zz + h_ / 2 + .018), oak, .004); am = mat(Src('art%d' % k, art(k), rough=.7, size=256, block=5))
    g = grid('art', lambda u, v: (3.2745, yy + w / 2 - u * w, zz - h_ / 2 + v * h_), 1, 1, am, tile=1)
    for i, uv in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]): g.data.uv_layers['UVMap'].data[i].uv = uv
# ---- curtains, rail ----------------------------------------------------------
box('rail', (-2.72, HY - .13, 2.34), (2.72, HY - .10, 2.365), white, .006)
def curtain(side):
    x0, x1 = (-2.62, .02) if side < 0 else (-.02, 2.62)
    def fn(u, v):
        x = x0 + (x1 - x0) * u; z = .025 + v * 2.31; k = 2 * math.pi * 17 * u; a = .038 * (1 - .25 * v)
        return (x + .011 * math.sin(k * 2 + v), HY - .115 + a * math.sin(k + .5 * math.sin(v * 3 + u * 9)) + .006 * math.sin(k * 3 + v * 5), z)
    n = 'curtainL' if side < 0 else 'curtainR'
    o = grid(n, fn, 240, 10, curt, n); return o
SRC['curt'].flags = 0
hit('curtain', (-2.75, HY - .2, .1), (-1.95, HY - .02, 2.3)); hit('curtain', (1.95, HY - .2, .1), (2.75, HY - .02, 2.3)); hit('curtain', (-1.95, HY - .2, 2.2), (1.95, HY - .05, 2.42))
curtains = [curtain(-1), curtain(1)]
# ---- ceiling light, switches, small stuff ------------------------------------
box('cl', (-.35, -.05, H - .055), (.95, .60, H - .005), white, .02, 3); box('clp', (-.32, -.02, H - .060), (.92, .57, H - .054), panelC, .004)
hit('ceiling', (-.4, -.1, H - .1), (1.0, .65, H)); hit('ceiling', (-.60, -HY + .55, 1.1), (-.52, -HY + .66, 1.3))
for x in (-2.7, .9, 2.0): lathe('down', [(.045, -.004), (.036, -.004)], white, (x, -1.05, H), 24, cap=False); lathe('downl', [(.0, -.003), (.036, -.003)], panelD, (x, -1.05, H), 24, cap=False)
box('sw', (-2.02, -HY, 1.14), (-1.94, -HY + .010, 1.26), white, .003)
lathe('smoke', [(.05, -.03), (.052, 0)], white, (-1.6, .9, H), 28); box('outl', (-HX, .16, .28), (-HX + .009, .28, .36), white, .003); box('outl', (HX - .009, -.45, .28), (HX, -.33, .36), white, .003); box('outl', (.62, -HY + .012, 1.1), (.76, -HY + .02, 1.18), white, .003)
# kitchen things
gltf('vintage_electric_kettle', 2600, (-.32, -HY + .30, .875), rot=.6, scale=.9, size=256); gltf('pot_enamel_01', 2200, (.37, -HY + .30, .883), rot=.4, scale=.75, size=256)
gltf('wooden_cutting_board', 600, (1.98, -HY + .06, .885), rot=0, scale=.9, size=256).rotation_euler = (math.radians(80), 0, 0)
gltf('wooden_bowl_01', 1000, (1.02, -HY + .30, .875), scale=.95, size=256)
for i, (a, b) in enumerate([(0, 0), (.055, .03), (-.05, .035), (.0, -.055)]): gltf('food_apple_01' if i % 2 == 0 else 'food_lime_01', 420, (1.02 + a, -HY + .30 + b, .905 + (.03 if i == 0 else 0)), rot=i, size=256)
lathe('soap', [(.028, 0), (.028, .11), (.012, .13), (.010, .16)], sage, (1.88, -HY + .10, .876), 20)
for i, c in enumerate([(.55, .25, .12), (.35, .4, .2), (.7, .6, .35)]): lathe('spice', [(.022, 0), (.022, .07), (.018, .078), (.018, .095)], C('spice%d' % i, c, .4), (.64 + i * .06, -HY + .07, .876), 16)
gltf('alarm_clock_01', 1500, (-2.05 + .12, -HY + .17, 1.085), rot=math.pi + .3, scale=.9, size=256) if True else None
gltf('wooden_stool_01', 1500, (-.12, -1.12, 0), scale=.62, size=256) if False else None

# ==================================================================== split + unwrap
update()
SPECIAL = {'glass_win0', 'glass_win1', 'glass_win2', 'glass_wash', 'tv_screen', 'curtainL', 'curtainR'}
GROUPS = ['static', 'x', 'fridgedoor', 'drum']
objs = [o for o in bpy.data.objects if o.type == 'MESH']
CUR = [o.name for o in curtains]; static = [o for o in objs if o['group'] in GROUPS]; props = [o for o in objs if o['group'] == 'prop']; special = [o for o in objs if o['group'] in SPECIAL]
for o in static:
    at = o.data.attributes.new('grp', 'INT', 'FACE'); at.data.foreach_set('value', [GROUPS.index(o['group'])] * len(o.data.polygons))
    if o.data.users > 1: o.data = o.data.copy()
pm = C('proxym', (.5, .5, .5))
px = proxies(props + curtains, pm); pxinfo = []
for i, p in enumerate(px):
    lo, hi = bounds(p); pxinfo.append((p['prop'], np.array(lo), np.array(hi)))
    p.data.attributes.new('grp', 'INT', 'FACE').data.foreach_set('value', [i] * len(p.data.polygons))
room = join(static, 'room'); pjo = join(px, 'proxy')
for v in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(pjo, v, False)
def multi_unwrap(obs):
    for o in obs: o.data.uv_layers.active = o.data.uv_layers.get('lm') or o.data.uv_layers.new(name='lm')
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0., area_weight=0., correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', margin_method='ADD', margin=.0011, shape_method='AABB')
    bpy.ops.object.mode_set(mode='OBJECT')
    mx = 0; arr = []
    for o in obs: l = o.data.uv_layers['lm']; a = np.empty(len(o.data.loops) * 2); l.uv.foreach_get('vector', a); arr.append(a); mx = max(mx, a.max()); print(o.name, 'lm', a.min(), a.max())
    if mx > 1:
        for o, a in zip(obs, arr): o.data.uv_layers['lm'].uv.foreach_set('vector', a / (mx * 1.0005))
t0 = time.time(); multi_unwrap([room, pjo]); print('unwrap', time.time() - t0, 'room tris', sum(len(p.vertices) - 2 for p in room.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/../home_work.blend') if False else None

# ==================================================================== lights + bake
sc = cycles(1); w = sc.world; nt = w.node_tree; bg = nt.nodes['Background']
geo = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeMapRange')
nt.links.new(geo.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs['Value']); ramp.inputs['From Min'].default_value = -.15; ramp.inputs['From Max'].default_value = .1; ramp.inputs['To Min'].default_value = .35; ramp.inputs['To Max'].default_value = 1.
nt.links.new(ramp.outputs[0], bg.inputs['Color'])
def light(kind, loc, energy, color=(1, 1, 1), size=.1, rot=(0, 0, 0), sy=None, set_=''):
    l = bpy.data.lights.new('l', kind); l.energy = energy; l.color = color; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o['set'] = set_
    if kind == 'AREA': l.size = size; l.shape = 'RECTANGLE' if sy else 'SQUARE'; l.size_y = sy or size
    if kind in ('POINT', 'SPOT'): l.shadow_soft_size = size
    if kind == 'SPOT': l.spot_size = math.radians(105); l.spot_blend = .8
    return o
po = light('AREA', ((W0 + W1) / 2, HY + .2, (Z0 + Z1) / 2), 1, size=W1 - W0, sy=Z1 - Z0, rot=(-math.pi / 2, 0, 0), set_='sky'); po.data.cycles.is_portal = True
light('AREA', (.3, .275, H - .064), 48, size=1.2, sy=.56, set_='c')
for x in (-2.7, .9, 2.0): light('SPOT', (x, -1.05, H - .02), 26, size=.03, set_='c')
light('AREA', (.24, -HY + .35, 1.553), 2.2, size=.26, sy=.05, set_='c')
light('POINT', (lx, ly, 1.40), 17, size=.11, set_='m'); light('POINT', (-2.98, .16, 1.23), 5.5, size=.05, set_='m')
light('AREA', (1.5, -HY + .30, 1.488), 7, size=1.9, sy=.02, set_='m'); light('AREA', (-.31, -HY + .30, 1.488), 1.9, size=.5, sy=.02, set_='m')
for z, r in ((tz0 + .05, 0), (tz1 - .05, math.pi)): light('AREA', (3.288, .62, z), 3.2, size=.012, sy=1.3, rot=(0, -math.pi / 2 if False else r, 0), set_='m')
sunel = math.radians(24); sd = Vector((-.22, math.cos(sunel), math.sin(sunel)))   # direction towards the sun
s_ = light('SUN', (0, 5, 5), math.pi, rot=(0, 0, 0), set_='s'); s_.rotation_euler = sd.to_track_quat('Z', 'Y').to_euler(); s_.data.angle = .02
# paper shades let light through during the bake
for o in special: o.hide_render = True
SIZE = 2048 if Q >= .15 else 1024
if 'shade' : pass
sets = [('sky', 'sky', 150), ('c', 'c', 110), ('m', 'm', 130), ('s', 's', 200)]
only = os.environ.get('BAKE_SET'); res = {}
NP = OUT + '/../lm_%s.npy' if False else os.environ.get('LM_DIR', '/tmp') + '/home_lm_%s.npy'
shade_objs = room.data.materials.find('lampM_shade')
mshade = bpy.data.materials['lampM_shade']; b = mshade.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value = 0
tl_ = mshade.node_tree.nodes.new('ShaderNodeBsdfTranslucent'); tl_.inputs[0].default_value = (.95, .88, .78, 1); mx_ = mshade.node_tree.nodes.new('ShaderNodeMixShader'); mx_.inputs[0].default_value = .6
out_ = mshade.node_tree.nodes['Material Output']; mshade.node_tree.links.new(b.outputs[0], mx_.inputs[1]); mshade.node_tree.links.new(tl_.outputs[0], mx_.inputs[2]); mshade.node_tree.links.new(mx_.outputs[0], out_.inputs['Surface'])
for i, (n, key, smp) in enumerate(sets):
    if only and n not in only.split(','): continue
    if os.environ.get('REUSE_LM') and os.path.exists(NP % n): continue
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.hide_render = o['set'] != key
    bg.inputs['Strength'].default_value = 1. if n == 'sky' else 0.
    sc.cycles.samples = max(4, int(smp * Q)); t0 = time.time()
    a = bake_set(room, SIZE, n == 's'); b_ = bake_set(pjo, SIZE, n == 's'); k = b_[..., 3] > .5; k &= ~(a[..., 3] > .5); a[k] = b_[k]
    np.save(NP % n, a.astype(np.float32)); print('bake', n, round(time.time() - t0), 's mean', a[a[..., 3] > .5][:, :3].mean(0), flush=True)
if only: sys.exit(0)

# ==================================================================== export
h = Hsc(); lms = fill_dark([np.load(NP % n) for n, _, _ in sets])
for i, a in enumerate(lms): h.texture('lm%d' % i, lm_image(denoise(a)), False, 5, maxl=4)
c = corners(room)
for g, nm in enumerate(GROUPS):
    s = c['grp'] == g
    if s.any(): emit(h, {'static': 'room', 'x': 'roomx', 'fridgedoor': 'fridgedoor', 'drum': 'drum'}[nm], room, c, s)
# proxies -> lookup tables -> props
ar = np.empty(len(pjo.data.loops) * 2); pjo.data.uv_layers['lm'].uv.foreach_get('vector', ar); ar = ar.reshape(-1, 2)
grp = np.empty(len(pjo.data.polygons), int); pjo.data.attributes['grp'].data.foreach_get('value', grp)
for i, (nm, lo, hi) in enumerate(pxinfo):
    if nm.startswith('food_'): i = [j for j, q in enumerate(pxinfo) if q[0].startswith('wooden_bowl')][0]; lo, hi = pxinfo[i][1:]
    tab = [None] * 6; o = bpy.data.objects[nm]; acc = {k: ([], []) for k in range(6)}
    for pi in np.where(grp == i)[0]:
        p = pjo.data.polygons[pi]; n = np.array(p.normal); a = np.abs(n).argmax(); k = a * 2 + (n[a] > 0); u, v = [q for q in range(3) if q != a]
        for li in p.loop_indices:
            co = np.array(pjo.data.vertices[pjo.data.loops[li].vertex_index].co); t = (co - lo) / (hi - lo); acc[k][0].append((1, t[u], t[v])); acc[k][1].append(ar[li])
    for k in range(6): X = np.linalg.lstsq(np.array(acc[k][0]), np.array(acc[k][1]), rcond=None)[0]; tab[k] = X
    o2 = o; bpy.ops.object.select_all(action='DESELECT'); o2.select_set(True); bpy.context.view_layer.objects.active = o2; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    proxy_uv(o2, (lo, hi, tab), 2 if nm in CUR else 5 if nm.startswith('food_') else None, ((.55, .9) if nm == CUR[1] else (.1, .45), (.06, .94), (.25, .94)) if nm in CUR else ((.06, .94),) * 3); ao = vertex_ao(o2, 28, .25 if nm not in CUR else .08, None)
    if nm in CUR: ao = np.maximum(ao, .6)
    emit(h, nm.split('.')[0], o2, corners(o2, ao=ao))
for o in special:
    if o['group'].startswith('curtain'): continue
    apply_xf(o); emit(h, o['group'], o, corners(o))
def gl(lo, hi): return (lo[0], lo[2], -hi[1]), (hi[0], hi[2], -lo[1])
for i, (n, lo, hi) in enumerate(HITS): a, b = gl(lo, hi); h.node('hit_%s.%d' % (n, i), -1, None, a, b)
for i, (lo, hi) in enumerate(COLS): a, b = gl(lo, hi); h.node('col%d' % i, -1, None, a, b)
a, b = gl((fx1 - .01, fy - .04, 0), (fx1 + .01, fy - .02, 1)); h.node('piv_fridge', -1, None, a, b)
a, b = gl(wc + Vector((-.01, -.25, -.01)), wc + Vector((.01, -.23, .01))); h.node('piv_drum', -1, None, a, b)
h.write(OUT + '/home.hsc')
