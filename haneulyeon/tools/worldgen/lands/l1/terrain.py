"""Ground of the first land: height field, colour and masks.  python terrain.py <work dir>  (through bake.py or ground tools)"""
import sys
from ground import *
from plan import *
from lair import ring_at


def rim_radius(th):
    return 276 + 17 * np.sin(3 * th + .7) + 11 * np.sin(5 * th + 2.1) + 6 * np.sin(11 * th + .4) + 3.5 * np.sin(23 * th + 1.1)


def build():
    r, th = np.hypot(X, Z), np.arctan2(Z, X)
    rim = rim_radius(th) - r                 # >0 inside
    w1, w2 = fbm(X, Z, .008, 3, 11) * 14, fbm(X, Z, .008, 3, 12) * 14
    h = 22 + 5.5 * fbm(X, Z, .0085, 5, 1) + 2.0 * fbm(X, Z, .03, 4, 2)
    h += ss(60, -240, Z) * 5 - ss(40, 230, X * .6 + Z * .8) * 4
    # west: long dunes
    kw = ss(-95, -160, X + w1) * ss(150, 90, Z)
    dun = 28 + 7.5 * np.sin((X * .8 + Z * .35 + w2 * 2.2) * .058) + 5 * fbm(X, Z, .016, 3, 21) + 11 * np.exp(-(((X + 226) / 46) ** 2 + ((Z - 14) / 46) ** 2))
    h = lerp(h, dun, kw * .92)
    # east: bamboo terraces
    ke = ss(112, 168, X + w1) * ss(-104, -56, Z) * ss(140, 60, Z)
    t = 21 + 26 * ss(110, 262, X + w2 * .8) + 3 * fbm(X, Z, .02, 3, 31)
    h = lerp(h, lerp(t, terrace(t, 5.2, .16), .85), ke)
    # south: kiln hills
    ks = ss(150, 176, Z) * ss(110, 60, np.abs(X + 20))
    t = 24 + 15 * np.exp(-(((X + 14) / 46) ** 2 + ((Z - 246) / 24) ** 2)) + 10 * np.exp(-(((X + 96) / 34) ** 2 + ((Z - 246) / 26) ** 2)) + 7.5 * fbm(X, Z, .022, 4, 41) + 4 * ridge(X, Z, .02, 3, 42)
    h = lerp(h, t, ks)
    # north west: Mago peak, stepped cliffs
    w3, w4 = fbm(X, Z, .021, 3, 54) * 17, fbm(X, Z, .021, 3, 55) * 17
    near = ss(8, 40, np.hypot(X - PEAK[0], Z - PEAK[1]))
    dx, dz = X - PEAK[0] + (w1 * 1.5 + w3) * near, Z - PEAK[1] + (w2 * 1.5 + w4) * near
    d = np.hypot(dx, dz * 1.08)
    m = np.clip(1 - d / 122, 0, 1)
    pk = 118 * m ** 1.35 * (.66 + .46 * ridge(X, Z, .017, 4, 51)) + 6 * fbm(X, Z, .05, 3, 52)
    pk = lerp(pk, terrace(pk, 14.5, .15, 2 + 17 * fbm(X, Z, .013, 3, 53)), (.62 + .30 * ss(-.3, .3, fbm(X, Z, .02, 2, 56))) * ss(6, 26, pk))
    h = np.where(m > 0, np.maximum(h, 21 + pk * ss(0, .18, m)), h)
    # north east: ruin mesa
    d = np.hypot((X - 162) * .95, Z + 158) + w1 * .8 + w3 * .55
    h = np.maximum(h, lerp(h, 40 + 1.2 * fbm(X, Z, .03, 3, 61), ss(47, 37, d)))
    # lone rock stacks
    for x, z, rr, hh in ((-52, -84, 9, 15), (118, -96, 10, 17), (-168, 104, 12, 16), (92, 178, 12, 20), (-60, 116, 9, 13), (232, 74, 13, 18), (-238, -62, 12, 15), (54, 118, 7, 11), (-196, -110, 11, 21), (222, -84, 12, 17), (-46, 262, 10, 13)):
        d = np.hypot(X - x, Z - z) + fbm(X, Z, .11, 2, 71) * 2.6
        h = np.maximum(h, lerp(-50, h + hh * (.88 + .12 * noise(X * .2, Z * .2, 72)), ss(rr, rr * .62, d)))
    base = h.copy()
    # gorge
    d, _, _ = dist_to(GORGE)
    d = d + fbm(X, Z, .045, 3, 81) * 5
    wd = 13.5 * ss(56, 26, X) + .01
    k = ss(wd + 4.6, wd, d) * (wd > 1)
    h = lerp(h, 3.5 + 1.6 * fbm(X, Z, .05, 3, 82) + ss(-10, 56, X) * 7, k)
    # lake basin
    lx, lz = LAKE['c']
    e = np.hypot((X - lx + w1 * .45) / LAKE['r'][0], (Z - lz + w2 * .45) / LAKE['r'][1])
    lv = LAKE['level']
    h = np.where(e < 1.6, lerp(np.maximum(h, lv + 1.3 + (e - 1) * 6), h, ss(1.15, 1.6, e)), h)
    h = lerp(h, lv - 1.2 - 7.5 * ss(1.0, .35, e), ss(1.05, .92, e))
    # islet with the northern sotdae
    d = np.hypot(X - 26, Z + 198) + fbm(X, Z, .08, 2, 91) * 1.6
    h = np.maximum(h, lerp(lv - 9, lv + 1.6, ss(13.5, 7.5, d)))
    # roads: follow a smoothed profile
    road = np.zeros_like(h)
    for name, p in ROADS.items():
        d, i, q = dist_to(p)
        ix = np.clip(((q + SIZE / 2) / CELL).astype(int), 0, N - 1)
        prof = ndi.gaussian_filter1d(ndi.gaussian_filter(base, 5)[ix[:, 1], ix[:, 0]], 26, mode='nearest')
        if name == 'south':       # the bridge spans the gorge
            prof = np.where((q[:, 1] > 118) & (q[:, 1] < 164), np.interp(q[:, 1], [118, 164], [prof[np.abs(q[:, 1] - 118).argmin()], prof[np.abs(q[:, 1] - 164).argmin()]]), prof)
            ok = (Z < 124) | (Z > 156)
        else:
            ok = True
        e_ = d + fbm(X, Z, .09, 2, 95) * .7
        h = np.where(ok, lerp(h, prof[i], ss(8.5, 2.4, e_) * (1 if name != 'peak' else ss(0, 1, 1))), h)
        road = np.maximum(road, ss(2.5, 1.35, e_ + fbm(X, Z, .3, 2, 96) * .45) * ok)
    # pads
    for x, z, rr, y, soft in PADS:
        d = np.hypot(X - x, Z - z) + fbm(X, Z, .05, 2, 97) * (1.5 + soft * .28)
        if y is None:
            y = float(h[(np.hypot(X - x, Z - z) < rr)].mean())
        h = lerp(h, y, ss(rr + soft * 1.35, rr, d))
    # stream
    q = spline(STREAM, 60)
    d, i = cKDTree(q[:, :2]).query(np.stack([X.ravel(), Z.ravel()], 1), workers=-1)
    d, i = d.reshape(X.shape), i.reshape(X.shape)
    lvl, hw = q[i, 2], q[i, 3]
    d2 = d + fbm(X, Z, .08, 2, 98) * .8
    inl = ss(1.0, 1.25, np.hypot((X - lx) / LAKE['r'][0], (Z - lz) / LAKE['r'][1]))
    h = lerp(h, np.minimum(np.maximum(h, lvl + .75), lvl + 2.6 + np.maximum(d2 - hw - 6, 0) * .5), ss(hw + 17, hw + 3, d2) * inl)
    h = lerp(h, lvl - 1.25, ss(hw + 1.5, hw - .8, d2))
    # rim: a slight lip, then the void
    h = np.where(rim < 26, lerp(h, np.clip(h, 13, 60), ss(26, 6, rim)), h)
    h += ss(9, 2, rim) * 1.1 * (1 - ss(hw + 6, hw + 2, d2))
    h = ndi.gaussian_filter(h, .7)
    return dict(h=h, rim=rim, road=road, stream=d2 - hw, slvl=lvl, lake=e, kw=kw, ke=ke, ks=ks, inl=inl)


def colour(g):
    h = g['h']
    gz, gx = np.gradient(h, CELL)
    slope = np.hypot(gx, gz)
    n1, n2, n3 = fbm(X, Z, .013, 4, 201), fbm(X, Z, .045, 4, 202), fbm(X, Z, .16, 3, 203)
    v = np.clip(.5 + .62 * n1 + .30 * n2, 0, 1)
    col = mix(C('#5f9a44') * np.ones(X.shape + (3,)), C('#a5bd4c'), v)
    # regions
    kn = ss(-96, -150, Z + n1 * 20)
    ke, kw, ks = g['ke'], g['kw'], ss(116, 150, Z + n1 * 18)
    col = mix(col, mix(C('#4f8f6a') * np.ones_like(col), C('#93b98a'), v), kn * .85)
    col = mix(col, mix(C('#3f7f52') * np.ones_like(col), C('#7fa85a'), v), np.clip(ss(96, 150, X + n1 * 20) * ss(-100, -60, Z) * ss(120, 70, Z), 0, 1))
    col = mix(col, mix(C('#b5a45e') * np.ones_like(col), C('#dcd49c'), v), np.clip(ss(-90, -150, X + n1 * 24) * ss(150, 90, Z) * ss(-120, -80, Z), 0, 1) * .9)
    col = mix(col, mix(C('#b98a3a') * np.ones_like(col), C('#dba94e'), v), ks * .92)
    # golden litter below the great ginkgo
    d = np.hypot(X + 66, Z - 50) + n3 * 3
    col = mix(col, C('#f0c43c'), ss(25, 9, d) * (.75 + .25 * n3))
    col = col * (1 + .07 * n3 + .05 * n2)[..., None]
    curv = h - ndi.gaussian_filter(h, 7)
    col = col * (1 + np.clip(curv * .06, -.10, .10))[..., None]
    # rock on slopes
    rk = ss(.72, 1.05, slope + n3 * .16)
    strata = .5 + .5 * np.sin(h * 1.55 + n2 * 3.2)
    rock = mix(C('#a89f92') * np.ones_like(col), C('#cfc4b1'), np.clip(strata * .6 + .4 * v, 0, 1))
    rock = mix(rock, mix(C('#b07c5c') * np.ones_like(col), C('#d6a980'), strata), ks * .7)
    rock = mix(rock, C('#93a6b4'), kn * .35)
    # snow on the summit
    sn = ss(84, 97, h + n2 * 8)
    col = mix(col, C('#f2f6fb'), sn)
    rock = mix(rock, C('#dfe7f0'), sn * .45)
    # bare earth: ways, the village square, shore and bed of the water
    wl = np.where(g['lake'] < 1.3, LAKE['level'], np.where(g['stream'] < 12, g['slvl'], -99))
    sand = ss(1.1, .15, h - wl) * (h > wl - 20) * np.where(g['lake'] < 1.3, 1, ss(.62, .12, h - wl))
    rd = np.maximum(g['road'] * (1 - rk), 0)
    d = np.hypot((X - 2) * .92, Z - 8) + n2 * 3
    rd = np.maximum(rd, ss(22.5, 18.5, d))
    for i, (cx, cz, k) in enumerate(CAMPS):                                            # trodden by goblins; nothing grows where they wrestle
        rx, rz, has = ring_at(i + LAIR[0], k, cx, cz, i * LAIR[1])
        rd = np.maximum(rd, has * ss(3.4, 2.5, np.hypot(X - rx, Z - rz)))
        rd = np.maximum(rd, ss(8.6, 4.6, np.hypot(X - cx, Z - cz) + n2 * 4.5 + n3 * 1.5) * .9)
    earth = mix(C('#c2a479') * np.ones_like(col), C('#d3b98f'), np.clip(.5 + n3 + .3 * n2, 0, 1))
    earth = mix(earth, C('#b58a62'), ks * .5)
    soil = mix(earth, mix(C('#cdbb8c') * np.ones_like(col), C('#b5a478'), v), ss(.0, .25, sand))
    soil = mix(soil, C('#5d8f86'), ss(0, -4.5, h - wl) * (wl > 0) * .8)
    # grass mask
    gr = (1 - ss(.10, .55, rd)) * (1 - ss(.45, .85, slope)) * (1 - ss(.2, .5, sand)) * (1 - ss(.35, .7, sn * (1 - .75 * rk))) * ss(3.5, 6.5, g['rim'])
    gr = gr * ss(-.55, -.15, n1 + .6 * n2 + .35) * np.where(g['ke'] > .5, .55, 1)
    typ = np.clip(ss(-92, -140, X + n1 * 24) * ss(150, 90, Z) * ss(-120, -80, Z), 0, 1)
    fl = ss(.12, .42, fbm(X, Z, .035, 3, 301)) * gr * (1 - typ)
    return dict(col=col, soil=soil, rock=rock, bare=np.maximum(rd, sand), rk=rk, info=np.stack([gr, typ, fl, rk], -1), rd=rd, slope=slope)


def main(out):
    g = build()
    save(out, g, colour(g), ('stream', 'lake', 'slvl', 'kw', 'ke', 'ks'), np.where(g['lake'] < 1.2, LAKE['level'], np.where(g['stream'] < 3, g['slvl'], -99)))
