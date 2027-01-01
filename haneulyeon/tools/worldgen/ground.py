"""Tools for building the ground of a land: noise on the world grid, distances, steps, roads, level pads."""
import os
import sys
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image
from mapbase import *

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


def terrace(h, step, k, off=0.):
    t = (h - off) / step
    b = np.floor(t)
    f = t - b
    return (b + ss(.5 - k, .5 + k, f)) * step + off


def hexc(s):
    return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255.


def normals(h):
    gz, gx = np.gradient(ndi.gaussian_filter(h, .8), CELL)
    n = np.stack([-gx, np.ones_like(h), -gz], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def C(s):
    return hexc(s)[None, None]


def mix(a, b, k):
    return a * (1 - k[..., None]) + b * k[..., None]


def roads(h, base, R, skip=None, lift=None):
    """press the ways into the ground: they follow a smoothed profile of the untouched ground, or the heights given in
    lift = {name: [(x, z, y) ...]} where a face has to be climbed. returns height and road mask"""
    road = np.zeros_like(h)
    for name, p in R.items():
        d, i, q = dist_to(p)
        ix = np.clip(((q + SIZE / 2) / CELL).astype(int), 0, N - 1)
        prof = ndi.gaussian_filter1d(ndi.gaussian_filter(base, 5)[ix[:, 1], ix[:, 0]], 26, mode='nearest')
        ok = True
        if lift and name in lift:
            from scipy.interpolate import PchipInterpolator
            L = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]
            k = [0] + [int(np.hypot(q[:, 0] - a[0], q[:, 1] - a[1]).argmin()) for a in lift[name][1:-1]] + [len(q) - 1]
            prof = PchipInterpolator(L[k], [a[2] for a in lift[name]])(L)
        if skip and name in skip:                                # a bridge carries the way: a..b along x or z
            ax_, a_, b_ = skip[name]
            t = q[:, ax_]
            prof = np.where((t > a_) & (t < b_), np.interp(t, [a_, b_], [prof[np.abs(t - a_).argmin()], prof[np.abs(t - b_).argmin()]]), prof)
            c_ = (X, Z)[ax_]
            ok = (c_ < a_ + 6) | (c_ > b_ - 8)
        e_ = d + fbm(X, Z, .09, 2, 95) * .7
        h = np.where(ok, lerp(h, prof[i], ss(8.5, 2.4, e_)), h)
        road = np.maximum(road, ss(2.5, 1.35, e_ + fbm(X, Z, .3, 2, 96) * .45) * ok)
    return h, road


def pads(h, P):
    for x, z, rr, y, soft in P:
        d = np.hypot(X - x, Z - z) + fbm(X, Z, .05, 2, 97) * (1.5 + soft * .28)
        if y is None:
            y = float(h[(np.hypot(X - x, Z - z) < rr)].mean())
        h = lerp(h, y, ss(rr + soft * 1.35, rr, d))
    return h


def save(out, g, c, extra=(), water=None):
    """terrain.npz plus a small picture of the whole land. c = the maps of colour(); water = level per cell or -99"""
    os.makedirs(out, exist_ok=True)
    n = normals(g['h'])
    f = lambda a: a.astype(np.float32)
    np.savez(f'{out}/terrain.npz', h=f(g['h']), rim=f(g['rim']), n=f(n), **{k: f(np.clip(v, 0, 1) if k in ('col', 'soil', 'rock') else v) for k, v in c.items()}, **{k: f(g[k]) for k in extra})
    l = np.clip((n @ SUN) * 1.1, 0, 1)
    pv = mix(mix(c['col'], c['soil'], ss(.35, .65, c['bare'])), c['rock'], ss(.35, .65, c['rk'])) * (.45 + .6 * ss(.35, .6, l))[..., None]
    if water is not None:
        pv = np.where((g['h'] < water)[..., None], pv * .3 + np.array([.25, .55, .75]) * .7, pv)
    pv = np.where((g['rim'] < 0)[..., None], np.array([.80, .88, .95]), pv)
    Image.fromarray((np.clip(pv, 0, 1) * 255).astype(np.uint8)).save(f'{out}/preview.png')
    print('height', g['h'].min().round(1), g['h'].max().round(1))
