"""8-layer cabin material array (1024 px): albedo modulation (linear mean .5) + roughness, tangent normal.  usage: cabin_tex.py <assets> <app/tex> <preview dir>"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
A, O, P = sys.argv[1:4]; R = 1024; rng = np.random.default_rng(11)
def lin(a): a = np.asarray(a, np.float32) / 255; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
def im(n, k): return Image.open(f'{A}/tex/{n}_{k}.jpg').convert('RGB').resize((R, R), Image.LANCZOS)
def alb(n, sat=.5, con=1., s=5):
    a = lin(im(n, 'd')); l = a @ [.3, .6, .1]; a = a / gaussian_filter(l, R / s, mode='wrap')[..., None]; g = (a @ [.3, .6, .1])[..., None]; return np.clip(.5 * (g + (a - g) * sat) ** con, 0, 1)
def nr(n): return np.asarray(im(n, 'n'), np.float32)[..., :2] / 255
def ro(n): return np.asarray(im(n, 'r'), np.float32)[..., 0] / 255
def fromh(h, k): gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.stack([-gx, gy, np.ones_like(gx)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True); return n[..., :2] * .5 + .5
def fz(s): a = gaussian_filter(rng.standard_normal((R, R)), s, mode='wrap'); return a / a.std()
one = lambda v: np.full((R, R), v, np.float32); g3 = lambda a: np.repeat(a[..., None], 3, 2)
L = []
L.append((alb('fabric_leather_02', .3), nr('fabric_leather_02'), ro('fabric_leather_02')))
L.append((alb('cotton_jersey', .2), nr('cotton_jersey'), one(.9)))
L.append((alb('velour_velvet', .2), nr('velour_velvet'), one(.95)))
L.append((alb('laminate_floor_02', .9), nr('laminate_floor_02'), ro('laminate_floor_02')))
yy, xx = np.mgrid[0:R, 0:R] / R * 2 * np.pi; h = np.clip(np.cos(xx * 24) * np.cos(yy * 24), .2, .8); s = fz(.8); L.append((g3(.5 * (.94 + .1 * (h > .5) + .05 * s)), fromh(gaussian_filter(h, 1.2, mode='wrap') * 1. + .02 * s, 6.), one(.62)))
h = fz(2.2) * .5 + fz(1.1) * .5; L.append((g3(.5 * (1 + .015 * fz(6))), fromh(h, .10), .5 + .04 * h))
h = fz(1.2) + .6 * gaussian_filter(rng.standard_normal((R, R)), (1., 5), mode='wrap') * 8; L.append((g3(.5 * (1 + .05 * fz(1.) + .03 * fz(4))), fromh(h, .22), one(.96)))
h = gaussian_filter(rng.standard_normal((R, R)), (.6, 26), mode='wrap'); h /= h.std(); L.append((g3(.5 * (1 + .05 * h)), fromh(h, .05), .3 + .04 * h))
al = np.zeros((2048, 4096, 4), np.uint8); nm = np.zeros((2048, 4096, 3), np.uint8)
for i, (a, n, r) in enumerate(L):
    print(i, 'mean', (a @ [.3, .6, .1]).mean().round(3)); y, x = i // 4 * R, i % 4 * R; q = np.concatenate([srgb(a), np.clip(r, 0, 1)[..., None]], 2); al[y:y + R, x:x + R] = (q * 255 + .5).astype(np.uint8); nm[y:y + R, x:x + R, :2] = (np.clip(n, 0, 1) * 255 + .5).astype(np.uint8); nm[y:y + R, x:x + R, 2] = np.clip(r, 0, 1) * 255
    Image.fromarray(al[y:y + R, x:x + R, :3]).save(f'{P}/c{i}_a.png'); z = np.sqrt(np.clip(1 - ((n * 2 - 1) ** 2).sum(2), 0, 1)); Image.fromarray((np.dstack([n, z * .5 + .5]) * 255).astype(np.uint8)).save(f'{P}/c{i}_n.png')
Image.fromarray(al[..., :3]).save(f'{O}/cabin_alb.png'); Image.fromarray(nm).save(f'{O}/cabin_nrm.png')
