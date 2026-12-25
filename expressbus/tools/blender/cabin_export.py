"""usage: cabin_export.py <blend> <out dir>   writes *.kmsh (raw vertex data) for the Godot mesh builder"""
import bpy, sys, math, bmesh, numpy as np
B, O = sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=B); sc = bpy.context.scene
def dump(o, name, ratio=None, lift=1.32, uv2=True):
    me = o.data.copy(); q = bpy.data.objects.new('t', me); sc.collection.objects.link(q)
    if ratio: m = q.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(q.evaluated_get(dg)); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(42))
    else: m = q.modifiers.new('t', 'TRIANGULATE'); m.keep_custom_normals = True; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(q.evaluated_get(dg))
    U = 'UV1' if 'UV1' in me.uv_layers else me.uv_layers[0].name; me.calc_tangents(uvmap=U); n = len(me.loops); g = lambda c, a, k, t=np.float32: (lambda z: (c.foreach_get(a, z), z.reshape(-1, k) if k > 1 else z)[1])(np.empty(n * k, t))
    vi = g(me.loops, 'vertex_index', 1, np.int32); P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)[vi]; N = g(me.loops, 'normal', 3); T = g(me.loops, 'tangent', 3); S = g(me.loops, 'bitangent_sign', 1); a = np.empty(n * 2, np.float32); me.uv_layers[U].data.foreach_get('uv', a); a = a.reshape(-1, 2).copy(); b = np.zeros_like(a)
    if uv2 and 'UV2' in me.uv_layers: b = np.empty(n * 2, np.float32); me.uv_layers['UV2'].data.foreach_get('uv', b); b = b.reshape(-1, 2).copy()
    mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); mi = np.repeat(mi, 3); C = np.zeros((n, 4), np.float32)
    for k, m in enumerate(me.materials):
        t = m.get('tint', [.5] * 3); l = m.get('layer', 5); code = int(l) + (8 if m.get('metal', 0) > .5 else 0) + (16 if m.name in ('led', 'ledblue', 'mirror') else 0); C[mi == k] = [*(math.sqrt(max(0, v)) for v in t), (code + .5) / 32]
    f = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); P = f(P); P[:, 1] += lift; N = f(N); T = f(T); a[:, 1] = 1 - a[:, 1]; b[:, 1] = 1 - b[:, 1]
    A = np.concatenate([P, N, T, -S[:, None] * -1, a, b, C], 1).astype(np.float32); K = np.round(A * [2e4] * 1 if False else A * np.array([2e4] * 3 + [200] * 3 + [8] * 3 + [1] + [2048] * 2 + [16384] * 2 + [255] * 4)).astype(np.int64); _, ix, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); V = A[ix]; I = inv.reshape(-1, 3)[:, ::-1].astype(np.int32)
    with open(f'{O}/{name}.kmsh', 'wb') as w: np.array([len(V), I.size, V.shape[1], 0], np.int32).tofile(w); V.tofile(w); I.tofile(w)
    print(name, 'verts', len(V), 'tris', len(I)); bpy.data.objects.remove(q)
D = bpy.data.objects; dump(D['shell'], 'shell'); dump(D['hull'], 'hull', uv2=False)
for s in ('seat_lr', 'seat_r'):
    o = D[s]; dump(o, s + '0', lift=1.32)
    for k, r in ((1, .30), (2, .10)): dump(o, f'{s}{k}', r)
ex = [o for o in D if o.name.startswith('02_low') or 'extinguisher' in o.name.lower()]
for o in ex[:1]:
    if o.type == 'MESH': o.data.transform(o.matrix_world); o.matrix_world.identity(); dump(o, 'ext', .16)
