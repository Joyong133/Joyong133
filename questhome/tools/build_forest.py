#!/usr/bin/env python3
"""Lakeside camp in the woods. usage: build_forest.py CACHE TREES_DIR OUT_DIR   (run trees.py first)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
import OpenEXR
from trees import LAYERS
CACHE_, TR, OUT = sys.argv[1:4]
reset(CACHE_); h = Hsc(); rng = np.random.default_rng(11)
WATER = -.42; FIRE = Vector((-1.55, 2.75, 0))

# ---- terrain height, shared by everything that stands on it -------------------------------------
def shore(x): return 9.2 + 1.5 * np.sin(x * .16 + .6) + .8 * np.sin(x * .43 + 2) + np.maximum(0, np.abs(x) - 26) * .55      # pond begins here (y)
def hn(x, y): return np.sin(x * .11 + 1.3) * np.cos(y * .09 + .4) + .5 * np.sin(x * .23 + y * .19) + .25 * np.sin(x * .57 - y * .41 + 2)
def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x, y)
    base = -.05 + hn(x, y) * .10 * np.clip((r - 3) / 6, 0, 1) + hn(x * .7, y * .7) * .5 * np.clip((r - 12) / 30, 0, 1)
    side = np.clip((np.abs(x) - 9) / 60, 0, 1); back = np.clip((-y - 7) / 70, 0, 1); far = np.clip((y - 54) / 70, 0, 1)
    base = base + 9 * side ** 1.4 + 11 * back ** 1.3 + 16 * far ** 1.2
    s = shore(x); inpond = np.minimum(y - s, 53 - y + 2 * np.sin(x * .2)) ; k = np.clip((inpond + 2.2) / 3.4, 0, 1); k = k * k * (3 - 2 * k)
    return base * (1 - k) + (-1.35) * k
def in_pond(x, y, m=0.): return height(x, y) < WATER + .08 + m
def trail(x, y): return np.exp(-((x - 1.2 * np.sin(y * .22) - .6) / .85) ** 2) * (y < 1) + np.exp(-(np.hypot(x - FIRE.x, y - FIRE.y) / 1.7) ** 4) + .8 * np.exp(-(np.hypot(x - .1, y - 5.6) / 2.0) ** 4) + np.exp(-((np.abs(y - 3.2 + .3 * np.sin(x)) / .9) ** 2)) * np.clip(1 - np.abs(x) / 5, 0, 1) * .7

# ---- trees ----------------------------------------------------------------------------------------
near = [('sap_a', -6.6, 4.3, 1.15), ('sap_b', 7.2, 5.2, 1.2), ('fir_c', -9.2, 7.0, 1.0), ('small', 5.4, 7.3, 1.75), ('small', -8.4, .6, 1.95), ('sap_a', 8.6, .4, 1.3), ('sap_b', -5.6, -4.6, 1.15), ('small', 6.3, -4.2, 1.9), ('sap_a', 2.8, -8.2, 1.35), ('small', -2.9, -8.6, 2.1), ('fir_c', 10.8, 8.4, 1.05), ('sap_b', -11.0, 3.4, 1.3), ('small', -10.6, -3.8, 2.0), ('fir_c', 10.4, -4.4, 1.0)]
def ao_at(x, y):
    a = np.ones_like(x)
    for _, tx, ty, s in near: a *= 1 - .42 * np.exp(-((x - tx) ** 2 + (y - ty) ** 2) / (2.1 * s) ** 2) - .35 * np.exp(-((x - tx) ** 2 + (y - ty) ** 2) / .12)
    return a
ground = tex_src(CACHE_, 'ground', 'forrest_ground_01', 2.1, size=1024, block=6, rough=1., mean=(.105, .080, .050), sat=.7); ground.flags = TERRAIN; ground.nscale = 1.1
grass_t = tex_src(CACHE_, 'g2', 'leafy_grass', 2.1, size=1024, mean=(.066, .088, .026), sat=1.1); mud = tex_src(CACHE_, 'g3', 'mud_forest', 2.1, size=1024, mean=(.095, .062, .038))
nr, na = 84, 160; R = np.r_[0, np.geomspace(.35, 165, nr)]; A = np.linspace(0, 2 * np.pi, na, endpoint=False)
rr, aa = np.meshgrid(R, A, indexing='ij'); X, Y = rr * np.sin(aa), rr * np.cos(aa); Z = height(X, Y)
P = np.stack([X, Y, Z], -1); e = .05
N = np.stack([-(height(X + e, Y) - height(X - e, Y)) / (2 * e), -(height(X, Y + e) - height(X, Y - e)) / (2 * e), np.ones_like(X)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
tr_ = np.clip(trail(X, Y), 0, 1); wet = np.clip((height(X, Y) - WATER) / .35, 0, 1)
moss = np.clip(.42 + .30 * hn(X * 2.3, Y * 2.3) + .25 * np.clip((rr - 4) / 8, 0, 1), 0, 1)
col = np.stack([moss, np.clip(tr_ + (1 - wet) * .95, 0, 1), np.zeros_like(X), ao_at(X, Y) * (.72 + .28 * wet) * (1 - .30 * np.clip((rr - 14) / 20, 0, 1))], -1)
def tri_out(i0, i1):
    g = lambda i, j: (np.minimum(i, nr), j % na); T = []
    i, j = np.meshgrid(np.arange(i0, i1), np.arange(na), indexing='ij'); a, b, c, d = g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)
    q = [a, c, b, a, d, c]; I = np.stack([z[0] for z in q], -1).reshape(-1), np.stack([z[1] for z in q], -1).reshape(-1); return I
gl_ = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1)
bi = ground.add(h); gi = h.texture('b_g2', load_rgba(grass_t.base, 1024), True, 6); ni = h.texi['n_ground']; ai = h.texi['a_ground']
h.texture('terr_c', load_rgba(mud.base, 1024), True, 6)
tm = h.material('terrain', h.texi['b_ground'], ni, ai, gi, (1, 1, 1, 1), 1., 0., 0., 1.1, TERRAIN)
for nm, i0, i1 in (('terrain0', 0, 46), ('terrain1', 46, 66), ('terrain2', 66, nr)):
    I = tri_out(i0, i1); p, n, c = P[I], N[I], col[I]; t = np.tile([1., 0, 0, 1.], (len(p), 1)); uv = np.stack([p[:, 0], -p[:, 1]], 1) / 2.1
    nd = np.cross(p[1::3] - p[0::3], p[2::3] - p[0::3])[:, 2]; keep = np.repeat(np.abs(np.linalg.norm(np.cross(p[1::3] - p[0::3], p[2::3] - p[0::3]), axis=1)) > 1e-9, 3)
    assert (nd > -1e-9).all(), 'winding'
    h.node(nm, tm, h.mesh(gl_(p)[keep], gl_(n)[keep], t[keep], uv[keep], uv[keep] * 0, c[keep]))

# ---- near trees: card foliage plus simplified real trunks -------------------------------------------
meshes = {}
def card_tree(name):
    d = np.load(f'{TR}/card_{name}.npz', allow_pickle=True); con = name[:3] in ('fir', 'sap'); q, uv = d['pos'], d['uv']; n = len(q); top = q[:, :, 2].max()
    c = q.mean(1); axis = np.stack([np.zeros(n), np.zeros(n), c[:, 2]], 1); out = c - axis if con else c - d['center'] * np.array([1, 1, .8]); out[:, 2] += .35 * np.linalg.norm(out[:, :2], axis=1) + .1
    out /= np.linalg.norm(out, axis=1, keepdims=True); fn = np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-9; fn *= np.sign((fn * out).sum(1, keepdims=True) + 1e-9)
    nr_ = out * .72 + fn * .45; nr_ /= np.linalg.norm(nr_, axis=1, keepdims=True); rad = np.hypot(c[:, 0], c[:, 1]); lay = np.array([np.quantile(rad[np.abs(c[:, 2] - z) < top * .07 + .05], .92) for z in c[:, 2]]) + 1e-3
    ao = np.clip(.30 + .75 * np.clip(rad / lay, 0, 1.1) ** 1.3, .25, 1) if con else np.clip(.35 + .7 * np.linalg.norm((c - d['center']) / (np.std(c, axis=0) * 2.2), axis=1), .3, 1)
    k = np.array([0, 1, 2, 0, 2, 3]); pos = q[:, k].reshape(-1, 3); rep = lambda a: np.repeat(a, 6, 0); tan = rep((q[:, 1] - q[:, 0]) / (np.linalg.norm(q[:, 1] - q[:, 0], axis=1, keepdims=True) + 1e-9))
    colr = np.ones((n * 6, 4)); br = rep(rng.uniform(.8, 1.15, n)); colr[:, :3] = np.clip(br, 0, 1)[:, None]; colr[:, 2] = rep(rng.random(n)); colr[:, 3] = rep(ao); sway = np.clip(pos[:, 2] / top, 0, 1) ** 1.4 * .8 + rep(np.clip(rad / 4, 0, .2))
    u = uv[:, k].reshape(-1, 2); u = np.stack([u[:, 0], 1 - u[:, 1]], 1)
    src = Src('leaf_' + name, str(d['img']), None, None, flags=FOLIAGE | (0 if con else LEAF), size=1024 if con else 512, color=(1.25, 1.25, 1.15, 1), rough=.9)
    leaf = (src.add(h), h.mesh(gl_(pos), gl_(rep(nr_)), np.c_[gl_(tan), np.ones(len(tan))], u, u * 0, colr, np.clip(sway, 0, 1)))
    obs = []
    for i in range(3):
        if f'b{i}_P' not in d: break
        P_, N_, uv_, ix = d[f'b{i}_P'], d[f'b{i}_N'], d[f'b{i}_uv'], d[f'b{i}_ix']
        me = bpy.data.meshes.new('bark'); me.vertices.add(len(P_)); me.vertices.foreach_set('co', P_.ravel()); me.loops.add(ix.size); me.loops.foreach_set('vertex_index', ix.ravel().astype(np.int32)); me.polygons.add(len(ix)); me.polygons.foreach_set('loop_start', np.arange(0, ix.size, 3, dtype=np.int32))
        l = me.uv_layers.new(name='UVMap'); l.uv.foreach_set('vector', uv_[ix.ravel()].ravel()); me.update()
        if len(ix) > 1e5:   # thin branches: keep the thickest pieces only
            v = P_[ix]; c0 = np.linalg.norm(v.mean(1)[:, :2], axis=1) < np.quantile(np.linalg.norm(v.mean(1)[:, :2], axis=1), .10); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[j] for j in np.where(~c0)[0]], context='FACES'); bm.to_mesh(me); bm.free()
        b = str(d[f'b{i}_img']); m = mat(Src(f'bark_{name}{i}', b, b.replace('_diff_', '_nor_gl_'), None, size=512, rough=.9)); o = link(me, 'bark', m); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(me); bm.free(); decimate(o, 1500); smooth(o, 80)
        cc = corners(o); cc['col'][:, 3] = np.clip(.45 + .1 * cc['pos'][:, 1], .4, .85); obs.append((SRC[m.name].add(h), h.mesh(cc['pos'], cc['nrm'], cc['tan'], cc['uv'], cc['uv1'] * 0, cc['col']))); bpy.data.objects.remove(o)
    print(name, 'quads', n, 'bark tris', sum(m[1][1] for m in obs) // 3); return [leaf] + obs
def xf(x, y, z, yaw, s): c, si = math.cos(yaw) * s, math.sin(yaw) * s; return np.array([[c, 0, si, x], [0, s, 0, z], [-si, 0, c, -y], [0, 0, 0, 1.]])
for i, (n, x, y, s) in enumerate(near):
    if n not in meshes: meshes[n] = card_tree(n)
    for j, (m, me) in enumerate(meshes[n]): h.node(f'tree{i}.{j}', m, me, xf=xf(x, y, float(height(x, y)) - .06, i * 1.9, s))
    h.node(f'col_t{i}', -1, None, (x - .2, 0, -y - .2), (x + .2, 1, -y + .2))

# ---- camp: deck, fire, seats ------------------------------------------------------------------------
planks = T_ = mat(tex_src(CACHE_, 'planks', 'oak_veneer_03', 1.3, mean=(.23, .155, .095), sat=.7, size=1024, rough=.95)); black = mat(Src('iron', color=(.03, .03, .032, 1), rough=.5)); props = []
nb = 15
for i in range(nb): box('dk', (-1.75 + i * .235, -1.45, -.035), (-1.75 + i * .235 + .228, 1.35, .0), planks, .004, 1, group='deck')
for y in (-1.35, -.05, 1.25): box('dj', (-1.78, y - .05, -.16), (1.80, y + .05, -.036), planks, .004, 1, group='deck')
def put(o, z=None): update(); lo, hi = bounds(o); o.location.z += (float(height(o.location.x, o.location.y)) if z is None else z) - lo.z - (.03 if z is None else 0); return o
def colof(o, k=1.): update(); lo, hi = bounds(o); h.node('col_' + o.name[:20], -1, None, (lo.x * k + (1 - k) * o.location.x, 0, -hi.y), (hi.x, 1, -lo.y))
fp = put(gltf('stone_fire_pit', 3000, FIRE, size=512, scale=.92)); colof(fp); h.node('hit_fire', -1, None, (FIRE.x - .65, 0, -FIRE.y - .65), (FIRE.x + .65, 1.0, -FIRE.y + .65))
for (a, x, y, r, s, t) in [('tree_stump_01', .35, 3.3, .4, .62, 1400), ('tree_stump_02', -3.0, 1.75, 2.0, .60, 1400), ('dead_tree_trunk', -1.9, 4.45, .15, .9, 2200), ('dead_tree_trunk_02', 6.0, 2.6, 1.1, .95, 3000), ('painted_wooden_bench', 2.35, .1, math.pi / 2 + .12, 1.1, 1200), ]:
    o = put(gltf(a, t, (x, y, 0), rot=r, scale=s, size=512)); colof(o); props.append(o)
for (n, x, y, r, s) in [('rock01', 3.8, 8.0, .3, .8), ('rock03', -3.4, 8.6, 2.2, .7), ('rock04', 7.6, 8.8, 1.0, 1.0), ('rock05', -6.8, 8.9, .7, .9), ('rock02', -7.4, -2.0, 1.9, .8), ('rock01', -4.7, 6.0, 1.4, .62)]:
    o = gltf('rock_moss_set_01', 900, (0, 0, 0), size=512, pick=[n], name='rk'); update(); lo, hi = bounds(o); c = (lo + hi) / 2; o.data.transform(Matrix.Translation((-c.x, -c.y, -lo.z))); o.rotation_euler.z = r; o.scale = (s,) * 3; o.location = (x, y, 0); put(o); o.location.z -= .15 * s; colof(o)
for (n, x, y, r, s) in [('rock08', 1.7, 8.0, 0, .6), ('rock09', -1.2, 8.3, 1.4, .55), ('rock12', 4.9, 4.4, 2, .6), ('rock10', -5.4, 1.9, .5, .55), ('rock08', -.2, 8.75, 3, .5), ('rock13', 9.4, 6.4, 1, .8)]:
    o = gltf('rock_moss_set_02', 600, (0, 0, 0), size=512, pick=[n], name='rl'); update(); lo, hi = bounds(o); c = (lo + hi) / 2; o.data.transform(Matrix.Translation((-c.x, -c.y, -lo.z))); o.rotation_euler.z = r; o.scale = (s,) * 3; o.location = (x, y, 0); put(o); o.location.z -= .08 * s
log = mat(tex_src(CACHE_, 'log', 'bark_brown_02', .6, size=512, mean=(.05, .04, .033)))
for i in range(5): a = i * 1.257; t = tube('lg', [(FIRE.x + math.cos(a) * .30, FIRE.y + math.sin(a) * .30, .05), (FIRE.x + math.cos(a) * .03, FIRE.y + math.sin(a) * .03, .33)], .035, log, 8, 'prop')
wl = mat(Src('lampC_lan', color=(1, .68, .34, 1), emissive=2.4)); o = gltf('wooden_lantern_01', 2200, (2.35, 1.05, 0), rot=.5, scale=.95, size=512, drop=['zzz']); put(o)
lathe('cand', [(0, 0), (.022, 0), (.022, .08), (0, .085)], wl, (2.35, 1.05, float(height(2.35, 1.05)) + .06), 12, 'prop')
gltf('Lantern_01', 2600, (-1.35, 1.12, 0), rot=1, scale=1.0, size=256)
lathe('mugf', [(.036, 0), (.04, .005), (.04, .085), (.036, .085), (.035, .012), (0, .01)], mat(Src('mugf', color=(.55, .12, .07, 1), rough=.35)), (1.45, 1.1, 0), 20, 'prop', cap=False)
update(); groups = {}
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; o.data = o.data.copy() if o.data.users > 1 else o.data; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if o['group'] == 'deck': groups.setdefault('deck', []).append(o); continue
    emit(h, o.name.split('.')[0], o, corners(o, ao=vertex_ao(o, 24, .5, float(height(*o.data.vertices[0].co[:2])) - .02)))
dk = join(groups['deck'], 'deckj'); emit(h, 'deckj', dk, corners(dk, ao=vertex_ao(dk, 20, .12))); print('static', h.ni // 3)

# ---- undergrowth: instanced clumps in cells so that whole cells can be culled ---------------------------
kinds = []
def clump(asset, pick, tris, base, leaf=False, size=512, scale=1., color=None):
    o = gltf(asset, tris, size=size, pick=pick, name='gr', color=color); update(); c = np.array([v.co[:] for v in o.data.vertices]); lo = c.min(0); ctr = (c.min(0) + c.max(0)) / 2
    o.data.transform(Matrix.Translation((-ctr[0], -ctr[1], -lo[2]))); H = c[:, 2].max() - lo[2]
    for p in o.data.polygons: p.use_smooth = True
    cc = corners(o); z = cc['pos'][:, 1] / H; cc['col'][:, 3] = np.clip(.38 + .75 * z, 0, 1); n = cc['nrm'] * .35 + np.array([0, .8, 0]); cc['nrm'] = n / np.linalg.norm(n, axis=1, keepdims=True); cc['pos'] = cc['pos'] * scale
    s = SRC[o.data.materials[0].name.split('.')[0]]; s.flags = FOLIAGE | (LEAF if leaf else 0); s.nrm = None; me = h.mesh(cc['pos'], cc['nrm'], cc['tan'], cc['uv'], cc['uv1'] * 0, cc['col'], np.clip(z, 0, 1) * base); r = (s.add(h), me, len(cc['pos']) // 3, H * scale); bpy.data.objects.remove(o); print(asset, pick, r[2], 'tris h %.2f' % r[3]); return r
G = [clump('grass_medium_01', [k], 150, .55, scale=2.1) for k in ('01_mid_b', '01_small_a', '01_tall_b', '01_tall_a')] + [clump('grass_medium_02', [k], 150, .5, scale=1.9) for k in ('02_b', '02_d', '02_e')]
F = [clump('fern_02', [k], 330, .35, scale=1.25) for k in ('02_a', '02_d', '02_b')]; W = [clump('celandine_01', ['01_a', ], 160, .4, scale=1.3), clump('periwinkle_plant', ['plant_06'], 220, .4, scale=1.2)]; B = [clump('shrub_04', ['shrub_04'], 700, .3, scale=1.6)]
def scatter(kinds, n, rmin, rmax, smin, smax, dens, tag, power=.62):
    pts = []
    while len(pts) < n:
        r = rmin + (rmax - rmin) * rng.random() ** power; a = rng.random() * 2 * np.pi; x, y = r * math.sin(a), r * math.cos(a)
        if in_pond(x, y, .03) or abs(x) < 1.95 and -1.6 < y < 1.5 or rng.random() > dens(x, y) or trail(x, y) > .45 or math.hypot(x - FIRE.x, y - FIRE.y) < 1.2: continue
        pts.append((x, y, rng.integers(len(kinds)), rng.uniform(smin, smax), a))
    cells = {}
    for x, y, k, s, a in pts: r = math.hypot(x, y); cells.setdefault((int(k), int(a / (np.pi / 3)) if r > 3.5 else -1, int(r > 9)), []).append((x, float(height(x, y)) - .015, -y, s, rng.uniform(0, 6.28), rng.random(), rng.random(), 1))
    for (k, a, f), I in cells.items(): h.node(f'{tag}{k}_{a}_{f}', kinds[k][0], kinds[k][1], inst=I)
    return sum(kinds[p[2]][2] for p in pts)
d1 = lambda x, y: np.clip(.45 + .55 * hn(x * 2.3, y * 2.3), .08, 1)
t = scatter(G, 2100, 1.6, 17, .7, 1.4, d1, 'grass', .72); t += scatter(F, 120, 3.2, 20, .8, 1.5, lambda x, y: .4 + .6 * (1 - d1(x, y)), 'fern', .7); t += scatter(W, 150, 2.0, 11, .8, 1.3, lambda x, y: .9 if math.sin(x * 1.3) * math.cos(y * 1.1) > .2 else .05, 'flower'); t += scatter(B, 26, 5, 17, .8, 1.4, lambda x, y: .8, 'bush', .8); print('undergrowth tris', t)

# ---- impostor textures and distant trees --------------------------------------------------------------
from PIL import Image
alb, nor, dims = [], [], []
for n in LAYERS:
    f = f'{TR}/imp_{n}.exr'
    if not os.path.exists(f): print('missing impostor', n, '-> reusing fir_b'); n = 'fir_b'; f = f'{TR}/imp_fir_b.exr'
    e = OpenEXR.File(f, separate_channels=True); c = {}
    for p in e.parts: c.update({k.split('ViewLayer.')[1]: v.pixels for k, v in p.channels.items()})
    d = np.load(f[:-4] + '_dim.npz'); w_, h_, sc_ = float(d['w']), float(d['h']), float(d['scale']); S = 1024; pw, ph = w_ / sc_ * S / 2, h_ / sc_ * S / 2; box_ = (S / 2 - pw, S / 2 - ph, S / 2 + pw, S / 2 + ph)
    def rs(a): return np.array(Image.fromarray(a.astype(np.float32), 'F').resize((512, 1024), Image.BOX if pw > 256 else Image.BILINEAR, box=box_))
    A_ = c['Combined.A']; a = rs(A_); k = np.maximum(a, 1e-3)[..., None]
    rgb = np.stack([rs(c['Diffuse Color.' + q] * 1.) for q in 'RGB'], -1) / k; ao = rs(c['Ambient Occlusion.R'] * 1.) / k[..., 0]
    nn = np.stack([rs(c['Normal.X'] * 1.), rs(c['Normal.Z'] * 1.), -rs(c['Normal.Y'] * 1.)], -1) / k; gy, gx = np.mgrid[0:1024, 0:512]; bx = (gx - 255.5) / 256; by = (400 - gy) / 700; sp = np.stack([bx * .95, by * .5 + .25, np.sqrt(np.clip(1 - bx * bx, .05, 1))], -1); sp /= np.linalg.norm(sp, axis=-1, keepdims=True)
    nn = nn * .55 + sp * .6; nn /= np.linalg.norm(nn, axis=-1, keepdims=True) + 1e-6
    a = np.clip(a * 1.35, 0, 1); im = np.dstack([to_srgb(np.clip(rgb * 1.15, 0, 1)), a]); im = dilate_rgb((im * 255 + .5).astype(np.uint8)); no = np.dstack([nn * .5 + .5, np.clip(ao, 0, 1)]); no = (np.clip(no, 0, 1) * 255 + .5).astype(np.uint8); m = a < .1; i = None
    from scipy import ndimage
    i = ndimage.distance_transform_edt(m, return_distances=False, return_indices=True); no = no[i[0], i[1]]; alb.append(im); nor.append(no); dims.append((w_, h_))
Image.fromarray(np.hstack([Image.fromarray(a).resize((160, 320)) for a in alb])).save(OUT + '/imp_sheet.png')
h.texture('imp_alb', alb, True, 5, cut=.42); h.texture('imp_nor', nor, False, 6)
inst = []; tries = 0
def tree(x, y, l, H): w_, h0 = dims[l]; inst.append((x, float(height(x, y)) - .1, -y, H, l, rng.random(), rng.random(), w_ / h0))
while len(inst) < 1500 and tries < 60000:
    tries += 1; r = 13 + 145 * rng.random() ** .72; a = rng.random() * 2 * np.pi; x, y = r * math.sin(a), r * math.cos(a)
    if in_pond(x, y, .25) or (y > 0 and abs(x) < 3 and r < 20): continue
    if len(inst) and np.min(np.hypot(np.array(inst)[:, 0] - x, -np.array(inst)[:, 2] - y)) < 2.1 + r * .012: continue
    broad = hn(x * .5 + 9, y * .5) > .35; l = int(rng.integers(6, 10)) if broad and rng.random() < .75 else int(rng.integers(0, 6)); base = {0: 15, 1: 14.5, 2: 9, 3: 8, 4: 16, 5: 17, 6: 13, 7: 8, 8: 8.5, 9: 7}[l]
    tree(x, y, l, base * rng.uniform(.75, 1.25))
q = np.array(inst, '<f4'); q = q[np.argsort(np.hypot(q[:, 0], q[:, 2]))]; q.tofile(OUT + '/forest_trees.bin'); print('impostors', len(q)); h.write(OUT + '/forest.hsc')
