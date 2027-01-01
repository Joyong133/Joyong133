"""Procedural texture painting: every texel knows its rest position, normal and (s,t) garment coordinates."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from mesh import nz, smooth, lerp


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


def C(c):
    return hexc(c) if isinstance(c, str) else np.asarray(c, float)


# ---------------------------------------------------------------- noise
_rng = np.random.RandomState(7)
_perm = _rng.permutation(4096)
_val = _rng.rand(4096)


def vnoise(x, y, seed=0):
    xi, yi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    xf, yf = x - xi, y - yi
    u, v = xf * xf * (3 - 2 * xf), yf * yf * (3 - 2 * yf)

    def h(a, b):
        return _val[_perm[(_perm[(a + seed * 131) & 4095] + b) & 4095]]
    return lerp(lerp(h(xi, yi), h(xi + 1, yi), u), lerp(h(xi, yi + 1), h(xi + 1, yi + 1), u), v)


def fbm(x, y, oct=4, seed=0):
    a, s, o = .5, 0, 0
    for i in range(oct):
        s = s + a * vnoise(x, y, seed + i)
        o += a
        x, y, a = x * 2.03 + 17.1, y * 2.03 + 9.2, a * .5
    return s / o


def ridge(x, y, oct=3, seed=0):
    return 1 - np.abs(2 * fbm(x, y, oct, seed) - 1)


def aa(d, w):
    """coverage of d<0 with soft edge w"""
    return smooth(w, -w, d)


def band(x, a, b, w=.0006):
    return smooth(a - w, a + w, x) * smooth(b + w, b - w, x)


# ---------------------------------------------------------------- pattern shapes (x,y in metres, returns coverage)
def tile(x, y, w, h, shift=0.):
    j = np.floor(y / h)
    xx = x / w + shift * (j % 2)
    i = np.floor(xx)
    return (xx - i - .5) * w, (y / h - j - .5) * h, i, j


def pat_dots(x, y, w=.012, r=.0018, shift=.5):
    u, v, *_ = tile(x, y, w, w, shift)
    return aa(np.hypot(u, v) - r, .0004)


def pat_flower(x, y, w=.03, r=.010, petals=5, shift=.5, hole=.22):
    u, v, i, j = tile(x, y, w, w, shift)
    a, d = np.arctan2(u, v), np.hypot(u, v)
    rr = r * (.68 + .32 * np.abs(np.cos(a * petals / 2)))
    c = aa(d - rr, .0004) - aa(d - rr * .82, .0004) * .0
    line = aa(np.abs(np.sin(a * petals / 2)) * d - .00045, .0003) * (d > r * hole)
    return np.clip(c - line, 0, 1) * (1 - aa(np.abs(d - r * hole) - .0005, .0003))


def pat_star(x, y, w=.03, r=.009, n=8, shift=.5, inner=.45):
    u, v, *_ = tile(x, y, w, w, shift)
    a, d = np.arctan2(u, v), np.hypot(u, v)
    k = np.abs(((a / (2 * np.pi) * n) % 1) - .5) * 2
    return aa(d - r * lerp(inner, 1, k**1.6), .0004)


def pat_wave(x, y, w=.022):
    """stacked arcs, like roof tiles of water"""
    h = w * .5
    out = np.zeros_like(x)
    for k in range(3):
        yy = y + k * h
        j = np.floor(yy / (h * 1))
        u = ((x / w + .5 * (j % 2)) % 1 - .5) * w
        v = yy - j * h - (k) * h
        d = np.hypot(u, v + 0)
        ring = np.zeros_like(x)
        for q in (.48, .36, .24):
            ring = np.maximum(ring, aa(np.abs(d - q * w) - .0006, .0004))
        out = np.where((d < w * .5) & (out == 0), np.where(ring > 0, ring, 1e-3), out)
    return np.clip(out, 0, 1)


def pat_fret(x, y, w=.016):
    """interlocking square spiral band; y in [0,w]"""
    u = (x / w) % 1
    v = np.clip(y / w, 0, 1)
    lw = .07

    def seg(ax, ay, bx, by):
        px, py = u - ax, v - ay
        dx, dy = bx - ax, by - ay
        t = np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1)
        return np.maximum(np.abs(px - dx * t), np.abs(py - dy * t))
    pts = [(0, .95), (0, .1), (.86, .1), (.86, .72), (.3, .72), (.3, .4), (.58, .4)]
    d = np.full_like(u, 9)
    for (a, b), (c, e) in zip(pts[:-1], pts[1:]):
        d = np.minimum(d, seg(a, b, c, e))
        d = np.minimum(d, seg(a - 1, b, c - 1, e))
        d = np.minimum(d, seg(a + 1, b, c + 1, e))
    d = np.minimum(d, seg(0, .95, 1, .95))
    return aa(d - lw, .03)


def pat_rhomb(x, y, w=.02, lw=.0008):
    u, v, *_ = tile(x, y, w, w, 0)
    d = np.abs(np.abs(u) + np.abs(v) - w * .5)
    e = np.abs(np.abs(u) + np.abs(v) - w * .22)
    return np.maximum(aa(d - lw, .0004), aa(e - lw * .8, .0004))


def pat_cloud(x, y, w=.07, seed=0, shift=.5, lw=.0011):
    """curling cloud heads, drawn as line work"""
    u, v, i, j = tile(x, y, w, w * .55, shift)
    sg = np.where((i + j) % 2 == 0, 1, -1)
    u = u * sg
    out = np.zeros_like(u)
    for cx, cy, r in ((-.16, -.02, .10), (0.02, .05, .13), (.18, -.03, .09)):
        d = np.hypot(u - cx * w, v - cy * w)
        a = np.arctan2(v - cy * w, u - cx * w)
        spiral = np.abs(d - r * w * (.55 + .45 * ((a + np.pi) / (2 * np.pi))))
        out = np.maximum(out, aa(spiral - lw, .0004) * (d < r * w * 1.1))
        out = np.maximum(out, aa(np.abs(d - r * w) - lw, .0004) * (v > -.06 * w))
    tail = np.abs(v + .055 * w - .012 * w * np.sin(u / w * 9))
    out = np.maximum(out, aa(tail - lw, .0004) * band(np.abs(u), -1, .38 * w, .002))
    return out


def pat_flame(x, y, w=.06, h=.10, seed=0):
    """licking flames rising from y=0 (y up). returns 0..1 fill with 3 steps"""
    n = np.zeros_like(x)
    for k, (f, a) in enumerate(((1, 1.), (2.3, .5), (4.1, .22))):
        n += a * (np.abs(((x / w * f + k * .37 + seed * .21) % 1) - .5) * 2) ** 1.4
    n = n / 1.72
    wob = .012 * np.sin(y / h * 7 + x / w * 3.1)
    top = h * (.25 + .95 * n) + wob
    d = y - top
    return aa(d, .0012), aa(d + h * .16, .0012), aa(d + h * .34, .0012)


# ---------------------------------------------------------------- rasteriser
class GBuf:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.id = np.full((H, W), -1, np.int32)
        self.p = np.zeros((H, W, 3), np.float32)
        self.n = np.zeros((H, W, 3), np.float32)
        self.st = np.zeros((H, W, 2), np.float32)
        self.ao = np.ones((H, W), np.float32)

    def draw(self, m, pid, ao=None):
        uv = m.uv * [self.W, self.H]
        A = np.concatenate([m.v, m.n, m.st, (np.ones(len(m.v)) if ao is None else ao)[:, None]], 1)
        for t in m.f:
            q = uv[t]
            x0, y0 = np.floor(q.min(0) - 1).astype(int)
            x1, y1 = np.ceil(q.max(0) + 1).astype(int)
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, self.W - 1), min(y1, self.H - 1)
            if x1 < x0 or y1 < y0:
                continue
            d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
            if abs(d) < 1e-9:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            b1 = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (Y - q[0, 1])) / d
            b2 = ((q[1, 0] - q[0, 0]) * (Y - q[0, 1]) - (X - q[0, 0]) * (q[1, 1] - q[0, 1])) / d
            b0 = 1 - b1 - b2
            e = 1e-3
            k = (b0 >= -e) & (b1 >= -e) & (b2 >= -e)
            if not k.any():
                continue
            yy, xx = np.nonzero(k)
            B = np.stack([b0[k], b1[k], b2[k]], 1)
            V = B @ A[t]
            yy += y0
            xx += x0
            # where a part folds onto its own chart (strap undersides) the more open side wins
            w = (self.id[yy, xx] != pid) | (V[:, 8] > self.ao[yy, xx])
            yy, xx, V = yy[w], xx[w], V[w]
            self.id[yy, xx] = pid
            self.p[yy, xx] = V[:, :3]
            self.n[yy, xx] = V[:, 3:6]
            self.st[yy, xx] = V[:, 6:8]
            self.ao[yy, xx] = V[:, 8]


class Ctx:
    pass


PAINT = {}


def painter(f):
    PAINT[f.__name__] = f
    return f


def render(parts, W, H, bg=(.5, .5, .5)):
    """returns RGBA image: rgb colour (sRGB), a = material mask (0 cloth .. 1 metal)"""
    g = GBuf(W, H)
    done = {}
    for i, m in enumerate(parts):
        key = m.share
        if key is not None and key in done:
            continue
        done[key] = i
        g.draw(m, i, m.ao)
    img = np.zeros((H, W, 4), np.float32)
    img[..., :3] = bg
    thread = np.zeros((H, W), np.float32)
    for i, m in enumerate(parts):
        k = g.id == i
        if not k.any():
            continue
        c = Ctx()
        c.p, c.n, c.ao = g.p[k].astype(float), nz(g.n[k].astype(float)), g.ao[k].astype(float)
        c.s, c.t = g.st[k, 0].astype(float), g.st[k, 1].astype(float)
        c.dim = m.dim
        c.x, c.y = c.s * m.dim[0], c.t * m.dim[1]
        c.thread = None
        r = PAINT[m.paint](c, **m.kw)
        if c.thread is not None:
            thread[k] = c.thread
        rgb, mask = r if isinstance(r, tuple) else (r, 0.)
        img[k, :3] = np.clip(rgb, 0, 1)
        img[k, 3] = np.clip(mask, 0, 1)
    if thread.any():
        img[..., :3] = emboss(img[..., :3], thread, g.id)
    # bleed colours into gutters
    hole = g.id < 0
    if hole.any() and not hole.all():
        ii = ndi.distance_transform_edt(hole, return_distances=False, return_indices=True)
        img = img[ii[0], ii[1]]
    return img, g


def emboss(rgb, th, ids):
    """gold thread stands on the cloth: a dark seat around it, a lit upper edge, a shaded lower one"""
    soft = ndi.gaussian_filter(th, 1.5)
    seat = np.clip(soft * 1.5, 0, 1) * (1 - th)
    up = np.clip(th - np.roll(th, 1, 0), 0, 1) + .6 * np.clip(th - np.roll(th, 1, 1), 0, 1)
    lo = np.clip(th - np.roll(th, -1, 0), 0, 1) + .6 * np.clip(th - np.roll(th, -1, 1), 0, 1)
    out = rgb * (1 - .46 * seat)[..., None]
    out = out * (1 - .34 * np.clip(lo, 0, 1) * th)[..., None]
    out = out + (np.array([1., .97, .80]) - out) * (.50 * np.clip(up, 0, 1) * th)[..., None]
    return np.where((ids >= 0)[..., None], out, rgb).astype(np.float32)


def save_rgba(img, path):
    Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(path)


# ---------------------------------------------------------------- packing
def mesh_dim(m):
    """approximate metric size of the s and t axes"""
    a, b = m.f[:, 0], m.f[:, 1]
    c = m.f[:, 2]
    e = np.vstack([np.c_[a, b], np.c_[b, c], np.c_[c, a]])
    d = m.st[e[:, 1]] - m.st[e[:, 0]]
    L = np.linalg.norm(m.v[e[:, 1]] - m.v[e[:, 0]], axis=1)
    out = []
    for k in (0, 1):
        sel = (np.abs(d[:, k]) > 1e-6) & (np.abs(d[:, 1 - k]) < 1e-6)
        out.append(L[sel].sum() / np.abs(d[sel, k]).sum() if sel.any() else .1)
    return tuple(out)


def unwrap(m):
    import xatlas
    v, f = m.v.astype(np.float32), m.f.astype(np.uint32)
    at = xatlas.Atlas()
    at.add_mesh(v, f, m.n.astype(np.float32))
    co, po = xatlas.ChartOptions(), xatlas.PackOptions()
    co.max_iterations = 3
    co.normal_deviation_weight = 1.2
    co.max_cost = 6.0
    po.padding = 3
    po.resolution = 384
    at.generate(co, po, False)
    vm, idx, uv = at[0]
    r = m.copy()
    r.v, r.n, r.st, r.outline = m.v[vm], m.n[vm], m.st[vm], m.outline[vm]
    if m.W is not None:
        r.W = m.W[vm]
    if m.ao is not None:
        r.ao = m.ao[vm]
    if m.push is not None:
        r.push = m.push[vm]
    r.f = idx.astype(int).reshape(-1, 3)
    r.uvn = np.asarray(uv, float)
    r.aspect = at.width / max(at.height, 1)
    return r


def worth(m):
    """how much of a part is ever seen: 1 open to the light .. .5 buried under other cloth"""
    if m.ao is None or len(m.f) == 0:
        return 1.
    A = np.linalg.norm(np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]]), axis=1)
    return float(.50 + .50 * smooth(.25, .75, (A * (m.ao[m.f].mean(1) > .30)).sum() / max(A.sum(), 1e-12)))


def pack(parts, W, H, density, pad=4):
    """assign uv rects. density texels / metre. returns scale actually used"""
    rects = {}
    for i, m in enumerate(parts):
        key = m.share if m.share is not None else ('#', i)
        if key in rects:
            rects[key][1].append(i)
            continue
        if m.size is not None:
            w, h = m.size
            fixed = True
        else:
            if hasattr(m, 'uvn'):
                area = np.linalg.norm(np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]]), axis=1).sum() / 2
                uvA = m.uvn[m.f]
                d1, d2 = uvA[:, 1] - uvA[:, 0], uvA[:, 2] - uvA[:, 0]
                cov = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum() / 2
                full = area / max(cov, .05)
                h = np.sqrt(full / m.aspect)
                w = h * m.aspect
            else:
                w, h = m.dim
            fixed = False
            q = max(worth(parts[j]) for j in range(len(parts)) if (parts[j].share == m.share if m.share is not None else j == i))
            w, h = w * q, h * q
        rects[key] = [(w, h, fixed), [i]]
    lo, hi, best = .1, 3.0, None

    def attempt(k):
        items = []
        for key, ((w, h, fx), ids) in rects.items():
            ww, hh = (w, h) if fx else (max(12, w * density * k), max(12, h * density * k))
            rotf = False
            items.append([key, int(np.ceil(ww)) + pad * 2, int(np.ceil(hh)) + pad * 2, rotf])
        # tall items lie down to pack better on shelves
        for it in items:
            if it[2] > it[1]:
                it[1], it[2], it[3] = it[2], it[1], True
        items.sort(key=lambda t: (-t[2], -t[1]))
        sky = [(0, 0, W)]   # skyline segments x,y,w
        out = {}
        for key, w, h, r in items:
            bx = None
            for i in range(len(sky)):
                x = sky[i][0]
                if x + w > W:
                    break
                y, rem, j = 0, w, i
                while rem > 0 and j < len(sky):
                    y = max(y, sky[j][1])
                    rem -= sky[j][2]
                    j += 1
                if rem > 0 or y + h > H:
                    continue
                if bx is None or y + h < bx[1] + bx[2]:
                    bx = (x, y, h)
            if bx is None:
                return None
            x, y, _ = bx
            out[key] = (x + pad, y + pad, w - 2 * pad, h - 2 * pad, r)
            ns = []
            for sx, sy, sw in sky:
                if sx + sw <= x or sx >= x + w:
                    ns.append((sx, sy, sw))
                else:
                    if sx < x:
                        ns.append((sx, sy, x - sx))
                    if sx + sw > x + w:
                        ns.append((x + w, sy, sx + sw - x - w))
            ns.append((x, y + h, w))
            ns.sort()
            mg = [ns[0]]
            for s in ns[1:]:
                if s[1] == mg[-1][1] and mg[-1][0] + mg[-1][2] == s[0]:
                    mg[-1] = (mg[-1][0], s[1], mg[-1][2] + s[2])
                else:
                    mg.append(s)
            sky = mg
        return out
    for _ in range(12):
        mid = (lo + hi) / 2
        r = attempt(mid)
        if r is None:
            hi = mid
        else:
            lo, best = mid, r
    if best is None:
        raise RuntimeError('atlas too small')
    for key, (_, ids) in rects.items():
        x, y, w, h, r = best[key]
        for i in ids:
            m = parts[i]
            q = (m.uvn if hasattr(m, 'uvn') else m.st).copy()
            q = np.clip(q, 0, 1)
            if r:
                q = np.stack([q[:, 1], 1 - q[:, 0]], 1)
            m.uv = np.stack([(x + q[:, 0] * w) / W, (y + q[:, 1] * h) / H], 1)
    return lo


# ---------------------------------------------------------------- common materials
def cloth(c, col, grad=None, folds=.10, fold_scale=(26, 5), weave=.02, ao=.55, seed=1, cool=(.80, .82, .95)):
    """base cloth colour with painted folds, soft gradient and baked occlusion"""
    col = C(col)
    N = len(c.s)
    rgb = np.tile(col, (N, 1))
    if grad is not None:
        g, a, b = grad
        rgb = lerp(rgb, C(g), smooth(a, b, c.t)[:, None])
    if folds:
        f = ridge(c.s * fold_scale[0] + .6 * np.sin(c.t * 5), c.t * fold_scale[1], 3, seed)
        k = smooth(.80, .97, f) * folds
        rgb = rgb * (1 - k[:, None])
    if weave:
        rgb = rgb * (1 + weave * (vnoise(c.x * 1400, c.y * 1400, 3) - .5))[:, None]
    return shade_ao(c, rgb, ao, cool)


def strokes(c, rgb, n=14, seed=1, box=(0, 1, 0, 1), ang=(60, 120), L=(.05, .12), w=(.003, .008), k=.20, wrap=True):
    """hand painted creases: tapered dark strokes with a light edge. angles in degrees, 90 runs along t"""
    r = np.random.RandomState(seed)
    W, H = c.dim
    x, y = c.s * W, c.t * H
    dk, lt = np.zeros(len(x)), np.zeros(len(x))
    for _ in range(n):
        cx, cy = r.uniform(box[0], box[1]) * W, r.uniform(box[2], box[3]) * H
        a, l, ww, b = np.radians(r.uniform(*ang)), r.uniform(*L), r.uniform(*w), r.uniform(-1, 1) * .22
        dx, dy = x - cx, y - cy
        if wrap:
            dx = (dx + W / 2) % W - W / 2
        u, v = (dx * np.cos(a) + dy * np.sin(a)) / l, -dx * np.sin(a) + dy * np.cos(a)
        v = v + b * l * u * u
        tp = np.clip(1 - u * u, 0, 1)
        q = ww * (.25 + tp)
        dk = np.maximum(dk, tp ** .7 * smooth(q, q * .35, np.abs(v)))
        lt = np.maximum(lt, tp * smooth(q * 1.1, q * .3, np.abs(v - q * 1.6)))
    rgb = rgb * (1 - (dk * k)[:, None] * np.array([.85, 1., .95]))
    return lerp(rgb, np.ones(3), (lt * (1 - dk) * k * .42)[:, None])


def shade_ao(c, rgb, k=.55, cool=(.80, .82, .95)):
    a = smooth(.15, .95, c.ao)
    dark = rgb * np.array(cool) * (1 - k)
    dark = dark * .75 + rgb * rgb * .25
    return lerp(dark, rgb, a[:, None])


def edge_lines(c, rgb, ds, col, w=.0016, gap=.004, k=.55):
    """thin stitched line at metric distance ds from an edge"""
    line = band(ds, gap, gap + w, .0005)
    return lerp(rgb, C(col), (line * k)[:, None])


def over(rgb, col, a):
    return lerp(rgb, C(col), np.asarray(a)[:, None])


GOLD, GOLD_D = hexc('#f3cf7a'), hexc('#a8702c')


def gold(c, k=1.):
    n = c.n[:, 1] * .5 + .5
    g = lerp(GOLD_D, GOLD, smooth(.1, .8, n)[:, None])
    return g * (.94 + .1 * vnoise(c.x * 500, c.y * 500, 5))[:, None]


def gild(rgb, c, g, mask=0.):
    """gold leaf printed on cloth"""
    g = np.clip(g, 0, 1)
    c.thread = g if c.thread is None else np.maximum(c.thread, g)
    col = np.array([.97, .82, .50]) * (.86 + .22 * vnoise(c.x * 420, c.y * 420, 5))[:, None]
    return lerp(rgb, col, (g * .96)[:, None]), np.maximum(g * .25, mask)


@painter
def plain(c, col='#888888', mask=0., folds=.06, ao=.5, grad=None, seed=1, line=None):
    r = cloth(c, col, grad, folds, ao=ao, seed=seed)
    if line is not None:
        d = np.minimum(c.y, c.dim[1] - c.y)
        r = edge_lines(c, r, d, line)
    return r, mask


@painter
def metal(c, col='#f3cf7a', dark='#a8702c', lines=0, mask=1., ao=.4):
    n = c.n[:, 1] * .5 + .5
    r = lerp(C(dark), C(col), smooth(.05, .85, n)[:, None])
    if lines:
        q = np.abs(((c.t * lines) % 1) - .5) * 2
        r = lerp(r, C(dark) * .8, (smooth(.86, .97, q) * .8)[:, None])
    r = r * (.95 + .1 * vnoise(c.x * 300, c.y * 300, 4))[:, None]
    return shade_ao(c, r, ao, (.85, .8, .85)), mask


@painter
def leather(c, col='#6b4632', line='#d8b98a', mask=.25, ao=.5, stitch=True):
    r = np.tile(C(col), (len(c.s), 1))
    r = r * (.88 + .22 * fbm(c.x * 90, c.y * 90, 3, 11))[:, None]
    d = np.minimum(c.y, c.dim[1] - c.y)
    if stitch:
        dash = smooth(.45, .55, np.abs(((c.x / .007) % 1) - .5) * 2)
        r = over(r, line, band(d, .0045, .0062) * dash * .85)
        r = over(r, C(col) * .5, band(d, -.01, .0018) * .7)
    return shade_ao(c, r, ao), mask
