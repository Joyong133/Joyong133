#!/usr/bin/env python3
"""Observation lounge of a space station. usage: build_space.py CACHE OUT [quality]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pipeline import *
CACHE_, OUT = sys.argv[1], sys.argv[2]; Q = float(sys.argv[3]) if len(sys.argv) > 3 else 1
h = Hsc(); reset(CACHE_)
T = lambda n, t, tile, **k: mat(tex_src(CACHE_, n, t, tile, **k)); C = lambda n, c, rough=.6, metal=0., **k: mat(Src(n, color=(*c, 1), rough=rough, metal=metal, **k))
floor = T('floor', 'brushed_concrete', 2.6, mean=(.10, .105, .12), sat=.4, contrast=.6, rough=.45, size=512, nscale=.4); hull = C('hull', (.62, .63, .65), .45); hull2 = C('hull2', (.20, .21, .24), .5); dark = C('dark', (.035, .037, .043), .4); trim = C('trim', (.55, .56, .60), .28, 1.)
wood = T('wood', 'natural_walnut_veneer', 1.1, mean=(.20, .115, .065), size=512); fab = T('fab', 'hessian_230', .4, mean=(.50, .50, .51), sat=.1, contrast=.6, size=512); fab2 = T('fab2', 'terry_cloth', .4, mean=(.10, .17, .30), sat=.2, contrast=.6, size=512); carpet = T('carpet', 'curly_teddy_natural', .6, mean=(.17, .19, .24), sat=.3, size=512)
warm = mat(Src('lampC_line', color=(1, .74, .46, 1), emissive=1.2)); blue = mat(Src('stripB_line', color=(.16, .46, 1, 1), emissive=1.15)); 
def hud():
    r = np.random.default_rng(4); y, x = np.mgrid[0:128, 0:128] / 128.; im = np.zeros((128, 128, 3)) + np.array([.01, .03, .06]); ln = lambda m, c: im.__setitem__(m, np.array(c))
    ln((x * 8 % 1 < .06) | (y * 8 % 1 < .06), (.03, .09, .15)); f = .62 + .10 * np.sin(x * 17) * np.cos(x * 7) + .05 * np.sin(x * 41); ln(np.abs(y - f) < .014, (.25, .85, 1)); ln((y > f) & (y < .88), (.04, .16, .24))
    for i in range(6): ln((np.abs(y - .12 - i * .055) < .012) & (x > .08) & (x < .15 + .35 * r.random()), (.5, .75, .9))
    d = np.hypot(x - .75, y - .24); ln(np.abs(d - .14) < .012, (.3, .8, 1)); ln((np.abs(d - .09) < .02) & (np.arctan2(y - .24, x - .75) > -1.2), (1, .65, .25)); return np.dstack([(np.clip(im, 0, 1) * 255).astype(np.uint8), np.full((128, 128), 255, np.uint8)])
scr = mat(Src('stripB_ui', hud(), emissive=1.3, size=128, block=5, tile=.2)); soil = C('soil', (.05, .035, .025), .95); pot = C('pot', (.7, .7, .69), .5)
glass = mat(Src('glass', color=(1, 1, 1, .5), rough=.03, flags=GLASS | NOLM | NOSHADOW)); hits, cols = [], []
R = 4.4; tau = 2 * math.pi
lathe('floor', [(R, -.12), (R, 0), (0, 0)], floor, (0, 0, 0), 96); lathe('carpet', [(2.35, 0), (2.33, .012), (0, .013)], carpet, (0, 0, 0), 96)
def ringm(name, r0, r1, z, m, seg=96): return lathe(name, [(r1, z), (r0, z)], m, (0, 0, 0), seg, cap=False)
ringm('fl1', 2.42, 2.45, .003, blue); ringm('fl2', 4.02, 4.05, .003, warm)
for i in range(24):  # floor panel seams
    a = i * tau / 24; o = box('seam', (-.004, 2.5, 0), (.004, 4.0, .0015), dark); o.location = (0, 0, 0); o.data.transform(Matrix.Translation((0, 3.25, .00075))); o.rotation_euler = (0, 0, a)
# rim: bench-height kerb with light cove, then the dome ribs
lathe('kerb', [(4.12, 0), (4.12, .34), (4.16, .38), (4.62, .38), (4.70, .44), (4.70, -.2)], hull, (0, 0, 0), 96, cap=False); lathe('kerbk', [(4.115, .0), (4.115, .05)], dark, (0, 0, 0), 96, cap=False); lathe('cove', [(4.118, .29), (4.118, .31)], warm, (0, 0, 0), 96, cap=False)
nr = 12; Rd, zc = 4.62, .42; H = 3.25
prof = lambda t: (math.cos(t) * Rd, zc + math.sin(t) * H)   # ellipse from kerb to apex
def rib(a, t0, t1, w, d, m, n=18):
    ts = [t0 + (t1 - t0) * i / n for i in range(n + 1)]; V, F = [], []
    ca, sa = math.cos(a), math.sin(a)
    for t in ts:
        r, z = prof(t); nx, nz = math.cos(t) / Rd, math.sin(t) / H; l = math.hypot(nx, nz); nx /= l; nz /= l
        for s, q in ((-1, 0), (1, 0), (1, 1), (-1, 1)): rr = r - nx * d * q; V.append((ca * rr - sa * s * w * (1 if q == 0 else .55), sa * rr + ca * s * w * (1 if q == 0 else .55), z - nz * d * q))
    for i in range(n):
        for k in range(4): F.append((i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k))
    me = bpy.data.meshes.new('rib'); me.from_pydata(V, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = link(me, 'rib', m); smooth(o, 40); return o
apex = 1.30
back = lambda a: math.sin(a) < -.60          # solid bulkhead sector behind the viewer
for i in range(nr):
    a = (i + .5) * tau / nr; rib(a, 0, apex, .055, .13, hull)
for t, w in ((.62, .035), (apex, .07)):
    r, z = prof(t); lathe('hoop', [(r + .02, z - w), (r - .09, z - w * .7), (r - .09, z + w * .7), (r + .02, z + w)], hull, (0, 0, 0), 96, cap=False)
r, z = prof(apex); lathe('cap', [(r, z), (r * .7, z + .10), (0, z + .13)], hull2, (0, 0, 0), 64, cap=False); lathe('capl', [(r * .62, z - .02), (r * .66, z - .02)], warm, (0, 0, 0), 64, cap=False); lathe('capd', [(0, z - .015), (r * .62, z - .02)], hull2, (0, 0, 0), 64, cap=False); lathe('capd2', [(r * .66, z - .02), (r, z)], hull2, (0, 0, 0), 64, cap=False)
def dome(u, v): a = u * tau; r_, z_ = prof(v * apex); return (math.cos(a) * r_, math.sin(a) * r_, z_)
g = grid('glass_dome', dome, 72, 12, glass, 'glass_dome', flip=True)
# bulkhead with door behind the player
def bulk(u, v): a = math.radians(-90 - 46 + 92 * u); r_, z_ = prof(v * apex); return (math.cos(a) * (r_ - .10), math.sin(a) * (r_ - .10), z_)
b = grid('bulk', bulk, 40, 16, hull, flip=True)
yb = -4.36
box('door', (-.62, yb, .0), (.62, yb + .16, 2.12), hull2, .03); box('doorl', (-.55, yb + .15, .06), (-.008, yb + .185, 2.05), hull, .02); box('doorr', (.008, yb + .15, .06), (.55, yb + .185, 2.05), hull, .02)
box('dstrip', (-.60, yb + .16, 2.065), (.60, yb + .18, 2.085), blue); box('dwin', (-.40, yb + .184, 1.35), (-.16, yb + .188, 1.75), dark, .002); box('dwin', (.16, yb + .184, 1.35), (.40, yb + .188, 1.75), dark, .002)
for s in (-1, 1):
    o = box('console', (-.42, -.09, .62), (.42, .09, 1.30), hull2, .04); a = math.radians(-90 + s * 25); o.data.transform(Matrix.Translation((0, 0, 0))); o.location = (math.cos(a) * 3.98, math.sin(a) * 3.98, .98); o.rotation_euler = (0, 0, a + math.pi / 2)
    for j in range(3):
        q = box('scr', (-.12, -.002, -.10), (.12, .002, .10), scr, .001); q.location = Vector((math.cos(a) * 3.885, math.sin(a) * 3.885, 1.05)) + Vector((-math.sin(a), math.cos(a), 0)) * (j - 1) * .265; q.rotation_euler = (0, 0, a + math.pi / 2)
hits.append(('deck', (-.62, yb - .1, 1.9), (.62, yb + .3, 2.3)))
# curved sofa to the right, lounge chair to the left, table
def arc(name, a0, a1, r0, r1, z0, z1, m, pw=.2, n=40, seed=0):
    def fn(u, v):
        t = u; b_ = (v) * tau; c, s = math.cos(b_), math.sin(b_); e = lambda q, p: math.copysign(abs(q) ** p, q); end = (1 - abs(2 * t - 1) ** 14) ** .5
        rr = (r0 + r1) / 2 + e(c, pw) * (r1 - r0) / 2 * (.9 + .1 * end); zz = (z0 + z1) / 2 + e(s, pw * 1.6) * (z1 - z0) / 2 * (.12 + .88 * end) + .006 * noise.noise(Vector((t * 14, c, s + seed)))
        a = a0 + (a1 - a0) * t; return (math.cos(a) * rr, math.sin(a) * rr, zz)
    o = grid(name, fn, n, 24, m, flip=False); boxuv(o.data, SRC[m.name].tile); return o
A0, A1 = math.radians(-32), math.radians(38)
arc('sbase', A0, A1, 2.62, 3.42, .05, .22, hull2, .12); m_ = (A0 + A1) / 2
for i in range(3):
    a, b_ = A0 + (A1 - A0) * i / 3, A0 + (A1 - A0) * (i + 1) / 3; arc('sseat', a + .006, b_ - .006, 2.56, 3.22, .20, .44, fab, .2, seed=i); arc('sback', a + .006, b_ - .006, 3.16, 3.44, .30, .82, fab, .32, seed=i + 5)
for a, m, tl in ((-.38, fab2, .3), (.46, fab2, -.2)): p = puff('cu', (-.07, -.21, -.21), (.07, .21, .21), m, amp=.012, seed=a * 9, power=.42); p.location = (math.cos(a) * 3.02, math.sin(a) * 3.02, .63); p.rotation_euler = (0, .32, a)
cols += [((2.55, -1.85, 0), (3.5, 2.1, 1))]
gltf('mid_century_lounge_chair', 4500, (-2.55, .75, 0), rot=math.pi + .95, scale=.98, size=512); cols.append(((-3.05, .25, 0), (-2.05, 1.25, 1)))
lathe('tb', [(.24, .012), (.23, .03), (.04, .05), (.035, .33), (.40, .345), (.42, .36), (.42, .372), (.41, .38), (0, .38)], wood, (1.75, .25, 0), 48); cols.append(((1.4, -.1, 0), (2.1, .6, 1)))
lathe('st', [(.19, .0), (.18, .015), (.02, .03), (.02, .47), (.21, .48), (.21, .495), (0, .495)], wood, (-1.85, 1.35, 0), 36); cols.append(((-2.05, 1.15, 0), (-1.65, 1.55, 1)))
lathe('mug', [(.036, 0), (.04, .005), (.04, .085), (.036, .085), (.035, .012), (0, .01)], C('mug', (.75, .74, .70), .35), (1.62, .38, .38), 24, cap=False); lathe('globe', [(0, 0), (.05, 0), (.05, .01), (.01, .015), (.01, .03)], trim, (1.9, .12, .38), 20); 
lathe('orb', [(math.sin(i * math.pi / 14) * .075, .105 - math.cos(i * math.pi / 14) * .075) for i in range(15)], blue, (1.9, .12, .38), 24, cap=False)
for (x, y, s, r) in ((-3.35, 2.05, .95, .4), (2.95, 2.62, .85, 2.)):
    lathe('pot', [(.20, 0), (.25, .30), (.26, .34), (.235, .34), (.225, .28)], pot, (x, y, 0), 36, cap=False); lathe('soil', [(0, .30), (.235, .30)], soil, (x, y, 0), 24, cap=False); cols.append(((x - .25, y - .25, 0), (x + .25, y + .25, 1)))
gltf('pachira_aquatica_01', 5200, (-3.35, 2.05, .29), .4, .82, 512, pick=['01_bark_d', '01_leaves_d'], name='pach'); gltf('pachira_aquatica_01', 5000, (2.95, 2.62, .29), 2., .75, 512, pick=['01_bark_c', '01_leaves_c'], name='pach'); update()
gltf('potted_plant_04', 2200, (-1.85, 1.35, .495), scale=.8, size=256, name='succ')
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('pach'): c = np.array([v.co[:] for v in o.data.vertices]); low = c[c[:, 2] < c[:, 2].min() + .05].mean(0); o.data.transform(Matrix.Translation((-low[0], -low[1], -c[:, 2].min())))
# lights: set 0 planet glow from below-front, 1 warm interior, 2 blue accents
light('AREA', (-2.6, 9, -3.2), 900, 'planet', size=9, rot=(math.radians(110), 0, math.radians(16)))
rz = prof(apex)[1]; light('AREA', (0, 0, rz - .06), 26, 'warm', size=1.4); [light('POINT', (math.cos(a) * 3.90, math.sin(a) * 3.90, .24), .75, 'warm', size=.06) for a in (i * tau / 48 for i in range(48))]
[light('POINT', (math.cos(a) * 2.44, math.sin(a) * 2.44, .07), .24, 'blue', size=.04) for a in (i * tau / 60 for i in range(60))]; light('AREA', (0, yb + .24, 2.06), 4, 'blue', size=1.1, sy=.03); [light('POINT', (math.cos(math.radians(-90 + s * 25)) * 3.7, math.sin(math.radians(-90 + s * 25)) * 3.7, 1.1), 1.6, 'blue', size=.1) for s in (-1, 1)]
finish(h, 'space', OUT + '/space.hsc', [('planet', 90, .06), ('warm', 140, 0.), ('blue', 140, 0.)], 1536 if Q >= .15 else 1024, ('glass_dome',), hits, cols, Q)
