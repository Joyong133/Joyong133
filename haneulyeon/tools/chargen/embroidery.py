"""Embroidery and hand painted motifs for costumes. Every motif paints into a Sheet: colour, coverage and gold thread.
Coordinates are metres on the cloth, v pointing up."""
import numpy as np
from mesh import smooth, lerp
from paint import C, aa, vnoise, fbm

E = .00045                    # soft edge of a stitch


class Sheet:
    def __init__(self, u, v):
        self.u, self.v = np.asarray(u, float), np.asarray(v, float)
        self.rgb = np.zeros((len(self.u), 3))
        self.a = np.zeros(len(self.u))
        self.g = np.zeros(len(self.u))

    def put(self, col, k, gold=False):
        k = np.clip(k, 0, 1)
        col = C(col) if isinstance(col, str) else np.asarray(col, float)
        self.rgb = lerp(self.rgb, col, k[:, None])
        self.a = np.maximum(self.a, k)
        self.g = self.g * (1 - k)

    def gold(self, k):
        self.g = np.maximum(self.g, np.clip(k, 0, 1))

    def on(self, rgb, k=1.):
        """lay the sheet over cloth of colour rgb; gold is left for gild()"""
        return lerp(rgb, self.rgb, (self.a * k)[:, None])

    def near(self, x, y, r):
        return np.nonzero((np.abs(self.u - x) < r) & (np.abs(self.v - y) < r))[0]


def _loc(sh, ii, x, y, ang):
    a = np.radians(ang)
    du, dv = sh.u[ii] - x, sh.v[ii] - y
    return du * np.cos(a) + dv * np.sin(a), dv * np.cos(a) - du * np.sin(a)


def _sub(sh, ii, col, k):
    k = np.clip(k, 0, 1)
    col = C(col) if isinstance(col, str) else np.asarray(col, float)
    sh.rgb[ii] = lerp(sh.rgb[ii], col, k[:, None])
    sh.a[ii] = np.maximum(sh.a[ii], k)
    sh.g[ii] = sh.g[ii] * (1 - k)


def _gold(sh, ii, k):
    sh.g[ii] = np.maximum(sh.g[ii], np.clip(k, 0, 1))


def petal(sh, x, y, ang, L, W, base, tip, line=True, notch=0., thread=True):
    """one petal from (x, y) along ang (degrees, 0 = +u)"""
    ii = sh.near(x, y, L * 1.25)
    if not len(ii):
        return
    p, q = _loc(sh, ii, x, y, ang)
    t = np.clip(p / L, 0, 1)
    w = W * np.sin(np.pi * np.clip(t, 1e-6, 1) ** .72) ** .62
    end = L * (1 - notch * np.exp(-(q / (W * .30)) ** 2))
    d = np.maximum(np.abs(q) - w, np.maximum(p - end, -p))
    k = aa(d, E)
    col = lerp(C(base), C(tip), smooth(.15, .95, t)[:, None])
    if thread:                 # satin stitch: fine rays along the petal
        col = col * (1 - .10 * smooth(.2, .9, np.abs(((np.arctan2(q, p + L * .25) * 38) % 1) - .5) * 2))[:, None]
    _sub(sh, ii, col, k)
    if line:
        _gold(sh, ii, aa(np.abs(d + .0005) - .00055, E) * (t > .02))


def blossom(sh, x, y, R, base, tip, n=5, rot=0., rings=1, heart='#f6d27a', notch=.10):
    """plum or peony: rings of petals and a gold heart"""
    for r in range(rings):
        k = 1 - r * .30
        for i in range(n + (rings - 1 - r)):
            a = rot + (i + .5 * (r % 2)) * 360 / (n + (rings - 1 - r))
            petal(sh, x, y, a, R * k, R * k * (.46 if n <= 5 else .36), base, tip, notch=notch)
    ii = sh.near(x, y, R)
    p, q = _loc(sh, ii, x, y, rot)
    d, a = np.hypot(p, q), np.arctan2(q, p)
    ray = aa(np.abs(np.sin(a * n)) * d - .0006, E) * (d < R * .40) * (d > R * .10)
    dots = aa(np.hypot(((a / (2 * np.pi) * n * 2) % 1 - .5) * d * np.pi / n, d - R * .42) - .0010, E)
    _gold(sh, ii, np.maximum(ray, dots))
    _sub(sh, ii, heart, aa(d - R * .12, E))


def leaf(sh, x, y, ang, L, W, base, tip):
    petal(sh, x, y, ang, L, W, base, tip)
    ii = sh.near(x, y, L)
    p, q = _loc(sh, ii, x, y, ang)
    _gold(sh, ii, aa(np.maximum(np.abs(q) - .0005, np.maximum(p - L * .86, -p)), E))


def bough(sh, pts, w0, w1, col, gold=False):
    """tapering branch through points"""
    P = np.asarray(pts, float)
    n = 40
    t = np.linspace(0, 1, len(P))
    s = np.linspace(0, 1, n)
    from scipy.interpolate import CubicSpline
    Q = CubicSpline(t, P)(s) if len(P) > 2 else np.stack([np.interp(s, t, P[:, k]) for k in (0, 1)], 1)
    c = (Q.min(0) + Q.max(0)) / 2
    r = np.abs(Q - c).max() + w0 * 2
    ii = sh.near(c[0], c[1], r)
    if not len(ii):
        return
    u, v = sh.u[ii], sh.v[ii]
    d = np.full(len(ii), 9.)
    for (a, b, k) in zip(Q[:-1], Q[1:], s[:-1]):
        e = b - a
        h = np.clip(((u - a[0]) * e[0] + (v - a[1]) * e[1]) / max(e @ e, 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(u - a[0] - e[0] * h, v - a[1] - e[1] * h) - lerp(w0, w1, k + h / n))
    if gold:
        _gold(sh, ii, aa(d, E))
    else:
        _sub(sh, ii, col, aa(d, E))


def swallow(sh, x, y, s, ang=0., flip=1, dark='#1f3a5c', sheen='#3f7f9c', belly='#fbf4e8', throat='#d9493f'):
    """a swallow in flight, s = body length"""
    ii = sh.near(x, y, s * 1.7)
    if not len(ii):
        return
    p, q = _loc(sh, ii, x, y, ang)
    p, q = p / s, q * flip / s
    e = E / s
    out = np.full(len(ii), 9.)

    def shape(d, col):
        nonlocal out
        _sub(sh, ii, col, aa(d, e))
        out = np.minimum(out, d)
    # forked tail: two long streamers
    for g in (-1, 1):
        t = np.clip((-.30 - p) / .80, 0, 1)
        m = g * (.035 + .20 * t ** 1.6)
        shape(np.where((p < -.28) & (p > -1.10), np.abs(q - m) - (.045 * (1 - t) ** .8 + .006), 9), dark)
    # wings: scythes swept back
    for g, L in ((1, 1.05), (-1, .92)):
        t = np.clip(q * g / L, 0, 1)
        lead = .20 - .10 * t - .62 * t ** 2.2
        chord = .30 * (1 - t) ** .75 + .02
        d = np.maximum(p - lead, lead - chord - p)
        d = np.maximum(d, np.maximum(-q * g, q * g - L))
        shape(d, lerp(C(sheen), C(dark), smooth(0, .8, np.abs(((lead - p) / np.maximum(chord, .01) * 4) % 1 - .5) * 2)[:, None]))
    # body
    w = .125 * np.sqrt(np.clip(1 - ((p - .02) / .42) ** 2, 0, 1)) + .0
    shape(np.where(np.abs(p - .02) < .42, np.abs(q) - w, 9), dark)
    _sub(sh, ii, belly, aa(np.where(np.abs(p - .02) < .36, np.abs(q + .02) - w * .52, 9), e))
    shape(np.hypot((p - .40) / 1.15, q) - .105, dark)
    _sub(sh, ii, throat, aa(np.hypot((p - .37) / 1.2, q + .02) - .060, e))
    shape(np.where((p > .50) & (p < .60), np.abs(q) - .030 * (.60 - p) / .10, 9), '#e8b04a')
    _gold(sh, ii, aa(np.abs(out * s + .0002) - .00055, E))


def pine(sh, x, y, s, lean=1, bark='#4a3b34', green='#4e7566', light='#8fb59a'):
    """an old pine: bent trunk, flat clouds of needles"""
    P = [(0, 0), (.10, .28), (-.04, .55), (.16, .82), (.10, 1.0)]
    tr = [(x + a * s * lean, y + b * s) for a, b in P]
    bough(sh, tr, .040 * s, .014 * s, bark)
    for a, b, c, d in ((.10, .30, .46, .46), (-.02, .52, -.40, .66), (.12, .74, .50, .86), (.10, .9, -.22, 1.02)):
        bough(sh, [(x + a * s * lean, y + b * s), (x + (a + c) / 2 * s * lean, y + ((b + d) / 2 + .03) * s), (x + c * s * lean, y + d * s)], .016 * s, .008 * s, bark)
    for a, b, w in ((.46, .48, .24), (.24, .44, .17), (-.38, .68, .22), (-.18, .64, .15), (.48, .88, .20), (.26, .92, .19), (-.20, 1.04, .19), (.08, 1.08, .24)):
        fan(sh, x + a * s * lean, y + b * s, w * s, green, light)


def fan(sh, x, y, r, green, light):
    ii = sh.near(x, y, r * 1.2)
    if not len(ii):
        return
    p, q = _loc(sh, ii, x, y - r * .20, 0)
    a, d = np.arctan2(q, p), np.hypot(p, q * 1.55)
    k = aa(d - r * (.90 + .10 * np.abs(np.cos(a * 9))), E) * (q > -.10 * r)
    col = lerp(C(green), C(light), (smooth(.3, 1., d / r) * .7 * smooth(.25, .75, np.abs(((a * 11) % 1) - .5) * 2))[:, None])
    _sub(sh, ii, col, k)
    _gold(sh, ii, aa(np.abs(d - r * .97) - .0006, E) * (q > -.05 * r) * .8)


def inkhills(sh, top, base, W, cols, seed=1, mist=.55, gold=.0009):
    """layers of mountains, far to near, each dissolving into mist at its foot. repeats every W metres"""
    n = len(cols)
    for k, col in enumerate(cols):
        z = k / max(n - 1, 1)
        h = (top - base) * (1 - .58 * z)
        f = 1 + k
        u = sh.u / W * (2 * f)
        # ridges: sharp peaks with worn shoulders; whole periods keep the seam closed
        r = 0
        for o, (m, a) in enumerate(((1, 1.), (2, .42), (5, .16), (9, .07))):
            ph = (u * m + .37 * (k + 1) * (o + 1) + seed * .13) % 1
            r = r + a * (1 - np.abs(ph - .5) * 2) ** 1.25
        rim = base + h * (.22 + .78 * r / 1.45)
        d = sh.v - rim
        fall = smooth(rim - h * (mist + .35), rim, sh.v)
        rib = 1 - .22 * smooth(.35, .9, np.abs(((u * 5 + (rim - sh.v) / h * 1.3 + .7 * vnoise(sh.u * 60, sh.v * 40, k)) % 1) - .5) * 2) * smooth(-.6, 0, d / h)
        c = C(col) * rib[:, None]
        kk = aa(d, E) * (sh.v > base - .02) * fall
        sh.put(c, kk)
        if gold:
            sh.gold(aa(np.abs(d) - gold, E) * (sh.v > base) * (.55 + .45 * z))


def sundisc(sh, x, y, r, col='#d8523f'):
    ii = sh.near(x, y, r * 1.4)
    p, q = _loc(sh, ii, x, y, 0)
    d = np.hypot(p, q)
    _sub(sh, ii, col, aa(d - r, E))
    _gold(sh, ii, aa(np.abs(d - r * 1.12) - .0006, E))


def star(sh, x, y, r, n=5, rot=0., inner=.42):
    ii = sh.near(x, y, r * 1.3)
    if not len(ii):
        return
    p, q = _loc(sh, ii, x, y, rot)
    a, d = np.arctan2(p, q), np.hypot(p, q)
    k = np.abs(((a / (2 * np.pi) * n) % 1) - .5) * 2
    _gold(sh, ii, aa(d - r * lerp(inner, 1, k ** 1.6), E))


def constellation(sh, x, y, s, pts, links, r=.0062, flip=1, rot=0.):
    """gold stars joined by thread"""
    a = np.radians(rot)
    P = np.array([((p[0] * np.cos(a) - p[1] * np.sin(a)) * s * flip + x, (p[0] * np.sin(a) + p[1] * np.cos(a)) * s + y) for p in pts])
    for i, j in links:
        bough(sh, [P[i], P[j]], .00065, .00065, None, gold=True)
    for k, (p, q) in enumerate(zip(P, pts)):
        star(sh, p[0], p[1], r * (q[2] if len(q) > 2 else 1.), 5 if k % 3 else 4, inner=.42 if k % 3 else .28)


DIPPER = ([(0, 0, 1.1), (.22, .10), (.42, .06), (.60, .16, 1.2), (.62, .40), (.92, .44, 1.1), (.94, .16)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)])
CROWN = ([(0, 0), (.14, -.20), (.38, -.28, 1.4), (.62, -.20), (.76, .02)], [(0, 1), (1, 2), (2, 3), (3, 4)])
RABBIT = ([(0, 0, 1.2), (.26, .10), (.44, .34, .9), (.52, .62, .8), (.38, .12), (.62, -.02, 1.2), (.50, -.24), (.16, -.24)], [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (5, 6), (6, 7), (7, 0)])


def flamewheel(sh, x, y, R, cols=('#e2472c', '#ff9a3c', '#f6d27a'), n=3, back='#241d2a'):
    """three commas of fire chasing one another inside a ring"""
    ii = sh.near(x, y, R * 1.45)
    if not len(ii):
        return
    p, q = _loc(sh, ii, x, y, 0)
    d, a = np.hypot(p, q), np.arctan2(q, p)
    e = E
    # licking flames outside the ring
    f = np.abs(((a / (2 * np.pi) * 18 + (d / R - 1) * 1.6) % 1) - .5) * 2
    _sub(sh, ii, cols[0], aa(d - R * (1.08 + .24 * f ** 1.3), e))
    _sub(sh, ii, cols[1], aa(d - R * (1.05 + .14 * f ** 1.5), e))
    _sub(sh, ii, back, aa(d - R, e))
    for k in range(n):
        th = 2 * np.pi * k / n
        w = (a - th - 1.9 * np.clip(d / R, 0, 1)) % (2 * np.pi)
        m = (w < 2 * np.pi / n)
        edge = np.minimum(w, 2 * np.pi / n - w) * d
        _sub(sh, ii, lerp(C(cols[k % 3]) * .80, C(cols[k % 3]), smooth(0, 1, d / R)[:, None]), m * aa(d - R * .90, e) * aa(-edge + .0008, e))
        _gold(sh, ii, aa(np.abs(edge) - .0009, e) * (d < R * .90) * m)
    _gold(sh, ii, np.maximum(aa(np.abs(d - R * .95) - .0013, e), aa(np.abs(d - R * 1.04) - .0008, e)))


def flake(sh, x, y, r, col='#dff0ff', rot=0., k=1.):
    """six-armed snow crystal"""
    ii = sh.near(x, y, r * 1.2)
    if not len(ii):
        return
    p, q = _loc(sh, ii, x, y, rot)
    d, a = np.hypot(p, q), np.arctan2(q, p)
    a = np.abs((a + np.pi / 6) % (np.pi / 3) - np.pi / 6)
    u, v = d * np.cos(a), d * np.sin(a)
    w = max(.055 * r, .0006)
    m = np.maximum(np.abs(v) - w, u - r)
    for t, l in ((.38, .26), (.62, .30), (.84, .16)):
        s, c = np.sin(np.pi / 3), np.cos(np.pi / 3)
        uu, vv = (u - t * r) * c + v * s, v * c - (u - t * r) * s
        m = np.minimum(m, np.maximum(np.abs(vv) - w * .85, np.maximum(uu - l * r, -uu)))
    m = np.minimum(m, np.abs(u - .22 * r) - w * .7)
    m = np.maximum(m, d - r)
    _sub(sh, ii, col, aa(m, E) * k)


def cloudlet(sh, x, y, s, cols=('#fff6ea', '#f3b9a8', '#e0705c'), flip=1):
    """lucky cloud: three curled heads and a trailing foot, each in three rims of colour"""
    ii = sh.near(x, y, s * 1.2)
    if not len(ii):
        return
    p, q = _loc(sh, ii, x, y, 0)
    p, q = p * flip / s, q / s
    e = E / s
    heads = ((-.34, .0, .24), (.02, .12, .32), (.38, .0, .22))
    d = np.full(len(ii), 9.)
    for cx, cy, r in heads:
        d = np.minimum(d, np.hypot(p - cx, q - cy) - r)
    d = np.minimum(d, np.maximum(np.abs(q + .16) - .10 * np.clip(1.1 - np.abs(p), 0, 1), np.abs(p) - 1.0))
    for k, c in enumerate(cols[::-1]):
        _sub(sh, ii, c, aa(d + .055 * k, e))
    g = aa(np.abs(d) - .0007 / s, e)
    for cx, cy, r in heads:
        rr, a = np.hypot(p - cx, q - cy), np.arctan2(q - cy, p - cx)
        sp = np.abs(rr - r * (.30 + .42 * ((a + np.pi) / (2 * np.pi))))
        g = np.maximum(g, aa(sp - .0006 / s, e) * (rr < r * .86))
    _gold(sh, ii, g)


def _inside(px, py, P):
    """which points lie in the closed polygon P"""
    out = np.zeros(len(px), bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        k = (a[1] > py) != (b[1] > py)
        x = a[0] + (py - a[1]) / (b[1] - a[1] + 1e-12) * (b[0] - a[0])
        out ^= k & (px < x)
    return out


def breaker(sh, x, y, s, cols=('#1e5f9a', '#2fb6bd', '#a5ebe2'), foam='#ffffff', flip=1, gold=True):
    """a great wave with a curling head, standing on y; s = its height"""
    from mesh import spline
    ii = sh.near(x, y + s * .4, s * 1.9)
    if not len(ii):
        return
    u, v = (sh.u[ii] - x) * flip / s, (sh.v[ii] - y) / s
    e = E / s
    top = spline([(-1.55, 0, 0), (-.95, .13, 0), (-.40, .50, 0), (.02, .86, 0), (.42, 1.0, 0), (.74, .86, 0), (.82, .60, 0), (.66, .45, 0), (.50, .55, 0)], 60)[:, :2]
    low = spline([(.50, .55, 0), (.36, .66, 0), (.20, .52, 0), (.14, .26, 0), (.34, .06, 0), (.80, 0, 0)], 30)[:, :2]
    P = np.vstack([top, low[1:]])
    a = _inside(u, v, P)
    d = np.full(len(u), 9.)
    for p, q in zip(P[:-1], P[1:]):
        w = q - p
        h = np.clip(((u - p[0]) * w[0] + (v - p[1]) * w[1]) / max(w @ w, 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(u - p[0] - w[0] * h, v - p[1] - w[1] * h))
    k = np.maximum(a * 1., aa(d, e))
    # bands of water run with the back of the wave
    g = np.clip(d / .34, 0, 1)
    c = lerp(C(cols[2]), C(cols[1]), smooth(.0, .45, g)[:, None])
    c = lerp(c, C(cols[0]), smooth(.45, 1., g)[:, None])
    _sub(sh, ii, c, k)
    for r, w in ((.085, .012), (.165, .010), (.245, .008)):
        _sub(sh, ii, foam, aa(np.abs(d - r) - w, e) * a * (v > .05) * .85)
    _sub(sh, ii, foam, aa(d - .030, e) * (k > 0) * (v > .02))
    # foam breaks from the head in round drops
    for cx, cy, r in ((.44, 1.00, .075), (.60, .965, .080), (.745, .86, .085), (.815, .715, .075), (.79, .57, .062), (.70, .47, .050), (.96, .80, .030), (.93, .58, .026), (1.03, .68, .020), (.26, .96, .060)):
        _sub(sh, ii, foam, aa(np.hypot(u - cx, v - cy) - r, e))
    if gold:
        _gold(sh, ii, aa(np.abs(d - .034) - .0007 / s, e) * ~a * (v > .03) * (u < .30))


def fishy(sh, x, y, s, ang=0., cols=('#ff8a68', '#ffd9c0', '#ffffff'), flip=1):
    """a round little fish, s = body length"""
    ii = sh.near(x, y, s * .9)
    if not len(ii):
        return
    p, q = _loc(sh, ii, x, y, ang)
    p, q = p / s, q * flip / s
    e = E / s
    w = .235 * np.sin(np.pi * np.clip((.5 - p) / .86, 0, 1) ** .78)
    body = np.where((p < .5) & (p > -.36), np.abs(q) - w, 9)
    t = np.clip((-.26 - p) / .26, 0, 1)
    tail = np.where((p < -.24) & (p > -.52), np.abs(q) - (.045 + .19 * t) + .10 * smooth(.6, 1., t) * (np.abs(q) < .06), 9)
    fin = np.maximum(np.abs(p - .02) - .17, np.maximum(q - .31 - .10 * p, -q + .15))
    sub = np.maximum(np.abs(p + .02) - .10, np.maximum(-q - .29, q + .14))
    d = np.minimum(np.minimum(body, tail), np.minimum(fin, sub))
    _sub(sh, ii, cols[0], aa(d, e))
    _sub(sh, ii, cols[1], aa(np.maximum(body + .05, q + .01), e))
    sc = aa(np.abs(np.hypot(((p * 9 + .5 * (np.floor(q * 11) % 2)) % 1 - .5), (q * 11) % 1) - .48) - .06, .05) * (body < -.03) * (p < .22)
    _sub(sh, ii, cols[2], sc * .7)
    _sub(sh, ii, cols[2], aa(np.hypot(p - .33, q - .05) - .052, e))
    _sub(sh, ii, '#1b2340', aa(np.hypot(p - .335, q - .05) - .030, e))
    _gold(sh, ii, aa(np.abs(d + .0002) - .0006 / s, e))


def scallop(sh, x, y, r, rot=90., cols=('#ff9a7c', '#fff1e4'), n=9):
    """a fan shell, its hinge at (x, y), opening towards rot"""
    ii = sh.near(x, y, r * 1.25)
    if not len(ii):
        return
    p, q = _loc(sh, ii, x, y, rot)
    a, d = np.arctan2(q, p), np.hypot(p, q)
    f = np.abs(((a / np.radians(132) * n + .5) % 1) - .5) * 2
    rim = r * (.94 + .06 * (1 - f ** 2)) * (1 - .16 * (np.abs(a) / np.radians(66)) ** 2.2)
    k = np.maximum(aa(d - rim, E) * (np.abs(a) < np.radians(66)), aa(np.maximum(np.abs(q) - r * .24, np.abs(p - r * .04) - r * .10), E))
    col = lerp(C(cols[0]), C(cols[1]), smooth(.15, 1., d / r)[:, None]) * (1 - .22 * smooth(.55, 1., f))[:, None]
    _sub(sh, ii, col, k)
    _gold(sh, ii, np.maximum(aa(np.abs(d - rim) - .0006, E) * (np.abs(a) < np.radians(66)), aa((1 - f) * d * .09 - .0005, E) * (d < rim) * (d > r * .2) * (np.abs(a) < np.radians(62)) * .8))


def seastar(sh, x, y, r, rot=0., cols=('#ff7d5c', '#ffc9a8')):
    """a soft five-armed star"""
    ii = sh.near(x, y, r * 1.2)
    if not len(ii):
        return
    p, q = _loc(sh, ii, x, y, rot)
    a, d = np.arctan2(p, q), np.hypot(p, q)
    k = np.abs(((a / (2 * np.pi) * 5) % 1) - .5) * 2
    rim = r * lerp(.36, 1., k ** 2.1)
    _sub(sh, ii, lerp(C(cols[1]), C(cols[0]), smooth(.0, .9, d / r)[:, None]), aa(d - rim, E))
    _sub(sh, ii, cols[1], aa((1 - k) * d - .0009, E) * (d < rim * .88) * .8)
    _gold(sh, ii, aa(np.abs(d - rim) - .00055, E))
