"""usage: cabin_env.py <blend> <tex dir> <out.exr>  equirect reflection probe of the cabin (rgb lit interior, alpha 0 = window)"""
import bpy, sys, math; from mathutils import Vector
B, T, O = sys.argv[1:4]; VW = sys.argv[4:] or ['eye']; bpy.ops.wm.open_mainfile(filepath=B); sc = bpy.context.scene; TILE = [.45, .35, .45, 1.6, .5, .25, .5, .5]
for m in bpy.data.materials:
    if 'layer' not in m: continue
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; l = m['layer']; N = nt.nodes.new; k = nt.links.new
    uv = N('ShaderNodeUVMap'); uv.uv_map = 'UV1'; a = N('ShaderNodeTexImage'); a.image = bpy.data.images.load(f'{T}/c{l}_a.png', check_existing=True); n = N('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{T}/c{l}_n.png', check_existing=True); n.image.colorspace_settings.name = 'Non-Color'
    mx = N('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = [2 * v for v in m['tint']]; nm = N('ShaderNodeNormalMap'); nm.uv_map = 'UV1'; k(uv.outputs[0], a.inputs[0]); k(uv.outputs[0], n.inputs[0]); k(a.outputs[0], mx.inputs[0]); k(mx.outputs[0], b.inputs['Base Color']); k(n.outputs[0], nm.inputs['Color']); k(nm.outputs[0], b.inputs['Normal'])
    if m['emit']: b.inputs['Emission Strength'].default_value = m['emit'] * 1.5
ENVMODE = 1; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1.
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.use_denoising = True; r.film_transparent = True; r.resolution_x, r.resolution_y = 1024, 512; r.threads_mode = 'FIXED'; r.threads = 4
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.location = (.25, .2, 1.25); c.rotation_euler = (math.radians(90), 0, 0); c.data.type = 'PANO'; c.data.panorama_type = 'EQUIRECTANGULAR' if hasattr(c.data, 'panorama_type') else 0
if hasattr(c.data, 'cycles') and hasattr(c.data.cycles, 'panorama_type'): c.data.cycles.panorama_type = 'EQUIRECTANGULAR'
r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.filepath = O; bpy.ops.render.render(write_still=True)
