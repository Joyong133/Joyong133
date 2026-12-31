"""Assemble the island: chunks, shadows, occlusion, terrain maps.  python bake.py <work dir> <out dir> [fast]"""
import json
import os
import sys
import time
from multiprocessing import get_context
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter, gaussian_filter1d
from plan import *
from kit import *
import flora as F
import layout as L
from export import Scene, light, finish
from pack import Pack

WORK, OUT = sys.argv[1], sys.argv[2]
FAST = len(sys.argv) > 3
t0 = time.time()
log = lambda *a: print(f'[{time.time() - t0:5.1f}s]', *a, flush=True)
CH = 80.


# ------------------------------------------------------------------ plants
KINDS = dict(ginkgo=3, maple=3, maple2=3, zelk=3, pine=3, plum=3, poplar=2, willow=2, persimmon=2, bamboo=3, bush_red=3, bush_dry=3, bush_green=3, bush_azalea=3, bush_blue=3, mushroom=3, reeds=3, lotus=3)


def plant(kind, v, q):
    if kind == 'bamboo':
        return F.bamboo(v, q)
    if kind.startswith('bush'):
        return F.bush(kind[5:], v, q)
    if kind in ('mushroom', 'reeds', 'lotus'):
        return dict(mushroom=F.mushrooms, reeds=F.reeds, lotus=F.lotus)[kind](v, q)
    return F.tree(kind, v, q)


def bake_plant(a):
    kind, v, q = a
    K = F.giant_ginkgo(q) if kind == 'giant' else plant(kind, v, q)
    s = K.soup()
    g = 60.
    o_ = s['v'][s['l'] < 100]
    sc = Scene(np.vstack([o_, np.array([(-g, 0, -g), (g, 0, g), (g, 0, -g), (-g, 0, -g), (-g, 0, g), (g, 0, g)], float)]))
    vis, ao = light(s['v'], s['n'], sc, 14, 2.2 if kind != 'giant' else 5., 5, bias=.06 if kind not in ('mushroom', 'lotus') else .02, spread=.07)
    leafy = s['w'] > .05
    vis = np.where(leafy, .18 + .82 * vis, vis)
    ao = np.where(leafy, .42 + .58 * ao, ao)
    k = s['l'] >= 100
    sub = lambda m: ({x: y[m] for x, y in s.items()}, vis[m], ao[m])
    c = finish(*sub(k)) if k.any() else None
    if c is not None:
        c['uv2'] = c['uv2'] - [100, 0]
    if kind == 'bamboo' and q == 2:                              # canes with full crowns: a few flat leaves would look bare from afar
        lo, cane = coarse(finish(*sub(~s['k'] & ~k)), kind, 6), finish(*sub(s['k'] & ~k))
        lo['f'] = lo['f'] + len(cane['v'])
        return a, s, {x: np.concatenate([cane[x], lo[x]]) for x in cane}, c
    return a, s, finish(*sub(~k)), c


def shade_chunk(a):
    """light one group of static corners"""
    v, n, rays, dist = a
    return light(v, n, SC, rays, dist, 5, bias=.03, spread=.03)


def terrain_rows(a):
    i0, i1, M_ = a
    ax = (np.arange(M_) + .5) / M_ * SIZE - SIZE / 2
    X, Z = np.meshgrid(ax, ax[i0:i1])
    y = W.at(W.h, X, Z)
    wl = WL(X, Z)
    y = np.maximum(y, wl)
    n = np.stack([W.at(W.g['n'][..., k], X, Z) for k in range(3)], -1)
    n = np.where((y <= wl + 1e-6)[..., None], [0, 1, 0], n)
    ok = W.at('rim', X, Z).ravel() > -2
    v, nn = np.stack([X, y, Z], -1).reshape(-1, 3)[ok], nz(n.reshape(-1, 3))[ok]
    r = np.random.default_rng(i0)
    vis = np.zeros(len(v))
    o = v + nn * .10
    for k in range(3 if FAST else 6):
        vis += ~SC.hit(o, nz(SUN + r.normal(size=v.shape) * .022))
    vis /= 3 if FAST else 6
    A_ = np.ones(ok.shape)
    A_[ok] = vis
    B = np.ones(ok.shape)
    from export import dirs
    D = dirs(5 if FAST else 10, r.random() * 6)
    tx = nz(np.cross(nn, [[1., 0, 0]]) * -1)
    ty = np.cross(nn, tx)
    occ = np.zeros(len(v))
    ro = r.random(len(v)) * 6.283
    c, s = np.cos(ro), np.sin(ro)
    for q in D:
        x_, y_ = q[0] * c - q[1] * s, q[0] * s + q[1] * c
        d = tx * x_[:, None] + ty * y_[:, None] + nn * q[2]
        tri, ray, hp = SC.i.intersects_id(o, d, multiple_hits=False, return_locations=True)
        w = np.zeros(len(v))
        w[ray] = np.clip(1 - np.linalg.norm(hp - o[ray], axis=1) / 4.5, 0, 1)
        occ += w
    B[ok] = 1 - occ / len(D)
    return i0, A_.reshape(i1 - i0, M_), B.reshape(i1 - i0, M_)


def melt(v):
    """join neighbouring triangles that lie in one plane: the same surface with less work for the physics engine"""
    import bmesh
    bm = bmesh.new()
    q, k = np.unique(np.round(v, 3), axis=0, return_inverse=True)
    vs = [bm.verts.new(p) for p in q]
    for t in k.reshape(-1, 3):
        if len(set(t)) == 3:
            try:
                bm.faces.new([vs[i] for i in t])
            except ValueError:                      # the back of a two-sided sheet needs corners of its own
                bm.faces.new([bm.verts.new(q[i]) for i in t])
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm, angle_limit=.015, use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    o = np.array([[p.co[:] for p in f.verts] for f in bm.faces], float).reshape(-1, 3)
    bm.free()
    return o


def coarse(s, kind, k=0):
    """a tree reduced to a few smooth clumps and a three-sided stem, for more than a hundred metres away"""
    from scipy.cluster.vq import kmeans2
    from scipy.spatial import cKDTree
    bark = s['uv2'][:, 0] > .4 if kind != 'bamboo' else np.zeros(len(s['v']), bool)
    v, n, c = s['v'][~bark], s['n'][~bark], s['c'][~bark]
    k = k or dict(pine=4, bamboo=2, poplar=2, plum=2, persimmon=2).get(kind, 3)
    w = v * ([1, 1.6, 1] if kind in ('pine', 'poplar') else [1, .25, 1] if kind == 'bamboo' else [1, 1, 1])
    if kind.startswith('bush'):
        k = 1
    _, lab = kmeans2(w, k, seed=3, minit='++')
    iv, jf = F.ico(0)
    tr = cKDTree(np.c_[v, n * 1.2])
    E = []
    for i in range(k):
        q = v[lab == i]
        if len(q) >= 4:
            lo, hi = np.percentile(q, 4, 0), np.percentile(q, 96, 0)
            E.append(((lo + hi) / 2, np.maximum((hi - lo) / 2 * 1.12, .25)))
    out = dict(v=[], n=[], c=[], uv2=[], f=[])
    o = 0
    for i, (m, r) in enumerate(E):
        p = m + iv * r
        nn = nz(nz(iv / r) * .7 + nz(p - v.mean(0) + [0, .8, 0]) * .5)
        hid = np.zeros(len(p), bool)
        for j, (m2, r2) in enumerate(E):
            if j != i:
                hid |= (((p - m2) / (r2 * .92)) ** 2).sum(1) < 1
        f = jf[~hid[jf].all(1)]
        _, near = tr.query(np.c_[p, nn * 1.2], 6)
        out['v'].append(p); out['n'].append(nn); out['c'].append(c[near].mean(1)); out['uv2'].append(np.tile([[0, .15]], (len(p), 1))); out['f'].append(f + o)
        o += len(p)
    if bark.any() and not kind.startswith('bush'):
        b, bc = s['v'][bark], s['c'][bark]
        y0, y1 = b[:, 1].min(), v[:, 1].mean()
        a = np.arange(3) * 2.0944
        rr = np.abs(b[b[:, 1] < y0 + .8] - b[b[:, 1] < y0 + .8].mean(0))[:, [0, 2]].max() * .62
        top = b[np.abs(b[:, 1] - y1).argmin()] * [1, 0, 1]
        p = np.vstack([np.c_[np.cos(a) * rr, np.full(3, y0), np.sin(a) * rr], np.c_[np.cos(a) * rr * .6 + top[0], np.full(3, y1), np.sin(a) * rr * .6 + top[2]]])
        f = np.array([t for i in range(3) for t in ((i, i + 3, (i + 1) % 3), ((i + 1) % 3, i + 3, (i + 1) % 3 + 3))])
        out['v'].append(p); out['n'].append(nz(np.c_[np.cos(np.r_[a, a]), np.full(6, .2), np.sin(np.r_[a, a])])); out['c'].append(np.tile(bc.mean(0), (6, 1))); out['uv2'].append(np.tile([[1, 0]], (6, 1))); out['f'].append(f + o)
    out = {a: np.concatenate(b) for a, b in out.items()}
    return dict(out, uv=np.zeros((len(out['v']), 2)))


def WL(x, z):
    """water level or -99"""
    lk, st = W.at('lake', x, z), W.at('stream', x, z)
    return np.where(lk < 1.25, LAKE['level'], np.where(st < 3, W.at('slvl', x, z), -99.))


def ribbon(C, wid, y, uv2=None, col=None, across=5):
    """strip along points C (n,2) with heights y; UV = across, metres along"""
    C = np.asarray(C, float)
    t = nz(np.gradient(C, axis=0))
    s = np.stack([-t[:, 1], t[:, 0]], 1)
    u = np.linspace(-1, 1, across)
    n = len(C)
    v = np.zeros((n, across, 3))
    v[..., [0, 2]] = C[:, None] + s[:, None] * u[None, :, None] * np.broadcast_to(wid, (n,))[:, None, None]
    v[..., 1] = np.asarray(y).reshape(n, -1)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.c_[C, np.asarray(y).reshape(n, -1).mean(1)], axis=0), axis=1))]
    uv = np.stack([np.broadcast_to(u * .5 + .5, (n, across)), np.broadcast_to(d[:, None], (n, across))], -1)
    f = grid_faces(n, across)
    w = v.reshape(-1, 3)
    if np.cross(w[f[:, 1]] - w[f[:, 0]], w[f[:, 2]] - w[f[:, 0]])[:, 1].sum() < 0:
        f = f[:, ::-1]
    nn = np.tile([0., 1, 0], (n * across, 1))
    return dict(v=w, n=nn, uv=uv.reshape(-1, 2), uv2=np.zeros((n * across, 2)) if uv2 is None else np.repeat(uv2, across, 0), c=np.ones((n * across, 4)) if col is None else np.repeat(col, across, 0), f=f)


def water(W):
    out = []
    lx, lz = LAKE['c']
    g = 2.5
    x, z = np.arange(lx - 92, lx + 92 + g, g), np.arange(lz - 66, lz + 66 + g, g)
    X, Z = np.meshgrid(x, z)
    ok = (W.at('lake', X, Z) < 1.24) & (W.h_(X, Z) < LAKE['level'] + .5)
    q = ok[:-1, :-1] | ok[1:, 1:] | ok[:-1, 1:] | ok[1:, :-1]
    i = np.arange(X.size).reshape(X.shape)
    a, b, c, d = i[:-1, :-1][q], i[:-1, 1:][q], i[1:, :-1][q], i[1:, 1:][q]
    f = np.concatenate([np.stack([a, c, d], 1), np.stack([a, d, b], 1)])
    v = np.stack([X, np.full(X.shape, LAKE['level']), Z], -1).reshape(-1, 3)
    if np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]])[1] < 0:
        f = f[:, ::-1]
    k, inv = np.unique(f, return_inverse=True)
    out.append(('w_lake', dict(v=v[k], n=np.tile([0., 1, 0], (len(k), 1)), uv=v[k][:, [0, 2]], uv2=np.zeros((len(k), 2)), c=np.ones((len(k), 4)), f=inv.reshape(-1, 3))))
    p = spline(STREAM, 24)
    k = (np.hypot((p[:, 0] - lx) / LAKE['r'][0], (p[:, 1] - lz) / LAKE['r'][1]) > .86) & (W.at('rim', p[:, 0], p[:, 1]) > .8)
    p = p[k]
    t = nz(np.gradient(p[:, :2], axis=0))
    out.append(('w_stream', ribbon(p[:, :2], p[:, 3] + 2.6, p[:, 2] + .012, uv2=t * np.clip(np.linspace(0, 1.4, len(p)) * 8, 0, 1.4)[:, None])))
    # off the edge of the island into the clouds
    e, d = p[-1], t[-1]
    s = np.linspace(0, 1, 26)
    C = e[:2] + d[None] * (2.2 + 9 * s ** .55)[:, None] - d[None] * 2.4
    y = e[2] + .02 - 150 * s ** 1.55
    out.append(('w_fall_rim', ribbon(C, lerp(e[3] + 1.0, e[3] + 5, s), y, col=np.stack([np.clip((1 - s) * 2.2, 0, 1), s, s * 0, s * 0 + 1], 1), across=7)))
    # mist falls: down the stepped cliffs of Mago peak into the lake
    from scipy.ndimage import gaussian_filter
    hs = gaussian_filter(W.h, 5)
    gz, gx = np.gradient(hs, SIZE / N)
    q = np.array([-84., -204.])
    path = [q.copy()]
    vel = np.zeros(2)
    for _ in range(400):
        a = np.array([W.at(gx, *q), W.at(gz, *q)]).ravel()
        vel = nz((vel * .75 + nz(-(a + 1e-6)[None])[0] * .25 + np.array([.10, .01]))[None])[0]
        q = q + vel * .8
        path.append(q.copy())
        if W.at('lake', *q) < .93 and W.h_(*q) < LAKE['level'] - .8:
            break
    path = np.array(path)
    path = np.stack([gaussian_filter1d(path[:, i], 4, mode='nearest') for i in (0, 1)], 1)
    t = nz(np.gradient(path, axis=0))
    sd = np.stack([-t[:, 1], t[:, 0]], 1)
    wd = lerp(2.2, 4.2, np.linspace(0, 1, len(path)))
    y = np.max([W.h_(path[:, 0] + sd[:, 0] * wd * u, path[:, 1] + sd[:, 1] * wd * u) for u in (-.55, -.2, .2, .55)], axis=0) + .22
    y = np.maximum(np.minimum.accumulate(y), LAKE['level'] + .02)
    s = np.linspace(0, 1, len(path))
    out.append(('w_fall_mago', ribbon(path, wd, y, col=np.stack([np.clip(s * 12, 0, 1) * np.clip((1 - s) * 20, 0, 1), s * 0, s * 0, s * 0 + 1], 1), across=5)))
    print('mist falls', path[0].round(), path[-1].round(), y[0].round(1), y[-1].round(1), 'steepest', np.abs(np.diff(y)).max().round(1))
    return out


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    W = L.World(f'{WORK}/terrain.npz')
    static, dyn, inst, mk = L.build(W)
    log('placed', len(static), 'pieces,', len(inst), 'plants')
    cx = get_context('fork')
    # plants
    jobs = [(k, v, q) for k, n in KINDS.items() for v in range(n) for q in (0, 1, 2) if not (q == 2 and (k.startswith('bush') or k in ('mushroom', 'reeds', 'lotus')))] + [('giant', 0, q) for q in (0, 1, 2)]
    with cx.Pool(4) as p:
        res = {a: (s, d, c) for a, s, d, c in p.map(bake_plant, jobs, chunksize=4)}
    P = Pack(WORK)
    for a, (s, d, c) in res.items():
        if a[2] < 2 or a[0] == 'giant':
            P.mesh(f'{a[0]}_{a[1]}_{a[2]}', d)
            if c is not None:
                P.mesh(f'{a[0]}_{a[1]}_{a[2]}_c', c)
    P.save('plants')
    log('plants baked:', {k: [len(res[(k, 0, q)][1]['f']) + (len(res[(k, 0, q)][2]['f']) if res[(k, 0, q)][2] else 0) for q in (0, 1, 2) if (k, 0, q) in res] for k in (*KINDS, 'giant')})
    # distant trees take over the mean colour and sunlight of the detailed ones, so that nothing jumps when they swap
    sheet = np.asarray(Image.open(f'{WORK}/leaf_cards.png').convert('RGBA'), float) / 255.
    sheet = sheet.reshape(-1, 512, 512, 4) if sheet.shape[1] == 512 else sheet.reshape(-1, sheet.shape[1], sheet.shape[1], 4)
    mean_ = [(q[..., :3] * q[..., 3:] ** 2).sum((0, 1)) / (q[..., 3] ** 2).sum() for q in sheet]
    for (k, v, q), (s, d, c) in list(res.items()):
        if q != 2 or (k, v, 1) not in res or res[(k, v, 1)][2] is None:
            continue
        near, leaf = res[(k, v, 1)][2], d['uv2'][:, 0] < .4 if k != 'bamboo' else d['uv2'][:, 1] > .3
        tri = lambda m: np.linalg.norm(np.cross(m['v'][m['f'][:, 1]] - m['v'][m['f'][:, 0]], m['v'][m['f'][:, 2]] - m['v'][m['f'][:, 0]]), axis=1)
        out = near['n'][near['f'][:, 0]]                        # only what faces outwards is seen
        w = tri(near) * np.clip((out * nz(near['v'][near['f'][:, 0]] - near['v'].mean(0))).sum(1), .05, 1)
        L_ = near['uv2'][near['f'][:, 0], 0].astype(int)
        A_ = near['c'][near['f']].mean(1)
        want = np.r_[((A_[:, :3] * np.array(mean_)[L_]) * w[:, None]).sum(0) / w.sum(), (A_[:, 3] * w).sum() / w.sum()]
        lf = leaf[d['f'][:, 0]]
        w2, B_ = tri(d)[lf], d['c'][d['f'][lf]].mean(1)
        got = (B_ * w2[:, None]).sum(0) / w2.sum()
        lum = d['c'][leaf][:, :3] @ [.4, .5, .1]
        d['c'][leaf] = np.clip(np.c_[want[:3] * (1 + .5 * (lum / (got[:3] @ [.4, .5, .1]) - 1))[:, None], d['c'][leaf][:, 3] * np.clip(want[3] / got[3], .5, 1.6)], 0, 1)
        if v == 0:
            log('far tint', k, (want / got).round(2))
    # static scenery: soups in world space
    parts = []
    for K, M_ in static:
        s = K.soup()
        o = (M_ @ [0, 0, 0, 1])[:3] if not np.allclose(M_, np.eye(4)) else s['v'].mean(0)
        v = s['v'] @ M_[:3, :3].T + M_[:3, 3]
        k = np.cbrt(abs(np.linalg.det(M_[:3, :3])))
        parts.append(dict(s, v=v, n=nz(s['n'] @ np.linalg.inv(M_[:3, :3])), r=s['r'] * k, g=np.full(len(v), int((o[0] + 400) // CH) * 100 + int((o[2] + 400) // CH)), g2=np.full(len(v), int((o[0] + 400) // 40) * 100 + int((o[2] + 400) // 40) + 20000)))
    dy = {}
    for k, (K, M_) in dyn.items():
        if K is None:
            continue
        s = K.soup()
        dy[k] = (s, M_)
    # occluders
    occ = [p['v'] for p in parts] + [s['v'] @ M_[:3, :3].T + M_[:3, 3] for k, (s, M_) in dy.items() if k not in ('wheel',)]
    for kind, v, x, y, z, sc in inst:
        q = 1
        s_ = res[(kind, v, q)][0]
        k_ = (s_['l'] < 100) | (np.arange(len(s_['l'])) // 3 % 4 == 0)          # one card triangle in four casts shade
        occ.append(s_['v'][k_] * sc + [x, y, z])
    g_ = dyn['ginkgo'][1]
    occ.append(res[('giant', 0, 1)][0]['v'] + g_[:3, 3])
    G = 1.25
    n = int(SIZE / G) + 1
    a = np.arange(n) * G - SIZE / 2
    X, Z = np.meshgrid(a, a)
    H = W.at(W.h, X, Z)
    R = W.at('rim', X, Z)
    vv = np.stack([X, H, Z], -1)
    q = np.stack([vv[:-1, :-1], vv[1:, 1:], vv[:-1, 1:], vv[:-1, :-1], vv[1:, :-1], vv[1:, 1:]], 2)
    inside = (R[:-1, :-1] > -1) | (R[1:, 1:] > -1)
    terr = q[inside].reshape(-1, 3)
    SC = Scene(np.vstack(occ + [terr]))
    log('occluders', sum(len(o) for o in occ) // 3, 'terrain', len(terr) // 3)
    # light static
    S = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    order = np.argsort(S['g'], kind='stable')
    S = {k: v[order] for k, v in S.items()}
    cut = np.array_split(np.arange(len(S['v']) // 3), 16)
    rng = [(c[0] * 3, c[-1] * 3 + 3) for c in cut]
    with cx.Pool(4) as p:
        o = p.map(shade_chunk, [(S['v'][i:j], S['n'][i:j], 8 if FAST else 20, 2.6) for i, j in rng], chunksize=1)
    vis, ao = np.concatenate([a for a, b in o]), np.concatenate([b for a, b in o])
    log('static lit', len(vis) // 3, 'tris')
    P = Pack(WORK)
    tier = np.where(S['r'] > 1.5, 0, np.where(S['r'] > .45, 1, 2))
    col = []
    for key, ts in (('g', (0,)), ('g2', (1, 2))):
        for g, t in [(g, t) for g in np.unique(S[key]) for t in ts]:
            m = (S[key] == g) & (tier == t)
            if m.any():
                d = finish({k: v[m] for k, v in S.items()}, vis[m], ao[m])
                P.mesh(f'c{g:04d}_{t}', d, tier=t)
    for k, (s, M_) in dy.items():
        v, nn = s['v'] @ M_[:3, :3].T + M_[:3, 3], nz(s['n'] @ np.linalg.inv(M_[:3, :3]))
        a, b = light(v, nn, SC, 16, 3., 5, bias=.03) if k not in ('wheel', 'mochi') else (np.ones(len(v)), np.ones(len(v)))
        P.mesh('d_' + k, finish(s, a, b), xf=M_[:3].T.ravel().round(4).tolist())
    # far trees, merged; UV carries the tree position so the shader can hide those drawn in detail
    far, fk = {}, {}
    for kind, v, x, y, z, sc in inst:
        if (kind, v, 2) not in res:
            continue
        s = res[(kind, v, 2)][1]
        far.setdefault((int((x + 384) // 128), int((z + 384) // 128)), []).append((s, x, y, z, sc))
        fk.setdefault((int((x + 384) // 128), int((z + 384) // 128)), []).append(kind)
    low = {}
    for (i, j), l in far.items():
        kd_ = fk[(i, j)]
        lo_ = []
        for (s, x, y, z, k), kd in zip(l, kd_):
            if id(s) not in low:
                low[id(s)] = coarse(s, kd)
            lo_.append((low[id(s)], x, y, z, k))
        for pre, L_ in (('f', l), ('g', lo_)):
            d = dict(v=np.concatenate([s['v'] * k + [x, y, z] for s, x, y, z, k in L_]), n=np.concatenate([s['n'] for s, *_ in L_]), uv=np.concatenate([np.tile([[x, z]], (len(s['v']), 1)) for s, x, y, z, k in L_]), uv2=np.concatenate([s['uv2'] for s, *_ in L_]).copy(),
                     c=np.concatenate([s['c'] for s, *_ in L_]).copy())
            bark = d['uv2'][:, 0] > .4
            d['c'][bark, :3] *= [.46, .36, .30]
            d['uv2'][:, 0] = np.concatenate([np.full(len(s['v']), 6.2 if kd == 'bamboo' else 8.0) for (s, *_), kd in zip(L_, kd_)])
            o = np.cumsum([0] + [len(s['v']) for s, *_ in L_])
            d['f'] = np.concatenate([s['f'] + o[q] for q, (s, *_) in enumerate(L_)])
            P.mesh(f'{pre}_{i}_{j}', d)
    for name, d in water(W):
        P.mesh(name, d)
    # collision
    ck = S['k'] & (S['w'] < .02)
    c = S['v'][ck]
    cg = S['g'][ck]
    trunk = dict(ginkgo=.30, maple=.26, maple2=.26, zelk=.32, pine=.28, plum=.2, poplar=.16, willow=.3, persimmon=.2, bamboo=.0)
    pr = []
    for kind, v, x, y, z, sc in inst:
        k = trunk.get(kind, 0)
        if k:
            b = cyl(k * sc, k * sc * .8, 3.2, 6, x, y - .3, z)
            pr.append(b.v[b.f].reshape(-1, 3))
    b = cyl(1.5, 1.2, 7, 12, g_[0, 3], g_[1, 3] - .3, g_[2, 3])
    pr.append(b.v[b.f].reshape(-1, 3))
    pr = np.concatenate(pr)
    pg = (((pr.reshape(-1, 3, 3).mean(1)[:, 0] + 400) // CH) * 100 + (pr.reshape(-1, 3, 3).mean(1)[:, 2] + 400) // CH).astype(int).repeat(3)
    for k in ('altar', 'rim'):
        s, M_ = dy[k]
        v = (s['v'] @ M_[:3, :3].T + M_[:3, 3])[s['k']]
        pr = np.vstack([pr, v])
        pg = np.r_[pg, np.full(len(v), 9900 + (k == 'rim'))]
    c, cg = np.vstack([c, pr]), np.r_[cg, pg]
    before = len(c) // 3
    for g in np.unique(cg):
        v = melt(c[cg == g])
        before -= len(v) // 3
        P.m.append(dict(name=f'k{g:04d}', col=P.arr(v.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3), 'f4'), nf=len(v) // 3))
    P.save('static')
    ns = {t: sum(m['nf'] for m in P.m if m.get('tier') == t) for t in (0, 1, 2)}
    log('static tris by tier', ns, 'far', sum(m['nf'] for m in P.m if m['name'][0] == 'f'), 'coarse', sum(m['nf'] for m in P.m if m['name'][0] == 'g'), 'collision', len(c) // 3 - before, 'of', len(c) // 3)
    # terrain light map
    M_ = 1024 if FAST else 2048
    rows = np.linspace(0, M_, 33).astype(int)
    with cx.Pool(4) as p:
        o = p.map(terrain_rows, [(rows[i], rows[i + 1], M_) for i in range(32)], chunksize=1)
    A_, B_ = np.vstack([a[1] for a in o]), np.vstack([a[2] for a in o])
    B_ = gaussian_filter(B_, 1.2 * M_ / 1024)
    A_ = gaussian_filter(A_, .8)
    log('terrain lit')
    # maps
    n_ = W.g['n']
    b8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    info = W.g['info']
    Image.fromarray(b8(W.g['col'])).save(f'{OUT}/ground_col.png')
    Image.fromarray(b8(np.stack([n_[..., 0] * .5 + .5, n_[..., 2] * .5 + .5, info[..., 3]], -1))).save(f'{OUT}/ground_nrm.png')
    gr0 = info[..., 0]
    sh = lambda a: a.reshape(1024, M_ // 1024, 1024, M_ // 1024).mean((1, 3))
    Image.fromarray(b8(np.stack([A_, B_, np.kron(gr0, np.ones((M_ // 1024,) * 2))], -1))).save(f'{OUT}/ground_light.png')
    # plants near things: no grass under houses, trunks and rocks
    gr = info[..., 0].copy()
    occu = np.zeros((1024, 1024), bool)
    v = S['v'][S['k'] & (S['r'] > .3)]
    v = v.reshape(-1, 3, 3)
    pts = np.concatenate([v.reshape(-1, 3), v.mean(1), (v + v[:, [1, 2, 0]]).reshape(-1, 3) / 2])
    hh = W.h_(pts[:, 0], pts[:, 2])
    pts = pts[(pts[:, 1] < hh + 1.0) & (pts[:, 1] > hh - .5)]
    ij = ((pts[:, [0, 2]] + SIZE / 2) / SIZE * 1024).astype(int).clip(0, 1023)
    occu[ij[:, 1], ij[:, 0]] = True
    from scipy.ndimage import binary_closing, binary_dilation
    occu = binary_dilation(binary_closing(occu, iterations=2), iterations=1)
    gr[occu] = 0
    Image.fromarray(b8(np.stack([gr, info[..., 1], np.where(gr > .1, info[..., 2], 0), sh(A_) * np.clip((n_ @ SUN - .02) / .28, 0, 1)], -1)), 'RGBA').save(f'{OUT}/ground_mask.png')
    c8 = np.minimum((np.arange(1024) * 80) // 1024, 79)
    tl = np.zeros((80, 80, 3))
    for k, q in enumerate((gr * (1 - .72 * info[..., 1]), gr * info[..., 1], np.where(gr > .1, info[..., 2], 0))):
        np.maximum.at(tl[..., k], (c8[:, None].repeat(1024, 1), c8[None].repeat(1024, 0)), q)
    b8(tl).tofile(f'{WORK}/tiles.bin')
    np.clip(W.h, 0, 160).astype('f4').tofile(f'{WORK}/h1024.bin')
    wl = WL(X, Z)
    np.where(H < wl - .02, wl, -99.).astype('f4').tofile(f'{WORK}/w513.bin')
    # terrain grid for meshes and collision
    H.astype('f4').tofile(f'{WORK}/h513.bin')
    R.astype('f4').tofile(f'{WORK}/r513.bin')
    names = sorted({(k, v) for k, v, *_ in inst})
    json.dump(dict(names=[f'{k}_{v}' for k, v in names], at=[[names.index((k, v)), round(x, 2), round(y, 2), round(z, 2), round(s, 3)] for k, v, x, y, z, s in inst], giant=[round(float(q), 3) for q in g_[:3, 3]]), open(f'{WORK}/inst.json', 'w'))
    json.dump(mk, open(f'{WORK}/markers.json', 'w'), default=float)
    log('done')
