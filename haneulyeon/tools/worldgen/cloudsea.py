"""The sea of clouds seen from above: heaps grown over with smaller heaps, on a tile that repeats.
R light (painted in three tones), G height, B how deep a place lies between the heaps, A bright rims and wisps.  python cloudsea.py <out.png> [picture to look at]"""
import sys
import numba as nb
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

N, T = 2048, 1100.                       # texels, metres
PX = N / T
TALL = 112.                              # metres between black and white of G (shaders/cloudsea.gdshader knows it too)
SUN = np.array([-.5, .7, .51])


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


@nb.njit(cache=True)
def stamp(H, S):
    """highest surface of many flattened balls: x, z, y, radius, flatness"""
    n = H.shape[0]
    for k in range(S.shape[0]):
        x, z, y, r, f = S[k]
        i0, i1, j0, j1 = int(np.floor(z - r)), int(np.ceil(z + r)), int(np.floor(x - r)), int(np.ceil(x + r))
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                d = r * r - (i - z) ** 2 - (j - x) ** 2
                if d > 0:
                    h = y + np.sqrt(d) * f
                    a, b = i % n, j % n
                    if h > H[a, b]:
                        H[a, b] = h


def heaps(r):
    """big domes, on them smaller ones, on those smaller ones again"""
    out, big = [], []
    for R in np.r_[r.uniform(88, 128, 15), r.uniform(58, 88, 26), r.uniform(34, 58, 44)]:
        for _ in range(60):
            p = r.random(2) * T
            if all(np.hypot(*((p - q[:2] + T / 2) % T - T / 2)) > (R + q[2]) * .60 for q in big):
                break
        big.append((*p, R))
    for x, z, R in big:
        y = (R - 80) * .18 + r.normal() * 4.
        out.append((x, z, y - R * .17, R * .97, .44))
        for i in range(int(26 + R * .18)):
            a, b = i * 2.39996 + r.normal() * .25, np.arccos(1 - (i + r.random()) / int(26 + R * .18) * .97)                 # evenly round the dome, from the top to the foot
            c = R * r.uniform(.20, .38) * (1.12 - .30 * np.sin(b))
            px, pz, py = x + np.cos(a) * np.sin(b) * R * .88, z + np.sin(a) * np.sin(b) * R * .88, y - R * .10 + np.cos(b) * R * .40
            out.append((px, pz, py, c, .84))
            for j in range(8):
                a2, b2 = r.random() * 6.283, np.arccos(1 - r.random() * .96)
                d = c * r.uniform(.28, .54)
                qx, qz, qy = px + np.cos(a2) * np.sin(b2) * c * .90, pz + np.sin(a2) * np.sin(b2) * c * .90, py + np.cos(b2) * c * .76
                out.append((qx, qz, qy, d, .92))
                if d > 6.5:
                    for m in range(3):
                        a3, b3 = r.random() * 6.283, np.arccos(1 - r.random() * .85)
                        e = d * r.uniform(.28, .5)
                        out.append((qx + np.cos(a3) * np.sin(b3) * d * .9, qz + np.sin(a3) * np.sin(b3) * d * .9, qy + np.cos(b3) * d * .84, e, .95))
    return np.array(out)


def main(out, look=None):
    r = np.random.default_rng(77)
    S = heaps(r)
    S[:, :4] *= PX
    H = np.full((N, N), -60. * PX)
    stamp(H, S[np.argsort(-S[:, 3])])
    H /= PX                                                                            # metres
    w = lambda a, s: gaussian_filter(a, s, mode='wrap')
    floor = -17 + 7 * (w(r.standard_normal((N, N)), 42) * 42 * 3.5 / 2)                # mist fills the gaps
    H = np.maximum(H, floor)
    d = np.roll
    sun = SUN / np.linalg.norm(SUN)
    flat = np.hypot(sun[0], sun[2])

    def lit(s):
        h = w(H, s) if s else H
        gx, gz = (d(h, -1, 1) - d(h, 1, 1)) * PX / 2, (d(h, -1, 0) - d(h, 1, 0)) * PX / 2
        return (-gx * sun[0] + sun[1] - gz * sun[2]) / np.sqrt(gx * gx + gz * gz + 1)
    l = lit(1.) * .34 + lit(6) * .36 + lit(26) * .40
    h = w(H, .8)
    shadow = np.zeros_like(H)
    t = 2.
    while t < 190:                                                                     # texels towards the sun
        q = d(d(h, -int(round(sun[2] / flat * t)), 0), -int(round(sun[0] / flat * t)), 1)
        m = t / PX
        shadow = np.maximum(shadow, np.clip((q - h - m * sun[1] / flat) / (1.2 + m * .16), 0, 1))
        t = t * 1.10 + .8
    shadow = w(shadow, 1.3)
    ao = np.clip(.55 + (H - w(H, 9)) * .055, 0, 1) * .5 + np.clip(.55 + (H - w(H, 34)) * .026, 0, 1) * .5
    e = l * (1 - .62 * shadow) + (ao - .55) * .42
    tone = .14 * ss(-.05, .24, e) + .22 * ss(.26, .44, e) + .28 * ss(.50, .62, e) + .22 * ss(.72, .84, e) + .14 * ss(.86, 1.06, e)
    tone = w(tone, .7)
    deep = ss(.62, .18, ao) * .6 + ss(4, -16, H) * .6
    rim = ss(.10, .9, np.clip(H - w(H, 3.2), 0, 3) / 2.2) * (.35 + .65 * (1 - shadow))
    G = np.clip((H + 20) / TALL, 0, 1)
    print('height', H.min(), H.max(), 'mean tone', tone.mean(), 'deep', deep.mean(), 'rim', rim.mean(), 'balls', len(S))
    b8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(b8(np.stack([tone, G, deep, rim], -1)), 'RGBA').save(out)
    if look:
        a, b = np.array([255, 255, 255]) / 255, np.array([142, 170, 220]) / 255
        c = b + (a - b) * tone[..., None]
        c = c * (1 - deep[..., None] * .35) + np.array([120, 150, 210]) / 255 * deep[..., None] * .35
        Image.fromarray(b8(c)).resize((1400, 1400), Image.LANCZOS).save(look)


main(*sys.argv[1:3])
