"""Things the game places at run time: chests, star seeds, race rings, lanterns, embers' brazier, kites to find.  python props.py <work dir>"""
import json
import sys
import numpy as np
from kit import *
import arch as A
from export import Scene, light, finish

GOLD, RED, NAVY, TEAL, CREAM = '#eebf4c', '#d8432f', '#2f55a8', '#3f9a78', '#f7f0de'


def chest(tier=0, lid=False):
    """Korean chest with rounded lid; tier 0 plain wood, 1 red lacquer with brass, 2 black lacquer with mother of pearl"""
    K = Kit()
    body, trim, pan = (('#b98352', '#8a8f9c', '#cf9c66'), ('#a5382c', GOLD, '#c04a38'), ('#2a2c3f', '#f6d27a', '#363a55'))[tier]
    W, D, H = .92, .56, .42
    if not lid:
        for x in (-1, 1):
            for z in (-1, 1):
                K.add(bx(.09, .10, .09, x * (W / 2 - .05), 0, z * (D / 2 - .05), .015), PLANK, body, 20)
        K.add(bx(W, H, D, 0, .08, 0, .022), PLANK, body, 20)
        K.add(bx(W - .16, H - .14, D + .012, 0, .15, 0, .006), PLANK, pan, 20)
        for x in (-1, 1):                                             # corner irons
            for y in (.085, .08 + H - .10):
                K.add(bx(.12, .10, D + .03, x * (W / 2 - .052), y, 0, .01), WHITE, trim, 20)
            K.add(bx(.018, .30, .30, x * (W / 2 + .004), .14, 0, .006), WHITE, trim, 20)
        K.add(bx(W + .012, .045, D + .012, 0, .08 + H - .045, 0, .008), WHITE, trim, 20)
        c = cyl(.085, .085, .022, 14, 0, 0, 0)
        K.add(c, WHITE, trim, 30, xf=T(0, .36, D / 2 + .012, 0, 1, 90))
        K.add(bx(.03, .06, .012, 0, .325, D / 2 + .030, .004), WHITE, '#2a2430', 20)
        if tier == 2:                                                 # inlaid lotus and clouds
            for x in (-.26, .26):
                for k in range(8):
                    a = k * np.pi / 4
                    q = np.array([(0, 0), (.045, .017), (.085, 0), (.045, -.017)])
                    p = np.array([(x + np.cos(a) * u - np.sin(a) * w, .30 + np.sin(a) * u + np.cos(a) * w, D / 2 + .0085) for u, w in q])
                    K.add((p, np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)])), WHITE, ('#c9f1ef', '#f3d3ee')[k % 2], 0, glow=False)
        return K
    # lid, hinged at the back edge: origin on the hinge line
    n = 9
    t = np.linspace(0, np.pi, n)
    ring = lambda w, r: [np.array([(sx * w / 2, np.sin(a) * r * .46, -np.cos(a) * r + D / 2) for a in t]) for sx in (-1, 1)]
    a_, b_ = ring(W, D / 2)
    K.add(sheet(np.array([a_, b_])), PLANK, body, 50, uv='box')
    for s, q in ((-1, a_), (1, b_)):
        v = np.vstack([[q.mean(0)], q])
        f = np.array([(0, i, i + 1) for i in range(1, n)] + [(0, n, 1)])
        K.add((v, f if s > 0 else f[:, ::-1]), PLANK, body, 20)
        K.add((v, f if s < 0 else f[:, ::-1]), PLANK, body, 20)
    for x in (-W / 2 + .055, 0, W / 2 - .055):
        w = .10 if x else .14
        o = np.array([[(x + sx * w / 2, np.sin(a) * (D / 2 + .012) * .47, -np.cos(a) * (D / 2 + .012) + D / 2) for a in t] for sx in (-1, 1)])
        K.add(sheet(o), WHITE, trim, 50)
    K.add(bx(W + .012, .04, D + .012, 0, -.005, D / 2, .008), WHITE, trim, 20)
    K.add(bx(.12, .13, .03, 0, -.085, D + .012, .01), WHITE, trim, 20)
    return K


def star(r=.17, th=.075):
    """rounded five-pointed star seed"""
    K = Kit()
    n = 40
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    R = r * (.60 + .40 * (np.cos(a * 5) * .5 + .5) ** 1.3)
    prof = [(0, 1.), (.45, .92), (.80, .62), (1., 0), (.80, -.62), (.45, -.92), (0, -1.)]
    P = np.array([np.stack([np.sin(a) * R * k, np.cos(a) * R * k, np.full(n, y * th)], 1) for k, y in prof])
    v = P.reshape(-1, 3)
    f = np.array([t for i in range(len(prof) - 1) for j in range(n) for t in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))])
    K.add((v, f[:, ::-1]), WHITE, np.where((np.arange(len(v)) // n == 3)[:, None], hexc('#ffd257'), hexc('#fff0a8')), 180, glow=True)
    for s in (-1, 1):
        K.add(sphere((s * .042, .012, th * .92), .017, 8, 6, scale=(.8, 1.35, .6)), WHITE, '#5a3a34', 60)
    return K


def hoop(R=2.1, c0=RED, c1=CREAM):
    K = Kit()
    n = 40
    a = np.linspace(0, 2 * np.pi, n + 1)
    for i in range(10):
        b = a[i * 4:i * 4 + 5]
        K.add(tube(np.stack([np.cos(b) * R, np.sin(b) * R, b * 0], 1), .11, 8, up=(0, 0, 1), cap=False), WHITE, (c0, c1)[i % 2], 60)
    for k in range(5):
        w = k * 2 * np.pi / 5 + np.pi / 2
        K.add(sphere((np.cos(w) * R, np.sin(w) * R, 0), .20, 10, 7), WHITE, (TEAL, RED, GOLD, CREAM, NAVY)[k], 60)
    for s in (-1, 1):
        for q, c in enumerate((GOLD, NAVY, TEAL)):
            x = s * (R * .92 + .06 * q)
            P = np.array([[(x + d * .05 + .08 * np.sin(u * 5 + q) * u, -.35 - u * 1.3 - q * .1, .12 * np.sin(u * 4) * u) for d in (-1, 1)] for u in np.linspace(0, 1, 7)])
            for m in (sheet(P), flip(sheet(P))):
                K.add(m, WHITE, c, 60, wind=np.repeat(np.linspace(0, .9, 7), 2))
    return K


def brazier():
    """bronze fire bowl on a stone foot (sotdae, puzzle lanterns use it for the flame)"""
    K = Kit()
    K.add(lathe(np.array([(.0, 0), (.30, 0), (.30, .07), (.20, .12), (.15, .30), (.24, .42), (.40, .50), (.43, .62), (.38, .62), (.33, .54), (0, .50)]), 16) if False else cyl(.30, .22, .12, 14, 0, 0, 0), GRANITE, '#efe7d8', 40)
    K.add(cyl(.15, .15, .22, 12, 0, .12, 0), GRANITE, '#e2d9c8', 40)
    P = [(.16, .34), (.34, .42), (.42, .56), (.44, .66)]
    n = 16
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for prof, c, fl in ((P, '#c98f3c', False), ([(.40, .66), (.36, .56), (.20, .50), (0, .48)], '#5a3a2c', True)):
        R = np.array([np.stack([np.cos(a) * r, np.full(n, y), np.sin(a) * r], 1) for r, y in prof])
        m = loft(R, True)
        K.add(A.orient(m) if not fl else up(m), WHITE, c, 60)
    K.add(tube(np.stack([np.cos(np.r_[a, a[0]]) * .43, np.full(n + 1, .66), np.sin(np.r_[a, a[0]]) * .43], 1), .025, 6, up=(0, 1, 0), cap=False), WHITE, GOLD, 60)
    return K


def basket():
    """persimmons in a basket: something to eat"""
    K = Kit()
    K.add(cyl(.20, .27, .18, 14, 0, 0, 0), WEAVE, '#d9b26a', 40)
    r = np.random.default_rng(2)
    for i in range(7):
        a = i * 1.05
        x, z, y = (np.cos(a) * .14, np.sin(a) * .14, .20) if i < 6 else (0, 0, .28)
        K.add(sphere((x, y, z), .085, 10, 7, scale=(1, .82, 1)), WHITE, ('#f2742c', '#ef8a34', '#e8622a')[i % 3], 60)
        K.add(sphere((x, y + .066, z), .036, 6, 4, scale=(1.2, .35, 1.2)), WHITE, '#6b7a3a', 60)
    return K


def songi():
    """pine mushrooms to pick"""
    K = Kit()
    for x, z, s in ((0, 0, 1.), (.13, .05, .72), (-.09, .11, .60)):
        K.add(cyl(.035 * s, .030 * s, .15 * s, 9, x, 0, z), WHITE, '#f2e3c6', 60)
        K.add(sphere((x, .155 * s, z), .085 * s, 12, 8, scale=(1, .62, 1)), WHITE, '#b9824e', 60)
        K.add(cyl(.082 * s, .045 * s, .02 * s, 12, x, .125 * s, z), WHITE, '#e9d2ac', 60)
    return K


def tangerine():
    """four tangerines with their leaves"""
    K = Kit()
    for i, (x, z, y, k) in enumerate(((0, 0, .082, 1.), (.17, .04, .074, .90), (.06, .16, .076, .93), (.085, .07, .215, .88))):
        K.add(sphere((x, y, z), .098 * k, 12, 8, scale=(1, .83, 1)), WHITE, ('#ff9c22', '#ffac34', '#f98d1c', '#ffa62c')[i], 60)
        K.add(cyl(.011, .011, .03, 5, x, y + .066 * k, z), WHITE, '#5a6a2c', 40)
    for a, x, z, y in ((.4, 0, 0, .165), (2.9, .17, .04, .145), (4.6, .085, .07, .295), (1.5, .085, .07, .295)):
        d, n = np.array([np.cos(a), .25, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)])
        o = np.array([x, y, z])
        P = np.array([[o + d * u * .15 + n * s_ * .034 * np.sin(np.pi * (u * .92 + .04)) + [0, .012 * abs(s_), 0] for s_ in (-1, 0, 1)] for u in np.linspace(0, 1, 5)])
        for m in (sheet(P), flip(sheet(P))):
            K.add(m, WHITE, '#3f8a3a', 50, wind=np.repeat(np.linspace(0, .35, 5), 3))
    return K


def fallen():
    """camellias that fell whole, as they do"""
    K = Kit()
    for i, (x, z, s_) in enumerate(((0, 0, 1.), (.24, .07, .85), (-.10, .22, .78))):
        for k in range(6):
            a = k * np.pi / 3 + i
            K.add(sphere((x + np.cos(a) * .065 * s_, .045 * s_, z + np.sin(a) * .065 * s_), .062 * s_, 8, 5, scale=(1, .62, 1)), WHITE, ('#d8263a', '#e43a46')[k % 2], 60)
        K.add(cyl(.026 * s_, .034 * s_, .075 * s_, 9, x, .035, z), WHITE, '#ffe07a', 40)
        K.add(sphere((x, .112 * s_, z), .033 * s_, 8, 5, scale=(1, .5, 1)), WHITE, '#ffc83a', 60)
    for a in (.8, 2.6, 4.4):
        d, n = np.array([np.cos(a), .04, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)])
        P = np.array([[d * (.10 + u * .17) + n * q * .05 * np.sin(np.pi * (u * .9 + .05)) + [0, .012, 0] for q in (-1, 1)] for u in np.linspace(0, 1, 5)])
        for m in (sheet(P), flip(sheet(P))):
            K.add(m, WHITE, '#2f6f3c', 50)
    return K


def tewak():
    """the float of a diver: a gourd with a net bag under it"""
    K = Kit()
    K.add(sphere((0, .06, 0), .27, 16, 11, scale=(1, .88, 1)), WHITE, '#ff9a34', 60)
    K.add(sphere((0, .27, 0), .07, 9, 6, scale=(1, .7, 1)), WHITE, '#f4e6c8', 60)
    t = np.linspace(0, 2 * np.pi, 17)
    K.add(tube(np.stack([np.cos(t) * .275, .05 + 0 * t, np.sin(t) * .275], 1), .022, 5, up=(0, 1, 0), cap=False), WHITE, '#f4f0e4', 60)
    for k in range(4):
        a = k * np.pi / 4
        q = np.linspace(0, 2 * np.pi, 17)
        K.add(tube(np.stack([np.cos(a) * np.cos(q) * .278, .06 + np.sin(q) * .247, np.sin(a) * np.cos(q) * .278], 1), .011, 4, up=(np.sin(a), 0, -np.cos(a)), cap=False), WHITE, '#f4f0e4', 60)
    v = np.array([[(np.cos(a) * r, -.16 - y, np.sin(a) * r) for a in np.linspace(0, 2 * np.pi, 9, endpoint=False)] for r, y in ((.20, 0), (.24, .22), (.17, .46), (.03, .62))])
    K.add(loft(v, True), WEAVE, '#4f9f96', 60, uv='st', scale=(4, 2))
    return K


def stump(h=.50):
    """a few six-sided columns of basalt, as high as a small one needs to be looked in the face"""
    K = Kit()
    for x, z, r, y, t in ((0, 0, .27, h, '#8d8f9c'), (.40, .10, .20, h * .56, '#7f818e'), (-.16, .41, .18, h * .34, '#878996'), (-.38, -.12, .16, h * .22, '#7c7e8b')):
        K.add(cyl(r, r * 1.04, y + .25, 6, x, -.25, z), BASALT, t, 24, scale=1.2)
        K.add(cyl(r * .93, r, .018, 6, x, y, z), BASALT, '#a2a4b0', 24, scale=1.2)
    for x, z, y in ((.17, .16, h), (.47, .02, h * .56), (-.30, .46, h * .34)):
        K.add(sphere((x, y + .012, z), .075, 8, 4, scale=(1.3, .32, 1)), GRASS if 'GRASS' in globals() else WHITE, '#7fa04a', 60)
    return K


def dolphin():
    """one of those who live round the island; nose towards -z"""
    K = Kit()
    P = [(-1.18, .035, .03, -.03), (-1.02, .06, .05, -.03), (-.90, .10, .09, -.01), (-.76, .19, .19, .02), (-.50, .26, .27, .02), (-.10, .29, .31, .02), (.35, .24, .27, .02), (.75, .14, .17, .03), (1.05, .065, .095, .04), (1.22, .03, .06, .05)]
    n = 14
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    R = np.array([np.stack([np.cos(a) * w, y + np.sin(a) * h, np.full(n, z)], 1) for z, w, h, y in P])
    m = loft(R, True)
    m = A.orient(m)
    V = m.v if hasattr(m, 'v') else m[0]
    mid = np.interp(V[:, 2], [q[0] for q in P], [q[3] for q in P])
    K.add(m, WHITE, np.where((V[:, 1] - mid)[:, None] < -.10, hexc('#dfe9ee'), hexc('#6f8ea6')), 180)
    for z, s_ in ((-1.19, 1), (1.23, -1)):
        K.add(sphere((0, -.03 if s_ > 0 else .05, z), .036, 6, 4), WHITE, '#6f8ea6', 60)
    fin = lambda pts, col='#5f7e96': [K.add((np.array(pts, float), f), WHITE, col, 0) for f in (np.array([(0, 1, 2), (0, 2, 3)]), np.array([(0, 2, 1), (0, 3, 2)]))]
    fin([(0, .28, -.05), (0, .60, .26), (0, .56, .32), (0, .27, .36)])
    for s_ in (-1, 1):
        fin([(s_ * .20, -.08, -.48), (s_ * .56, -.24, -.12), (s_ * .50, -.24, -.06), (s_ * .20, -.10, -.22)])
        fin([(0, .05, 1.10), (s_ * .40, .06, 1.44), (s_ * .32, .06, 1.48), (0, .05, 1.34)])
        K.add(sphere((s_ * .205, .06, -.74), .022, 6, 4), WHITE, '#1c2430', 60)
    return K


def gull():
    """white wings with dark tips; the shader beats them (distance from the middle)"""
    K = Kit()
    n = 9
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    R = np.array([np.stack([np.cos(a) * w, y + np.sin(a) * w * .9, np.full(n, z)], 1) for z, w, y in ((-.30, .012, -.01), (-.24, .045, 0), (-.16, .055, .01), (0, .075, 0), (.16, .05, .0), (.30, .018, .01))])
    K.add(A.orient(loft(R, True)), WHITE, '#fbfbf7', 180)
    K.add(sphere((0, -.008, -.325), .018, 5, 4, scale=(.7, .7, 2.2)), WHITE, '#f2b23a', 60)
    for s_ in (-1, 1):
        P = np.array([[(s_ * x, .02 + .05 * np.sin(x * 3.4), z0 + (z1 - z0) * u) for u in (0, .5, 1)] for x, z0, z1 in ((.05, -.10, .12), (.30, -.17, .07), (.55, -.13, .06), (.78, -.02, .08), (.92, .07, .10))])
        col = np.repeat(np.array([hexc(q) for q in ('#f4f6f6', '#dfe6ea', '#c8d3da', '#8f9aa6', '#2f343e')]), 3, 0)
        for m in (sheet(P), flip(sheet(P))):
            K.add(m, WHITE, col, 60)
        T_ = np.array([[(s_ * x * q, .012, z) for q in (0, 1)] for x, z in ((.02, .26), (.07, .42))])
        for m in (sheet(T_), flip(sheet(T_))):
            K.add(m, WHITE, '#f4f6f6', 60)
    return K


ITEMS = dict(chest0=lambda: chest(0), chest1=lambda: chest(1), chest2=lambda: chest(2), lid0=lambda: chest(0, True), lid1=lambda: chest(1, True), lid2=lambda: chest(2, True),
             star=star, hoop=hoop, lantern=A.stone_lantern, brazier=brazier, basket=basket, songi=songi, tangerine=tangerine, fallen=fallen, tewak=tewak, dolphin=dolphin, gull=gull, stump=stump)
from props_north import ITEMS as NORTH  # noqa: E402
ITEMS.update(NORTH)

if __name__ == '__main__':
    from pack import Pack
    P = Pack(sys.argv[1])
    for n, f in ITEMS.items():
        s = f().soup()
        flat = n in ('star', 'hoop') or n.startswith('lid')
        fl = [] if flat else [np.array([(-9, 0, -9), (9, 0, 9), (9, 0, -9), (-9, 0, -9), (-9, 0, 9), (9, 0, 9)], float)]
        vis, ao = light(s['v'], s['n'], Scene(np.vstack([s['v']] + fl)), 24, .8, 6, bias=.01, spread=.05)
        if flat:
            vis = np.ones_like(vis)
        else:
            vis = np.maximum(vis, .35 if n.startswith('chest') else 0)
        P.mesh(n, finish(s, vis, ao))
    P.save('props')
    print({m['name']: m['nf'] for m in P.m})
