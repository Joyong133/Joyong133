extends Node3D
# dev only: res://dev/paw_view.tscn -- out.png cols "Rig|what=value,...|px,py,pz,tx,ty,tz,fov" ...   what: act wind hit sp (speed) t (seconds run before) pose gaze (1 = the camera) anger shut aside heat scale
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var env := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.66, 0.76, 0.84); env.environment = e; add_child(env)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(30, 30); fl.mesh = pm; var sm := StandardMaterial3D.new(); sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; sm.albedo_color = Color(0.80, 0.86, 0.95); fl.material_override = sm; add_child(fl)
	var cam := Camera3D.new(); add_child(cam); cam.current = true; cam.near = 0.02; var imgs := []; var rigs := {}
	for k in range(2, a.size()):
		var q := a[k].split("|"); var o := {act = "", wind = "0", hit = "-1", sp = "0", t = "2", pose = "", gaze = "0", anger = "0", shut = "0", aside = "0", heat = "1", scale = "1"}
		if q[1] != "": for x in q[1].split(","): o[x.split("=")[0]] = x.split("=")[1]
		if not rigs.has(q[0]): var r0: BeastRig = load("res://src/combat/%s.gd" % q[0]).new(); add_child(r0); r0.build(); rigs[q[0]] = r0
		for n: String in rigs: rigs[n].visible = n == q[0]
		var r: BeastRig = rigs[q[0]]; var p := q[2].split_floats(","); r.scale = Vector3.ONE * float(o.scale); cam.position = Vector3(p[0], p[1], p[2]); cam.look_at(Vector3(p[3], p[4], p[5])); cam.fov = p[6]
		r.act = ""; r.wind = 0.0; r.hit = -1.0; r.heat = float(o.heat); r.tm = 1.0; r.limp = float(o.get("limp", "0"))
		if r is PawRig: r.feel = false; r.pose = o.pose; r.gaze = cam.position if o.gaze == "1" else Vector3.INF; r.anger = float(o.anger); r.shut = float(o.shut); r.aside = float(o.aside); r.ph = 0.0
		for x in ["whirl", "ice", "mood"]: if o.has(x): r.set(x, float(o[x]))
		for i in int(float(o.t) * 60.0): r.tick(float(o.sp), 1.0 / 60.0)
		if o.act != "":
			r.act = o.act
			for i in 40: r.wind = float(i) / 39.0 * (1.0 if float(o.hit) >= 0.0 else float(o.wind)); r.tick(float(o.sp), 1.0 / 60.0)
			var h := 0.0
			while h < float(o.hit): r.hit = h; r.tick(float(o.sp), 1.0 / 60.0); h += 1.0 / 60.0
		r.shadow(Vector3(0, 0.01, 0), Vector3.UP, 0.5)
		for i in 2: await get_tree().process_frame
		await RenderingServer.frame_post_draw; imgs.append(get_viewport().get_texture().get_image())
	var c := int(a[1]); var w: int = imgs[0].get_width(); var hh: int = imgs[0].get_height(); var out := Image.create(w * c, hh * ceili(float(imgs.size()) / c), false, Image.FORMAT_RGB8)
	for k in imgs.size(): imgs[k].convert(Image.FORMAT_RGB8); out.blit_rect(imgs[k], Rect2i(0, 0, w, hh), Vector2i(w * (k % c), hh * (k / c)))
	out.save_png(a[0]); get_tree().quit()
