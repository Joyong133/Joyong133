"""32-layer facade/material array painted as height fields -> albedo+AO, normal, glass mask.  usage: facades.py <assets> <fonts> <app/tex> <preview.jpg>"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
A, F, O = sys.argv[1:4]; R = 1024; rng = np.random.default_rng(7)
def lin(a): a = np.asarray(a, np.float32); return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
def ph(n, s=R, lum=None, sat=1.):
    a = lin(np.asarray(Image.open(f'{A}/tex/{n}_d.jpg').convert('RGB').resize((s, s), Image.LANCZOS)) / 255.)
    l = a @ [.3, .6, .1]; g = l[..., None]; a = g + (a - g) * sat
    return a if lum is None else a / gaussian_filter(l, s / 6, mode='wrap')[..., None] * lum
class C:
    """canvas in metres, y up"""
    def __init__(s, w, h, base, tex=None, amt=.5):
        s.w, s.h = w, h; s.a = np.ones((R, R, 3), np.float32) * np.array(base, np.float32); s.z = np.zeros((R, R), np.float32); s.g = np.zeros((R, R), np.float32)
        if tex is not None:
            t = ph(tex); l = t @ [.3, .6, .1]; s.a *= (1 - amt + amt * l / gaussian_filter(l, 80, mode='wrap'))[..., None]
    def box(s, x0, y0, x1, y1): return int(round(R - y1 / s.h * R)), int(round(R - y0 / s.h * R)), int(round(x0 / s.w * R)), int(round(x1 / s.w * R))
    def r(s, x0, y0, x1, y1, c=None, z=None, g=None, add=False):
        a, b, l, q = s.box(x0, y0, x1, y1); a = max(a, 0); l = max(l, 0)
        if b <= a: b = a + 1
        if q <= l: q = l + 1
        if c is not None: s.a[a:b, l:q] = c
        if z is not None: s.z[a:b, l:q] = z + (s.z[a:b, l:q] if add else 0)
        if g is not None: s.g[a:b, l:q] = g
    def win(s, x0, y0, x1, y1, panes=2, frame=(.72, .72, .70), fw=.06, depth=-.14, split=None, curtain=None, sill=True, glass=(.045, .062, .066), rail=False):
        s.r(x0, y0, x1, y1, np.array(frame), depth + .05, 0)
        w = (x1 - x0) / panes
        for i in range(panes):
            for (b, t) in ([(y0, y1)] if split is None else [(y0, y0 + split), (y0 + split, y1)]):
                gx0, gx1, gy0, gy1 = x0 + i * w + fw * .7, x0 + (i + 1) * w - fw * .7, b + fw, t - fw; dz = depth - (.03 if i % 2 else 0); a, bb, l, q = s.box(gx0, gy0, gx1, gy1)
                if bb <= a or q <= l: continue
                yy = np.linspace(1, 0, bb - a)[:, None, None]; col = np.array(glass) * (.7 + .8 * yy)
                k = rng.random() if curtain is None else curtain
                if k < .45:
                    cw = rng.uniform(.25, 1.); xs = np.linspace(0, 1, q - l)[None, :, None]; fold = .82 + .18 * np.sin(xs * (gx1 - gx0) * 55); cc = [np.array([.42, .40, .35]), np.array([.30, .31, .32]), np.array([.36, .30, .24]), np.array([.48, .48, .47])][rng.integers(4)] * rng.uniform(.5, 1); m = (xs < cw) if rng.random() < .5 else (xs > 1 - cw); col = np.where(m, cc * fold * (.55 + .45 * yy), col)
                s.a[a:bb, l:q] = col; s.z[a:bb, l:q] = dz; s.g[a:bb, l:q] = 1
        if sill: s.r(x0 - .06, y0 - .09, x1 + .06, y0, np.array([.55, .54, .52]), .07, 0)
        if rail:
            s.r(x0 - .02, y0 + .02, x1 + .02, y0 + .06, np.array([.6, .6, .6]), .1, 0); s.r(x0 - .02, y0 + .82, x1 + .02, y0 + .87, np.array([.6, .6, .6]), .1, 0)
            for x in np.arange(x0, x1, .13): s.r(x, y0 + .05, x + .022, y0 + .85, np.array([.58, .58, .58]), .1, 0)
    def ac(s, x, y):
        s.r(x, y, x + .82, y + .62, np.array([.66, .66, .63]), .32, 0); a, b, l, q = s.box(x + .06, y + .06, x + .56, y + .56); yy, xx = np.mgrid[0:b - a, 0:q - l]; d = np.hypot((yy / (b - a) - .5), (xx / (q - l) - .5)); m = d < .48; s.a[a:b, l:q][m] = (.12 + .1 * (np.sin(d * 90) > 0))[m][:, None]; s.r(x - .1, y - .05, x + .92, y, np.array([.5, .5, .5]), .3, 0)
    def noise(s, amt=.12, sc=40, streak=.12):
        n = gaussian_filter(rng.standard_normal((R, R)), sc, mode='wrap'); n /= n.std(); k = gaussian_filter(rng.standard_normal((R, R)), (90, 2.2), mode='wrap'); k /= k.std(); s.a *= np.clip(1 + amt * .35 * n + streak * .35 * np.minimum(k, 0), .4, 1.4)[..., None] * (1 - s.g[..., None]) + s.g[..., None]
    def out(s, ao=1., nk=1.):
        pp = R / max(s.w, s.h); z = s.z; o = np.ones((R, R), np.float32)
        for sg, k in ((.05, .9), (.18, .9), (.5, .5)):
            d = gaussian_filter(z, sg * pp, mode='wrap') - z; o -= np.clip(d / sg * .32, 0, .42) * k * ao
        sh = np.roll(z, int(.10 * pp), 0); o -= np.clip((sh - z) * 1.1, 0, .22) * ao; o = np.clip(o, .25, 1)
        zz = gaussian_filter(z, .8, mode='wrap'); gx = (np.roll(zz, -1, 1) - np.roll(zz, 1, 1)) * pp * .5; gy = (np.roll(zz, -1, 0) - np.roll(zz, 1, 0)) * pp * .5; n = np.stack([-gx * nk * .5, gy * nk * .5, np.ones_like(gx)], 2); n[..., :2] = np.clip(n[..., :2], -1.2, 1.2); n /= np.linalg.norm(n, axis=2, keepdims=True)
        al = s.a * o[..., None]; x = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, s.g], 2); return half(al), half(x)
def half(a): return a.reshape(512, 2, 512, 2, -1).mean((1, 3))
def flat(a, nk=0, g=0, hsrc=None):
    c = C(4, 4, (1, 1, 1)); c.a = np.asarray(a, np.float32); c.g[:] = g
    if hsrc is not None: c.z = hsrc
    return c.out(ao=0 if hsrc is None else .8, nk=nk or 1)
L = {}
def apt(front):
    c = C(12, 11.2, (.74, .73, .71), 'painted_plaster_wall', .5); fr = (.20, .21, .22)
    for f in range(4):
        y = f * 2.8; c.r(0, y - .06, 12, y + .05, np.array([.62, .61, .60]), .03)
        if front:
            c.r(.25, y + .10, 5.05, y + 2.62, np.array([.60, .60, .59]), -.03); c.win(.35, y + .18, 4.95, y + 2.52, 4, fr, .055, -.16, split=.95, sill=False); c.r(.35, y + 1.08, 4.95, y + 1.12, np.array([.62, .62, .62]), -.04)
            c.win(5.75, y + .75, 8.25, y + 2.42, 2, fr, .055, -.14, split=.45); c.win(9.0, y + .75, 11.4, y + 2.42, 2, fr, .055, -.14, split=.45)
            if rng.random() < .8: c.r(5.75, y + .15, 6.75, y + .62, np.array([.50, .50, .49]), -.05); [c.r(5.78, y + .18 + k * .07, 6.72, y + .20 + k * .07, np.array([.3, .3, .3]), -.08) for k in range(6)]
        else:
            c.win(1.0, y + 1.0, 2.7, y + 2.3, 2, fr, .05, -.13); c.win(4.0, y + 1.25, 4.8, y + 2.2, 1, fr, .05, -.13); c.win(6.2, y + .9, 8.4, y + 2.35, 2, fr, .05, -.13, split=.4); c.win(9.8, y + 1.0, 11.2, y + 2.3, 2, fr, .05, -.13)
    if front:
        for x in (5.38, 8.62, 11.74): c.r(x - .11, 0, x + .11, 11.2, np.array([.56, .55, .54]), .05)
    else:
        for x in (3.3, 5.5, 9.1): c.r(x, 0, x + .07, 11.2, np.array([.70, .62, .30]) if x == 5.5 else np.array([.62, .62, .60]), .09)
    c.noise(.10, 60, .14); return c.out()
L[0], L[1] = apt(True), apt(False)
def villa(brick):
    c = C(9, 8.7, (.62, .60, .56), 'painted_plaster_wall', .6)
    if brick:
        t = ph('brick_wall_001'); l = t @ [.3, .6, .1]; bw, bh = .21, .07; yy, xx = np.mgrid[0:R, 0:R]; my = (R - yy) / R * 8.7; mx = xx / R * 9; row = np.floor(my / .0725); u = mx + (row % 2) * .1; k = np.floor(u / (9 / 43)); mort = ((my % .0725) < .010) | ((u % (9 / 43)) < .010); h = np.modf(np.sin(row * 127.1 + k * 311.7) * 43758.5453)[0]; b = np.array([.30, .105, .065]) * (1 + .35 * h[..., None]); b[..., 0] *= 1 + .1 * np.sin(h * 40); c.a = np.where(mort[..., None], np.array([.33, .30, .27]), b).astype(np.float32); c.z = np.where(mort, -.012, 0).astype(np.float32)
    for f in range(3):
        y = f * 2.9; c.r(0, y - .10, 9, y + .10, np.array([.60, .58, .55]), .04); fr = (.70, .71, .71) if brick else (.35, .28, .22)
        c.win(.7, y + .95, 2.6, y + 2.4, 2, fr, .06, -.12, rail=rng.random() < .5); c.win(3.6, y + 1.35, 4.4, y + 2.2, 1, fr, .05, -.12, glass=(.10, .12, .125)); c.win(5.4, y + .85, 8.1, y + 2.42, 2, fr, .06, -.12, split=.4, rail=rng.random() < .6)
        if rng.random() < .75: c.ac(2.75, y + .25)
    c.r(4.75, 0, 4.82, 8.7, np.array([.68, .60, .25]), .1); c.r(8.55, 0, 8.65, 8.7, np.array([.55, .55, .54]), .1); c.noise(.16, 50, .30); return c.out()
L[2], L[3] = villa(True), villa(False)
def offg():
    c = C(12, 14.8, (.10, .13, .15))
    for f in range(4):
        y = f * 3.7
        for i in range(8):
            x = i * 1.5; v = rng.uniform(.75, 1.25); c.r(x + .03, y + .95, x + 1.47, y + 3.65, np.array([.040, .062, .072]) * v, -.02, 1); c.r(x + .03, y + .05, x + 1.47, y + .90, np.array([.075, .105, .118]) * v, -.02, .8)
            if rng.random() < .35: h = rng.uniform(.4, 1.8); c.r(x + .06, y + 3.6 - h, x + 1.44, y + 3.6, np.array([.24, .25, .25]), -.02, .85)
        c.r(0, y + .88, 12, y + .96, np.array([.42, .44, .46]), .05, .2)
        c.r(0, y - .03, 12, y + .05, np.array([.42, .44, .46]), .05, .2)
    for i in range(9): c.r(i * 1.5 - .035, 0, i * 1.5 + .035, 14.8, np.array([.45, .47, .49]), .10, .2)
    return c.out(ao=.6)
L[4] = offg()
def offs(comm):
    c = C(12, 10.5, (.56, .53, .48) if not comm else (.60, .58, .55), 'brushed_concrete' if not comm else 'painted_plaster_wall', .5); ft = lambda s: ImageFont.truetype(f'{F}/{["BlackHanSans-Regular", "DoHyeon-Regular", "NanumGothic-ExtraBold", "Jua-Regular"][rng.integers(4)]}.ttf', s)
    if not comm:
        for x in np.arange(0, 12, .9): c.r(x - .006, 0, x + .006, 10.5, np.array([.25, .24, .22]), -.012)
        for y in np.arange(0, 10.5, .7): c.r(0, y - .006, 12, y + .006, np.array([.25, .24, .22]), -.012)
    W = ['학원', '치과', '한의원', '노래연습장', '당구장', '태권도', '피아노', '부동산', '미용실', '스터디카페', '내과의원', '영어교습소', '정형외과', '세무회계', '필라테스', '독서실', '안과', '호프', '식당', '찜닭', '헬스', '법률사무소', '수학전문', '미술학원']; rng.shuffle(W); wi = 0
    pal = [((.62, .05, .04), (1, 1, 1)), ((.03, .12, .42), (1, 1, 1)), ((.86, .86, .84), (.05, .12, .45)), ((.86, .86, .84), (.6, .04, .04)), ((.02, .28, .12), (1, 1, 1)), ((.85, .55, .03), (.08, .05, .02)), ((.03, .03, .035), (1, .85, .4)), ((.80, .30, .03), (1, 1, 1))]
    for f in range(3):
        y = f * 3.5
        for (x0, x1) in ((.5, 3.7), (4.4, 7.6), (8.3, 11.5)):
            c.win(x0, y + .95, x1, y + 2.55 if comm else y + 2.75, 3, (.42, .43, .44) if comm else (.18, .18, .19), .06, -.16, split=.45 if comm else None, curtain=.2 if comm and rng.random() < .3 else None, sill=not comm)
            if comm:
                bg, fg = pal[rng.integers(len(pal))]; w = W[wi % len(W)]; wi += 1; c.r(x0 - .15, y + 2.68, x1 + .15, y + 3.38, np.array(bg), .16, 0); a, b, l, q = c.box(x0 - .1, y + 2.70, x1 + .1, y + 3.36); im = Image.new('L', (q - l, b - a), 0); d = ImageDraw.Draw(im); fnt = ft(int((b - a) * .82)); bb = d.textbbox((0, 0), w, font=fnt)
                if bb[2] - bb[0] > (q - l) * .92: fnt = ft(int((b - a) * .82 * (q - l) * .9 / (bb[2] - bb[0]))); bb = d.textbbox((0, 0), w, font=fnt)
                d.text((((q - l) - bb[2] - bb[0]) / 2, ((b - a) - bb[3] - bb[1]) / 2), w, 255, font=fnt); m = np.asarray(im)[..., None] / 255.; c.a[a:b, l:q] = c.a[a:b, l:q] * (1 - m) + np.array(fg) * m
                if rng.random() < .5: a, b, l, q = c.box(x0 + .15, y + 1.55, x1 - .15, y + 2.4); im = Image.new('L', (q - l, b - a), 0); d = ImageDraw.Draw(im); fnt = ft(int((b - a) * .5)); d.text((4, 4), w, 255, font=fnt); m = np.asarray(im)[..., None] / 255. * .8; cc = np.array(bg) if sum(bg) < 2 else np.array(fg); c.a[a:b, l:q] = c.a[a:b, l:q] * (1 - m) + cc * m; c.g[a:b, l:q] *= 1 - m[..., 0]
                if rng.random() < .5: c.ac(x1 - .9, y + .12)
    c.noise(.12, 60, .22 if comm else .12); return c.out()
L[5], L[6] = offs(False), offs(True)
def shop():
    c = C(16, 3.5, (.40, .39, .37), 'concrete_floor_01', .5); W = ['편의점', '약국', '부동산', '김밥천하', '커피', '치킨·호프', '세탁소', '정육식당', '미용실', '분식', '휴대폰', '철물점']; rng.shuffle(W)
    pal = [((.04, .30, .16), (1, 1, 1)), ((.70, .06, .04), (1, 1, 1)), ((.03, .14, .50), (1, 1, 1)), ((.88, .60, .05), (.1, .05, .02)), ((.85, .85, .83), (.62, .05, .05)), ((.05, .05, .05), (.95, .9, .8))]
    for i in range(4):
        x = i * 4 + .12; bg, fg = pal[(i * 2 + 1) % 6]; w = W[i]; c.r(x, .08, x + 3.76, 2.45, np.array([.30, .31, .32]), -.05); c.win(x + .1, .12, x + 2.7, 2.40, 2, (.28, .29, .30), .05, -.22, curtain=.99, sill=False, glass=(.10, .10, .095)); c.win(x + 2.75, .1, x + 3.66, 2.40, 1, (.30, .30, .31), .07, -.24, curtain=.99, sill=False, glass=(.09, .09, .085))
        for k in range(14): px = x + .25 + rng.random() * 2.2; py = .3 + rng.random() * 1.3; c.r(px, py, px + rng.uniform(.1, .35), py + rng.uniform(.08, .35), rng.random(3) * .45 + .03, None, .55)
        c.r(x - .05, 2.55, x + 3.81, 3.36, np.array(bg), .25, 0); a, b, l, q = c.box(x, 2.6, x + 3.76, 3.31); im = Image.new('L', (int((q - l)), int((b - a) * R / R)), 0); sy = (R / 3.5) / (R / 16); im = Image.new('L', (int((q - l) * sy), b - a), 0); d = ImageDraw.Draw(im); fnt = ImageFont.truetype(f'{F}/{["BlackHanSans-Regular", "DoHyeon-Regular", "Jua-Regular"][i % 3]}.ttf', int((b - a) * .86)); bb = d.textbbox((0, 0), w, font=fnt); d.text(((im.width - bb[2] - bb[0]) / 2, ((b - a) - bb[3] - bb[1]) / 2), w, 255, font=fnt); m = np.asarray(im.resize((q - l, b - a), Image.LANCZOS))[..., None] / 255.; c.a[a:b, l:q] = c.a[a:b, l:q] * (1 - m) + np.array(fg) * m
    return c.out(ao=.5, nk=.5)
L[7] = shop()
def fact():
    c = C(12, 6, (.66, .67, .68)); xs = np.arange(R) / R * 12; p = (xs / .25) % 1; prof = np.clip(np.abs(p - .5) * 6 - 1, 0, 1) * .035; c.z += prof[None]; c.a *= (1 - .10 * (prof / .035))[None, :, None]; c.r(0, 0, 12, .7, np.array([.42, .41, .39]), .05)
    for x in (.8, 8.4): c.win(x, 3.6, x + 2.8, 4.8, 3, (.55, .56, .57), .05, -.06, curtain=.9)
    c.r(4.1, 0, 7.9, 4.3, np.array([.35, .36, .37]), .06); a, b, l, q = c.box(4.25, 0, 7.75, 4.15); yy = np.arange(b - a)[:, None] / R * 6; c.a[a:b, l:q] = (np.array([.40, .44, .48]) * (.85 + .15 * np.sin(yy * 60))[..., None]); c.z[a:b, l:q] = -.12 + .012 * np.sin(yy * 60); c.r(1.4, 0, 2.4, 2.1, np.array([.34, .37, .40]), -.05); c.noise(.10, 70, .35); return c.out(nk=.8)
L[8] = fact()
def house():
    c = C(8, 3, (.74, .72, .66), 'painted_plaster_wall', .7); c.r(0, 0, 8, .45, np.array([.40, .38, .36]), .03); c.win(.8, .95, 2.8, 2.25, 2, (.62, .62, .60), .06, -.1); c.win(3.4, .1, 5.6, 2.3, 4, (.24, .17, .12), .06, -.12, split=.75, sill=False); c.win(6.4, 1.2, 7.4, 2.1, 1, (.6, .6, .6), .05, -.1); c.noise(.18, 60, .35); return c.out(ao=.8, nk=.7)
L[9] = house()
def school():
    c = C(12, 10.8, (.48, .23, .15)); yy, xx = np.mgrid[0:R, 0:R]; my = (R - yy) / R * 10.8; mx = xx / R * 12; row = np.floor(my / .09); u = mx + (row % 2) * .12; m = ((my % .09) < .012) | ((u % .24) < .012); c.a = np.where(m[..., None], np.array([.36, .34, .31]), c.a * (1 + .2 * np.modf(np.sin(row * 91.7 + np.floor(u / .24) * 47.3) * 4375.5)[0][..., None])).astype(np.float32)
    for f in range(3):
        y = f * 3.6; c.r(0, y - .2, 12, y + .55, np.array([.72, .70, .65]), .03)
        for x in (.4, 4.4, 8.4): c.win(x, y + .95, x + 3.2, y + 2.95, 4, (.74, .74, .73), .06, -.14, split=.6)
    c.noise(.1, 60, .15); return c.out()
L[10] = school()
def corr(period, depth, col, horiz=False, w=4.):
    c = C(w, w, col); t = np.arange(R) / R * w; p = (t / period) % 1; pr = np.clip(np.abs(p - .5) * 5 - .75, 0, 1) * depth; c.z += pr[:, None] if horiz else pr[None]; return c
c = C(4, 4, (1, 1, 1)); c.a = ph('brushed_concrete', lum=.42, sat=.7).astype(np.float32); [c.r(0, y - .008, 4, y + .008, z=-.012) for y in (0, 2)]; [c.r(x - .008, 0, x + .008, 4, z=-.012) for x in (0, 2)]; c.noise(.25, 70, .35); L[11] = c.out(); c = C(4, 4, (.46, .48, .50)); c.noise(.22, 18, .10); c.g[:] = .6; L[12] = c.out(ao=0)
c = C(4, 4, (.10, .235, .135)); t = ph('brushed_concrete'); l = t @ [.3, .6, .1]; c.a *= (l / gaussian_filter(l, 90, mode='wrap'))[..., None] ** .8; c.noise(.45, 70, 0); n = gaussian_filter(rng.standard_normal((R, R)), 14, mode='wrap'); n /= n.std(); c.a = np.where((n > 1.7)[..., None], np.array([.26, .27, .23]), c.a); L[13] = c.out(ao=0)
c = C(4, 4, (1, 1, 1)); c.a = ph('brushed_concrete', lum=.27, sat=.5).astype(np.float32); c.noise(.4, 60, 0); L[14] = c.out(ao=0)
c = C(4, 4, (.75, .75, .75)); yy, xx = np.mgrid[0:R, 0:R] / R * 4; rowh = 4 / 12; tw = 4 / 16; r_ = np.floor(yy / rowh); fy = (yy / rowh) % 1; fx = (xx / tw) % 1; c.z = (.045 * np.sin(fx * np.pi * 2) + .05 * fy).astype(np.float32); hh = np.modf(np.sin(r_ * 37.1 + np.floor(xx / tw) * 91.3) * 4758.5)[0]; c.a *= (.88 + .16 * hh)[..., None]; c.a *= np.clip(.45 + fy * 3, .45, 1)[..., None]; c.noise(.2, 50, .1); L[15] = c.out(nk=1.4)
c = corr(.25, .03, (.72, .72, .72)); c.noise(.12, 60, .3); L[16] = c.out(nk=1.2)
c = C(4, 4, (.62, .64, .60)); ty = (np.arange(R) / R * 4)
for k in range(8): c.r(0, k * .5, 4, k * .5 + .03, np.array([.38, .39, .37]), -.03)
a = (np.floor(ty / .05) % 2)[:, None]; m = ((ty % .5) > .06) & ((ty % .5) < .46); c.a = np.where((m[:, None] & (a > 0))[..., None], c.a * .42, c.a).astype(np.float32); c.z = np.where(m[:, None] & (a > 0), -.02, c.z).astype(np.float32); c.r(0, 0, .09, 4, np.array([.5, .51, .5]), .07); c.r(2, 0, 2.06, 4, np.array([.45, .46, .45]), .01); c.noise(.08, 60, .3); L[17] = c.out()
c = C(4, 4, (.60, .62, .63))
for x in np.arange(0, 4, .5): c.r(x, 0, x + .05, 4, np.array([.78, .79, .80]), .03)
c.noise(.3, 26, .3); c.g[:] = .35; L[18] = c.out(ao=.3)
c = C(4, 4, (.36, .35, .33), 'concrete_block_wall', .5)
for k in range(8):
    c.r(0, k * .5 - .012, 4, k * .5 + .012, np.array([.12, .12, .11]), -.04)
    for i in range(5): x = i + (k % 2) * .5; c.r(x - .012, k * .5, x + .012, k * .5 + .5, np.array([.12, .12, .11]), -.04)
c.noise(.35, 50, .4); L[19] = c.out(nk=1.3)
p = ph('painted_plaster_wall', lum=.78, sat=.4); c = C(4, 4, (1, 1, 1)); c.a = p.astype(np.float32); c.noise(.05, 80, .10); L[20] = c.out(ao=0)
L[21] = flat(np.ones((R, R, 3)) * .9); c = C(4, 4, (.8, .8, .8)); c.g[:] = .3; L[22] = c.out(ao=0); L[23] = flat(ph('square_brick_paving', lum=.30, sat=.6))
im = Image.new('L', (R, R), 0); d = ImageDraw.Draw(im); fnt = ImageFont.truetype(f'{F}/NanumGothic-ExtraBold.ttf', 430)
for k in range(10):
    t = Image.new('L', (205, 512), 0); q = ImageDraw.Draw(t); bb = q.textbbox((0, 0), str(k), font=fnt); g = Image.new('L', (bb[2] + 20, 520), 0); ImageDraw.Draw(g).text((10, (512 - bb[3] - bb[1]) / 2), str(k), 255, font=fnt); g = g.crop(g.getbbox()); g = g.resize((165, 420), Image.LANCZOS); im.paste(g, (int(k % 5 * 204.8) + 20, k // 5 * 512 + 46))
m = np.asarray(im)[..., None] / 255.; L[24] = flat(np.array([.78, .77, .75]) * (1 - m) + np.array([.05, .09, .16]) * m)
c = C(4, 4, (.70, .69, .64)); [c.r(0, y - .006, 4, y + .006, np.array([.4, .4, .38]), -.01) for y in np.arange(0, 4, .5)]; [c.r(x - .006, 0, x + .006, 4, np.array([.4, .4, .38]), -.01) for x in np.arange(0, 4, .5)]; c.noise(.1, 60, .3); c.g[:] = .12; L[25] = c.out()
L[26] = flat(ph('asphalt_02', lum=.10, sat=.4)); L[27] = flat(ph('laminate_floor_02', lum=.22)); L[28] = flat(ph('leafy_grass', lum=.085)); L[29] = flat(ph('farm_soil', lum=.12)); c = C(4, 4, (.03, .035, .04)); c.g[:] = 1; L[30] = c.out(ao=0); L[31] = flat(np.ones((R, R, 3)) * .5)
al = np.zeros((2048, 4096, 3), np.uint8); ax = np.zeros((2048, 4096, 3), np.uint8)
for k, (a, x) in L.items(): yy, xx = k // 8 * 512, k % 8 * 512; al[yy:yy + 512, xx:xx + 512] = np.round(srgb(a) * 255); ax[yy:yy + 512, xx:xx + 512] = np.round(np.clip(x, 0, 1) * 255)
Image.fromarray(al).save(f'{O}/world_alb.png'); Image.fromarray(ax).save(f'{O}/world_aux.png'); Image.fromarray(al).resize((2048, 1024), Image.LANCZOS).save(sys.argv[4], quality=90)
