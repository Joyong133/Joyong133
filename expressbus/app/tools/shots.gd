extends Node
## dev: godot --path app res://main.tscn -- out=/x.png shots="route:busan,s:20000,h:10,w:0,yaw:0;..."
var a := {}; var base := {"route": "busan", "s": "20000", "t": "", "h": "10.5", "doy": "290", "yaw": "0", "pitch": "0", "w": "0", "fov": "86", "seat": "12", "lamp": "", "x": "", "y": "", "z": "", "run": "0.4", "ui": "0"}; var L: PackedStringArray; var li := -1; var M; var n := 0; var t0 := 0
func _ready() -> void:
	M = get_parent(); L = String(M.dev.shots).split(";", false)
	for k in M.dev: base[k] = M.dev[k]
func next_() -> void:
	li += 1; n = 0
	if li >= L.size(): get_tree().quit(); return
	a = base.duplicate(); t0 = Time.get_ticks_msec()
	for q in L[li].split(","):
		var k := q.split(":"); a[k[0]] = k[1]
	M.begin(a.route, float(a.h), int(a.doy), int(a.w), -75.0, true)
	if int(a.seat) != M.bus.seat_no: M.bus.seat_no = int(a.seat); M.bus.build_seats()
	M.trip.t = float(a.t) if a.t != "" else M.trip.t_of(float(a.s)); M.trip.start_h = float(a.h) - M.trip.t / 3600.0; M.trip.update(0.0); M.bus.lamp_user = float(a.lamp) if a.lamp != "" else -1.0; M.fade.visible = false
	if M.ui: M.ui.visible = a.ui == "1"
func _process(_d: float) -> void:
	if li < 0 or n > 10000: next_(); return
	var e: Vector3 = M.bus.eye()
	if a.x != "": e.x = float(a.x)
	if a.y != "": e.y = float(a.y)
	if a.z != "": e.z = float(a.z)
	M.rig.transform = Transform3D(Basis.from_euler(Vector3(deg_to_rad(float(a.pitch)), -deg_to_rad(float(a.yaw)), 0)), e); M.cam.transform = Transform3D(); M.cam.fov = float(a.fov); n += 1; M.paused = true; M.step(0.0, 0.016, true)
	if M.pend > 0 or n < 6: RenderingServer.render_loop_enabled = false; return
	RenderingServer.render_loop_enabled = true
	set_process(false)
	for i in 8: M.traffic.step(M.W, M.trip, 0.0, M.env.night); M.W.traffic(0.05, M.trip.s, M.trip.v, M.trip.lat, M.trip.lat_ahead, -1.0, 1.0)
	M.step(0.0, 0.016, true)
	if M.ui: M.ui.refresh(true)
	for i in 3: await RenderingServer.frame_post_draw
	var RI := RenderingServer; var f := String(M.dev.out).replace(".png", "_%d.png" % li); get_viewport().get_texture().get_image().save_png(f); print(f.get_file(), " s %.0f v %.1f" % [M.trip.s, M.trip.v], " prims ", RI.get_rendering_info(RI.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " draws ", RI.get_rendering_info(RI.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " el %.1f" % M.env.sun_el, " cars ", M.traffic.mm.map(func(q): return q.visible_instance_count), " ms ", Time.get_ticks_msec() - t0); n = 99999; set_process(true)
