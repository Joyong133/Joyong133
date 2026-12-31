"""Where everything stands. build(world) -> static kits, instanced plants, moving parts and gameplay markers."""
import numpy as np
from scipy.ndimage import map_coordinates
from plan import *
import arch as A
import flora as F
import extra as E
from kit import *

AX0 = -SIZE / 2 + SIZE / N / 2


class World:
    def __init__(self, path):
        g = np.load(path)
        self.g = {k: g[k] for k in g.files}
        self.h = self.g['h'].astype(float)

    def at(self, a, x, z):
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
        r = map_coordinates(self.g[a] if isinstance(a, str) else a, [(np.atleast_1d(z) - AX0) / (SIZE / N), (np.atleast_1d(x) - AX0) / (SIZE / N)], order=1, mode='nearest')
        return r.reshape(x.shape)

    def y(self, x, z):
        r = self.at(self.h, x, z)
        return float(r) if np.ndim(x) == 0 else r


def face(x, z, tx, tz):
    return float(np.degrees(np.arctan2(tx - x, tz - z)))


def build(W):
    S = []            # (kit, matrix)
    dyn = {}          # name -> (kit, matrix) drawn as separate nodes
    mk = dict(npc={}, chest=[], camp=[], seed=[], wind=[], sotdae={}, spot={}, lantern=[], water=[])
    free = []         # circles kept clear of plants: x, z, r
    r = np.random.default_rng(12)

    def put(K, x, z, ry=0., s=1., y=None, clear=0., dy=0.):
        yy = W.y(x, z) if y is None else y
        S.append((K, T(x, yy + dy, z, ry, s)))
        if clear:
            free.append((x, z, clear))

    def look(K, x, z, tx, tz, **k):
        put(K, x, z, face(x, z, tx, tz), **k)
    # ---------------------------------------------------------------- village
    V = (2, 8)
    look(A.hanok(5, 2.4, 4.4, rich=True, sign=True, kind='mix'), -17, -22, *V, clear=9)
    look(A.hanok(3, seed=1), 21, -23, *V, clear=7)
    look(A.hanok(2, 2.1, 3.0, tile=False, kind='hip', seed=2), 37, -13, *V, clear=6)
    look(A.hanok(3, seed=4), 18, 41, *V, clear=7)
    look(A.hanok(2, 2.2, 3.0, tile=False, seed=5), -14, 42, *V, clear=6)
    look(A.hanok(3, 2.1, 3.2, tile=False, seed=6), -37, 24, *V, clear=7)
    look(A.hanok(3, kind='hip', seed=7), -37, -10, *V, clear=7)
    look(A.anvil_forge(), 33, 15, *V, clear=4)
    look(A.pavilion(4, 2.0, dan=False), 36, 18.5, *V, clear=4)
    put(A.gate(), 7.6, -38, face(4, -24, 14, -58) + 180, clear=4)
    put(A.gate(), 2.6, 49, 0, clear=4)
    for i, (x, z, c) in enumerate(((-18.5, .5, '#d8432f'), (-20.5, 7.5, '#3b62b8'), (-19.5, 14.5, '#3f9a78'))):
        look(A.stall(i, c), x, z, *V, clear=3)
    look(A.stall(4, '#e0a83a'), 14, -9.5, *V, clear=3)
    put(A.well(), 5, 21, 10, clear=2.5)
    put(A.signpost(4), 12.5, 2.5, 20, clear=1)
    for x, z, t in ((9, 20.5, (5, 8)), (-4, -8.5, (2, 8)), (22, 10, (2, 8)), (-9, 24, (2, 8))):
        look(A.bench(), x, z, *t)
    look(A.jars(1, 11), -27, -25, -17, -22, clear=3)
    look(A.jars(2, 8), 28, -27, 21, -23, clear=3)
    look(A.jars(3, 7), 11, 46, 18, 41, clear=3)
    look(A.jars(5, 9), -44, 16, -37, 24, clear=3)
    put(A.mat_peppers(), -30, 14, 25)
    put(A.mat_peppers(), 24, 32, -30)
    put(A.straw_stack(1.1), -44, 2, 0, clear=2)
    put(A.straw_stack(.9), -41.5, 4.5, 0, clear=2)
    put(A.straw_stack(1.), 42, 4.5, 0, clear=2)
    put(A.cart(), 29, -2, 120, clear=2)
    put(A.cart(), -26, 30, 200, clear=2)
    look(A.shelf(1), 13.6, 33.5, 2, 8)
    look(A.shelf(2), -24, 9.5, 2, 8, clear=2)
    put(E.crate(.8), 36.5, 11.5, 20)
    put(E.crate(.6), 37.3, 12.4, 50)
    C_ = (0, 6)
    for a0, a1 in ((203, 236), (112, 150), (318, 344), (28, 52), (62, 80)):       # low walls behind the houses, angle from south through east
        for a in np.arange(a0, a1, 8.0):
            b = np.radians(a + 4)
            x, z = C_[0] + np.sin(b) * 45, C_[1] + np.cos(b) * 45
            put(A.wall(6.2, 1.15, int(a), 'tile' if a > 180 else 'thatch'), x, z, a + 4, clear=2)
    poles = [(-13, -8), (4, -13), (17, -3), (20, 16), (8, 28), (-8, 27), (-17, 19)]
    for x, z in poles:
        put(E.post(4.7), x, z)
    for i, (a, b) in enumerate(((0, 2), (2, 4), (4, 6), (6, 0), (1, 3), (0, 5))):
        p, q = poles[a], poles[b]
        S.append((E.lantern_line((p[0], W.y(*p) + 4.65, p[1]), (q[0], W.y(*q) + 4.65, q[1]), 7, .60), np.eye(4)))       # clear of the camera that follows the hero
    for x, z, f in ((-1.2, 53, False), (6.4, 53, True), (-39, 4.5, False), (-39, 12, True)):
        put(A.jangseung(f), x, z, 0 if z > 40 else -90, clear=1)
    for x, z in ((1.2, -29), (12, -31), (27, 7.5), (27, 1), (-31, 4.6), (-31, 11.5), (-3, 38), (7.5, 38)):
        put(A.stone_lantern(), x, z)
        mk['lantern'].append((x, z))
    put(E.plaza(), *V, y=20.0)
    look(E.drum(), 2, -4.5, *V)
    for i in range(5):
        b = np.radians(i * 72 + 36)
        put(E.banner(['#f2c23c', '#3fae86', '#e2492f', '#f4f2ea', '#3a66c4'][i], 5., i), V[0] + np.sin(b) * 9.5, V[1] + np.cos(b) * 9.5, i * 40)
    # mill by the stream
    look(A.hanok(2, 2.1, 3.0, tile=False, seed=9), 49.5, -28, 40, -10, clear=6)
    xs, lv = 57.4, 19.5
    dyn['wheel'] = (A.watermill(), T(xs + .3, lv + 1.35, -25, 0))
    S.append((bxk(2.6, .16, 2.4, PLANK, '#c9a07a'), T(54.2, lv + 1.5, -25)))
    for x in (53.2, 55.2):
        for z in (-26, -24):
            S.append((cylk(.09, 2.6), T(x, lv - 1., z)))
    put(A.bridge_arch(12.5, 3.2, 1.1), 58, 1, 3, y=max(W.y(51, 1), W.y(65, 1)) - .05, clear=8)
    # ---------------------------------------------------------------- ginkgo hill
    dyn['ginkgo'] = (None, T(-71, W.y(-71, 45) - .1, 45))
    free.append((-71, 45, 9))
    look(A.pavilion(6, 2.6), -53, 61, -66, 50, clear=5)
    look(A.bench(), -63, 45, 0, 6)
    look(A.bench(), -58, 52, 0, 6)
    # ---------------------------------------------------------------- waystones
    for k, e in (('centre', 'earth'), ('north', 'water'), ('east', 'wood'), ('south', 'fire'), ('west', 'metal')):
        x, z = SOTDAE[k]
        if k == 'centre':
            x, z = -62, 53
        y = W.y(x, z)
        S.append((E.waystone(E.ELEM[e]), T(x, y - .02, z)))
        S.append((A.sotdae(), T(x, y + .2, z)))
        mk['sotdae'][k] = [x, y + .22, z]
        free.append((x, z, 6))
    # ---------------------------------------------------------------- lake
    a = np.linspace(-146, -160, 141)
    zs = a[np.flatnonzero(W.at(W.h, np.full(141, 25.), a) > 25.0)[-1]] + .6
    b = np.linspace(-180, -196, 161)
    ze = b[np.flatnonzero(W.at(W.h, np.full(161, 26.), b) > 24.9)[0]] - .8
    P, Q = (25, W.y(25, zs) + .12, zs), (26, W.y(26, ze) + .12, ze)
    S.append((A.bridge_rope(P, Q, 2.2, .35), np.eye(4)))
    mk['spot']['lake_bridge'] = [P, Q]
    free += [(25, zs + 2, 4)]
    look(A.pavilion(6, 2.9), -34, -196, 26, -198, clear=6)
    look(A.pavilion(4, 2.4, dan=False), 92, -222, 26, -198, clear=5)
    x, z = 49.5, -136.5
    put(A.bridge_arch(17., 3.2, 1.3), x, z, face(24, -122, 60, -142) - 90, y=max(W.y(41.5, -132), W.y(57.5, -141)) - .05, clear=10)
    put(A.signpost(3), 20.5, -118, 0, clear=1)
    for x, z in ((14, -149), (-14, -154), (78, -148)):
        put(A.stone_lantern(), x, z)
    # ---------------------------------------------------------------- gorge bridge
    zz = np.linspace(112, 172, 601)
    prof = W.at(W.h, np.full(601, -2.), zz)
    lip = max(prof[:80].mean(), 14)
    i0 = np.flatnonzero((prof < lip - 1.6) & (zz > 116))[0]
    i1 = np.flatnonzero((prof < prof[-60:].mean() - 1.6) & (zz < 168))[-1]
    P, Q = (-2, prof[max(i0 - 16, 0)] + .15, zz[i0] - 1.7), (-2, prof[min(i1 + 16, 600)] + .15, zz[i1] + 1.7)
    S.append((A.bridge_rope(P, Q, 2.4, 2.0), np.eye(4)))
    mk['spot']['gorge_bridge'] = [P, Q]
    free += [(-2, P[2] - 2, 5), (-2, Q[2] + 2, 5)]
    # ---------------------------------------------------------------- kiln village
    look(A.kiln(4), -21, 181, -6, 182, clear=8)
    look(A.kiln(4), -20, 193, -6, 188, clear=8)
    look(A.hanok(3, 2.1, 3.2, tile=False, seed=11), 8, 190, -8, 186, clear=7)
    look(A.shelf(3), 1.5, 177, -8, 184, clear=2)
    look(A.shelf(4), 5.5, 178.5, -8, 184, clear=2)
    look(A.shelf(5), -12, 173, -8, 184, clear=2)
    look(A.stall(6, '#d8432f'), 3, 198, -8, 188, clear=3)
    look(A.jars(8, 9), 14, 181, 8, 190, clear=3)
    put(A.cart(), -13, 200, 70, clear=2)
    look(A.hanok(2, 2.1, 3.0, tile=False, seed=12), -106, 226, -100, 214, clear=6)
    for x, z in ((-3, 203), (-10, 170), (2, 219), (11, 220)):
        put(A.stone_lantern(), x, z)
    for i in range(5):
        put(E.banner(['#f2c23c', '#3fae86', '#e2492f', '#f4f2ea', '#3a66c4'][i], 4.4, i), -4 + i * 5, 234 - abs(i - 2) * 1.2, 20)
    # ---------------------------------------------------------------- silver hill
    dyn['mochi'] = (A.mochi_mill(), T(-214, W.y(-214, 5), 5, 60))
    look(A.shrine(1), -150, 24, -150, 4, clear=4)
    look(A.pavilion(4, 2.0, dan=False), -231, 6, -200, 20, clear=4)
    put(A.signpost(3), -100, 7.5, 0, clear=1)
    for x, z in ((-196, 9), (-212, 18), (-144, 16)):
        put(A.stone_lantern(), x, z)
    # ---------------------------------------------------------------- bamboo
    look(A.pavilion(6, 2.6), 184, 62, 150, 40, clear=6)
    look(A.shrine(2), 150, -1, 150, -14, clear=4)
    put(A.gate(), 118, -7.4, 83, clear=4)
    put(A.signpost(3), 98, -9.5, 0, clear=1)
    for x, z in ((131, -5), (163, -20), (196, -16.5), (205, -8)):
        put(A.stone_lantern(), x, z)
    for x, z, f in ((114, -10.5, False), (114, -3.6, True)):
        put(A.jangseung(f), x, z, -90, clear=1)
    # ---------------------------------------------------------------- ruins
    R = (160, -156)
    put(A.pagoda(5, 1.35), 160, -174, 0, clear=4)
    for i, a in enumerate((20, 55, 95, 128, 165, 200, 232, 262, 300, 335)):
        b = np.radians(a)
        x, z = R[0] + np.sin(b) * 25.5, R[1] + np.cos(b) * 24.5
        if abs(a) < 10:
            continue
        put(A.ruin_wall(8.5, 3.0 + 1.8 * (i % 3) * .6, i), x, z, a, dy=-.3, clear=4)
    for i in range(5):
        b = np.radians(i * 72)
        x, z = R[0] + np.sin(b) * 13, R[1] + np.cos(b) * 13
        S.append((column(3.2 - (i * 7 % 3) * .9, i), T(x, W.y(x, z) - .1, z)))
    put(E.waystone('#efe6cf'), *R, clear=20)
    # ---------------------------------------------------------------- summit
    look(A.shrine(3), -131, -178, -100, -120, clear=4)
    for i in range(5):
        put(E.banner(['#f2c23c', '#3fae86', '#e2492f', '#f4f2ea', '#3a66c4'][i], 3.4, i), -126 - i * 1.4, -181.5 + abs(i - 2) * .3, 160)
    # ---------------------------------------------------------------- kite field, coves, camps
    look(A.stall(9, '#3b62b8'), 146, 200, 152, 190, clear=3)
    for i in range(6):
        a = i / 6 * 6.283
        put(E.banner(['#f2c23c', '#3fae86', '#e2492f', '#f4f2ea', '#3a66c4', '#e2492f'][i], 5., i), 152 + np.cos(a) * 9.5, 198 + np.sin(a) * 9.5, 40)
    look(A.shrine(4), 62, 228, 60, 210, clear=3)
    for i, (x, z, n) in enumerate(((-120, 88, 2), (120, 60, 2), (-176, -70, 2), (62, 212, 1), (-58, 206, 2), (-70, -104, 2), (150, 100, 2))):
        put(E.camp(i, n), x, z, i * 77, clear=9.5)
        mk['camp'].append([x, W.y(x, z), z])
    put(A.signpost(3), 5.5, 118, 0, clear=1)
    for x, z in ((-140, 60), (-190, 60), (30, 70), (-20, 96), (96, 26), (70, -120), (-60, -40), (-110, -20), (34, -62), (190, 96), (100, 200), (-150, 206)):       # loose fences and stacks in the fields
        k = r.integers(0, 3)
        if k == 0:
            put(A.straw_stack(1.), x, z, 0, clear=2)
            put(A.straw_stack(.85), x + 2.4, z + .8, 0, clear=2)
        elif k == 1:
            for i in range(3):
                put(A.fence(5.8, i), x + i * 6 * .94, z + i * 6 * .34, -20, clear=3.4)
        else:
            put(A.ruin_wall(5., 2.0, int(x) + 400), x, z, r.random() * 180, dy=-.2, clear=3)
    # ---------------------------------------------------------------- islets
    isl = []
    for i, (x, y, z, R_, k) in enumerate(((-20, 62, -250, 12, 'pine'), (240, 70, -160, 13, 'plum'), (262, 46, 120, 11, 'zelk'), (120, 52, 262, 12, 'maple'), (-120, 60, 262, 11, 'maple2'), (-272, 72, 80, 12, 'poplar'), (-262, 88, -60, 10, 'pine'),
                                           (60, 78, 60, 8, 'plum'), (-20, 92, -60, 8, 'ginkgo'), (150, 108, -40, 9, 'plum'))):
        K, top = E.islet(R_, 1.25, i)
        S.append((K, T(x, y, z)))
        isl.append((x, y, z, R_, k, top))
        mk['spot'][f'islet{i}'] = [x, y + top(np.array([0.]), np.array([0.]))[0], z]
    AL = (110, 165, -250)
    K, top = E.islet(34., .95, 40, grass=('#8fb59a', '#c9d6a0'), plate=27.)
    S.append((K, T(AL[0], AL[1] - 1.2, AL[2])))
    dyn['altar'] = (A.altar_ring(26.), T(*AL))
    mk['spot']['altar'] = [AL[0], AL[1] + .62, AL[2]]
    dyn['rim'] = (E.rim(lambda x, z: W.y(x, z)), np.eye(4))
    inst = plants(W, free, isl, r)
    # rocks: merged with the scenery
    near = scatter(W, 5200, 5.0, lambda x, z: np.where(W.at('slope', x, z) > .55, .30, .06) * np.where(W.g_rd(x, z) > .05, 0, 1), 91, free, slope=1.4)
    for i, (x, z) in enumerate(near[:330]):
        s = (.35 + r.random() ** 3 * 2.4)
        ks = W.at('ks', x, z) > .5
        K = Kit().add(A.rock(int(i % 14), 1., .75), ROCK, '#d9a988' if ks else '#efe6d6', 28, var=.15)
        put(K, x, z, r.random() * 360, s, dy=-.25 * s)
    spots(W, mk)
    return S, dyn, inst, mk


def bxk(w, h, d, layer, c):
    return Kit().add(bx(w, h, d), layer, c, 0)


def cylk(r_, h):
    return Kit().add(cyl(r_, r_, h, 7), PILLAR, '#8a6244', 50)


def column(h, seed):
    """broken carved pillar"""
    K = Kit()
    K.add(bx(1.5, .35, 1.5, bev=.05), GRANITE, '#d9cdb8', 20)
    K.add(cyl(.55, .50, h, 12, 0, .35), GRANITE, '#e9dfcb', 40, uv='st', scale=(3, h / 1.2))
    g = np.random.default_rng(seed)
    K.add(A.rock(seed + 70, .52, .5), GRANITE, '#d9cdb8', 25, xf=T(0, h + .3, 0))
    K.add(cyl(.52, .52, 1.3, 12), GRANITE, '#d9cdb8', 40, xf=T(1.5, .4, 1.2, g.random() * 360, 1, 90))
    return K


def scatter(W, n, rmin, dens, seed, free=(), slope=.62, rim=7., wet=False):
    """blue noise points where dens(x,z) (0..1) allows"""
    r = np.random.default_rng(seed)
    p = (r.random((n, 2)) - .5) * SIZE
    x, z = p[:, 0], p[:, 1]
    ok = (W.at('rim', x, z) > rim) & (W.at('slope', x, z) < slope)
    if not wet:
        ok &= W.dry(x, z)
    ok &= r.random(n) < dens(x, z)
    p = p[ok]
    if len(free):
        f = np.array(free)
        d = np.hypot(p[:, None, 0] - f[None, :, 0], p[:, None, 1] - f[None, :, 1])
        p = p[(d > f[None, :, 2] + min(rmin, 3) * .5).all(1)]
    cell, out = {}, []
    rr = rmin * rmin
    for q in p:
        a, b = int(q[0] // rmin), int(q[1] // rmin)
        if any((q[0] - o[0]) ** 2 + (q[1] - o[1]) ** 2 < rr for i in (-1, 0, 1) for j in (-1, 0, 1) for o in cell.get((a + i, b + j), ())):
            continue
        cell.setdefault((a, b), []).append(q)
        out.append(q)
    return np.array(out).reshape(-1, 2)


def _dry(self, x, z):
    h = self.at(self.h, x, z)
    lake = (self.at('lake', x, z) < 1.25) & (h < LAKE['level'] + .55)
    return ~lake & (self.at('stream', x, z) > 1.8)


World.dry = _dry
World.g_rd = lambda self, x, z: self.at('rd', x, z)


def plants(W, free, isl, r):
    from terrain import noise
    I = []         # kind, variant, x, y, z, scale
    nz_ = lambda x, z, f, s: noise(x * f, z * f, s)
    at, rd = W.at, W.g_rd
    V = dict(ginkgo=3, maple=3, maple2=3, zelk=3, pine=3, plum=3, poplar=2, willow=2, persimmon=2, bamboo=3)

    def add(kind, P, s0=.85, s1=1.2, dy=-.12):
        for x, z in P:
            I.append((kind, int(r.integers(0, V.get(kind, 3))), x, W.y(x, z) + dy, z, s0 + (s1 - s0) * r.random()))
        return [(x, z, 1.3) for x, z in P]
    clear = list(free) + [(2, 8, 28)]
    off = lambda x, z, k: rd(x, z) < k
    # bamboo sea
    P = scatter(W, 30000, 3.7, lambda x, z: np.where((at('ke', x, z) > .55) & off(x, z, .02), np.clip(.55 + nz_(x, z, .03, 1) * 1.3 + .5 * (np.abs(z + 10) < 16), 0, 1), 0), 1, clear, slope=1.0)
    bam = P[np.argsort(np.hypot(P[:, 0] - 178, P[:, 1] + 10))][:390]
    clear += add('bamboo', bam, .85, 1.15)
    # maple south
    P = scatter(W, 16000, 6.6, lambda x, z: np.where((z > 152 - 8 * nz_(x, z, .02, 2)) & off(x, z, .05), np.clip(.35 + nz_(x, z, .022, 3) * 1.5, .02, 1), 0), 2, clear)
    k = nz_(P[:, 0], P[:, 1], .03, 4) + r.normal(size=len(P)) * .25
    clear += add('maple', P[k > .05]) + add('maple2', P[(k <= .05) & (k > -.5)]) + add('pine', P[k <= -.5])
    # north: pines and zelkova, willows on the shore
    lake_d = lambda x, z: np.hypot((x - 26) / 70, (z + 196) / 47)
    P = scatter(W, 9000, 8.0, lambda x, z: np.where((lake_d(x, z) < 1.42) & (z < -120) & off(x, z, .05), .5, 0), 3, clear)
    clear += add('willow', P[::3]) + add('plum', P[1::3]) + add('zelk', P[2::3])
    P = scatter(W, 20000, 6.4, lambda x, z: np.where((z < -84 - 14 * nz_(x, z, .02, 5)) & off(x, z, .05) & (W.h_(x, z) < 92), np.clip(.30 + nz_(x, z, .024, 6) * 1.5, .02, 1), 0), 4, clear, slope=.8)
    k = W.h_(P[:, 0], P[:, 1]) * .02 + r.random(len(P)) - .85
    clear += add('pine', P[k > 0], .8, 1.25) + add('zelk', P[k <= 0])
    # great ginkgo's children and the village
    P = scatter(W, 9000, 7.0, lambda x, z: np.where(off(x, z, .05), np.clip(1.15 - np.hypot(x + 70, z - 48) / 46, 0, .7), 0), 5, clear + [(-66, 50, 15)])
    clear += add('ginkgo', P)
    P = scatter(W, 5000, 8.5, lambda x, z: np.where(off(x, z, .03) & (np.hypot(x, z - 6) < 62) & (np.hypot(x, z - 6) > 30), .55, 0), 6, clear)
    clear += add('persimmon', P[::2]) + add('plum', P[1::2])
    # meadows in the middle
    P = scatter(W, 16000, 8.5, lambda x, z: np.where((z > -92) & (z < 134) & (x > -100) & (x < 118) & off(x, z, .05), np.clip(nz_(x, z, .021, 7) * 1.7 - .05, .015, .9), 0), 7, clear)
    k = r.random(len(P))
    clear += add('zelk', P[k > .30], .85, 1.35) + add('plum', P[k < .16]) + add('pine', P[(k >= .16) & (k <= .30)])
    # silver west: few pale trees in small groups
    P = scatter(W, 9000, 7.0, lambda x, z: np.where((at('kw', x, z) > .5) & off(x, z, .05), np.clip(nz_(x, z, .028, 8) * 1.6 - .28, .006, .7), 0), 8, clear)
    clear += add('poplar', P, .8, 1.15)
    # islets
    for i, (x, y, z, R_, kind, top) in enumerate(isl):
        for j in range(3):
            a, d = j * 2.4 + i, R_ * (.40 + .12 * j)
            px, pz = np.cos(a) * d, np.sin(a) * d
            I.append((kind, j % V[kind], x + px, y + float(top(np.array([px]), np.array([pz]))[0]) - .15, z + pz, .8 + .1 * j))
    # low growth
    P = scatter(W, 30000, 4.6, lambda x, z: np.where(off(x, z, .02), np.clip(.16 + nz_(x, z, .05, 9) * .5, .02, .5), 0), 9, clear, slope=.8)[:560]
    ks, kw, ke = at('ks', P[:, 0], P[:, 1]) > .5, at('kw', P[:, 0], P[:, 1]) > .5, at('ke', P[:, 0], P[:, 1]) > .5
    u = r.random(len(P))
    add('bush_red', P[ks], .8, 1.4)
    add('bush_dry', P[kw & ~ks], .8, 1.3)
    m = ~ks & ~kw
    add('bush_green', P[m & (u < .45)], .8, 1.5)
    add('bush_azalea', P[m & (u >= .45) & (u < .75)], .8, 1.4)
    add('bush_blue', P[m & (u >= .75)], .8, 1.4)
    P = scatter(W, 20000, 5.0, lambda x, z: np.where(off(x, z, .02), .06, 0), 10, clear)[:90]
    add('mushroom', P, 1.0, 2.0, dy=-.02)
    # water edge
    r2 = np.random.default_rng(5)
    q = (r2.random((60000, 2)) - .5) * SIZE
    h = W.h_(q[:, 0], q[:, 1])
    lk = at('lake', q[:, 0], q[:, 1])
    st, sl = at('stream', q[:, 0], q[:, 1]), at('slvl', q[:, 0], q[:, 1])
    sh = ((lk < 1.25) & (np.abs(h - LAKE['level']) < .45)) | ((np.abs(st) < 1.6) & (np.abs(h - sl) < .5))
    # none grow through the bridges or right before a door
    q1 = [p for p in thin(q[sh], 2.6) if all(np.hypot(p[0] - f[0], p[1] - f[1]) > f[2] * .6 for f in free) and not (abs(p[0] - 25.5) < 2.0 and -200 < p[1] < -140)]
    add('reeds', np.array(q1)[:230], .8, 1.25)
    q2 = q[(lk < .97) & (h < LAKE['level'] - .7) & (h > LAKE['level'] - 3.2) & (nz_(q[:, 0], q[:, 1], .05, 12) > .05)]
    for x, z in thin(q2, 3.6)[:90]:
        I.append(('lotus', int(r.integers(0, 3)), x, LAKE['level'] + .01, z, .9 + .7 * r.random()))
    return I


World.h_ = lambda self, x, z: self.at(self.h, x, z)


def thin(p, rmin):
    cell, out = {}, []
    for q in p:
        a, b = int(q[0] // rmin), int(q[1] // rmin)
        if any((q[0] - o[0]) ** 2 + (q[1] - o[1]) ** 2 < rmin ** 2 for i in (-1, 0, 1) for j in (-1, 0, 1) for o in cell.get((a + i, b + j), ())):
            continue
        cell.setdefault((a, b), []).append(q)
        out.append(q)
    return np.array(out).reshape(-1, 2)


def spots(W, mk):
    """gameplay places on the ground: name -> [x, y, z, facing]"""
    P = lambda x, z, ry=0.: [round(x, 2), round(W.y(x, z), 2), round(z, 2), round(ry, 1)]
    V = (2, 8)
    f = lambda x, z, t=V: P(x, z, face(x, z, *t))
    mk['npc'] = dict(halmae=f(-10.5, -13), hunjang=f(-3, -10.5, (2, 8)), beodeul=f(-20.5, 1.2), beomsoe=f(30.6, 13.4), sori=f(8.5, 17.5), bobusang=f(14.5, 5.5),
                     mujin=f(-59, 47, (-20, 20)), danhwi=f(-14, 184, (-8, 170)), seolha=f(26, -192.5, (26, -150)), eunbyeol=f(-216.5, 8, (-200, 14)))
    mk['spawn'] = f(-56, 46, (0, 6))
    mk['chest'] = [f(*q) for q in ((-55.5, 63.5), (54, -31), (-34, -192), (95.5, -224), (-122, 93), (123, 64), (-179, -73), (160, -170), (-126.5, -174), (64, 224), (-104, 219), (187, 64), (152, -3), (-233, 9), (-150, 18), (147, 203), (-60, 209), (-73, -107),
                                          (153, 103), (22, -202), (12, 183), (-46, 247), (-52, -84), (118, -96), (-168, 104), (232, 74), (-196, -110), (36, 146), (-150, 152), (222, -84))]
    mk['wind'] = [P(*q) for q in ((-40, 142), (-110, 150), (-96, -118), (92, -236), (150, -122), (252, -10), (-250, 40), (20, 252), (166, 196), (60, 70))]
