"""Where everything stands on the second land. build(world) -> static kits, instanced plants, moving parts and gameplay markers."""
import numpy as np
from scipy.spatial import Voronoi
from plan import *
import arch as A
import flora as F
import extra as E
import water as Q
import harbour
import grove   # noqa: the plants of this land
import jeju_kit as J
from ground import noise
from kit import *
from place import *
from terrain import rim_radius

KINDS = dict(camellia=3, tangerine=2, palm=3, cherry=3, windy=3, pine=3, low_canola=3, bush_green=3, bush_blue=3, mushroom=3)
MOVING = ('ship', 'raft', 'magma', 'pool', 'hb0', 'hb1', 'hb2')
GHOST = ('ship', 'raft', 'magma', 'pool')          # casts no baked shade
SOLID = ('rim', 'ship', 'hb0', 'hb1', 'hb2')
V = (-100, 44)                                     # middle of the village
FIELD = SOTDAE['field']


def build(W):
    s = Stage(W)
    S, dyn, mk, free, r, put, look = s.S, s.dyn, s.mk, s.free, s.r, s.put, s.look
    village(W, s)
    beach(W, s)
    # ---------------------------------------------------------------- harbour and waystones
    harbour.dock(W, S, dyn, mk, free, (-172, 190), (-184, 202.5))
    for k, e in (('sea', 'water'), ('wood', 'wood'), ('field', 'earth'), ('pillar', 'metal'), ('fire', 'fire')):
        x, z = SOTDAE[k]
        y = W.y(x, z)
        S.append((E.waystone(E.ELEM[e]), T(x, y - .02, z)))
        S.append((A.sotdae(), T(x, y + .2, z)))
        mk['sotdae'][k] = [x, y + .22, z]
        free.append((x, z, 6))
    x, z = SOTDAE['sea']
    look(J.altar(), x - 6, z - 7.5, x, z), look(J.cairn(2.4, 3), x + 8, z - 6, x, z)
    # ---------------------------------------------------------------- orchard
    O = (-136, -18)
    look(J.house(5.8, 4.0, 4), -149, -31, *O, clear=6)
    for i, P in enumerate(([(-113, -12), (-113, -34), (-128, -44), (-146, -45)], [(-160, -34), (-162, -14), (-152, 4), (-138, 6)], [(-131, 5), (-122, 3)])):
        S.append((J.doldam_run(W, P, 1.1, i), np.eye(4)))
    for x, z in ((-127, -4), (-130, -12), (-142, -28)):
        K = Kit()
        J.basket(K, 0, 0, 1.15, 0, 'fruit'), J.basket(K, .8, .25, .95, 0, 'fruit')
        put(K, x, z, x * 7)
    put(A.cart(), -126.5, -8.5, 200, clear=2)
    # ---------------------------------------------------------------- camellia wood: the hall of the wind grandmother
    H = SOTDAE['wood']
    look(J.shrine_wood(), H[0] - 9, H[1] - 6, H[0] + 4, H[1] + 2, clear=6)
    poles = [(H[0] + np.sin(a) * 12.5, H[1] + np.cos(a) * 12.5) for a in np.radians((-10, 42, 95, 150, 198))]
    for x, z in poles:
        put(E.post(4.6), x, z, clear=1)
    for i in range(4):
        p, q = poles[i], poles[i + 1]
        S.append((J.cloths((p[0], W.y(*p) + 4.3, p[1]), (q[0], W.y(*q) + 4.3, q[1]), 9, .7, i), np.eye(4)))
    for x, z, h in ((-184, -94, 3.0), (-206, -92, 2.6), (-188, -116, 2.8)):
        put(J.cairn(h, int(-x)), x, z, clear=2)
    for x, z in ((-175.5, -66), (-170.5, -69), (-186, -88.5), (-180.5, -91)):
        put(J.squat_lantern(), x, z)
    # ---------------------------------------------------------------- canola fields: walls of black stone between yellow
    look(J.cairn(3.2, 1), FIELD[0] + 1, FIELD[1] + 13.5, *FIELD, clear=3)
    for i, a in enumerate((-64, 0, 64)):                                          # three guardians that once looked at the mountain
        b = np.radians(a + 200)
        x, z = FIELD[0] + np.sin(b) * 9.0, FIELD[1] + np.cos(b) * 9.0
        y = W.y(x, z)
        dyn[f'hb{i}'] = (J.hareubang(2.7, i + 20, i - 1), T(x, y + .30, z, (70, 190, 300)[i]))
        S.append((Kit().add(cyl(.95, .85, .34, 14), BASALT, J.B3, 30), T(x, y - .03, z)))
        mk['spot'][f'hb{i}'] = [round(x, 2), round(y + .3, 2), round(z, 2), (70, 190, 300)[i]]
        free.append((x, z, 2.5))
    fields(W, s)
    # ---------------------------------------------------------------- mountain: breath holes, broken bridge, old rampart
    for i, (x, z) in enumerate(((-60, -78), (-33, -113), (26, -133), (134, 104), (-160, 112), (-154, -57), (112, 128), (84, 84), (190, -94), (96, 226))):
        y = W.y(x, z)
        put(J.vent(i, hot=i < 3), x, z, i * 40, s=(.8 if i in (3, 6, 7) else 1.), clear=4)
        mk['wind'].append([x, round(y, 2), z])
    a = face(54, -27, 84, -28)
    put(J.bridge_stub(1), 57.6, -27.6, a, y=W.y(56, -27.4) + .1, clear=5)
    put(J.bridge_stub(2), 75.6, -28.3, a + 180, y=W.y(77, -28.4) + .1, clear=5)
    mk['spot']['bridge'] = [57.6, round(W.y(56, -27.4), 2), -27.6]
    look(A.signpost(3), 49, -23.5, 40, -20, clear=1), put(A.signpost(3), 133, -13, 30, clear=1), put(A.signpost(3), -33, -26, 200, clear=1)
    for i in range(9):                                                            # rampart in the north east
        b = np.radians(-62 + i * 15.5)
        x, z = 158 + np.sin(b) * 30, -150 + np.cos(b) * -26
        if i != 4:
            put(J.bigwall(8.2, 3.6, i), x, z, -np.degrees(b), dy=-.1, clear=4)
    for x, z in ((196, -38), (196, -66)):
        put(J.cairn(3.0, int(z)), x, z, clear=2)
    look(A.pavilion(4, 2.3, dan=False), 215, -52, 190, -52, clear=5)
    look(J.altar(1), SOTDAE['pillar'][0] + 8, SOTDAE['pillar'][1] - 6, *SOTDAE['pillar'], clear=2)
    look(A.pavilion(6, 2.6), 196, 44, 150, 60, clear=5)
    for (x, z, rr, h) in CONES:
        put(J.cairn(2.8, int(rr)), x + 3, z - 2, clear=2)
    # ---------------------------------------------------------------- fallen tunnel: pieces of its roof
    p = spline(TUBE, 120)
    t = nz(np.gradient(p, axis=0))
    for i, k in enumerate((22, 52, 92)):
        n_ = np.array([-t[k][1], t[k][0]])
        a_, b_ = p[k] + n_ * 12.5, p[k] - n_ * 12.5
        y = (W.y(*a_) + W.y(*b_)) / 2
        K = J.rock_arch(26., 7.5 - i, 2.8, 2.0, i)
        xf = T(p[k][0], y - .5, p[k][1], float(np.degrees(np.arctan2(n_[0], n_[1]))))
        xf[:3, :3] = xf[:3, :3] @ np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.]])
        tilt = float(np.degrees(np.arctan2(W.y(*b_) - W.y(*a_), 25.)))
        S.append((K, xf @ T(0, 0, 0, 0, 1, tilt)))
        mk['spot'][f'arch{i}'] = [round(float(p[k][0]), 2), round(y + 1.6, 2), round(float(p[k][1]), 2)]
    for k in (12, 36, 70, 104):
        x, z = p[k] + np.array([-t[k][1], t[k][0]]) * (4.6 if k % 4 else -4.6)
        put(J.squat_lantern(), x, z, k * 9)
    # ---------------------------------------------------------------- south east: pastures and cherry trees
    for i, P in enumerate(([(28, 166), (48, 160), (72, 162), (92, 172)], [(100, 178), (106, 194), (100, 214), (84, 226)], [(74, 228), (50, 226), (30, 214)], [(22, 206), (18, 186), (24, 172)])):
        S.append((J.doldam_run(W, P, 1.15, i + 7), np.eye(4)))
    for x, z in ((38, 176), (44, 181), (88, 212)):
        put(A.straw_stack(1. + (x % 3) * .1), x, z, clear=2)
    put(J.jeongnang(2), 96, 175, 130, clear=2), put(J.jeongnang(1), 26.5, 210, 45, clear=2)
    look(J.house(6.4, 4.2, 6), 60, 214, 62, 190, clear=6)
    # ---------------------------------------------------------------- camps
    for i, (x, z, n) in enumerate(((-84, -44, 2), (118, -66, 2), (154, -148, 2), (60, -200, 1), (-60, -196, 1), (-176, 92, 2), (92, 194, 2))):
        put(E.camp(i + 11, n), x, z, i * 77, clear=9.5)
        mk['camp'].append([x, W.y(x, z), z])
    # ---------------------------------------------------------------- basalt coast
    S.append((J.columns(W), np.eye(4)))
    # ---------------------------------------------------------------- islets
    isl = []
    for i, (x, y, z, R_, k) in enumerate(((-250, 66, -120, 12, 'camellia'), (-286, 58, 70, 12, 'palm'), (-120, 70, 268, 11, 'cherry'), (40, 58, 282, 12, 'windy'), (238, 50, 196, 11, 'palm'), (292, 74, 20, 12, 'pine'), (262, 86, -150, 12, 'cherry'), (90, 120, -262, 11, 'pine'),
                                           (-90, 92, -230, 10, 'camellia'), (40, 84, 40, 8, 'windy'))):
        K, top = E.islet(R_, 1.25, i + 30, grass=('#6ea648', '#b0c458'), rock_=('#74707c', '#c9c2c6'))
        S.append((K, T(x, y, z)))
        isl.append((x, y, z, R_, k, top))
        mk['spot'][f'islet{i}'] = [x, y + top(np.array([0.]), np.array([0.]))[0], z]
        a, d = i + 1.2, R_ * .44
        px, pz = np.cos(a) * d, np.sin(a) * d
        th_ = [J.cairn(2.4, i), J.hareubang(2.3, i), A.pavilion(4, 1.5), J.bigwall(5., 2.4, i), J.squat_lantern()][i % 5]
        S.append((th_, T(x + px, y + float(top(np.array([px]), np.array([pz]))[0]) - .1, z + pz, -np.degrees(a) - 90)))
    W.isl = [(x, y, z, R_, i * 2.4 + 2.5) for i, (x, y, z, R_, k, t) in enumerate(isl)]
    dyn['rim'] = (E.rim(lambda x, z: W.y(x, z), rim_radius, ROCK, '#5c5a6c', '#c9bcb4', '#b3bd72'), np.eye(4))
    a = np.linspace(0, 2 * np.pi, 41)[:-1]                                                       # the fire that fills the crater
    v = np.vstack([[(0, 0, 0)], *[np.stack([np.cos(a) * q, 0 * a, np.sin(a) * q], 1) for q in (10., 20., 31.)]])
    f = [(0, 1 + (i + 1) % 40, 1 + i) for i in range(40)]
    for k in range(2):
        f += [t_ for i in range(40) for t_ in ((1 + k * 40 + i, 1 + k * 40 + (i + 1) % 40, 41 + k * 40 + i), (1 + k * 40 + (i + 1) % 40, 41 + k * 40 + (i + 1) % 40, 41 + k * 40 + i))]
    dyn['magma'] = (Kit().add((v, np.array(f)), LAVA_, '#ffffff', 180, uv=v[:, [0, 2]] / 5., coll=False, glow=True), T(FIRE[0], CRATER + 3.2, FIRE[1]))
    a = np.linspace(0, 2 * np.pi, 33)[:-1]
    v = np.vstack([[(0, 0, 0)], *[np.stack([np.cos(a) * q, 0 * a, np.sin(a) * q], 1) for q in (4., POOL[2] + 1.0)]])
    f = [(0, 1 + (i + 1) % 32, 1 + i) for i in range(32)] + [t_ for i in range(32) for t_ in ((1 + i, 1 + (i + 1) % 32, 33 + i), (1 + (i + 1) % 32, 33 + (i + 1) % 32, 33 + i))]
    dyn['pool'] = (Kit().add((v, np.array(f)), LAVA_, '#ffffff', 180, uv=v[:, [0, 2]] / 5., coll=False, glow=True), T(POOL[0], CRATER - .26, POOL[1]))
    mk['spot']['pool'] = [POOL[0], CRATER - .26, POOL[1], POOL[2]]
    S.append((J.organ(W, FIRE, (FLOOR + .2, FLOOR + 7.4), falls(), .976), np.eye(4)))                # pillars of stone around the floor
    for x, z, h_, ry, tx, tz, m_ in ((-9, -137, 4.6, 10, 9, -6, 1), (24, -140.5, 5.0, -8, -7, 5, 0), (-13.5, -152, 4.2, 14, -5, 12, -1), (29, -156, 4.4, -12, 12, 8, 1)):      # those who stood guard before him
        K = J.hareubang(h_, int(h_ * 10), m_)
        S.append((K, T(x, W.y(x, z) - .35, z, face(x, z, FIRE[0], POOL[1]) + ry, 1., tx, tz)))
    free.append((*FIRE, FLOOR - 1))
    mk['spot']['crater'] = [FIRE[0], CRATER, FIRE[1], FLOOR]
    q = spline(LAVA, 40)
    mk['lava'] = [[round(float(u), 2) for u in p_] for p_ in q]
    inst = plants(W, free, isl, r)
    near = scatter(W, 5200, 5.0, lambda x, z: np.where(W.at('slope', x, z) > .55, .28, .05) * np.where(W.g_rd(x, z) > .05, 0, 1) * np.where(W.at('mt', x, z) > .55, .3, 1), 91, free, slope=1.4)
    for i, (x, z) in enumerate(near[:300]):
        q = .35 + r.random() ** 3 * 2.3
        put(Kit().add(A.rock(int(i % 14), 1., .75), BASALT, J.B1 * (.85 + .4 * r.random()) * ([1.15, .86, .78] if W.at('mt', x, z) > .3 else [1, 1, 1]), 28, var=.15, scale=2.6 / q), x, z, r.random() * 360, q, dy=-.25 * q)
    spots(W, s)
    lamps(W, S, mk, dyn)
    q = spline(LAVA, 3 * len(LAVA))                                              # after dark the stream lights its banks
    mk['glow'] += [[round(float(x), 2), round(float(y) + .6, 2), round(float(z), 2), round(float(w) * 2.3, 2), 'ff6a2a'] for x, z, y, w in q[::2]]
    return S, dyn, inst, mk


def village(W, s):
    S, dyn, mk, free, put, look = s.S, s.dyn, s.mk, s.free, s.put, s.look
    for i, (x, z, w, d) in enumerate(((-103, 6, 8.6, 4.8), (-131, 23, 7.2, 4.4), (-136, 47, 7.8, 4.6), (-126, 71, 7.0, 4.4), (-82, 80, 7.4, 4.4), (-73, 19, 7.0, 4.4))):
        look(J.house(w, d, i), x, z, *V, clear=7)
    mk['giant'] = ['hackberry', -114, W.y(-114, 47) - .1, 47]
    free.append((-110, 50, 13))
    for a in (20, 75, 130, 300):
        b = np.radians(a)
        look(J.pyeongsang(), -114 + np.sin(b) * 4.6, 47 + np.cos(b) * 4.6, -114, 47)
    put(J.paving(8.5, 60), *V, dy=-.06)
    look(J.fruit_stall(), -86, 33, *V, clear=3), look(A.stall(4, '#3aa7b8'), -83.5, 42, *V, clear=3), look(A.stall(2, '#f4f0e4'), -90, 27.5, *V, clear=3)
    look(J.sculptor(), -79, 59, -96, 50, clear=6)
    put(A.well(), -105, 31, 20, clear=2.5)
    for x, z, h, t in ((-110.5, 75.5, 2.6, (-106, 90)), (-99.5, 77.5, 2.6, (-104, 92)), (-117.5, 9, 2.4, (-126, -6)), (-109.5, 1, 2.4, (-118, -10)), (-89.5, 6, 2.4, (-76, -4)), (-80.5, 9.5, 2.4, (-70, -2))):
        look(J.hareubang(h, int(-x), int(x) % 3 - 1), x, z, *t, clear=1.2)
    put(A.signpost(4), -95, 62, 200, clear=1)
    for x, z in ((-90, 54), (-112, 62), (-117, 31), (-94, 22), (-106, 84), (-70, 31), (-68, 52), (-125, 38), (-123, 58)):
        put(J.squat_lantern(), x, z, x * 31)
    poles = [(-88, 37), (-89, 54), (-101, 59), (-113, 36), (-102, 29)]
    for x, z in poles:
        put(E.post(4.9), x, z)
    for i, (a, b) in enumerate(((0, 1), (1, 2), (3, 4), (4, 0), (0, 2), (1, 4))):
        p, q = poles[a], poles[b]
        P_, Q_ = (p[0], W.y(*p) + 4.8, p[1]), (q[0], W.y(*q) + 4.8, q[1])
        S.append((E.lantern_line(P_, Q_, 6, .5) if i < 4 else J.cloths(P_, Q_, 12, .35, i, .8), np.eye(4)))
    for x, z, t in ((-96, 12, (-103, 6)), (-124, 30, (-131, 23)), (-129, 54, (-136, 47))):
        look(A.jars(int(-x), 6), x, z, *t, clear=2)
    look(A.bench(), -92, 48, *V), look(A.bench(), -101, 36, *V)
    K = Kit()                                                                     # the day's catch in the middle of the market
    for i, (x, z, k) in enumerate(((0, 0, 'shell'), (.75, .3, 'urchin'), (.3, .85, 'shell'), (-.6, .55, 'fruit'))):
        J.basket(K, x, z, 1.1, 0, k)
    put(K, -86.5, 47.5, 30), put(J.rack(5, 3), -93, 29, 70, clear=2), put(J.kelp(5), -87, 57.5, 20, clear=2)
    look(J.hareubang(3.0, 2, 1), -106.5, 40, -84, 46, clear=2)
    # walls along the lanes and behind the houses
    c = lambda a, R: (V[0] + np.sin(np.radians(a)) * R, V[1] + np.cos(np.radians(a)) * R)
    for i, (a0, a1, R) in enumerate(((196, 236, 43), (240, 286, 44), (292, 336, 42), (12, 40, 43), (150, 176, 42))):
        S.append((J.doldam_run(W, [c(a, R + 1.5 * np.sin(a)) for a in np.linspace(a0, a1, 7)], 1.15, i + 20), np.eye(4)))
    S.append((J.doldam_run(W, [(-112.5, 79), (-116.5, 90), (-124, 100)], 1.0, 40), np.eye(4)))
    S.append((J.doldam_run(W, [(-98, 82), (-101, 92), (-108, 102)], 1.0, 41), np.eye(4)))


def beach(W, s):
    S, dyn, mk, free, put, look = s.S, s.dyn, s.mk, s.free, s.put, s.look
    look(J.bulteok(), -62, 70, -40, 76, clear=6)
    for i, (x, z) in enumerate(((-64, 40), (-62.5, 46), (-61, 32))):
        put(J.rack(7, i), x, z, 84 + i * 6, clear=2)
    put(J.kelp(), -65.5, 54, 80, clear=2), put(J.buoy_line(), -58, 52, 100, clear=2), put(J.buoy_line(), -57, 82, 70, clear=2)
    for x, z, ry, k in ((-50.5, 50, 84, 0), (-51.5, 64, 97, 1)):                       # boats pulled up on the sand
        g = float(np.degrees(np.arctan(W.at('slope', x, z))))
        S.append((J.raft(k, k == 0), T(x, W.y(x, z) + .05, z, ry) @ T(0, 0, 0, 0, 1, g * .9)))
        free.append((x, z, 3))
    a = (-47.5, 27.0)
    b = (-31.0, 33.5)
    ry = face(*a, *b)
    put(J.jetty(18.), *a, ry, y=SEA + 1.35, clear=5)
    put(J.lamp_tower(), b[0] + .9, b[1] + .4, ry + 180, y=SEA + 1.35)
    mk['spot']['jetty'] = [b[0] - 3.0, SEA + 1.45, b[1] - 1.2, round(ry, 1)]
    dyn['raft'] = (J.raft(5), T(-30, SEA - .02, 60, 90))
    mk['spot']['raft'] = [-36.4, SEA, 59, 38.6, SEA, 64.3, 0, 13]                                # where the ferry raft turns
    K = Kit()                                                                         # landing on the diver's rock
    K.add(J.batter(3.2, 3., 4., k=.3), STONES, J.DRY, 0, scale=1.25)
    S.append((K, T(38.4, SEA - 2.35, 64.5)))


def fields(W, s):
    """walls between the fields: borders of a loose honeycomb"""
    r = np.random.default_rng(8)
    q = np.array([(x + (j % 2) * 15 + r.normal() * 4.5, z + r.normal() * 4.5) for j, z in enumerate(np.arange(66, 250, 24)) for x in np.arange(-250, -20, 30)])
    vo = Voronoi(q)
    roads = [spline(np.array(p, float), 80) for p in ROADS.values()]
    rd = np.vstack(roads)
    seg = []
    for a, b in vo.ridge_vertices:
        if a < 0 or b < 0:
            continue
        p, e = vo.vertices[a], vo.vertices[b]
        L = np.linalg.norm(p - e)
        if L < 7:
            continue
        t = np.linspace(0, 1, 9)
        m = p + (e - p) * t[:, None] + np.stack([e - p], 0)[:, [1, 0]] * [[-1, 1]] * (.05 * np.sin(t * np.pi))[:, None] * r.normal()
        ok = (W.at('kf', m[:, 0], m[:, 1]) > .62) & (W.at('rim', m[:, 0], m[:, 1]) > 13) & (W.at('slope', m[:, 0], m[:, 1]) < .5)
        ok &= np.array([np.hypot(*(rd - u).T).min() > 4.2 for u in m])
        ok &= np.array([all(np.hypot(u[0] - f[0], u[1] - f[1]) > f[2] + 1.5 for f in s.free) for u in m]) & (np.hypot(m[:, 0] - FIELD[0], m[:, 1] - FIELD[1]) > 14) & (np.hypot(m[:, 0] + 100, m[:, 1] - 44) > 52)
        if r.random() < .5:                                                     # a gap to walk through
            k = int(r.integers(2, 7))
            ok[k] = False
        run = []
        for i in range(10):
            if i < 9 and ok[i]:
                run.append(m[i])
            elif len(run) > 1:
                seg.append(run)
                run = []
            else:
                run = []
    for i, g in enumerate(seg):
        s.S.append((J.doldam_run(W, g, .95, i + 60), np.eye(4)))
    print('field walls', len(seg))


World.dry = lambda self, x, z: (self.at('sea', x, z) > 1.05) & (self.at('lava', x, z) > 3.5)
World.wl = lambda self, x, z: np.where((self.at('sea', x, z) < 1.10) & (self.at('rim', x, z) > -1.5), SEA, -99.)


def plants(W, free, isl, r):
    I = []                                          # kind, variant, x, y, z, scale
    nz_ = lambda x, z, f, s: noise(x * f, z * f, s)
    at, rd = W.at, W.g_rd
    off = lambda x, z, k: rd(x, z) < k
    clear = list(free) + [(*V, 24)]

    def add(kind, P, s0=.85, s1=1.2, dy=-.12):
        for x, z in P:
            I.append((kind, int(r.integers(0, KINDS[kind])), x, W.y(x, z) + dy, z, s0 + (s1 - s0) * r.random()))
        return [(x, z, 1.3) for x, z in P]
    # palms on the sand
    e = lambda x, z: at('sea', x, z)
    P = scatter(W, 60000, 6.2, lambda x, z: np.where((e(x, z) > 1.07) & (e(x, z) < 1.30) & (at('beach', x, z) > .5) & off(x, z, .3), .5, 0), 1, clear, slope=.7)
    clear += add('palm', P[:46], .85, 1.2)
    P = np.array([(-166, 197), (-160, 188), (-176, 181), (-168, 176), (58, 73), (46, 74), (60, 61), (-70, 44), (-72, 88)], float)
    clear += add('palm', P, .9, 1.15)
    # the orchard in rows
    P = np.array([(x, z) for x in np.arange(-158, -114, 6.2) for z in np.arange(-38, 3, 6.0)])
    k = (np.hypot(P[:, 0] + 136, P[:, 1] + 18) < 24) & (np.abs(P[:, 0] + P[:, 1] * .0 + 130) > 3.0) & (np.hypot(P[:, 0] + 149, P[:, 1] + 31) > 8)
    clear += add('tangerine', P[k] + r.normal(size=(k.sum(), 2)) * .25, .85, 1.1)
    # camellias
    P = scatter(W, 40000, 4.9, lambda x, z: np.where((at('kw', x, z) > .30) & off(x, z, .05) & (at('tube', x, z) < .1), np.clip(at('kw', x, z) * 1.1 + nz_(x, z, .03, 1) * .8 - .1, 0, 1), 0), 2, clear, slope=.9)
    k = r.random(len(P))
    clear += add('camellia', P[k > .10][:270], .85, 1.3) + add('windy', P[k <= .10], 1., 1.3)
    # king cherries along the ways of the south west and in the pastures
    for name, side in (('harbour', 1), ('field', 1), ('oreum', 1)):
        q = spline(np.array(ROADS[name], float), 400)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        t = nz(np.gradient(q, axis=0))
        for i, d in enumerate(np.arange(8, L[-1] - 4, 8.6)):
            j = np.searchsorted(L, d)
            x, z = q[j] + np.array([-t[j][1], t[j][0]]) * (5.2 if i % 2 else -5.2)
            if W.at('rim', x, z) > 9 and all(np.hypot(x - f[0], z - f[1]) > f[2] + .5 for f in clear) and W.at('slope', x, z) < .5 and np.hypot(x + 100, z - 44) > 48:
                clear += add('cherry', [(x, z)], .9, 1.15)
    P = scatter(W, 9000, 8.5, lambda x, z: np.where((z > 140) & (x > -20) & off(x, z, .05), np.clip(nz_(x, z, .03, 4) * 1.6 + .02, .02, .8), 0), 3, clear)
    k = r.random(len(P))
    clear += add('cherry', P[k < .6], .9, 1.2) + add('windy', P[k >= .6], .9, 1.3)
    # pines: around the foot of the mountain and on the plateau
    P = scatter(W, 22000, 6.4, lambda x, z: np.where((at('mt', x, z) < .30) & (at('mt', x, z) > .0) & off(x, z, .05) & (at('kw', x, z) < .3) & (W.h_(x, z) < 62), np.clip(.22 + nz_(x, z, .024, 6) * 1.5, .02, 1), 0), 4, clear, slope=.8)
    clear += add('pine', P[:190], .8, 1.25)
    P = scatter(W, 9000, 7.5, lambda x, z: np.where((at('kb', x, z) > .5) & off(x, z, .05), np.clip(nz_(x, z, .035, 7) * 1.5, .03, .8), 0), 5, clear, slope=.7)
    clear += add('pine', P[:30], .8, 1.2)
    # everywhere else: trees bent by the wind in loose groups, a cherry here and there
    P = scatter(W, 24000, 7.6, lambda x, z: np.where((at('kf', x, z) < .3) & (at('kw', x, z) < .3) & (at('mt', x, z) < .05) & off(x, z, .05) & (e(x, z) > 1.3), np.clip(nz_(x, z, .024, 8) * 1.7 - .05, .02, .85), 0), 6, clear)
    k = r.random(len(P))
    clear += add('windy', P[k > .24], .9, 1.35) + add('cherry', P[(k > .12) & (k <= .24)], .85, 1.1) + add('pine', P[k <= .12], .85, 1.2)
    # top of the lone pillar
    for x, z, sc in ((95.0, 91.0, .95), (97.6, 93.4, .75), (94.6, 94.6, .6)):
        I.append(('pine', 1, x, W.y(x, z) - .2, z, sc))
    for i, (x, y, z, R_, kind, top) in enumerate(isl):
        for j in range(3):
            a, d = j * 2.4 + i, R_ * (.40 + .12 * j)
            px, pz = np.cos(a) * d, np.sin(a) * d
            I.append((kind, j % KINDS[kind], x + px, y + float(top(np.array([px]), np.array([pz]))[0]) - .15, z + pz, .8 + .1 * j))
    # canola in drifts, thickest between the walls
    P = scatter(W, 90000, 2.15, lambda x, z: np.where((at('kf', x, z) > .45) & off(x, z, .02) & (at('rim', x, z) > 7), np.clip(.48 + nz_(x, z, .045, 9) * 1.5 + nz_(x, z, .15, 10) * .4, 0, 1), 0), 7, clear, slope=.6)
    add('low_canola', P[:1700], .85, 1.3, dy=-.05)
    P = scatter(W, 30000, 4.8, lambda x, z: np.where(off(x, z, .02) & (at('kf', x, z) < .5) & (at('mt', x, z) < .30), np.clip(.16 + nz_(x, z, .05, 11) * .5, .02, .5), 0), 9, clear, slope=.8)[:460]
    u = r.random(len(P))
    add('bush_green', P[u < .48], .8, 1.5), add('bush_blue', P[u >= .48], .8, 1.5)
    # the village: hydrangeas under the walls, a few trees between the houses
    c = lambda a, R: (V[0] + np.sin(np.radians(a)) * R, V[1] + np.cos(np.radians(a)) * R)
    P = [c(a + r.normal() * 1.5, R + r.normal() * .4) for a0, a1, R in ((198, 234, 41.2), (242, 284, 42.2), (294, 334, 40.2), (14, 38, 41.2), (152, 174, 40.2)) for a in np.arange(a0, a1, 5.)]
    P = [p for p in P if all(np.hypot(p[0] - f[0], p[1] - f[1]) > f[2] * .55 for f in free)]
    add('bush_blue', P[::2], .9, 1.3), add('bush_green', P[1::3], .9, 1.3)
    add('cherry', [(-116, 84), (-118, 28), (-88, 64), (-141, 34)], .95, 1.1), add('windy', [(-142, 60), (-92, 2), (-66, 30)], 1., 1.2), add('tangerine', [(-122, 62), (-126, 14), (-112, 18), (-74, 74)], .9, 1.05)
    # the three guardians keep a free view: no crown hangs before their faces
    for a in (-64, 0, 64):
        b = np.radians(a + 200)
        x, z = FIELD[0] + np.sin(b) * 9.0, FIELD[1] + np.cos(b) * 9.0
        I[:] = [i for i in I if i[0] not in ('cherry', 'windy', 'pine', 'palm') or (np.hypot(i[2] - x, i[4] - z) > 6.0 and np.hypot(i[2] - x - 1.5, i[4] - z + 3.2) > 6.0)]
    # glowing mushrooms in the fallen tunnel
    P = scatter(W, 30000, 3.4, lambda x, z: np.where(at('tube', x, z) > .8, .6, 0), 10, clear, slope=.9)[:60]
    add('mushroom', P, 1.2, 2.6, dy=-.02)
    return I


def spots(W, s):
    """gameplay places on the ground: name -> [x, y, z, facing]"""
    mk, P, f = s.mk, s.P, s.f
    mk['npc'] |= dict(deogi=f(-66, 60, (-80, 54)), seokdol=f(-81.5, 55.5, (-96, 48)), yeonhwa=f(-199, -106, (-188, -98)), mongdol=f(-184, -99, (-196, -104)), halmang=f(-57.5, 90, (-50, 70)), samchun=f(-131, -7, (-120, 0)), bobusang=f(-87.5, 41, V),
                     yeoul=f(-60, 60, (-75, 55)))
    mk['spawn'] = f(-164, 181, (-140, 158))
    mk['chest'] = [f(*q, (q[0] + 3, q[1] + 5)) for q in ((-158, 193), (-151, -22), (-207, -112), (-139, 160), (186, 20), (-48, -113), (213, -52), (-84, -48), (122, -69), (156, -142), (64, -203), (-64, -199), (-179, 96), (95, 198), (-70, -114), (-118, -56), (-150, -60), (56, 71),
                                             (98.5, 90), (-204, 27), (-31, 207), (116, -196), (-128, -196), (225, 62), (140, 184), (64, 220), (-230, 104), (-60, 236), (226, -110), (-104, -88))]
    mk['dive'] = [[x, round(W.y(x, z), 2), z] for x, z in ((-20, 74), (-4, 48), (14, 62), (10, 106), (34, 90), (70, 50), (76, 104), (44, 116), (100, 62), (112, 100), (124, 84), (140, 124), (32, 36), (60, 30), (154, 140), (90, 130))]


def water(W):
    """the inner sea, its long fall over the edge, threads of water under the islets, the stream of fire"""
    sea = Q.sheet((-64, 264, -12, 212), SEA, lambda X, Z: (W.at('sea', X, Z) < 1.16) & (W.h_(X, Z) < SEA + 1.2) & (W.at('rim', X, Z) > -1.0), g=4.)
    th = np.linspace(.20, 1.10, 500)
    R = rim_radius(th)
    x, z = np.cos(th) * (R - .5), np.sin(th) * (R - .5)
    ok = np.flatnonzero((W.at('sea', x, z) < 1.04) & (W.h_(x, z) < SEA + .4))
    th = np.linspace(th[ok[0]] - .006, th[ok[-1]] + .006, 34)
    R = rim_radius(th)
    E_ = np.stack([np.cos(th), np.sin(th)], 1) * (R + .6)[:, None]
    print('brink', E_[0].round(), E_[-1].round(), 'width', np.linalg.norm(np.diff(E_, axis=0), axis=1).sum().round())
    W.brink = E_
    mist = Q.join([Q.plunge(*W.isl[i]) for i in (0, 2, 5, 7)])
    p = spline(LAVA, 90)
    t = nz(np.gradient(p[:, :2], axis=0))
    lava = Q.ribbon(p[:, :2], p[:, 3] + 1.6, p[:, 2], uv2=t * .8, across=7)
    gz, gx = np.gradient(W.h, 640. / W.h.shape[0])

    def over(q, up, v, across=3, belly=0.):                                        # a skin of fire that lies on the ground
        t = nz(np.gradient(q[:, :2], axis=0))
        n_, u = np.stack([-t[:, 1], t[:, 0]], 1), np.linspace(-1, 1, across)
        P = (q[:, None, :2] + n_[:, None] * u[None, :, None] * q[:, None, 2:3]).reshape(-1, 2)
        m = Q.ribbon(q[:, :2], q[:, 2], W.y(P[:, 0], P[:, 1]).reshape(len(q), across), uv2=t * v, across=across)
        g = nz(np.stack([-W.at(gx, P[:, 0], P[:, 1]), np.ones(len(P)), -W.at(gz, P[:, 0], P[:, 1])], 1))
        m['v'] = m['v'] + g * (up + belly * np.tile(1 - u * u, len(q)))[:, None]
        return m

    veins_ = Q.join([over(q, .045, .25) for q in veins()] + [over(q, .34, 2.6, 7, .55) for q in falls()])
    lake = Q.sheet((FIRE[0] - 34, FIRE[0] + 34, FIRE[1] - 34, FIRE[1] + 34), CRATER + .30, lambda X, Z: (np.hypot(X - FIRE[0], Z - FIRE[1]) < 33) & (W.h_(X, Z) < CRATER + 1.2), g=2.5)
    return [('w_sea', sea), ('w_fall_rim', Q.brink(E_, np.stack([np.cos(th), np.sin(th)], 1), SEA)), ('w_fall_isl', mist), ('w_lava', lava), ('d_veins', veins_), ('d_lake', lake)]
