extends Node3D
# dev only: -- <glb> <tex strip png> out.png spacing "px,py,pz,tx,ty,tz,fov" ...  items in a row along x, run with --fixed-fps 30
func _ready():
	RenderingServer.render_loop_enabled = false
	var a := OS.get_cmdline_user_args()
	var env := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.62,0.80,0.93); env.environment = e; add_child(env)
	var strip := Image.load_from_file(a[1]); var ims: Array[Image] = []
	for i in int(strip.get_height() / strip.get_width()):
		var im := strip.get_region(Rect2i(0, i * strip.get_width(), strip.get_width(), strip.get_width())); im.convert(Image.FORMAT_RGB8); im.generate_mipmaps(); ims.append(im)
	var ta := Texture2DArray.new(); ta.create_from_images(ims)
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/world.gdshader"); m.set_shader_parameter("tex", ta)
	var cs := Image.load_from_file(a[1].get_base_dir() + "/leaf_cards.png"); var cl: Array[Image] = []
	for i in int(cs.get_height() / cs.get_width()): var im := cs.get_region(Rect2i(0, i * cs.get_width(), cs.get_width(), cs.get_width())); im.generate_mipmaps(); cl.append(im)
	var tc := Texture2DArray.new(); tc.create_from_images(cl); var lm := ShaderMaterial.new(); lm.shader = load("res://shaders/leaves.gdshader"); lm.set_shader_parameter("cards", tc); lm.set_shader_parameter("tex", ta)
	var d := GLTFDocument.new(); var s := GLTFState.new(); d.append_from_file(a[0], s)
	var n: Node3D = d.generate_scene(s); add_child(n)
	var i := 0
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		if String(mi.name).ends_with("_c"): mi.material_override = lm; mi.position.x = (i - 1) * float(a[3]); continue
		mi.material_override = m; mi.position.x = i * float(a[3]); i += 1
	var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(400, 400); g.mesh = pm
	var gm := StandardMaterial3D.new(); gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; gm.albedo_color = Color(0.55, 0.70, 0.36); g.material_override = gm; add_child(g)
	var cam := Camera3D.new(); add_child(cam); cam.current = true; cam.near = 0.05; cam.far = 600
	var imgs := []
	for k in range(4, a.size()):
		var p := a[k].split_floats(","); cam.position = Vector3(p[0],p[1],p[2]); cam.look_at(Vector3(p[3],p[4],p[5])); cam.fov = p[6]; RenderingServer.global_shader_parameter_set("g_eye", cam.position)
		RenderingServer.render_loop_enabled = true
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		imgs.append(get_viewport().get_texture().get_image())
		RenderingServer.render_loop_enabled = false
	var w: int = imgs[0].get_width(); var h: int = imgs[0].get_height()
	var o := Image.create(w, h * imgs.size(), false, Image.FORMAT_RGB8)
	for k in imgs.size():
		imgs[k].convert(Image.FORMAT_RGB8); o.blit_rect(imgs[k], Rect2i(0,0,w,h), Vector2i(0, h * k))
	o.save_png(a[2]); get_tree().quit()
