"""usage: cabin_preview.py <blend> <tex dir> <out prefix> [views...]  Cycles beauty preview"""
import bpy, sys, math; from mathutils import Vector
B, T, O = sys.argv[1:4]; VW = sys.argv[4:] or ['eye']; bpy.ops.wm.open_mainfile(filepath=B); sc = bpy.context.scene; TILE = [.45, .35, .45, 1.6, .5, .25, .5, .5]
for m in bpy.data.materials:
    if 'layer' not in m: continue
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; l = m['layer']; N = nt.nodes.new; k = nt.links.new
    uv = N('ShaderNodeUVMap'); uv.uv_map = 'UV1'; a = N('ShaderNodeTexImage'); a.image = bpy.data.images.load(f'{T}/c{l}_a.png', check_existing=True); n = N('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{T}/c{l}_n.png', check_existing=True); n.image.colorspace_settings.name = 'Non-Color'
    mx = N('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = [2 * v for v in m['tint']]; nm = N('ShaderNodeNormalMap'); nm.uv_map = 'UV1'; k(uv.outputs[0], a.inputs[0]); k(uv.outputs[0], n.inputs[0]); k(a.outputs[0], mx.inputs[0]); k(mx.outputs[0], b.inputs['Base Color']); k(n.outputs[0], nm.inputs['Color']); k(nm.outputs[0], b.inputs['Normal'])
    if m['emit']: b.inputs['Emission Strength'].default_value = m['emit'] * 1.5
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; g = w.node_tree.nodes.new('ShaderNodeTexSky'); 
try: g.sky_type = 'MULTIPLE_SCATTERING'
except Exception: pass
g.sun_elevation = math.radians(38); g.sun_rotation = math.radians(60); w.node_tree.links.new(g.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .12
gr = bpy.data.meshes.new('gr'); gr.from_pydata([(-90, -90, -1.32), (90, -90, -1.32), (90, 90, -1.32), (-90, 90, -1.32)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('gr', gr); sc.collection.objects.link(go); gm = bpy.data.materials.new('gm'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.16, .17, .12, 1); gr.materials.append(gm)
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 14; sc.cycles.use_denoising = True; r.resolution_x, r.resolution_y = 900, 600; r.threads_mode = 'FIXED'; r.threads = 4; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = 1.3
VIEWS = {'eye': ((.845, .195 + .02, 1.17), (-8, 0), 84), 'eyeL': ((-.87, .195, 1.17), (15, -8), 84), 'front': ((.845, 3.17, 1.17), (15, -8), 84), 'aisle': ((.25, -3.6, 1.55), (0, -8), 80), 'seat': ((.9, 4.9 - 3.3, 1.35), (165, -20), 60), 'down': ((.845, .22, 1.17), (0, -55), 84), 'side': ((.845, .22, 1.17), (-75, -5), 84), 'back': ((.25, 3.7, 1.5), (180, -10), 80), 'drv': ((-.1, 3.7, 1.2), (12, -22), 80)}
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.clip_start = .02; r.image_settings.file_format = 'JPEG'
for v in VW: p, (yaw, pit), fov = VIEWS[v]; c.location = p; c.rotation_euler = (math.radians(90 + pit), 0, math.radians(yaw)); c.data.angle = math.radians(fov); r.filepath = f'{O}_{v}.jpg'; bpy.ops.render.render(write_still=True)
