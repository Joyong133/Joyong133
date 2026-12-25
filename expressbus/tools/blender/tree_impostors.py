# usage: tree_impostors.py <assets/models dir> <out dir> <model> <object index> <slot>
import bpy,sys,math,mathutils
A,O,n,k,slot=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{A}/{n}/{n}.gltf')
sc=bpy.context.scene; r=sc.render; r.engine='CYCLES'; sc.cycles.samples=24; r.threads_mode='FIXED'; r.threads=2; r.film_transparent=True; r.resolution_x=r.resolution_y=512; sc.cycles.transparent_max_bounces=32; sc.cycles.use_denoising=False
w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=6
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); cam.data.type='ORTHO'; cam.data.clip_end=1000; sc.collection.objects.link(cam); sc.camera=cam
ob=[o for o in sc.objects if o.type=='MESH']; o=ob[k]
for q in ob: q.hide_render=q!=o
for m in bpy.data.materials: m.pass_index=1 if any(s in m.name for s in('leaves','twig')) else 0
vl=sc.view_layers[0]; vl.use_pass_diffuse_color=True; vl.use_pass_transmission_color=True; vl.use_pass_normal=True; vl.use_pass_ambient_occlusion=True; vl.use_pass_material_index=True
bb=[o.matrix_world@mathutils.Vector(c) for c in o.bound_box]; lo=[min(b[i] for b in bb) for i in range(3)]; hi=[max(b[i] for b in bb) for i in range(3)]; H=hi[2]-lo[2]; W=max(abs(v) for v in(lo[0],hi[0],lo[1],hi[1])); cx=(lo[0]+hi[0])/2; cy=(lo[1]+hi[1])/2; W=math.hypot(hi[0]-lo[0],hi[1]-lo[1])*.5
S=max(H,W*2)*1.02; cam.data.ortho_scale=S; r.image_settings.file_format='OPEN_EXR_MULTILAYER' if hasattr(r.image_settings,'media_type') is False else 'OPEN_EXR_MULTILAYER' if False else r.image_settings.file_format
if hasattr(r.image_settings,'media_type'): r.image_settings.media_type='MULTI_LAYER_IMAGE'
r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='16'
for v in range(4):
    a=v*math.pi/2; cam.location=(cx+math.sin(a)*200,cy-math.cos(a)*200,lo[2]+S/2-S*.005); cam.rotation_euler=(math.pi/2,0,a); r.filepath=f'{O}/{slot}_{v}.exr'; bpy.ops.render.render(write_still=True)
print('TREE',slot,n,'H/S %.3f'%(H/S),flush=True)
