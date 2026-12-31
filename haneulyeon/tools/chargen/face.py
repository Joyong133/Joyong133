"""Face: reshaping, painted eyes, brows, lashes and skin."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from mesh import nz, lerp, smooth, vnormals, spline
from paint import C, vnoise, fbm

HERE = os.path.dirname(os.path.abspath(__file__))


def load_tex(sex, name):
    d = os.path.join(HERE, 'base', 'tex_' + sex)
    f = [x for x in os.listdir(d) if name in x and not x.endswith(('_nml.png', '_out.png', '_spe.png'))]
    return np.asarray(Image.open(os.path.join(d, sorted(f)[0])).convert('RGBA'), np.float32) / 255


def iris(n, top, mid, low, pupil, rim, glow, style='round', star=0., seed=1, hl=(1, 1, 1)):
    """painted iris disc n x n RGBA, original design: lit crescent below, dark lid shadow above, radial fibres"""
    y, x = np.mgrid[0:n, 0:n]
    u, v = (x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1
    e = np.hypot(u, v * .98)
    top, mid, low, pupil, rim, glow, hl = map(C, (top, mid, low, pupil, rim, glow, hl))
    t = (v + 1) / 2
    col = lerp(top, mid, smooth(.12, .52, t)[..., None])
    col = lerp(col, low, smooth(.45, .93, t)[..., None])
    a = np.arctan2(u, v)
    fib = vnoise(a * 9 + 40, e * 2.2, seed) * .6 + vnoise(a * 24 + 90, e * 3, seed + 1) * .4
    col = lerp(col, glow, (smooth(.55, .92, fib) * smooth(.28, .5, e) * smooth(.98, .7, e) * (.25 + .55 * t))[..., None])
    col = lerp(col, col * .62, (smooth(.55, .85, 1 - fib) * smooth(.3, .6, e) * .5)[..., None])
    # inner glow crescent
    cr = smooth(.30, .0, np.abs(np.hypot(u, (v - .02)) - .66)) * smooth(.05, .75, v)
    col = lerp(col, glow, (cr * .75)[..., None])
    # pupil
    if style == 'slit':
        p = np.hypot(u / .16, (v + .02) / .46)
    elif style == 'ring':
        p = np.hypot(u, v + .02) / .27
    else:
        p = np.hypot(u / .27, (v + .02) / .33)
    col = lerp(col, pupil, smooth(1.12, .92, p)[..., None])
    if style == 'ring':
        col = lerp(col, glow, (smooth(.10, .03, np.abs(np.hypot(u, v + .02) - .43)) * .8)[..., None])
    if star:
        k = np.abs(((a / (2 * np.pi) * 8 + .5) % 1) - .5) * 2
        r8 = star * (.35 + .65 * (1 - k) ** 2.2)
        col = lerp(col, glow, (smooth(.03, -.01, e - r8) * .9)[..., None])
    # outer rim, thicker on top; lid shadow
    rw = .045 + .10 * smooth(.2, -1, v)
    col = lerp(col, rim, (smooth(1 - rw - .07, 1 - rw + .03, e) * .92)[..., None])
    col = col * lerp(1, .52, smooth(-.05, -.75, v))[..., None]
    # highlights
    def blob(cx, cy, rx, ry, k=1., rotd=0.):
        c, s = np.cos(np.radians(rotd)), np.sin(np.radians(rotd))
        du, dv = u - cx, v - cy
        q = np.hypot((du * c + dv * s) / rx, (dv * c - du * s) / ry)
        return smooth(1.08, .9, q) * k
    h = np.maximum(blob(-.36, -.42, .27, .20, 1, -18), blob(.40, .40, .12, .12, .92))
    h = np.maximum(h, blob(-.02, -.60, .09, .07, .75))
    h = np.maximum(h, blob(.12, .74, .32, .07, .35))
    col = lerp(col, hl, h[..., None])
    al = smooth(1.0, .955, e)
    return np.dstack([np.clip(col, 0, 1), al]).astype(np.float32)


def inner_corner(a, lash):
    """the strands at the inner corner of the eye close into one clean point; a is the alpha of a strip with both eyes"""
    a = a.copy()
    h, w = a.shape
    for half in (a[:, :w // 2], a[:, :w // 2 - 1:-1]):            # both views run towards the inner corner
        on = half > .5
        cols = np.where(on.any(0))[0]
        if not len(cols):
            continue
        tip = cols[-1]
        if lash:                                                  # short lashes that fade out before the corner
            n = int(.115 * w)
            base = np.where(on[:, tip - n])[0].max()
            for x in range(tip - n, tip + 1):
                k = 1 - (x - tip + n) / n
                half[:int(base - base * .62 * smooth(0, 1, k)), x] = 0
            half[:, tip - int(.052 * w):] = 0
        else:
            n = int(.082 * w)
            top0 = np.where(on[:, tip - n])[0].min()
            ty = np.where(on[:, tip])[0].mean()
            for x in range(tip - n, half.shape[1]):
                k = np.clip((tip - x) / n, 0, 1)
                r = np.where(on[:, x])[0]
                lo = max(r.max() if len(r) else 0, ty) if x <= tip else -1
                y = np.arange(h)
                half[:, x] = np.clip(y - (ty + (top0 - ty) * k ** .75) + .5, 0, 1) * np.clip(lo - y + .5, 0, 1)
    return a


class Face:
    """assembles all face parts with a 2048x1024 atlas: left half skin, right half eyes/brows/lashes/mouth"""

    def __init__(self, base, cfg):
        self.b, self.cfg = base, cfg
        F = base.face
        self.keep = [k for k in F if not k.startswith(('EyeHighlight', 'EyeExtra'))]
        self.v0 = {k: F[k]['v'].copy() for k in F}
        self._shape()

    # ---- reshaping: smooth local scalings applied to every face part so layers stay aligned
    def warp(self, v):
        c = self.cfg
        v = v.copy()
        eyes = self.eye_c
        for sg in (-1, 1):
            e = eyes * [sg, 1, 1]
            d = v - e
            r = np.sqrt((d[:, 0] / .040)**2 + (d[:, 1] / .034)**2 + (d[:, 2] / .06)**2)
            w = smooth(1.7, .55, r)[:, None]
            dx, dy = d[:, :1], d[:, 1:2]
            tilt = np.radians(c.get('eye_tilt', 0.)) * sg
            nx = dx * c.get('eye_w', 1.) + dy * 0
            ny = dy * c.get('eye_h', 1.) + dx * np.tan(tilt)
            ny = ny + c.get('eye_up', 0.)
            nx = nx + c.get('eye_out', 0.) * sg
            v[:, :2] += w * (np.hstack([nx, ny]) - d[:, :2])
        ch = self.chin
        # jaw / chin / cheeks
        y = v[:, 1]
        k = smooth(ch[1] + .062, ch[1] + .004, y) * smooth(.05, -.02, v[:, 2] - ch[2] - .05)
        v[:, 0] *= 1 + (c.get('jaw', 1.) - 1) * k
        k2 = smooth(ch[1] + .030, ch[1], y) * smooth(.035, .0, np.abs(v[:, 0])) * smooth(.06, .0, v[:, 2] - ch[2])
        v[:, 1] += c.get('chin', 0.) * k2
        k3 = np.exp(-((y - ch[1] - .042) / .020)**2) * smooth(.02, .07, np.abs(v[:, 0]))
        v[:, 0] *= 1 + (c.get('cheek', 1.) - 1) * k3
        return v

    def _shape(self):
        F = self.b.face
        ir = F['EyeIris_EYE']['v']
        L = ir[ir[:, 0] > 0]
        self.eye_c = (L.min(0) + L.max(0)) / 2
        fs = np.vstack([F[k]['v'] for k in F if k.startswith('Face_SKIN')])
        front = fs[np.abs(fs[:, 0]) < .004]
        lo = front[front[:, 2] < front[:, 2].min() + .05]
        self.chin = lo[np.argmin(lo[:, 1])]
        self.parts = {}
        for k in self.keep:
            p = F[k]
            if k.startswith('FaceMouth'):                         # lower teeth only ever show as a white rim: leave them out
                u = p['uv'][p['f']].mean(1)
                p = dict(p, f=p['f'][~((u[:, 0] < .36) & (u[:, 1] > .25) & (u[:, 1] < .5))])
            v = self.warp(p['v'])
            mo = {m: self.warp(p['v'] + d) - v for m, d in p['morph'].items()}
            self.parts[k] = dict(v=v, f=p['f'], uv=p['uv'].copy(), W=p['W'], morph=mo, n=p['n'])

    def _iris_fit(self, i):
        """centre, radii and quadric depth of the original iris surface (0 = left/-X eye)"""
        v = self.parts['EyeIris_EYE']['v']
        v = v[v[:, 0] < 0] if i == 0 else v[v[:, 0] > 0]
        lo, hi = v.min(0), v.max(0)
        c, r = (lo + hi) / 2, (hi - lo)[:2] / 2
        d = (v[:, :2] - c[:2]) / r
        A = np.c_[np.ones(len(d)), d, d ** 2]
        co = np.linalg.lstsq(A, v[:, 2], rcond=None)[0]
        co[3:] = np.maximum(co[3:], 0) * .6
        co[0] = np.max(v[:, 2] - A[:, 1:] @ co[1:]) * .3 + np.mean(v[:, 2] - A[:, 1:] @ co[1:]) * .7
        return c, r, co

    @staticmethod
    def _iris_z(fit, xy):
        d = (xy - fit[0][:2]) / fit[1]
        return np.c_[np.ones(len(d)), d, d ** 2] @ fit[2]

    def build(self, rig, iris_img, skin_fn=None):
        """returns merged arrays and the atlas"""
        c, sex = self.cfg, self.b.sex
        A = np.zeros((1024, 2048, 4), np.float32)
        A[..., 3] = 1
        # ---- skin
        sk = load_tex(sex, 'Face_00.png')[..., :3]
        if sk.shape[0] != 1024:
            sk = np.asarray(Image.fromarray((sk * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS), np.float32) / 255
        sk = self.paint_skin(sk)
        if skin_fn:
            sk = skin_fn(sk)
        A[:, :1024, :3] = sk
        rects = {}
        # ---- iris: two 256 squares
        A[0:256, 1024:1536, 3] = 0
        for i in range(2):
            im = iris_img if iris_img.ndim == 3 else iris_img[i]
            im = np.asarray(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).resize((244, 244), Image.LANCZOS), np.float32) / 255
            A[0:256, 1024 + 256 * i:1280 + 256 * i, :3] = im[3, 122, :3]
            A[6:250, 1030 + 256 * i:1274 + 256 * i] = im
        # ---- white
        w = load_tex(sex, 'EyeWhite')
        w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).resize((512, 256), Image.LANCZOS), np.float32) / 255
        lum = w[..., :3].mean(-1, keepdims=True)
        lum = smooth(.55, .87, lum)
        w3 = lerp(C(c.get('white_sh', '#b9a3b4')), C('#fbf7f8'), lum)
        A[0:256, 1536:2048, :3] = w3
        # ---- mouth
        mo = load_tex(sex, 'FaceMouth')
        A[256:512, 1024:1280] = np.asarray(Image.fromarray((mo * 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS), np.float32) / 255
        A[256:512, 1024:1280, 3] = 1
        # ---- brow, lash, line strips
        def strip(name, y0, col, gain=1.6, gam=.8, tipcol=None):
            t = load_tex(sex, name)
            if 'Eyeline' in name:
                t[..., 3] = inner_corner(t[..., 3], False)
            im = Image.fromarray((t * 255).astype(np.uint8)).resize((1024, 256), Image.LANCZOS)
            t = np.asarray(im, np.float32) / 255
            a = np.clip(t[..., 3] ** gam * gain, 0, 1)
            if 'Brow' not in name:
                a = smooth(.30, .70, ndi.gaussian_filter(a, 2.2))
            cc = np.tile(C(col), (256, 1024, 1))
            if tipcol is not None:
                yy = np.linspace(0, 1, 256)[:, None, None]
                cc = lerp(cc, C(tipcol), smooth(.55, .1, yy) * .8)
            A[y0:y0 + 256, 1024:2048, :3] = cc
            A[y0:y0 + 256, 1024:2048, 3] = a
        strip('FaceBrow', 512, c['brow'], 2.4, .55)
        lash, line = load_tex(sex, 'FaceEyelash'), load_tex(sex, 'FaceEyeline')
        lash[..., 3], line[..., 3] = inner_corner(lash[..., 3], True), inner_corner(line[..., 3], False)

        def place(t, y0, h, col, gain, gam):
            im = Image.fromarray((t * 255).astype(np.uint8)).resize((768, h), Image.LANCZOS)
            t = np.asarray(im, np.float32) / 255
            A[y0:y0 + h, 1280:2048, :3] = C(col)
            a = np.clip(t[..., 3] ** gam * gain, 0, 1)
            A[y0:y0 + h, 1280:2048, 3] = smooth(.32, .68, ndi.gaussian_filter(a, 1.3))
        place(lash, 256, 128, c['lash'], 1.5, .8)
        place(line, 384, 128, c['lash'], 2.2, .55)
        # second line-art copy of eyeline at full res
        strip('FaceEyeline', 768, c['lash'], 2.0, .6)

        def ruv(uv, x, y, w, h):
            return np.stack([(x + uv[:, 0] * w) / 2048, (y + uv[:, 1] * h) / 1024], 1)
        out = dict(v=[], n=[], uv=[], f=[], W=[], c=[], morph={k: [] for k in next(iter(self.parts.values()))['morph']})
        o = 0
        order = [k for k in self.parts if k.startswith('Face_SKIN')] + ['EyeWhite_EYE', 'EyeIris_EYE', 'FaceMouth_FACE', 'FaceEyeline_FACE', 'FaceEyelash_FACE', 'FaceBrow_FACE']
        skin_v = np.vstack([self.parts[k]['v'] for k in order if k.startswith('Face_SKIN')])
        for k in order:
            p = self.parts[k]
            v, uv = p['v'].copy(), p['uv']
            outl = np.zeros(len(v))
            kind = 0.
            if k.startswith('Face_SKIN'):
                uv = ruv(uv, 0, 0, 1024, 1024)
                # soft spherical normals keep the toon terminator clean
                cc = np.array([0, self.eye_c[1] + .008, .012])
                sph = nz((v - cc) * [1.0, .62, 1.0])
                gn = p['n']
                ear = smooth(.088, .10, np.abs(v[:, 0]))[:, None]
                n = nz(lerp(nz(gn * .35 + sph * .65), gn, ear))
                outl = np.ones(len(v)) * .8
                near = np.min(np.stack([np.hypot(v[:, 0] - s * self.eye_c[0], v[:, 1] - self.eye_c[1]) for s in (-1, 1)]), 0)
                outl *= smooth(.03, .05, near)
                kind = .5
            elif k == 'EyeWhite_EYE':
                uv = ruv(uv, 1536, 0, 512, 256)
                for i, sel in enumerate((v[:, 0] < 0, v[:, 0] > 0)):
                    cc = (v[sel].min(0) + v[sel].max(0)) / 2
                    v[sel, :2] = cc[:2] + (v[sel, :2] - cc[:2]) * 1.10
                    # always behind the iris disc
                    fit = self._iris_fit(i)
                    d = np.clip((v[sel, :2] - fit[0][:2]) / fit[1], -1.6, 1.6)
                    zi = self._iris_z(fit, fit[0][:2] + d * fit[1])
                    v[sel, 2] = np.maximum(v[sel, 2] + .0012, zi + .0020)
                n = np.tile([0, .2, -1.], (len(v), 1))
                kind = 1.
            elif k == 'EyeIris_EYE':
                V, U, FF, WW, sur = [], [], [], [], []
                seg, rings = 32, (0., .5, .85, 1.04)
                for i in range(2):
                    fit = self._iris_fit(i)
                    pts = [np.zeros((1, 2))] + [r * np.stack([np.cos(t), np.sin(t)], 1) for r in rings[1:]
                                                for t in [np.arange(seg) / seg * 2 * np.pi]]
                    pts = np.concatenate(pts)
                    xy = fit[0][:2] + pts * fit[1] * c.get('iris_k', 1.)
                    z = self._iris_z(fit, xy)
                    fc = [[0, 1 + (j + 1) % seg, 1 + j] for j in range(seg)]
                    for r in range(len(rings) - 2):
                        o0, o1 = 1 + r * seg, 1 + (r + 1) * seg
                        for j in range(seg):
                            j2 = (j + 1) % seg
                            fc += [[o0 + j, o0 + j2, o1 + j], [o0 + j2, o1 + j2, o1 + j]]
                    fc = np.array(fc)
                    p3 = np.c_[xy, z]
                    nn = np.cross(p3[fc[0][1]] - p3[fc[0][0]], p3[fc[0][2]] - p3[fc[0][0]])
                    if nn[2] > 0:
                        fc = fc[:, ::-1]
                    base_o = sum(len(q) for q in V)
                    V.append(p3)
                    U.append(ruv(np.stack([.5 + pts[:, 0] * .5, .5 - pts[:, 1] * .5], 1), 1030 + 256 * i, 6, 244, 244))
                    FF.append(fc + base_o)
                    ws = p['W'][(p['v'][:, 0] < 0) if i == 0 else (p['v'][:, 0] > 0)][:1]
                    WW.append(np.repeat(ws, len(p3), 0))
                    dd = np.zeros_like(p3)
                    dd[:, :2] = -(xy - fit[0][:2]) * .16
                    sur.append(dd)
                v, uv = np.concatenate(V), np.concatenate(U)
                p = dict(v=v, f=np.concatenate(FF), W=np.concatenate(WW),
                         morph={m: (np.concatenate(sur) if m == 'surprised' else np.zeros_like(v)) for m in p['morph']})
                outl = np.zeros(len(v))
                n = np.tile([0, .2, -1.], (len(v), 1))
                kind = 1.
            elif k == 'FaceMouth_FACE':
                uv = ruv(uv, 1024, 256, 256, 256)
                n = np.tile([0, .2, -1.], (len(v), 1))
                kind = .75
            elif k == 'FaceBrow_FACE':
                uv = ruv(uv, 1024, 512, 1024, 256)
                n = np.tile([0, .2, -1.], (len(v), 1))
                kind = .9
            elif k == 'FaceEyelash_FACE':
                uv = ruv(uv, 1280, 256, 768, 128)
                n = np.tile([0, .2, -1.], (len(v), 1))
                kind = .9
            else:
                uv = ruv(uv, 1024, 768, 1024, 256)
                n = np.tile([0, .2, -1.], (len(v), 1))
                kind = .9
            out['v'].append(v)
            out['n'].append(n)
            out['uv'].append(uv)
            out['f'].append(p['f'] + o)
            out['W'].append(p['W'])
            out['c'].append(np.stack([np.ones(len(v)), outl, np.full(len(v), kind), np.ones(len(v))], 1))
            for m, d in p['morph'].items():
                out['morph'][m].append(d)
            o += len(v)
        r = {k: np.concatenate(out[k]) for k in ('v', 'n', 'uv', 'f', 'W', 'c')}
        r['morph'] = {m: np.concatenate(d) for m, d in out['morph'].items()}
        r['W'] = rig.pad(r['W'])
        self.skin_v = skin_v
        return r, A

    def _lines(self, out, age, tone, my):
        """the folds of an old face, drawn in metres on the front of the head and carried into the skin map"""
        from scipy.interpolate import LinearNDInterpolator
        V = np.vstack([self.parts[k]['v'] for k in self.parts if k.startswith('Face_SKIN')])
        U = np.vstack([self.parts[k]['uv'] for k in self.parts if k.startswith('Face_SKIN')])
        N = np.vstack([self.parts[k]['n'] for k in self.parts if k.startswith('Face_SKIN')])
        q = (N[:, 2] < -.05) & (np.abs(U[:, 0] - .5) < .42)
        to_uv = LinearNDInterpolator(V[q][:, :2], U[q])
        mid = q & (np.abs(V[:, 0]) < .003)
        ym = np.interp(-my, -U[mid][np.argsort(U[mid][:, 1])][::-1, 1], V[mid][np.argsort(U[mid][:, 1])][::-1, 1])      # height of the mouth line
        ex, ey = abs(self.eye_c[0]), self.eye_c[1]
        n = out.shape[0]
        acc = np.zeros((n, n))
        def stroke(pts, w, k):
            P = spline(np.array(pts, float), 60)
            t = np.linspace(0, 1, 60)
            uv = to_uv(P)
            for (u, v), a in zip(uv, np.sin(np.pi * np.clip(t * .92 + .04, 0, 1)) ** .6):
                if np.isnan(u):
                    continue
                x0, y0, r = u * n, v * n, 7
                i0, j0 = int(y0) - r, int(x0) - r
                yy, xx = np.mgrid[i0:i0 + 2 * r + 1, j0:j0 + 2 * r + 1]
                d = np.hypot(xx + .5 - x0, yy + .5 - y0)
                g = smooth(w * (.45 + .55 * a) + .9, w * (.45 + .55 * a) - .5, d) * k * (.35 + .65 * a)
                acc[i0:i0 + 2 * r + 1, j0:j0 + 2 * r + 1] = np.maximum(acc[i0:i0 + 2 * r + 1, j0:j0 + 2 * r + 1], g)
        for s in (-1, 1):
            stroke([(s * .0135, ym + .0225), (s * .0215, ym + .0135), (s * .0270, ym + .0030), (s * .0275, ym - .0050)], 1.5, .85)          # beside the mouth
            stroke([(s * (ex - .016), ey - .0215), (s * (ex - .004), ey - .0265), (s * (ex + .010), ey - .0245)], 1.2, .60)                    # bags
            for dy, dx, L in ((.004, .0225, .0085), (-.001, .0235, .0095), (-.006, .0225, .0080)):                                           # crow's feet
                stroke([(s * (ex + dx), ey + dy), (s * (ex + dx + L * .5), ey + dy * 1.7 - .0006), (s * (ex + dx + L), ey + dy * 2.6 - .001)], 1.1, .65)
        for y, w, k in ((.0395, .026, .60), (.0465, .021, .45)):                                                                             # brow lines
            stroke([(-w, ey + y - .0015), (-w * .4, ey + y + .0010), (w * .4, ey + y + .0010), (w, ey + y - .0015)], 1.1, k)
        return lerp(out, tone * np.array([.80, .60, .56]), (acc * age)[..., None])

    def paint_skin(self, sk):
        """recolour the soft skin map, remove the baked white lip dot and add blush, lips and nose shading"""
        c = self.cfg
        tone = C(c.get('skin', '#fde3d3'))
        ref = np.array([.985, .895, .835])
        out = sk / ref * tone
        n = 1024
        y, x = np.mgrid[0:n, 0:n] / n

        # locate mouth line in texture: darkest reddish pixels around the lower centre
        reg = sk[int(.68 * n):int(.86 * n), int(.40 * n):int(.60 * n)]
        dk = reg.sum(-1)
        my, mx = np.unravel_index(np.argmin(ndi.uniform_filter(dk, (3, 9))), dk.shape)
        my = (my + .68 * n) / n
        self.mouth_uv = my
        # the mouth line: a warm brown-red instead of the burnt orange of the source map
        k = np.clip(1 - out[..., 1] / tone[1], 0, 1) * smooth(.105, .085, np.abs(x - .5)) * smooth(.034, .024, np.abs(y - my))
        line = lerp(tone * np.array([1., .93, .92]), C(c.get('mouth_line', '#a5473f')), smooth(.16, .62, k)[..., None])
        out = lerp(out, line, smooth(.05, .16, k)[..., None])
        # white dot under the lip
        d = np.hypot((x - .5) / .022, (y - my - .012) / .008)
        src = ndi.gaussian_filter(out, (6, 14, 0))
        base = np.roll(out, -int(.03 * n), axis=0)
        out = lerp(out, base, smooth(1.25, .8, d)[..., None])
        del src
        # lips
        lip = C(c.get('lip', '#e9877f'))
        d = np.hypot((x - .5) / c.get('lip_w', .040), (y - my - .0065) / .0105)
        out = lerp(out, out * lip / np.array([1, .86, .82]), (smooth(1.2, .35, d) * c.get('lip_k', .55))[..., None])
        # blush
        bl = C(c.get('blush', '#ff9d8f'))
        for sg in (-1, 1):
            d = np.hypot((x - .5 - sg * .185) / .085, (y - .665) / .040)
            k = smooth(1.3, .1, d) * c.get('blush_k', .42)
            out = lerp(out, bl * .55 + out * .45, k[..., None])
        if c.get('age', 0.):
            out = self._lines(out, c['age'], tone, my)
        # nose highlight
        d = np.hypot((x - .5) / .006, (y - .640) / .012)
        out = lerp(out, np.ones(3), (smooth(1.2, .2, d) * .35)[..., None])
        # shadow cast by the fringe on the forehead
        fy = c.get('fringe', .40)
        k = smooth(fy + .06, fy - .04, y + .02 * np.cos((x - .5) * 14)) * smooth(.50, .42, np.abs(x - .5))
        out = lerp(out, out * np.array([.90, .78, .80]), (k * c.get('fringe_k', .55))[..., None])
        return np.clip(out, 0, 1)
