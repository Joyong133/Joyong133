"""usage: icon.py <NanumGothic-ExtraBold.ttf> <out.png>   launcher icon (512 px)"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
K = 4; W = 512 * K; y = np.linspace(0, 1, W)[:, None]
def grad(stops): return np.stack([np.interp(y[:, 0], [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(3)], 1)[:, None].repeat(W, 1)
im = Image.fromarray(grad([(0, (18, 40, 92)), (.38, (86, 128, 196)), (.60, (255, 190, 120)), (.62, (60, 74, 58)), (1, (34, 44, 34))]).astype(np.uint8)).convert('RGB'); D = ImageDraw.Draw(im); s = lambda *a: [v * K for v in a]
x = np.linspace(0, 512, 200)
for amp, base, col in ((26, 292, (84, 96, 140)), (18, 312, (52, 72, 74))): D.polygon([(0, 330 * K)] + [(a * K, (base - amp * (np.sin(a / 47 + amp) * .6 + np.sin(a / 23 + 2 * amp) * .4)) * K) for a in x] + [(W, 330 * K)], fill=col)
D.polygon(s(214, 316, 298, 316, 560, 512, -48, 512), fill=(58, 60, 66)); D.polygon(s(100, 512, 118, 512, 236, 316, 233, 316), fill=(240, 240, 236)); D.polygon(s(412, 512, 394, 512, 276, 316, 279, 316), fill=(240, 240, 236))
sh = Image.new('L', (W, W)); ImageDraw.Draw(sh).ellipse(s(92, 420, 420, 476), fill=190); im.paste((14, 15, 18), (0, 0), sh.filter(ImageFilter.GaussianBlur(10 * K)))
R = lambda b, r, f: D.rounded_rectangle(s(*b), r * K, fill=f)
R((128, 400, 176, 452), 8, (16, 16, 18)); R((336, 400, 384, 452), 8, (16, 16, 18)); R((112, 104, 400, 428), 34, (176, 22, 30)); R((112, 330, 400, 428), 20, (150, 16, 24)); R((112, 336, 400, 344), 0, (236, 236, 232))
R((130, 150, 382, 312), 18, (16, 24, 34)); D.polygon(s(150, 312, 226, 150, 290, 150, 214, 312), fill=(38, 56, 78)); D.polygon(s(306, 150, 326, 150, 250, 312, 230, 312), fill=(32, 48, 68))
R((166, 112, 346, 143), 7, (10, 10, 12)); D.text((256 * K, 127 * K), '우등고속', font=ImageFont.truetype(sys.argv[1], 25 * K), fill=(255, 190, 60), anchor='mm')
for a in (126, 330): R((a, 356, a + 56, 386), 10, (30, 32, 38)); R((a + 6, 361, a + 50, 381), 8, (255, 246, 214))
R((206, 360, 306, 392), 6, (24, 25, 30)); R((224, 398, 288, 418), 3, (240, 196, 40)); R((86, 170, 106, 236), 8, (22, 24, 30)); R((406, 170, 426, 236), 8, (22, 24, 30)); R((98, 160, 124, 170), 4, (22, 24, 30)); R((388, 160, 414, 170), 4, (22, 24, 30))
im.resize((512, 512), Image.LANCZOS).save(sys.argv[2])
