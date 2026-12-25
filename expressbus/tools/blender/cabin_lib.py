"""Modelling helpers for the coach interior (Blender python).  Units metres, X right, Y forward, Z up, Z=0 passenger floor."""
import bpy, bmesh, math, mathutils
import numpy as np
from mathutils import Vector, Matrix
LEATHER, FABRIC, VELOUR, WOOD, RUBBER, PLASTIC, FELT, METAL = range(8)
TILE = [.45, .35, .45, 1.6, .5, .25, .5, .5]           # metres per texture repeat
MATS = {}
def mat(name, layer, tint, rough=.6, metal=0., emit=0.):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m['layer'] = layer; m['tint'] = list(tint); m['rough'] = rough; m['metal'] = metal; m['emit'] = emit; MATS[name] = m; m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = (*tint, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*tint, 1); b.inputs['Emission Strength'].default_value = emit
    return m
OBJ = []
def obj(name, v, f, m, smooth=True, bevel=0, seg=2, sub=0, uv=None, group='shell', angle=35, M=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], [tuple(q) for q in f]); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    if uv is not None:
        l = me.uv_layers.new(name='UV1'); fl = np.array([uv[i] for q in f for i in q], np.float32); l.data.foreach_set('uv', fl.ravel()); o['uvd'] = 1
    if M is not None: me.transform(M)
    bpy.context.view_layer.objects.active = o
    if bevel:
        q = o.modifiers.new('b', 'BEVEL'); q.width = bevel; q.segments = seg; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(30); q.harden_normals = False
    if sub: q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = sub
    if bevel or sub: dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = nm; me = nm
    me.shade_smooth() if smooth else me.shade_flat()
    if smooth and angle: me.set_sharp_from_angle(angle=math.radians(angle))
    o['group'] = group; OBJ.append(o); return o
def box(c, s, m, bevel=.008, seg=2, R=None, group='shell', taper=None, smooth=True):
    x, y, z = s[0] / 2, s[1] / 2, s[2] / 2; v = [Vector((i * x, j * y, k * z)) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)]
    if taper: v = [Vector((p.x * (taper[0] if p.z > 0 else 1), p.y * (taper[1] if p.z > 0 else 1), p.z)) for p in v]
    if R is not None: v = [R @ p for p in v]
    v = [p + Vector(c) for p in v]; return obj('box', v, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m, smooth, bevel, seg, group=group)
def loft(sections, m, closed=False, cap=False, group='shell', smooth=True, angle=35, bevel=0, flip=False):
    """sections: list of equal-length point rings"""
    n = len(sections[0]); v = [p for s in sections for p in s]; f = []
    for i in range(len(sections) - 1):
        for j in range(n if closed else n - 1): k = (j + 1) % n; q = (i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j); f.append(q[::-1] if flip else q)
    if cap: a = tuple(range(n)); b = tuple((len(sections) - 1) * n + j for j in range(n)); f += [a[::-1], b] if not flip else [a, b[::-1]]
    return obj('loft', v, f, m, smooth, bevel, group=group, angle=angle)
def extr(prof, y0, y1, m, mirror=False, n=1, group='shell', flip=False, closed=False, cap=False, angle=35, bevel=0):
    """extrude an (x,z) profile along Y"""
    s = -1 if mirror else 1; return loft([[Vector((s * x, y0 + (y1 - y0) * k / n, z)) for x, z in prof] for k in range(n + 1)], m, closed, cap, group, flip=flip ^ mirror, angle=angle, bevel=bevel)
def tube(path, r, m, seg=10, group='shell', closed=False):
    P = [Vector(p) for p in path]; S = []; up = Vector((0, 0, 1)); N = len(P)
    t0 = None; nrm = None
    for i, p in enumerate(P):
        t = ((P[(i + 1) % N] if closed or i + 1 < N else p) - (P[i - 1] if closed or i else p)).normalized()
        if nrm is None: a = up if abs(t.z) < .9 else Vector((1, 0, 0)); nrm = (a - t * a.dot(t)).normalized()
        else: nrm = (nrm - t * nrm.dot(t)).normalized()
        b = t.cross(nrm); S.append([p + (nrm * math.cos(k * 2 * math.pi / seg) + b * math.sin(k * 2 * math.pi / seg)) * r for k in range(seg)])
    if closed: S.append(S[0]); return loft(S, m, True, False, group, angle=60)
    return loft(S, m, True, True, group, angle=60)
def smoothpath(pts, r=.05, k=5):
    P = [Vector(p) for p in pts]; o = [P[0]]
    for i in range(1, len(P) - 1):
        a = (P[i - 1] - P[i]); b = (P[i + 1] - P[i]); d = min(r, a.length * .48, b.length * .48); A = P[i] + a.normalized() * d; B = P[i] + b.normalized() * d
        for j in range(k + 1): t = j / k; o.append(A * (1 - t) ** 2 + P[i] * 2 * t * (1 - t) + B * t * t)
    return o + [P[-1]]
def cyl(c, r, h, m, axis='Z', seg=20, bevel=.003, group='shell', r2=None):
    R = {'Z': Matrix(), 'X': Matrix.Rotation(math.pi / 2, 3, 'Y').to_4x4(), 'Y': Matrix.Rotation(-math.pi / 2, 3, 'X').to_4x4()}[axis] if isinstance(axis, str) else axis; r2 = r if r2 is None else r2
    v = [Vector((r * math.cos(a), r * math.sin(a), -h / 2)) for a in np.linspace(0, 2 * math.pi, seg, False)] + [Vector((r2 * math.cos(a), r2 * math.sin(a), h / 2)) for a in np.linspace(0, 2 * math.pi, seg, False)]; f = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))]
    return obj('cyl', v, f, m, True, bevel, 2, group=group, M=Matrix.Translation(Vector(c)) @ R)
def grid(P, m, uv=None, group='shell', flip=False, angle=60):
    """P[i][j] -> point"""
    a, b = len(P), len(P[0]); v = [p for r in P for p in r]; f = [(i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j) for i in range(a - 1) for j in range(b - 1)]
    if flip: f = [q[::-1] for q in f]
    return obj('grid', v, f, m, True, uv=[q for r in uv for q in r] if uv else None, group=group, angle=angle)
def dense(lo, hi, seams, n, edge=6, e=.10):
    """sample positions -1..1 denser at rims and with triplets on seams"""
    s = set(np.round(np.linspace(-1, 1, n), 4))
    r = sorted(s | {round(q * (1 - e * (1 - math.sin(a))), 5) for q in (-1, 1) for a in np.linspace(0, math.pi / 2, edge)} | {round(c + d, 5) for c in seams for d in (-.035, -.012, 0, .012, .035)}); return [v for v in r if -1 <= v <= 1]
def pillow(w, l, t, T, m, seams_u=(), seams_v=(), seam=.010, bulge=.012, wing=0., wingp=.70, back=True, mi=None, insert=None, group='seat', n=(13, 17), p=5., warp=None, tb=None, vr=(-1, 1), ur=(-1, 1), off=0., ins_seams=True):
    """soft upholstered pad.  local: x width, y length, z out of the pad.  T maps local->object.  insert=(u,v0,v1): region using material mi, channel seams only inside it"""
    U = [u for u in dense(-1, 1, seams_u, n[0]) if ur[0] - 1e-6 <= u <= ur[1] + 1e-6]; V = [v for v in dense(-1, 1, seams_v, n[1]) if vr[0] - 1e-6 <= v <= vr[1] + 1e-6]
    def z(u, v):
        a = max(0., 1 - abs(u) ** p) ** (1 / p) * max(0., 1 - abs(v) ** p) ** (1 / p); h = t * a; cu = 1.
        su = [-1] + list(seams_u) + [1]; sv = [-1] + list(seams_v) + [1]
        def bl(x, s):
            for a0, b0 in zip(s, s[1:]):
                if a0 <= x <= b0: q = (x - a0) / (b0 - a0); return math.sqrt(max(0., 1 - (2 * q - 1) ** 2))
            return 0.
        inside = insert is None or (abs(u) <= insert[0] + 1e-4 and insert[1] <= v <= insert[2]); h += bulge * (bl(u, su) * (bl(v, sv) if inside else 1.)) * a
        d = min([abs(u - c) * w / 2 for c in seams_u] + [9]); 
        if inside: d = min([d] + [abs(v - c) * l / 2 for c in seams_v])
        h -= seam * math.exp(-(d / .006) ** 2) * a
        if wing: s = max(0., (abs(u) - wingp) / (1 - wingp)); h += wing * s * s * (3 - 2 * s) * a
        return h + off
    P = []; Q = []
    for v in V:
        rw = 1.; r = []; q = []
        for u in U:
            k = max(0., 1 - abs(v) ** p) ** (1 / p); x = u * w / 2; y = v * l / 2; zz = z(u, v)
            pt = Vector((x, y, zz)); pt = warp(pt, u, v) if warp else pt; r.append(T @ pt); q.append((x / TILE[m['layer']], y / TILE[m['layer']]))
        P.append(r); Q.append(q)
    neg = T.to_3x3().determinant() < 0; o = grid(P, m, Q, group, flip=neg)
    if insert and mi:
        o.data.materials.append(mi); nu = len(U)
        for i in range(len(V) - 1):
            for j in range(nu - 1):
                if abs((U[j] + U[j + 1]) / 2) < insert[0] and insert[1] < (V[i] + V[i + 1]) / 2 < insert[2]: o.data.polygons[i * (nu - 1) + j].material_index = 1
    if back:
        tb = tb if tb is not None else t * .8
        def zb(u, v): return -tb * max(0., 1 - abs(u) ** 6) ** (1 / 6) * max(0., 1 - abs(v) ** 6) ** (1 / 6)
        Ub = [u for u in dense(-1, 1, (), 5, 5) if ur[0] - 1e-6 <= u <= ur[1] + 1e-6]; Vb = [v for v in dense(-1, 1, (), 7, 5) if vr[0] - 1e-6 <= v <= vr[1] + 1e-6]
        grid([[T @ (warp(Vector((u * w / 2, v * l / 2, zb(u, v))), u, v) if warp else Vector((u * w / 2, v * l / 2, zb(u, v)))) for u in Ub] for v in Vb], m, [[(u * w / 2 / TILE[m['layer']], v * l / 2 / TILE[m['layer']]) for u in Ub] for v in Vb], group, flip=not neg)
    return o
def boxuv(o):
    """box projected UV1 in texture repeats for objects without explicit uvs"""
    me = o.data
    if o.get('uvd') and me.uv_layers: return
    l = me.uv_layers.get('UV1') or me.uv_layers.new(name='UV1'); 
    for p in me.polygons:
        t = TILE[me.materials[p.material_index]['layer']]; n = p.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co; l.data[li].uv = ((c.y, c.z) if a == 0 else ((c.x, c.z) if a == 1 else (c.y, c.x)))[0] / t, ((c.y, c.z) if a == 0 else ((c.x, c.z) if a == 1 else (c.y, c.x)))[1] / t
def orient(objs, pts):
    """flip open surfaces so that their front faces the cabin: rays from interior viewpoints vote per object"""
    from mathutils.bvhtree import BVHTree
    V = []; F = []; own = []
    for k, o in enumerate(objs):
        b = len(V); V += [v.co.copy() for v in o.data.vertices]; F += [tuple(i + b for i in p.vertices) for p in o.data.polygons]; own += [k] * len(o.data.polygons)
    T = BVHTree.FromPolygons(V, F, epsilon=0.); n = 0; first = np.cumsum([0] + [len(o.data.polygons) for o in objs]); rng = np.random.default_rng(1)
    for k, o in enumerate(objs):
        ps = o.data.polygons; vote = 0.
        for i in rng.choice(len(ps), min(60, len(ps)), False):
            p = ps[int(i)]; c = p.center
            for q in pts:
                d = c - q; l = d.length
                if l < 1e-4: continue
                h = T.ray_cast(q, d / l, l + .01)
                if h[2] is not None and h[2] == first[k] + p.index: vote += -p.normal.dot(d / l)
        if vote < 0: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); n += 1
    print('oriented', n, 'of', len(objs))
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: boxuv(o); o.data.uv_layers[0].name = 'UV1'; o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name; return o
