"""Ground of the second land: inner sea, mountain of fire, crown of rock, old cones, fields."""
from ground import *
from plan import *
from lair import ring_at


def rim_radius(th):
    a = np.angle(np.exp(1j * (th - .665)))                 # a bite out of the edge where the sea runs over
    return 274 + 13 * np.sin(2 * th + 1.9) + 10 * np.sin(5 * th + .6) + 6 * np.sin(9 * th + 2.4) + 3.5 * np.sin(21 * th + .3) - 20 * np.exp(-(a / .20) ** 2)


def sea_dist():
    """normalised distance to the shore: below 1 is sea"""
    w1, w2 = fbm(X, Z, .012, 3, 401) * 13, fbm(X, Z, .012, 3, 402) * 13
    e = np.full(X.shape, 9.)
    for (cx, cz), (rx, rz) in BAY:
        e = np.minimum(e, np.hypot((X - cx + w1) / rx, (Z - cz + w2) / rz))
    d, i, q = dist_to(MOUTH)
    return np.minimum(e, (d + w1 * .5) / 37.)


def build():
    r, th = np.hypot(X, Z), np.arctan2(Z, X)
    rim = rim_radius(th) - r
    w1, w2 = fbm(X, Z, .009, 3, 411) * 14, fbm(X, Z, .009, 3, 412) * 14
    h = 21.5 + 4.2 * fbm(X, Z, .009, 5, 413) + 1.6 * fbm(X, Z, .03, 4, 414)
    h += ss(-20, -190, Z) * 5 + ss(-120, -230, X) * 5
    # fields in the south west: broad soft waves
    kf = ss(70, 104, Z + w1) * ss(-62, -92, X + w2 * .6)
    h = lerp(h, 21.5 + 2.8 * fbm(X, Z, .011, 2, 421) + 6.5 * ss(-120, -230, X) + .5 * fbm(X, Z, .05, 2, 422), kf * .9)
    # camellia wood: folded hills
    kw = ss(-96, -168, X + w1 * 1.6) * ss(-6, -76, Z + w2 * 1.6)
    h = lerp(h, 32 + 6 * fbm(X, Z, .016, 4, 431) + 3.5 * ridge(X, Z, .02, 3, 432), kw * .9)
    # north east plateau of black rock, highest at the shore
    kb = ss(112, 150, X + w1 * .8) * ss(104, 74, Z + w2) * ss(-24, 2, Z + w1)
    h = lerp(h, 30.5 + 1.7 * fbm(X, Z, .03, 3, 441), kb)
    # old cones with a dimple on top
    for x, z, rr, hh in CONES:
        d = np.hypot(X - x + w1 * .35, Z - z + w2 * .35)
        k = ss(rr, rr * .16, d)
        h = h + hh * (k - .30 * ss(rr * .34, 0, d))
    # the mountain of fire: gullied flanks, a crater with a flat bottom
    fx, fz = FIRE
    a = np.arctan2(Z - fz, X - fx)
    w3 = fbm(X, Z, .020, 3, 451) * 9
    d = np.hypot(X - fx, Z - fz)
    gully = np.abs(np.sin(a * 11 + 2.2 * fbm(X, Z, .018, 2, 452) + d * .018)) ** .7
    m = np.clip(1 - (d + w1 * .9 + w3) / 138, 0, 1)
    pk = 126 * m ** 1.32 + 5 * fbm(X, Z, .045, 3, 453) * ss(0, .25, m) + (gully - .5) * 9 * ss(.05, .35, m) * ss(1, .72, m)
    pk = lerp(pk, terrace(pk, 15, .17, 3 + 12 * fbm(X, Z, .015, 3, 454)), .55 * ss(14, 40, pk))
    k0 = ss(0, .16, m)
    mt = 22 + pk * k0
    crest = 101 + 5.5 * np.sin(a * 2 + 1.1) + 3.5 * np.sin(a * 5 + .4) + 2.2 * fbm(X, Z, .09, 2, 455) - 15 * np.exp(-(np.angle(np.exp(1j * (a - .99))) / .34) ** 2)
    mt = np.minimum(mt, crest + np.maximum(d - 38, 0) * .1)
    h = np.where(m > 0, np.maximum(h, mt), h)
    dd = d + fbm(X, Z, .07, 2, 456) * 1.6
    h = lerp(h, CRATER, ss(36.5, FLOOR + .8, dd))
    # the crown in the east: a bowl of grass inside a ring of teeth
    x, z = SUNUP
    d, a = np.hypot(X - x, Z - z), np.arctan2(Z - z, X - x)
    teeth = 62 + 5 * np.sin(a * 3 + .5) + 4.5 * np.sin(a * 7 + 1.3) + 3.4 * np.abs(np.sin(a * 13)) + 2.4 * fbm(X, Z, .12, 2, 461)
    gap = np.exp(-(np.angle(np.exp(1j * (a - 3.10))) / .24) ** 2)
    teeth = lerp(teeth, 41.5, gap)
    dw = d + fbm(X, Z, .05, 2, 462) * 3.0
    ring = np.where(d < 38, lerp(teeth, 41 + 1.0 * fbm(X, Z, .05, 2, 463), ss(38, 25, dw)), lerp(-60, teeth, ss(58, 39, dw) ** .8))
    h = np.where(d < 64, np.maximum(h, ring), h)
    h = np.where(d < 25, lerp(h, ring, ss(25, 20, d)), h)
    # lone stacks
    for x, z, rr, hh in ((-60, -66, 8, 13), (96, -112, 11, 18), (-232, -40, 12, 17), (-92, -150, 10, 15), (160, -108, 11, 15), (38, -222, 11, 14), (-240, 110, 10, 14), (-10, 262, 10, 13), (-226, -160, 12, 16), (-96, 226, 8, 11)):
        d = np.hypot(X - x, Z - z) + fbm(X, Z, .11, 2, 471) * 2.6
        h = np.maximum(h, lerp(-50, h + hh * (.88 + .12 * noise(X * .2, Z * .2, 472)), ss(rr, rr * .62, d)))
    base = h.copy()
    # the tunnel whose roof fell in
    d, _, _ = dist_to(TUBE)
    d = d + fbm(X, Z, .06, 3, 481) * 3.6
    kt = ss(11.5, 7.2, d)
    h = lerp(h, 14.5 + 1.2 * fbm(X, Z, .07, 3, 482) + .035 * np.abs(Z + 84), kt)
    # the inner sea
    e = sea_dist()
    shore = SEA + np.clip((e - 1) * 24, 0, 60) ** .92
    beach = ss(-10, -60, X - Z * .25) + ss(40, 0, Z) * ss(140, 90, X)                          # soft sand in the west and north, rock elsewhere
    beach = np.clip(beach, 0, 1)
    h = np.where(e < 2.2, lerp(np.minimum(h, lerp(SEA + 1.5 + (e - 1) * 90, shore, beach)), h, ss(1.0, 1.5 + .5 * beach, e)), h)
    deep = SEA - (.45 + 9.0 * ss(.98, .40, e) ** 1.15 + .8 * fbm(X, Z, .05, 3, 483) * ss(.95, .6, e))
    h = lerp(h, deep, ss(1.035, .965, e))
    d, i, q = dist_to(MOUTH)                                                 # shallow where it runs over the edge
    h = np.where(e < 1, np.maximum(h, lerp(-40, SEA - 1.5, ss(44, 20, rim))), h)
    # rocks in the sea: the diver's rock with the shrine, the lone pillar, steps of stone
    for x, z, rr, top in ((52, 66, 15.5, 16.2), (96, 92, 7.5, 37.0), (84, 84, 5.0, 16.4), (20, 92, 6.5, 15.5), (-4, 60, 5.0, 15.2), (112, 128, 8.0, 17.6), (134, 104, 6.0, 15.9), (66, 118, 6.0, 15.7)):
        d = np.hypot(X - x, Z - z) + fbm(X, Z, .10, 2, 491) * 2.2
        h = np.maximum(h, lerp(SEA - 11, top, ss(rr, rr * (.56 if top < 20 else .74), d)))
    # ways and level places
    h, road = roads(h, base, ROADS)
    h = np.where(e < .97, np.minimum(h, np.maximum(deep, h)), h)
    h = pads(h, PADS)
    # the pool at the foot of the north wall, and the threads of fire that feed it
    d = np.hypot(X - POOL[0], Z - POOL[1]) + fbm(X, Z, .16, 2, 457) * .9
    h = lerp(h, CRATER - 3.4, ss(POOL[2] + .8, POOL[2] - 1.2, d))
    for q in falls():
        d, i = cKDTree(q[:, :2]).query(np.stack([X.ravel(), Z.ravel()], 1), workers=-1)
        h = h - .75 * ss(2.6, .6, d.reshape(X.shape)) * (np.hypot(X - POOL[0], Z - POOL[1]) > POOL[2])
    # the stream of fire: a groove between walls of its own making
    q = spline(LAVA, 60)
    d, i = cKDTree(q[:, :2]).query(np.stack([X.ravel(), Z.ravel()], 1), workers=-1)
    d, i = d.reshape(X.shape), i.reshape(X.shape)
    lvl, hw = q[i, 2], q[i, 3]
    d2 = d + fbm(X, Z, .09, 2, 495) * .7
    land = ss(.98, 1.06, e)
    h = lerp(h, np.clip(h, lvl + .5, lvl + 2.0 + np.maximum(d2 - hw - 5, 0) * .75), ss(hw + 14, hw + 2.5, d2) * land)
    h = lerp(h, np.maximum(h, lvl + 1.1), ss(hw + 4.5, hw + 1.4, d2) * ss(hw + .2, hw + 1.4, d2) * land)
    h = lerp(h, lvl - 1.2, ss(hw + 1.3, hw - .6, d2))
    # the edge: a slight lip, then the void
    h = np.where((rim < 26) & (e > 1.02), lerp(h, np.clip(h, 13, 60), ss(26, 6, rim)), h)
    h += ss(9, 2, rim) * 1.1 * ss(1.0, 1.1, e)
    h = ndi.gaussian_filter(h, .7)
    return dict(h=h, rim=rim, road=road, sea=e, lava=d2 - hw, llvl=lvl, kf=kf, kw=kw, kb=kb, mt=m, tube=kt, beach=beach)


def colour(g):
    h = g['h']
    gz, gx = np.gradient(h, CELL)
    slope = np.hypot(gx, gz)
    n1, n2, n3 = fbm(X, Z, .013, 4, 501), fbm(X, Z, .045, 4, 502), fbm(X, Z, .16, 3, 503)
    v = np.clip(.5 + .62 * n1 + .30 * n2, 0, 1)
    one = np.ones(X.shape + (3,))
    col = mix(C('#6aa23e') * one, C('#b4c750'), v)
    kf, kw, kb, m = g['kf'], g['kw'], g['kb'], g['mt']
    col = mix(col, mix(C('#9cb13c') * one, C('#ddc63c'), v), kf * .9)                       # yellow fields
    col = mix(col, mix(C('#2f6a41') * one, C('#5d9148'), v), kw * .95)                     # dark wood
    col = mix(col, mix(C('#7f9a4c') * one, C('#a9b765'), v), kb * .9)
    for x, z, rr, hh in CONES:                                                             # the old cones wear pale grass
        d = np.hypot(X - x, Z - z)
        col = mix(col, mix(C('#9ab04e') * one, C('#d2c978'), v), ss(rr * 1.05, rr * .6, d + n2 * 8) * .8)
    # fallen flowers under the camellias
    col = mix(col, C('#c8323e'), ss(.30, .62, fbm(X, Z, .07, 3, 511) + .25 * n3) * kw * .62)
    col = col * (1 + .07 * n3 + .05 * n2)[..., None]
    curv = h - ndi.gaussian_filter(h, 7)
    col = col * (1 + np.clip(curv * .06, -.10, .10))[..., None]
    # the mountain burns upwards: green foot, rust, then black ash with red veins
    up = ss(.20, .46, m + n2 * .10)
    top = ss(.44, .70, m + n2 * .08)
    ash = mix(C('#8a4f3c') * one, C('#4a3b40'), np.clip(top + .25 * n3, 0, 1))
    col = mix(col, ash, up)
    rk = np.maximum(ss(.74, 1.05, slope + n3 * .16), ss(.55, .9, up + n3 * .35) * .55)
    strata = .5 + .5 * np.sin(h * 1.7 + n2 * 3.0)
    rock = mix(C('#6f727c') * one, C('#9a9aa0'), np.clip(strata * .55 + .45 * v, 0, 1))
    d = np.hypot(X - SUNUP[0], Z - SUNUP[1])
    rock = mix(rock, mix(C('#a58f6d') * one, C('#cdb98d'), strata), ss(66, 52, d))         # the crown is old ash, layer on layer
    rock = mix(rock, mix(C('#7a4338') * one, C('#4c3c42'), np.clip(strata * .5 + top * .6, 0, 1)), ss(.12, .34, m))
    rock = np.clip(rock * 1.30, 0, 1)                                                     # the basalt picture is darker than the other stones
    hot = ss(7.5, 1.0, g['lava']) * ss(1.0, 1.08, g['sea'])
    rock = mix(rock, C('#3a3036'), hot * .8)
    rk = np.maximum(rk, hot)
    dc = np.hypot(X - FIRE[0], Z - FIRE[1])
    # inside the mouth: old fires lie on each other, layer on layer, and black tears run over them
    wall = ss(41, 37, dc) * ss(FLOOR - 1.5, FLOOR + 1.5, dc)
    t = np.mod(h * .155 + n2 * .42 + n1 * .5, 1) * 6
    bands = [C(q) for q in ('#8a4636', '#b8693f', '#d69a5c', '#8f5a4c', '#5d4650', '#a4533a')]
    lay = np.zeros(X.shape + (3,))
    for i, q in enumerate(bands):
        lay += q * np.clip(1.15 - np.abs(np.mod(t - i + 3, 6) - 3), 0, 1)[..., None] / 1.15
    lay = np.clip(lay * 1.18 * (1 + .16 * n3)[..., None], 0, 1)
    ang = np.arctan2(Z - FIRE[1], X - FIRE[0])
    tear = ss(.18, .62, fbm(ang * 30., dc * .0 + h * .02, 1., 3, 531) + .25 * n3)
    rock = mix(rock, mix(lay, C('#4b3b42'), tear * .8), wall)
    near_ = np.full(X.shape, 99.)                                                          # glowing cracks scorch the stone beside them
    for q in veins() + falls():
        d, i = cKDTree(q[:, :2]).query(np.stack([X.ravel(), Z.ravel()], 1), distance_upper_bound=6., workers=-1)
        near_ = np.minimum(near_, np.where(np.isfinite(d), d - q[np.minimum(i, len(q) - 1), 2], 99).reshape(X.shape))
    crater = ss(FLOOR + 5, FLOOR, dc)
    rock = mix(rock, mix(C('#4a4148') * one, C('#6b5a5c'), v), crater)
    rk = np.maximum(rk, crater)
    rock = mix(rock, C('#8f3b22'), np.maximum(ss(1.5, .1, near_), ss(POOL[2] + 2.4, POOL[2] + .2, np.hypot(X - POOL[0], Z - POOL[1]))) * .75 * (dc < 42))
    # shores, sea bed, ways
    e = g['sea']
    sand = ss(1.34, 1.06, e + n2 * .05) * g['beach'] * ss(6.5, 3.0, h - SEA) * (1 - rk)
    bed = ss(1.03, .99, e)
    sand = np.maximum(sand, bed * ss(.9, .2, slope))
    rd = np.maximum(g['road'] * (1 - rk), 0)
    d = np.hypot((X + 100) * .95, Z - 44) + n2 * 3
    rd = np.maximum(rd, ss(21, 17, d))
    for i, (cx, cz, k) in enumerate(CAMPS):                                            # trodden by goblins; nothing grows where they wrestle
        rx, rz, has = ring_at(i + LAIR[0], k, cx, cz, i * LAIR[1])
        rd = np.maximum(rd, has * ss(3.4, 2.5, np.hypot(X - rx, Z - rz)))
        rd = np.maximum(rd, ss(8.6, 4.6, np.hypot(X - cx, Z - cz) + n2 * 4.5 + n3 * 1.5) * .9)
    earth = mix(C('#8d7a66') * one, C('#a8937a'), np.clip(.5 + n3 + .3 * n2, 0, 1))
    earth = mix(earth, C('#5d4a48'), ss(.1, .3, m))
    white = mix(C('#f4e8c9') * one, C('#e6d3a8'), v)
    soil = mix(earth, white, np.maximum(ss(.0, .25, sand), ss(1.55, 1.25, e) * .7))
    soil = mix(soil, C('#7fc4b0'), ss(0, -5.0, h - SEA) * bed * .7)
    # growth
    hotk = 1 - ss(.30, .48, m + n2 * .08)
    gr = (1 - ss(.10, .55, rd)) * (1 - ss(.45, .85, slope)) * (1 - ss(.2, .5, sand)) * hotk * ss(3.5, 6.5, g['rim']) * (1 - bed) * (1 - ss(.3, .7, hot))
    gr = gr * ss(-.60, -.2, n1 + .6 * n2 + .35) * np.where(kw > .5, .55, 1) * (1 - .8 * g['tube'])
    pale = np.zeros_like(h)
    for x, z, rr, hh in CONES:
        pale = np.maximum(pale, ss(rr * .95, rr * .7, np.hypot(X - x, Z - z) + n2 * 6))
    fl = np.maximum(ss(.16, .46, fbm(X, Z, .035, 3, 521)) * .8, ss(-.25, .1, fbm(X, Z, .03, 3, 522)) * kf) * gr * (1 - pale)
    return dict(col=col, soil=soil, rock=rock, bare=np.maximum(rd, sand), rk=rk, info=np.stack([gr, pale, fl, rk], -1), rd=rd, slope=slope)


def main(out):
    g = build()
    save(out, g, colour(g), ('sea', 'lava', 'llvl', 'kf', 'kw', 'kb', 'mt', 'tube', 'beach'), np.where(g['sea'] < 1.06, SEA, -99))
