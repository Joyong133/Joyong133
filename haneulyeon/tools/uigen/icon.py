"""Launcher icon: Hani in front of the cloud sea, a shield kite behind her.   icon.py <bust.png> <game/assets/icon dir>
The bust comes from game/dev/portrait.tscn (-- bust.png hani 1024 23 1)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

N = 1024
SS = 2                                                  # painted twice as large, then reduced


def mix(a, b, t): return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def sky():
    y, x = np.mgrid[0:N, 0:N] / N
    top, mid, low = (28, 92, 196), (84, 178, 236), (214, 240, 246)
    c = np.where((y < .55)[..., None], mix(top, mid, step(0, .55, y)[..., None]), mix(mid, low, step(.55, 1, y)[..., None]))
    a = np.arctan2(y - .30, x - .70); r = np.hypot(y - .30, x - .70)
    ray = (.5 + .5 * np.sin(a * 13 + 1.1)) ** 3 * step(.95, .10, r) * .20 + np.exp(-(r / .30) ** 2) * .30
    c = c + (np.array((255, 250, 225)) - c) * ray[..., None]
    return Image.fromarray(c.clip(0, 255).astype(np.uint8)).convert('RGBA')


def clouds(im, puffs, light, dark):
    """round puffs, lit from above right, painted back to front"""
    big = Image.new('RGBA', (N * SS, N * SS)); y, x = np.mgrid[0:N * SS, 0:N * SS] / (N * SS)
    out = np.zeros((N * SS, N * SS, 4)); out[..., :3] = light
    for px, py, r in puffs:
        d = np.hypot(x - px, y - py) / r; m = d < 1
        k = step(-.35, .45, ((x - px) * .45 - (y - py)) / r + .15)
        out[m, :3] = (np.asarray(dark, float) * (1 - k[..., None]) + np.asarray(light, float) * k[..., None])[m]; out[m, 3] = 255
    big = Image.fromarray(out.astype(np.uint8), 'RGBA').resize((N, N), Image.LANCZOS)
    im.alpha_composite(big)


def kite():
    """방패연: a shield kite with the round hole, five colours"""
    w, h = 700, 900; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); m = 40
    d.rounded_rectangle((m, m, w - m, h - m), 10, fill=(250, 246, 232, 255), outline=(70, 46, 36, 255), width=10)
    d.pieslice((m + 40, m - 190, w - m - 40, m + 250), 0, 180, fill=(63, 174, 134, 255), outline=(70, 46, 36, 255), width=6)
    q = h - m - 5
    for i, c in enumerate(((226, 73, 47), (58, 102, 196), (242, 194, 60))):
        x0 = m + 5 + (w - 2 * m - 10) * i / 3; d.rectangle((x0, q - 170, x0 + (w - 2 * m - 10) / 3, q), fill=c + (255,))
    d.line((m, q - 170, w - m, q - 170), fill=(70, 46, 36, 255), width=6)
    cx, cy, r = w // 2, h // 2 - 10, 118
    d.ellipse((cx - r - 46, cy - r - 46, cx + r + 46, cy + r + 46), fill=(226, 73, 47, 255), outline=(70, 46, 36, 255), width=6)
    for a, b in (((m, m), (w - m, h - m)), ((w - m, m), (m, h - m)), ((cx, m), (cx, h - m)), ((m, cy), (w - m, cy))): d.line((a, b), fill=(150, 110, 80, 255), width=7)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(0, 0, 0, 0), outline=(70, 46, 36, 255), width=8)
    return im


def scene(bust, size, up=0.0):
    im = sky()
    clouds(im, [(.05, .70, .13), (.20, .74, .11), (.33, .79, .10), (.86, .73, .13), (1.0, .68, .15), (.70, .80, .10)], (238, 246, 252), (176, 204, 236))
    k = kite().rotate(-17, Image.BICUBIC, expand=True); k = k.resize((int(k.width * .50), int(k.height * .50)), Image.LANCZOS)
    sh = Image.new('RGBA', im.size); sh.paste((20, 50, 110, 90), (N - k.width - 8, 26 + int(up * N)), k); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    im.alpha_composite(k, (N - k.width - 18, 8 + int(up * N)))
    d = ImageDraw.Draw(im); d.line([(N - 260 + t * -2.3 - (t / 9.) ** 2 * .6, 420 + up * N + t * 6) for t in range(0, 60)], fill=(250, 246, 232, 200), width=4)
    if bust is not None: person(im, bust, size, up)
    clouds(im, [(.02, 1.02, .16), (.20, 1.06, .15), (.80, 1.06, .15), (.98, 1.01, .17), (.38, 1.10, .14), (.62, 1.10, .14)], (255, 255, 252), (188, 212, 240))
    return im


def person(im, bust, size, up=0.0, x=-.045):
    b = bust.resize((int(N * size),) * 2, Image.LANCZOS); o = (int(N * (.5 + x) - b.width / 2), int(N * (1.0 + up * .2) - b.height))
    a = b.getchannel('A'); g = Image.new('RGBA', im.size); g.paste((255, 255, 255, 255), o, a.filter(ImageFilter.MaxFilter(9))); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(2)))
    im.alpha_composite(b, (max(o[0], 0), max(o[1], 0)), (max(-o[0], 0), max(-o[1], 0)))


def frame(im):
    """rounded corners with a gold rim"""
    m = Image.new('L', (N * 2,) * 2); ImageDraw.Draw(m).rounded_rectangle((8, 8, 2 * N - 8, 2 * N - 8), 380, fill=255); m = m.resize((N, N), Image.LANCZOS)
    rim = Image.new('RGBA', (N * 2,) * 2); d = ImageDraw.Draw(rim)
    d.rounded_rectangle((10, 10, 2 * N - 10, 2 * N - 10), 378, outline=(150, 96, 30, 255), width=58); d.rounded_rectangle((16, 16, 2 * N - 16, 2 * N - 16), 372, outline=(250, 214, 120, 255), width=34)
    im = im.copy(); im.alpha_composite(rim.resize((N, N), Image.LANCZOS)); im.putalpha(m); return im


if __name__ == '__main__':
    b = Image.open(sys.argv[1]).convert('RGBA'); o = sys.argv[2]
    full = frame(scene(b, .98)); full.resize((512, 512), Image.LANCZOS).save(o + '/icon.png'); full.resize((192, 192), Image.LANCZOS).save(o + '/icon_192.png')
    scene(None, 1).convert('RGB').resize((432, 432), Image.LANCZOS).save(o + '/icon_back.png')
    f = Image.new('RGBA', (N, N)); person(f, b, .74, 0.0); f.resize((432, 432), Image.LANCZOS).save(o + '/icon_front.png')
