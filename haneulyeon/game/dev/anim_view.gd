extends Node3D
# dev only: -- <char>[+weapon[:l]] out.png cols "px,py,pz,tx,ty,tz,fov" "clip[@t],..." [lod=2.0]   one cell per clip (default t = .5 of the clip)
# lod = the headset's threshold in its own pixels (1680 across, 98 degrees): shows the reduced mesh it would pick from here
func _ready():
	RenderingServer.render_loop_enabled = false   # only the saved frames are drawn; run with --fixed-fps 30
	var a := OS.get_cmdline_user_args()
	var env := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.66,0.76,0.84); env.environment = e; add_child(env)
	var cs := a[0].split("+")
	var c := CharModel.make(cs[0]); add_child(c)
	for i in range(1, cs.size()):
		if cs[i] in ["gear", "rest"]: Gear.dress(c, cs[0]); Gear.draw(c, cs[i] == "gear"); continue
		var w := cs[i].split(":"); c.hold(w[0], w.size() > 1)
	c.set_shadow(Vector3.ZERO, Vector3.UP)
	var ground := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(4, 4); ground.mesh = pm
	var gm := StandardMaterial3D.new(); gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; gm.albedo_color = Color(0.55, 0.66, 0.6); ground.material_override = gm; add_child(ground)
	var cam := Camera3D.new(); add_child(cam); cam.current = true; cam.near = 0.02
	var p := a[3].split_floats(","); cam.position = Vector3(p[0],p[1],p[2]); cam.look_at(Vector3(p[3],p[4],p[5])); cam.fov = p[6]
	if a.size() > 5 and a[5].begins_with("lod="):
		var sz := get_viewport().get_visible_rect().size
		get_viewport().mesh_lod_threshold = float(a[5].trim_prefix("lod=")) * sz.x / 1680.0 * tan(deg_to_rad(49.0)) / (tan(deg_to_rad(cam.fov * 0.5)) * sz.x / sz.y); print("lod px ", get_viewport().mesh_lod_threshold)
	else: get_viewport().mesh_lod_threshold = 0.0
	var lb := Label.new(); lb.add_theme_color_override("font_color", Color.BLACK); add_child(lb)
	var imgs := []
	for q0 in a[4].split(","):
		var q := q0.split("@")
		if not c.has(q[0]): print("missing ", q[0]); continue
		var L := c.length(q[0]); var t := L * (float(q[1]) if q.size() > 1 else 0.5)
		lb.text = "%s %.2f/%.2fs" % [q0, t, L]
		c.play(q[0], 0.0, 1.0, 0.0, true); c.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		var n := 14
		for i in n:
			c.ap.seek(maxf(t - (n - 1 - i) * 0.03, 0.0), true)
			await get_tree().process_frame
		RenderingServer.render_loop_enabled = true
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		imgs.append(get_viewport().get_texture().get_image())
		RenderingServer.render_loop_enabled = false
	var cols := int(a[2]); var w: int = imgs[0].get_width(); var h: int = imgs[0].get_height(); var rows := ceili(float(imgs.size()) / cols)
	var o2 := Image.create(w * cols, h * rows, false, Image.FORMAT_RGB8)
	for i in imgs.size():
		imgs[i].convert(Image.FORMAT_RGB8); o2.blit_rect(imgs[i], Rect2i(0,0,w,h), Vector2i(w * (i % cols), h * (i / cols)))
	o2.save_png(a[1]); get_tree().quit()
