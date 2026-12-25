"""usage: python cabin_build.py <assets> <out.blend> [preview dir]   builds cabin + 28 seats, textured preview materials"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cabin_parts import *; import cabin_lib as L, json
A, OUT = sys.argv[1], sys.argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
cabin(); orient(L.OBJ, [Vector((x, y, z)) for x in (-.87, .25, .845) for y in np.arange(-4.9, 3.9, 1.1) for z in (.35, 1.0, 1.45)] + [Vector(p) for p in ((-.1, 4.5, 1.2), (.6, 4.7, .3), (.6, 4.7, 1.2), (-.6, 4.6, .9), (.3, 5.2, .6), (0, 4.8, 1.6), (.8, 4.4, 1.6), (-.8, 4.4, 1.6))]); shell = join([o for o in L.OBJ], 'shell'); L.OBJ.clear(); V = {}
for n, (a, b) in {'seat_lr': (1, 1), 'seat_r': (0, 1)}.items(): seat(a, b); orient(L.OBJ, [Vector(p) for p in ((0, .9, 1.2), (0, -.9, 1.2), (.8, 0, .8), (-.8, 0, .8), (0, .9, .4), (0, -.9, .3), (0, 0, 1.9), (0, 1.0, .1))]); V[n] = join(list(L.OBJ), n); L.OBJ.clear()
hull(); H = join(list(L.OBJ), 'hull'); L.OBJ.clear()
bpy.ops.import_scene.gltf(filepath=f'{A}/models/korean_fire_extinguisher_01/korean_fire_extinguisher_01.gltf'); ex = [o for o in bpy.context.selected_objects if o.type == 'MESH']
# ---- lightmap unwrap (UV2)
def unwrap(o, ang=60, margin=.0012):
    me = o.data; l = me.uv_layers.new(name='UV2'); me.uv_layers.active = l; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(ang), island_margin=margin, area_weight=0., correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=margin, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    l = o.data.uv_layers['UV2']; uv = np.empty(len(o.data.loops) * 2, np.float32); l.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); print(o.name, 'uv2 range', uv.min(0), uv.max(0)); return uv
def cover(o):
    me = o.data; me.calc_loop_triangles(); l = me.uv_layers['UV2']; uv = np.empty(len(me.loops) * 2, np.float32); l.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', t); q = uv[t.reshape(-1, 3)]; a, b = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; return abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() / 2
unwrap(shell, 66, .0009); print('shell cover', cover(shell)); [(unwrap(o, 66, .004), print(o.name, 'cover', cover(o))) for o in V.values()]
CX, CY = 6, 5; parts = []
for i, (x, y, la, ra) in enumerate(SEATS):
    s = V['seat_lr' if la else 'seat_r'].copy(); s.data = s.data.copy(); s.name = f's{i + 1:02d}'; sc.collection.objects.link(s); s.data.transform(Matrix.Translation((x, y, 0))); l = s.data.uv_layers['UV2']; uv = np.empty(len(s.data.loops) * 2, np.float32); l.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2) * [.985, .985] + .0075; uv = (uv + [i % CX, i // CX]) / [CX, CY]; l.data.foreach_set('uv', uv.astype(np.float32).ravel()); parts.append(s)
bpy.ops.object.select_all(action='DESELECT'); [s.select_set(True) for s in parts]; bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); parts[0].name = 'allseats'
for o in V.values(): o.hide_render = True
for o in ex: o.location = (.60, 3.885, .02); o.rotation_euler = (0, 0, math.pi) if o.rotation_mode != 'QUATERNION' else o.rotation_euler
def tri(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
print('TRIS shell', tri(shell), {k: tri(o) for k, o in V.items()}, 'all', tri(parts[0])); json.dump(SEATS, open(OUT.replace('.blend', '_seats.json'), 'w')); bpy.ops.wm.save_as_mainfile(filepath=OUT)
