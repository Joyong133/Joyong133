extends "res://dev/bot.gd"
# swims at every bank of the lake and the stream and counts where the hero cannot get out
func run() -> void:
	var h := G.hero; G.main.calm = 9999.0; var w := G.world; var n := 0; var stuck := []
	var pts := []
	for q in 16: var a := q * TAU / 16.0; pts.append([Vector3(25, 0, -196), Vector3(cos(a), 0, sin(a))])           # the island in the lake, from outside in
	for q in 20: var a := q * TAU / 20.0; pts.append([Vector3(-20 + 25 * (q % 3), 0, -222), Vector3(cos(a), 0, sin(a))])   # the outer shore, from inside out
	for k in pts.size():
		var c: Vector3 = pts[k][0]; var d: Vector3 = pts[k][1]; var p := c; var inward := k < 16
		if inward:                       # walk outwards until the water is deep
			while p.distance_to(c) < 60.0 and w.water(p.x, p.z) - w.height(p.x, p.z) < 2.0: p += d * 0.5
			p += d * 2.0
		if w.water(p.x, p.z) < -90.0 or w.water(p.x, p.z) - w.height(p.x, p.z) < 1.6: continue
		var dir := -d if inward else d; h.teleport(Vector3(p.x, w.water(p.x, p.z) - 1.2, p.z), atan2(-dir.x, -dir.z)); G.rig.snap_to(h.global_position, h.face); h.stam = 100.0; await wait(0.3); n += 1; var t := 0.0; var last := h.global_position; var still := 0.0
		while t < 45.0 and not (h.state == Hero.GROUND and t > 0.5):
			mv = Vector2(0, 1); face_dir(dir); h.stam = maxf(h.stam, 50.0); await frame(); var dt := get_process_delta_time(); t += dt
			still = still + dt if h.global_position.distance_to(last) < 0.4 * dt * 60.0 * 0.02 else 0.0; last = h.global_position
			if still > 2.0: break
		if h.state != Hero.GROUND:
			var o := h.global_position; var row := ""
			for f: float in [0.4, 0.7, 1.0, 1.3, 1.6, 2.0, 2.5, 3.0, 4.0]:
				var a := o + dir * f + Vector3(0, 6, 0); var q := h.ray(a, a - Vector3(0, 9, 0)); row += "  %.1f:%s" % [f, "-" if q.is_empty() else "%.2f/%.2f" % [q.position.y - w.water(o.x, o.z), q.normal.y]]
			var e := h.ray(o + Vector3(0, 1.0, 0), o + Vector3(0, 1.0, 0) + dir * 1.2); print("  bank", row, "   front ", "-" if e.is_empty() else "%.2f away normal %.2f" % [e.position.distance_to(o + Vector3(0, 1, 0)), e.normal.y])
			stuck.append("%s dir %s" % [st(), str(dir.round())])
	mv = Vector2.ZERO; check("gets out of the water", stuck.is_empty(), "%d places, stuck %d" % [n, stuck.size()])
	for s in stuck: print("   ", s)
