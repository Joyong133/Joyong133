"""Where everything stands on the third land. build(world) -> static kits, instanced plants, moving parts and gameplay markers."""
import numpy as np
from plan import *
import arch as A
import flora as F
import extra as E
import water as Q
import harbour
import grove    # noqa
import winter   # noqa: the plants of this land
import north_kit as B
from ground import noise
from kit import *
from place import *
from terrain import rim_radius

KINDS = dict(fir=3, snowpine=3, birch=3, rimed=3, maple=3, bush_berry=3, bush_dwarf=3, low_plume=3)
MOVING = ('ship', 'ice0', 'ice1', 'ice2', 'ice3', 'ice4')
GHOST = ('ship', 'ice0', 'ice1', 'ice2', 'ice3', 'ice4')
SOLID = ('rim', 'ship')
COVER = True                                       # snow lies on everything that faces the sky
V = (-116, 92)                                     # middle of the village
FORT = (-132, -118)
around = lambda c, a, R: (c[0] + np.sin(np.radians(a)) * R, c[1] + np.cos(np.radians(a)) * R)


def build(W):
    s = Stage(W)
    S, dyn, mk, free, r, put, look = s.S, s.dyn, s.mk, s.free, s.r, s.put, s.look
    village(W, s)
    fortress(W, s)
    # ---------------------------------------------------------------- harbour and waystones
    harbour.dock(W, S, dyn, mk, free, (140.5, 237), (147.3, 252.8))
    for k, e in (('lake', 'water'), ('spring', 'earth'), ('birch', 'wood'), ('fort', 'metal'), ('fire', 'fire')):
        x, z = SOTDAE[k]
        y = W.y(x, z)
        S.append((E.waystone(E.ELEM[e]), T(x, y - .02, z)))
        S.append((A.sotdae(), T(x, y + .2, z)))
        mk['sotdae'][k] = [x, y + .22, z]
        free.append((x, z, 6))
    look(A.signpost(3), 121, 200, 134, 214, clear=1)
    for x, z, t, k in ((128.6, 199.5, (134, 214), 0), (121.2, 203.5, (134, 214), 1)):       # two posts greet whoever lands
        look(B.frozen_post(3.4, k), x, z, *t, clear=1.5)
    for i, (x, z) in enumerate(((139, 206), (128, 219), (141.5, 210), (145.4, 231), (135.2, 232.4), (143.4, 222), (133.4, 222.5))):
        put(B.ice_lantern(i), x, z, i * 50)
    look(B.sledge(1, True), 142.5, 203, 120, 190, clear=3)
    # ---------------------------------------------------------------- the fork: cairn of wishes, signpost
    look(B.shrine_cairn(2.9, 2), 86.5, 174, 80, 166, clear=3), look(A.signpost(3), 84, 160.5, 80, 180, clear=1)
    for i, (x, z) in enumerate(((60, 151.5), (22, 138.5), (-16, 137), (-52, 112.5), (-78, 111.5))):                     # lights along the way
        put(B.ice_lantern(i + 3), x, z, i * 31)
    look(B.shrine_cairn(2.2, 5), -46.5, 50.5, -56, 56, clear=3)
    # ---------------------------------------------------------------- pollack racks behind the village
    D = (-98, 138)
    for i, (x, z, ry) in enumerate(((-103, 132.5, 8), (-103.5, 138.5, 8), (-103, 144.5, 8), (-91, 135, 8), (-90.5, 141, 8))):
        put(B.pollack_rack(9. if i < 3 else 6., i), x, z, ry, clear=5)
    look(B.stilt_store(3), -86, 129, *D, clear=3.5), look(B.sledge(0, False), -95.5, 128.5, -80, 126, clear=2)
    # ---------------------------------------------------------------- lake: islet, boats caught in the ice, fishing holes
    x, z = SOTDAE['lake']
    look(B.stone_tiger(1.5, 0, 1), x - 3.6, z + 3.8, x - 12, z + 12, clear=1.5), look(B.shrine_cairn(1.9, 1), x + 5.0, z - 3.4, x, z, clear=2)
    for x, z, ry, tl in ((-28, 52, 200, 9), (100, 44, 130, -7), (30, -2, 80, 6)):
        S.append((B.old_boat(int(x)), T(x, W.y(x, z) - .12, z, ry, 1.15, 3, tl)))
        free.append((x, z, 2.5))
    for i, (x, z, ry, t) in enumerate(((-26, 40, 200, 1), (-17, 47, 160, 0), (-14, 36, 250, 0), (6, 22, 120, 0), (70, 62, 20, 1), (79, 57, 320, 0))):
        put(B.ice_hole(i, bool(t)), x, z, ry, clear=3)
        mk['spot'][f'hole{i}'] = [round(x, 2), round(W.y(x, z), 2), round(z, 2), ry]
    for i, (x, z) in enumerate(((-42, 41.5), (-37, 45), (-21, 43.5), (74, 59.5))):
        put(B.ice_lantern(i + 9), x, z, i * 40)
    for i, (x, z, h) in enumerate(((16, -10, 3.4), (26, -16, 2.6), (-6, -6, 3.0), (104, 14, 2.4), (-36, 18, 2.2))):                       # where the river of ice pushes into the lake
        thorn(W, put, B.thorns(i, 7, h, 1.2 + h * .25), x, z, i * 70, clear=3)
    # ---------------------------------------------------------------- the frozen fall and its pond
    x, z = FALL[:2]
    S.append((B.frozen_fall(17., 31.5), T(x, FALL[3] - 1.2, z + 2.2)))
    mk['spot']['fall'] = [x, FALL[3], z + 8]
    for i, (dx, dz, h) in enumerate(((-9.5, 8, 2.4), (9, 9, 2.8), (-11, 17, 1.8))):
        thorn(W, put, B.thorns(i + 10, 6, h, 1.3), x + dx, z + dz, i * 90, clear=2)
    look(B.shrine_cairn(2.0, 7), 104, -35.5, 94, -45, clear=2)
    # ---------------------------------------------------------------- warm valley
    for i, (x, z, rr, y) in enumerate(POOLS):
        S.append((B.pool_stones(rr, i), T(x, y + .25, z)))
    look(B.bath_hut(), -189.5, 9.5, -191, -5, clear=4), look(B.bath_hut(), -162, 4, -177, 9, clear=4)
    look(A.signpost(2), -129.5, -9.0, -120, -14, clear=1), look(B.stone_tiger(1.3, 1, -1), -181, -37.5, -172, -33, clear=1.5)
    for i, (x, z) in enumerate(((-183.5, -49), (-193, -49.5), (-179, -43.5), (-198, -4), (-184, 4.5), (-170.5, 20.5))):
        put(A.stone_lantern(), x, z, i * 20, clear=1)
    look(A.pavilion(6, 2.3), -204, -37.5, -190, -20, clear=4)
    # ---------------------------------------------------------------- the bridge of brushwood
    y0, y1 = W.y(-110.9, -3.2), W.y(-110.3, 14.2)
    S.append((B.brush_bridge(17.4, 2.9), T(-110.6, (y0 + y1) / 2 - .02, 5.5, 90, 1., 0, float(np.degrees(np.arctan2(y1 - y0, 17.4))) * -1)))
    mk['spot']['bridge'] = [-110.6, round((y0 + y1) / 2 + .8, 2), 5.5]
    look(A.signpost(4), -106.5, -18, -112, -6, clear=1)
    for i, (x, z) in enumerate(((-113.4, 15.5), (-108.0, 15.5), (-113.8, -5.0), (-108.4, -5.0))):
        put(B.ice_lantern(i + 13), x, z, i * 40)
    # ---------------------------------------------------------------- the blue crack
    p = spline(RIFT, 300)
    t = nz(np.gradient(p[:, :2], axis=0))
    for i, k in enumerate((46, 118, 205, 262)):
        x, z, y, w = p[k]
        a = float(np.degrees(np.arctan2(t[k][0], t[k][1])))
        S.append((B.ice_arch(w * 2 + 5.5, 6.0 + i * .7, 1.35, i), T(x, W.y(x, z) - .3, z, a)))
        mk['spot'][f'arch{i}'] = [round(float(x), 2), round(W.y(x, z), 2), round(float(z), 2), round(a, 1)]
    for i, k in enumerate((20, 72, 96, 146, 170, 190, 228, 246, 280)):
        x, z = p[k][:2] + np.array([-t[k][1], t[k][0]]) * (1 if i % 2 else -1) * (p[k][3] * .86)
        thorn(W, put, B.thorns(i + 20, 6, 2.2 + 1.2 * (i % 3) * .5, 1.0), x, z, i * 50)
    x, z = DEN[:2]
    for i, a in enumerate((60, 115, 160, 205, 250, 300)):
        q = around((x, z), a, DEN[2] - 1.0)
        thorn(W, put, B.thorns(i + 40, 8, 4.2 + 1.3 * (i % 2), 1.6), *q, i * 60)
    for i, a in enumerate((92, 137, 182, 228, 273)):                                    # those who followed the voice
        q = around((x, z), a, DEN[2] - 3.3)
        dyn[f'ice{i}'] = (B.sleeper(i, 2.3), T(q[0], W.y(*q), q[1], a + 180))
        mk['spot'][f'ice{i}'] = [round(q[0], 2), round(W.y(*q), 2), round(q[1], 2), a + 180]
    mk['spot']['den'] = [x, round(W.y(x, z), 2), z, DEN[2]]
    for i, (x, z, h) in enumerate(((6, -74, 3.0), (30, -86, 3.6), (4, -96, 3.2), (24, -113, 2.8), (-9, -122, 3.0), (-7, -40, 2.6), (25, -58, 2.4), (-52, -56, 2.6), (-56, -84, 3.0))):       # towers of the glacier
        thorn(W, put, B.thorns(i + 50, 8, h, 1.6), x, z, i * 47, clear=3)
    # ---------------------------------------------------------------- hills with fires, each sees the next
    for i, (x, z) in enumerate(BEACONS):
        t = [(-70, 120), (90, 146), (196, 6), (202, -104), (66, -172)][i]
        a = face(x, z, *t)
        y = W.y(x, z)
        S.append((B.beacon(i), T(x, y - .05, z, a)))
        q = T(x, y - .05, z, a) @ np.array([*B.BEACON_TOP, 1.])
        mk['spot'][f'beacon{i}'] = [round(float(v), 2) for v in q[:3]] + [round(a, 1)]
        free.append((x, z, 7))
    # ---------------------------------------------------------------- hermitage on the cliff
    S.append((B.hermitage(), T(196, 83.22, -88.0)))
    mk['spot']['hermitage'] = [196, 83.4, -85.2, 0]
    free.append((196, -90, 6))
    look(B.bell_house(), 207.5, -110, 200, -96, clear=4), look(A.pagoda(3, .62), 187.5, -99, 196, -94, clear=2), look(B.stilt_store(8), 197.5, -114, 200, -104, clear=3)
    for i, (x, z) in enumerate(((190.5, -93.5), (201.5, -93.5), (186.5, -105), (205, -98.5))):
        put(A.stone_lantern(), x, z, 0, clear=1)
    look(harbour.hongsal(3.4, 4.6), 180.5, -108, 170, -108, clear=2)
    # ---------------------------------------------------------------- house of the mountain lord, hut of the ginseng digger
    x, z = (206, 32)
    look(B.spirit_hall(), x + 3, z + 1.5, 190, 28, clear=5)
    for a, b in ((-1, 0), (1, 1)):
        q = (200.5 + a * -.9, 30.6 + a * 2.7)
        look(B.stone_tiger(1.45, b, a), *q, 188, 27 + a * 3, clear=1.5)
    look(B.shrine_cairn(2.6, 9), 199.5, 41, 190, 30, clear=2.5)
    x, z = (-4, 182)
    look(B.bark_hut(), x - 2, z + 2.5, 10, 168, clear=5), look(B.ginseng_rack(), x + 5.2, z + 4.8, 8, 176, clear=2), look(B.ginseng_rack(), x - 7.6, z - 4.5, 0, 172, clear=2)
    look(A.jars(4, 5), x + 7.0, z - .5, 4, 174, clear=2), look(B.sledge(2, True), x - 8.5, z + 3.5, -20, 178, clear=2.5)
    # ---------------------------------------------------------------- the grave below the old yew
    x, z = (-97, -168)
    look(B.grave(), x + 1.2, z - .8, x + 2.5, z + 12, clear=3.5)
    mk['giant'] = ['yew', x - 5.0, W.y(x - 5.0, z - 3.2) - .15, z - 3.2]
    free.append((x - 5, z - 3.2, 9))
    put(B.ice_lantern(40), x - 1.5, z + 4.6), put(B.ice_lantern(41), x + 4.8, z + 3.6)
    mk['spot']['grave'] = s.P(x + 1.5, z + 3.6, 5)
    # ---------------------------------------------------------------- the court of the mountain lord
    x, z = TOP
    S.append((B.court_floor(), T(x, COURT, z)))
    for i, a in enumerate((12, 48, 82, 128, 164, 196, 232, 276, 312, 346)):
        q = around(TOP, a, 25.6)
        K = B.standing_stone(5.2 + 1.5 * ((i * 7) % 3) / 2, i)
        S.append((K, T(q[0], W.y(*q) - .1, q[1], a + 180, 1., 4 * np.sin(i), 3 * np.cos(i * 2))))
    for i, a in enumerate((30, 104, 146, 180, 214, 254, 330)):
        q = around(TOP, a, 27.5)
        thorn(W, put, B.thorns(i + 70, 9, 4.6 + (i % 3), 2.4), *q, i * 60)
    free.append((*TOP, FLOOR + 1))
    mk['spot']['court'] = [TOP[0], COURT, TOP[1], FLOOR]
    # ---------------------------------------------------------------- camps of the goblins, breath holes of the wind
    for i, (x, z, n) in enumerate(((110, 20, 2), (96, -104, 2), (-226, 34, 2), (234, 72, 2), (-176, 158, 2), (-86, -66, 1), (18, 214, 2))):
        put(E.camp(i + 21, n), x, z, i * 83, clear=9.5)
        mk['camp'].append([x, W.y(x, z), z])
    for i, (x, z) in enumerate(((-150, 42), (-146, -131), (66, -44), (184, -72), (-10, 156), (128, 148), (232, 30), (-228, -2), (-60, 6), (-196, 118))):
        y = W.y(x, z)
        put(wind_ring(i), x, z, i * 36, clear=4)
        mk['wind'].append([x, round(y, 2), z])
    # ---------------------------------------------------------------- islets
    isl = []
    for i, (x, y, z, R_, k) in enumerate(((-284, 78, -60, 12, 'fir'), (-262, 70, 132, 11, 'birch'), (-120, 66, 272, 12, 'rimed'), (64, 72, 276, 11, 'fir'), (222, 70, 196, 12, 'birch'), (294, 84, 14, 12, 'fir'), (286, 96, -120, 11, 'snowpine'), (126, 132, -256, 12, 'snowpine'),
                                          (-150, 126, -246, 11, 'snowpine'), (34, 62, 36, 7, 'rimed'))):
        K, top = E.islet(R_, 1.25, i + 50, grass=('#dfe8fa', '#f6f9ff'), rock_=('#6d7894', '#c6d0e4'), vines=('#dcebfa', '#bcd6ee', '#a8c8e6'), turf=WHITE)
        S.append((K, T(x, y, z)))
        isl.append((x, y, z, R_, k, top))
        mk['spot'][f'islet{i}'] = [x, y + top(np.array([0.]), np.array([0.]))[0], z]
        a, d = i + 1.2, R_ * .44
        px, pz = np.cos(a) * d, np.sin(a) * d
        th_ = [B.shrine_cairn(2.2, i), B.stone_tiger(1.5, i, 1 - 2 * (i % 2)), A.pavilion(4, 1.5), B.standing_stone(3.8, i), B.thorns(i + 90, 7, 2.8, 1.2)][i % 5]
        S.append((th_, T(x + px, y + float(top(np.array([px]), np.array([pz]))[0]) - .1, z + pz, -np.degrees(a) - 90)))
    W.isl = [(x, y, z, R_, i * 2.4 + 2.5) for i, (x, y, z, R_, k, t) in enumerate(isl)]
    dyn['rim'] = (E.rim(lambda x, z: W.y(x, z), rim_radius, ROCK, '#6d7690', '#dfe6f2', '#dbe5f8', SNOW), np.eye(4))
    inst = plants(W, free, isl, r)
    # ---------------------------------------------------------------- loose stone
    near = scatter(W, 5600, 5.0, lambda x, z: np.where(W.at('slope', x, z) > .55, .30, .06) * np.where(W.g_rd(x, z) > .05, 0, 1) * np.where((W.at('ice', x, z) > .2) | (W.at('lane', x, z) > .02), 0, 1) * np.where(W.at('up', x, z) > .5, .45, 1), 91, free, slope=1.4)
    for i, (x, z) in enumerate(near[:280]):
        q = .35 + r.random() ** 3 * 2.3
        put(Kit().add(A.boulder(int(i % 14)), ROCK, hexc('#9fb2dc') * (.85 + .35 * r.random()), 40, var=.12, scale=2.6 / q), x, z, r.random() * 360, q, dy=-.25 * q)
    spots(W, s)
    lamps(W, S, mk, dyn)
    return S, dyn, inst, mk


def thorn(W, put, K, x, z, ry, **k):
    v = np.concatenate([p['v'] for p in K.p])
    put(K, x, z, ry, y=low(W, x, z, float(np.hypot(v[:, 0], v[:, 2])[v[:, 1] < .5].max()) * .8), **k)


def low(W, x, z, R):
    """ground below everything that stands within R"""
    a = np.linspace(0, 2 * np.pi, 9)[:-1]
    return min(W.y(x, z), float(W.y(x + np.cos(a) * R, z + np.sin(a) * R).min()))


def wind_ring(i):
    """stones the wind has polished, ribbons that always flutter"""
    K = Kit()
    r = np.random.default_rng(i + 27)
    for k in range(9):
        a = k / 9 * 2 * np.pi
        K.add(A.rock(k + i * 3 + 390, .46 + .14 * r.random(), .95, 12), GRANITE, '#c3cbe0', 25, xf=T(np.cos(a) * 2.2, .02, np.sin(a) * 2.2, k * 50), coll=False)
    for k in range(3):
        a = k / 3 * 2 * np.pi + .4
        x, z = np.cos(a) * 2.5, np.sin(a) * 2.5
        B.log(K, (x, -.2, z), (x * 1.04, 2.5, z * 1.04), .055, B.LOG2, 5, coll=False)
        for j in range(3):
            for fl in (0, 1):
                v, f = quad((0, -.10, 0), (1.05 - .15 * j, -.16, .1), (1.05 - .15 * j, .0, .1), (0, .10, 0))
                K.add((v, f[:, ::-1] if fl else f), CLOTH, B.FIVE[(k + j + i) % 5], 0, xf=T(x * 1.04, 2.35 - j * .28, z * 1.04, 200 + k * 25 + j * 8), wind=np.array([0, 1, 1, 0.]) * 1.2, coll=False)
    return K


def house(W, s, x, z, tx, tz, w, d, seed):
    """a log house, and where its chimney smokes"""
    a = face(x, z, tx, tz)
    s.put(B.log_house(w, d, seed), x, z, a, clear=6.5)
    q = T(x, W.y(x, z), z, a) @ np.array([(w / 2 + .62) * (1 if seed % 2 else -1), 3.55, -d / 2 + .9, 1.])
    s.mk.setdefault('smoke', []).append([round(float(v), 2) for v in q[:3]])


def village(W, s):
    S, dyn, mk, free, put, look = s.S, s.dyn, s.mk, s.free, s.put, s.look
    hx, hz = -137.0, 91.3
    look(B.hearth_hall(), hx, hz, *V, clear=8)
    mk['spot']['hearth'] = [round(hx + .3, 2), round(W.y(hx, hz) + .5, 2), hz, 90]
    mk.setdefault('smoke', []).append([hx - .2, round(W.y(hx, hz) + 6.6, 2), hz])
    for i, (a, R, w, d) in enumerate(((29, 24.5, 7.4, 4.6), (357, 24.5, 7.0, 4.4), (325, 24.5, 7.4, 4.6), (227, 25, 7.2, 4.4), (198, 24.5, 6.8, 4.4), (139, 25, 7.4, 4.6))):
        house(W, s, *around(V, a, R), *V, w, d, i)
    house(W, s, -85.5, 117.5, -84, 106, 6.8, 4.4, 6), house(W, s, -151.5, 101, -138, 99, 6.6, 4.4, 9), house(W, s, -97, 58.5, -108, 60, 6.8, 4.4, 11)
    look(B.stilt_store(0), -142, 109.5, -130, 101, clear=3), look(B.stilt_store(1), -93.5, 100.8, -101, 99, clear=3), look(B.stilt_store(2), -146, 80, -134, 84, clear=3)
    put(A.well(), -109.5, 82.3, 20, clear=2.5), look(A.stall(2, '#3f8f7c'), -102.5, 84.6, *V, clear=3), look(A.stall(4, '#c8452f'), -100.6, 90.2, -112, 91, clear=3)
    look(B.snowman(0), -122.0, 102.2, -112, 92, clear=1.5), look(B.snowman(1, False), -123.8, 101.3, -112, 93, s=.72, clear=1), look(B.snowman(2, False), -105.6, 103.4, -112, 94, s=.86, clear=1)
    look(E.drum(), -119.5, 78.0, *V, clear=3), look(B.sledge(0, True), -130.3, 101.8, -118, 97, clear=2.5), look(A.cart(), -98.5, 104.2, -108, 98, clear=2)
    look(A.signpost(4), -106.6, 99.6, -100, 99, clear=1)
    look(A.jars(11, 7), -122.9, 108.2, -118, 98, clear=2), look(A.jars(12, 6), -128.3, 80.0, -120, 85, clear=2)
    look(A.bench(), -115.5, 100.2, *V), look(A.bench(), -107.6, 93.2, *V), look(B.ginseng_rack(), -106.6, 76.6, -112, 84, clear=2)
    put(E.campfire(), -115.6, 91.6, clear=2)
    for i, a in enumerate((20, 105, 200, 290)):
        K = Kit()
        B.log(K, (-.95, .21, 0), (.95, .21, 0), .21, B.LOG, 8)
        q = around((-115.6, 91.6), a, 2.3)
        look(K, *q, -115.6, 91.6)
    for i, (x, z, t, f) in enumerate(((-91.5, 109.5, (-80, 106), 1), (-95.4, 97.0, (-80, 101), 0), (-108.3, 61.5, (-112, 50), 0), (-115.4, 62, (-112, 50), 1))):                      # guardians at the ways in
        look(B.frozen_post(3.3, i) if i % 2 else A.jangseung(bool(f)), x, z, *t, clear=1.2)
    poles = [around(V, a, 11.6) for a in (22, 82, 142, 202, 246, 300)]
    for x, z in poles:
        put(E.post(4.9), x, z)
    for i in range(6):
        p, q = poles[i], poles[(i + 1) % 6]
        S.append((E.lantern_line((p[0], W.y(*p) + 4.8, p[1]), (q[0], W.y(*q) + 4.8, q[1]), 6, .5, i), np.eye(4)))
    for i, (x, z) in enumerate(((-127.5, 86.6), (-127.5, 96.0), (-104.3, 98.0), (-104.0, 79.5), (-116.6, 74.6), (-110.0, 106.6), (-118.6, 106.0), (-130.6, 83.6), (-130.6, 98.6), (-91.5, 103.9), (-110.6, 70.5), (-90.5, 87))):
        put(B.ice_lantern(i, 1.15), x, z, i * 31)
    for i, (x, z, a, b, h) in enumerate(((-112.0, 103.5, 1.3, .9, .5), (-101.4, 100.6, 1.7, 1.0, .6), (-127.2, 102.8, 1.2, .9, .5), (-122.7, 78.8, 1.4, .9, .5), (-98.4, 86.8, 1.1, 1.5, .6), (-125.4, 82.3, 1.3, .9, .5), (-113.6, 78.4, 1.3, .8, .4), (-106.3, 87.0, 1.0, .7, .35))):
        put(B.heap(Kit(), 0, 0, a, b, h, i), x, z, i * 40)
    c = lambda a, R: around(V, a, R)
    for i, (a0, a1, R) in enumerate(((306, 318, 32), (334, 349, 32.5), (4, 20, 32), (38, 50, 32), (118, 130, 32.5), (148, 162, 31.5), (184, 191, 31.5), (206, 220, 32), (234, 250, 32.5))):
        S.append((B.log_fence(W, [c(a, R + .8 * np.sin(a)) for a in np.linspace(a0, a1, 5)], i), np.eye(4)))


def fortress(W, s):
    S, dyn, mk, free, put, look = s.S, s.dyn, s.mk, s.free, s.put, s.look
    c = lambda a, R: around(FORT, a, R)
    G = (-137.0, -93.0)                                                            # the gate stands where the road comes in
    a = face(*G, -150, -80)
    y = W.y(*G)
    S.append((B.fort_gate(), T(G[0], y - .1, G[1], a)))
    free.append((*G, 7))
    mk['spot']['gate'] = [G[0], round(y, 2), G[1], round(a, 1)]
    d = np.array([np.cos(np.radians(a)), -np.sin(np.radians(a))])                  # along the gate's front
    e0, e1 = G + d * 4.9, G - d * 4.9
    S.append((B.rampart(W, [e0, (-127, -91.5), (-117, -94), (-108, -101), (-103.5, -110), (-102, -120), (-101, -130)], 3.4, 2.3, 1, out=1), np.eye(4)))
    S.append((B.rampart(W, [e1, (-148.5, -98), (-156, -104.5), (-160, -113), (-162, -122), (-163, -131)], 3.4, 2.3, 2, out=-1), np.eye(4)))
    for i, (x, z) in enumerate(((-118, -101), (-152, -106.5))):
        look(B.watchtower(), x, z, FORT[0] + (x - FORT[0]) * 3, -60, clear=3)
    look(B.smithy(), -152.5, -117.5, -138, -116, clear=5)
    mk['spot']['smithy'] = [-150.2, round(W.y(-150.2, -116.5), 2), -116.5, 90]
    look(B.log_house(8.2, 4.8, 8), -142, -139, -134, -122, clear=7), look(B.log_house(7.4, 4.6, 9), -112, -134.5, -126, -122, clear=7)
    look(B.hwacha(), -144.5, -102.5, -150, -88, clear=2), look(B.hwacha(), -127, -98.5, -130, -86, clear=2), look(B.hwacha(), -109.5, -112, -96, -104, clear=2)
    look(B.spear_rack(0), -126, -135.5, -130, -120, clear=2), look(B.spear_rack(1), -156, -110, -146, -112, clear=2)
    look(E.drum(), -117.5, -117.5, -130, -116, clear=3), put(E.campfire(), -135, -116.5, clear=2)
    for i, (dx, dz) in enumerate(((-2.2, .6), (1.9, 1.3), (.3, -2.4))):
        K = Kit()
        B.log(K, (-.9, .2, 0), (.9, .2, 0), .20, B.LOG, 8)
        look(K, -135 + dx, -116.5 + dz, -135, -116.5)
    for i, (x, z) in enumerate(((-143.5, -97.5), (-131, -94.5), (-120, -127), (-148, -127))):
        put(E.banner(['#c8402e', '#2f5fa8', '#3f8f7c', '#e0b040'][i], 4.6, i), x, z, 180)
    for i, (x, z) in enumerate(((-131.5, -103.5), (-139.5, -104.5), (-141, -123.5), (-127, -110.5))):
        put(B.ice_lantern(i + 50), x, z, i * 31)
    for i, (x, z) in enumerate(((-147.5, -112.6), (-148.4, -111.4), (-113.5, -126), (-112.4, -127.2))):
        put(E.crate(.8), x, z, i * 40)
    for i, (x, z, p, q, h) in enumerate(((-126, -103, 2.0, 1.1, .7), (-150, -101.5, 1.4, 1.0, .6), (-106.5, -120, 1.1, 2.4, .9), (-130, -138, 2.2, 1.2, .9), (-157.5, -124, 1.2, 2.0, .8))):
        put(B.heap(Kit(), 0, 0, p, q, h, i + 9), x, z, i * 25)
    look(A.signpost(2), -112.6, -47.5, -106, -38, clear=1)                 # where the climb begins


World.dry = lambda self, x, z: (self.at('ice', x, z) < .3) & (self.at('pool', x, z) < -50) & (self.at('brook', x, z) > 1.0)


def _wl(self, x, z):
    p = self.at('pool', x, z)
    b = self.at('brook', x, z)
    return np.where(p > 20, p, np.where((b < .7) & (self.at('ice', x, z) < .5), self.at('bl', x, z) - .10, -99.))


World.wl = _wl


def plants(W, free, isl, r):
    I = []                                          # kind, variant, x, y, z, scale
    nz_ = lambda x, z, f, s: noise(x * f, z * f, s)
    at, rd = W.at, W.g_rd
    off = lambda x, z, k: rd(x, z) < k
    clear = list(free) + [(*V, 22), (*FORT, 25), (-98, 138, 12)] + [(x, z, rr + 2.5) for x, z, rr, y in POOLS]
    cold = lambda x, z: (at('gl', x, z) < .15) & (at('rift', x, z) < .05) & (at('ice', x, z) < .05)

    def add(kind, P, s0=.85, s1=1.2, dy=-.12):
        for x, z in P:
            I.append((kind, int(r.integers(0, KINDS[kind])), x, W.y(x, z) + dy, z, s0 + (s1 - s0) * r.random()))
        return [(x, z, 1.3) for x, z in P]
    e = lambda x, z: at('lake', x, z)
    # maples in the warm valley, red and gold above green ground
    P = scatter(W, 22000, 6.4, lambda x, z: np.where((at('kh', x, z) > .45) & off(x, z, .05), .55, 0), 1, clear, slope=.8)
    clear += add('maple', P[:22], .85, 1.15)
    # birch country
    P = scatter(W, 42000, 5.6, lambda x, z: np.where((at('kb', x, z) > .35) & off(x, z, .05) & cold(x, z), np.clip(at('kb', x, z) * .9 + nz_(x, z, .03, 1) * 1.0 - .18, .02, 1), 0), 2, clear, slope=.8)
    k = r.random(len(P))
    clear += add('birch', P[k > .12][:215], .85, 1.25) + add('fir', P[k <= .12][:24], .8, 1.1)
    # rime: around the lake, along the river of ice
    P = scatter(W, 46000, 6.6, lambda x, z: np.where((e(x, z) > 1.05) & (e(x, z) < 1.42) & off(x, z, .05) & cold(x, z) & (at('kb', x, z) < .5), np.clip(.30 + nz_(x, z, .04, 3) * 1.4, .03, .9), 0), 3, clear, slope=.75)
    clear += add('rimed', P[:86], .85, 1.2)
    P = scatter(W, 30000, 7.5, lambda x, z: np.where((W.h_(x, z) > 52) & (W.h_(x, z) < 84) & off(x, z, .05) & cold(x, z), np.clip(.14 + nz_(x, z, .03, 4) * 1.2, .02, .7), 0), 4, clear, slope=.85)
    k = r.random(len(P))
    clear += add('rimed', P[k < .42][:44], .8, 1.1) + add('snowpine', P[k >= .42][:60], .8, 1.15)
    # pines on rock and ledges
    for x, z, sc in ((188, -94.5, .9), (203.5, -90.8, .75), (213, -98, 1.), (-89.5, -171, .7), (200, 38, .9), (214, 36, 1.05), (212, 24, .9), (43.5, 27, .7), (55.5, 25, .8)):
        I.append(('snowpine', int(x) % 3, x, W.y(x, z) - .15, z, sc))
        clear.append((x, z, 1.5))
    P = scatter(W, 16000, 7.5, lambda x, z: np.where(off(x, z, .05) & cold(x, z) & (at('slope', x, z) > .42) & (W.h_(x, z) < 60) & (at('kh', x, z) < .2), .30, 0), 5, clear, slope=.95)
    clear += add('snowpine', P[:52], .75, 1.15)
    # the forest: firs in dark bands, thick in the west and south, thin towards the shore of the lake
    d_ = lambda x, z: np.clip(.10 + nz_(x, z, .017, 6) * 1.9 + nz_(x, z, .05, 7) * .5, .02, 1) * np.where(W.h_(x, z) < 58, 1, .25)
    P = scatter(W, 60000, 5.9, lambda x, z: np.where(off(x, z, .05) & cold(x, z) & (at('kb', x, z) < .3) & (at('kh', x, z) < .2) & (e(x, z) > 1.12) & (at('up', x, z) < .35), d_(x, z), 0), 8, clear, slope=.8)
    r.shuffle(P)
    clear += add('fir', P[:330], .80, 1.35)
    for i, (x, y, z, R_, kind, top) in enumerate(isl):
        for j in range(3):
            a, d = j * 2.4 + i, R_ * (.40 + .12 * j)
            px, pz = np.cos(a) * d, np.sin(a) * d
            I.append((kind, j % KINDS[kind], x + px, y + float(top(np.array([px]), np.array([pz]))[0]) - .15, z + pz, .78 + .1 * j))
    # low growth: berries by the ways, dwarf pines on the slopes, silver grass where the wind has swept
    P = scatter(W, 60000, 4.4, lambda x, z: np.where(off(x, z, .02) & cold(x, z) & (rd(x, z) < .02) & (W.h_(x, z) < 62), np.clip(.10 + nz_(x, z, .05, 11) * .6, .01, .5), 0), 9, clear, slope=.8)
    u = r.random(len(P))
    add('bush_berry', P[u < .52][:170], .8, 1.4), add('bush_dwarf', P[u >= .52][:150], .8, 1.5)
    P = scatter(W, 90000, 2.6, lambda x, z: np.where(off(x, z, .05) & cold(x, z) & (at('kh', x, z) < .2) & (W.h_(x, z) < 50), np.where((e(x, z) > 1.02) & (e(x, z) < 1.22), .55, .04) + np.clip(nz_(x, z, .03, 12) * 1.3 - .30, 0, .6), 0), 10, clear, slope=.6)
    r.shuffle(P)
    add('low_plume', P[:620], .8, 1.35, dy=-.05)
    add('bush_berry', [around(V, a + r.normal() * 1.5, R) for a, R in ((309, 30.6), (315, 30.6), (341, 31.2), (12, 30.8), (43, 30.6), (124, 31), (154, 30), (188, 30), (213, 30.6), (242, 31))], .9, 1.3)
    add('fir', [(-146.5, 97.2), (-151, 86), (-125.2, 121.5), (-107.5, 122.5), (-143.5, 69), (-112.5, 54), (-88, 81), (-130.5, 62), (-136, 120), (-95.5, 66.5)], .95, 1.35)
    return I


def spots(W, s):
    """gameplay places on the ground: name -> [x, y, z, facing]"""
    mk, P, f = s.mk, s.P, s.f
    mk['npc'] |= dict(gudeul=f(-133.4, 89.4, V), daon=f(-119.6, 100.6, (-112, 92)), soebi=f(-148.6, -115.4, (-138, -110)), mukeon=f(203.5, -107.5, (196, -98)), mani=f(-2.5, 178.6, (4, 170)), kkadong=f(203.0, 27.0, (194, 28)), bobusang=f(-103.6, 88.0, V),
                     hojin=f(-127, -120, (-136, -112)))
    mk['npc']['gudeul'][1] += .36
    mk['spawn'] = f(137.5, 224, (118, 205))
    mk['chest'] = [f(*q, (q[0] + 3, q[1] + 5)) for q in ((139.5, 218), (-88, 148.5), (-148.8, 113), (-46, 148), (57.5, 27.5), (-33, 55.5), (100.5, -52), (-206, -31.5), (-158, 12), (-38, -84), (-43, -111), (-158, -138), (-106, -140), (203, -87.6 - 2.2), (213, 30), (-9, 190),
                                             (114, 24), (99, -108), (-230, 38), (238, 76), (-180, 162), (-90, -70), (22, 218), (211, 3), (80, 117), (88, -168), (-103.5, -163), (176, 46), (-60, -44), (-122, 210))]


def water(W):
    ice = Q.sheet((MERE[0][0] - 96, MERE[0][0] + 96, MERE[0][1] - 66, MERE[0][1] + 66), LAKE, lambda X, Z: (W.at('lake', X, Z) < 1.10) & (W.h_(X, Z) < LAKE + 1.0), g=4.)
    pond = Q.sheet((POND[0] - 18, POND[0] + 18, POND[1] - 18, POND[1] + 18), POND[3], lambda X, Z: (np.hypot(X - POND[0], Z - POND[1]) < POND[2] + 3) & (W.h_(X, Z) < POND[3] + .9), g=3.)
    k = np.clip((1 - W.at('lake', ice['v'][:, 0], ice['v'][:, 2])) * 3.2, 0, 1)
    ice['c'] = np.c_[k, k, k, np.ones(len(k))]
    k = np.clip(1 - np.hypot(pond['v'][:, 0] - POND[0], pond['v'][:, 2] - POND[1]) / POND[2], 0, 1)
    pond['c'] = np.c_[k, k, k, np.ones(len(k))]
    p = spline(BROOK, 130)
    t = nz(np.gradient(p[:, :2], axis=0))
    brook = Q.ribbon(p[:, :2], p[:, 3] + 2.0, p[:, 2] - .10, uv2=t * .9)
    pools = Q.join([Q.sheet((x - rr - 3, x + rr + 3, z - rr - 3, z + rr + 3), y, lambda X, Z: (np.hypot(X - x, Z - z) < rr + 2.4) & (W.h_(X, Z) < y + .8), g=1.6) for x, z, rr, y in POOLS])
    return [('w_ice', Q.join([ice, pond])), ('w_brook', brook), ('w_pools', pools)]
