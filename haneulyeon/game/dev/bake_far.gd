extends Node3D
# dev only: takes the pictures for the trees on the horizon.  -- <work dir> <plants scene>   far.json lists [name, half width, lower edge]; writes far_a.png (colour) and far_b.png (light, bark, flowers and fruit), 16 pictures per row
const R := 384
func _ready():
	RenderingServer.render_loop_enabled = false
	var a := OS.get_cmdline_user_args(); var dir := a[0]; var list: Array = JSON.parse_string(FileAccess.get_file_as_string(dir + "/far.json"))
	var src: String = FileAccess.get_file_as_string("res://shaders/leaves.gdshader"); var end := src.find("	ALBEDO = toon_fog(")
	var tail := "	ALPHA = step(0.5, cut); ALPHA_SCISSOR_THRESHOLD = 0.5;\n}\n"; src = src.replace(", alpha_to_coverage", ""); end = src.find("	ALBEDO = toon_fog(")
	var bark := "float bark = solid && (layer == 66.0 || layer == 75.0 || layer == 90.0) ? 1.0 : 0.0; float fruit = solid && layer == 64.0 ? 1.0 : 0.0;\n"
	var mats: Array[ShaderMaterial] = []
	for s: String in [src.left(end) + "	ALBEDO = a;\n" + tail, src.left(end) + bark + "	ALBEDO = vec3(lit, bark, fruit);\n" + tail]:
		var sh := Shader.new(); sh.code = s; var m := ShaderMaterial.new(); m.shader = sh; m.set_shader_parameter("cards", load("res://assets/world/leaf_cards.png")); m.set_shader_parameter("tex", load("res://assets/world/world_tex.png")); mats.append(m)
	var pl: Node3D = load(a[1]).instantiate(); var mesh := {}
	for m: MeshInstance3D in pl.get_children(): mesh[String(m.name)] = m.mesh
	var vp := SubViewport.new(); vp.size = Vector2i(R, R); vp.transparent_bg = true; vp.own_world_3d = true; vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(vp)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.near = 1.0; cam.far = 200.0; vp.add_child(cam); cam.current = true
	var mi := MeshInstance3D.new(); mi.custom_aabb = AABB(Vector3(-40, -40, -40), Vector3(80, 80, 80)); vp.add_child(mi)
	RenderingServer.global_shader_parameter_set("g_time", 0.0)
	for k in 4: RenderingServer.global_shader_parameter_set("g_open%d" % k, Vector4(0, -1000, 0, 0))
	RenderingServer.global_shader_parameter_set("g_fx_light", Vector4(0, -1000, 0, 0.1))
	var W := 16 * R; var out: Array[Image] = []
	for i in 2: out.append(Image.create(W, ceili(list.size() * 8 / 16.0) * R, false, Image.FORMAT_RGBA8))
	var t := Time.get_ticks_msec()
	for i in list.size():
		mi.mesh = mesh[list[i][0]]; var hw: float = list[i][1]; var c := Vector3(0, list[i][2] + hw, 0); cam.size = hw * 2.0
		for k in 8:
			var d := Vector3(sin(k * TAU / 8.0), 0, cos(k * TAU / 8.0)); cam.position = c + d * 60.0; cam.look_at(c)
			RenderingServer.global_shader_parameter_set("g_eye", c + d * 100.0)
			for q in 2:
				mi.material_override = mats[q]; vp.render_target_update_mode = SubViewport.UPDATE_ONCE
				RenderingServer.render_loop_enabled = true; await get_tree().process_frame; await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false
				var im := vp.get_texture().get_image(); im.convert(Image.FORMAT_RGBA8); var n := i * 8 + k
				out[q].blit_rect(im, Rect2i(0, 0, R, R), Vector2i((n % 16) * R, (n / 16) * R))
	out[0].save_png(dir + "/far_a.png"); out[1].save_png(dir + "/far_b.png"); print("far pictures ", list.size() * 8, " in ", Time.get_ticks_msec() - t, " ms"); get_tree().quit()
