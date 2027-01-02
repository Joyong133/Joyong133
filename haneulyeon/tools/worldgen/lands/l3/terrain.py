"""Ground of the third land: crests of white stone, a river of ice with a blue crack, a frozen lake, warm pools, hills of snow."""
from ground import *
from plan import *
from lair import ring_at
from erosion import erode


def rim_radius(th):
    return 273 + 11 * np.sin(2 * th + .4) + 9 * np.sin(5 * th + 2.1) + 6.5 * np.sin(9 * th + .9) + 3.5 * np.sin(20 * th + 1.7)


def lake_dist():
    w1, w2 = fbm(X, Z, .013, 3, 601) * 11, fbm(X, Z, .013, 3, 602) * 11
    (cx, cz), (rx, rz) = MERE
    return np.hypot((X - cx + w1) / rx, (Z - cz + w2) / rz)


def near(path):
    """distance to a line, and the values of its nearest point"""
    q = spline(path, 60)
    d, i = cKDTree(q[:, :2]).query(np.stack([X.ravel(), Z.ravel()], 1), workers=-1)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))]
    i = i.reshape(X.shape)
    return d.reshape(X.shape), q[i], L[i]


def build():
    r, th = np.hypot(X, Z), np.arctan2(Z, X)
    rim = rim_radius(th) - r
    w1, w2 = fbm(X, Z, .009, 3, 611) * 14, fbm(X, Z, .009, 3, 612) * 14
    # soft hills of snow, higher to the north, east and west
    low = 25.5 + 3.4 * fbm(X, Z, .009, 4, 613) + .9 * fbm(X, Z, .03, 3, 614)
    low += ss(30, -180, Z) * 20 + ss(90, 230, X) * 9 + ss(-150, -245, X) * 8
    drift = ridge(X + w1, Z * 2.2 + w2, .022, 2, 615)                              # long waves the wind has drawn
    h = low + .9 * (drift - .5) * ss(-10, 60, Z)
    kb = ss(92, 126, X + w1) * ss(-52, -24, Z + w2) * ss(150, 116, Z - w2)         # birch country
    h = lerp(h, 34 + 3.6 * fbm(X, Z, .016, 3, 621) + 7 * ss(140, 240, X), kb * .85)
    for x, z, rr, hh in CONES:
        d = np.hypot(X - x + w1 * .5, Z - z + w2 * .5)
        h = h + hh * ss(rr, rr * .10, d)
    # the massif: crests with teeth, ribs that run down from them
    base = 30 + ss(-30, -170, Z) * 16
    ms, up = np.zeros_like(h) - 99, np.zeros_like(h)
    n3, n4 = fbm(X, Z, .020, 3, 631) * 8, fbm(X, Z, .05, 3, 632) * 3.4
    for k, R_ in enumerate(RIDGES):
        d, q, L = near(R_)
        H = q[..., 2]
        tooth = (1 - np.abs(noise(L * .055, L * 0 + k * 3.7, 655))) ** 7 * 11 + 4.5 * noise(L * .021, L * 0 + k * 5.1, 656)
        H = H + tooth * ss(66, 96, H) * ss(44, 60, np.hypot(X - TOP[0] + 3, Z - TOP[1] + 2))
        dd = np.maximum(d + (n3 * 1.25 + n4) * ss(0, 16, d), 0)
        W_ = (H - base) * 1.10 + 10
        t = np.clip(1 - dd / np.maximum(W_, 8), 0, 1)
        rib = .6 + (np.abs(np.sin(L * .135 + 2.3 * fbm(X, Z, .013, 2, 640 + k) + k)) ** .7 - .6) * ss(0, 16, np.minimum(L, L.max() - L))
        m = base + np.maximum(H - base, 0) * t ** 1.40 + (rib - .6) * 13 * np.clip(t * (1 - t) * 4, 0, 1) * ss(3, 16, d) + 3.0 * fbm(X, Z, .10, 3, 645 + k) * ss(.3, .8, t)
        ms = np.where(ms > m, ms, m)
        up = np.maximum(up, t * ss(6, 30, H - base))
    band = terrace(ms, 17, .20, 2 + 30 * fbm(X, Z, .017, 3, 651))                  # a few broken ledges
    ms = lerp(ms, band, .55 * ss(10, 34, ms - base) * ss(-.15, .35, fbm(X, Z, .022, 3, 652)))
    k = ss(.0, .10, up)
    h = np.where(ms > h, lerp(h, ms, k), h)
    # the horn itself: a pyramid of four uneven faces, leaning to the east
    px, pz = X - HORN[0], Z - HORN[1]
    f_ = np.full_like(h, -99.)
    for a, sl, o in ((12, 2.05, 0), (78, 2.75, 1.2), (164, 1.75, 0), (215, 2.5, 2.0), (286, 2.15, 0)):
        b = np.radians(a)
        f_ = np.maximum(f_, (px * np.cos(b) + pz * np.sin(b)) * sl - o)
    h = np.maximum(h, 188 - f_ - 2.2 * np.abs(fbm(X, Z, .09, 3, 633)) * ss(0, 14, f_) * 3 + n4 * .4 * ss(0, 20, f_))
    # the hanging valley in the north east, with its step above the pond
    flute = 6.5 * fbm(X, Z, .045, 3, 634) + 3.2 * np.abs(noise(X * .11, Z * .11, 635)) - 1.5           # cliffs are no walls: bays and buttresses
    kn = ss(62, 78, X + w1 * .5) * ss(152, 136, X + w1 * .5) * ss(-58, -64, Z + flute)
    shelf = 58 + ss(-64, -130, Z) * 12 + 1.8 * fbm(X, Z, .03, 3, 661)
    d = np.hypot((X - FALL[0]) / 1.0, 0)
    shelf = lerp(shelf, FALL[2] - 1.2 + .03 * np.abs(Z + 62), ss(13, 6, d + n4 * .5) * ss(-96, -70, Z))           # the bed of the frozen stream
    h = lerp(h, np.maximum(shelf, np.where(ms > shelf + 6, h, -99)), kn)
    under = ss(-64.5, -58, Z + flute) * ss(60, 76, X + w1 * .5) * ss(158, 140, X + w1 * .5) * ss(-20, -42, Z)
    h = lerp(h, np.minimum(h, 30 + 1.4 * fbm(X, Z, .04, 2, 662) + ss(118, 150, X) * 8), under)
    # the cliff of the hermitage: flat above, sheer below
    kq = ss(150, 168, X + n3 * .5) * ss(-84.5, -90.5, Z + flute * .9) * ss(-142, -126, Z)
    h = lerp(h, np.maximum(83 + 1.2 * fbm(X, Z, .04, 2, 671) + ss(-112, -132, Z) * 6, 80), kq)
    under = ss(150, 168, X + n3 * .5) * ss(-91, -84.5, Z + flute * .9) * ss(-44, -66, Z)
    h = lerp(h, np.minimum(h, 49 + 1.6 * fbm(X, Z, .04, 2, 672)), under)
    # lone towers of granite
    for x, z, rr, hh in STACKS:
        d = np.hypot(X - x, Z - z) + fbm(X, Z, .11, 2, 681) * 2.4
        h = np.maximum(h, lerp(-50, h + hh * (.86 + .14 * noise(X * .2, Z * .2, 682)), ss(rr, rr * .60, d)))
    # the basin of the fortress lies in the rain as well
    d = np.hypot(X + 132, (Z + 118) * 1.05) + n3
    h = lerp(h, 64 + 1.5 * fbm(X, Z, .03, 3, 683), ss(66, 27, d + flute * 1.2) ** 1.15)
    # water carves it: first the great gullies, then the small ones
    k = ss(1.3, 2.4, np.hypot(*np.gradient(ndi.gaussian_filter(h, 1.5), CELL)))
    h = lerp(h, terrace(h, 7.5, .24, 20 * fbm(X, Z, .02, 2, 684)), .55 * k)                  # ledges in the sheer places
    steep = np.hypot(*np.gradient(h, CELL))
    firm = np.maximum(np.maximum(kq, under * .9), kn * .7)
    m = np.clip(ss(.02, .16, up) * (1 - firm) + ss(.5, .9, steep) * .8, 0, 1) * ss(2, 12, rim) * (1 - .8 * ss(30, 22, d))
    half = lambda a: a.reshape(N // 2, 2, N // 2, 2).mean((1, 3))
    h0, pre = half(h), h
    h1 = erode(h0, half(m), CELL * 2, 420000, 80, 3, 3, strength=.14, capacity=.55)
    h = h + ndi.zoom(h1 - h0, 2, order=1, grid_mode=True, mode='nearest')
    h = erode(h, m, CELL, 380000, 40, 5, 2, strength=.10, capacity=.30)
    h = lerp(h, pre, np.maximum(firm, .8 * ss(30, 22, d)))
    untouched = h.copy()
    # the river of ice, and the sheet beside it
    d, q, L = near(GLACIER)
    lvl, hw = q[..., 2], q[..., 3]
    d2 = d + fbm(X, Z, .05, 2, 691) * 2.6
    zs, ls = np.array(SHELF, float).T
    sh_ = np.interp(Z + w1 * .15, zs, ls) + 1.3 * fbm(X, Z, .05, 3, 692)
    ks = ss(-68, -58, X + n4 * 1.2) * ss(4, -8, X + n4) * ss(-122, -110, Z + n4) * ss(-31, -39, Z + n4)
    h = lerp(h, np.maximum(sh_, np.where(h > sh_ + 9, h, -99)), ks)
    h = lerp(h, lvl + 1.5 * (1 - np.clip(d / hw, 0, 1.3) ** 2) + .45 * fbm(X, Z, .08, 2, 693), ss(hw + 7, hw - 1, d2))
    h = h + 3.0 * np.exp(-((d2 - hw - 4.5) / 2.5) ** 2) * ss(26, 32, lvl) * (.7 + .6 * fbm(X, Z, .12, 2, 694))          # stones it has pushed aside
    gl = np.maximum(ss(hw + 2, hw - 2, d2), ks)
    lane = ss(24.5, 31, lvl)                                        # the run of the sleds: a trough worn smooth, its banks hold whoever rides, towards the lake it opens out
    h = lerp(h, lvl + 1.5 - 2.0 * (1 - np.clip(d / 6.2, 0, 1.06) ** 2), ss(9.4, 6.6, d) * lane)
    run, lane = ss(6.6, 5.4, d + n3 * .7) * lane, ss(12, 10, d) * lane
    # the court below the horn
    dc = np.hypot(X - TOP[0], Z - TOP[1])
    dd = dc + fbm(X, Z, .07, 2, 701) * 1.8
    h = lerp(h, COURT, ss(FLOOR + 7, FLOOR + .6, dd))
    # the blue crack
    d, q, L = near(RIFT)
    d2 = d + fbm(X, Z, .10, 2, 711) * .9
    kr = ss(q[..., 3] + 2.0, q[..., 3] - .2, d2)
    h = np.where(h > q[..., 2], lerp(h, q[..., 2] + .35 * fbm(X, Z, .1, 2, 712), kr), h)
    d = np.hypot(X - DEN[0], Z - DEN[1]) + fbm(X, Z, .09, 2, 713) * 1.2
    kd = ss(DEN[2] + 2.0, DEN[2] - .4, d)
    h = lerp(h, DEN[3] + .2 * fbm(X, Z, .1, 2, 714), kd)
    kr = np.maximum(kr, kd)
    # the warm valley: steps of water, green ground
    u = nz_(np.array([POOLS[-1][0] - POOLS[0][0], POOLS[-1][1] - POOLS[0][1]], float))
    t = (X - POOLS[0][0]) * u[0] + (Z - POOLS[0][1]) * u[1]
    c = -(X - POOLS[0][0]) * u[1] + (Z - POOLS[0][1]) * u[0]
    kh = ss(34, 17, np.abs(c) + w1 * .5) * ss(-30, -10, t + w2 * .4) * ss(86, 62, t + w2 * .4)
    h = lerp(h, 46.6 - np.clip(t, -6, 60) * .148 + .018 * c * c * .5 + .5 * fbm(X, Z, .05, 2, 721), kh)
    lv = np.full(X.shape, -99.)
    for x, z, rr, y in POOLS:
        a = np.arctan2(Z - z, X - x)
        d = np.hypot(X - x, Z - z) / (1 + .09 * np.sin(a * 3 + x) + .06 * np.sin(a * 5 + z))
        h = lerp(h, y + .16, ss(rr + 4.5, rr + 1.2, d))
        h = lerp(h, y - 1.05, ss(rr + .7, rr - 1.1, d))
        lv = np.where(d < rr + 1.3, y, lv)
    # the brook
    d, q, L = near(BROOK)
    d2 = d + fbm(X, Z, .13, 2, 731) * .6
    bl, bw = q[..., 2], q[..., 3]
    h = lerp(h, np.minimum(h, bl + .55 + np.maximum(d2 - bw - 2, 0) * .5), ss(bw + 13, bw + 3, d2))
    h = lerp(h, bl - .75, ss(bw + 1.0, bw - .9, d2))
    br = d2 - bw
    # the mirror lake: its ice is ground to stand on
    e = lake_dist()
    bank = LAKE + .25 + np.clip((e - 1) * 46, 0, 60) ** .95
    h = np.where(e < 1.7, lerp(np.minimum(h, bank), h, ss(1.02, 1.55, e)), h)
    ice = ss(1.012, .992, e)
    h = np.where(ice > .5, LAKE, np.maximum(h, np.where(e < 1.7, LAKE + .02, -99)))
    d = np.hypot(X - ISLE[0], Z - ISLE[1]) + fbm(X, Z, .10, 2, 741) * 2.2
    isle = ss(13.5, 7.5, d)
    h = np.maximum(h, lerp(-9, 23.2, isle))
    for x, z, rr, top in ((-8, 46, 4.5, 23.5), (88, 52, 5.5, 25.5), (74, 8, 4.5, 23.8), (16, 64, 4.0, 22.9)):
        d = np.hypot(X - x, Z - z) + fbm(X, Z, .13, 2, 742) * 1.6
        h = np.maximum(h, lerp(-9, top, ss(rr, rr * .5, d)))
    d = np.hypot(X - POND[0], Z - POND[1]) + fbm(X, Z, .08, 2, 743) * 2.0
    h = lerp(h, np.minimum(h, POND[3] + .3 + np.maximum(d - POND[2], 0) * .4), ss(POND[2] + 9, POND[2] + 1, d))
    pond = ss(POND[2] + .5, POND[2] - .5, d)
    h = np.where(pond > .5, POND[3], h)
    # ways and level places
    keep = h.copy()
    h, road = roads(h, untouched, {k: v for k, v in ROADS.items() if k not in ('shore', 'rift') and k not in CLIMB}, BRIDGE)
    h2, rd2 = roads(h, keep, {k: ROADS[k] for k in ('shore', 'rift')})
    h, road = h2, np.maximum(road, rd2)
    h = pads(h, PADS)
    h, rd3 = roads(h, h, {k: ROADS[k] for k in CLIMB}, lift=CLIMB)
    road = np.maximum(road, rd3)
    flat = (e < 1.0) & (h < LAKE + 1.0) & (isle < .2)
    h = np.where(flat & (ice > .5), LAKE, h)
    icy = np.maximum(ice * (h < LAKE + .05), pond * (h < POND[3] + .05))
    # the edge: a slight lip, then the void
    h = np.where(rim < 26, lerp(h, np.clip(h, 14, 72), ss(26, 6, rim)), h)
    h += ss(9, 2, rim) * 1.1
    s = ndi.gaussian_filter(h, .7)
    h = np.where(icy > .5, h, s)
    return dict(h=h, rim=rim, road=road, lake=e, ice=icy, up=up, gl=gl, rift=kr, kh=kh, kb=kb, brook=br, bl=bl, pool=lv, court=ss(FLOOR + 6, FLOOR, dd), run=run * ss(FLOOR + 3, FLOOR + 7, dc), lane=lane)


def nz_(v):
    return v / np.linalg.norm(v)


def colour(g):
    h = g['h']
    gz, gx = np.gradient(h, CELL)
    slope = np.hypot(gx, gz)
    n1, n2, n3 = fbm(X, Z, .013, 4, 801), fbm(X, Z, .045, 4, 802), fbm(X, Z, .16, 3, 803)
    v = np.clip(.5 + .62 * n1 + .30 * n2, 0, 1)
    one = np.ones(X.shape + (3,))
    # snow: cream where the ground swells, blue in the hollows
    curv = h - ndi.gaussian_filter(h, 7)
    wide = h - ndi.gaussian_filter(h, 22)
    k = np.clip(.52 + curv * .22 + wide * .035 + .16 * n2, 0, 1)
    col = mix(C('#b2c4ea') * one, C('#e4eafa'), k)
    col = mix(col, C('#cfd8ee'), ss(.1, .6, n1) * .35)
    kh, kb, gl = g['kh'], g['kb'], g['gl']
    col = mix(col, mix(C('#a2d6ea') * one, C('#dcf1fa'), np.clip(.5 + n2 * 1.1 + curv * .25, 0, 1)), gl * .85)             # old ice shines through
    col = mix(col, mix(C('#86cbe2') * one, C('#bfe8f5'), np.clip(.5 + n2 * 1.2, 0, 1)), g['run'])                            # clear ice in the run of the sleds
    warm = np.maximum(ss(.25, .8, kh + n2 * .22), ss(5.5, 2.0, g['brook'] + n2 * 2.2) * ss(20.9, 22.4, h))                 # where warm water runs, the ground is green
    moss = mix(C('#5f9a46') * one, C('#a8c65a'), v)
    col = mix(col, moss, warm)
    col = col * (1 + .030 * n3 + .02 * n2)[..., None]
    # stone: pale granite with cold shadows, rust where water has run down
    fine = h - ndi.gaussian_filter(h, 3)
    high = ss(84, 150, h)
    rk = ss(1.00 + .30 * high, 1.26 + .34 * high, slope + n3 * .18 + n2 * .10 + np.clip(fine * .75, -.50, .45) + np.clip(curv * .06, -.20, .16))
    joint = .5 + .5 * np.sin((X * .8 + Z * .5) * 1.1 + n2 * 5.0)
    rock = mix(C('#5d6c98') * one, C('#9dabd0'), np.clip(joint * .30 + .45 * v + .18 * n3 + fine * .25, 0, 1))
    rock = mix(rock, C('#98909f'), ss(.22, .55, fbm(X * .9, Z * .9, .05, 3, 811) + .2 * n3) * .35)
    rock = np.clip(rock * 1.06, 0, 1)
    frozen = ss(.10, .40, ndi.gaussian_filter(gl, 2)) * ss(.45, .7, slope)
    frozen = frozen * (1 - g['run'])
    rk = np.maximum(rk, frozen) * (1 - g['run'])
    near_ = ss(.0, .16, ndi.gaussian_filter(g['rift'], 9)) * ss(21.5, 24, h)                # soft edges: the picture is coarse, the wall is steep
    near_ = ndi.gaussian_filter(np.maximum(near_, ss(.04, .40, ndi.gaussian_filter(gl, 3))), 2)
    near_ = np.maximum(near_, .16 * ss(78, 46, np.hypot(X - TOP[0], Z - TOP[1] + 6)))                                            # round the court the stone wears more ice
    rock = mix(rock, mix(C('#58aacb') * one, C('#b0e2f3'), np.clip(joint * .4 + .35 + n3 * .5, 0, 1)), np.maximum(frozen, near_))
    rk = np.where(g['rift'] > .5, rk * .5, rk)
    # ways: trodden snow with earth in the tracks; the floor of the court is swept stone and ice
    rd = np.maximum(g['road'] * (1 - rk * .7), 0)
    d = np.hypot((X + 116) * .95, Z - 92) + n2 * 3
    rd = np.maximum(rd, ss(15, 10.5, d))
    d = np.hypot(X + 132, Z + 118) + n2 * 4
    rd = np.maximum(rd, ss(25, 18, d) * .9)
    for i, (cx, cz, k) in enumerate(CAMPS):                                            # trodden by goblins; nothing grows where they wrestle
        rx, rz, has = ring_at(i + LAIR[0], k, cx, cz, i * LAIR[1])
        rd = np.maximum(rd, has * ss(3.4, 2.5, np.hypot(X - rx, Z - rz)))
        rd = np.maximum(rd, ss(8.6, 4.6, np.hypot(X - cx, Z - cz) + n2 * 4.5 + n3 * 1.5) * .9)
    soil = mix(C('#a8a0a2') * one, C('#dde3ef'), np.clip(.62 + n3 * .9 + .5 * n2, 0, 1))
    soil = mix(soil, mix(C('#8f7f63') * one, C('#b3a27c'), v), warm)
    soil = mix(soil, C('#a8c6e4'), g['court'] * .8)
    lime = np.zeros_like(h)
    for x, z, rr, y in POOLS:                                                       # crusts of lime around the pools
        d = np.hypot(X - x, Z - z) + n3 * 1.5
        lime = np.maximum(lime, ss(rr + 3.6, rr + 1.6, d))
    soil = mix(soil, mix(C('#f2e4c8') * one, C('#fff6e2'), v), lime)
    bare = np.maximum(np.maximum(rd, lime), g['court'] * ss(-.1, .5, n2 + .3 * n3 + .15) * .9)
    bare = np.maximum(bare, ss(1.2, .2, g['brook']) * (h > LAKE + .3) * .9)
    bare = bare * (1 - ss(.5, 1., g['ice']))
    # growth: grass in the warm valley, straw that looks out of the snow elsewhere
    dry = ss(.10, .44, fbm(X, Z, .028, 3, 821) + .22 * n3) * ss(64, 46, h) * (1 - ss(.3, .7, gl)) * (1 - ss(.4, .8, g['up'])) * .62
    dry = np.maximum(dry, ss(1.28, 1.10, g['lake'] + n2 * .07) * ss(1.0, 1.03, g['lake']) * .75)
    dry = dry * np.where(kb > .5, .55, 1)
    gr = np.maximum(warm, dry) * (1 - ss(.10, .55, rd)) * (1 - ss(.45, .85, slope)) * (1 - ss(.2, .6, lime)) * ss(3.5, 6.5, g['rim']) * (1 - ss(.2, .8, g['ice'])) * (1 - g['rift'])
    pale = np.where(warm > .4, 0., 1.)
    fl = np.maximum(ss(.05, .35, fbm(X, Z, .05, 3, 831)) * warm, 0) * (gr > .1)
    return dict(col=col, soil=soil, rock=rock, bare=bare, rk=rk, info=np.stack([gr, pale, fl, rk], -1), rd=rd, slope=slope, warm=warm)


def main(out):
    g = build()
    wl = np.where(g['lake'] < 1.0, LAKE, -99.)
    save(out, g, colour(g), ('lake', 'ice', 'up', 'gl', 'rift', 'kh', 'kb', 'brook', 'bl', 'pool', 'court', 'run', 'lane'), np.where((g['ice'] > .5), g['h'] + .5, np.where((g['pool'] > -50), g['pool'], np.where(g['brook'] < .6, g['bl'] - .12, -99))))
