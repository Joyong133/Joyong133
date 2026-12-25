extends SceneTree
## godot --headless --path app -s tools/triptest.gd   -> runs every timetable from door close to arrival and checks the clock
func _init() -> void:
	for r in ["busan", "gangneung", "gwangju", "daegu"]:
		var W = ClassDB.instantiate("KWorld"); var T = load("res://scripts/trip.gd").new(); T.setup(W, r); T.t = 0.0; T.update(0.0)
		var dt := 0.25; var rest := 0.0; var sig := 0.0; var ps: float = T.s; var pv: float = T.v; var amax := 0.0; var amin := 0.0; var vmax := 0.0; var back := 0; var gap := 0.0; var n := 0
		while T.state != 4 and n < 200000:
			T.update(dt); n += 1
			if T.state == 2: rest += dt
			if T.state == 3: sig += dt
			if T.s < ps - 0.01: back += 1
			gap = maxf(gap, absf(T.s - ps - (T.v + pv) * 0.5 * dt)); amax = maxf(amax, (T.v - pv) / dt); amin = minf(amin, (T.v - pv) / dt); vmax = maxf(vmax, T.v); ps = T.s; pv = T.v
		print("%s: %.2f min (timetable %d), %.1f km, rest %.1f min, signals %.0f s, vmax %.0f km/h, accel %.2f/%.2f m/s2, backward %d, position error/step %.2f m" % [r, n * dt / 60.0, T.meta.mins, T.s / 1000.0, rest / 60.0, sig, vmax * 3.6, amax, amin, back, gap]); W.free()
	quit()
