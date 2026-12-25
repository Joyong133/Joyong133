"""Terrain/road material maps + sky metadata.  usage: build_basic.py <assets dir> <app dir>"""
import sys, json, numpy as np
from PIL import Image
A, O = sys.argv[1], sys.argv[2]
def lin(a): a = np.asarray(a, np.float32) / 255; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def srgb(a): a = np.clip(a, 0, 1); return (np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055) * 255 + .5).astype(np.uint8)
def tex(n, k='d', s=512): return Image.open(f'{A}/tex/{n}_{k}.jpg').convert('RGB').resize((s, s), Image.LANCZOS)
def norm(n, lum=.2, sat=1., s=512):
    a = lin(tex(n, s=s)); l = a @ [.3, .6, .1]; from scipy.ndimage import gaussian_filter
    lo = gaussian_filter(l, s / 8, mode='wrap'); a = a / lo[..., None] * lum; g = (a @ [.3, .6, .1])[..., None]; return g + (a - g) * sat
D = ['leafy_grass', 'forest_leaves_02', 'withered_grass', 'farm_soil', 'clean_asphalt', 'concrete_pavement', 'rock_face_03', 'gravel_floor']
im = np.zeros((1024, 2048, 3), np.uint8)
for i, n in enumerate(D): y, x = i // 4 * 512, i % 4 * 512; im[y:y + 512, x:x + 512] = srgb(norm(n))
Image.fromarray(im).save(f'{O}/tex/detail.png')
def rgba(n, out, lum, s=1024): a = srgb(norm(n, lum, .6, s)); r = np.asarray(tex(n, 'r', s))[..., :1]; Image.fromarray(np.concatenate([a, r], 2)).save(f'{O}/tex/{out}.png')
rgba('clean_asphalt', 'asphalt', .098); rgba('brushed_concrete', 'concrete', .33)
sk = json.load(open(f'{A}/sky_out/skies.json')); res = {}
items = sk.items() if isinstance(sk, dict) else [(q['name'], q) for q in sk]
for n, q in items:
    a = np.asarray(Image.open(f'{A}/sky_out/{n}.webp').convert('RGB'), np.float32) / 255; t = np.minimum(a * a, .985); L = t / (1 - t); H, W = L.shape[:2]; el = 90 - (np.arange(H) + .5) / H * 93; az = (np.arange(W) + .5) / W * 360
    b = (el > .8) & (el < 5); row = L[b].mean(0); da = np.abs((az - q['sun_az'] + 180) % 360 - 180); hs = row[da < 35].mean(0); ha = row[da > 120].mean(0)
    up = el > 0; w = (np.cos(np.radians(el)) * np.sin(np.radians(el)))[:, None, None] * up[:, None, None]; Lc = np.minimum(L, 4.); E = (Lc * w).sum((0, 1)) / (w.sum() * W); z = L[el > 50].mean((0, 1))
    res[n] = dict(sun_el=q['sun_el'], sun_az=q['sun_az'], tint=q['tint'], hsun=[round(float(v), 4) for v in hs], hanti=[round(float(v), 4) for v in ha], amb=[round(float(v), 4) for v in E], zen=[round(float(v), 4) for v in z]); print(n, res[n])
json.dump(res, open(f'{O}/sky/skies.json', 'w'), indent=0)
