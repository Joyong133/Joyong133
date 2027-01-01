"""Korean buildings and props. Front looks towards +Z, origin on the ground."""
from kit import *

WOOD, OLD, PALE = '#ffffff', '#b9a08c', '#ffe9cf'
RED = '#b8432e'


def roof(K, W, D, y0, H, kind='hip', G=.62, over=0., lift=.42, layer=TILE, rows=True, ridge=True, sp=.30, fancy=False, wall='#efe4cd', rafters=True, dan=False, tint='#ffffff'):
    """curved tiled roof over a W x D eave rectangle. kind: 'gable' | 'hip' | 'mix' (hip and gable)"""
    W, D = W / 2, D / 2
    tg = dict(gable=0., mix=.46, hip=1.)[kind]
    Rx = dict(gable=W, mix=W - D * tg * .92, hip=max(W - D, W * .28))[kind]
    hgt = lambda t: H * (.50 * t + .50 * t * t)

    def halfw(t):
        return Rx if kind == 'gable' else np.where(t < tg, lerp(W, Rx, np.minimum(t / tg, 1)), Rx)

    def lf(c, t):
        return lift * np.abs(c) ** 3.2 * (1 - np.minimum(t * 1.4, 1)) ** 2

    def front(x, t, s):
        hw = halfw(t)
        c = np.clip(x / np.maximum(hw, .01), -1, 1)
        return np.stack([x, y0 + hgt(t) + lf(c, t), s * D * (1 - t) * (1 + .045 * np.abs(c) ** 3 * (1 - t))], -1)

    def side(z, t, s):
        d = D * (1 - t)
        c = np.clip(z / np.maximum(d, .01), -1, 1)
        return np.stack([s * (halfw(t) * (1 + .03 * np.abs(c) ** 3 * (1 - t))), y0 + hgt(t) + lf(c, t), z], -1)
    ts = np.unique(np.r_[np.linspace(0, 1, 7), tg]) if kind == 'mix' else np.linspace(0, 1, 7)
    under = '#5e3f2b' if not dan else '#2f7f74'
    for s in (-1, 1):
        g = np.linspace(-1, 1, 11)
        P = np.array([front(g * halfw(t), np.full(11, t), s) for t in ts])
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, 5], axis=0), axis=1))])
        m = up(sheet(P))
        uv = np.stack([P[..., 0] / (sp * 4), np.repeat(-L[:, None], 11, 1) / (sp * 4)], -1).reshape(-1, 2)
        K.add(m, layer, tint, 60, uv=uv)
        q = P.copy()
        q[..., 1] -= .10
        K.add(flip(up(sheet(q))), WHITE, under, 60, coll=False)
        e = np.array([P[0], q[0]])
        K.add(sheet(e if s > 0 else e[:, ::-1]), WHITE, '#4a5560', 60, coll=False)
        if kind != 'gable':
            tt = ts[ts <= tg + 1e-6]
            P = np.array([side(g * D * (1 - t), np.full(11, t), s) for t in tt])
            L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, 5], axis=0), axis=1))])
            uv = np.stack([P[..., 2] / (sp * 4), np.repeat(-L[:, None], 11, 1) / (sp * 4)], -1).reshape(-1, 2)
            K.add(up(sheet(P)), layer, tint, 60, uv=uv)
            q = P.copy()
            q[..., 1] -= .10
            K.add(flip(up(sheet(q))), WHITE, under, 60, coll=False)
            e = np.array([P[0], q[0]])
            K.add(sheet(e if s < 0 else e[:, ::-1]), WHITE, '#4a5560', 60, coll=False)
        if kind == 'mix' or kind == 'gable':
            t = np.linspace(tg, 1, 6)
            a = np.stack([np.full(6, s * (Rx - .05)), y0 + hgt(t) - .02, D * (1 - t)], 1)
            b = a * [1, 1, -1]
            c = np.array([a, (a + b) / 2, b]) if s < 0 else np.array([b, (a + b) / 2, a])
            K.add(sheet(c), PLASTER if not dan else WHITE, wall if not dan else '#b8432e', 60, coll=False)
            for zz in (-1, 1):
                e = np.stack([np.full(6, s * (Rx + .02)), y0 + hgt(t) - .10, zz * D * (1 - t)], 1)
                K.add(tube(e, .075, 4, up=(1, 0, 0), cap=True), PILLAR, '#c99a70', 60, coll=False)
    if rows:
        tc = '#7d8b95'

        def row(P, up_):
            T_, B, N = frames(P, up_)
            pr = np.array([(-.070, -.01), (-.045, .062), (.045, .062), (.070, -.01)])
            R = P[:, None] + B[:, None] * pr[None, :, :1] + N[:, None] * pr[None, :, 1:]
            m = up(sheet(R))
            sh = .92 + .16 * ((np.arange(len(P)) % 2)[:, None] * np.ones((1, 4))).ravel() * 0
            K.add(m, WHITE, tc, 75, coll=False, var=.22, shade=sh)
            a = P[0] + N[0] * .018 + T_[0] * -.012
            n = -T_[0]
            an = np.linspace(0, 2 * np.pi, 7)[:-1]
            v = np.vstack([a[None], a + .078 * (B[0] * np.cos(an)[:, None] + N[0] * np.sin(an)[:, None])])
            f = np.array([(0, i + 1, (i + 1) % 6 + 1) for i in range(6)])
            if np.cross(v[2] - v[0], v[1] - v[0]) @ n > 0:
                f = f[:, ::-1]
            K.add((v, f), WHITE, '#93a1aa', 0, coll=False)
        for s in (-1, 1):
            for x in np.arange(-W + sp / 2, W, sp):
                te = 1. if abs(x) <= Rx else float(tg * (W - abs(x)) / max(W - Rx, .01))
                if te < .08:
                    continue
                t = np.linspace(0, te, 6 if te > .5 else 4)
                row(front(np.full(len(t), x), t, s), (0, 1, 0))
            if kind != 'gable':
                for z in np.arange(-D + sp / 2, D, sp):
                    te = min(tg, 1 - abs(z) / D)
                    if te < .08:
                        continue
                    t = np.linspace(0, te, 5 if te > .4 else 3)
                    row(side(np.full(len(t), z), t, s), (0, 1, 0))
    if ridge:
        rc, wc = '#5b6872', '#efe9dc'
        x = np.linspace(-Rx - .12, Rx + .12, 9)
        y = y0 + H + .05 + .28 * (np.abs(x) / Rx) ** 3
        h = .34 if fancy else .22
        for w, a, b, c in ((.20, 0, h * .8, wc if fancy else rc), (.26, h * .8, h, rc)):
            R = np.array([np.stack([x, y + q, np.full(9, zz * w / 2)], 1) for q, zz in ((a, -1), (b, -1), (b, 1), (a, 1))])
            K.add(up(sheet(R)), WHITE, c, 30, coll=False)
        for s in (-1, 1):
            K.add(extrude_poly([(0, 0), (.30, .02), (.36, .30), (.20, .52), (.10, .36), (0, .36)], .20, .15).xform(t=(0, 0, 0)), WHITE, rc, 30, coll=False, xf=T(s * (Rx - .02), y[0] - .02, 0, 0 if s > 0 else 180))
        if kind != 'gable':
            for sx in (-1, 1):
                for sz in (-1, 1):
                    t = np.linspace(0, tg, 6)
                    P = front(sx * halfw(t), t, sz)
                    K.add(tube(P + [0, .07, 0], np.linspace(.13, .10, 6), 5, up=(0, 1, 0)), WHITE, rc, 50, coll=False)
        if kind != 'hip':
            for sx in (-1, 1):
                for sz in (-1, 1):
                    t = np.linspace(tg, 1, 5)
                    P = front(np.full(5, sx * (Rx - .10)), t, sz)
                    K.add(tube(P + [0, .07, 0], .10, 5, up=(0, 1, 0)), WHITE, rc, 50, coll=False)
    if rafters:
        rl = '#c8925c' if not dan else '#3d9484'
        for s in (-1, 1):
            for x in np.arange(-W + .25, W - .1, .42):
                a = front(np.array([x]), np.array([.02]), s)[0] - [0, .17, 0]
                b = front(np.array([x * .97]), np.array([.34]), s)[0] - [0, .17, 0]
                K.add(tube(np.array([a, b]), .052, 4, up=(0, 1, 0), cap=True), WHITE, rl, 0, coll=False)
                if dan:
                    K.add(cyl(.055, .055, .012, 6), WHITE, '#f2a93b', 0, coll=False, xf=T(a[0], a[1], a[2] + s * .004, 0, 1, 90))
            if kind != 'gable':
                for z in np.arange(-D + .25, D - .1, .42):
                    a = side(np.array([z]), np.array([.02]), s)[0] - [0, .17, 0]
                    b = side(np.array([z * .97]), np.array([min(.34, tg)]), s)[0] - [0, .17, 0]
                    K.add(tube(np.array([a, b]), .052, 4, up=(0, 1, 0), cap=True), WHITE, rl, 0, coll=False)


def door(K, w, h, x, y, z, ry=0., layer=DOOR, tint='#ffffff', glow=True):
    v, f = quad((-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0))
    K.add((v, f), layer, tint, 0, uv=np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float), xf=T(x, y, z, ry), glow=glow)


def lantern(K, x, y, z, s=1., c1='#d8412f', c2='#3b62b8'):
    """청사초롱: red over blue silk"""
    K.add(cyl(.02, .02, .10, 4, 0, .36, 0), WHITE, '#3a2a20', 0, xf=T(x, y, z, 0, s), coll=False, wind=.15)
    K.add(lath([(0, .37), (.10, .36), (.13, .30), (.13, .17)], 8), WHITE, c1, 40, xf=T(x, y, z, 0, s), glow=True, coll=False, wind=.15)
    K.add(lath([(.13, .17), (.13, .05), (.10, 0), (0, -.01)], 8), WHITE, c2, 40, xf=T(x, y, z, 0, s), glow=True, coll=False, wind=.15)
    K.add(cyl(.012, .004, .14, 4, 0, -.15, 0), WHITE, '#f2c24a', 0, xf=T(x, y, z, 0, s), coll=False, wind=.25)


def base(K, w, d, h, tint='#ffffff'):
    K.add(bx(w, h - .08, d), STONES, tint, 0)
    K.add(bx(w + .10, .10, d + .10, 0, h - .10, 0, .02), GRANITE, '#f4efe6', 20)


def steps(K, w, h, z, n=2, x=0.):
    for i in range(n):
        hh = h * (n - i) / (n + 1)
        K.add(bx(w, hh, .34, x, 0, z + .17 + i * .32, .02), GRANITE, '#f1ece2', 20, var=.08)


def shoes(K, x, y, z, c='#f3f0ea', toe='#d85a74'):
    for s in (-1, 1):
        K.add(sphere((x + s * .055, y + .028, z), .05, 7, 5, scale=(.75, .55, 1.9)), WHITE, c, 60, coll=False)
        K.add(sphere((x + s * .055, y + .035, z + .055), .03, 6, 4, scale=(.9, .6, 1.)), WHITE, toe, 60, coll=False)


def hanok(bays=3, bw=2.3, d=3.6, tile=True, kind='mix', maru=True, seed=0, rich=False, sign=False):
    """house. bays along x; wood porch in front"""
    K = Kit()
    r = np.random.default_rng(seed)
    w = bays * bw
    hb, hw = .48, 2.25
    base(K, w + 1.5, d + 2.3, hb)
    steps(K, 1.3, hb, (d + 2.3) / 2, 2)
    wd = '#a87a58' if not rich else '#b8432e'
    WP = PILLAR if not rich else WHITE
    ys, yt = hb, hb + hw
    fz = d / 2
    cols = [(-w / 2 + i * bw, zz) for i in range(bays + 1) for zz in (fz, -fz)]
    if maru:
        cols += [(-w / 2 + i * bw, fz + 1.05) for i in range(bays + 1)]
        K.add(bx(w + .2, .10, 1.15, 0, ys + .30, fz + .55), PLANK, '#e2b98d', 0, uv='box')
        K.add(bx(w + .2, .08, .10, 0, ys + .22, fz + 1.08), WP, wd, 0)
        for i in range(bays * 2 + 1):
            K.add(bx(.09, .30, .09, -w / 2 + i * bw / 2, ys, fz + .98), WP, wd, 0, coll=False)
        K.add(bx(.62, .16, .34, 0, ys, fz + 1.36, .03), GRANITE, '#e9e4da', 20)
        shoes(K, -.10, ys + .16, fz + 1.36)
        shoes(K, .13, ys + .16, fz + 1.38, '#2f2a2c', '#2f2a2c')
    for x, z in cols:
        K.add(bx(.34, .12, .34, x, ys, z, .02), GRANITE, '#e6e0d5', 20, coll=False)
        K.add(cyl(.115, .11, hw - .1, 8, x, ys + .1, z), WP, wd, 50, uv='st', scale=(.5, 2.))
    for zz in (fz, -fz) + ((fz + 1.05,) if maru else ()):
        K.add(bx(w + .3, .20, .16, 0, yt - .10, zz), WP, wd, 0)
    for xx in (-w / 2, w / 2):
        K.add(bx(.16, .20, d + (1.05 if maru else 0) + .2, xx, yt - .10, .52 if maru else 0), WP, wd, 0)
    pl = '#ffffff' if tile else '#e3c39a'
    for i in range(bays):
        x0 = -w / 2 + (i + .5) * bw
        # front: lattice doors; back: small window
        K.add(bx(bw - .2, .42, .10, x0, ys + .0, fz), PLANK if tile else PLASTER, wd if tile else pl, 0)
        K.add(bx(bw - .2, .22, .10, x0, yt - .32, fz), PLASTER, pl, 0)
        n = 4 if bw > 2.1 else 2
        ww = (bw - .24) / n
        for k in range(n):
            door(K, ww, hw - .74, x0 - (bw - .24) / 2 + ww * (k + .5), ys + .42, fz + .03)
        K.add(bx(bw - .2, hw - .74, .03, x0, ys + .42, fz - .02), WHITE, '#3a2418', 0)
        K.add(bx(bw - .2, hw - .1, .10, x0, ys, -fz), PLASTER, pl, 0)
        door(K, .55, .62, x0 - .28, ys + .95, -fz - .06, 180)
        door(K, .55, .62, x0 + .28, ys + .95, -fz - .06, 180)
        K.add(bx(1.22, .07, .14, x0, ys + .88, -fz), WP, wd, 0, coll=False)
        K.add(bx(1.22, .07, .14, x0, ys + 1.57, -fz), WP, wd, 0, coll=False)
    for s in (-1, 1):
        K.add(bx(.10, hw - .1, d - .2, s * w / 2, ys, 0), PLASTER, pl, 0)
        K.add(bx(.14, .09, d - .2, s * w / 2, ys + .85, 0), WP, wd, 0, coll=False)
        K.add(bx(.14, hw - .1, .10, s * w / 2, ys, 0), WP, wd, 0, coll=False)
        if tile:
            K.add(bx(.13, .80, d - .3, s * (w / 2 + .01), ys, 0), STONES, '#efe2cf', 0, coll=False)
    zc = .52 if maru else 0
    dd = d + (1.05 if maru else 0)
    if tile:
        R = Kit()
        roof(R, w + 2.0, dd + 2.0, yt + .12, 1.75 + .12 * bays, kind, fancy=rich, dan=rich)
        K.merge(R, T(0, 0, zc))
        if rich:
            for zz in (dd / 2,):
                K.add(bx(w + .5, .30, .10, 0, yt + .06, zc + zz + .06), DANCHEONG, '#ffffff', 0, coll=False, uv='box', scale=.6)
    else:
        thatch(K, w + 1.7, dd + 1.7, yt + .02, 1.75, zc, seed)
    # chimney, wood pile, lanterns
    K.add(bx(.55, 1.5, .55, w / 2 + .1, 0, -fz - 1.35), BRICK, '#ffffff', 0)
    K.add(bx(.75, .10, .75, w / 2 + .1, 1.5, -fz - 1.35), TILE, '#ffffff', 0)
    K.add(cyl(.12, .10, .35, 7, w / 2 + .1, 1.6, -fz - 1.35), WHITE, '#5b5550', 40)
    lantern(K, -w / 2 + .3, yt - .62, zc + dd / 2 + .15)
    if sign:
        K.add(bx(1.5, .52, .07, 0, yt - .02, zc + dd / 2 + .16), PILLAR, '#5a3a28', 0, coll=False)
        K.add(bx(1.36, .40, .03, 0, yt + .04, zc + dd / 2 + .20), WHITE, '#f2ddae', 0, coll=False)
    return K


def thatch(K, W, D, y0, H, zc, seed=0):
    """rounded straw roof with rope net"""
    W, D = W / 2, D / 2
    r = np.random.default_rng(seed)
    n = 40
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    sq = lambda e: (np.abs(np.cos(a)) ** e + np.abs(np.sin(a)) ** e) ** (-1 / e)
    rx, rz = np.cos(a), np.sin(a)
    prof = [(1.0, -.12), (1.04, .06), (1.0, .22), (.90, .42), (.74, .80), (.52, 1.22), (.28, 1.55), (.0, 1.68)]
    rings = []
    for k, (q, y) in enumerate(prof):
        s = sq(lerp(5, 2.6, k / 7))
        L = max(W - D, .3)
        px = rx * s * D * q + np.sign(rx) * L * np.minimum(np.abs(rx * s) * 1.6, 1) * lerp(1, .92, k / 7)
        rings.append(np.stack([px, np.full(n, y0 + y / 1.68 * H) + (r.random(n) - .5) * .05 * (k in (0, 1, 2)), rz * s * D * q + zc], 1))
    rings = np.array(rings)
    m = up(loft(rings, True))
    uv = np.c_[m.st[:, 0] * round((W + D) * 4 / 1.6), m.st[:, 1] * 2.2]
    K.add(m, THATCH, '#ffffff', 55, uv=uv)
    b = np.array([rings[0], rings[0] * [.8, 1, .8] + [0, .10, zc * .2]])
    K.add(flip(up(loft(b, True))), THATCH, '#8a6a42', 30, coll=False)
    for t in np.linspace(-.8, .8, 7):
        i = np.abs(rx * 1. - t).argmin()
        P = np.vstack([rings[1:, i], rings[1:, (n - i) % n][::-1]]) + [0, .035, 0]
        K.add(tube(P, .022, 4, up=(1, 0, 0)), WHITE, '#a37d45', 50, coll=False)
    for k in (2, 4, 5):
        K.add(tube(np.vstack([rings[k], rings[k][:1]]) + [0, .03, 0], .02, 4, up=(0, 1, 0), cap=False), WHITE, '#a37d45', 50, coll=False)


def wall(L, h=1.25, seed=0, cap='tile'):
    """straight stone wall along x"""
    K = Kit()
    K.add(bx(L, h, .46), STONES, '#f4e8d6', 0)
    if cap == 'tile':
        for s in (-1, 1):
            P = np.array([[(-L / 2, h + .30, 0), (L / 2, h + .30, 0)], [(-L / 2, h + .02, s * .46), (L / 2, h + .02, s * .46)]])
            K.add(up(sheet(P)), TILE, '#ffffff', 0, uv=np.array([(0, 0), (L / 1.2, 0), (0, .5), (L / 1.2, .5)]))
        n = int(L / .3)
        for i in range(n):
            x = -L / 2 + (i + .5) * L / n
            for s in (-1, 1):
                K.add(tube(np.array([(x, h + .32, 0), (x, h + .06, s * .47)]), .055, 4, up=(0, 1, 0)), WHITE, '#7d8b95', 60, coll=False, var=.2)
        K.add(tube(np.array([(-L / 2, h + .36, 0), (L / 2, h + .36, 0)]), .09, 5, up=(0, 1, 0)), WHITE, '#5b6872', 60, coll=False)
    return K


def fence(L, seed=0):
    """brushwood fence"""
    K = Kit()
    r = np.random.default_rng(seed)
    for i in range(int(L / .13)):
        x = -L / 2 + i * .13
        K.add(cyl(.022, .012, 1.05 + r.random() * .28, 4, x, 0, (r.random() - .5) * .05), WHITE, '#a98555', 0, coll=False, var=.35)
    for y in (.35, .85):
        K.add(tube(np.array([(-L / 2, y, .05), (L / 2, y, .05)]), .028, 4, up=(0, 1, 0)), WHITE, '#7d5c38', 0, coll=False)
    K.p.append({**{a: b for a, b in Kit().add(bx(L, 1.0, .12), WHITE, '#a98555', 0).p[0].items()}})
    K.p[-1]['v'] = K.p[-1]['v'] * [1, .98, .25]
    return K


def jar(K, x, z, s, seed=0, y=0.):
    c = ['#6b3b26', '#7d4a2e', '#5a3224', '#8a5636'][seed % 4]
    K.add(lath([(0, .78), (.20, .77), (.22, .72), (.19, .68), (.30, .52), (.33, .38), (.27, .14), (.18, 0), (0, 0)], 12), WHITE, c, 50, xf=T(x, y, z, 0, s), var=.1)
    K.add(lath([(0, .90), (.05, .895), (.05, .85), (.25, .80), (.26, .76), (0, .76)], 12), WHITE, '#8a5636', 40, xf=T(x, y, z, 0, s), var=.1)
    K.add(lath([(.305, .53), (.322, .505), (.312, .48)], 12), WHITE, '#a8714a', 0, xf=T(x, y, z, 0, s), coll=False)


def jars(seed=0, n=9):
    """장독대"""
    K = Kit()
    r = np.random.default_rng(seed)
    K.add(bx(3.4, .30, 2.0, 0, 0, 0, .04), GRANITE, '#efe8da', 20)
    for i in range(n):
        jar(K, -1.3 + (i % 4) * .85 + r.random() * .12, -.55 + (i // 4) * .62, .75 + r.random() * .45 - (i // 4) * .18, i, .30)
    return K


def sotdae(tall=6.2, five=True):
    """shrine pole with three carved birds, cairn and five coloured cloth"""
    K = Kit()
    r = np.random.default_rng(3)
    for k in range(4):
        for i in range(9 - k * 2):
            a = i / (9 - k * 2) * 2 * np.pi + k * .4
            K.add(rock(k * 13 + i, .30 - k * .03, .7), ROCK, '#e9e0d2', 25, xf=T(np.cos(a) * (.85 - k * .23), k * .30 - .08, np.sin(a) * (.85 - k * .23), r.random() * 360), var=.2)
    K.add(tube(np.array([(0, 0, 0), (.03, tall * .5, .02), (0, tall, 0)]), [.10, .085, .06], 7, up=(0, 0, 1)), PILLAR, '#d9b48c', 50, uv='st', scale=(.5, 5))
    K.add(tube(np.array([(-.75, tall, 0), (0, tall + .05, 0), (.75, tall, 0)]), .045, 6, up=(0, 1, 0)), PILLAR, '#c9a27a', 50)
    for x, ry, s in ((-.62, 14, .9), (0, -8, 1.15), (.62, 5, .9)):
        bird(K, T(x, tall + .10, 0, ry, s))
    if five:
        for i, c in enumerate(('#3f9a78', '#d8432f', '#f2c23c', '#f7f4ea', '#2f3f6b')):
            a = i / 5 * 2 * np.pi
            d = np.array([np.cos(a), 0, np.sin(a)])
            t = np.linspace(0, 1, 7)
            P = np.stack([d[0] * (.09 + .55 * t ** .7), tall * .80 - t * 2.3, d[2] * (.09 + .55 * t ** .7)], 1)
            B = np.cross(d, [0, 1, 0]) * .075
            K.add(sheet(np.stack([P - B, P + B], 1)), CLOTH, c, 80, wind=t.repeat(2) ** 1.5 * .9, coll=False)
            K.add(flip(sheet(np.stack([P - B, P + B], 1))), CLOTH, c, 80, wind=t.repeat(2) ** 1.5 * .9, coll=False)
        K.add(tube(np.array([(np.cos(a) * .10, tall * .80, np.sin(a) * .10) for a in np.linspace(0, 2 * np.pi, 9)]), .02, 4, up=(0, 1, 0), cap=False), WHITE, '#e9d9b0', 40, coll=False)
    return K


def bird(K, xf, c='#b98a5c'):
    b = [(-.02, -.30, .03), (.03, -.20, .07), (.02, 0, .115), (.03, .16, .085), (.10, .24, .045), (.18, .27, .040), (.21, .33, .042), (.19, .40, .02)]
    P = np.array([(0, y, -z) for y, z, _ in b])
    K.add(tube(P, [q[2] for q in b], 7, up=(0, 1, 0)), PILLAR, c, 50, xf=xf, coll=False)
    K.add(tube(np.array([(0, .20, -.38), (0, .165, -.50)]), [.022, .008], 5, up=(0, 1, 0)), WHITE, '#e2a23c', 40, xf=xf, coll=False)
    K.add(cyl(.018, .018, .12, 5, 0, -.10, 0), PILLAR, c, 40, xf=xf, coll=False)


def rock(seed, r=1., flat=.8, n=22):
    """chiselled boulder"""
    from scipy.spatial import ConvexHull
    g = np.random.default_rng(seed)
    p = nz(g.normal(size=(n, 3))) * (.78 + .22 * g.random((n, 1)))
    p *= np.array([1 + g.random() * .45, flat * (.8 + .4 * g.random()), 1 + g.random() * .25])
    p[:, 1] = np.maximum(p[:, 1], -.35 * flat)
    h = ConvexHull(p)
    f = h.simplices.copy()
    fn = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    bad = (fn * h.equations[:, :3]).sum(1) < 0
    f[bad] = f[bad][:, ::-1]
    m = compact(M(p * r, f))
    m.v[:, 1] += .30 * flat * r
    return m


def boulder(seed, flat=.80):
    """a field stone of about 1 m: split along a few planes, corners knocked off, every edge worn"""
    from scipy.spatial import ConvexHull, HalfspaceIntersection
    g = np.random.default_rng(seed + 9100)
    big = []
    while len(big) < 8:                                             # planes that keep away from each other
        q = nz(g.normal(size=(40, 3)) * [1, .75, 1])
        big.append(q[0] if not big else q[(q @ np.array(big).T).max(1).argmin()] * .75 + g.normal(size=3) * .22)
        big[-1] = big[-1] / np.linalg.norm(big[-1])
    top = nz((np.array([0, 1., 0]) + g.normal(size=3) * [.28, 0, .28])[None])
    chips = nz(g.normal(size=(7, 3)))
    N = np.vstack([big, top, [[0, -1., 0]], chips])
    D = np.r_[.70 + .26 * g.random(8), .60 + .18 * g.random(), .34, 1.02 + .10 * g.random(7)]
    v = HalfspaceIntersection(np.c_[N, -D], np.zeros(3)).intersections
    pts = []
    for n, d in zip(N, D):
        q = v[np.abs(v @ n - d) < 1e-6]
        if len(q) > 2:
            c = q.mean(0)
            w = np.linalg.norm(q - c, axis=1, keepdims=True)
            pts.append(c + (q - c) * np.maximum(1 - .085 / np.maximum(w, .05), .25))
    p = np.concatenate(pts)
    f = ConvexHull(p, qhull_options='QJ')
    t = f.simplices.copy()
    bad = (np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]) * f.equations[:, :3]).sum(1) < 0
    t[bad] = t[bad][:, ::-1]
    m = compact(M(p * [1.08 + g.random() * .42, flat * (1 + .35 * g.random()), 1.02 + g.random() * .2], t))
    m.v[:, 1] -= m.v[:, 1].min() + .05
    return m


def jangseung(female=False):
    """guardian post"""
    K = Kit()
    c = '#c98d5a' if not female else '#d9a878'
    K.add(cyl(.30, .27, 1.45, 10), PILLAR, c, 45, uv='st', scale=(1.2, 1.3))
    K.add(lath([(0, 2.62), (.20, 2.58), (.31, 2.40), (.34, 2.05), (.33, 1.75), (.27, 1.42)], 12), PILLAR, c, 50, uv='st', scale=(1.2, 1.2))
    if female:
        K.add(lath([(0, 2.78), (.16, 2.74), (.30, 2.62), (.33, 2.48), (.28, 2.40)], 12), WHITE, '#3a2a26', 50)
        for s in (-1, 1):
            K.add(cyl(.05, .05, .5, 6, s * .20, 2.70, 0), WHITE, '#e8c14a', 40, coll=False)
    else:
        K.add(bx(.9, .07, .22, 0, 2.62, 0, .02), WHITE, '#2c2a30', 20)
        K.add(bx(.42, .30, .30, 0, 2.62, 0, .05), WHITE, '#2c2a30', 20)
    for s in (-1, 1):
        K.add(sphere((s * .125, 2.20, .275), .085, 10, 7, scale=(1, 1, .7)), WHITE, '#fbf6e6', 60, coll=False)
        K.add(sphere((s * .120, 2.19, .325), .036, 8, 5), WHITE, '#1c1614', 60, coll=False)
        K.add(tube(spline([(s * .03, 2.30, .33), (s * .13, 2.36, .31), (s * .24, 2.28, .23)], 5), .028, 5), WHITE, '#2c201a', 50, coll=False)
        K.add(sphere((s * .33, 2.12, 0), .09, 7, 6, scale=(.5, 1.3, .8)), PILLAR, c, 60, coll=False)
    K.add(sphere((0, 2.06, .33), .075, 9, 7, scale=(1, 1.25, 1.2)), PILLAR, '#e0a26a', 60, coll=False)
    K.add(bx(.36, .12, .06, 0, 1.80, .295, .02), WHITE, '#a8322a', 20, coll=False)
    for i in range(6):
        K.add(bx(.045, .055, .02, -.137 + i * .055, 1.835, .322), WHITE, '#fbf6e6', 0, coll=False)
    K.add(bx(.26, .95, .03, 0, .35, .285), WHITE, '#f2dfb4', 0, coll=False)
    for i in range(4):
        K.add(bx(.13, .13, .012, 0, .42 + i * .21, .305), WHITE, '#241a16', 0, coll=False)
    return K


def stone_lantern():
    K = Kit()
    g = '#f4efe6'
    K.add(cyl(.42, .38, .22, 8), GRANITE, g, 25)
    K.add(cyl(.16, .14, .95, 8, 0, .22, 0), GRANITE, g, 40)
    K.add(cyl(.22, .38, .20, 8, 0, 1.15, 0), GRANITE, g, 25)
    for i in range(8):
        a = (i + .5) / 8 * 2 * np.pi
        if i % 2:
            K.add(bx(.12, .42, .08, 0, 1.35, .24), GRANITE, g, 0, xf=T(ry=np.degrees(a)))
        else:
            K.add(bx(.14, .40, .02, 0, 1.36, .20), WHITE, '#ffd27a', 0, xf=T(ry=np.degrees(a)), glow=True, coll=False)
    K.add(lath([(0, 2.12), (.05, 2.10), (.07, 2.02), (.12, 1.98), (.34, 1.86), (.50, 1.80), (.48, 1.74), (0, 1.74)], 8), GRANITE, g, 25)
    return K


def pagoda(n=5, s=1.):
    """stone pagoda"""
    K = Kit()
    g = '#f1ebdf'
    K.add(bx(2.6, .35, 2.6, 0, 0, 0, .04), GRANITE, g, 20)
    K.add(bx(2.0, .75, 2.0, 0, .35, 0, .03), GRANITE, g, 20)
    K.add(bx(2.35, .18, 2.35, 0, 1.10, 0, .05), GRANITE, g, 20)
    y, w = 1.28, 1.45
    for i in range(n):
        h = 1.0 * .78 ** i if i else 1.15
        K.add(bx(w, h, w, 0, y, 0), GRANITE, g, 0)
        for a in range(4):
            K.add(bx(w * .10, h, .04, w * .42, y, w / 2 + .01), GRANITE, '#ffffff', 0, xf=T(ry=a * 90), coll=False)
            K.add(bx(w * .10, h, .04, -w * .42, y, w / 2 + .01), GRANITE, '#ffffff', 0, xf=T(ry=a * 90), coll=False)
        y += h
        e = w / 2 + .42 * .9 ** i
        for k in range(3):
            K.add(bx((w + .2 + k * .18), .06, (w + .2 + k * .18), 0, y + k * .06, 0), GRANITE, g, 0, coll=False)
        t = np.linspace(-1, 1, 7)
        for a in range(4):
            top = np.stack([t * w * .40, np.full(7, y + .46), np.full(7, w * .40)], 1)
            mid = np.stack([t * e * .72, np.full(7, y + .30), np.full(7, e * .72)], 1)
            ed = np.stack([t * e, y + .20 + .10 * np.abs(t) ** 3, np.full(7, e)], 1)
            lo = np.stack([t * e, y + .15 + .10 * np.abs(t) ** 3, np.full(7, e)], 1)
            K.add(up(sheet(np.array([top, mid, ed, lo, lo * [.7, 1, .7] - [0, .02, 0]]))), GRANITE, g, 30, xf=T(ry=a * 90))
        y += .46
        w *= .80
    K.add(lath([(0, 1.1), (.03, 1.0), (.10, .85), (.05, .72), (.16, .55), (.08, .42), (.20, .25), (.12, .12), (.26, 0)], 10, 0, y, 0), GRANITE, g, 40)
    if s != 1.:
        q = Kit()
        q.merge(K, T(s=s))
        return q
    return K


def pavilion(n=6, R=2.6, dan=True):
    """open pavilion with a pointed tiled roof"""
    K = Kit()
    K.add(cyl(R + .7, R + .6, .55, n * 2), STONES, '#ffffff', 20)
    K.add(cyl(R + .72, R + .72, .10, n * 2, 0, .50, 0), GRANITE, '#efe9de', 20)
    steps(K, 1.4, .60, R + .62, 2)
    K.add(cyl(R + .1, R + .1, .12, n, 0, .60, 0), PLANK, '#e2b98d', 20)
    an = [(i + .5) / n * 2 * np.pi for i in range(n)]
    for i, a in enumerate(an):
        x, z = np.sin(a) * R, np.cos(a) * R
        K.add(cyl(.13, .12, 2.5, 8, x, .6, z), WHITE, RED, 50, uv='st', scale=(.5, 2))
        b = an[(i + 1) % n]
        x2, z2 = np.sin(b) * R, np.cos(b) * R
        L = np.hypot(x2 - x, z2 - z)
        ry = np.degrees(np.arctan2(-(z2 - z), x2 - x))
        cx, cz = (x + x2) / 2, (z + z2) / 2
        K.add(bx(L, .30, .14, 0, 2.86, 0), DANCHEONG, '#ffffff', 0, xf=T(cx, 0, cz, ry), scale=.6, coll=False)
        if i != n - 1:
            K.add(bx(L - .2, .09, .09, 0, 1.12, 0), WHITE, RED, 0, xf=T(cx, 0, cz, ry))
            for k in range(6):
                K.add(bx(.05, .42, .05, -L / 2 + (k + .8) * L / 6.6, .70, 0), WHITE, '#3d9484', 0, xf=T(cx, 0, cz, ry), coll=False)
    # roof: n curved panels
    H, E = 2.1, R + 1.35
    for i in range(n):
        a0, a1 = 2 * np.pi * i / n - np.pi / n + np.pi / n, 2 * np.pi * (i + 1) / n - np.pi / n + np.pi / n
        a0, a1 = an[i - 1], an[i] if i else an[0]
        if a1 < a0:
            a1 += 2 * np.pi
        A, B = np.array([np.sin(a0), 0, np.cos(a0)]), np.array([np.sin(a1), 0, np.cos(a1)])

        def surf(u, t):
            q = A * (1 - u) + B * u
            c = np.abs(u * 2 - 1)
            return q * (E * (1 - t) * (1 + .04 * c ** 3)) + np.array([0, 3.10 + H * (.45 * t + .55 * t * t) + .40 * c ** 3 * (1 - min(t * 1.4, 1)) ** 2, 0])
        us = np.linspace(0, 1, 7)
        ts = np.linspace(0, .97, 6)
        P = np.array([[surf(u_, t_) for u_ in us] for t_ in ts])
        K.add(up(sheet(P)), TILE, '#ffffff', 50, uv=np.stack([np.broadcast_to(us * E / 1.2, (6, 7)), np.repeat(-ts[:, None] * E / 1.2, 7, 1)], -1).reshape(-1, 2))
        K.add(flip(up(sheet(P - [0, .10, 0]))), WHITE, '#2f7f74', 50, coll=False)
        W_ = np.linalg.norm(B - A) * E
        for k in range(int(W_ / .3)):
            u_ = (k + .5) / int(W_ / .3)
            te = min(.97, 1 - abs(u_ - .5) * 2 * 1.) if True else 1
            tt = np.linspace(0, max(te * .98, .1), 4)
            # rows run straight down the slope
            m = (A + B) / 2
            sd = nz(B - A)
            off = (u_ - .5) * W_
            Q = []
            for t_ in tt:
                wv = np.linalg.norm(B - A) * E * (1 - t_)
                uu = np.clip(off / max(wv, .01) + .5, 0, 1)
                Q.append(surf(uu, t_) + [0, .03, 0])
            K.add(tube(np.array(Q), .058, 4, up=(0, 1, 0)), WHITE, '#7d8b95', 60, coll=False, var=.2)
        P = np.array([surf(0, t_) for t_ in np.linspace(0, .97, 6)])
        K.add(tube(P + [0, .07, 0], .11, 5, up=(0, 1, 0)), WHITE, '#5b6872', 50, coll=False)
    K.add(lath([(0, .95), (.06, .90), (.17, .70), (.20, .55), (.10, .40), (.26, .18), (.30, 0)], 10, 0, 3.1 + H - .12, 0), WHITE, '#6b7883', 50)
    return K


def gate(rich=True):
    """one-bay ceremonial gate"""
    K = Kit()
    for s in (-1, 1):
        K.add(bx(.9, .5, .9, s * 2.2, 0, 0, .05), GRANITE, '#f1ebdf', 20)
        K.add(cyl(.25, .22, 3.7, 12, s * 2.2, .5, 0), WHITE, RED, 50, uv='st', scale=(1, 3))
    for y, h in ((3.6, .34), (4.25, .28)):
        K.add(bx(5.6, h, .30, 0, y, 0), DANCHEONG, '#ffffff', 0, scale=.68)
    K.add(bx(1.7, .55, .12, 0, 3.72, .24), WHITE, '#1f3350', 0, coll=False)
    K.add(bx(1.82, .67, .08, 0, 3.66, .20), WHITE, '#e2b04a', 0, coll=False)
    for i in range(7):
        x = -2.4 + i * .8
        for k in range(3):
            K.add(bx(.16 + k * .16, .14, .5 + k * .34, x, 4.53 + k * .14, 0), WHITE, ['#3d9484', '#d4503a', '#2b5fa0'][k], 0, coll=False)
    R = Kit()
    roof(R, 7.6, 3.3, 4.98, 1.35, 'gable', fancy=True, dan=True, lift=.5)
    K.merge(R)
    return K


def bridge_arch(L=11., w=3.0, h=1.5):
    """stone arch bridge along x"""
    K = Kit()
    n = 18
    x = np.linspace(-L / 2, L / 2, n + 1)
    top = h * (1 - (x / (L / 2)) ** 2) + .25
    ar = np.where(np.abs(x) < L * .30, np.sqrt(np.clip((L * .30) ** 2 - x ** 2, 0, None)) * (h * .80 + 1.4) / (L * .30) - 1.7, -2.2)
    P = np.stack([np.stack([x, top, np.full(n + 1, z)], 1) for z in (-w / 2, w / 2)])
    K.add(up(sheet(P)), GRANITE, '#efe8da', 20, uv=np.stack([np.broadcast_to(x / 1.2, (2, n + 1)), np.repeat([[0], [w / 1.2]], n + 1, 1)], -1).reshape(-1, 2))
    for s in (-1, 1):
        q = np.stack([np.stack([x, top + .02, np.full(n + 1, s * w / 2)], 1), np.stack([x, ar, np.full(n + 1, s * w / 2)], 1)])
        K.add(sheet(q if s > 0 else q[:, ::-1]), STONES, '#f4ead9', 0)
        for i in range(0, n + 1, 3):
            K.add(bx(.22, .85, .22, x[i], top[i] - .05, s * (w / 2 - .11), .03), GRANITE, '#f7f2e8', 20)
            K.add(sphere((x[i], top[i] + .88, s * (w / 2 - .11)), .13, 8, 6), GRANITE, '#f7f2e8', 60, coll=False)
        for i in range(0, n, 3):
            a, b = np.array([x[i], top[i] + .52, s * (w / 2 - .11)]), np.array([x[i + 3], top[i + 3] + .52, s * (w / 2 - .11)])
            K.add(tube(np.array([a, b]), .085, 6, up=(0, 1, 0)), GRANITE, '#f1ebdf', 40)
    q = np.stack([np.stack([x, ar, np.full(n + 1, z)], 1) for z in (-w / 2, w / 2)])
    K.add(flip(up(sheet(q))), STONES, '#b9ab98', 30)
    return K


def bridge_rope(A, B, w=2.1, sag=2.2):
    """hanging plank bridge from A to B (world points)"""
    K = Kit()
    A, B = np.asarray(A, float), np.asarray(B, float)
    L = np.linalg.norm(B - A)
    n = int(L / .42)
    t = (np.arange(n) + .5) / n
    d = nz((B - A) * [1, 0, 1])
    s = np.cross([0, 1, 0], d)
    r = np.random.default_rng(1)
    pos = lambda q: A + (B - A) * np.atleast_1d(q)[:, None] - np.array([0, 1, 0]) * (4 * sag * np.atleast_1d(q) * (1 - np.atleast_1d(q)))[:, None]
    P = pos(t)
    ry = np.degrees(np.arctan2(d[0], d[2]))
    for i in range(n):
        sl = np.degrees(np.arctan2(-(pos(min(t[i] + .01, 1))[0] - pos(max(t[i] - .01, 0))[0])[1], .02 * L))
        K.add(bx(w + (r.random() - .5) * .12, .07, .36, 0, -.07, 0), PLANK, '#d9ab7c', 0, xf=T(*P[i], ry + (r.random() - .5) * 3, 1, sl), coll=False, var=.25)
    q = np.linspace(0, 1, 25)
    E = pos(q)
    K.add(up(sheet(np.stack([E - s * w / 2, E + s * w / 2]))), PLANK, '#8a6242', 60)
    for sg in (-1, 1):
        top = E + s * sg * w / 2 + [0, 1.05, 0]
        K.add(tube(top, .045, 5, up=(0, 1, 0)), WHITE, '#b98d55', 60, coll=False)
        K.add(tube(E + s * sg * w / 2, .045, 5, up=(0, 1, 0)), WHITE, '#a87c48', 60, coll=False)
        wl = np.stack([top, E + s * sg * w / 2])
        K2 = Kit().add(sheet(wl), WHITE, '#a87c48', 0)
        for c in K2.p:
            c['c'][:] = -1           # collision only
        K.p += K2.p
        K3 = Kit().add(flip(sheet(wl)), WHITE, '#a87c48', 0)
        for c in K3.p:
            c['c'][:] = -1
        K.p += K3.p
        for i in range(0, n, 3):
            K.add(tube(np.array([P[i] + s * sg * w / 2, P[i] + s * sg * w / 2 + [0, 1.05, 0]]), .018, 4, up=(1, 0, 0)), WHITE, '#a87c48', 0, coll=False)
        for e in (A, B):
            g = e + s * sg * (w / 2 + .15)
            K.add(cyl(.20, .17, 2.4, 9, g[0], g[1] - .6, g[2]), PILLAR, '#b0764a', 50, uv='st', scale=(.8, 2.))
            K.add(cyl(.23, .23, .10, 9, g[0], g[1] + 1.76, g[2]), WHITE, '#d8412f', 40, coll=False)
        for i in range(6):
            p = pos(np.array([(i + .5) / 6]))[0] + s * sg * w / 2 + [0, 1.0, 0]
            K.add(quad((-.10, -.30, 0), (.10, -.30, 0), (.10, 0, 0), (-.10, 0, 0)), CLOTH, ['#d8432f', '#3f9a78', '#f2c23c', '#f7f4ea', '#3b62b8'][i % 5], 0, xf=T(*p, ry + 90), wind=np.array([1, 1, 0, 0.]), coll=False)
            K.add((quad((-.10, -.30, 0), (.10, -.30, 0), (.10, 0, 0), (-.10, 0, 0))[0], np.array([(0, 2, 1), (0, 3, 2)])), CLOTH, ['#d8432f', '#3f9a78', '#f2c23c', '#f7f4ea', '#3b62b8'][i % 5], 0, xf=T(*p, ry + 90), wind=np.array([1, 1, 0, 0.]), coll=False)
    return K


def kiln(n=4):
    """climbing kiln: chain of clay domes up a slope of 0.24"""
    K = Kit()
    sl = .24
    for i in range(n):
        z, y = -i * 2.5, i * 2.5 * sl
        a = np.linspace(-np.pi / 2, np.pi / 2, 11)
        R = []
        for t, r_ in ((-1, .82), (-.9, .97), (-.4, 1.04), (.4, 1.04), (.9, .97), (1, .82)):
            R.append(np.stack([np.sin(a) * 1.55 * r_, np.cos(a) * 1.75 * r_ + y - .1, np.full(11, z + t * 1.36)], 1))
        m = sheet(np.array(R))
        K.add(up(m), BRICK, '#f6cda4', 60, uv=np.c_[m.st[:, 0] * 4.5, m.st[:, 1] * 2.6])
        for s in (-1, 1):
            K.add(cyl(.17, .17, .10, 8), WHITE, '#ff8a3c', 40, xf=T(s * 1.62, y + .75, z, 0, 1, 0, s * -90), glow=True, coll=False)
        if i % 2 == 0:
            K.add(bx(.1, .9, .75, 1.55, y, z), WHITE, '#2a1a14', 0, coll=False)
    a = np.linspace(-np.pi / 2, np.pi / 2, 11)
    F = np.stack([np.sin(a) * 1.28, np.cos(a) * 1.44 - .1, np.full(11, 1.36)], 1)
    c = np.vstack([[[0, .2, 1.38]], F])
    K.add((c, np.array([(0, i + 2, i + 1) for i in range(10)])), BRICK, '#e9b88c', 0)
    K.add(extrude_poly([(-.45, 0), (.45, 0), (.45, .55), (.25, .85), (-.25, .85), (-.45, .55)], .12), WHITE, '#ff7a2c', 0, xf=T(0, 0, 1.40), glow=True, coll=False)
    K.add(tube(np.array([(-.52, 0, 1.45), (-.52, .6, 1.45), (-.28, .95, 1.45), (.28, .95, 1.45), (.52, .6, 1.45), (.52, 0, 1.45)]), .10, 5, up=(0, 0, 1)), BRICK, '#c98a62', 30)
    z, y = -(n - .4) * 2.5, (n - .4) * 2.5 * sl
    K.add(cyl(.55, .38, 2.9, 10, 0, y, z), BRICK, '#e9c09a', 40)
    K.add(cyl(.46, .46, .16, 10, 0, y + 2.9, z), WHITE, '#6b4a3a', 30)
    # shelter roof on posts
    for i in range(n + 1):
        for s in (-1, 1):
            K.add(cyl(.09, .08, 2.75, 6, s * 2.35, (i - .5) * 2.5 * sl, 1.25 - i * 2.5), PILLAR, '#a87a58', 50)
    L = n * 2.5
    for s in (-1, 1):
        P = np.array([[(0, 3.75 + v * L * sl, 1.7 - v * (L + .6)), (s * 1.5, 3.2 + v * L * sl, 1.7 - v * (L + .6)), (s * 2.9, 2.55 + v * L * sl, 1.7 - v * (L + .6))] for v in np.linspace(0, 1, 7)])
        m = up(sheet(P))
        K.add(m, THATCH, '#f2e2c4', 50, uv=np.c_[m.st[:, 1] * 7, m.st[:, 0] * 2])
        K.add(flip(up(sheet(P - [0, .14, 0]))), THATCH, '#8a6a42', 50, coll=False)
        e = np.stack([P[:, 2], P[:, 2] - [0, .14, 0]])
        K.add(sheet(e if s < 0 else e[:, ::-1]), THATCH, '#c9a262', 0, coll=False)
        e = np.stack([P[0], P[0] - [0, .14, 0]])
        K.add(sheet(e if s > 0 else e[:, ::-1]), THATCH, '#c9a262', 0, coll=False)
    return K


def pot(K, x, y, z, s=1., kind=0, c='#a9c9b8'):
    prof = [[(.05, .50), (.09, .49), (.05, .42), (.10, .36), (.20, .25), (.17, .08), (.09, 0), (0, 0)],
            [(.17, .16), (.19, .165), (.15, .06), (.07, 0), (0, 0)],
            [(.12, .30), (.14, .29), (.12, .26), (.21, .18), (.21, .10), (.12, 0), (0, 0)],
            [(.0, .34), (.03, .33), (.03, .30), (.12, .25), (.16, .14), (.10, 0), (0, 0)]][kind % 4]
    K.add(lath(prof, 10), WHITE, c, 55, xf=T(x, y, z, 0, s), coll=False, var=.1)


def shelf(seed=0):
    """drying rack with celadon"""
    K = Kit()
    r = np.random.default_rng(seed)
    for x in (-1.1, 1.1):
        for z in (-.25, .25):
            K.add(cyl(.045, .045, 1.75, 5, x, 0, z), PILLAR, '#a87a58', 40)
    for y in (.35, .95, 1.55):
        K.add(bx(2.4, .05, .62, 0, y, 0), PLANK, '#e2b98d', 0)
        for i in range(7):
            pot(K, -1.0 + i * .33, y + .05, (r.random() - .5) * .2, .7 + r.random() * .3, r.integers(0, 4), ['#a9c9b8', '#8fb8a6', '#f3efe4', '#c98d5a', '#dfe6e2'][r.integers(0, 5)])
    return K


def stall(seed=0, c='#d8432f'):
    """market stall"""
    K = Kit()
    r = np.random.default_rng(seed)
    for x in (-1.3, 1.3):
        for z, h in ((-.75, 2.35), (.75, 2.05)):
            K.add(cyl(.05, .045, h, 6, x, 0, z), PILLAR, '#a87a58', 40)
    t = np.linspace(0, 1, 5)
    P = np.array([[(-1.6 + 3.2 * a, 2.42 - .42 * b - .16 * np.sin(a * np.pi) * 0 - .10 * np.sin(b * np.pi), -1.0 + 2.2 * b) for a in np.linspace(0, 1, 9)] for b in t])
    col = np.where((np.arange(9) % 2)[None, :, None] > 0, hexc(c), hexc('#fbf1dc')) * np.ones((5, 9, 3))
    m = up(sheet(P))
    fc = np.repeat(np.where(((np.arange(8) % 2)[None, :] > 0)[..., None], hexc(c), hexc('#fbf1dc')), 4, 0)
    for j in range(8):
        q = P[:, j:j + 2]
        K.add(up(sheet(q)), CLOTH, c if j % 2 else '#fbf1dc', 50, wind=(t ** 2).repeat(2) * .12, coll=False)
        K.add(flip(up(sheet(q - [0, .01, 0]))), CLOTH, hexc(c if j % 2 else '#fbf1dc') * .75, 50, wind=(t ** 2).repeat(2) * .12, coll=False)
        e = np.stack([P[-1, j:j + 2], P[-1, j:j + 2] - [0, .24, 0]])
        K.add(sheet(e), CLOTH, c if j % 2 else '#fbf1dc', 0, wind=np.array([.12, .12, .4, .4]), coll=False)
        K.add(flip(sheet(e)), CLOTH, c if j % 2 else '#fbf1dc', 0, wind=np.array([.12, .12, .4, .4]), coll=False)
    K.add(bx(2.7, .08, 1.25, 0, .82, 0), PLANK, '#e2b98d', 0)
    K.add(bx(2.6, .82, 1.1), WEAVE, '#e6cfa4', 0)
    for i in range(4):
        x = -.98 + i * .65
        K.add(lath([(.27, .16), (.29, .17), (.22, 0), (0, 0)], 9, x, .90, .05), WEAVE, '#ffffff', 30, coll=False)
        cc = [('#e2502f', '#c93a24'), ('#f2a03c', '#d97a22'), ('#7fb04a', '#5f8f3a'), ('#f3e7c8', '#e2cfa0'), ('#a8405a', '#7a2c44')][(i + seed) % 5]
        for k in range(9):
            a, q = k * 2.4, .17 * (k / 9) ** .5
            K.add(sphere((x + np.cos(a) * q, 1.07 + (.10 if k < 3 else .03), .05 + np.sin(a) * q), .068, 6, 5), WHITE, cc[k % 2], 60, coll=False)
    return K


def well():
    K = Kit()
    a = np.linspace(0, 2 * np.pi, 13)[:-1]
    K.add(lath([(.62, .02), (.62, .85), (1.0, .88), (1.05, .80), (1.05, 0)], 12), STONES, '#f4ead9', 25)
    K.add(cyl(.62, .62, .02, 12, 0, .30, 0), WHITE, '#3d7f96', 0)
    for s in (-1, 1):
        K.add(cyl(.08, .07, 2.3, 7, s * 1.0, 0, 0), PILLAR, '#a87a58', 50)
    K.add(tube(np.array([(-1.15, 2.0, 0), (1.15, 2.0, 0)]), .06, 6, up=(0, 1, 0)), PILLAR, '#a87a58', 50)
    K.add(cyl(.008, .008, .95, 4, 0, 1.05, 0), WHITE, '#d9bd86', 0, coll=False)
    K.add(lath([(.17, .25), (.18, .25), (.14, 0), (0, 0)], 9, 0, .82, 0), PLANK, '#d9ab7c', 30, coll=False)
    R = Kit()
    roof(R, 3.0, 1.9, 2.25, .75, 'gable', lift=.1, sp=.28, rafters=False)
    K.merge(R)
    return K


def cart():
    K = Kit()
    K.add(bx(1.3, .08, 2.1, 0, .62, 0), PLANK, '#d9ab7c', 0)
    for s in (-1, 1):
        K.add(bx(.06, .32, 2.1, s * .64, .66, 0), PLANK, '#c98f5e', 0)
        K.add(tube(np.array([(s * .5, .62, 1.0), (s * .5, .58, 2.3)]), .04, 5, up=(0, 1, 0)), PILLAR, '#a87a58', 40, coll=False)
        a = np.linspace(0, 2 * np.pi, 15)
        K.add(tube(np.stack([np.full(15, s * .80), .55 + np.cos(a) * .50, np.sin(a) * .50], 1), .055, 5, up=(1, 0, 0), cap=False), PILLAR, '#8a5a3c', 50)
        for i in range(4):
            b = i / 4 * np.pi
            K.add(tube(np.array([(s * .80, .55 + np.cos(b) * .48, np.sin(b) * .48), (s * .80, .55 - np.cos(b) * .48, -np.sin(b) * .48)]), .03, 4, up=(1, 0, 0)), PILLAR, '#8a5a3c', 0, coll=False)
        K.add(cyl(.10, .10, .16, 7, 0, 0, 0), WHITE, '#5a4032', 40, xf=T(s * .72, .55, 0, 0, 1, 0, -90), coll=False)
    for i in range(3):
        K.add(sphere((-.3 + i * .3, .86, -.4 + .25 * i), .28, 9, 6, scale=(1, .8, 1.2)), WEAVE, '#efdcb8', 60, coll=False)
    return K


def straw_stack(s=1.):
    K = Kit()
    K.add(lath([(0, 2.6), (.12, 2.35), (.55, 1.9), (1.05, 1.25), (1.15, .7), (1.0, 0)], 14), THATCH, '#ffffff', 50, uv='st', scale=(5, 2), xf=T(s=s))
    K.add(tube(np.array([(np.sin(a) * 1.13, .95, np.cos(a) * 1.13) for a in np.linspace(0, 2 * np.pi, 15)]) * s, .03, 4, up=(0, 1, 0), cap=False), WHITE, '#a37d45', 40, coll=False)
    return K


def mat_peppers():
    """red peppers drying on a straw mat"""
    K = Kit()
    r = np.random.default_rng(4)
    K.add(bx(2.6, .03, 1.7), WEAVE, '#ffffff', 0, coll=False)
    for i in range(150):
        x, z, a = r.uniform(-1.15, 1.15), r.uniform(-.7, .7), r.random() * 6.28
        d = np.array([np.cos(a), 0, np.sin(a)]) * .075
        p = np.array([x, .05, z])
        K.add(tube(np.array([p - d, p + [0, .012, 0], p + d]), [.016, .019, .003], 4, up=(0, 1, 0), cap=False), WHITE, ['#d8321f', '#b8241a', '#e2502f'][i % 3], 60, coll=False)
    return K


def anvil_forge():
    """smithy corner: furnace, anvil, rack"""
    K = Kit()
    K.add(lath([(0, 1.5), (.42, 1.5), (.55, 1.2), (.75, .5), (.85, 0)], 12), BRICK, '#e2b190', 40, uv='st', scale=(5, 1.6))
    K.add(extrude_poly([(-.28, 0), (.28, 0), (.28, .32), (0, .48), (-.28, .32)], .2), WHITE, '#ff7a2c', 0, xf=T(0, .32, .72), glow=True, coll=False)
    K.fires.append((0, .62, .98, .62))
    K.add(cyl(.30, .33, .55, 9, 1.6, 0, .5), BARK, '#d9b48c', 40)
    K.add(bx(.20, .14, .52, 1.6, .55, .5, .02), WHITE, '#59636c', 20)
    K.add(bx(.12, .10, .75, 1.6, .69, .5, .02), WHITE, '#77838d', 20)
    K.add(lath([(.36, .55), (.38, .56), (.33, 0), (0, 0)], 11, -1.5, 0, .4), PLANK, '#b98a5c', 30)
    K.add(cyl(.33, .33, .02, 11, -1.5, .46, .4), WHITE, '#3d7f96', 0, coll=False)
    for i in range(4):
        K.add(bx(.03, 1.3, .05, -.5 + i * .33, .35, -1.05), WHITE, '#8f9aa3', 0, coll=False)
        K.add(bx(.06, .30, .08, -.5 + i * .33, .10, -1.05), WHITE, '#5a3224', 0, coll=False)
    K.add(bx(1.6, .08, .08, 0, 1.2, -1.10), PILLAR, '#a87a58', 0)
    return K


def watermill():
    """hut-less water wheel; axis along x, centre at 1.7 m"""
    K = Kit()
    W_ = Kit()
    for s in (-.45, .45):
        a = np.linspace(0, 2 * np.pi, 25)
        W_.add(tube(np.stack([np.full(25, s), np.cos(a) * 1.75, np.sin(a) * 1.75], 1), .07, 5, up=(1, 0, 0), cap=False), PILLAR, '#a87a58', 50, coll=False)
        for i in range(6):
            b = i / 6 * np.pi
            W_.add(tube(np.array([(s, np.cos(b) * 1.7, np.sin(b) * 1.7), (s, -np.cos(b) * 1.7, -np.sin(b) * 1.7)]), .045, 4, up=(1, 0, 0)), PILLAR, '#a87a58', 0, coll=False)
    for i in range(14):
        b = i / 14 * 2 * np.pi
        W_.add(bx(.95, .05, .46, 0, -.02, 0), PLANK, '#c98f5e', 0, xf=T(0, np.cos(b) * 1.72, np.sin(b) * 1.72, 0, 1, np.degrees(b) + 62), coll=False)
    W_.add(tube(np.array([(-.9, 0, 0), (1.6, 0, 0)]), .13, 8, up=(0, 1, 0)), PILLAR, '#8a5a3c', 50, coll=False)
    return W_


def altar_ring(R=26.):
    """sky altar: three stone terraces with railings, a swirl of three spirits, five dragon pillars and lanterns"""
    K = Kit()
    cols = ['#3f9a78', '#d8432f', '#f2c23c', '#f7f4ea', '#2f3f6b']
    N = 60
    a = np.linspace(0, 2 * np.pi, N + 1)[:-1]
    ring = lambda q, y: np.stack([np.sin(a) * q, np.full(N, y), np.cos(a) * q], 1)
    for i, (r0, r1, y, t) in enumerate(((0, 6, .62, '#fffaf0'), (6, 14, .42, '#efe7d8'), (14, R, .20, '#e2dacb'))):
        qs = np.unique(np.r_[np.linspace(r0, r1 - .5, 5), r0 + .3, r0 + .9, r1 - .8] if r0 else np.linspace(r0, r1 - .5, 5))
        for k in range(len(qs) - 1):                         # courses of paving with alternating tone, laid around the centre
            m = loft(np.array([ring(qs[k], y), ring(qs[k + 1], y)]), True)
            n = int(max((qs[k] + qs[k + 1]) * np.pi / 2.2, 4))
            K.add(up(m), GRANITE, hexc(t) * (1.02 if k % 2 else .96), 20, uv='st', scale=(n, (qs[k + 1] - qs[k]) / 1.2))
        K.add(up(loft(np.array([ring(r1 - .5, y + .05), ring(r1, y + .05)]), True)), GRANITE, '#fbf4e6', 20, uv='st', scale=(r1 * 3, .45))      # rim stones
        K.add(flip(orient(loft(np.array([ring(r1 - .5, y), ring(r1 - .5, y + .05)]), True))), GRANITE, '#c9c2b4', 20, coll=False)
        K.add(orient(loft(np.array([ring(r1, y + .05), ring(r1, y - .5)]), True)), GRANITE, '#c9c2b4', 20, uv='st', scale=(r1 * 4, .45))
    # three-spirit swirl
    for i, c in enumerate(('#d8432f', '#2f55a8', '#f2c23c')):
        th = np.linspace(0, 1, 26)
        A_ = i / 3 * 2 * np.pi
        ex = np.stack([np.sin(A_ + th * 2.3) * 4.3 * th ** .62, np.cos(A_ + th * 2.3) * 4.3 * th ** .62], 1)
        inn = np.stack([np.sin(A_ + 2 * np.pi / 3 - .10 + th * 2.3) * 4.3 * th ** .62, np.cos(A_ + 2 * np.pi / 3 - .10 + th * 2.3) * 4.3 * th ** .62], 1)
        u = np.linspace(0, 1, 9)
        an0, an1 = A_ + th * 2.3, A_ + 2 * np.pi / 3 - .10 + th * 2.3
        P = np.array([np.stack([np.sin(lerp(an0, an1, q)) * 4.3 * th ** .62, np.full(26, .637), np.cos(lerp(an0, an1, q)) * 4.3 * th ** .62], 1) for q in u])
        K.add(up(sheet(P)), GRANITE, hexc(c) * 1.05, 0, coll=False, scale=2.)
    K.add(up(loft(np.array([ring(4.5, .640), ring(4.85, .640)]), True)), WHITE, '#e9c46a', 0, glow=True, coll=False)
    for i, c in enumerate(cols):
        w = i / 5 * 2 * np.pi
        for q0, q1, da, gl in ((10.4, 11.5, .50, True), (10.0, 10.12, .53, True), (11.8, 11.92, .53, True)):
            b = np.linspace(w - da, w + da, 15)
            P = np.array([np.stack([np.sin(b) * q, np.full(15, .437), np.cos(b) * q], 1) for q in (q0, q1)])
            K.add(up(sheet(P)), WHITE, c, 0, glow=gl, coll=False)
        x, z = np.sin(w) * 21.5, np.cos(w) * 21.5
        rad = np.degrees(w)
        for wd, y0, h in ((3.0, .20, .30), (2.5, .50, .35), (2.0, .85, .28)):
            K.add(bx(wd, h, wd, 0, y0, 0, .07), GRANITE, '#f4efe4', 20, xf=T(x, 0, z, rad))
        K.add(cyl(.72, .60, 7.4, 16, x, 1.1, z), GRANITE, '#efe7da', 40, uv='st', scale=(4, 6))
        # dragon winding up the pillar
        t = np.linspace(0, 1, 60)
        sp = np.stack([x + np.cos(t * 17) * (.92 + .05 * np.sin(t * 60)), 1.4 + t * 6.4, z + np.sin(t * 17) * (.92 + .05 * np.sin(t * 60))], 1)
        K.add(tube(sp, .23 * np.sin(np.pi * np.clip(t * .92 + .08, 0, 1)) ** .5 + .03, 8, up=(0, 1, 0)), GRANITE, lerp(hexc(c), hexc('#fff6e0'), .22), 60, coll=False, scale=.6)
        for q in range(4, 58, 2):                            # back fins
            d = sp[q] - [x, sp[q][1], z]
            d = d / np.linalg.norm(d)
            tg = nz(sp[q + 1] - sp[q])
            K.add((np.array([sp[q] + d * .16, sp[q + 1] + d * .16, sp[q] + d * .50 - tg * .12 + [0, .05, 0]]), np.array([(0, 1, 2), (0, 2, 1)])), WHITE, '#f2c23c', 0, coll=False)
        hd = sp[-1]
        d = nz(hd - [x, hd[1], z])
        K.add(sphere(hd + d * .15 + [0, .10, 0], .36, 10, 7, scale=(1.25, .8, 1)), GRANITE, lerp(hexc(c), hexc('#fff6e0'), .22), 60, coll=False)
        for wd, y0, h in ((1.8, 8.3, .24), (2.3, 8.54, .26), (1.5, 8.80, .20)):
            K.add(bx(wd, h, wd, 0, y0, 0, .06), GRANITE, '#f4efe4', 20, xf=T(x, 0, z, rad), coll=False)
        K.add(lathe(np.array([(0, 8.98), (.42, 9.02), (.62, 9.2), (.50, 9.34), (0, 9.36)]), 12) if False else sphere((x, 9.62, z), .62, 16, 11), WHITE, c, 60, glow=True, coll=False)
        for s_ in (-1, 1):                                   # stone lanterns beside each pillar
            b = w + s_ * .155
            K.merge(stone_lantern(), T(np.sin(b) * 21.8, .20, np.cos(b) * 21.8, np.degrees(b), 1.05))
        for s_ in (-1, 1):                                   # element banners between the pillars
            b = w + s_ * .34
            K.add(cyl(.07, .05, 6.2, 7, np.sin(b) * 24.3, .2, np.cos(b) * 24.3), PILLAR, '#c98a5a', 50, uv='st', scale=(.4, 5))
            P = np.array([[(.08 + k * .38, 6.1 - j_ * .42, .07 * np.sin(j_ * .8 + k * .7)) for k in range(3)] for j_ in range(10)])
            mm = sheet(P)
            for f_ in (mm, flip(mm)):
                K.add(f_, CLOTH, c, 60, wind=np.broadcast_to(np.arange(3)[None] * .5, (10, 3)).ravel(), coll=False, uv='st', scale=(1, 4), xf=T(np.sin(b) * 24.3, 0, np.cos(b) * 24.3, np.degrees(b)))
    # balustrade with five openings
    M_ = 75
    for i in range(M_):
        w = (i + .5) / M_ * 2 * np.pi
        if min(abs(((w - g / 5 * 2 * np.pi - np.pi / 5) + np.pi) % (2 * np.pi) - np.pi) for g in range(5)) < .075:
            continue
        x, z, rad = np.sin(w) * 25.4, np.cos(w) * 25.4, np.degrees(w)
        L_ = 2 * np.pi * 25.4 / M_
        K.add(bx(.26, 1.02, .26, -L_ / 2, .25, 0, .03), GRANITE, '#f6f0e4', 20, xf=T(x, 0, z, rad))
        K.add(sphere((-L_ / 2, 1.42, 0), .15, 8, 6, scale=(1, 1.25, 1)), GRANITE, '#fbf6ea', 60, xf=T(x, 0, z, rad), coll=False)
        K.add(bx(L_ - .24, .13, .15, 0, .98, 0, .03), GRANITE, '#f1eadc', 20, xf=T(x, 0, z, rad))
        K.add(bx(L_ - .24, .34, .10, 0, .30, 0, .02), GRANITE, '#e2d9c8', 20, xf=T(x, 0, z, rad))
        K.add(bx(.16, .36, .13, 0, .63, 0, .03), GRANITE, '#e9e1d1', 20, xf=T(x, 0, z, rad), coll=False)
    return K


def orient(m):
    c = m.v.mean(0)
    n = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    d = m.v[m.f].mean(1) - c
    if (d[:, [0, 2]] * n[:, [0, 2]]).sum() < 0:
        m.f = m.f[:, ::-1]
    return m


def ruin_wall(L=7., h=4.2, seed=0):
    """broken fortress wall"""
    K = Kit()
    g = np.random.default_rng(seed)
    n = int(L / .9)
    ph = g.random() * 6
    for i in range(n):
        for k in range(int(h / .62)):
            top = h * (.55 + .45 * np.sin(i * .7 + ph) * .8 + .2 * g.random())
            if k * .62 > top:
                continue
            w = .9 * (1 + (g.random() - .5) * .04)
            K.add(bx(w, .61, 1.5 - k * .05, -L / 2 + (i + .5 + (k % 2) * .45 - .22) * .9, k * .62, (g.random() - .5) * .10, .05), GRANITE, '#d9cdb8', 20, var=.22)
    return K


def shrine(seed=0):
    """small spirit shrine: tiled mini roof on posts, offering stone"""
    K = Kit()
    K.add(bx(2.0, .40, 1.7, 0, 0, 0, .04), GRANITE, '#efe8da', 20)
    for x in (-.65, .65):
        for z in (-.45, .45):
            K.add(cyl(.08, .07, 1.6, 7, x, .4, z), WHITE, RED, 50)
    K.add(bx(1.3, 1.45, .06, 0, .45, -.45), PLANK, '#c98f5e', 0)
    K.add(bx(1.5, .16, .10, 0, 1.92, .45), DANCHEONG, '#ffffff', 0, scale=.32, coll=False)
    K.add(bx(.9, .30, .45, 0, .40, .0, .03), GRANITE, '#f7f2e8', 20)
    pot(K, -.25, .70, 0, .5, 0)
    pot(K, .22, .70, .02, .6, 1, '#f3efe4')
    R = Kit()
    roof(R, 2.5, 2.0, 2.05, .72, 'gable', sp=.2, lift=.18, rafters=False)
    K.merge(R)
    return K


def signpost(n=3):
    K = Kit()
    K.add(cyl(.08, .07, 2.3, 7), PILLAR, '#a87a58', 50)
    for i in range(n):
        K.add(extrude_poly([(-.1, -.12), (.75, -.12), (.95, 0), (.75, .12), (-.1, .12)], .06, .06), PLANK, '#e2b98d', 10, xf=T(0, 2.05 - i * .34, .05, i * 137, 1), coll=False)
    return K


def bench():
    K = Kit()
    K.add(bx(2.0, .08, 1.3, 0, .40, 0), PLANK, '#e2b98d', 0)
    for x in (-.85, .85):
        for z in (-.5, .5):
            K.add(bx(.11, .40, .11, x, 0, z), PILLAR, '#a87a58', 0)
    K.add(bx(.55, .06, .42, .3, .62, 0), PLANK, '#8a4a32', 0, coll=False)
    for x in (.1, .5):
        K.add(bx(.04, .14, .34, x, .48, 0), PLANK, '#8a4a32', 0, coll=False)
    pot(K, .22, .68, .03, .4, 3, '#f3efe4')
    pot(K, .42, .68, -.05, .42, 1, '#a9c9b8')
    return K


def mochi_mill():
    """the moon rabbit's tread mill"""
    K = Kit()
    K.add(lath([(.0, .22), (.24, .25), (.34, .52), (.46, .55), (.50, .40), (.40, 0), (0, 0)], 12, 0, 0, 1.9), GRANITE, '#f7f2e8', 45)
    K.add(tube(np.array([(0, .95, 2.0), (0, .75, 0), (0, .45, -1.9)]), [.12, .14, .13], 7, up=(0, 1, 0)), PILLAR, '#c98f5e', 50, uv='st', scale=(.7, 3))
    K.add(cyl(.10, .12, .75, 8, 0, .35, 1.92), PILLAR, '#a87a58', 50)
    for s in (-1, 1):
        K.add(bx(.16, 1.0, .18, s * .30, 0, 0), PILLAR, '#a87a58', 0)
        K.add(cyl(.05, .05, 1.9, 6, s * .75, 0, -1.6), PILLAR, '#a87a58', 50)
    K.add(tube(np.array([(-.75, 1.15, -1.6), (.75, 1.15, -1.6)]), .045, 6, up=(0, 1, 0)), PILLAR, '#c98f5e', 50)
    K.add(tube(np.array([(-.42, .82, 0), (.42, .82, 0)]), .06, 6, up=(0, 1, 0)), PILLAR, '#8a5a3c', 50)
    return K
