"""Traffic vehicles -> vehicles.glb.  uv.x = material id /10 (0 paint .1 glass .2 black trim .3 chrome .4 tyre .5 headlamp .6 tail lamp .7 plate .8 cargo), uv.y = ambient occlusion.
usage: vehicles.py <out.glb> [preview.jpg]"""
import bpy, math, sys, numpy as np
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
PAINT, GLASS, BLACK, CHROME, TYRE, HEAD, TAIL, PLATE, CARGO = range(9)
class B:
    def __init__(s): s.v = []; s.f = []; s.m = []
    def add(s, v, f, m): o = len(s.v); s.v += [tuple(p) for p in v]; s.f += [tuple(i + o for i in q) for q in f]; s.m += list(m) if isinstance(m, (list, tuple)) else [m] * len(f)
    def box(s, c, d, m, tp=(1, 1), tf=(0, 0)):
        x, y, z = d[0] / 2, d[1] / 2, d[2] / 2; v = [(c[0] + i * x * (tp[0] if k > 0 else 1), c[1] + j * y * (tp[1] if k > 0 else 1) + (tf[1] if k > 0 else 0), c[2] + k * z) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)]; s.add(v, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m)
    def wheel(s, x, y, r, w=.22, n=18):
        k = 1 if x > 0 else -1; rings = [(r * .96, -w), (r, -w + .03), (r, -.03), (r * .95, 0), (r * .66, -.005), (r * .62, -.045), (r * .24, -.035), (0.001, -.02)]; v = []; f = []; m = []
        for a, d in rings: v += [(x + k * d, y + a * math.cos(t), r + a * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, False)]
        for i in range(len(rings) - 1):
            for j in range(n): q = (i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j); f.append(q if k < 0 else q[::-1]); m.append(TYRE if i < 4 else (CHROME if (i == 6 or (j % 4 < 2)) else BLACK))
        s.add(v, f, m)
def body(b, st, sub=1):
    """st: stations rear->front: y, zb, zs(shoulder), zt(top), wb, ws, wt(top edge half width), kind of the panel up to the next station (0 deck, 1 cabin sides glass+roof paint, 2 screen: all glass above shoulder, 3 cabin pillar paint)"""
    pts = lambda q: [(0, q[0], q[1]), (q[4], q[0], q[1]), (q[5] * .985, q[0], q[1] + .10), (q[5], q[0], (q[1] + q[2]) / 2 + .03), (q[5] * .985, q[0], q[2]), (q[5] * .955 if q[3] - q[2] > .2 else q[5] * .93, q[0], q[2] + (.025 if q[3] - q[2] > .2 else (q[3] - q[2]) * .6)), (q[6], q[0], q[3] - (.05 if q[3] - q[2] > .2 else .008)), (q[6] * .86, q[0], q[3] - .006), (0, q[0], q[3])]
    R = [pts(q) for q in st]; n = 9; v = [p for r in R for p in r]; f = []; m = []
    for i in range(len(st) - 1):
        k = st[i][7]
        for j in range(n - 1):
            f.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j)); m.append(BLACK if j < 1 else (GLASS if (j == 5 and k in (1, 2)) or (j >= 6 and k == 2) else (BLACK if j == 1 else PAINT)))
    for e, i in ((0, 0), (1, len(st) - 1)):
        c = list(range(i * n, i * n + n)); f.append(tuple(c if e else c[::-1])[::1]); m.append(PAINT)
    b.add(v, f, m); mv = [(-x, y, z) for x, y, z in v]; b.add(mv, [q[::-1] for q in f], m)
def make(b, name, bevel=.02, ang=32, sub=0):
    me = bpy.data.meshes.new(name); me.from_pydata(b.v, [], b.f); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for i in range(9): me.materials.append(bpy.data.materials.get(f'm{i}') or bpy.data.materials.new(f'm{i}'))
    me.polygons.foreach_set('material_index', b.m); me.update(); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008); bmesh.ops.dissolve_degenerate(bm, dist=.0005, edges=bm.edges); bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if False else None; bm.to_mesh(me); bm.free()
    if bevel: q = o.modifiers.new('b', 'BEVEL'); q.width = bevel; q.segments = 1; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(ang); q.use_clamp_overlap = True
    dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = nm; me = nm; me.name = name; me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(44))
    uv = me.uv_layers.new(name='UVMap'); zs = [v.co.z for v in me.vertices]; 
    for p in me.polygons:
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co; ao = min(1, .30 + .70 * max(0, min(1, c.z / .75))); ao *= .55 if p.normal.z < -.5 else 1; uv.data[li].uv = (p.material_index / 10, 1 - ao)
    print(name, sum(len(p.vertices) - 2 for p in me.polygons)); return o
def trims(b, L, w, zh, zt, hy, ty, hw=.36, hh=.13, tw=.34, th=.13, plate=.45, bump=True):
    for k in (-1, 1): b.box((k * (w - hw / 2 - .05), hy - .035, zh), (hw, .16, hh), HEAD, (.9, .7)); b.box((k * (w - tw / 2 - .03), ty + .035, zt), (tw, .14, th), TAIL, (.92, .8))
    b.box((0, hy + .012, zh - .20), (w * 1.15, .05, .20), BLACK); b.box((0, hy + .042, zh - .27), (.52, .012, .11), PLATE); b.box((0, ty - .012, plate + .25), (.52, .012, .11), PLATE)
    b.box((0, hy + .02, zh + .02), (w * .95, .05, .10), BLACK); b.box((0, hy + .048, zh + .03), (.11, .012, .09), CHROME)
def mirrors(b, w, y, z, s=1.):
    for k in (-1, 1): b.box((k * (w + .10 * s), y, z), (.17 * s, .09, .13 * s), PAINT)
def arches(b, w, ys, r):
    for y in ys:
        for k in (-1, 1): n = 14; v = [(k * (w + .004), y + (r + .055) * math.cos(t), r + .02 + (r + .055) * math.sin(t)) for t in np.linspace(-.25, math.pi + .25, n)] + [(k * (w - .25), y + (r + .05) * math.cos(t), r + .02 + (r + .05) * math.sin(t)) for t in np.linspace(-.25, math.pi + .25, n)]; b.add([(k * (w + .003), y, r * .55)] + v[:n], [((0, i + 1, i + 2) if k > 0 else (0, i + 2, i + 1)) for i in range(n - 1)], BLACK)
def sedan():
    b = B(); w = .93; body(b, [(-2.44, .42, .82, .98, .70, .78, .62, 0), (-2.36, .30, .90, 1.05, .84, .90, .70, 0), (-1.78, .22, .93, 1.09, .86, w, .72, 2), (-1.02, .20, .95, 1.40, .86, w, .58, 1), (-.55, .20, .95, 1.455, .86, w, .60, 3), (-.45, .20, .95, 1.46, .86, w, .60, 1), (.28, .20, .94, 1.45, .86, w, .60, 2), (1.12, .20, .92, 1.02, .86, w, .74, 0), (1.95, .22, .82, .92, .86, .91, .66, 0), (2.34, .30, .70, .78, .80, .84, .56, 0), (2.45, .40, .58, .64, .62, .70, .46, 0)]); trims(b, 4.9, .88, .66, .80, 2.40, -2.42); mirrors(b, w, .72, 1.0); arches(b, w, (1.45, -1.38), .335); [b.wheel(k * (w + .012), y, .335) for y in (1.45, -1.38) for k in (-1, 1)]; return b
def suv():
    b = B(); w = .96; body(b, [(-2.36, .45, 1.02, 1.30, .74, .84, .62, 0), (-2.30, .32, 1.05, 1.42, .86, .93, .64, 2), (-2.02, .26, 1.06, 1.66, .88, w, .64, 3), (-1.86, .26, 1.06, 1.69, .88, w, .65, 1), (-.95, .25, 1.06, 1.72, .88, w, .66, 3), (-.85, .25, 1.06, 1.72, .88, w, .66, 1), (.32, .25, 1.05, 1.70, .88, w, .66, 2), (1.02, .25, 1.03, 1.15, .88, w, .78, 0), (1.92, .28, .96, 1.06, .88, .95, .72, 0), (2.26, .36, .84, .92, .84, .89, .62, 0), (2.36, .45, .70, .76, .70, .78, .5, 0)]); trims(b, 4.7, .92, .80, 1.0, 2.31, -2.35, hh=.12, th=.20); mirrors(b, w, .68, 1.12, 1.1); arches(b, w, (1.42, -1.34), .37); [b.wheel(k * (w + .012), y, .37, .24) for y in (1.42, -1.34) for k in (-1, 1)]; return b
def van():
    b = B(); w = .97; body(b, [(-2.58, .42, 1.05, 1.70, .80, .88, .72, 2), (-2.50, .28, 1.08, 1.88, .90, w, .76, 3), (-2.36, .26, 1.08, 1.94, .90, w, .78, 1), (-1.1, .25, 1.08, 1.97, .90, w, .79, 3), (-1.0, .25, 1.08, 1.97, .90, w, .79, 1), (.10, .25, 1.07, 1.96, .90, w, .79, 3), (.2, .25, 1.07, 1.955, .90, w, .79, 1), (1.05, .25, 1.04, 1.86, .90, w, .76, 2), (1.92, .26, 1.0, 1.14, .90, .96, .76, 0), (2.42, .34, .84, .93, .86, .90, .64, 0), (2.52, .45, .70, .76, .70, .78, .5, 0)]); trims(b, 5.1, .93, .78, 1.1, 2.46, -2.56, th=.30, tw=.20); mirrors(b, w, 1.35, 1.12, 1.2); arches(b, w, (1.62, -1.58), .35); [b.wheel(k * (w + .012), y, .35, .23) for y in (1.62, -1.58) for k in (-1, 1)]; return b
def porter():
    b = B(); w = .86; body(b, [(.72, .42, 1.12, 1.80, .80, w, .70, 3), (.80, .36, 1.12, 1.90, .80, w, .74, 1), (1.55, .34, 1.12, 1.92, .80, w, .75, 3), (1.63, .34, 1.12, 1.91, .80, w, .75, 1), (1.95, .34, 1.10, 1.86, .80, w, .73, 2), (2.42, .36, 1.02, 1.12, .80, w, .76, 0), (2.56, .42, .92, .98, .76, .82, .70, 0)]); trims(b, 5.1, .84, .74, .62, 2.56, -2.58, hw=.26, hh=.20, tw=.16, th=.12, plate=.30); mirrors(b, w, 2.10, 1.30, 1.4)
    b.box((0, -.95, .74), (1.74, 3.26, .07), BLACK); b.box((0, -.95, .56), (.8, 3.2, .26), BLACK); t = .035
    for c, d in (((0, -2.57, .97), (1.72, t, .40)), ((-.85, -.95, .97), (t, 3.24, .40)), ((.85, -.95, .97), (t, 3.24, .40)), ((0, .66, 1.18), (1.72, t, .82))): b.box(c, d, PAINT)
    b.box((0, -.9, 1.10), (1.4, 2.6, .55), CARGO, (.9, .95)); [b.wheel(k * (w - .01), y, .31, .20) for y in (1.72, -1.55) for k in (-1, 1)]; return b
def boxtruck():
    b = B(); w = 1.22; body(b, [(3.55, .60, 1.65, 2.66, 1.1, w, 1.05, 3), (3.68, .50, 1.65, 2.80, 1.1, w, 1.10, 1), (4.75, .48, 1.62, 2.80, 1.1, w, 1.10, 2), (5.30, .48, 1.50, 1.62, 1.1, w, 1.14, 0), (5.42, .55, 1.40, 1.46, 1.06, 1.16, 1.05, 0)]); trims(b, 11, 1.2, .88, .85, 5.42, -5.32, hw=.40, hh=.20, tw=.30, th=.14, plate=.45); mirrors(b, w + .05, 5.15, 2.0, 2.2); b.box((0, 3.95, 3.02), (2.1, 1.0, .42), PAINT, (.92, .55), (0, -.18))
    b.box((0, -.95, 2.28), (2.44, 8.75, 2.45), CARGO); b.box((0, -.95, .90), (.9, 8.7, .28), BLACK); [b.box((k * 1.20, -1.2, .82), (.05, 4.2, .45), CARGO) for k in (-1, 1)]; b.box((0, -5.30, .55), (2.3, .08, .12), CHROME); [b.box((k * 1.222, -.95, z), (.015, 8.7, .05), CHROME) for k in (-1, 1) for z in (1.12, 3.44)]
    [b.wheel(k * 1.20, y, .50, .30) for y in (4.35, 1.55, -3.10, -4.25) for k in (-1, 1)]; return b
def tanker():
    b = boxtruck(); b2 = B(); keep = [(f, m) for f, m in zip(b.f, b.m)]; return b
def coach():
    b = B(); w = 1.245; ys = [-5.85, -5.72, -5.1] + [-5.1 + 1.52 * k for k in range(1, 7)] + [5.2, 5.72, 5.95]; st = []
    for i, y in enumerate(ys): e = i == 0 or i == len(ys) - 1; st.append((y, .55 if e else .36, 1.90 if not e else 1.85, 3.30 if e else 3.46, 1.05 if e else 1.16, w - (.10 if e else 0), 1.02 if e else 1.12, 1 if 1 < i < len(ys) - 3 else (2 if i == len(ys) - 2 or False else 3)))
    body(b, st); b.box((0, 5.945, 2.42), (2.10, .10, 1.50), GLASS, (.94, .6)); b.box((0, -5.85, 2.60), (1.7, .10, .75), GLASS); trims(b, 12, 1.2, .82, 1.15, 5.95, -5.87, hw=.42, hh=.22, tw=.20, th=.55, plate=.5); b.box((0, -1.5, 3.55), (1.6, 3.4, .22), PAINT, (.9, .92))
    for k in (-1, 1):
        for i in range(8): b.box((k * 1.236, -5.1 + 1.52 * i * .905, 2.66), (.012, .06, 1.35), BLACK)
        b.box((k * 1.248, 0, 1.45), (.008, 9.6, .16), CHROME); b.box((k * 1.45, 6.02, 2.35), (.24, .12, .52), BLACK)
    [b.wheel(k * 1.235, y, .50, .30) for y in (3.35, -2.75, -4.05) for k in (-1, 1)]; return b
def lod(o, r, n): 
    c = o.copy(); c.data = o.data.copy(); c.name = n; sc.collection.objects.link(c); q = c.modifiers.new('d', 'DECIMATE'); q.ratio = r; dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(c.evaluated_get(dg)); c.modifiers.clear(); c.data = m; m.name = n; print(n, sum(len(p.vertices) - 2 for p in m.polygons)); return c
R = [make(sedan(), 'sedan'), make(suv(), 'suv'), make(van(), 'van'), make(porter(), 'porter'), make(boxtruck(), 'truck'), make(coach(), 'coach')]
R += [lod(R[0], .16, 'sedan_l'), lod(R[1], .16, 'suv_l'), lod(R[2], .18, 'van_l'), lod(R[3], .22, 'porter_l'), lod(R[4], .17, 'truck_l'), lod(R[5], .17, 'coach_l')]
import bmesh
for o in R:  # consistent outward faces for every loose part
    g = bmesh.new(); g.from_mesh(o.data); g.verts.ensure_lookup_table(); w = g.copy(); bmesh.ops.remove_doubles(w, verts=w.verts, dist=1e-4); g.free(); bmesh.ops.recalc_face_normals(w, faces=w.faces); w.to_mesh(o.data); w.free()
for o in R:
    o.data.materials.clear()
    for p in o.data.polygons: p.material_index = 0
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_materials='NONE', export_yup=True)
if len(sys.argv) > 2:
    m = bpy.data.materials.new('pv'); m.use_nodes = True; nt = m.node_tree; uv = nt.nodes.new('ShaderNodeUVMap'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(uv.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); cr.color_ramp.interpolation = 'CONSTANT'; e = cr.color_ramp.elements; cols = [(.6, .62, .65), (.01, .012, .015), (.02, .02, .02), (.5, .5, .5), (.015, .015, .015), (1, .95, .85), (.4, .01, .01), (.8, .8, .8), (.65, .66, .68)]; e[0].color = (*cols[0], 1); e[1].position = .08; e[1].color = (*cols[1], 1)
    for i in range(2, 9): q = e.new(i / 10 - .02); q.color = (*cols[i], 1)
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .25
    for i, o in enumerate(R): o.data.materials.append(m); o.location = ((i % 3) * 5.5, -(i // 3) * 14 + (0 if i < 3 else 0), 0); o.rotation_euler = (0, 0, math.radians(35 if i % 2 else 205))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .65, .8, 1); l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = 3; l.rotation_euler = (.7, .3, 0); sc.collection.objects.link(l); bpy.ops.mesh.primitive_plane_add(size=200)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.location = (5.5, 24, 13); c.rotation_euler = (math.radians(60), 0, math.pi); c.data.lens = 26; r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; r.resolution_x, r.resolution_y = 1500, 900; r.threads_mode = 'FIXED'; r.threads = 2; r.image_settings.file_format = 'JPEG'; r.filepath = sys.argv[2]; bpy.ops.render.render(write_still=True)
