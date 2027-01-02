"""Painted cloud panorama (R light, G height haze, B cirrus, A cover) and tileable water/noise textures.  python sky.py <out dir>"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from clouds import paint

OUT = sys.argv[1]
W, H = 4096, 1024
EL0, EL1 = -6., 66.           # degrees covered by the image, bottom to top
PX = W / 360.
r = np.random.default_rng(21)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tile_noise(n, f, seed, o=4):
    """tileable gradient noise 0..1"""
    g = np.random.default_rng(seed)
    out, amp, tot = np.zeros((n, n)), 1., 0.
    for k in range(o):
        F = f * 2 ** k
        a = g.random((F, F)) * 2 * np.pi
        x = np.arange(n) / n * F
        X, Y = np.meshgrid(x, x)
        i, j = X.astype(int), Y.astype(int)
        u, v = X - i, Y - j
        s, t = u ** 3 * (u * (u * 6 - 15) + 10), v ** 3 * (v * (v * 6 - 15) + 10)
        d = lambda p, q: np.cos(a[(j + q) % F, (i + p) % F]) * (u - p) + np.sin(a[(j + q) % F, (i + p) % F]) * (v - q)
        out += amp * ((d(0, 0) * (1 - s) + d(1, 0) * s) * (1 - t) + (d(0, 1) * (1 - s) + d(1, 1) * s) * t)
        tot += amp
        amp *= .5
    return np.clip(.5 + out / tot * .95, 0, 1)


def cirrus():
    n = tile_noise(1024, 6, 5, 5)
    m = tile_noise(1024, 3, 6, 3)
    y, x = np.mgrid[0:H, 0:W]
    el = (EL1 - y / H * (EL1 - EL0))
    warp = m[(y // 2) % 1024, (x // 4) % 1024] * 220
    a = n[((y * 3.4 + warp).astype(int)) % 1024, ((x * .5 + warp * .7).astype(int)) % 1024]
    return ss(.56, .80, a) * ss(10, 24, el) * ss(66, 50, el) * ss(.42, .62, m[(y // 3) % 1024, (x // 4) % 1024])


def voronoi(n, k, seed):
    g = np.random.default_rng(seed)
    p = (np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2) + .15 + .7 * g.random((k * k, 2))) / k
    q = np.concatenate([p + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    from scipy.spatial import cKDTree
    x = (np.arange(n) + .5) / n
    X, Y = np.meshgrid(x, x)
    d, _ = cKDTree(q).query(np.stack([X.ravel(), Y.ravel()], 1), k=2)
    return (d[:, 0] * k).reshape(n, n), ((d[:, 1] - d[:, 0]) * k).reshape(n, n)


if __name__ == '__main__':
    b8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    L, G, A = paint()
    k = gaussian_filter(A, 2)[..., None]
    fill = lambda a: np.where(A > .02, a, gaussian_filter(a * A, 5, mode='wrap') / np.maximum(gaussian_filter(A, 5, mode='wrap'), .02))
    Image.fromarray(b8(np.stack([fill(L), fill(G), cirrus(), A], -1)), 'RGBA').save(f'{OUT}/clouds.png')
    n = 512
    d1, e1 = voronoi(n, 9, 3)
    d2, e2 = voronoi(n, 7, 4)
    warp = tile_noise(n, 5, 8, 3)
    i = (np.arange(n)[:, None] + ((warp - .5) * 34)).astype(int) % n
    j = (np.arange(n)[None] + ((np.roll(warp, 97, 0) - .5) * 34)).astype(int) % n
    lines = np.maximum(ss(.16, .02, e1), ss(.14, .02, e2) * .7)[i, j]
    ripple = tile_noise(n, 6, 9, 4)
    foam = np.clip((1 - d1[i, j]) * .75 + (tile_noise(n, 14, 10, 3) - .5) * .9, 0, 1)
    Image.fromarray(b8(np.stack([ripple, lines, foam, tile_noise(n, 4, 11, 5)], -1)), 'RGBA').save(f'{OUT}/noise.png')
