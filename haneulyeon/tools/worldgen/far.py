"""Pictures of the trees on the horizon: shrink, bleed the colours outwards, pack.  python far.py <work dir> <out dir>"""
import json
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

Image.MAX_IMAGE_PIXELS = None
WORK, OUT = sys.argv[1], sys.argv[2]
T, C = 192, 16
L = json.load(open(f'{WORK}/far.json'))
n = len(L) * 8
A, B = (np.asarray(Image.open(f'{WORK}/far_{k}.png').convert('RGBA'), np.float32) / 255 for k in 'ab')
R = A.shape[1] // C
S = R // T
rows = -(-n // C)
out = np.zeros((rows * T, C * T, 4), np.float32)
pal, pal2 = [], []
BARK = [.30, .22, .18]
for i in range(len(L)):
    cut = lambda M, k: M[(i * 8 + k) // C * R:((i * 8 + k) // C + 1) * R, (i * 8 + k) % C * R:((i * 8 + k) % C + 1) * R]
    a, b = np.stack([cut(A, k) for k in range(8)]), np.stack([cut(B, k) for k in range(8)])
    gay = (b[..., 2] > .5) & (a[..., 3] > .5)                         # flowers and fruit take the place of the bark as the second colour of a tree
    second = gay if gay.sum() > .004 * (a[..., 3] > .5).sum() else b[..., 1] > .5
    m = (a[..., 3] > .5) & ~second & ~gay & (b[..., 1] < .5)
    p = a[m][:, :3].mean(0)
    pal.append([round(float(x), 4) for x in p])
    p2 = a[gay][:, :3].mean(0) if second is gay else np.array(BARK)
    pal2.append([round(float(x), 4) for x in p2])
    lum = np.array([.4, .5, .1])
    v = np.where(second, (a[..., :3] @ lum) / (p2 @ lum), (a[..., :3] @ lum) / (p @ lum)) * .5
    q = np.stack([np.clip(v, 0, 1), b[..., 0], second.astype(np.float32), (a[..., 3] > .5).astype(np.float32)], -1)
    for k in range(8):
        x = q[k].reshape(T, S, T, S, 4)
        w = x[..., 3:]
        al = w.mean((1, 3))
        c = (x[..., :3] * w).sum((1, 3)) / np.maximum(w.sum((1, 3)), 1e-6)
        al[:2], al[-1:], al[:, :2], al[:, -2:] = 0, 0, 0, 0
        ok = al[..., 0] > .15
        if ok.any():
            _, (iy, ix) = distance_transform_edt(~ok, return_indices=True)
            c = c[iy, ix]
        g = i * 8 + k
        out[g // C * T:(g // C + 1) * T, g % C * T:(g % C + 1) * T] = np.concatenate([c, al], -1)
Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{OUT}/far_trees.png')
json.dump(dict(pal=pal, pal2=pal2, rows=rows, names=[k[0].rsplit('_', 2)[0] for k in L]), open(f'{OUT}/far.json', 'w'))
print('far trees', len(L), 'rows', rows)
