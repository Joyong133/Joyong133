"""Blender-side helpers: simple modelling, glTF import, light baking and export to .hsc"""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix, noise
from hsc import *

CACHE = None
SRC = {}      # blender material name -> Src
def reset(cache):
    global CACHE
    CACHE = cache
    bpy.ops.wm.read_factory_settings(use_empty=True)
    SRC.clear()

def mat(src, emit=None):
    """register a Src and create the matching Cycles material (used for bounce colours)"""
    if src.name in bpy.data.materials: return bpy.data.materials[src.name]
    SRC[src.name] = src
    m = bpy.data.materials.new(src.name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = .8; b.inputs['Metallic'].default_value = 0
    b.inputs['Specular IOR Level'].default_value = 0
    c = tuple(src.color[:3])
    if isinstance(src.base, str):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(src.base, check_existing=True)
        mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = c
        nt.links.new(t.outputs['Color'], mx.inputs[0]); nt.links.new(mx.outputs[0], b.inputs['Base Color'])
        if src.flags & (FOLIAGE | ALPHA): nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    else: b.inputs['Base Color'].default_value = (*c, 1)
    if emit: b.inputs['Emission Color'].default_value = (*emit[0], 1); b.inputs['Emission Strength'].default_value = emit[1]
    return m

def link(me, name, m, loc=(0, 0, 0), rot=(0, 0, 0), group='static'):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m is not None and not me.materials: me.materials.append(m)
    o.location = loc; o.rotation_euler = rot; o['group'] = group
    return o

def boxuv(me, tile, off=(0, 0)):
    """world-scale cube projection; long axis of thin parts follows the grain (v)"""
    uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    n = len(me.loops); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    vi = np.empty(n, int); me.loops.foreach_get('vertex_index', vi)
    pn = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', pn); pn = np.abs(pn.reshape(-1, 3))
    lt = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_total', lt)
    ax = np.repeat(pn.argmax(1), lt); p = co[vi]
    u = np.where(ax == 0, p[:, 1], p[:, 0]); v = np.where(ax == 2, p[:, 1], p[:, 2])
    uv.data.foreach_set('uv', (np.stack([u, v], 1) / tile + off).ravel())

def smooth(o, angle=40):
    for p in o.data.polygons: p.use_smooth = True
    m = o.data; bm = bmesh.new(); bm.from_mesh(m); a = math.radians(angle)
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < a
    bm.to_mesh(m); bm.free()

def box(name, lo, hi, m, bevel=0., seg=2, group='static', rotz=0, sub=0):
    lo, hi = Vector(lo), Vector(hi); c = (lo + hi) / 2; s = hi - lo
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(s) * .49), segments=seg, profile=.5, affect='EDGES')
    if sub: bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=sub, use_grid_fill=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if m.name in SRC: boxuv(me, SRC[m.name].tile, (c.x * .37 % 1, c.y * .61 % 1))
    o = link(me, name, m, c, (0, 0, rotz), group)
    if bevel: smooth(o, 50)
    return o

def lathe(name, prof, m, loc, seg=32, group='static', cap=True):
    bm = bmesh.new(); rings = []
    for r, z in prof: rings.append([bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)) for a in (i * 2 * math.pi / seg for i in range(seg))])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg): bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    if cap:
        if prof[0][0] > 1e-4: bm.faces.new(rings[0][::-1])
        if prof[-1][0] > 1e-4: bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if m.name in SRC: boxuv(me, SRC[m.name].tile)
    o = link(me, name, m, loc, group=group); smooth(o, 42); return o

def tube(name, pts, r, m, seg=10, group='static'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = max(1, seg // 4 - 1); cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    t = bpy.data.objects.new(name + '_c', cu); bpy.context.scene.collection.objects.link(t)
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
    me.materials.clear()
    if m.name in SRC: boxuv(me, SRC[m.name].tile)
    o = link(me, name, m, group=group); smooth(o, 50); return o

def grid(name, fn, nu, nv, m, group='static', tile=None, flip=False):
    """parametric surface: fn(u,v) -> (x,y,z), uv laid out in metres"""
    P = np.array([[fn(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)], float)
    faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    if flip: faces = [f[::-1] for f in faces]
    me = bpy.data.meshes.new(name); me.from_pydata(P.reshape(-1, 3).tolist(), [], faces)
    du = np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0).cumsum(); dv = np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1).cumsum()
    du = np.r_[0, du]; dv = np.r_[0, dv]; t = tile or SRC[m.name].tile
    uv = me.uv_layers.new(name='UVMap')
    for l in me.loops: uv.data[l.index].uv = (du[l.vertex_index % (nu + 1)] / t, dv[l.vertex_index // (nu + 1)] / t)
    for p in me.polygons: p.use_smooth = True
    return link(me, name, m, group=group)

def decimate(o, target):
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles)
    if n <= target: return o
    md = o.modifiers.new('d', 'DECIMATE'); md.ratio = target / n; md.use_collapse_triangulate = True
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); nm = bpy.data.meshes.new_from_object(ev)
    o.modifiers.clear(); o.data = nm
    return o

def gltf(asset, tris=3000, loc=(0, 0, 0), rot=0, scale=1., size=512, pick=None, group='prop', name=None, keep=None, drop=None, color=None):
    """import a Poly Haven model as one object, origin at its own origin"""
    before = set(bpy.data.objects); mats0 = set(bpy.data.materials)
    bpy.ops.import_scene.gltf(filepath=f'{CACHE}/models/{asset}/{asset}.gltf')
    new = [o for o in bpy.data.objects if o not in before]
    srcs = gltf_srcs(CACHE, asset, size); ms = []
    tot = 0
    for o in new:
        if o.type != 'MESH': continue
        if pick is not None and not any(p in o.name for p in pick): continue
        if drop and any(p in o.name for p in drop): continue
        o.data = o.data.copy(); o.data.transform(o.matrix_world); o.data.calc_loop_triangles(); tot += len(o.data.loop_triangles); ms.append(o)
    out = []
    for o in ms:
        me = o.data
        for i, mm in enumerate(me.materials):
            k = mm.name.split('.')[0]; s = srcs[k]
            if color: s.color = color
            me.materials[i] = mat(s)
        c = link(me, name or asset, None, group=group)
        if tot > tris: decimate(c, max(60, int(len(me.loop_triangles) * tris / tot)))
        out.append(c)
    for o in new: bpy.data.objects.remove(o)
    if len(out) > 1:
        with bpy.context.temp_override(active_object=out[0], object=out[0], selected_objects=out, selected_editable_objects=out): bpy.ops.object.join()
    o = out[0]
    for l in list(o.data.uv_layers)[1:]: o.data.uv_layers.remove(l)
    o.data.uv_layers[0].name = 'UVMap'
    o.location = loc; o.rotation_euler = (0, 0, rot); o.scale = (scale,) * 3; o['group'] = group
    return o

def bounds(o):
    c = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(p[i] for p in c) for i in range(3)]), Vector([max(p[i] for p in c) for i in range(3)])
def update(): bpy.context.view_layer.update()

def join(objs, name):
    update(); a = objs[0]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = a; bpy.ops.object.join(); a.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return a

# ---------------------------------------------------------------- mesh extraction
def corners(o, lm='lm', ao=None, sway=None):
    """triangulated per-corner arrays in GL space + material index + face attribute 'grp'"""
    me = o.data; me.calc_loop_triangles()
    if me.uv_layers.get('UVMap') is None: me.uv_layers.new(name='UVMap')
    try: me.calc_tangents(uvmap='UVMap'); has = True
    except Exception: has = False
    nl, nt = len(me.loops), len(me.loop_triangles)
    li = np.empty(nt * 3, int); me.loop_triangles.foreach_get('loops', li)
    vi = np.empty(nl, int); me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    cn = np.empty(nl * 3); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
    tn = np.zeros((nl, 3)); bs = np.ones(nl)
    if has:
        t = np.empty(nl * 3); me.loops.foreach_get('tangent', t); tn = t.reshape(-1, 3); me.loops.foreach_get('bitangent_sign', bs)
    bad = np.linalg.norm(tn, axis=1) < .1
    if bad.any(): tn[bad] = np.cross(cn[bad], [0.3, .9, .2]); tn[bad] /= np.linalg.norm(tn[bad], axis=1, keepdims=True) + 1e-9
    def uvl(n):
        l = me.uv_layers.get(n)
        if l is None: return np.zeros((nl, 2))
        a = np.empty(nl * 2); l.uv.foreach_get('vector', a); a = a.reshape(-1, 2); return np.stack([a[:, 0], 1 - a[:, 1]], 1)
    uv, uv1 = uvl('UVMap'), uvl(lm)
    pi = np.empty(nt, int); me.loop_triangles.foreach_get('polygon_index', pi)
    mi = np.empty(len(me.polygons), int); me.polygons.foreach_get('material_index', mi)
    col = np.ones((nl, 4)); ca = me.color_attributes.get('Col')
    if ca:
        n = len(ca.data); a = np.empty(n * 4); ca.data.foreach_get('color', a); a = a.reshape(-1, 4); col = a[vi] if ca.domain == 'POINT' else a
    if ao is not None: col[:, 3] = ao[vi]
    g = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)
    r = dict(pos=g(co[vi])[li], nrm=g(cn)[li], tan=np.c_[g(tn), bs][li], uv=uv[li], uv1=uv1[li], col=col[li], mat=mi[pi], poly=pi)
    r['sway'] = sway[vi][li] if sway is not None else None
    ga = me.attributes.get('grp')
    if ga: q = np.empty(len(me.polygons), int); ga.data.foreach_get('value', q); r['grp'] = q[pi]
    return r

def emit(h, name, o, c, sel=None, **kw):
    """write one hsc node per material used by the selected triangles"""
    sel = np.ones(len(c['mat']), bool) if sel is None else sel
    out = []
    for mi in np.unique(c['mat'][sel]):
        t = np.where(sel & (c['mat'] == mi))[0]; k = (t[:, None] * 3 + np.arange(3)).ravel()
        m = h.mesh(c['pos'][k], c['nrm'][k], c['tan'][k], c['uv'][k], c['uv1'][k], c['col'][k], c['sway'][k] if c.get('sway') is not None else None)
        s = SRC[o.data.materials[mi].name.split('.')[0]]
        h.node(name if len(np.unique(c['mat'][sel])) == 1 else f'{name}.{mi}', s.add(h), m, **kw); out.append(m)
    return out

def vertex_ao(o, rays=40, dist=.5, floor=None):
    from mathutils.bvhtree import BVHTree
    me = o.data; me.calc_loop_triangles()
    vs = [v.co.copy() for v in me.vertices]; bv = BVHTree.FromPolygons(vs, [tuple(t.vertices) for t in me.loop_triangles])
    rng = np.random.default_rng(1); d = rng.normal(size=(rays, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); D = [Vector(x) for x in d]
    out = np.ones(len(vs))
    for i, v in enumerate(me.vertices):
        n = v.normal; hit = w = 0
        p = v.co + n * .004
        for q in D:
            k = q.dot(n); q2 = q if k > 0 else -q; k = abs(k); w += k
            r = bv.ray_cast(p, q2, dist)
            if r[0] is not None: hit += k * (1 - r[3] / dist)
            elif floor is not None and q2.z < -.05 and (p.z - floor) / -q2.z < dist: hit += k * .6
        out[i] = 1 - hit / max(w, 1e-6)
    return np.clip(out, .08, 1)

# ---------------------------------------------------------------- light baking
def cycles(samples):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = False
    c.max_bounces = 8; c.diffuse_bounces = 7; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
    sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', '4')); sc.view_settings.view_transform = 'Raw'; sc.render.bake.margin = 8; sc.render.bake.margin_type = 'EXTEND'
    if sc.world is None: sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True
    return sc
def bake_set(o, size, indirect_only=False):
    """irradiance / pi at every lightmap texel -> float array, top row first"""
    img = bpy.data.images.new('bake', size, size, alpha=True, float_buffer=True)
    for m in o.data.materials:
        nt = m.node_tree; n = nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = img; nt.nodes.active = n
        for q in nt.nodes: q.select = q == n
    o.data.uv_layers.active = o.data.uv_layers['lm']
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'INDIRECT'} if indirect_only else {'DIRECT', 'INDIRECT'}, use_clear=True, margin=8)
    a = np.empty(size * size * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(size, size, 4)[::-1].copy()
    bpy.data.images.remove(img)
    return a
def denoise(a):
    """Open Image Denoise through Blender's compositor; islands were already extended by the bake margin"""
    h, w = a.shape[:2]; m = a[..., 3] > .5; x = np.ones((h, w, 4), np.float32); x[..., :3] = a[..., :3]
    if (~m).any():  # empty texels copy their nearest neighbour so that islands never bleed to black
        from scipy import ndimage
        i = ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True); x[..., :3] = a[..., :3][i[0], i[1]]
    src = bpy.context.scene; sc = bpy.data.scenes.new('dn'); img = bpy.data.images.new('dn', w, h, alpha=True, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(x[::-1].ravel()); img.update()
    ng = bpy.data.node_groups.new('dn', 'CompositorNodeTree'); sc.compositing_node_group = ng; ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    i = ng.nodes.new('CompositorNodeImage'); i.image = img; d = ng.nodes.new('CompositorNodeDenoise'); o = ng.nodes.new('NodeGroupOutput')
    ng.links.new(i.outputs['Image'], d.inputs['Image']); ng.links.new(d.outputs[0], o.inputs[0])
    cam = bpy.data.objects.new('dn', bpy.data.cameras.new('dn')); sc.collection.objects.link(cam); sc.camera = cam
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.use_compositing = w, h, 100, True; r.engine = 'CYCLES'; sc.cycles.samples = 1; sc.view_settings.view_transform = 'Raw'
    r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.filepath = os.path.join(os.environ.get('LM_DIR', '/tmp'), 'dn_%d.exr' % os.getpid())
    bpy.ops.render.render(write_still=True, scene=sc.name)
    e = bpy.data.images.load(r.filepath); e.colorspace_settings.name = 'Non-Color'; b = np.empty(w * h * e.channels, np.float32); e.pixels.foreach_get(b)
    b = b.reshape(h, w, -1)[::-1, :, :3].copy(); os.remove(r.filepath); bpy.data.images.remove(e); bpy.data.images.remove(img); bpy.data.scenes.remove(sc)
    return np.maximum(b, 0)
def lm_image(rgb):
    v = np.sqrt(np.clip(rgb / 4, 0, 1)); return np.dstack([(v * 255 + .5).astype(np.uint8), np.full(v.shape[:2], 255, np.uint8)])

def lm_unwrap(o, boost=None):
    """one non-overlapping lightmap layout for a joined object"""
    l = o.data.uv_layers.get('lm') or o.data.uv_layers.new(name='lm'); o.data.uv_layers.active = l
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0., area_weight=0., correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', margin_method='ADD', margin=.0012, shape_method='AABB')
    bpy.ops.object.mode_set(mode='OBJECT')
    a = np.empty(len(o.data.loops) * 2); l.uv.foreach_get('vector', a); a = a.reshape(-1, 2); print('lm bounds', a.min(0), a.max(0))
    if a.max() > 1: a /= a.max() * 1.0005; l.uv.foreach_set('vector', a.ravel())

def proxies(props, m, res=.12):
    """soft light for detailed props: a box around each one is light-mapped and the prop's vertices look up that box"""
    out = []; update()
    for o in props:
        lo, hi = bounds(o); e = .015
        p = box('px_' + o.name, lo - Vector((e,) * 3), hi + Vector((e,) * 3), m, sub=2)
        p.visible_camera = p.visible_diffuse = p.visible_glossy = p.visible_transmission = p.visible_shadow = False
        p['prop'] = o.name; out.append(p)
    return out
def apply_xf(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    if o.data.users > 1: o.data = o.data.copy()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
def fill_dark(sets, thr=.002, grow=1):
    """texels that no light set reaches lie inside overlapping solids: mark them empty so the denoiser fills them from their neighbours"""
    from scipy.ndimage import binary_dilation
    dark = binary_dilation(sum(a[..., :3].sum(2) for a in sets) < thr, iterations=grow)   # one more ring: texels cut by the edge of a solid
    for a in sets: a[..., 3][dark] = 0
    return sets
def proxy_uv(o, faces, force=None, mg=((.06, .94),) * 3):
    """faces: list of 6 (normal axis, sign, uv affine lookup) measured from the baked proxy; writes the 'lm' layer of o"""
    lo, hi, tab = faces; me = o.data
    l = me.uv_layers.get('lm') or me.uv_layers.new(name='lm')
    nl = len(me.loops); vi = np.empty(nl, int); me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    cn = np.empty(nl * 3); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
    # keep each polygon on one face of the box, otherwise its lookup would streak across the atlas
    lt = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_total', lt); pid = np.repeat(np.arange(len(lt)), lt)
    pn = np.zeros((len(lt), 3)); np.add.at(pn, pid, cn)
    ax = np.abs(pn).argmax(1); sg = (np.take_along_axis(pn, ax[:, None], 1)[:, 0] > 0).astype(int); f = (ax * 2 + sg)[pid]
    if force is not None: f[:] = force
    t = np.clip((co[vi] - lo) / np.maximum(hi - lo, 1e-6), *np.array(mg).T); uv = np.zeros((nl, 2))
    for k in range(6):
        s = f == k; a = k // 2; u, v = [i for i in range(3) if i != a]
        O, U, V = tab[k]; uv[s] = O + t[s, u][:, None] * U + t[s, v][:, None] * V
    l.uv.foreach_set('vector', uv.ravel())
