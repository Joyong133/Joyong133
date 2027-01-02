extends "res://dev/bot.gd"
# walks against the slopes of a land, from too steep to walk to upright: does the hero get up everywhere?   play=free land=l1|l2|l3 [n=40]
func run() -> void:
	var h := G.hero; var n := 40; var r := RandomNumberGenerator.new(); r.seed = 7; G.main.calm = 9999.0; var done := {}; var bad := []; var w := G.world
	for a in OS.get_cmdline_user_args(): if a.begins_with("n="): n = int(a.trim_prefix("n="))
	var t0 := 0
	while t0 < n:
		# a place below a slope of at least four metres
		var x := r.randf_range(-250, 250); var z := r.randf_range(-250, 250); var y := w.height(x, z)
		if y < -100.0 or w.water(x, z) > y - 0.1: continue
		var g := Vector2(w.height(x + 0.6, z) - w.height(x - 0.6, z), w.height(x, z + 0.6) - w.height(x, z - 0.6)) / 1.2; var s := rad_to_deg(atan(g.length()))
		if s < 53.0 or s > 80.0: continue
		var u := Vector3(g.x, 0, g.y).normalized(); var foot := Vector3(x, 0, z); var ok := false
		for i in 30:
			foot -= u * 0.5; var q := w.normal(foot.x, foot.z)
			if w.height(foot.x, foot.z) > -100.0 and q.y > 0.80: ok = true; break
		var top := Vector3(x, 0, z); var up := false
		for i in 40:
			top += u * 0.5; if w.height(top.x, top.z) < -100.0: break
			if w.normal(top.x, top.z).y > 0.80: up = true; break
		if not ok or not up: continue
		foot.y = w.height(foot.x, foot.z); var rise := w.height(top.x, top.z) - foot.y
		if rise < 3.0 or rise > 16.0 or w.water(foot.x, foot.z) > foot.y + 0.4: continue
		t0 += 1; h.revive_all(); h.stam = h.stam_max; h.teleport(foot - u * 0.6 + Vector3(0, 0.1, 0), atan2(-u.x, -u.z)); G.rig.snap_to(h.global_position, h.face); await wait(0.25); var t := 0.0; var best := 0.0; var was := {}
		if out != "" and t0 <= 6: pass
		while t < 16.0:
			var dt := get_process_delta_time(); t += dt; look_to(u, dt); mv = toward(u); h.stam = maxf(h.stam, 30.0); was[h.state] = was.get(h.state, 0.0) + dt; best = maxf(best, h.global_position.y - foot.y)
			if out != "" and t0 <= 8 and h.state == Hero.CLIMB and was.get(Hero.CLIMB, 0.0) > 0.7 and was[Hero.CLIMB] - dt <= 0.7: await shot("s%02d_%d" % [t0, roundi(s)], Vector3(-u.z, 0.45, u.x) * 3.2 - u * 1.6)
			if best > rise - 0.5: break
			await frame()
		mv = Vector2.ZERO; var band := "53-57" if s < 57.0 else "57-63" if s < 63.0 else "63-70" if s < 70.0 else "70-80"; var c: Array = done.get(band, [0, 0]); c[1] += 1
		if best > rise - 0.5: c[0] += 1
		else: bad.append("%.0f° (%.1f, %.1f) %.1f of %.1f m %s" % [s, foot.x, foot.z, best, rise, was])
		done[band] = c
	for b in done: print("slope ", b, ": ", done[b][0], " of ", done[b][1])
	for b in bad: print("   not up: ", b)
	var k := 0; for b in done: k += done[b][0]
	check("gets up", k >= n * 0.9, "%d of %d" % [k, n])
