"""Icon atlas for the interface: 8 x 12 cells, white with soft grey details (tinted in the engine).  python icons.py <out.png> <font.ttf>
Weapons, dragon, goblin club, kite, chest and lantern are silhouettes of the real game models."""
import os
import sys
import json
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'worldgen'))
CHARS = os.path.join(HERE, '..', '..', 'game', 'assets', 'chars')
C, Q = 128, 8                     # cell size, supersampling
N = C * Q
FONT = sys.argv[2]


class Ic:
    """canvas from -1..1, y down; v = brightness layer, a = alpha"""
    def __init__(self):
        self.v, self.a = Image.new('L', (N, N), 255), Image.new('L', (N, N), 0)
        self.dv, self.da = ImageDraw.Draw(self.v), ImageDraw.Draw(self.a)

    def p(self, pts):
        return [tuple(((np.asarray(q, float) * .92 + 1) / 2 * N)) for q in pts]

    def poly(self, pts, v=1., a=1.):
        q = self.p(pts)
        self.dv.polygon(q, fill=int(v * 255))
        self.da.polygon(q, fill=int(a * 255))
        return self

    def disc(self, x, y, r, v=1., a=1.):
        t = np.linspace(0, 2 * np.pi, 73)
        return self.poly(np.c_[x + np.cos(t) * r, y + np.sin(t) * r], v, a)

    def ring(self, x, y, r, w, v=1., a0=0., a1=360.):
        t = np.radians(np.linspace(a0, a1, 73))
        return self.poly(np.r_[np.c_[x + np.cos(t) * (r + w / 2), y + np.sin(t) * (r + w / 2)], np.c_[x + np.cos(t[::-1]) * (r - w / 2), y + np.sin(t[::-1]) * (r - w / 2)]], v)

    def line(self, pts, w, v=1., a=1., w1=None, cap=True):
        """tapered stroke"""
        P = np.asarray(pts, float)
        if len(P) > 2:
            t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
            u = np.linspace(0, t[-1], 60)
            from scipy.interpolate import CubicSpline
            P = CubicSpline(t, P)(u)
        W = np.linspace(w, w if w1 is None else w1, len(P))[:, None] / 2
        d = np.gradient(P, axis=0)
        d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        n = np.c_[-d[:, 1], d[:, 0]]
        self.poly(np.r_[P + n * W, (P - n * W)[::-1]], v, a)
        if cap:
            self.disc(*P[0], W[0, 0], v, a).disc(*P[-1], max(W[-1, 0], .001), v, a)
        return self

    def rrect(self, x0, y0, x1, y1, r, v=1., a=1.):
        t = np.linspace(0, np.pi / 2, 13)
        pts = []
        for cx, cy, o in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 1), (x0 + r, y0 + r, 2), (x1 - r, y0 + r, 3)):
            pts += [(cx + np.cos(q + o * np.pi / 2) * r, cy + np.sin(q + o * np.pi / 2) * r) for q in t]
        return self.poly(pts, v, a)

    def text(self, s, size, x=0., y=0., v=1., a=1.):
        f = ImageFont.truetype(FONT, int(size * N / 2))
        q = self.p([(x, y)])[0]
        self.dv.text(q, s, font=f, fill=int(v * 255), anchor='mm')
        self.da.text(q, s, font=f, fill=int(a * 255), anchor='mm')
        return self

    def done(self):
        v, a = (np.asarray(i, float).reshape(C, Q, C, Q).mean((1, 3)) for i in (self.v, self.a))
        return np.stack([v, v, v, a], -1)


def glb(name, part=None):
    b = open(os.path.join(CHARS, name + '.glb'), 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + n])
    B = b[28 + n:]

    def acc(i):
        a = j['accessors'][i]
        w = j['bufferViews'][a['bufferView']]
        t = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1'}[a['componentType']]
        k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(B, t, a['count'] * k, w.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    out = []
    for m in j['meshes']:
        if part and m['name'] != part:
            continue
        for p in m['primitives']:
            out.append(acc(p['attributes']['POSITION']).astype(float)[acc(p['indices']).ravel().astype(int)])
    return np.concatenate(out).reshape(-1, 3, 3)


def rotm(rx=0, ry=0, rz=0):
    x, y, z = np.radians([rx, ry, rz])
    X = np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]])
    Y = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
    Z = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])
    return Z @ X @ Y


def model(tris, R, fill=.96, ic=None, off=(0, 0), grow=.02, box=None):
    """shaded silhouette of a mesh"""
    ic = ic or Ic()
    t = tris @ R.T
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    P = t[..., :2] * [1, -1]
    lo, hi = P.reshape(-1, 2).min(0), P.reshape(-1, 2).max(0)
    if box is not None:
        lo, hi = box
    P = (P - (lo + hi) / 2) / ((hi - lo).max() / 2) * fill + off
    o = np.argsort(t[..., 2].mean(1))
    s = n @ (np.array([-.35, .75, .55]) / 1.0)
    val = np.where(s > .30, 1., np.where(s > -.1, .84, .66))
    for i in o:
        if n[i, 2] <= 0:
            continue
        ic.poly(P[i], val[i])
    ic.a = ic.a.filter(ImageFilter.MaxFilter(5))
    return ic


def star(k, r0, r1, a0=-90, x=0, y=0):
    a = np.radians(a0 + np.arange(k * 2) * 180 / k)
    r = np.where(np.arange(k * 2) % 2 == 0, r0, r1)
    return np.c_[x + np.cos(a) * r, y + np.sin(a) * r]


def round_star(k, r0, r1, a0=-90, x=0, y=0):
    a = np.linspace(0, 2 * np.pi, 181)
    r = r1 + (r0 - r1) * (np.cos(a * k) * .5 + .5) ** 1.5
    a = a + np.radians(a0)
    return np.c_[x + np.cos(a) * r, y + np.sin(a) * r]


def leafp(x, y, L, w, ang):
    t = np.linspace(0, 1, 40)
    u = w * np.sin(np.pi * t ** .8) ** .9
    p = np.r_[np.c_[t * L, u], np.c_[t[::-1] * L, -u[::-1]]]
    c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    return p @ np.array([[c, s], [-s, c]]) + [x, y]


def flame(s=1., x=0, y=0, lean=0):
    k = np.array([(0, -1.0), (.10, -.72), (.40, -.42), (.36, -.12), (.52, -.30), (.70, .18), (.58, .66), (.28, .92), (0, .97), (-.32, .92), (-.62, .62), (-.66, .12), (-.44, -.26), (-.34, .02), (-.26, -.38), (-.06, -.70)])
    from scipy.interpolate import splprep, splev
    q = np.r_[k, k[:1]]
    tck, _ = splprep(q.T, s=0, per=1, k=2)
    p = np.array(splev(np.linspace(0, 1, 200), tck)).T
    return p * s + [x, y]


def drop(s=1., x=0, y=0):
    t = np.linspace(0, 2 * np.pi, 120)
    return np.c_[.66 * np.sin(t) * np.sin(t / 2) ** 1.4, -.98 * np.cos(t)] * s * [1, 1] + [x, y]


def swirl(x, y, r0, r1, a0, turns, n=60):
    t = np.linspace(0, 1, n)
    a = np.radians(a0) + t * turns * 2 * np.pi
    r = r0 + (r1 - r0) * t
    return np.c_[x + np.cos(a) * r, y + np.sin(a) * r]


ICONS = {}


def icon(f):
    ICONS[f.__name__] = f
    return f


def reg(name, f):
    ICONS[name] = f


# ------------------------------------------------------------------ elements
@icon
def wood():
    i = Ic().line([(-.10, .95), (-.04, .45), (.0, .0)], .13, w1=.08)
    i.poly(leafp(-.02, .30, 1.15, .27, -52)).poly(leafp(-.02, .55, 1.02, .25, -138), .90)
    i.poly(leafp(.0, .08, 1.05, .22, -98), .97)
    for a, x, y, L in ((-52, .02, .25, .95), (-138, -.06, .50, .82), (-98, -.01, .02, .85)):
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
        i.line([(x, y), (x + c * L, y + s * L)], .045, .62, w1=.01)
    return i


@icon
def fire():
    i = Ic().poly(flame(.98))
    return i.poly(flame(.50, .02, .44), .60).poly(flame(.26, .04, .62), .95)


@icon
def earth():
    i = Ic().poly([(-1, .72), (-.52, -.22), (-.30, .02), (.08, -.86), (.44, -.02), (.62, -.26), (1, .72)])
    i.poly([(.08, -.86), (.44, -.02), (.62, -.26), (1, .72), (.30, .72), (.18, .10)], .74)
    i.poly([(-.52, -.22), (-.30, .02), (-.16, .72), (-.44, .72)], .80)
    return i.rrect(-1, .72, 1, .92, .09)


@icon
def metal():
    t = np.radians(np.linspace(38, 322, 90))
    o = np.c_[np.cos(t) * .90 - .06, np.sin(t) * .90]
    t2 = np.radians(np.linspace(312, 48, 90))
    n = np.c_[np.cos(t2) * .70 + .24, np.sin(t2) * .72]
    i = Ic().poly(np.r_[o, n])
    return i.poly(star(4, .46, .13, x=.44, y=-.02)).poly(star(4, .20, .06, x=.74, y=-.52), .9)


@icon
def water():
    i = Ic().poly(drop(.98))
    i.poly(np.r_[np.c_[np.linspace(-.50, .52, 40), .30 + .10 * np.sin(np.linspace(0, 6.6, 40))], [(.50, .55), (.25, .85), (0, .92), (-.28, .84), (-.5, .55)]], .70)
    return i.line([(-.26, .16), (-.18, -.10), (-.08, -.30)], .10, .98, w1=.04)


reg('sword', lambda: model(glb('weapons', 'hwando'), rotm(0, 90, -45) if False else rotm(0, 0, 0) @ np.eye(3), .97) if False else _weapon('hwando', 45))


def _weapon(n, ang, extra=(), ry=90):
    t = glb('weapons', n)
    for e in extra:
        t = np.concatenate([t, glb('weapons', e)])
    i = model(t, rotm(0, 0, -ang) @ rotm(0, ry, 0), .96)
    i.a = i.a.filter(ImageFilter.MaxFilter(21))            # thin blades must stay readable at small sizes
    v = i.v.filter(ImageFilter.MinFilter(3))
    i.v = v
    return i


@icon
def seed():
    i = Ic().poly(round_star(5, .98, .46))
    return i.poly(round_star(5, .62, .28), .82).poly(round_star(4, .26, .06, x=-.16, y=-.24))


@icon
def coin():
    i = Ic().disc(0, 0, .92).ring(0, 0, .80, .05, .66)
    i.rrect(-.27, -.27, .27, .27, .04, .60).rrect(-.20, -.20, .20, .20, .03, 0, 0)
    for a in range(4):
        x, y = np.cos(a * np.pi / 2) * .54, np.sin(a * np.pi / 2) * .54
        i.disc(x, y, .10, .70)
    return i


# ------------------------------------------------------------------ skills
@icon
def hani_skill():
    i = Ic().line(swirl(0, .05, .10, .82, 20, 1.45), .13, w1=.05).line(swirl(0, .05, .10, .62, 200, 1.2), .11, .85, w1=.03)
    return i.poly(leafp(.42, -.50, .52, .13, -40)).poly(leafp(-.62, .55, .44, .11, 140), .9)


@icon
def danhwi_skill():
    i = Ic()
    for k in range(5):
        a = np.radians(k * 72 - 90)
        f = flame(.46)
        c, s = np.cos(a + np.pi / 2 + .5), np.sin(a + np.pi / 2 + .5)
        i.poly(f @ np.array([[c, s], [-s, c]]) + [np.cos(a) * .55, np.sin(a) * .55], 1 if k % 2 else .86)
    return i.ring(0, 0, .30, .10)


@icon
def mujin_skill():
    i = Ic()
    for x, h, w, v in ((-.62, .70, .30, .84), (.60, .85, .30, .84), (0, 1.45, .40, 1.)):
        i.poly([(x - w, .72), (x - w * .72, .72 - h * .55), (x - w * .30, .72 - h * .86), (x, .72 - h), (x + w * .34, .72 - h * .80), (x + w * .70, .72 - h * .5), (x + w, .72)], v)
        i.poly([(x, .72 - h), (x + w * .34, .72 - h * .80), (x + w * .70, .72 - h * .5), (x + w, .72), (x + w * .2, .72), (x + w * .05, .72 - h * .45)], v * .74)
    return i.line([(-.95, .86), (-.3, .80), (.4, .90), (.98, .82)], .12, w1=.04)


@icon
def eunbyeol_skill():
    i = Ic().ring(0, 0, .82, .12)
    i.poly([(-.55, .10), (.55, .10), (.42, .66), (.22, .74), (-.22, .74), (-.42, .66)]).poly([(-.55, .10), (.55, .10), (.50, .30), (-.50, .30)], .74)
    i.disc(-.18, -.08, .19).disc(.16, -.10, .20, .92).disc(0, -.32, .19)
    return i


@icon
def seolha_skill():
    i = Ic()
    for k, (y, w) in enumerate(((.10, .95), (.44, .82), (.76, .56))):
        x = np.linspace(-w, w, 50)
        i.line(np.c_[x, y + .10 * np.sin(x * 7 + k)], .12, 1 - .10 * k)
    return i.poly(drop(.42, 0, -.50)).poly(drop(.22, -.56, -.28), .86).poly(drop(.22, .56, -.28), .86)


@icon
def dragon():
    t = np.concatenate([glb('imugi_head'), glb('antlers')])
    return model(t, rotm(8, 74, 0), 1.0)


@icon
def danhwi_burst():
    i = Ic().poly(star(10, .98, .60), .74).poly(flame(.78, 0, .04))
    return i.poly(flame(.42, .02, .34), .62).poly(flame(.20, .03, .52))


@icon
def mujin_burst():
    i = Ic().line([(-.92, .52), (-.50, .10), (-.18, -.30), (.02, -.62), (.22, -.22), (.46, .06), (.92, .40)], .30, w1=.10)
    i.line([(-.80, .84), (-.2, .74), (.5, .84), (.9, .76)], .13, .85, w1=.03).disc(.62, -.62, .20)
    return i


@icon
def eunbyeol_burst():
    i = Ic().disc(.10, -.16, .74).disc(-.14, -.34, .14, .80).disc(.36, .02, .19, .80).disc(.30, -.52, .09, .82)
    t = glb('weapons', 'mallet')
    j = model(t, rotm(0, 0, 52) @ rotm(0, 90, 0), .80, off=(-.10, .24))
    edge = j.a.filter(ImageFilter.MaxFilter(39))
    i.a = ImageChops.subtract(i.a, edge)
    i.v.paste(j.v, mask=j.a)
    i.a = ImageChops.lighter(i.a, j.a)
    return i


@icon
def seolha_burst():
    i = Ic()
    for x, y, s in ((-.55, .18, .9), (0, .52, 1.1), (.55, .18, .9)):
        i.line([(x + .16 * s, y - 1.05 * s), (x, y)], .09, .92, w1=.05).poly([(x - .02, y + .40 * s), (x - .20 * s, y - .02), (x + .02, y + .06), (x + .20 * s, y + .06)])
    return i.poly(star(4, .20, .06, x=-.62, y=-.72)).poly(star(4, .16, .05, x=.86, y=-.60), .9).poly(star(4, .13, .04, x=-.20, y=-.90), .9)


# ------------------------------------------------------------------ things
@icon
def food():                                             # yakgwa: flower-shaped honey cookie
    a = np.linspace(0, 2 * np.pi, 181)
    r = .84 + .10 * np.cos(a * 8)
    i = Ic().poly(np.c_[np.cos(a) * r, np.sin(a) * r])
    for k in range(8):
        i.line([(np.cos(k * np.pi / 4 + .39) * .40, np.sin(k * np.pi / 4 + .39) * .40), (np.cos(k * np.pi / 4 + .39) * .70, np.sin(k * np.pi / 4 + .39) * .70)], .07, .66)
    return i.disc(0, 0, .28, .70).disc(0, 0, .16)


@icon
def kite():                                             # shield kite: a sheet with a round hole, ribs and tails
    i = Ic().rrect(-.62, -.94, .62, .56, .05)
    i.poly([(-.62, -.94), (0, -.19), (-.62, .56)], .78).poly([(.62, -.94), (0, -.19), (.62, .56)], .78)
    for q in (((-.60, -.92), (.60, .54)), ((.60, -.92), (-.60, .54)), ((0, -.92), (0, .54)), ((-.60, -.19), (.60, -.19))):
        i.line(q, .045, .50)
    i.disc(0, -.19, .24, 1).disc(0, -.19, .17, 0, 0)
    for x, v in ((-.48, 1.), (0, .85), (.48, 1.)):
        i.line([(x, .54), (x + .07, .70), (x - .05, .84), (x + .04, .98)], .11, v, w1=.05)
    return i


def _kite():
    try:
        return glb('kite')
    except FileNotFoundError:
        return glb('weapons', 'kite')


@icon
def stamina():
    return Ic().poly([(.30, -1), (-.62, .16), (-.08, .16), (-.30, 1), (.62, -.20), (.08, -.20)])


def _kit(K):
    return K.soup()['v'].reshape(-1, 3, 3)


@icon
def chest():
    i = Ic().rrect(-.90, -.10, .90, .74, .08).rrect(-.80, .02, .80, .64, .05, .80)
    t = np.linspace(np.pi, 0, 40)
    i.poly(np.r_[np.c_[np.cos(t) * .92, -.16 - np.sin(t) * .56], [(.92, -.14), (-.92, -.14)]])
    i.poly(np.r_[np.c_[np.cos(t) * .76, -.26 - np.sin(t) * .34], [(.76, -.24), (-.76, -.24)]], .80)
    return i.rrect(-.17, -.34, .17, .26, .06).disc(0, .02, .07, .45).rrect(-.03, .02, .03, .16, .01, .45)


@icon
def lantern():
    import arch
    return model(_kit(arch.stone_lantern()), rotm(6, 24, 0), 1.0)


@icon
def race():
    i = Ic().ring(0, 0, .80, .20)
    for k in range(10):
        a = k * 36
        i.ring(0, 0, .80, .20, .70, a, a + 18)
    return i.poly([(-.30, -.36), (.40, 0), (-.30, .36), (-.12, 0)])


@icon
def quest():
    i = Ic().poly([(0, -1), (.72, 0), (0, 1), (-.72, 0)]).poly([(0, -1), (.72, 0), (0, 1), (0, -1)], .82)
    return i.rrect(-.09, -.46, .09, .14, .08, .25).disc(0, .36, .11, .25)


@icon
def sotdae():
    import arch
    return model(_kit(arch.sotdae()), rotm(3, 25, 0), 1.0)


@icon
def side():
    i = Ic().poly([(0, -1), (.72, 0), (0, 1), (-.72, 0)]).poly([(0, -.70), (.50, 0), (0, .70), (-.50, 0)], .55)
    return i.disc(0, 0, .17)


@icon
def npc():
    i = Ic().rrect(-.92, -.76, .92, .40, .36).poly([(-.42, .34), (-.02, .34), (-.48, .84)])
    return i.disc(-.42, -.18, .12, .45).disc(0, -.18, .12, .45).disc(.42, -.18, .12, .45)


@icon
def camp():
    i = model(glb('club'), rotm(0, 0, -42) @ rotm(0, 90, 0), 1.0)
    return i


@icon
def wind():
    i = Ic().line([(-.92, -.20), (.0, -.20), (.42, -.24), (.56, -.52), (.30, -.72), (.08, -.58)], .15, w1=.10)
    i.line([(-.80, .12), (.3, .12), (.78, .16), (.88, .46), (.58, .64), (.38, .50)], .15, .92, w1=.10)
    return i.line([(-.60, .44), (-.1, .44), (.10, .56), (.02, .82), (-.2, .82)], .13, .84, w1=.09)


@icon
def mask():
    return model(glb('talmask'), rotm(0, 180, 0), .98)


@icon
def arrow():
    i = Ic().poly([(0, -.95), (.66, .82), (0, .44), (-.66, .82)])
    return i.poly([(0, -.95), (.66, .82), (0, .44)], .76)


# ------------------------------------------------------------------ buttons
def key(t):
    return lambda: Ic().disc(0, 0, .92, .16, .85).ring(0, 0, .86, .11).text(t, .98, 0, -.03)


for k_ in 'ABXY':
    reg('b_' + k_.lower(), key(k_))


def trig(side, grip):
    def f():
        i = Ic()
        s = -1 if side == 'L' else 1
        if grip:
            i.rrect(-.62, -.80, .62, .84, .34, .16, .85)
            for k in range(4):
                i.rrect(-.40, -.56 + k * .15, .40, -.50 + k * .15, .03, .75)
            i.text(side, .74, 0, .38)
        else:
            i.poly([(-.60 * s, -.88), (.42 * s, -.88), (.70 * s, -.56), (.66 * s, .30), (.30 * s, .86), (-.60 * s, .86)], .16, .85)
            i.line([(-.60 * s, -.88), (.42 * s, -.88)], .09, cap=True).line([(.42 * s, -.88), (.70 * s, -.56), (.66 * s, .30), (.30 * s, .86)], .10)
            i.text(side, .84, -.02 * s, .0)
        return i
    return f


for sd in 'LR':
    reg('t_' + sd.lower(), trig(sd, False))
    reg('g_' + sd.lower(), trig(sd, True))


def stick(side, click=False):
    def f():
        i = Ic().disc(0, 0, .92, .16, .85).ring(0, 0, .86, .09, .8)
        if click:
            i.disc(0, .06, .44).text(side, .62, 0, .04, .1).poly([(-.16, -.74), (.16, -.74), (0, -.52)])
        else:
            i.disc(0, 0, .38).text(side, .56, 0, -.02, .1)
            for a in range(4):
                c, s = np.cos(a * np.pi / 2), np.sin(a * np.pi / 2)
                i.poly([(c * .74, s * .74), (c * .54 - s * .14, s * .54 + c * .14), (c * .54 + s * .14, s * .54 - c * .14)])
        return i
    return f


reg('s_l', stick('L'))
reg('s_r', stick('R'))
reg('c_l', stick('L', True))
reg('c_r', stick('R', True))
reg('b_menu', lambda: Ic().disc(0, 0, .92, .16, .85).ring(0, 0, .86, .09).rrect(-.42, -.34, .42, -.22, .05).rrect(-.42, -.06, .42, .06, .05).rrect(-.42, .22, .42, .34, .05))
reg('key', lambda: Ic().rrect(-.86, -.86, .86, .86, .24, .16, .85).rrect(-.86, -.86, .86, .86, .24, .16, .85))


@icon
def mouse():
    i = Ic().rrect(-.56, -.90, .56, .90, .54, .16, .85)
    return i.rrect(-.46, -.80, -.05, -.05, .20).rrect(.05, -.80, .46, -.05, .20, .45)


@icon
def lock():
    i = Ic().ring(0, 0, .62, .13)
    for a in range(4):
        c, s = np.cos(a * np.pi / 2), np.sin(a * np.pi / 2)
        i.line([(c * .46, s * .46), (c * .94, s * .94)], .13)
    return i.disc(0, 0, .13)


# ------------------------------------------------------------------ menu
@icon
def map():
    i = Ic()
    for k, (x, v) in enumerate(((-.92, 1.), (-.31, .80), (.31, 1.))):
        a, b = (-.62, -.82) if k % 2 == 0 else (-.82, -.62)
        i.poly([(x, a), (x + .61, b), (x + .61, b + 1.44), (x, a + 1.44)], v)
    return i.line([(-.62, .34), (-.2, .05), (.2, .22), (.55, -.28)], .09, .30).disc(.58, -.34, .15, .30)


@icon
def scroll():
    i = Ic().rrect(-.62, -.72, .62, .72, .04).rrect(-.86, -.92, .86, -.62, .14).rrect(-.86, .62, .86, .92, .14).rrect(-.86, -.70, .86, -.62, .02, .7).rrect(-.86, .62, .86, .70, .02, .7)
    for y in (-.36, -.10, .16):
        i.rrect(-.40, y, .40, y + .10, .04, .42)
    return i.rrect(-.40, .40, .10, .50, .04, .42)


@icon
def party():
    i = Ic()
    for x, y, s, v in ((-.48, -.10, .78, .72), (.48, -.10, .78, .72), (0, .02, 1., 1.)):
        t = np.linspace(np.pi, 0, 40)
        if v == 1.:
            i.disc(x, y - .30, .44, 0, 0).poly(np.r_[np.c_[np.cos(t) * .72, .90 - np.sin(t) * .86], [(.72, .92), (-.72, .92)]], 0, 0)
        i.disc(x, y - .34 * s, .33 * s, v).poly(np.r_[np.c_[x + np.cos(t) * .58 * s, y + .86 * s - np.sin(t) * .78 * s], [(x + .58 * s, y + .88 * s), (x - .58 * s, y + .88 * s)]], v)
    return i


@icon
def bag():
    i = Ic().line([(-.34, -.42), (-.30, -.82), (0, -.94), (.30, -.82), (.34, -.42)], .12, .8)
    t = np.linspace(0, 1, 40)
    i.poly([(-.46, -.50), (.46, -.50), (.56, -.30), (.84, .30), (.74, .78), (.40, .94), (-.40, .94), (-.74, .78), (-.84, .30), (-.56, -.30)])
    i.rrect(-.52, -.40, .52, -.24, .07, .62)
    return i.disc(0, .32, .26, .72).disc(0, .32, .15)


@icon
def gear():
    a = np.linspace(0, 2 * np.pi, 361)
    r = .72 + .20 * np.clip(np.cos(a * 8) * 3, -1, 1) * .8
    return Ic().poly(np.c_[np.cos(a) * r, np.sin(a) * r]).disc(0, 0, .50, .78).disc(0, 0, .28, 0, 0)


@icon
def book():
    i = Ic()
    for s in (-1, 1):
        i.poly([(0, -.62), (s * .30, -.80), (s * .92, -.72), (s * .92, .62), (s * .30, .56), (0, .78)], 1 if s < 0 else .82)
        for y in (-.42, -.14, .14):
            i.line([(s * .20, y - .02), (s * .72, y - .04)], .08, .45)
    return i


@icon
def save():
    i = Ic().rrect(-.84, -.84, .84, .84, .12).rrect(-.46, -.84, .46, -.26, .04, .55).rrect(.12, -.76, .32, -.36, .02)
    return i.rrect(-.56, .06, .56, .84, .04, .70).rrect(-.36, .26, .36, .36, .04, .4).rrect(-.36, .50, .36, .60, .04, .4)


@icon
def door():
    i = Ic().rrect(-.80, -.90, .24, .90, .06).rrect(-.62, -.72, .06, .72, .03, .72).disc(-.06, .06, .09, .3)
    return i.poly([(.30, -.13), (.60, -.13), (.60, -.40), (1., 0), (.60, .40), (.60, .13), (.30, .13)])


reg('hwando', lambda: _weapon('hwando', 45))
reg('woldo', lambda: _weapon('woldo', 45))
reg('gakgung', lambda: _weapon('gakgung', 20, ('bowstring',)))
reg('mallet', lambda: _weapon('mallet', 45))
reg('brush', lambda: _weapon('brush', 45))


@icon
def shield():
    i = Ic().poly([(0, -.98), (.82, -.66), (.78, .16), (.46, .66), (0, .98), (-.46, .66), (-.78, .16), (-.82, -.66)])
    return i.poly([(0, -.98), (.82, -.66), (.78, .16), (.46, .66), (0, .98)], .78)


@icon
def heart():
    t = np.linspace(0, 2 * np.pi, 160)
    return Ic().poly(np.c_[.98 * np.sin(t) ** 3, -(.80 * np.cos(t) - .32 * np.cos(2 * t) - .13 * np.cos(3 * t) - .06 * np.cos(4 * t)) * 1.0 + .04])


@icon
def check():
    return Ic().line([(-.72, .06), (-.22, .56), (.76, -.56)], .26) if False else Ic().poly([(-.86, .02), (-.62, -.22), (-.20, .20), (.66, -.66), (.90, -.42), (-.20, .68)])


@icon
def up():
    return Ic().poly([(0, -.86), (.82, .02), (.36, .02), (.36, .86), (-.36, .86), (-.36, .02), (-.82, .02)])


@icon
def forge():
    i = Ic().rrect(-.90, -.10, .62, .20, .06).poly([(.55, -.10), (.98, .02), (.55, .18)]).poly([(-.52, .18), (.42, .18), (.24, .50), (-.34, .50)], .82).rrect(-.62, .50, .52, .80, .06)
    i.line([(-.10, -.32), (.52, -.86)], .13, .8)
    return i.poly([(-.34, -.30), (-.02, -.62), (.16, -.42), (-.16, -.10)])


@icon
def eye():
    t = np.linspace(-1, 1, 50)
    i = Ic().poly(np.r_[np.c_[t * .98, -.56 * np.cos(t * np.pi / 2)], np.c_[t[::-1] * .98, .56 * np.cos(t[::-1] * np.pi / 2)]])
    return i.disc(0, 0, .38, .30).disc(0, 0, .17, .05).disc(-.13, -.13, .10)


# ------------------------------------------------------------------ travel, pages, the later companions
@icon
def sail():                                             # the sky ship: hull and one battened sail
    i = Ic().poly([(-.98, .36), (-.60, .48), (.55, .48), (.98, .26), (.80, .66), (.50, .84), (-.52, .84), (-.80, .66)])
    i.poly([(-.60, .48), (.55, .48), (.98, .26), (.80, .66), (.74, .70), (-.76, .70)], .84)
    i.poly([(.02, -.98), (.50, -.66), (.66, -.10), (.60, .34), (-.36, .34), (-.10, -.30)])
    for a, b in (((.38, -.74), (-.02, -.62)), ((.56, -.44), (-.09, -.30)), ((.64, -.10), (-.22, .02))):
        i.line([a, b], .05, .62)
    return i.line([(-.02, -.98), (-.02, .40)], .07, .74, cap=False)


@icon
def isle():
    t = np.linspace(-1, 1, 40)
    i = Ic().poly(np.r_[np.c_[t * .96, .12 - .10 * np.sqrt(np.maximum(1 - t ** 2, 0))], [(.70, .34), (.52, .40), (.34, .70), (.12, .98), (-.06, .74), (-.30, .66), (-.46, .38), (-.74, .32)]], .78)
    i.poly(np.r_[np.c_[t * .96, .12 - .12 * np.sqrt(np.maximum(1 - t ** 2, 0))], np.c_[t[::-1] * .96, .12 + .10 * np.sqrt(np.maximum(1 - t[::-1] ** 2, 0))]])
    i.poly([(-.62, .04), (-.24, -.62), (-.02, -.30), (.10, .04)], .88).line([(.42, .06), (.42, -.40)], .09, .70)
    return i.disc(.42, -.58, .30).disc(.24, -.42, .18, .92).disc(.62, -.42, .18, .92)


@icon
def close():
    return Ic().line([(-.62, -.62), (.62, .62)], .20).line([(-.62, .62), (.62, -.62)], .20)


reg('star', lambda: Ic().poly(star(4, .98, .30)).poly(star(4, .50, .15), .80))


@icon
def flower():
    i = Ic()
    for k in range(5):
        a = np.radians(k * 72 - 90)
        i.poly(np.c_[np.cos(a) * .52 + .43 * np.cos(np.linspace(0, 6.283, 60)), np.sin(a) * .52 + .43 * np.sin(np.linspace(0, 6.283, 60))], 1. if k % 2 else .90)
    for k in range(5):
        a = np.radians(k * 72 - 90)
        i.line([(np.cos(a) * .22, np.sin(a) * .22), (np.cos(a) * .58, np.sin(a) * .58)], .06, .64, w1=.02)
    return i.disc(0, 0, .19, .62)


def crest(x, y, s, v=1.):
    """a breaking wave"""
    a = np.radians(np.linspace(200, 505, 70))
    r = np.linspace(.62, .10, 70)
    o = np.c_[np.cos(a) * r + .10, np.sin(a) * r - .16]
    b = np.radians(np.linspace(505, 230, 70))
    q = np.linspace(.03, .40, 70)
    n = np.c_[np.cos(b) * q + .10, np.sin(b) * q - .13]
    body = np.r_[[(-.98, .62)], [(-.80, .30), (-.62, .00)], o, n, [(-.02, .30), (.28, .52), (.98, .62)]]
    return body * s + [x, y], v


@icon
def yeoul_skill():
    p, v = crest(0, -.02, 1.02)
    i = Ic().poly(p, v)
    x = np.linspace(-.92, .92, 50)
    return i.line(np.c_[x, .80 + .07 * np.sin(x * 8)], .13, .84).disc(.62, -.58, .10).disc(.82, -.30, .07, .9).disc(.44, -.82, .06, .9)


@icon
def yeoul_burst():                                      # the tail of a whale over the waves
    t = np.linspace(0, 1, 30)[:, None]
    bez = lambda a, b, c: (1 - t) ** 2 * np.array(a) + 2 * t * (1 - t) * np.array(b) + t ** 2 * np.array(c)
    L = np.r_[bez((0, -.30), (-.34, -.98), (-.98, -.86)), bez((-.98, -.86), (-.70, -.26), (-.20, -.16)), bez((-.20, -.16), (-.14, .28), (-.34, .56))]
    i = Ic().poly(np.r_[L, L[::-1] * [-1, 1]])
    i.poly(np.r_[bez((0, -.30), (.34, -.98), (.98, -.86)), bez((.98, -.86), (.70, -.26), (.20, -.16)), bez((.20, -.16), (.14, .28), (.34, .56)), [(0, .56)]], .82)
    x = np.linspace(-.95, .95, 60)
    return i.line(np.c_[x, .60 + .08 * np.sin(x * 9)], .15).line(np.c_[x * .74, .86 + .06 * np.sin(x * 8 + 1)], .11, .82)


@icon
def jaksal():                                           # diver's harpoon
    i = Ic().line([(-.92, .92), (.44, -.44)], .12, .86)
    i.poly([(.96, -.96), (.78, -.32), (.62, -.46), (.50, -.34), (.34, -.50), (.46, -.62), (.32, -.78)])
    i.poly([(.96, -.96), (.78, -.32), (.62, -.46), (.60, -.60)], .78)
    return i.line([(.18, -.40), (.40, -.18)], .10, .66).line([(-.62, .40), (-.40, .62)], .09, .66)


@icon
def hojin_skill():                                      # three claws of a tiger
    i = Ic()
    for k, (x, v) in enumerate(((-.52, .86), (0, 1.), (.52, .86))):
        t = np.linspace(0, 1, 40)
        c = np.c_[x + .30 - .62 * t + .10 * np.sin(t * 3.14), -.92 + 1.84 * t]
        w = .19 * np.sin(np.pi * np.clip(t, .001, .999) ** .75) ** .8
        i.poly(np.r_[c + np.c_[w, w * .3], (c - np.c_[w, w * .3])[::-1]], v)
    return i


@icon
def hojin_burst():                                      # face of the mountain lord
    i = Ic().disc(-.60, -.60, .28).disc(.60, -.60, .28).disc(-.60, -.60, .15, .55).disc(.60, -.60, .15, .55)
    t = np.linspace(0, 2 * np.pi, 120)
    i.poly(np.c_[.90 * np.cos(t), .06 + .84 * np.sin(t)])
    for x, y, L, w in ((0, -.74, .30, .10),):
        i.line([(x, y), (x, y + L)], w, .30, w1=.05)
    for y, w in ((-.60, .30), (-.42, .24), (-.25, .16)):
        i.line([(-w, y), (w, y)], .09, .30)
    for s in (-1, 1):
        i.poly([(s * .18, .00), (s * .58, -.18), (s * .56, .10), (s * .30, .14)], .16)
        i.line([(s * .88, .18), (s * .60, .24)], .09, .34, w1=.04).line([(s * .80, .44), (s * .56, .42)], .09, .34, w1=.04)
        i.poly([(s * .08, .62), (s * .22, .62), (s * .15, .84)], .98)
    i.poly([(-.17, .24), (.17, .24), (0, .42)], .20).line([(0, .40), (-.14, .56), (-.32, .54)], .07, .24).line([(0, .40), (.14, .56), (.32, .54)], .07, .24)
    return i


@icon
def chong():                                            # matchlock of the tiger hunters
    i = Ic().line([(-.30, .28), (.96, -.80)], .12, .84).line([(-.10, .20), (.70, -.48)], .15, 1.)
    i.poly([(-.34, .12), (-.06, .34), (-.46, .70), (-.70, .96), (-.94, .72), (-.80, .46)])
    i.poly([(-.34, .12), (-.20, .23), (-.80, .80), (-.94, .72), (-.80, .46)], .82)
    return i.ring(-.08, .46, .15, .07, .72).line([(-.16, .02), (-.02, -.22), (.12, -.18)], .08, .66)


@icon
def dodam_skill():                                      # the old star tower
    i = Ic().poly([(-.56, .90), (-.50, .30), (-.34, -.10), (-.30, -.42), (.30, -.42), (.34, -.10), (.50, .30), (.56, .90)])
    i.poly([(.02, .90), (.02, -.42), (.30, -.42), (.34, -.10), (.50, .30), (.56, .90)], .84)
    i.rrect(-.42, -.62, .42, -.42, .03).rrect(-.15, .02, .15, .30, .02, .34)
    for y, w in ((.62, .54), (.34, .50), (.12, .42)):
        i.line([(-w, y), (w, y)], .035, .62)
    return i.poly(star(4, .30, .08, y=-.74)).poly(star(4, .17, .05, x=.72, y=-.52), .9).poly(star(4, .15, .05, x=-.70, y=-.34), .9)


@icon
def dodam_burst():                                      # golden crown with branches and curved beads
    i = Ic().rrect(-.78, .40, .78, .72, .07)
    for x, h in ((0, 1.36), (-.50, 1.16), (.50, 1.16)):
        i.line([(x, .44), (x, .52 - h)], .12, 1.)
        for k, y in enumerate((.18, -.14, -.46)):
            if .52 - h < y - .10:
                i.line([(x - .22, y - .16), (x - .20, y), (x + .20, y), (x + .22, y - .16)], .085, .92)
        i.disc(x, .52 - h, .10)
    for x in np.linspace(-.6, .6, 5):
        i.disc(x, .56, .08, .56)
    for s in (-1, 1):
        i.line([(s * .74, .72), (s * .78, .96)], .08, .80).disc(s * .78, .94, .09, .9)
    return i


@icon
def twin():                                             # a pair of straight ring pommel swords
    i = Ic()
    for s, v in ((1, .84), (-1, 1.)):
        f = lambda x, y: (s * x, y)
        i.poly([f(.92, -.94), f(.78, -.62), f(-.30, .46), f(-.44, .32), f(.62, -.76)], v)
        i.line([f(-.50, .20), f(-.18, .52)], .11, .70).line([f(-.38, .40), f(-.68, .70)], .13, .80).ring(s * -.80, .82, .12, .08, v)
    return i


@icon
def bari_skill():                                       # flower of breath with a drop of the spring
    i = Ic().line([(.0, .98), (.05, .60), (.0, .26)], .10, .80, w1=.08).poly(leafp(.02, .78, .62, .14, -28), .84).poly(leafp(.02, .84, .56, .13, -152), .84)
    for a, v in ((-90, 1.), (-140, .86), (-40, .86), (-168, .74), (-12, .74)):
        i.poly(leafp(0, .30, .98 if a == -90 else .86, .24, a), v)
    for a in (-116, -64):
        i.poly(leafp(0, .30, .88, .19, a), .96)
    return i.disc(0, .22, .15, .60)


@icon
def bari_burst():                                       # a ring of blossoms
    i = Ic().ring(0, 0, .66, .07, .80)
    for k in range(6):
        a = np.radians(k * 60 - 90)
        x, y = np.cos(a) * .66, np.sin(a) * .66
        i.poly(round_star(5, .32, .19, a0=k * 31, x=x, y=y), 1. if k % 2 else .88).disc(x, y, .09, .60)
    return i.poly(star(4, .36, .10)).poly(star(4, .17, .05, a0=-45), .84)


@icon
def fan():
    i = Ic()
    c = np.array([0, .74])
    A = np.radians(np.linspace(-165, -15, 13))
    for k in range(12):
        a, b = A[k], A[k + 1]
        i.poly([c + [np.cos(a) * .52, np.sin(a) * .52], c + [np.cos(a) * 1.62, np.sin(a) * 1.62 * .98], c + [np.cos(b) * 1.62, np.sin(b) * 1.62 * .98], c + [np.cos(b) * .52, np.sin(b) * .52]] * np.array([.62, 1.]), 1. if k % 2 else .80)
    for k in range(0, 13, 2):
        i.line([c, c + np.array([np.cos(A[k]) * .60 * .62, np.sin(A[k]) * .60])], .05, .66)
    return i.disc(0, .74, .11, .9).line([(0, .80), (.10, .98)], .06, .7)


@icon
def gangrim_skill():                                    # lantern of the last road
    i = Ic().line([(-.62, -.92), (.02, -.92), (.02, -.70)], .10, .84).poly([(-.42, -.52), (0, -.76), (.44, -.52)]).rrect(-.44, -.52, .48, .46, .16)
    i.rrect(-.32, -.42, .36, .34, .10, .40).poly(flame(.34, .02, -.02))
    i.poly([(-.34, .46), (.38, .46), (.24, .60), (-.20, .60)], .82)
    return i.line([(.02, .60), (.02, .96)], .07, .8).line([(-.10, .66), (-.14, .90)], .05, .8).line([(.14, .66), (.18, .90)], .05, .8)


@icon
def gangrim_burst():                                    # black hat of the messenger, burning
    i = Ic().poly(flame(.62, 0, -.42), .72).poly(flame(.34, .02, -.20), .94)
    t = np.linspace(0, 2 * np.pi, 90)
    i.poly(np.c_[.98 * np.cos(t), .46 + .22 * np.sin(t)]).poly([(-.34, .44), (-.27, -.14), (.27, -.14), (.34, .44)])
    i.poly(np.c_[.35 * np.cos(t), .46 + .08 * np.sin(t)], .60).line([(-.34, .36), (.34, .36)], .10, .60, cap=False)
    return i.line([(-.40, .62), (-.30, .90), (-.06, .98)], .05, .8).line([(.40, .62), (.30, .90), (.06, .98)], .05, .8)


@icon
def great():                                            # broad sword of the four tigers
    i = Ic().poly([(.96, -.96), (.86, -.52), (-.12, .42), (-.42, .12), (.52, -.86)])
    i.poly([(.96, -.96), (.86, -.52), (-.12, .42), (-.27, .27)], .80)
    for k in range(4):
        i.disc(.52 - k * .20, -.52 + k * .20, .045, .50)
    return i.line([(-.62, .10), (-.10, .62)], .14, .70).line([(-.40, .40), (-.78, .78)], .15, .86).disc(-.82, .82, .15)


@icon
def cook():                                             # iron pot, steam
    i = Ic().poly([(-.86, .06), (.86, .06), (.74, .60), (.44, .88), (-.44, .88), (-.74, .60)]).poly([(.10, .06), (.86, .06), (.74, .60), (.44, .88), (.14, .88)], .82)
    i.rrect(-1, -.06, 1, .14, .08, .92).poly([(-.70, -.06), (-.40, -.26), (.40, -.26), (.70, -.06)], .84).disc(0, -.30, .10)
    for x, a in ((-.34, .0), (.04, 1.), (.40, .4)):
        y = np.linspace(-.44, -.96, 20)
        i.line(np.c_[x + .07 * np.sin((y + a) * 11), y], .09, .9, w1=.04)
    return i


@icon
def fish():                                             # smelt from under the ice
    t = np.linspace(0, np.pi, 60)
    i = Ic().poly(np.r_[np.c_[-np.cos(t) * .74 - .14, -.34 * np.sin(t) ** .8], np.c_[np.cos(t) * .74 - .14, .34 * np.sin(t) ** .8]]).poly([(.46, 0), (.98, -.40), (.86, 0), (.98, .40)], .84)
    i.poly([(-.20, -.30), (.10, -.62), (.26, -.24)], .80).poly([(-.10, .30), (.08, .54), (.22, .24)], .80)
    i.line([(-.44, -.24), (-.36, 0), (-.44, .24)], .05, .60).disc(-.64, -.06, .07, .35)
    return i.line([(-.16, -.08), (.02, -.08)], .05, .66).line([(.02, .08), (.20, .08)], .05, .66)


@icon
def claw():                                             # the tiger's claw, capped with silver
    t = np.linspace(0, 1, 40)
    o = np.c_[-.52 + 1.30 * t, -.10 + 1.02 * t ** 2.1]
    q = np.c_[-.20 + .98 * t, -.52 + 1.44 * t ** 1.5]
    i = Ic().poly(np.r_[o, q[::-1]]).poly(np.r_[o, (o * .55 + q * .45)[::-1]], .80)
    i.poly([(-.62, -.02), (-.14, -.60), (-.34, -.78), (-.84, -.22)], .70).line([(-.56, -.06), (-.12, -.58)], .07, .95)
    return i.ring(-.66, -.62, .15, .07, .9)


@icon
def bell():                                             # the bell of the hermitage
    i = Ic().ring(0, -.80, .14, .08, .84).poly([(-.16, -.66), (.16, -.66), (.46, -.50), (.56, .10), (.64, .62), (-.64, .62), (-.56, .10), (-.46, -.50)])
    i.poly([(.10, -.66), (.16, -.66), (.46, -.50), (.56, .10), (.64, .62), (.26, .62), (.24, .0)], .80).line([(-.50, -.20), (.50, -.20)], .06, .60, cap=False).line([(-.60, .40), (.60, .40)], .06, .60, cap=False)
    i.disc(0, .10, .13, .62)
    for s in (-1, 1):
        i.line([(s * .84, -.10), (s * .92, .16), (s * .84, .42)], .07, .8)
    return i.disc(0, .76, .11, .9)


@icon
def sled():                                             # a child's sledge running downhill
    i = Ic().poly([(-.80, -.34), (.56, .18), (.48, .36), (-.88, -.16)]).line([(-.72, -.14), (-.80, .14)], .08, .78).line([(.20, .20), (.10, .48)], .08, .78)
    i.line([(-.98, .02), (.44, .60), (.74, .58), (.88, .34)], .10, .90).line([(.50, .20), (.80, -.10), (.60, -.50)], .05, .7)
    for x, y in ((-.52, .62), (-.16, .82), (-.84, .46)):
        i.poly(star(4, .13, .05, x=x, y=y), .9)
    return i


ORDER = ['wood', 'fire', 'earth', 'metal', 'water', 'sword', 'seed', 'coin',
         'hani_skill', 'danhwi_skill', 'mujin_skill', 'eunbyeol_skill', 'seolha_skill', 'food', 'kite', 'stamina',
         'dragon', 'danhwi_burst', 'mujin_burst', 'eunbyeol_burst', 'seolha_burst', 'chest', 'lantern', 'race',
         'quest', 'side', 'sotdae', 'npc', 'camp', 'wind', 'mask', 'arrow',
         'b_a', 'b_b', 'b_x', 'b_y', 't_l', 't_r', 'g_l', 'g_r',
         's_l', 's_r', 'c_l', 'c_r', 'b_menu', 'key', 'mouse', 'lock',
         'map', 'scroll', 'party', 'bag', 'gear', 'book', 'save', 'door',
         'hwando', 'woldo', 'brush', 'mallet', 'gakgung', 'shield', 'heart', 'check',
         'up', 'forge', 'eye', 'sail', 'isle', 'close', 'star', 'flower',
         'yeoul_skill', 'yeoul_burst', 'jaksal', 'hojin_skill', 'hojin_burst', 'chong', 'dodam_skill', 'dodam_burst',
         'twin', 'bari_skill', 'bari_burst', 'fan', 'gangrim_skill', 'gangrim_burst', 'great', 'cook',
         'fish', 'claw', 'bell', 'sled']

if __name__ == '__main__':
    from multiprocessing import Pool
    R = 12
    with Pool(4) as p:
        cells = p.map(_run := None or (lambda n: n), []) if False else [ICONS[n]().done() for n in ORDER]
    A = np.zeros((R * C, 8 * C, 4))
    A[..., :3] = 255
    for k, c in enumerate(cells):
        y, x = divmod(k, 8)
        A[y * C:y * C + C, x * C:x * C + C] = c
    Image.fromarray(A.round().astype(np.uint8), 'RGBA').save(sys.argv[1])
    print(len(ORDER), 'icons')
    bg = np.array([52, 70, 104.])
    k = A[..., 3:] / 255
    Image.fromarray((A[..., :3] * k + bg * (1 - k)).astype(np.uint8)).save('/tmp/claude-0/s/041975893881/scratchpad/v.png')
