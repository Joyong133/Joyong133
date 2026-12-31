"""Island height field, ground colour and masks.  python terrain.py <work dir>"""
import os
import sys
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image
from plan import *

ax = (np.arange(N) + .5) / N * SIZE - SIZE / 2
X, Z = np.meshgrid(ax, ax)          # row = z, col = x
CELL = SIZE / N


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


_CO = 4
_cx = (np.arange(-2, N // _CO + 2) + .5) * _CO / N * SIZE - SIZE / 2
_CX, _CZ = np.meshgrid(_cx, _cx)
_UP = (np.arange(N) + .5) / _CO + 1.5


def octave(f, ox, oz, seed):
    """one octave on the world grid; low frequencies are computed coarse and upsampled"""
    if f > .055:
        return noise(X * f + ox, Z * f + oz, seed)
    a = noise(_CX * f + ox, _CZ * f + oz, seed)
    k = np.minimum(_UP.astype(int), len(_cx) - 3)
    t = _UP - k
    w = np.stack([-t ** 3 / 2 + t * t - t / 2, 1.5 * t ** 3 - 2.5 * t * t + 1, -1.5 * t ** 3 + 2 * t * t + t / 2, (t ** 3 - t * t) / 2])
    b = sum(w[i][:, None] * a[k - 1 + i] for i in range(4))
    return sum(w[i][None] * b[:, k - 1 + i] for i in range(4))


def noise(x, z, seed=0):
    """gradient noise, about -1..1"""
    r = np.random.default_rng(seed)
    g = r.random((256, 256)) * 2 * np.pi
    gx, gz = np.cos(g), np.sin(g)
    xi, zi = np.floor(x).astype(int), np.floor(z).astype(int)
    fx, fz = x - xi, z - zi
    u, v = fx ** 3 * (fx * (fx * 6 - 15) + 10), fz ** 3 * (fz * (fz * 6 - 15) + 10)

    def d(i, j):
        a, b = (xi + i) & 255, (zi + j) & 255
        return gx[a, b] * (fx - i) + gz[a, b] * (fz - j)
    return lerp(lerp(d(0, 0), d(1, 0), u), lerp(d(0, 1), d(1, 1), u), v) * 1.5


def fbm(x, z, f, o=4, seed=0, gain=.5):
    s, a, t = 0, 1., 0.
    for k in range(o):
        s = s + a * (octave(f, 13.7 * k, -7.1 * k, seed + k) if x is X and z is Z else noise(x * f + 13.7 * k, z * f - 7.1 * k, seed + k))
        t += a
        a *= gain
        f *= 2.03
    return s / t


def ridge(x, z, f, o=4, seed=0):
    s, a, t = 0, 1., 0.
    for k in range(o):
        s = s + a * (1 - np.abs(octave(f, 5.2 * k, 9.4 * k, seed + k)) * 1.6)
        t += a
        a *= .5
        f *= 2.1
    return s / t


def dist_to(path, n=60):
    """distance and index along a spline"""
    p = spline(path, n)
    d, i = cKDTree(p[:, :2]).query(np.stack([X.ravel(), Z.ravel()], 1), workers=-1)
    return d.reshape(X.shape), i.reshape(X.shape), p


def rim_radius(th):
    return 276 + 17 * np.sin(3 * th + .7) + 11 * np.sin(5 * th + 2.1) + 6 * np.sin(11 * th + .4) + 3.5 * np.sin(23 * th + 1.1)


def terrace(h, step, k, off=0.):
    t = (h - off) / step
    b = np.floor(t)
    f = t - b
    return (b + ss(.5 - k, .5 + k, f)) * step + off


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


def hexc(s):
    return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255.


def colour(g):
    h = g['h']
    gz, gx = np.gradient(h, CELL)
    slope = np.hypot(gx, gz)
    n1, n2, n3 = fbm(X, Z, .013, 4, 201), fbm(X, Z, .045, 4, 202), fbm(X, Z, .16, 3, 203)
    C = lambda s: hexc(s)[None, None]
    mix = lambda a, b, k: a * (1 - k[..., None]) + b * k[..., None]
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
    rock = mix(C('#8c8478') * np.ones_like(col), C('#b9ae9b'), np.clip(strata * .6 + .4 * v, 0, 1))
    rock = mix(rock, mix(C('#9a6a4c') * np.ones_like(col), C('#c99a70'), strata), ks * .7)
    rock = mix(rock, C('#7f93a0'), kn * .35)
    col = mix(col, rock, rk)
    # snow on the summit
    sn = ss(84, 97, h + n2 * 8) * (1 - .75 * rk)
    col = mix(col, C('#f2f6fb'), sn)
    # shore, stream bed
    wl = np.where(g['lake'] < 1.3, LAKE['level'], np.where(g['stream'] < 12, g['slvl'], -99))
    sand = ss(1.1, .15, h - wl) * (h > wl - 20) * np.where(g['lake'] < 1.3, 1, ss(.62, .12, h - wl))
    col = mix(col, mix(C('#cdbb8c') * np.ones_like(col), C('#b5a478'), v), sand * .95)
    col = mix(col, C('#5d8f86'), ss(0, -4.5, h - wl) * (wl > 0) * .8)
    # roads and the village square
    rd = np.maximum(g['road'] * (1 - rk), 0)
    d = np.hypot((X - 2) * .92, Z - 8) + n2 * 3
    plaza = ss(22.5, 18.5, d)
    rd = np.maximum(rd, plaza)
    earth = mix(C('#c9a878') * np.ones_like(col), C('#dcc297'), np.clip(.5 + n3 + .3 * n2, 0, 1))
    earth = mix(earth, C('#b98a5c'), ks * .5)
    col = mix(col, earth, rd * .93)
    # grass mask
    gr = (1 - ss(.10, .55, rd)) * (1 - ss(.45, .85, slope)) * (1 - ss(.2, .5, sand)) * (1 - ss(.35, .7, sn)) * ss(3.5, 6.5, g['rim'])
    gr = gr * ss(-.55, -.15, n1 + .6 * n2 + .35) * np.where(g['ke'] > .5, .55, 1)
    typ = np.clip(ss(-92, -140, X + n1 * 24) * ss(150, 90, Z) * ss(-120, -80, Z), 0, 1)
    fl = ss(.12, .42, fbm(X, Z, .035, 3, 301)) * gr * (1 - typ)
    info = np.stack([gr, typ, fl, rk], -1)
    return np.clip(col, 0, 1), info, rd, slope


def normals(h):
    gz, gx = np.gradient(ndi.gaussian_filter(h, .8), CELL)
    n = np.stack([-gx, np.ones_like(h), -gz], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    g = build()
    col, info, rd, slope = colour(g)
    n = normals(g['h'])
    np.savez(f'{out}/terrain.npz', h=g['h'].astype(np.float32), rim=g['rim'].astype(np.float32), col=col.astype(np.float32), info=info.astype(np.float32), n=n.astype(np.float32), rd=rd.astype(np.float32),
             slope=slope.astype(np.float32), stream=g['stream'].astype(np.float32), lake=g['lake'].astype(np.float32), slvl=g['slvl'].astype(np.float32), kw=g['kw'].astype(np.float32), ke=g['ke'].astype(np.float32), ks=g['ks'].astype(np.float32))
    l = np.clip((n @ SUN) * 1.1, 0, 1)
    pv = col * (.45 + .6 * ss(.35, .6, l))[..., None]
    wl = np.where(g['lake'] < 1.2, LAKE['level'], np.where(g['stream'] < 3, g['slvl'], -99))
    w = g['h'] < wl
    pv = np.where(w[..., None], pv * .3 + np.array([.25, .55, .75]) * .7, pv)
    pv = np.where((g['rim'] < 0)[..., None], np.array([.80, .88, .95]), pv)
    Image.fromarray((np.clip(pv, 0, 1) * 255).astype(np.uint8)).save(f'{out}/preview.png')
    print('height', g['h'].min().round(1), g['h'].max().round(1))
