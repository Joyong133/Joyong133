"""Heaps of cloud, grown and lit in three dimensions, laid flat as a panorama for the sky.
Every cloud is a stack of round towers; cells of noise break its skin into lobes upon lobes, its foot is flat and frays into threads.
paint() -> light, height haze, cover;  python clouds.py <out.png> [scale]  shows the picture alone"""
import sys
import numpy as np
from numba import njit, prange

W, H = 4096, 1024
EL0, EL1 = -6., 66.           # degrees covered by the picture, bottom to top
PX, PY = W / 360., H / (EL1 - EL0)
N = 96                        # a block of noise that repeats


@njit(parallel=True, fastmath=True, cache=True)
def _cells(n, f, P):
    """distance to the nearest of one point per cell, wrapped"""
    out = np.empty((n, n, n), np.float32)
    for k in prange(n):
        for j in range(n):
            for i in range(n):
                x, y, z = i / n * f, j / n * f, k / n * f
                a, b, c = int(x), int(y), int(z)
                m = 9.
                for w in range(-1, 2):
                    for v in range(-1, 2):
                        for u in range(-1, 2):
                            q = P[(c + w) % f, (b + v) % f, (a + u) % f]
                            d = (a + u + q[0] - x) ** 2 + (b + v + q[1] - y) ** 2 + (c + w + q[2] - z) ** 2
                            if d < m:
                                m = d
                out[k, j, i] = np.sqrt(m)
    return out


def lobes(f, seed):
    """round bumps that touch in creases"""
    d = _cells(N, f, np.random.default_rng(seed).random((f, f, f, 3)))
    return np.sqrt(np.clip(1 - (d * 1.08) ** 2, 0, 1)).astype(np.float32)


def drift(f, seed, o=4):
    """soft noise, -1..1, wrapped"""
    g = np.random.default_rng(seed)
    out = np.zeros((N, N, N))
    amp = 1.
    for _ in range(o):
        F = np.zeros((N, N, N), complex)
        k = min(f, N // 2 - 1)
        a = g.normal(size=(2 * k + 1,) * 3) + 1j * g.normal(size=(2 * k + 1,) * 3)
        q = np.arange(-k, k + 1)
        r = np.sqrt(q[:, None, None] ** 2 + q[None, :, None] ** 2 + q[None, None, :] ** 2)
        a *= (r > k * .5) & (r <= k)
        F[np.ix_(q % N, q % N, q % N)] = a
        v = np.fft.ifftn(F).real
        out += amp * v / v.std()
        amp *= .55
        f *= 2
    return np.clip(out / out.std() / 2.4, -1, 1).astype(np.float32)


@njit(fastmath=True, inline='always')
def _s(V, x, y, z):
    """look into the block, periods of one"""
    n = V.shape[0]
    x = (x - np.floor(x)) * n; y = (y - np.floor(y)) * n; z = (z - np.floor(z)) * n
    i, j, k = int(x), int(y), int(z)
    u, v, w = x - i, y - j, z - k
    i %= n; j %= n; k %= n
    a, b, c = (i + 1) % n, (j + 1) % n, (k + 1) % n
    return (((V[k, j, i] * (1 - u) + V[k, j, a] * u) * (1 - v) + (V[k, b, i] * (1 - u) + V[k, b, a] * u) * v) * (1 - w)
            + ((V[c, j, i] * (1 - u) + V[c, j, a] * u) * (1 - v) + (V[c, b, i] * (1 - u) + V[c, b, a] * u) * v) * w)


@njit(fastmath=True)
def _dens(x, y, z, B, V1, V2, D, ax, fr, torn, sx, sy, sz):
    """how thick the cloud is at a place; x, y, z in units of its height, y = 0 at the foot"""
    wx = _s(D, x * .33 + sx, y * .33 + sy, z * .33 + sz)
    wy = _s(D, x * .33 + sy, y * .33 + sz, z * .33 + sx)
    px, py, pz = x + wx * .07, y + wy * .05, z + wx * .05
    f, t = 9., 0.
    for i in range(B.shape[0]):                                   # the towers, melted together
        dx, dy, dz = (px - B[i, 0]) * ax, (py - B[i, 1]) * 1.06, pz - B[i, 2]
        q = np.sqrt(dx * dx + dy * dy + dz * dz) - B[i, 3]
        k = .09
        e = max(k - abs(f - q), 0.) / k
        f = min(f, q) - e * e * k * .25
    if f > .30:
        return -f
    g = min(max(y, 0.), 1.)
    a = .30 + .70 * min(max((y + .02) / .30, 0.), 1.)             # calm at the foot, boiling above
    e, q = .62 * fr, .72 * fr
    f -= a * (.172 / fr ** .45 * (_s(V1, px * e + sx, py * e + sy, pz * e + sz) - .60) + .092 / fr ** .6 * (_s(V2, px * q + sz, py * q + sx, pz * q + sy) - .60) + .046 / fr * (_s(V2, x * q * 2.3 + sy, y * q * 2.3 + sz, z * q * 2.3 + sx) - .60))
    fl = .5 * _s(D, x * .55 + sz, .3, z * .55) + .5 * _s(D, x * 1.9, .7, z * 1.9 + sx)
    b = -(y - .035 * fl)                                          # the flat foot
    k = .11
    e = max(k - abs(f - b), 0.) / k
    f = max(f, b) + e * e * k * .25
    th = _s(D, x * .50 + sy, y * 2.1, z * .9 + sx) * .6 + _s(D, x * 1.3 + sx, y * 4.6 + sz, z * 2.0) * .4
    f += torn * (.10 + .06 * (1 - g)) * max(th, -.15) + .012 * _s(D, x * 3.1, y * 3.1 + sx, z * 3.1)
    return -f


@njit(parallel=True, fastmath=True)
def _cloud(nx, ny, x0, dx, y0, dy, zr, steps, B, V1, V2, D, ax, fr, torn, soft, l, sx, sy, sz):
    """look through one cloud: light, cover"""
    L = np.zeros((ny, nx), np.float32)
    A = np.zeros((ny, nx), np.float32)
    dz = 2 * zr / steps
    for j in prange(ny):
        y = y0 + dy * j
        for i in range(nx):
            x = x0 + dx * i
            T, S = 1., 0.
            z = -zr + dz * ((i * 7 + j * 13) % 16) / 16.
            while z < zr and T > .01:
                d = _dens(x, y, z, B, V1, V2, D, ax, fr, torn, sx, sy, sz)
                if d <= 0.:
                    z += max(dz, -d * .55)
                    continue
                w = soft * (1. + 2.6 * max(0., 1. - y / .22)) * (1. + 1.5 * torn)
                r = min(d / w, 1.)
                a = 1. - np.exp(-r * dz * 46.)
                if a > .002:
                    tau, t = 0., .018
                    for k in range(7):
                        q = _dens(x + l[0] * t, y + l[1] * t, z + l[2] * t, B, V1, V2, D, ax, fr, torn, sx, sy, sz)
                        s = t * .75
                        tau += min(max(q / w, 0.), 1.) * s
                        t += s
                    c = .80 * np.exp(-tau * 11.) + .20 * np.exp(-tau * 1.9)
                    S += T * a * c
                    T *= 1. - a
                z += dz
            A[j, i] = 1. - T
            L[j, i] = S / max(1. - T, 1e-4)
    return L, A


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def heap(r, w, wild=1.):
    """masses that grow out of a common foot, each with children on its shoulders: x, y, z, radius in units of the height; w = width"""
    b = []
    u0 = r.uniform(-.38, .38)                                     # where it boils highest
    n = max(int(w * 1.75 + .9), 3)
    us = np.clip(np.linspace(-.80, .80, n) + r.normal(size=n) * .10, -.9, .9)
    us[np.argmin(abs(us - u0))] = u0
    for u in us:
        e = max(1 - abs((u - u0) / (1 + (u0 if u < u0 else -u0))) ** 1.45, 0)
        top = .14 + .82 * e ** .62 * (1 if u == u0 else r.uniform(.58, .96)) * (wild if u != u0 else 1)
        R = (.17 + .15 * e) * r.uniform(.9, 1.15)
        y, x, z = .02, u * w / 2 * .84, r.normal() * .10
        while True:
            k = min(y / top, 1)
            q = R * (1 - .58 * k ** 1.3)
            if y + q * .92 > top and y > .03:
                y = max(top - q * .92, .03)
            b.append((x, y, z, q))
            for c in range(3 if q > .10 else 1):                  # shoulders
                a, t = r.uniform(0, 2 * np.pi), r.uniform(.05, .80)
                d = np.array([np.cos(a) * np.cos(t), np.sin(t), np.sin(a) * np.cos(t) - .25]); d /= np.linalg.norm(d)
                v = q * r.uniform(.46, .66)
                b.append((x + d[0] * (q * .72), min(max(y + d[1] * q * .72, .03), .97 - v * .9), z + d[2] * q * .72, v))
            if y + q * .92 >= top - 1e-6 or len(b) > 300:
                break
            y += q * .62; x += r.normal() * .035; z += r.normal() * .04
    for k in range(int(w * 7)):                                   # the skirts
        u = np.clip(r.normal() * .50, -1, 1)
        b.append((u * w / 2, .02 + .06 * r.random(), r.normal() * .20, (.07 + .10 * r.random()) * (1.25 - abs(u))))
    return np.array(b, float)


def paint(scale=1, log=True):
    """the whole round of the sky"""
    V1, V2, D = lobes(4, 11), lobes(7, 12), drift(3, 13)
    w_, h_ = W // scale, H // scale
    L, G, A = np.zeros((h_, w_)), np.zeros((h_, w_)), np.zeros((h_, w_))
    r = np.random.default_rng(33)

    def put(az, base, w, h, torn=.25, soft=.030, haze=0., wild=1., ssaa=2, flat=1., ax=1., fr=1.):
        """one cloud: middle and foot in degrees, width and height in degrees"""
        B = heap(r, w / h, wild)
        m = .30
        x0, x1 = -w / h / 2 - m - .1, w / h / 2 + m + .1
        y0, y1 = -.22, 1.28
        px0, px1 = int(np.floor((az + x0 * h) * PX / scale)), int(np.ceil((az + x1 * h) * PX / scale))
        e0, e1 = max(base + y0 * h, EL0), min(base + y1 * h, EL1)
        py0, py1 = int(np.floor((EL1 - e1) * PY / scale)), int(np.ceil((EL1 - e0) * PY / scale))
        nx, ny = (px1 - px0) * ssaa, (py1 - py0) * ssaa
        q = scale / ssaa
        gx0, gdx = ((px0 * scale + q / 2) / PX - az) / h, q / PX / h
        gy0, gdy = (EL1 - (py0 * scale + q / 2) / PY - base) / h, -q / PY / h
        a_ = np.radians(az - 135)
        l = np.array([np.cos(a_) * -.2 - .55, .80, -.10]); l /= np.linalg.norm(l)
        s = r.random(3)
        I, C = _cloud(nx, ny, gx0, gdx, gy0, gdy, .72, 76, B, V1, V2, D, ax, fr, torn, soft, l, *s)
        b = lambda v: v.reshape(py1 - py0, ssaa, px1 - px0, ssaa).mean((1, 3))
        C2 = b(C); I = b(I * C) / np.maximum(C2, 1e-4); C = C2
        y = EL1 - (np.arange(py0, py1) + .5) * scale / PY
        g = np.clip((y - base) / h, 0, 1)[:, None]
        # a painter's hand: three tones with soft borders over the true light
        v = I / .62
        tone = .16 * ss(.03, .16, v) + .30 * ss(.20, .36, v) + .30 * ss(.46, .62, v) + .24 * ss(.74, .98, v)
        v = np.clip(.68 * tone + .32 * np.clip(v, 0, 1), 0, 1) * (.70 + .30 * ss(.0, .45, g)) * flat
        C = C * ss(-.20, -.03, (y - base) / h)[:, None]
        X = np.arange(px0, px1) % w_
        Y = np.arange(py0, py1)[:, None]
        L[Y, X] = L[Y, X] * (1 - C) + v * C
        G[Y, X] = G[Y, X] * (1 - C) + np.clip((1 - g * 1.25) * .9 + haze, 0, 1) * C
        A[Y, X] = 1 - (1 - A[Y, X]) * (1 - C)

    def say(t):
        if log:
            print(t, flush=True)
    # far away, low over the sea of clouds: a whole round of small heaps, then a nearer row with gaps
    for a in np.arange(0, 360, 15.):
        put(a + r.normal() * 3, -3.6 + r.random() * .8, 24 + r.random() * 12, 4.6 + r.random() * 3.2, .22, .045, .55, .8)
    say('the far round')
    for a in (8, 47, 92, 139, 166, 211, 262, 318, 348):
        put(a + r.normal() * 4, -3.0 + r.random(), 21 + r.random() * 13, 7.0 + r.random() * 4.5, .22, .034, .25, fr=1.2)
    say('the near row')
    # the great ones
    for az, b, w, h in ((21, -2.6, 44, 19), (76, -2.0, 34, 12), (129, -3.4, 56, 26), (187, -2.0, 34, 11), (233, -3.0, 50, 21), (297, -2.6, 41, 16), (338, -1.5, 27, 9)):
        put(az, b, w, h, .14, .013, 0., 1., fr=1.5)
    say('the great ones')
    # drifting over them: fair-weather clouds, torn by the wind
    for az, b, w, h in ((52, 24, 17, 4.6), (64, 30, 9, 2.6), (104, 33, 12, 3.3), (163, 27, 19, 5.0), (176, 34, 9, 2.4), (206, 22, 10, 3.0), (262, 29, 18, 4.8), (277, 24, 9, 2.6), (318, 31, 15, 4.0), (352, 25, 12, 3.4)):
        put(az, b, w, h, .55, .060, 0., .9, ax=.66)
    say('the drifting ones')
    return L, G, A


if __name__ == '__main__':
    from PIL import Image
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    L, G, A = paint(k)
    sky = np.array([.36, .58, .88]); lit, dark = np.array([1., .985, .96]), np.array([.60, .68, .86])
    y = np.linspace(1, 0, L.shape[0])[:, None, None]
    c = sky * (.75 + .25 * (1 - y)) * np.ones(L.shape + (3,)) + (1 - y) * np.array([.25, .18, .05]) * .8
    q = dark + (lit - dark) * L[..., None]
    q = q * (1 - G[..., None] * .3) + np.array([.78, .86, .95]) * G[..., None] * .3
    c = c * (1 - A[..., None]) + q * A[..., None]
    Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(sys.argv[1])
