"""usage: lm_pack.py <bake dir> <app/tex>   irradiance layers -> RGBA lightmaps (4th-root encoded; scale .6 .6 .6 2), cabin reflection probe"""
import sys, os, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt, median_filter
B, O = sys.argv[1:3]
LS = None
for ob, out in (('shell', 'lm_shell'), ('allseats', 'lm_seats')):
    ch = []; mk = None
    for l in 'LRFA':
        p = f'{B}/{ob}_{l}.npy'
        if not os.path.exists(p): print('missing', p); ch.append(None); continue
        a = np.load(p).astype(np.float32); m = a[..., 1] > .5; mk = m; v = a[..., 0]; 
        idx = distance_transform_edt(~m, return_indices=True)[1]; v = v[idx[0], idx[1]]; med = median_filter(v, 3); v = np.minimum(v, med * 1.6 + .004)  # fireflies
        w = m.astype(np.float32); s = 1.1; num = gaussian_filter(v * w, s); den = gaussian_filter(w, s); d = np.where(den > .05, num / np.maximum(den, .05), v); lv = np.log(np.maximum(v, 1e-4)); ld = np.log(np.maximum(d, 1e-4)); k = np.exp(-((lv - ld) / .35) ** 2); v = np.where(m, v * (1 - k) + d * k, d); v = np.where(m, v, v[idx[0], idx[1]]); ch.append(v); print(ob, l, 'mean %.4f p99 %.3f max %.3f' % (v[m].mean(), np.percentile(v[m], 99), v[m].max()))
    ch = [c if c is not None else np.zeros_like(next(q for q in ch if q is not None)) for c in ch]
    LS = LS or .35 / max(1e-6, np.percentile(ch[3][mk], 90)); ch[3] = ch[3] * LS   # lamp layer normalised, one scale for shell and seats
    e = np.clip(np.stack(ch, 2) / np.array([.6, .6, .6, 2.], np.float32), 0, 1) ** .25; e = e + np.random.default_rng(1).uniform(-.5, .5, e.shape) / 255 * .8; e = np.clip(e, 0, 1); Image.fromarray((e * 255 + .5).astype(np.uint8), 'RGBA').save(f'{O}/{out}.png')
if os.path.exists(f'{B}/env.exr'):
    import OpenEXR; f = OpenEXR.File(f'{B}/env.exr', separate_channels=True); c = {k.split('.')[-1]: np.asarray(v.pixels, np.float32) for k, v in f.parts[0].channels.items()}; a = np.clip(c['A'], 0, 1); rgb = np.stack([c['R'], c['G'], c['B']], 2) / np.maximum(a, .05)[..., None]; print('env mean', rgb[a > .9].mean(0), 'p99', np.percentile(rgb[a > .9], 99))
    s = np.where(rgb <= .0031308, rgb * 12.92, 1.055 * np.clip(rgb, 0, 1) ** (1 / 2.4) - .055); Image.fromarray((np.dstack([np.clip(s, 0, 1), a]) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{O}/cabin_env.png')
