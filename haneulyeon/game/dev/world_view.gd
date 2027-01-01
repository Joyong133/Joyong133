extends Node3D
# dev only (LAND = which one, HIDE = moving parts to leave out): -- out.png cols "px,py,pz,tx,ty,tz,fov[,hour]" ...   py/ty given as +h mean height above the ground there
func _ready():
	RenderingServer.render_loop_enabled = false
	var a := OS.get_cmdline_user_args(); var t := Time.get_ticks_msec()
	var env := WorldEnvironment.new(); var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color.BLACK; env.environment = e; add_child(env)
	G.land = Land.make(OS.get_environment("LAND") if OS.has_environment("LAND") else "l1")
	var w := World.new(); add_child(w); await w.build(); print("world built in ", Time.get_ticks_msec() - t, " ms")
	for k in OS.get_environment("HIDE").split(",", false): w.moving[k].visible = false
	var cam := Camera3D.new(); add_child(cam); cam.current = true; cam.near = 0.08; cam.far = 3000
	var imgs := []
	for k in range(2, a.size()):
		var s := a[k].split(","); var p := PackedFloat32Array()
		for i in s.size(): p.append(float(s[i]) + (w.height(float(s[i - 1]), float(s[i + 1])) if s[i].begins_with("+") else 0.0))
		cam.position = Vector3(p[0], p[1], p[2]); cam.look_at(Vector3(p[3], p[4], p[5])); cam.fov = p[6]
		w.set_hour(p[7] if p.size() > 7 else 10.0); w.day_speed = 0.0
		w.tick(0.5, cam.position, -cam.global_basis.z, cam.position - Vector3(0, 50, 0)); w.trees.refresh(cam.position, -cam.global_basis.z)
		RenderingServer.render_loop_enabled = true
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		imgs.append(get_viewport().get_texture().get_image())
		print(k - 2, " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		RenderingServer.render_loop_enabled = false
	var cols := int(a[1]); var iw: int = imgs[0].get_width(); var ih: int = imgs[0].get_height()
	var o := Image.create(iw * cols, ih * ceili(float(imgs.size()) / cols), false, Image.FORMAT_RGB8)
	for k in imgs.size():
		imgs[k].convert(Image.FORMAT_RGB8); o.blit_rect(imgs[k], Rect2i(0, 0, iw, ih), Vector2i(iw * (k % cols), ih * (k / cols)))
	o.save_png(a[0]); get_tree().quit()
