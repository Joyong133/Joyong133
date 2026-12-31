extends Node3D
# dev only: -- <char>[,<char>..] out.png cols "yaw,pitch,dist" "joy:0.8+a:0.5,smile:0.8,..."   heads up close, one cell per expression
func _ready():
	RenderingServer.render_loop_enabled = false   # only the saved frames are drawn; run with --fixed-fps 30
	var a := OS.get_cmdline_user_args(); var env := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.62, 0.74, 0.84); env.environment = e; add_child(env)
	var cam := Camera3D.new(); add_child(cam); cam.current = true; cam.near = 0.02; cam.fov = 20.0; var v := a[3].split_floats(","); var imgs := []
	for n in a[0].split(","):
		var c := CharModel.make(n); add_child(c); if Roster.WHO.has(n): Gear.dress(c, n)
		c.set_shadow(Vector3.ZERO, Vector3.UP); c.play("idle", 0.0, 1.0, 0.0, true); c._blink = 1e9
		for i in 20: await get_tree().process_frame
		var head: Transform3D = c.global_transform * c.skel.get_bone_global_pose(c.skel.find_bone("Head")); var o := head.origin + Vector3(0, 0.075, 0)
		var d := Vector3(sin(deg_to_rad(v[0])) * cos(deg_to_rad(v[1])), sin(deg_to_rad(v[1])), -cos(deg_to_rad(v[0])) * cos(deg_to_rad(v[1]))); cam.position = o + d * v[2]; cam.look_at(o)
		for q in a[4].split(","):
			for k in c._expr_t: c._expr_t[k] = 0.0
			for p in q.split("+"): if p.contains(":"): c._expr_t[p.get_slice(":", 0)] = float(p.get_slice(":", 1))
			for i in 24: await get_tree().process_frame
			RenderingServer.render_loop_enabled = true; await get_tree().process_frame; await RenderingServer.frame_post_draw; imgs.append(get_viewport().get_texture().get_image()); RenderingServer.render_loop_enabled = false
		c.queue_free(); await get_tree().process_frame
	var cols := int(a[2]); var w: int = imgs[0].get_width(); var h: int = imgs[0].get_height(); var o2 := Image.create(w * cols, h * ceili(float(imgs.size()) / cols), false, Image.FORMAT_RGB8)
	for i in imgs.size(): imgs[i].convert(Image.FORMAT_RGB8); o2.blit_rect(imgs[i], Rect2i(0, 0, w, h), Vector2i(w * (i % cols), h * (i / cols)))
	o2.save_png(a[1]); get_tree().quit()
