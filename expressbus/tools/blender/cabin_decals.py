"""usage: cabin_decals.py <dir with .kmsh> <font dir> <app/tex/decals.png> <out dir>   printed labels projected onto the cabin meshes (keeps their lightmap UVs)"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
K, F, T, O = sys.argv[1:5]; W = 1024
def load(n): b = open(f'{K}/{n}.kmsh', 'rb').read(); nv, ni, st, _ = np.frombuffer(b, np.int32, 4); v = np.frombuffer(b, np.float32, nv * st, 16).reshape(nv, st); return v, np.frombuffer(b, np.int32, ni, 16 + nv * st * 4).reshape(-1, 3)
def cast(m, o, d, tmax=4):  # nearest hit: point, normal, uv2
    v, ix = m; a, b, c = (v[ix[:, k], :3].astype(np.float64) for k in range(3)); e1, e2 = b - a, c - a; p = np.cross(d, e2); det = (e1 * p).sum(1); ok = np.abs(det) > 1e-12; inv = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o - a; u = (s * p).sum(1) * inv; q = np.cross(s, e1); w = (d * q).sum(1) * inv; t = (e2 * q).sum(1) * inv
    h = ok & (u >= -1e-5) & (w >= -1e-5) & (u + w <= 1.00001) & (t > 1e-4) & (t < tmax)
    if not h.any(): return None
    i = np.where(h)[0][t[h].argmin()]; x = v[ix[i, 0]] * (1 - u[i] - w[i]) + v[ix[i, 1]] * u[i] + v[ix[i, 2]] * w[i]; n = np.cross(e1[i], e2[i]); n /= np.linalg.norm(n); n = -n if n @ d > 0 else n; return o + d * t[i], n, x[12:14]
im = Image.new('RGBA', (W, W), (255, 255, 255, 0)); D = ImageDraw.Draw(im); f = lambda s, n='ExtraBold': ImageFont.truetype(f'{F}/NanumGothic-{n}.ttf', s)
def ctext(x, y, s, sz, col, n='ExtraBold'): D.text((x, y), s, font=f(sz, n), fill=col, anchor='mm')
# headrest print 512x224
D.rectangle((0, 0, 511, 223), fill=(18, 58, 120, 0)); ctext(256, 78, '우등고속', 96, (20, 52, 112, 235)); D.rectangle((92, 142, 420, 149), fill=(196, 38, 40, 235)); ctext(256, 186, 'EXPRESS BUS', 40, (20, 52, 112, 220), 'Bold')
# emergency exit 512x160
D.rounded_rectangle((516, 4, 1019, 155), 18, fill=(206, 22, 26, 255), outline=(255, 255, 255, 255), width=6); ctext(768, 58, '비상탈출구', 72, (255, 255, 255, 255)); ctext(768, 118, 'EMERGENCY EXIT', 38, (255, 255, 255, 255), 'Bold')
# belt notice 512x224
D.rounded_rectangle((516, 164, 1019, 379), 14, fill=(250, 250, 248, 255), outline=(20, 60, 130, 255), width=8); ctext(768, 232, '전 좌석 안전벨트 착용', 47, (20, 60, 130, 255)); ctext(768, 292, '주행 중 자리에서 일어나지 마십시오', 28, (40, 40, 40, 255), 'Bold'); ctext(768, 336, '금연  ·  비상시 창문을 깨고 탈출', 27, (190, 25, 25, 255), 'Bold')
# hammer 256x128
D.rounded_rectangle((4, 260, 251, 379), 12, fill=(255, 255, 255, 255), outline=(206, 22, 26, 255), width=7); ctext(128, 302, '비상망치', 46, (206, 22, 26, 255)); ctext(128, 350, '유리를 깨십시오', 25, (30, 30, 30, 255), 'Bold')
for i in range(28):
    x, y = i % 8 * 128, 512 + i // 8 * 64; D.rounded_rectangle((x + 3, y + 3, x + 124, y + 60), 10, fill=(28, 32, 40, 255)); ctext(x + 40, y + 32, str(i + 1), 40, (255, 255, 255, 255)); ctext(x + 90, y + 32, '창측' if (i % 3 != 1 and i < 24) or i in (24, 27) else '통로', 24, (255, 208, 90, 255), 'Bold')
im.save(T); V = []; I = []
def patch(m, c, ux, uy, d, w, h, box, off=(0, 0, 0), uvf=None, n=(8, 4), lift=.0012):  # project a w x h rectangle centred at c along d
    c, ux, uy, d = (np.array(q, float) for q in (c, ux, uy, d)); g = {}; x0, y0, x1, y1 = (q / W for q in box); miss = 0
    for j in range(n[1] + 1):
        for i in range(n[0] + 1):
            r = cast(m, c + ux * (i / n[0] - .5) * w + uy * (.5 - j / n[1]) * h, d)
            if r is None: miss += 1; continue
            p, nn, l = r; l = uvf(l) if uvf else l; g[i, j] = len(V); V.append([*(p + nn * lift + off), *nn, 1, 0, 0, 1, x0 + (x1 - x0) * i / n[0], y0 + (y1 - y0) * j / n[1], *l, 1, 1, 1, 1])
    for j in range(n[1]):
        for i in range(n[0]):
            q = [g.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            if None in q or max(np.linalg.norm(np.array(V[a][:3]) - np.array(V[b][:3])) for a in q for b in q) > .06 + 1.6 * max(w / n[0], h / n[1]): continue
            I.append([q[0], q[1], q[2]]); I.append([q[0], q[2], q[3]])
    return miss
seats = [s for k in range(8) for s in ((-.870, 3.15 - .985 * k), (-.300, 3.15 - .985 * k), (.845, 3.15 - .985 * k))] + [(-.870, -4.62), (-.300, -4.62), (.275, -4.62), (.850, -4.62)]
lr = load('seat_lr0'); sh = load('shell')
for i, (x, y) in enumerate(seats):
    X, Y = i % 6, i // 6; cell = lambda l: (l[0] * .985 / 6 + (X + .0075) / 6, l[1] * .985 / 5 + 1 - (Y + .0075 + .985) / 5)
    if y > -4.6: patch(lr, (0, 2.503, .8), (1, 0, 0), (0, 1, 0), (0, 0, -1), .165, .072, (0, 0, 512, 224), (x, 0, -y), cell)
    r = cast(sh, np.array([x * 1.0, 2.9, -y - .02]), np.array([0, 1., 0])); s = -1 if x < 0 else 1
    print(i + 1, None if r is None else np.round(r[0], 3), end=' ') if i % 9 == 0 else None
    b = i % 8 * 128, 512 + i // 8 * 64; patch(sh, (x, 2.75, -y - .02), (1, 0, 0), (0, 0, -1), (0, 1, 0), .10, .05, (*b, b[0] + 128, b[1] + 64), n=(2, 1))
PIL = [4.15, 2.62, 1.09, -.44, -1.97, -3.50, -5.03]
def flat(c, ux, uy, nn, w, h, box, l):
    b = len(V); x0, y0, x1, y1 = (q / W for q in box); c, ux, uy = (np.array(q, float) for q in (c, ux, uy))
    for a, q in ((-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5)): V.append([*(c + ux * a * w + uy * q * h), *nn, 1, 0, 0, 1, x0 if a < 0 else x1, y0 if q > 0 else y1, *l, 1, 1, 1, 1])
    I.extend([[b, b + 1, b + 2], [b, b + 2, b + 3]])
for k in (-1, 1):
    for w in range(6):
        ym = (PIL[w] + PIL[w + 1]) / 2; l = cast(sh, np.array([0, 1.32 + .56, -ym]), np.array([float(k), 0, 0])); l = l[2] if l else (0, 0)
        if w in (1, 4): flat((k * 1.2245, 1.32 + 1.475, -ym), (0, 0, k), (0, 1, 0), (-k, 0, 0), .30, .094, (512, 0, 1024, 160), l)
for x, z in ((-.62, 1.47), (.62, 1.47)): r = cast(sh, np.array([x, 1.32 + z, -2.6]), np.array([0, 0, -1.])); print('front', None if r is None else np.round(r[0], 2)); patch(sh, (x, 1.32 + z, -2.6), (1, 0, 0), (0, 1, 0), (0, 0, -1), .34, .15, (512, 160, 1024, 384), n=(2, 1))
V = np.array(V, np.float32); I = np.array(I, np.int32)
# clockwise front faces (Godot)
a, b, c = (V[I[:, k], :3] for k in range(3)); fl = (np.cross(b - a, c - a) * V[I[:, 0], 3:6]).sum(1) > 0; I[fl] = I[fl][:, ::-1]
with open(f'{O}/decals.kmsh', 'wb') as w: np.array([len(V), I.size, V.shape[1], 0], np.int32).tofile(w); V.tofile(w); I.tofile(w)
print('\ndecals', len(V), len(I))
