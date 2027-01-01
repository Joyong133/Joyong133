"""Set dressing that belongs to this island: camps, waystones, lantern lines, floating islets, the island rim."""
from kit import *
from arch import rock, lantern, pot, RED
from flora import ico, tree, leaves
from ground import noise

ELEM = dict(earth='#f2c23c', wood='#3fae86', fire='#e2492f', metal='#e9edf2', water='#3a66c4')


def waystone(c):
    """round stone floor under a sotdae with one coloured ring"""
    K = Kit()
    a = np.linspace(0, 2 * np.pi, 33)[:-1]
    ring = lambda r, y: np.stack([np.sin(a) * r, np.full(32, y), np.cos(a) * r], 1)
    K.add(up(loft(np.array([ring(r, .22) for r in (.05, 1.2, 2.2, 3.1)]), True)), GRANITE, '#efe8da', 20)
    K.add(up(loft(np.array([ring(3.1, .10), ring(3.9, .08), ring(4.3, -.3)]), True)), STONES, '#f4eee2', 50)
    m = loft(np.array([ring(3.1, .22), ring(3.1, .09)]), True)
    K.add((m.v, m.f if (np.cross(m.v[m.f[0, 1]] - m.v[m.f[0, 0]], m.v[m.f[0, 2]] - m.v[m.f[0, 0]]) * m.v[m.f[0, 0]]).sum() > 0 else m.f[:, ::-1]), GRANITE, '#cfc6b6', 20)
    K.add(up(loft(np.array([ring(2.35, .235), ring(2.75, .235)]), True)), WHITE, c, 0, glow=True, coll=False)
    for i in range(5):
        b = i / 5 * 2 * np.pi
        K.add(cyl(.20, .20, .03, 12, np.sin(b) * 1.65, .215, np.cos(b) * 1.65), WHITE, list(ELEM.values())[i], 30, glow=True, coll=False)
        K.add(rock(40 + i, .42, .8), ROCK, '#d9cfbf', 25, xf=T(np.sin(b + .5) * 3.9, .05, np.cos(b + .5) * 3.9, i * 80), var=.2)
    return K


def lantern_line(A, B, n=6, sag=.7, seed=0):
    K = Kit()
    A, B = np.asarray(A, float), np.asarray(B, float)
    pos = lambda t: A + (B - A) * t - np.array([0, 4 * sag * t * (1 - t), 0])
    K.add(tube(np.array([pos(t) for t in np.linspace(0, 1, 14)]), .016, 4, up=(.1, 1, .05)), WHITE, '#4a3526', 60, coll=False)
    for i in range(n):
        p = pos((i + .5) / n)
        lantern(K, p[0], p[1] - .60, p[2], 1., *(('#d8412f', '#3b62b8') if i % 2 else ('#e9b23c', '#d8412f')))
    return K


def post(h=3.4):
    K = Kit()
    K.add(cyl(.10, .07, h, 7), PILLAR, '#a87a58', 50, uv='st', scale=(.5, 3))
    K.add(cyl(.15, .02, .14, 7, 0, h, 0), WHITE, '#d8412f', 40, coll=False)
    return K


def banner(c, h=4.2, seed=0):
    """tall festival flag"""
    K = Kit()
    K.add(cyl(.055, .035, h, 6), PILLAR, '#c99a6a', 50, uv='st', scale=(.4, 3))
    n = 9
    P = np.zeros((n, 3, 3))
    for i in range(n):
        for k in range(3):
            P[i, k] = (.06 + k * .34, h - .15 - i * .30, .05 * np.sin(i * .9 + k * .6))
    w = np.broadcast_to(np.arange(3)[None] * .45, (n, 3)).ravel()
    m = sheet(P)
    for f_ in (m, flip(m)):
        K.add(f_, CLOTH, c, 60, wind=w, coll=False, uv='st', scale=(1, 3))
    K.add(sphere((0, h + .06, 0), .08, 7, 5), WHITE, '#f2c23c', 60, coll=False)
    return K


def tent(seed=0):
    """goblin hut: hide and straw over bent poles"""
    K = Kit()
    r = np.random.default_rng(seed)
    n = 9
    R0, H = 1.55, 2.1
    a = np.linspace(.42, 2 * np.pi - .42, n * 2 + 1)
    top = np.array([.12, H, -.05])
    P = []
    for t in np.linspace(0, 1, 5):
        q = (1 - t) ** .8
        P.append(np.stack([np.sin(a) * R0 * q * (1 + .05 * np.cos(a * 5)), np.full(len(a), t ** .9 * H), np.cos(a) * R0 * q * (1 + .05 * np.cos(a * 5))], 1) + top * [1, 0, 1] * t)
    m = up(sheet(np.array(P)))
    K.add(m, THATCH, '#c9a06a', 50, uv='st', scale=(6, 2))
    K.add(flip(m), WEAVE, '#6b4a34', 50, coll=False, uv='st', scale=(6, 2))
    for i in range(0, len(a), 3):
        p = np.array([np.sin(a[i]) * R0 * 1.05, -.1, np.cos(a[i]) * R0 * 1.05])
        K.add(tube(np.array([p, p * [.45, 0, .45] + [.06, H * .62, 0], top + nz(p * [1, 0, 1]) * -.3 + [0, .55, 0]]), .045, 5, up=(.2, .1, 1)), PILLAR, '#8a6244', 50, coll=False)
    for s in (-1, 1):
        K.add(sphere((s * .72, 1.25 + .1 * s, 1.18), .13, 7, 5, scale=(1, 1.1, 1)), WHITE, '#f0e6d2', 60, coll=False)
    return K


def campfire(lit=True):
    K = Kit()
    for i in range(9):
        a = i / 9 * 2 * np.pi
        K.add(rock(60 + i, .20, .8), ROCK, '#b9afa2', 25, xf=T(np.cos(a) * .62, .02, np.sin(a) * .62, i * 50), coll=False)
    for i in range(5):
        a = i / 5 * 2 * np.pi
        K.add(tube(np.array([(np.cos(a) * .52, .05, np.sin(a) * .52), (np.cos(a) * .03, .55, np.sin(a) * .03)]), [.075, .05], 6, up=(0, .2, 1)), BARK, '#8a5a3c', 50, coll=False)
    K.add(cyl(.38, .30, .07, 9), WHITE, '#ff7a2a' if lit else '#3a3230', 40, glow=lit, coll=False)
    if lit:
        K.fires.append((0, .52, 0, 1.15))
    return K


def spikes(n=5, seed=0):
    K = Kit()
    r = np.random.default_rng(seed)
    for i in range(n):
        x = (i - n / 2 + .5) * .42
        h = 1.35 + r.random() * .5
        b = np.array([x, -.2, .3 + r.random() * .1])
        K.add(tube(np.array([b, b + [0, h * .85, -.45], b + [r.normal() * .05, h * 1.1, -.62]]), [.09, .08, .005], 6, up=(1, 0, .1)), PILLAR, '#b58a62', 50)
    K.add(tube(np.array([(-n * .24, .55, -.02), (n * .24, .60, -.04)]), .05, 5, up=(0, 1, 0)), PILLAR, '#8a6244', 50, coll=False)
    return K


def crate(s=.8):
    K = Kit()
    K.add(bx(s, s, s, bev=.03), PLANK, '#e0b88c', 20)
    for y in (0, s - .1):
        K.add(bx(s + .05, .10, s + .05, 0, y, 0), PLANK, '#a87a58', 0, coll=False)
    return K


def totem():
    """goblin totem: club, skull mask and cloth"""
    K = Kit()
    K.add(cyl(.12, .09, 2.6, 7), PILLAR, '#8a6244', 50)
    K.add(bx(1.3, .09, .09, 0, 2.05, 0), PILLAR, '#8a6244', 0, coll=False)
    K.add(sphere((0, 2.55, .06), .30, 10, 7, scale=(1, .95, .6)), WHITE, '#d8432f', 60, coll=False)
    for s in (-1, 1):
        K.add(cyl(.07, .0, .28, 6), WHITE, '#f2e2b8', 50, xf=T(s * .15, 2.76, .06, 0, 1, 0, -s * 18), coll=False)
        K.add(sphere((s * .11, 2.60, .24), .055, 7, 5), WHITE, '#ffe27a', 60, coll=False, glow=True)
        q = np.array([[(s * .55 - .16 + k * .16, 2.02 - i * .25, .05 + .02 * i) for k in range(3)] for i in range(4)])
        for f_ in (sheet(q), flip(sheet(q))):
            K.add(f_, CLOTH, ('#3b62b8', '#e9b23c')[s > 0], 50, wind=np.repeat(np.arange(4) * .3, 3), coll=False)
    return K


def camp(seed=0, n=2):
    """goblin camp around a fire, radius about 8 m"""
    K = Kit()
    r = np.random.default_rng(seed)
    K.merge(campfire())
    for i in range(n):
        a = i * 2.1 + r.random() * .4 + 2.2
        x, z = np.sin(a) * 5.6, np.cos(a) * 5.6
        K.merge(tent(seed + i), T(x, 0, z, np.degrees(np.arctan2(-x, -z)), 1.1))
    for i in range(3):
        a = r.random() * 6.28
        K.merge(crate(.6 + r.random() * .4), T(np.sin(a) * 4.2, 0, np.cos(a) * 4.2, r.random() * 90))
    for i in range(4):
        a = i * 1.57 + .5 + r.random() * .5
        K.merge(spikes(5, i), T(np.sin(a) * 8.6, 0, np.cos(a) * 8.6, np.degrees(a) + 180))
    K.merge(totem(), T(-3.2, 0, 3.0, 40))
    for i in range(3):
        a = i * 2.1 + 1
        K.add(tube(np.array([(np.sin(a) * 1.9 - np.cos(a) * .7, .16, np.cos(a) * 1.9 + np.sin(a) * .7), (np.sin(a) * 1.9 + np.cos(a) * .7, .16, np.cos(a) * 1.9 - np.sin(a) * .7)]), .17, 8, up=(0, 1, 0)), BARK, '#c9a07a', 50)
    return K


def islet(R=10., depth=1.3, seed=0, flat=.05, grass=('#74ad4c', '#a3bf57'), plate=0., rock_=('#a7999b', '#fff1da'), vines=('#6fa14a', '#8dba57', '#5b8f45'), turf=MOSS):
    """floating rock with a grassy top, ledges, hanging points and creepers. returns kit and a height function for the top"""
    r = np.random.default_rng(seed)
    o = r.random(2) * 100
    n = 36 if R < 16 else 72
    th = np.linspace(0, 2 * np.pi, n + 1)[:-1]
    c, s = np.cos(th), np.sin(th)
    lob = 1 + .13 * np.sin(3 * th + o[0]) + .08 * np.sin(5 * th + o[1]) + .03 * np.sin(11 * th + o[0])

    def top(x, z):
        y = (noise(x * .11 + o[0], z * .11 + o[1], 5) * .055 + noise(x * .3 + o[1], z * .3, 6) * .012) * R + .02 * R
        return y if not plate else lerp(.3, y * .5 + .3, smooth(plate, plate + 3, np.hypot(x, z)))
    K = Kit()
    P = []
    for q in (.02, .28, .52, .72, .86, .95, 1.0, 1.035, 1.03):
        x, z = c * lob * R * q, s * lob * R * q
        e = smooth(.84, 1., q)
        P.append(np.stack([x, top(x, z) * (1 - e * .4) - e * .05 * R - (.0, .10, .42)[max(0, (q > 1.) + (len(P) == 8))], z], 1))
    P = np.array(P)
    m = up(loft(P, True))
    k = noise(m.v[:, 0] * .16, m.v[:, 2] * .16, 9)[:, None] * .5 + .5
    K.add(m, turf, np.ones(3) * .5 + lerp(hexc(grass[0]), hexc(grass[1]), np.clip(k, 0, 1)) * .75, 70)
    # rock below: ledges, narrower and narrower
    rows = [(.0, .99), (.05, .955), (.13, 1.0), (.17, .90), (.29, .885), (.33, .74), (.47, .715), (.51, .55), (.66, .52), (.71, .34), (.85, .29), (1., .02)]
    lip = top(c * lob * R, s * lob * R) * .6
    B = []
    for t, q in rows:
        w = 1 + noise(c * 2.2 + o[0], s * 2.2 + t * 4., 7) * .13 + noise(c * 6 + o[1], s * 6 + t * 9., 8) * .06
        rr = lob * R * q * (w if t else 1)
        y = -.05 * R - t * depth * R * (1 + .20 * noise(c * 1.6 + o[1], s * 1.6 + o[0], 12)) + (noise(c * 5, s * 5 + t * 7, 13) * .03 * R if t else -.012 * R) + lip * (1 - t) ** 2
        B.append(np.stack([c * rr, y if t < 1 else np.full(n, y.mean()), s * rr], 1))
    m = flip(up(loft(np.array(B), True)))
    n_ = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    if (m.v[m.f].mean(1)[:, [0, 2]] * n_[:, [0, 2]]).sum() < 0:
        m = flip(m)
    tone = lambda y: lerp(hexc(rock_[0]), hexc(rock_[1]), np.clip(y / (depth * R) + 1.05, 0, 1) ** 1.3) * (1 + .07 * np.sin(y * 9 / R + o[0]))
    K.add(m, ROCK, tone(m.v[:, 1:2]), 32, scale=5.)
    for i in range(6 if R < 16 else 14):            # points that hang from the underside
        a, q = i * 2.4 + o[0], R * (.18 + .50 * r.random())
        L_, w = R * (.30 + .40 * r.random()), R * (.10 + .07 * r.random())
        y0 = -depth * R * (1.02 - q / R) ** .8 * .86
        g = lath([(.0, .5 * L_), (w * 1.1, .4 * L_), (w, 0), (w * .74, -.24 * L_), (w * .52, -.30 * L_), (w * .34, -.70 * L_), (.02, -L_)], 7)
        g.v = g.v * (1 + noise(g.v[:, 0] * 2 + i * 9, g.v[:, 1] * 1.4 + g.v[:, 2] * 2, 14)[:, None] * [.25, .06, .25]) + [np.cos(a) * q, y0, np.sin(a) * q]
        K.add(g, ROCK, tone(g.v[:, 1:2]), 30, scale=5.)
    if vines:                                       # creepers over the edge
        for i in range(int(R * 2.6)):
            a = i * 2.39996 + o[1]
            j = np.interp(a % (2 * np.pi), th, np.arange(n))
            b = lob[int(j) % n] * R
            L_ = R * (.12 + .42 * r.random() ** 1.6)
            m_ = max(4, int(L_ / .30))
            t = np.linspace(0, 1, m_)
            x, z = np.cos(a), np.sin(a)
            y = lip[int(j) % n] - .05 * R - L_ * t + .1
            out = b * 1.03 + .12 - .07 * b * np.clip(t * 2, 0, 1) * (R * .05 < 1)
            p = np.stack([x * out + np.sin(t * 5 + i) * .10, y, z * out + np.cos(t * 4 + i) * .10], 1)
            d = np.stack([x * .35 + np.sin(np.arange(m_) * 2.2 + i) * .8 * -z, np.full(m_, -.85), z * .35 + np.sin(np.arange(m_) * 2.2 + i) * .8 * x], 1)
            leaves(K, p, d, np.tile([[x, .35, z]], (m_, 1)), .95 * (1.1 - .5 * t), list(vines), 'leaf', seed * 31 + i, wind=t * .8, tip=.10)
    return K, top


def rim(height, rim_radius, layer=ROCK, lo='#7d7f96', hi='#efe3cf', turf='#cfc39a', top=MOSS):
    """rock wall and hanging underside of the main island"""
    n = 300
    th = np.linspace(0, 2 * np.pi, n + 1)[:-1]
    R = rim_radius(th)
    c, s = np.cos(th), np.sin(th)
    y0 = height(c * (R - 1.6), s * (R - 1.6))
    prof = [(1.5, -.45, 0), (-.5, .06, 0), (-1.3, -1.0, .3), (-.6, -4.5, .8), (1.8, -10, 1.6), (.6, -17, 2.4), (6, -26, 3.2), (12, -36, 4), (26, -50, 5), (48, -66, 6), (84, -88, 7), (130, -112, 8), (182, -138, 8), (232, -165, 6), (268, -190, 0)]
    P = []
    for i, (d, dy, a) in enumerate(prof):
        q = np.maximum(R - d, 4)
        nn = noise(c * q * .045 + 9, s * q * .045 + dy * .05, 31) * 1.6 + noise(c * q * .14 + 3, s * q * .14 + dy * .12, 32) * .7
        q = np.maximum(q + nn * a, 2)
        k = min(i / 5, 1.)
        yy = lerp(y0, 16 + (y0 - 16) * .25, k) + dy + noise(c * 7 + i, s * 7, 33) * a * .9
        P.append(np.stack([c * q, yy, s * q], 1))
    m = up(loft(np.array(P[:3]), True))
    K = Kit()
    K.add(m, top, turf, 40, scale=5)
    m = loft(np.array(P[2:]), True)
    d = (np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]]) * (m.v[m.f].mean(1) - [0, -60, 0])).sum()
    if d < 0:
        m.f = m.f[:, ::-1]
    y = m.v[:, 1]
    K.add(m, layer, lerp(hexc(lo) if isinstance(lo, str) else lo, hexc(hi) if isinstance(hi, str) else hi, np.clip((y[:, None] + 70) / 80, 0, 1)), 44, uv='st', scale=(150, 34))
    return K


def plaza():
    """festival floor: ring mosaic in the five colours with a big drum on a stand"""
    K = Kit()
    n = 48
    a = np.linspace(0, 2 * np.pi, n + 1)[:-1]
    ring = lambda r, y: np.stack([np.sin(a) * r, np.full(n, y), np.cos(a) * r], 1)
    K.add(up(loft(np.array([ring(r, .10) for r in (.02, 1.5, 3.0, 4.4)]), True)), GRANITE, '#efe6d6', 20)
    K.add(up(loft(np.array([ring(4.4, .10), ring(6.2, .07), ring(6.6, -.15)]), True)), STONES, '#f4eee2', 50)
    for r0, r1 in ((1.35, 1.5), (4.15, 4.4)):
        K.add(up(loft(np.array([ring(r0, .118), ring(r1, .118)]), True)), WHITE, '#8f7f74', 0, coll=False)
    cols = list(ELEM.values())
    for i in range(5):
        c = i / 5 * 2 * np.pi
        b = np.linspace(c - .50, c + .50, 12)
        P = np.array([np.stack([np.sin(b) * q, np.full(12, .112), np.cos(b) * q], 1) for q in (1.7, 2.8, 3.95)])
        K.add(up(sheet(P)), GRANITE, hexc(cols[i]) * .75 + .18, 0, coll=False)
        K.add(up(sheet(np.array([np.stack([np.sin(b[2:-2]) * q, np.full(8, .122), np.cos(b[2:-2]) * q], 1) for q in (2.2, 3.4)]))), WHITE, hexc(cols[i]) * .5 + .45, 0, coll=False)
    # taegeuk in the middle: both halves as polar grids that share the winding border and never overlap
    g = np.linspace(np.pi / 2, 0, 9)
    for s, c in ((0, '#c9402f'), (np.pi, '#2f57a8')):
        P = []
        for f in g:
            b = np.linspace(f, np.pi + f, 13) + s + np.radians(20)
            P.append(np.stack([np.cos(b) * np.cos(f) * 1.35, np.full(13, .122), -np.sin(b) * np.cos(f) * 1.35], 1))
        K.add(up(sheet(np.array(P))), WHITE, c, 0, coll=False)
    return K


def drum():
    """great drum on a red stand"""
    K = Kit()
    for x in (-.95, .95):
        K.add(bx(.16, 2.5, .16, x, 0, 0, .02), WHITE, '#b8432e', 20)
        K.add(bx(.18, .14, 1.5, x, 0, 0, .02), WHITE, '#b8432e', 20)
        K.add(sphere((x, 2.58, 0), .12, 8, 6), WHITE, '#f2c23c', 60, coll=False)
    K.add(bx(2.3, .14, .14, 0, 2.2, 0, .02), WHITE, '#3d9484', 20, coll=False)
    K.add(bx(2.0, .10, .12, 0, .35, 0), WHITE, '#3d9484', 0, coll=False)
    m = lath([(.70, -.42), (.80, -.20), (.82, 0), (.80, .20), (.70, .42)], 20)
    K.add(m, DANCHEONG, '#ffffff', 50, xf=T(0, 1.32, 0, 0, 1, 90), uv='st', scale=(6, 1.2))
    for s in (-1, 1):
        d = cyl(.70, .70, .02, 20)
        K.add(d, WHITE, '#f0dfb8', 30, xf=T(0, 1.32, s * .42, 0, 1, 90))
        K.add(cyl(.28, .28, .02, 16), WHITE, '#c9402f' if s > 0 else '#2f57a8', 30, xf=T(0, 1.32, s * .43, 0, 1, 90), coll=False)
    return K
