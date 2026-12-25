"""Shared split -> unwrap -> bake -> export path for the light-mapped scenes (city terrace, space deck)."""
import time
from bl import *

def puff(name, lo, hi, m, amp=.012, seed=0, n=26, group='static', power=.38):
    """soft cushion: superellipsoid with broad noise"""
    c = (Vector(lo) + Vector(hi)) / 2; s = (Vector(hi) - Vector(lo)) / 2
    sp = lambda v, p: math.copysign(abs(v) ** p, v)
    def fn(u, v):
        a = u * 2 * math.pi; b = (v - .5) * math.pi; cb, sb = math.cos(b), math.sin(b)
        x = sp(cb, power) * sp(math.cos(a), power); y = sp(cb, power) * sp(math.sin(a), power); z = sp(sb, .62)
        w = noise.noise(Vector((x * s.x * 9 + seed * 3, y * s.y * 9, seed))) * amp
        return (c.x + x * s.x, c.y + y * s.y, c.z + z * s.z + w * (1 if z > 0 else .3))
    o = grid(name, fn, n * 2, n, m, group); boxuv(o.data, SRC[m.name].tile); return o

def light(kind, loc, energy, set_, color=(1, 1, 1), size=.1, rot=(0, 0, 0), sy=None):
    l = bpy.data.lights.new('l', kind); l.energy = energy; l.color = color; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o['set'] = set_
    if kind == 'AREA': l.shape = 'RECTANGLE' if sy else 'SQUARE'; l.size = size; l.size_y = sy or size
    else: l.shadow_soft_size = size
    return o

def unwrap(obs, margin=.0011):
    for o in obs: o.data.uv_layers.active = o.data.uv_layers.get('lm') or o.data.uv_layers.new(name='lm')
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0., area_weight=0., correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', margin_method='ADD', margin=margin, shape_method='AABB')
    bpy.ops.object.mode_set(mode='OBJECT')
    arr = []
    for o in obs: a = np.empty(len(o.data.loops) * 2); o.data.uv_layers['lm'].uv.foreach_get('vector', a); arr.append(a)
    mx = max(a.max() for a in arr)
    if mx > 1:
        for o, a in zip(obs, arr): o.data.uv_layers['lm'].uv.foreach_set('vector', a / (mx * 1.0005))

def gl(lo, hi): return (lo[0], lo[2], -hi[1]), (hi[0], hi[2], -lo[1])

def finish(h, tag, out, sets, size, special=(), hits=(), cols=(), q=1., world=None):
    """sets: [(light-set key, samples, world strength)]"""
    update(); objs = [o for o in bpy.data.objects if o.type == 'MESH']
    static = [o for o in objs if o['group'] == 'static']; props = [o for o in objs if o['group'] == 'prop']; spec = [o for o in objs if o['group'] in special]
    for o in static:
        if o.data.users > 1: o.data = o.data.copy()
    pm = mat(Src('proxym', color=(.5, .5, .5, 1))); px = proxies(props, pm); info = []
    for i, p in enumerate(px):
        lo, hi = bounds(p); info.append((p['prop'], np.array(lo), np.array(hi))); p.data.attributes.new('grp', 'INT', 'FACE').data.foreach_set('value', [i] * len(p.data.polygons))
    room = join(static, 'room'); both = [room]
    if px:
        pj = join(px, 'proxy'); both.append(pj)
        for v in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(pj, v, False)
    unwrap(both); sc = cycles(1); bg = sc.world.node_tree.nodes['Background']
    if world: world(sc.world.node_tree, bg)
    for o in spec: o.hide_render = True
    lmdir = os.environ.get('LM_DIR', '/tmp')
    for i, (key, smp, ws) in enumerate(sets):
        f = f'{lmdir}/{tag}_lm_{key}.npy'
        if not (os.environ.get('REUSE_LM') and os.path.exists(f)):
            for o in bpy.data.objects:
                if o.type == 'LIGHT': o.hide_render = o['set'] != key
            bg.inputs['Strength'].default_value = ws; sc.cycles.samples = max(4, int(smp * q)); t0 = time.time()
            a = bake_set(room, size)
            if px: b = bake_set(pj, size); k = (b[..., 3] > .5) & ~(a[..., 3] > .5); a[k] = b[k]
            np.save(f, a.astype(np.float32)); print('bake', key, round(time.time() - t0), 's mean', a[a[..., 3] > .5][:, :3].mean(0), flush=True)
    for i, a in enumerate(fill_dark([np.load(f'{lmdir}/{tag}_lm_{k[0]}.npy') for k in sets], *((.02, 3) if tag == 'space' else ()))): h.texture('lm%d' % i, lm_image(denoise(a)), False, 5, maxl=4)
    emit(h, 'room', room, corners(room))
    if px:
        ar = np.empty(len(pj.data.loops) * 2); pj.data.uv_layers['lm'].uv.foreach_get('vector', ar); ar = ar.reshape(-1, 2)
        grp = np.empty(len(pj.data.polygons), int); pj.data.attributes['grp'].data.foreach_get('value', grp)
        for i, (nm, lo, hi) in enumerate(info):
            acc = {k: ([], []) for k in range(6)}
            for pi in np.where(grp == i)[0]:
                p = pj.data.polygons[pi]; n = np.array(p.normal); a = np.abs(n).argmax(); k = a * 2 + int(n[a] > 0); u, v = [z for z in range(3) if z != a]
                for li in p.loop_indices:
                    t = (np.array(pj.data.vertices[pj.data.loops[li].vertex_index].co) - lo) / (hi - lo); acc[k][0].append((1, t[u], t[v])); acc[k][1].append(ar[li])
            tab = [np.linalg.lstsq(np.array(acc[k][0]), np.array(acc[k][1]), rcond=None)[0] for k in range(6)]
            o = bpy.data.objects[nm]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            proxy_uv(o, (lo, hi, tab)); emit(h, nm.split('.')[0], o, corners(o, ao=vertex_ao(o, 28, .25)))
    for o in spec: apply_xf(o); emit(h, o['group'], o, corners(o))
    for i, (n, lo, hi) in enumerate(hits): a, b = gl(lo, hi); h.node('hit_%s.%d' % (n, i), -1, None, a, b)
    for i, (lo, hi) in enumerate(cols): a, b = gl(lo, hi); h.node('col%d' % i, -1, None, a, b)
    h.write(out)

def sky_world(nt, bg):
    geo = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeMapRange')
    nt.links.new(geo.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], r.inputs['Value'])
    for k, v in (('From Min', -.15), ('From Max', .1), ('To Min', .3), ('To Max', 1.)): r.inputs[k].default_value = v
    nt.links.new(r.outputs[0], bg.inputs['Color'])
