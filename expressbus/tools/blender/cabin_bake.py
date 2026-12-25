"""usage: cabin_bake.py <blend> <outdir> <object: shell|allseats> <layer: L|R|F|A> <size> <samples> [threads]   -> <outdir>/<obj>_<layer>.npy (irradiance/pi, scalar)"""
import bpy, sys, math, numpy as np
B, O, OB, LY, N, SPP = *sys.argv[1:5], int(sys.argv[5]), int(sys.argv[6]); TH = int(sys.argv[7]) if len(sys.argv) > 7 else 4
bpy.ops.wm.open_mainfile(filepath=B); sc = bpy.context.scene
for m in bpy.data.materials:
    if 'layer' not in m: continue
    nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); t = m['tint']; led = m['emit'] and m.name == 'led'
    if led and LY == 'A': e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1); e.inputs[1].default_value = 40; nt.links.new(e.outputs[0], o.inputs[0]); continue
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*[min(.8, v * (.8 if m['metal'] else 1)) for v in t], 1); nt.links.new(d.outputs[0], o.inputs[0])
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
if LY == 'A': bg.inputs[1].default_value = 0
else:
    W, H = 256, 128; E = np.repeat((((np.arange(H) + .5) / H - .5) * np.pi)[:, None], W, 1)  # Blender: u = .5 - atan2(y, x) / 2pi
    u = (np.arange(W) + .5) / W; ph = u * 2 * np.pi - np.pi; dx, dy = np.cos(ph), -np.sin(ph); dx = np.broadcast_to(dx, (H, W)); dy = np.broadcast_to(dy, (H, W)); k = {'L': np.where(dx < 0, dx * dx, 0), 'R': np.where(dx > 0, dx * dx, 0), 'F': dy * dy}[LY]; v = np.where(E > 0, 1., .32) * k
    im = bpy.data.images.new('env', W, H, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.dstack([v, v, v, np.ones_like(v)]).astype(np.float32).ravel()); t = nt.nodes.new('ShaderNodeTexEnvironment'); t.image = im; nt.links.new(t.outputs[0], bg.inputs[0])
    P = [4.15, 2.62, 1.09, -.44, -1.97, -3.50, -5.03]
    def portal(c, sx, sy, r): l = bpy.data.lights.new('p', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = sx, sy; l.cycles.is_portal = True; q = bpy.data.objects.new('p', l); q.location = c; q.rotation_euler = r; sc.collection.objects.link(q)
    for s in (-1, 1):
        for a, b in zip(P, P[1:]): portal((s * 1.245, (a + b) / 2, 1.09), .86, 1.50, (0, s * math.pi / 2, 0))
    portal((-1.245, 4.95, .85), 1.40, 1.0, (0, -math.pi / 2, 0)); portal((1.245, 4.8, .3), 2.6, 1.2, (0, math.pi / 2, 0)); portal((0, 5.68, .8), 2.4, 1.9, (-math.pi / 2, 0, 0)); portal((0, -5.26, 1.26), 2.05, .60, (math.pi / 2, 0, 0))
for o in sc.objects:
    if o.type == 'MESH' and o.name not in ('shell', 'allseats', 'hull'): o.hide_render = True
o = bpy.data.objects[OB]; img = bpy.data.images.new('bake', N, N, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
for ms in o.material_slots: n = ms.material.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; ms.material.node_tree.nodes.active = n
o.data.uv_layers.active = o.data.uv_layers['UV2']; o.data.uv_layers['UV2'].active_render = True; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = SPP; c.use_adaptive_sampling = False; c.max_bounces = 6; c.diffuse_bounces = 6; c.sample_clamp_indirect = 4; r.threads_mode = 'FIXED'; r.threads = TH; r.bake.margin = 0; r.bake.use_clear = True
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True)
a = np.empty(N * N * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(N, N, 4)[::-1]; np.save(f'{O}/{OB}_{LY}.npy', np.dstack([a[..., :3].mean(2), a[..., 3]]).astype(np.float16)); print('BAKED', OB, LY, a[..., :3].mean(), a[..., 3].mean())
