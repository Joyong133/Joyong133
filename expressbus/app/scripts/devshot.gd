extends Node3D
## Dev harness: godot ... res://dev.tscn -- route=busan s=52000 h=10 yaw=60 pitch=-3 y=2.6 out=/tmp/x.png
var a := {"route": "busan", "s": "20000", "h": "10.5", "doy": "290", "yaw": "0", "pitch": "0", "x": "-0.8", "y": "2.55", "z": "0", "lat": "0", "w": "0", "out": "/tmp/o.png", "fov": "80", "up": "0", "shots": ""}; var L: PackedStringArray; var li := 0; var cam: Camera3D; var base: Dictionary
var W: Node3D; var env: Env; var n := 0; var t0 := 0
const BIT := {"busan": 0, "gangneung": 1, "gwangju": 2, "daegu": 3}
static func mats(w: Node3D) -> void:
	var sh := ["terrain", "far", "road", "static", "tree", "wire", "glasswall", "tunnel", "lamp", "car", "glow"]; var ta = load("res://tex/world_alb.png"); var tx = load("res://tex/world_aux.png"); var det = load("res://tex/detail.png")
	for i in sh.size():
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % sh[i])
		match sh[i]:
			"terrain": m.set_shader_parameter("tex_detail", det)
			"road": m.set_shader_parameter("tex_asph", load("res://tex/asphalt.png")); m.set_shader_parameter("tex_conc", load("res://tex/concrete.png")); m.set_shader_parameter("tex_detail", det)
			"static": m.set_shader_parameter("tex_alb", ta); m.set_shader_parameter("tex_aux", tx)
			"tunnel": m.set_shader_parameter("tex_alb", ta)
			"tree": m.set_shader_parameter("atlas", load("res://tex/trees.png")); m.set_shader_parameter("atlas_n", load("res://tex/trees_n.png")); m.render_priority = -10
			"wire": m.render_priority = -5
		w.set_mat(i, m)
func _ready() -> void:
	for q in OS.get_cmdline_user_args(): var k := q.split("="); if k.size() == 2: a[k[0]] = k[1]
	base = a.duplicate(); L = String(a.shots).split(";", false); next_()
	env = Env.new(); env.doy = int(a.doy); env.weather = int(a.w); add_child(env); W = ClassDB.instantiate("KWorld"); mats(W); add_child(W)
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/%s.json" % a.route)); var tl := PackedInt32Array(); for v in j.tolls: tl.append(int(v))
	print("load ", W.load_route(a.route, BIT[a.route], tl), " len ", W.route_length(), " T ", W.drive_time(1e9))
	var c := Camera3D.new(); cam = c; c.near = 0.05; c.far = 60000; add_child(c); c.current = true; t0 = Time.get_ticks_msec(); get_viewport().msaa_3d = Viewport.MSAA_4X
func next_() -> bool:
	if li >= L.size(): li += 1; return li == 1
	a = base.duplicate()
	for q in L[li].split(","): var k := q.split(":"); a[k[0]] = k[1]
	a.out = String(base.out).replace(".png", "_%d.png" % li); li += 1; return true
func _process(_d: float) -> void:
	cam.fov = float(a.fov); cam.position = Vector3(float(a.x), float(a.y) + float(a.up), float(a.z)); cam.rotation_degrees = Vector3(float(a.pitch), -float(a.yaw), 0); env.weather = int(a.w); env.doy = int(a.doy)
	var s := float(a.s); var p = W.pose(s, float(a.lat)); var pend: int = W.tick(p[0], p[1], s, 40); W.place(p[0], p[1], p[2], p[3], p[4], p[5]); n += 1; W.a2c(true); if pend > 0 or n < 5: env.update(float(a.h), W.global_transform.basis); return
	env.update(float(a.h), W.global_transform.basis); set_process(false); await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(a.out); print(a.out.get_file(), " s ", a.s, " hd %.0f" % rad_to_deg(p[3]), " az %.0f el %.1f" % [env.sun_az, env.sun_el], " prims ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " ", W.stats(), " ms ", Time.get_ticks_msec() - t0, " attr ", W.attr(s)); n = 0; t0 = Time.get_ticks_msec()
	if next_(): set_process(true)
	else: get_tree().quit()
