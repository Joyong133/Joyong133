"""Assemble 8 species x 4 views impostor atlas.  usage: tree_atlas.py <exr dir> <app/tex dir>"""
import sys, numpy as np, OpenEXR
from PIL import Image
from scipy.ndimage import distance_transform_edt
D, O = sys.argv[1:3]; HS = [.728, .861, .615, .570, .980, .980, .980, .486]; C = 512
def ch(p):
    f = OpenEXR.File(p, separate_channels=True); return {k: v.pixels for q in f.parts for k, v in q.channels.items()}
def pick(c, *s):
    for k in c:
        if all(t.lower() in k.lower() for t in s): return np.asarray(c[k], np.float32)
    raise KeyError(s, list(c))
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
A = np.zeros((2048, 4096, 4), np.uint8); N = np.zeros((2048, 4096, 4), np.uint8)
def rs(a, h):
    a = a[C - h:]; a = a[:, 128:384] if s in (4, 5, 6) else a; return np.stack([np.asarray(Image.fromarray(a[..., i].astype(np.float32), 'F').resize((C, C), Image.BICUBIC)) for i in range(a.shape[2])], 2)
for s in range(8):
    for v in range(4):
        c = ch(f'{D}/{s}_{v}.exr')
        if s == v == 0: print([k for k in c])
        al = np.clip(pick(c, 'combined', '.a'), 0, 1); dc = np.stack([pick(c, 'diffuse color', '.' + k) for k in 'rgb'], 2); tc = np.stack([pick(c, 'transmission color', '.' + k) for k in 'rgb'], 2); n = np.stack([pick(c, 'normal', '.' + k) for k in 'xyz'], 2); ao = pick(c, 'ambient', '.r'); ix = pick(c, 'material index')
        a = v * np.pi / 2; nx = n[..., 0] * np.cos(a) + n[..., 1] * np.sin(a); nf = n[..., 0] * np.sin(a) - n[..., 1] * np.cos(a); f = np.where(nf < 0, -1, 1); w = np.maximum(al, 1e-3); alb = (dc + tc) / w[..., None]; L = np.stack([nx * f / w, n[..., 2] * f / w, ao / w, ix / w], 2); h = int(round(HS[s] * C + 3)); m = al > .35; _, (iy, ixx) = distance_transform_edt(~m, return_indices=True); alb = alb[iy, ixx]; L = L[iy, ixx]
        alb, L, al2 = rs(alb, h), rs(L, h), rs(al[..., None], h)[..., 0]; y, x = s // 2 * C, (s % 2 * 4 + v) * C; al2[0] = al2[:, 0] = al2[:, -1] = 0
        A[y:y + C, x:x + C, :3] = srgb(alb) * 255; A[y:y + C, x:x + C, 3] = np.clip(al2, 0, 1) * 255; N[y:y + C, x:x + C] = np.clip(np.stack([L[..., 0] * .5 + .5, L[..., 1] * .5 + .5, L[..., 2], L[..., 3]], 2), 0, 1) * 255
    q = A[s // 2 * C:s // 2 * C + C, s % 2 * 2048:s % 2 * 2048 + 2048]; print(s, 'mean', q[..., :3][q[..., 3] > 128].mean(0).round(), 'cover %.2f' % (q[..., 3] > 128).mean())
Image.fromarray(A).save(f'{O}/trees.png'); Image.fromarray(N).save(f'{O}/trees_n.png'); bg = Image.new('RGBA', (4096, 2048), (150, 170, 190, 255)); bg.alpha_composite(Image.fromarray(A)); bg.convert('RGB').resize((2048, 1024)).save(f'{sys.argv[1]}/../atlas.jpg')
