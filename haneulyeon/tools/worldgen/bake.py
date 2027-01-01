"""Assemble a land: ground, chunks, shadows, occlusion, terrain maps.  python bake.py <land> <work dir> <out dir> [fast]   (lands/<land>/ holds plan, terrain and layout)"""
import json
import os
import sys
import time
from multiprocessing import get_context
import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, binary_dilation, gaussian_filter, zoom
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lands', sys.argv[1]))
from mapbase import *
from kit import *
import flora as F
import terrain
import layout as L
from place import World
from export import Scene, light, sky, finish, finish_cards, finish_clear
from pack import Pack

WORK, OUT = sys.argv[2], sys.argv[3]
FAST = len(sys.argv) > 4
t0 = time.time()
log = lambda *a: print(f'[{time.time() - t0:5.1f}s]', *a, flush=True)
CH = 80.
LOW = ('bush', 'mushroom', 'reeds', 'lotus', 'low_')          # low growth: no pictures for the horizon


# ------------------------------------------------------------------ plants
KINDS = L.KINDS


def plant(kind, v, q):
    if kind in F.MAKE:
        return F.MAKE[kind](v, q)
    return F.bush(kind[5:], v, q) if kind.startswith('bush') else F.tree(kind, v, q)


def bake_plant(a):
    kind, v, q = a
    K = F.GIANT[mk['giant'][0]](q) if kind == 'giant' else plant(kind, v, q)
    s = K.soup()
    g = 60.
    o_ = s['v'][s['l'] < 100]
    sc = Scene(np.vstack([o_, np.array([(-g, 0, -g), (g, 0, g), (g, 0, -g), (-g, 0, -g), (-g, 0, g), (g, 0, g)], float)]))
    vis, ao = light(s['v'], s['n'], sc, 14, 2.2 if kind != 'giant' else 5., 5, bias=.06 if kind not in ('mushroom', 'lotus') else .02, spread=.07)
    vis, ao = F.soften(s, vis, ao)
    leafy = s['w'] > .05
    vis = np.where(leafy, .12 + .98 * vis, vis)
    ao = np.where(leafy, .46 + .54 * ao, ao)
    k = s['l'] >= 100
    sub = lambda m: ({x: y[m] for x, y in s.items()}, vis[m], ao[m])
    return a, s, finish(*sub(~k)), finish_cards(*sub(k)) if k.any() else None


def shade_chunk(a):
    """light one group of static corners"""
    v, n, rays, dist = a
    return light(v, n, SC, rays, dist, 5, bias=.03, spread=.03)


def open_chunk(a):
    return sky(*a, SC)


def terrain_rows(a):
    i0, i1, M_ = a
    ax = (np.arange(M_) + .5) / M_ * SIZE - SIZE / 2
    X, Z = np.meshgrid(ax, ax[i0:i1])
    y = W.at(W.h, X, Z)
    wl = W.wl(X, Z)
    y = np.maximum(y, wl)
    n = np.stack([W.at(W.g['n'][..., k], X, Z) for k in range(3)], -1)
    n = np.where((y <= wl + 1e-6)[..., None], [0, 1, 0], n)
    rim = W.at('rim', X, Z).ravel()
    ok = rim > -2
    v, nn = np.stack([X, y, Z], -1).reshape(-1, 3)[ok], nz(n.reshape(-1, 3))[ok]
    r = np.random.default_rng(i0)
    vis = np.zeros(len(v))
    o = v + nn * (.10 + .45 * (rim[ok] < 4.5))[:, None]                    # the strip on the rim lies a little above the ground: it must not shade what it covers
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


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    src = [f'{here}/{q}' for q in ('mapbase.py', 'ground.py', f'lands/{sys.argv[1]}/plan.py', f'lands/{sys.argv[1]}/terrain.py')]
    if not os.path.exists(f'{WORK}/terrain.npz') or max(map(os.path.getmtime, src)) > os.path.getmtime(f'{WORK}/terrain.npz'):
        terrain.main(WORK)
        log('ground shaped')
    W = World(f'{WORK}/terrain.npz')
    static, dyn, inst, mk = L.build(W)
    big = mk['giant']                                  # kind, x, y, z of the one great tree
    FAR = [k for k in KINDS if not k.startswith(LOW)]            # kinds that stand on the horizon
    log('placed', len(static), 'pieces,', len(inst), 'plants')
    cx = get_context('fork')
    # plants
    jobs = [(k, v, q) for k, n in KINDS.items() for v in range(n) for q in (0, 1)] + [('giant', 0, q) for q in (0, 1)]
    with cx.Pool(4) as p:
        res = {a: (s, d, c) for a, s, d, c in p.map(bake_plant, jobs, chunksize=4)}
    P = Pack(WORK)
    for a, (s, d, c) in res.items():
        P.mesh(f'{a[0]}_{a[1]}_{a[2]}', d)
        if c is not None:
            P.mesh(f'{a[0]}_{a[1]}_{a[2]}_c', c)
    P.save('plants')
    ext = []                                            # frames of the pictures taken for the horizon
    for k, v in [(k, min(v, KINDS[k] - 1)) for k in FAR for v in (0, 1)] + [('giant', 0)]:
        q = res[(k, v, 0)][0]['v']
        y0 = -.35 if k != 'giant' else -1.
        ext.append([f'{k}_{v}_0', round(float(max(np.hypot(q[:, 0], q[:, 2]).max() + .45, (q[:, 1].max() + .6 - y0) / 2)), 3), y0])
    json.dump(ext, open(f'{WORK}/far.json', 'w'))
    log('plants baked:', {k: [len(res[(k, 0, q)][1]['f']) + (len(res[(k, 0, q)][2]['f']) if res[(k, 0, q)][2] else 0) for q in (0, 1) if (k, 0, q) in res] for k in (*KINDS, 'giant')})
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
        s = K.soup()
        dy[k] = (s, M_)
    # occluders
    occ = [p['v'] for p in parts] + [s['v'] @ M_[:3, :3].T + M_[:3, 3] for k, (s, M_) in dy.items() if k not in getattr(L, 'GHOST', L.MOVING[:1])]
    for kind, v, x, y, z, sc in inst:
        q = 1
        s_ = res[(kind, v, q)][0]
        k_ = (s_['l'] < 100) | (np.arange(len(s_['l'])) // 3 % 4 == 0)          # one card triangle in four casts shade
        occ.append(s_['v'][k_] * sc + [x, y, z])
    occ.append(res[('giant', 0, 1)][0]['v'] + big[1:])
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
    if getattr(L, 'COVER', False):                     # snow lies where the sky is open: kept as a negative wind weight
        with cx.Pool(4) as p:
            k = np.concatenate(p.map(open_chunk, [(S['v'][i:j], S['n'][i:j]) for i, j in rng], chunksize=1))
        S['w'] = np.where(S['w'] > .01, S['w'], -k)
    log('static lit', len(vis) // 3, 'tris')
    P = Pack(WORK)
    tier = np.where(S['r'] > 1.5, 0, np.where(S['r'] > .45, 1, 2))
    col = []
    clear = S['l'] >= CRYSTAL
    for key, ts in (('g', (0,)), ('g2', (1, 2))):
        for g, t in [(g, t) for g in np.unique(S[key]) for t in ts]:
            m = (S[key] == g) & (tier == t) & ~clear
            if m.any():
                d = finish({k: v[m] for k, v in S.items()}, vis[m], ao[m])
                P.mesh(f'c{g:04d}_{t}', d, tier=t)
    for g, t in [(g, t) for g in np.unique(S['g'][clear]) for t in (0, 1)]:          # clear ice has its own material
        m = clear & (S['g'] == g) & (np.minimum(tier, 1) == t)
        if m.any():
            P.mesh(f'i{g:04d}_{t}', finish_clear({k: v[m] for k, v in S.items()}, vis[m], ao[m]), tier=t)
    for k, (s, M_) in dy.items():
        v, nn = s['v'] @ M_[:3, :3].T + M_[:3, 3], nz(s['n'] @ np.linalg.inv(M_[:3, :3]))
        a, b = light(v, nn, SC, 16, 3., 5, bias=.03) if k not in L.MOVING else (np.ones(len(v)), np.ones(len(v)))
        ic = s['l'] >= CRYSTAL
        for m, q in ((~ic, ''), (ic & (s['l'] % 1 < .25), '_c'), (ic & (s['l'] % 1 > .25), '_g')):
            if m.any():
                P.mesh(f'd_{k}{q}', (finish if q == '' else finish_clear)({a_: v_[m] for a_, v_ in s.items()}, a[m], b[m]), xf=M_[:3].T.ravel().round(4).tolist())
    # far trees: one upright picture each (dev/bake_far.gd paints them), merged per block
    far = {}
    for kind, v, x, y, z, sc in inst:
        if kind in FAR:
            far.setdefault((int((x + 384) // 128), int((z + 384) // 128)), []).append((FAR.index(kind) * 2 + v % 2, x, y, z, sc, 6.2 if kind == 'bamboo' else 8.0))
    far.setdefault((int((big[1] + 384) // 128), int((big[3] + 384) // 128)), []).append((len(FAR) * 2, *big[1:], 1., 15.0))
    r = np.random.default_rng(4)
    for (i, j), l in far.items():
        l = np.array(l, float)
        e = np.array([ext[int(k)][1:] for k in l[:, 0]])                        # half width of the square picture, lower edge
        n = len(l)
        hw = e[:, 0] * l[:, 4]
        y0 = l[:, 2] + e[:, 1] * l[:, 4]
        v = np.stack([np.stack([l[:, 1], y0 + (0 if c < 2 else 1) * 2 * hw, l[:, 3]], 1) for c in range(4)], 1).reshape(-1, 3)
        side = np.stack([hw * s_ for s_ in (-1, 1, 1, -1)], 1)
        tint = 1 + (r.random((n, 1)) - .5) * .16 + (r.random((n, 3)) - .5) * .05
        P.mesh(f'f_{i}_{j}', dict(v=v, n=np.tile([[0., 1., 0.]], (n * 4, 1)), uv=np.tile([[0, 1], [1, 1], [1, 0], [0, 0]], (n, 1)).astype(float), uv2=np.stack([np.repeat(l[:, 0] * 8, 4), side.ravel()], 1),
                                  c=np.repeat(np.c_[np.clip(tint / 1.25, 0, 1), l[:, 5] / 25.5], 4, 0), f=(np.array([[(0, 1, 2), (0, 2, 3)]]) + (np.arange(n) * 4)[:, None, None]).reshape(-1, 3)), hw=float(hw.max()))
    for name, d in L.water(W):
        P.mesh(name, d)
    # collision
    ck = S['k'] & (S['w'] < .02)
    c = S['v'][ck]
    cg = S['g'][ck]
    pr = []
    for kind, v, x, y, z, sc in inst:
        k = F.TRUNK.get(kind, 0)
        if k:
            b = cyl(k * sc, k * sc * .8, 3.2, 6, x, y - .3, z)
            pr.append(b.v[b.f].reshape(-1, 3))
    b = cyl(1.5, 1.2, 7, 12, big[1], big[2] - .3, big[3])
    pr.append(b.v[b.f].reshape(-1, 3))
    pr = np.concatenate(pr)
    pg = (((pr.reshape(-1, 3, 3).mean(1)[:, 0] + 400) // CH) * 100 + (pr.reshape(-1, 3, 3).mean(1)[:, 2] + 400) // CH).astype(int).repeat(3)
    for k in L.SOLID:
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
    log('static tris by tier', ns, 'far trees', sum(m['nf'] for m in P.m if m['name'][0] == 'f') // 2, 'collision', len(c) // 3 - before, 'of', len(c) // 3)
    # terrain light map
    M_ = 1024 if FAST else 2048
    rows = np.linspace(0, M_, 33).astype(int)
    with cx.Pool(4) as p:
        o = p.map(terrain_rows, [(rows[i], rows[i + 1], M_) for i in range(32)], chunksize=1)
    A_, B_ = np.vstack([a[1] for a in o]), np.vstack([a[2] for a in o])
    B_ = gaussian_filter(B_, 1.2 * M_ / 1024)
    A_ = gaussian_filter(A_, .8)
    log('terrain lit')
    # beams of light: bright spots on shaded ground under trees
    q = M_ // 512
    a = A_.reshape(512, q, 512, q).mean((1, 3))
    m = gaussian_filter(a, 5)
    c = a * (m < .62) * (m > .12)
    r = np.random.default_rng(7)
    f = np.array([(x, z) for kind, v, x, y, z, sc in inst if kind in FAR and kind != 'poplar'])
    mk['shaft'] = []
    for i in r.permutation(np.flatnonzero(c.ravel() > .8)):
        z, x = (i // 512 + .5) * 1.25 - 320, (i % 512 + .5) * 1.25 - 320
        if len(mk['shaft']) >= 110:
            break
        if np.hypot(f[:, 0] - x, f[:, 1] - z).min() < 7 and all(np.hypot(x - o[0], z - o[2]) > 7 for o in mk['shaft']):
            mk['shaft'].append([round(x, 2), round(float(W.y(x, z)), 2), round(z, 2), round(9 + 4 * r.random(), 1), round(.7 + .8 * r.random(), 2)])
    # maps
    n_ = W.g['n']
    b8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    info = W.g['info']
    Image.fromarray(b8(W.g['col'])).save(f'{OUT}/ground_col.png')
    quarter = lambda a: a.reshape(256, 4, 256, 4, 3).mean((1, 3))
    Image.fromarray(b8(np.hstack([quarter(W.g['soil']), quarter(W.g['rock'])]))).save(f'{OUT}/ground_soil.png')
    Image.fromarray(b8(np.stack([n_[..., 0] * .5 + .5, n_[..., 2] * .5 + .5, W.g['rk']], -1))).save(f'{OUT}/ground_nrm.png')
    bare = zoom(gaussian_filter(W.g['bare'], .6), M_ / 1024, order=1, grid_mode=True, mode='nearest')
    sh = lambda a: a.reshape(1024, M_ // 1024, 1024, M_ // 1024).mean((1, 3))
    li = [A_, B_, bare]
    if 'ice' in W.g:                                     # where the stone is painted blue hang walls of ice: a soft mask of its own, eight bits of colour are far too coarse for it
        lin = lambda c: np.where(c < .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)
        q = gaussian_filter(np.clip((lin(W.g['rock'][..., 1]) - lin(W.g['rock'][..., 0]) - .085) * 14 / 1.5, 0, 1), 2.2)
        li.append(zoom(q, M_ / 1024, order=1, grid_mode=True, mode='nearest'))
    Image.fromarray(b8(np.stack(li, -1))).save(f'{OUT}/ground_light.png')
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
    occu = binary_dilation(binary_closing(occu, iterations=2), iterations=1)
    gr[occu] = 0
    Image.fromarray(b8(np.stack([gr, info[..., 1], np.where(gr > .1, info[..., 2], 0), sh(A_) * np.clip((n_ @ SUN - .02) / .28, 0, 1)], -1)), 'RGBA').save(f'{OUT}/ground_mask.png')
    c8 = np.minimum((np.arange(1024) * 80) // 1024, 79)
    tl = np.zeros((80, 80, 3))
    for k, q in enumerate((gr * (1 - .72 * info[..., 1]), gr * info[..., 1], np.where(gr > .1, info[..., 2], 0))):
        np.maximum.at(tl[..., k], (c8[:, None].repeat(1024, 1), c8[None].repeat(1024, 0)), q)
    b8(tl).tofile(f'{WORK}/tiles.bin')
    np.clip(W.h, -30, 400).astype('f4').tofile(f'{WORK}/h1024.bin')
    wl = W.wl(X, Z)
    np.where(H < wl - .02, wl, -99.).astype('f4').tofile(f'{WORK}/w513.bin')
    # terrain grid for meshes and collision
    H.astype('f4').tofile(f'{WORK}/h513.bin')
    R.astype('f4').tofile(f'{WORK}/r513.bin')
    (W.at('ice', X, Z) * 1.2 if 'ice' in W.g else H * 0).astype('f4').tofile(f'{WORK}/s513.bin')          # under ice the picture of the ground lies deeper than the ground one stands on
    names = sorted({(k, v) for k, v, *_ in inst})
    crown = {}                                          # where the leaves are: middle, half height, radius
    for k in FAR + ['giant']:
        q = res[(k, 0, 0)][0]
        c = q['v'][q['l'] >= 100]
        if len(c):
            a, b = np.percentile(c[:, 1], (3, 97))
            crown[k] = [round(float(x), 2) for x in ((a + b) / 2, (b - a) / 2, np.percentile(np.hypot(c[:, 0], c[:, 2]), 95))]
    json.dump(dict(crown=crown, names=[f'{k}_{v}' for k, v in names], at=[[names.index((k, v)), round(x, 2), round(y, 2), round(z, 2), round(s, 3)] for k, v, x, y, z, s in inst], giant=[round(float(q), 3) for q in big[1:]]), open(f'{WORK}/inst.json', 'w'))
    json.dump(mk, open(f'{WORK}/markers.json', 'w'), default=float)
    log('done')
