extends Node3D
## 고속버스 VR.  The coach stays at the origin and the world moves around it, which keeps depth and tracking precise.
const ROUTES := ["busan", "gangneung", "gwangju", "daegu"]
var W: Node3D; var env: Env; var bus: Bus; var trip: Trip; var traffic: Traffic; var dress; var ui; var audio; var rig: XROrigin3D; var cam: XRCamera3D; var xr: OpenXRInterface; var riding := false; var paused := false; var shake := 1.0; var quality := 1; var acc := 0.0; var a_long := 0.0; var a_lat := 0.0; var last_v := 0.0; var fade: MeshInstance3D; var fade_mat: ShaderMaterial; var fade_v := 1.0; var fade_to := 1.0; var ready_world := false; var clock := 0.0; var pend := 1; var sitting := false; var cfg := ConfigFile.new(); var dev := {}; var after_fade: Callable; var last_brake := false
func _ready() -> void:
	for q in OS.get_cmdline_user_args():
		var k := q.split("=", true, 1); if k.size() == 2: dev[k[0]] = k[1]
	cfg.load("user://trip.cfg"); env = Env.new(); add_child(env); W = ClassDB.instantiate("KWorld"); mats(); add_child(W); traffic = Traffic.new(); W.add_child(traffic); traffic.setup(car_mat, glow_mat); W.set_car_meshes(traffic.meshes.slice(6, 10))
	dress = Dress.new(); dress.W = W; dress.main = self; dress.stat = static_mat; W.add_child(dress)
	bus = Bus.new(); bus.seat_no = int(cfg.get_value("s", "seat", 12)); add_child(bus); rig = XROrigin3D.new(); add_child(rig); cam = XRCamera3D.new(); cam.near = 0.05; cam.far = 60000.0; rig.add_child(cam); cam.current = true; make_fade()
	get_viewport().msaa_3d = Viewport.MSAA_4X; xr = XRServer.find_interface("OpenXR") as OpenXRInterface
	if xr and xr.is_initialized(): start_xr()
	else: cam.position = Vector3.ZERO; rig.position = bus.eye(); cam.fov = 80.0
	if ResourceLoader.exists("res://scripts/ui.gd"): ui = load("res://scripts/ui.gd").new(); ui.main = self; add_child(ui)
	if ResourceLoader.exists("res://scripts/audio.gd"): audio = load("res://scripts/audio.gd").new(); audio.main = self; add_child(audio)
	if dev.has("uishots"): add_child(load("res://tools/uishots.gd").new()); return
	if dev.has("soak"): add_child(load("res://tools/soak.gd").new()); return
	if dev.has("xrtest"): add_child(load("res://tools/xrtest.gd").new()); return
	if dev.has("shots"): add_child(load("res://tools/shots.gd").new()); return
	menu_scene()
var car_mat: ShaderMaterial; var glow_mat: ShaderMaterial
func mats() -> void:
	var sh := ["terrain", "far", "road", "static", "tree", "wire", "glasswall", "tunnel", "lamp", "car", "glow"]; var ta = load("res://tex/world_alb.png"); var tx = load("res://tex/world_aux.png"); var det = load("res://tex/detail.png")
	for i in sh.size():
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % sh[i])
		match sh[i]:
			"terrain": m.set_shader_parameter("tex_detail", det)
			"road": m.set_shader_parameter("tex_asph", load("res://tex/asphalt.png")); m.set_shader_parameter("tex_conc", load("res://tex/concrete.png")); m.set_shader_parameter("tex_detail", det)
			"static": m.set_shader_parameter("tex_alb", ta); m.set_shader_parameter("tex_aux", tx); static_mat = m
			"tunnel": m.set_shader_parameter("tex_alb", ta)
			"tree": m.set_shader_parameter("atlas", load("res://tex/trees.png")); m.set_shader_parameter("atlas_n", load("res://tex/trees_n.png")); m.render_priority = -10
			"wire": m.render_priority = -5
			"lamp": lamp_mat = m
			"car": car_mat = m
			"glow": glow_mat = m
		W.set_mat(i, m)
var static_mat: ShaderMaterial; var lamp_mat: ShaderMaterial
# ---- XR ------------------------------------------------------------------------------------------------------
func start_xr() -> void:
	var vp := get_viewport(); vp.use_xr = true; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); xr.pose_recentered.connect(func(): sitting = false); xr.session_focussed.connect(func(): paused = false); xr.session_visible.connect(func(): paused = true; save_trip()); xr.session_stopping.connect(func(): save_trip()); set_quality(int(cfg.get_value("s", "quality", 1)))
func set_quality(q: int) -> void: # 0 performance, 1 balanced, 2 sharp
	quality = q; cfg.set_value("s", "quality", q); W.set_detail([0.7, 1.0, 1.25][q])
	if xr and xr.is_initialized():
		xr.render_target_size_multiplier = [0.9, 1.05, 1.25][q] if not dev.has("xrs") else float(dev.xrs); xr.foveation_level = [3, 2, 1][q]; xr.foveation_dynamic = true; var r := xr.get_available_display_refresh_rates(); var want := 72.0
		xr.set_cpu_level(OpenXRInterface.PERF_SETTINGS_LEVEL_SUSTAINED_HIGH); xr.set_gpu_level(OpenXRInterface.PERF_SETTINGS_LEVEL_SUSTAINED_HIGH); gov_step = 0; gov_t = -20.0; gov_n = 0
		if r.has(want) or r.is_empty(): xr.display_refresh_rate = want; Engine.physics_ticks_per_second = 72
# keeps the frame rate: when 72 fps cannot be held for a while the render resolution and far detail are lowered one step
var gov_t := -20.0; var gov_n := 0; var gov_step := 0; var gov_bad := 0
func govern(dt: float) -> void:
	if xr == null or not xr.is_initialized() or not ready_world or paused or dev.has("xrtest"): return
	gov_t += dt
	if gov_t < 0.0: return
	gov_n += 1
	if gov_t < 5.0: return
	var fps := gov_n / gov_t; gov_t = 0.0; gov_n = 0; gov_bad = gov_bad + 1 if fps < 67.0 else 0
	if gov_bad >= 3 and gov_step < 4: gov_step += 1; gov_bad = 0; gov_t = -8.0; xr.render_target_size_multiplier = maxf(0.7, [0.9, 1.05, 1.25][quality] - 0.09 * gov_step); xr.foveation_level = 3; W.set_detail(maxf(0.6, [0.7, 1.0, 1.25][quality] - 0.1 * gov_step))
func seat_player() -> void: # align the seated head with the eye point of the chosen seat
	var h := cam.transform
	if xr and xr.is_initialized() and h.origin == Vector3.ZERO: return
	var f := -h.basis.z; var yaw := atan2(-f.x, -f.z); var b := Basis(Vector3.UP, -yaw); rig.transform = Transform3D(b, bus.eye() - b * h.origin); sitting = true
func set_seat(n: int) -> void:
	bus.seat_no = n; bus.build_seats(); sitting = false; cfg.set_value("s", "seat", n); cfg.save("user://trip.cfg")
	if ui: ui.place()
func make_fade() -> void:
	fade = MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = 0.3; s.height = 0.6; s.flip_faces = true; fade.mesh = s; fade_mat = ShaderMaterial.new(); fade_mat.shader = load("res://shaders/fade.gdshader"); fade_mat.render_priority = 120; fade.material_override = fade_mat; cam.add_child(fade)
func fade_then(f: Callable) -> void: after_fade = f; fade_to = 1.0
# ---- trip ----------------------------------------------------------------------------------------------------
func menu_scene() -> void: # the menu is shown inside the coach, waiting at the platform of the first route
	begin(ROUTES[int(cfg.get_value("s", "last", 0))], now_h(), now_doy(), int(cfg.get_value("s", "weather", 0)), -Trip.BOARDING, false)
static func now_h() -> float:
	var d := Time.get_datetime_dict_from_system(); return d.hour + d.minute / 60.0
static func now_doy() -> int:
	var d := Time.get_datetime_dict_from_system(); return [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334][d.month - 1] + d.day
func begin(route: String, h: float, doy: int, weather: int, at := -Trip.BOARDING, ride := true) -> void:
	if trip == null or trip.id != route:
		trip = Trip.new(); trip.setup(W, route)
		if dress: dress.load_route(trip)
	W.traffic_reset(); trip.start_h = h; trip.t = at; trip.update(0.0); env.doy = doy; env.weather = weather; riding = ride; paused = false; ready_world = false; fade_v = 1.0; last_v = trip.v
	if ride: cfg.set_value("s", "last", ROUTES.find(route)); cfg.set_value("s", "weather", weather)
	if audio: audio.on_begin()
func jump(dt: float) -> void:
	trip.t = clampf(trip.t + dt, -Trip.BOARDING, trip.total); W.traffic_reset(); trip.update(0.0); ready_world = false; fade_v = 1.0; last_v = trip.v
	if audio: audio.on_begin()
func save_trip() -> void:
	if riding and trip and trip.t > 60.0 and trip.t < trip.total: cfg.set_value("r", "route", trip.id); cfg.set_value("r", "t", trip.t); cfg.set_value("r", "h", trip.start_h); cfg.set_value("r", "doy", env.doy); cfg.set_value("r", "w", env.weather)
	elif trip and trip.t >= trip.total and cfg.has_section("r"): cfg.erase_section("r")
	cfg.save("user://trip.cfg")
func _notification(w: int) -> void:
	if (w == NOTIFICATION_APPLICATION_PAUSED or w == NOTIFICATION_WM_CLOSE_REQUEST or w == NOTIFICATION_APPLICATION_FOCUS_OUT) and trip and dev.is_empty(): save_trip()
func _process(dt: float) -> void:
	if dev.has("shots") or trip == null: return
	step(dt, dt); acc += dt; govern(dt)
	if acc > 20.0: acc = 0.0; save_trip()
	if not sitting or (xr == null or not xr.is_initialized()): seat_player()
	if ready_world: fade_v = move_toward(fade_v, fade_to if after_fade.is_valid() else 0.0, dt / 0.6)
	if after_fade.is_valid() and fade_v >= 1.0:
		var f := after_fade; after_fade = Callable(); f.call()
	fade.visible = fade_v > 0.001; fade_mat.set_shader_parameter("a", smoothstep(0.0, 1.0, fade_v))
# one frame of simulation.  dt = trip time, rt = real time
func step(dt: float, rt: float, snap := false) -> PackedFloat64Array:
	clock += rt
	if riding and not paused and ready_world: trip.update(dt)
	var p: PackedFloat64Array = W.pose(trip.s, trip.lat); var at: PackedFloat32Array = W.attr(trip.s); var a := clampf((trip.v - last_v) / maxf(dt, 1e-3), -3.0, 3.0) if dt > 0.0 else 0.0; last_v = trip.v; a_long = lerpf(a_long, a, 1.0 - exp(-rt * 2.5)); a_lat = lerpf(a_lat, trip.v * trip.v * at[8], 1.0 - exp(-rt * 2.0))
	pend = W.tick(p[0], p[1], trip.s, 200 if snap or not ready_world else 6)
	if pend == 0 and not ready_world: ready_world = true
	W.set_calm(ready_world and trip.v > 2.0)
	# body motion: heave and pitch from road texture, squat and dive, roll in curves
	var k := clampf(trip.v / 28.0, 0.0, 1.0) * shake * (0.0 if snap else 1.0); var c := clock; var rough := 1.0 if at[7] < 1.0 else 1.7; var hv := (sin(c * 6.9) * 0.004 + sin(c * 9.7 + 1.0) * 0.003 + sin(c * 41.0) * 0.0008 + sin(c * 57.3) * 0.0006) * k * rough; var idle := (sin(c * 66.0) * 0.00025) * shake if not snap else 0.0
	var pi_ := (sin(c * 5.3 + 0.7) * 0.0011 + sin(c * 8.9) * 0.0006) * k * rough - a_long * 0.0042 * shake; var ro := (sin(c * 4.1) * 0.0016 + sin(c * 7.3 + 2.0) * 0.0009) * k * rough + clampf(a_lat * 0.010, -0.03, 0.03) * shake
	W.place(p[0], p[1], p[2] + hv + idle, p[3] + atan(trip.dlat), p[4] - pi_, p[5] + ro); W.a2c(true); env.update(trip.hour(), W.global_transform.basis); bus.light(env, W, p, at, trip.s, trip.v, rt, trip.state, snap); traffic.step(W, trip, dt if riding and not paused else 0.0, env.night)
	bus.wipe(env, trip.v, rt); if dress: dress.step(p)
	return p
