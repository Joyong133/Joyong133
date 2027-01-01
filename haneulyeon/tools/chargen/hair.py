"""Anime hair built from tapered locks that flow over the skull and then hang on spring chains."""
import numpy as np
from scipy import ndimage as ndi
from mesh import M, Bvh, loft, nz, lerp, smooth, interp, spline, tangents, vnormals, concat
from garment import chain_w

_SX = np.array([-1, -.62, 0, .62, 1, .5, -.5])
_SH = np.array([0, .72, 1, .72, 0, -.35, -.35])
_SS = np.array([0, .2, .5, .8, 1, .7, .3])


class Head:
    def __init__(self, base, body):
        F = base.face
        vs, fs, o = [], [], 0
        for p in [F[k] for k in F if k.startswith('Face_SKIN')]:
            vs.append(p['v'])
            fs.append(p['f'] + o)
            o += len(p['v'])
        k = np.isin(body.part, ['skull'])
        f = body.skin.f[k[body.skin.f[:, 0]]]
        vs.append(body.skin.v)
        fs.append(f + o)
        self.bvh = Bvh(np.vstack(vs), np.vstack(fs))
        self.bone = base.head[base.idx['Head']]
        top = max(v[:, 1].max() for v in vs)
        face = vs[0]
        self.top = top
        self.c = np.array([0, self.bone[1] + (top - self.bone[1]) * .47, face[:, 2].min() + .112])
        # radius field, ears removed with a median filter
        ph, th = np.radians(np.arange(-180, 180, 5)), np.radians(np.arange(-60, 91, 5))
        P, T = np.meshgrid(ph, th)
        D = self.dir(P.ravel(), T.ravel(), rad=True)
        r = self.bvh.ray(np.tile(self.c, (len(D), 1)), D, .4).reshape(P.shape)
        bad = np.isnan(r)
        ii = ndi.distance_transform_edt(bad, return_distances=False, return_indices=True)
        r = r[ii[0], ii[1]]
        pr = np.pad(np.pad(r, ((0, 0), (9, 9)), mode='wrap'), ((5, 5), (0, 0)), mode='edge')
        r = np.minimum(r, ndi.median_filter(pr, (5, 9))[5:-5, 9:-9])
        self.r = ndi.gaussian_filter(r, (.8, .8), mode=('nearest', 'wrap'))

    @staticmethod
    def dir(phi, th, rad=False):
        """phi 0 front, +90 character's left (-X), 180 back; th elevation"""
        if not rad:
            phi, th = np.radians(phi), np.radians(th)
        phi, th = np.atleast_1d(phi).astype(float), np.atleast_1d(th).astype(float)
        return np.stack([-np.sin(phi) * np.cos(th), np.sin(th), -np.cos(phi) * np.cos(th)], 1)

    def rad_of(self, D):
        th = np.degrees(np.arcsin(np.clip(D[:, 1], -1, 1)))
        ph = np.degrees(np.arctan2(-D[:, 0], -D[:, 2]))
        return ndi.map_coordinates(self.r, [(np.clip(th, -60, 90) + 60) / 5, ((ph + 180) / 5) % 72], order=1, mode='grid-wrap')

    def at(self, phi, th, h=0.):
        D = self.dir(phi, th)
        return self.c + D * (self.rad_of(D) + h)[:, None]

    def at_y(self, phi, y, h=0.):
        lo, hi = -60., 89.
        for _ in range(28):
            mid = (lo + hi) / 2
            if self.at(phi, mid, h)[0][1] < y:
                lo = mid
            else:
                hi = mid
        return self.at(phi, (lo + hi) / 2, h)[0]

    def flow(self, a, b, n=8, h=(0.01, 0.01), bump=0.):
        """path over the skull between directions a=(phi,th) and b"""
        da, db = self.dir(*a)[0], self.dir(*b)[0]
        t = np.linspace(0, 1, n)
        w = np.arccos(np.clip(da @ db, -1, 1))
        if w < 1e-4:
            D = np.tile(da, (n, 1))
        else:
            D = (np.sin((1 - t) * w)[:, None] * da + np.sin(t * w)[:, None] * db) / np.sin(w)
        hh = lerp(h[0], h[1], t) + bump * np.sin(np.pi * t)
        return self.c + nz(D) * (self.rad_of(nz(D)) + hh)[:, None]

    def out(self, P):
        """outward direction used as lock normal: radial on the skull, horizontal below it"""
        d = P - self.c
        k = smooth(.02, -.12, d[:, 1])
        d = d.copy()
        d[:, 1] = lerp(d[:, 1], 0, k)
        return nz(d)


WPROF = {
    'std': [(0, .62), (.12, .86), (.35, 1.), (.62, .82), (.85, .42), (1, .02)],
    'bang': [(0, .75), (.2, .95), (.5, 1.), (.75, .72), (.92, .30), (1, .02)],
    'long': [(0, .45), (.1, .75), (.4, 1.), (.75, .9), (.92, .5), (1, .02)],
    'tied': [(0, .9), (.4, 1.), (.8, .62), (1, .30)],
    'tail': [(0, .28), (.1, .7), (.35, 1.), (.7, .85), (.9, .45), (1, .02)],
    'spike': [(0, .55), (.22, .95), (.4, 1.), (.62, .74), (.84, .36), (1, .02)],
    'curtain': [(0, .45), (.1, .8), (.35, 1.), (.8, 1.), (.93, .85), (1, .30)],
    'blunt': [(0, .55), (.2, .85), (.5, 1.), (.85, 1.), (.97, .92), (1, .62)],
    'puff': [(0, .5), (.3, 1.), (.7, .95), (1, .45)],
}


class Hair:
    def __init__(self, head, rig, seed=1, columns=4):
        self.h, self.rig, self.parts = head, rig, []
        self.rng = np.random.RandomState(seed)
        self.columns = columns

    def lock(self, ctrl, w, th=.35, prof='std', n=11, chain=None, t0=.0, clen=1., up=None, twist=0., head_w=1., nblend=.45, t_range=(0, 1), bone='Head'):
        """ctrl: control points; w half width (m); th thickness ratio; chain: spring chain ids, t0 where hanging starts"""
        P = spline(ctrl, n)
        t = np.linspace(0, 1, n)
        T = tangents(P)
        U = self.h.out(P) if up is None else np.broadcast_to(np.asarray(up, float), P.shape)
        B = nz(np.cross(T, U))
        N = nz(np.cross(B, T))
        if twist:
            a = np.radians(twist) * t
            B, N = B * np.cos(a)[:, None] + N * np.sin(a)[:, None], N * np.cos(a)[:, None] - B * np.sin(a)[:, None]
        ww = w * interp(t, WPROF[prof])
        hh = w * th * interp(t, WPROF[prof]) ** .8
        R = P[:, None] + B[:, None] * (_SX[None] * ww[:, None])[..., None] + N[:, None] * (_SH[None] * hh[:, None])[..., None]
        m = loft(R, True, 'hair', arc=False)
        S = len(_SX) + 1
        col = self.rng.randint(self.columns)
        s = np.append(_SS, 0.)
        fl = self.rng.rand() < .5
        s = 1 - s if fl else s
        m.st[:, 0] = (col + .04 + .92 * np.tile(s, n)) / self.columns
        m.st[:, 1] = np.repeat(lerp(t_range[0], t_range[1], t), S)
        # orientation
        fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
        c = m.v[m.f].mean(1) - P[np.clip(m.f[:, 0] // S, 0, n - 1)]
        if (fn * c).sum() < 0:
            m.f = m.f[:, ::-1]
        gn = vnormals(m.v, m.f)
        rad = nz(m.v - self.h.c)
        facing = (gn * rad).sum(1, keepdims=True)
        m.n = nz(lerp(gn, rad, nblend * smooth(-.2, .6, facing)))
        m.outline = np.repeat(np.clip(ww / max(w, 1e-6), .15, 1), S)
        W = np.zeros((len(m.v), len(self.rig.names)))
        W[:, self.rig.id(bone)] = 1
        if chain is not None:
            tt = np.repeat(np.clip((t - t0) / max(1 - t0, 1e-6), 0, 1) * clen, S)
            W = chain_w(self.rig, chain, tt, bone)
            k = np.repeat(smooth(t0 * .6, max(t0, 1e-3), t), S)[:, None] if t0 > 0 else 1.
            H = np.zeros_like(W)
            H[:, self.rig.id(bone)] = 1
            W = W * k + H * (1 - k)
        m.W = W
        m.group = 'hair'
        self.parts.append(m)
        return m

    def fringe(self, specs, lift=.017, tuck=.010, prof='bang', nblend=.6, n=14):
        """specs: (root phi, root th, mid phi, mid th, tip phi, tip y, half width[, tip lift])"""
        H = self.h
        for sp in specs:
            p0, t0, p1, t1, p2, y2, w = sp[:7]
            tl = sp[7] if len(sp) > 7 else tuck
            a = H.flow((p0, t0), (p1, t1), 5, (.012, lift), .005)
            tip = H.at_y(p2, y2, tl)
            m = H.at_y(p1 * .45 + p2 * .55, (a[-1][1] + y2) / 2, lift * 1.02)
            q = H.at_y(p1 * .15 + p2 * .85, y2 + (a[-1][1] - y2) * .20, (lift + tl) * .5 + .002)
            self.lock(np.vstack([a, m[None], q[None], tip[None]]), w, .30, prof, n, nblend=nblend)

    def cap(self, line, h=.006, seg=40, rings=9, t_range=(0., .3)):
        """scalp shell down to the hairline; line: [(phi, th)...] for phi -180..180"""
        ph = np.linspace(-180, 180, seg, endpoint=False)
        L = np.array(line, float)
        L = np.vstack([L, L[0] + [360, 0]])
        lim = np.interp(ph, L[:, 0], L[:, 1])
        R = []
        for k in np.linspace(0, 1, rings):
            th = lerp(89.5, lim, k)
            R.append(self.h.at(ph, th, h * (1 - .75 * k**4)))
        m = loft(np.array(R), True, 'hair', arc=False)
        S = seg + 1
        m.st[:, 0] = ((np.tile(np.arange(S), rings) * (self.columns * 3 / seg)) % self.columns) / self.columns * .999
        # keep u monotonic inside each quad: use a mirrored zig-zag
        z = np.abs(((np.tile(np.arange(S), rings) / 4.0) % 2) - 1)
        m.st[:, 0] = z * .98 + .01
        m.st[:, 1] = lerp(t_range[0], t_range[1], m.st[:, 1])
        fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
        if ((m.v[m.f].mean(1) - self.h.c) * fn).sum() < 0:
            m.f = m.f[:, ::-1]
        m.n = nz(m.v - self.h.c)
        W = np.zeros((len(m.v), len(self.rig.names)))
        W[:, self.rig.id('Head')] = 1
        m.W = W
        m.outline = np.full(len(m.v), .5)
        m.group = 'hair'
        self.parts.append(m)
        return m

    def sweep(self, line, root, tie, h=.012, strands=9, part=0., n=15, m=46, t_range=(.04, .55), ripple=.0016, edge=.10):
        """hair combed back in one smooth sheet, one side at a time.  line: the hairline of the right half as (phi, th) from the forehead to the
        gathering point; root: (phi, th) stations over the crown where the strands of the inner sheet begin, front to back, or None when every
        strand rises from the hairline itself (a topknot); tie: gathering point (phi, th)"""
        H = self.h
        tv = np.linspace(0, 1, n)
        def poly(pts):
            D = np.array([H.dir(*q)[0] for q in pts])
            k = np.r_[0, np.cumsum(np.arccos(np.clip((D[1:] * D[:-1]).sum(1), -1, 1)))]
            return lambda x: nz(np.stack([np.interp(x, k / k[-1], D[:, i]) for i in range(3)], 1))
        def smoothdir(D):
            for _ in range(3):
                E = D.copy()
                E[1:-1] = nz(D[:-2] + D[1:-1] * 2 + D[2:])
                D = E
            return D
        for sg in (-1, 1):
            hl = smoothdir(poly([(sg * a, b) for a, b in line])(tv))
            e = H.dir(180, tie[1])[0]
            if root is None:
                u = np.linspace(0, 1, m)
                S0 = smoothdir(poly([(sg * a, b) for a, b in line])(u))
            else:
                u = np.linspace(0, 1, m) ** 1.15
                S0 = poly([(sg * .5 if abs(a) < 1 else (sg * a if a < 179 else 180), b) for a, b in root])(u)
            G = []
            for i in range(m):
                a = S0[i]
                w = np.arccos(np.clip(a @ e, -1, 1))
                g = (np.sin((1 - tv) * w)[:, None] * a + np.sin(tv * w)[:, None] * e) / max(np.sin(w), 1e-5)
                G.append(nz(g) if root is None else nz(lerp(hl, nz(g), smooth(.0, .80, u[i]))))
            G = np.array(G)                                       # m x n x 3 directions
            rad = np.array([H.rad_of(G[i]) for i in range(m)])
            rise = smooth(0, edge, u)[:, None] if root is not None else np.tile(smooth(0, edge, tv)[None], (m, 1))   # rolls out of the skin along the hairline
            hh = lerp(-.0030, h, rise ** .6)
            hh = hh + ripple * np.abs(np.sin(np.pi * strands * u))[:, None] * rise * smooth(0, .12, tv)[None]
            if part:
                x = np.abs((H.c + G * rad[..., None])[..., 0])
                hh = hh - (h * .85) * smooth(part, 0, x) * smooth(.75, .55, u)[:, None]
            P = H.c + G * (rad + hh)[..., None]
            q = loft(P, False, 'hair', arc=False)
            su = np.repeat(np.linspace(0, strands / self.columns, m), n)
            z = np.abs((su % 2) - 1) * .98 + .01
            q.st[:, 0] = z
            q.st[:, 1] = np.tile(lerp(t_range[0], t_range[1], tv), m)
            fn = np.cross(q.v[q.f[:, 1]] - q.v[q.f[:, 0]], q.v[q.f[:, 2]] - q.v[q.f[:, 0]])
            if ((q.v[q.f].mean(1) - H.c) * fn).sum() < 0:
                q.f = q.f[:, ::-1]
            q.n = nz(lerp(vnormals(q.v, q.f), nz(q.v - H.c), .55))
            W = np.zeros((len(q.v), len(self.rig.names)))
            W[:, self.rig.id('Head')] = 1
            q.W = W
            q.outline = np.repeat(np.where(u < .02, .9, .35), n) if root is not None else np.tile(np.where(tv < .02, .9, .35), m)
            q.group = 'hair'
            self.parts.append(q)

    def braid(self, path, r, chain=None, turns=5, n=46, bone='Head', t_range=(.2, .9)):
        """three-strand plait along a path"""
        C = spline(path, n)
        T = tangents(C)
        U = self.h.out(C)
        B = nz(np.cross(T, U))
        N = nz(np.cross(B, T))
        t = np.linspace(0, 1, n)
        taper = interp(t, [(0, .8), (.15, 1), (.7, .85), (1, .35)])
        for k in range(3):
            a = 2 * np.pi * (turns * t + k / 3)
            P = C + B * (np.sin(a) * r * .62 * taper)[:, None] + N * (np.sin(2 * a) * r * .34 * taper)[:, None]
            m = self.lock_path(P, r * .62 * taper, .8, N, t_range)
            W = np.zeros((len(m.v), len(self.rig.names)))
            W[:, self.rig.id(bone)] = 1
            if chain is not None:
                W = chain_w(self.rig, chain, np.repeat(t, 9), bone)
            m.W = W

    def lock_path(self, P, w, th, N, t_range):
        n = len(P)
        a = np.linspace(0, 2 * np.pi, 8, endpoint=False)
        T = tangents(P)
        B = nz(np.cross(T, N))
        N = nz(np.cross(B, T))
        R = P[:, None] + B[:, None] * (np.cos(a)[None] * w[:, None])[..., None] + N[:, None] * (np.sin(a)[None] * w[:, None] * th)[..., None]
        m = loft(R, True, 'hair', arc=False)
        col = self.rng.randint(self.columns)
        s = np.abs(np.linspace(-1, 1, 9))
        m.st[:, 0] = (col + .04 + .92 * np.tile(s, n)) / self.columns
        m.st[:, 1] = np.repeat(np.linspace(*t_range, n), 9)
        fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
        c = m.v[m.f].mean(1) - P[np.clip(m.f[:, 0] // 9, 0, n - 1)]
        if (fn * c).sum() < 0:
            m.f = m.f[:, ::-1]
        m.n = vnormals(m.v, m.f)
        m.outline = np.full(len(m.v), .8)
        m.group = 'hair'
        self.parts.append(m)
        return m

    def merged(self):
        for p in self.parts:
            p.W = self.rig.pad(p.W)
        return concat(self.parts)

    def ring(self, lat=36., wide=9.):
        """where each vertex lies against the band of light around the head: (1 + offset of its lock, -1..1 across the band)"""
        out = []
        rnd = np.random.RandomState(5)
        for p in self.parts:
            d = p.v - self.h.c
            L = np.linalg.norm(d, axis=1)
            la = np.degrees(np.arcsin(np.clip(d[:, 1] / np.maximum(L, 1e-6), -1, 1)))
            out.append(np.stack([np.where(L < 1.45 * self.h.r.mean(), 1 + rnd.rand(), 0.), (la - lat) / wide], 1))
        return np.vstack(out)


def hair_texture(W, H, root, mid, tip, shine, dark, columns=4, mid_at=.45, tip_at=.95, inner=None, seed=3, band_at=.27, band_w=.075, strands=1., band=.34):
    """RGBA; s across `columns` lock strips, t root->tip. alpha = material mask (0.5 = hair)"""
    from paint import C, vnoise, fbm, ridge
    X, Y = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H)
    u = (X * columns) % 1
    col = np.floor(X * columns)
    wob = .012 * np.sin(Y * 9 + col * 2)
    q = X * columns + wob
    root, mid, tip, shine, dark = map(C, (root, mid, tip, shine, dark))
    g = lerp(root, mid, smooth(0, mid_at, Y)[..., None])
    g = lerp(g, tip, smooth(mid_at, tip_at, Y + .10 * (vnoise(q * 14, Y * 3, seed) - .5))[..., None])
    s1 = vnoise(q * 11 + 3, Y * 1.6, seed + 1)
    s2 = vnoise(q * 34, Y * 2.5, seed + 2)
    s3 = ridge(q * 7, Y * 1.2, 2, seed + 4)
    k = (smooth(.45, .85, s1) * .22 + smooth(.55, .9, s2) * .14 + smooth(.86, .985, s3) * .32) * strands
    k += smooth(.10, 0, u) * .30 + smooth(.90, 1, u) * .30
    g = lerp(g, g * dark, np.clip(k, 0, .8)[..., None])
    l = smooth(.62, .92, vnoise(q * 19 + 7, Y * 2.0, seed + 5)) * .16 * strands
    g = lerp(g, shine, l[..., None] * .7)
    # jagged highlight band
    jag = band_at + .05 * (vnoise(q * 9, 0 * Y + 1, seed + 6) - .5) + .035 * (vnoise(q * 27, 0 * Y + 4, seed + 7) - .5)
    d = np.abs(Y - jag) / (band_w * (.55 + .8 * vnoise(q * 15, 0 * Y + 9, seed + 8)))
    b = smooth(1, .55, d) * smooth(.02, .2, u) * smooth(.98, .8, u)
    g = lerp(g, shine, (b * band)[..., None])
    out = np.dstack([g, np.full((H, W), .5)])
    return np.clip(out, 0, 1).astype(np.float32)
