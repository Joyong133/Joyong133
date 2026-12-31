extends "res://dev/bot.gd"
func run() -> void:
	var h := G.hero; G.main.calm = 9999.0
	print("start ", st()); await shot("m0"); await shot("m0b", Vector3(1.6, 1.4, -2.6), 45.0)
	var t0 := clock; var r := await go(at(-30, 26), 1.0, 30.0); check("walk to the village road", r, st())
	r = await go(at(-8, 4), 1.0, 30.0, 1.0, true, false); await shot("m1"); check("sprint to the plaza", r, st() + " %.1fs" % (clock - t0))
	mv = Vector2.ZERO; await wait(0.8)
	await tap("jump"); await wait(0.2); check("jump leaves the ground", h.state == Hero.AIR and h.velocity.y > 1.0, st()); await shot("m2", Vector3(2.2, 1.0, -1.8), 45.0); await wait(1.2); check("lands", h.state == Hero.GROUND, st())
	mv = toward(Vector3(1, 0, 0)); await tap("dash"); await wait(0.1); check("dash", h.state == Hero.DASH and h.velocity.length() > 7.0, st()); await shot("m3", Vector3(2.2, 1.0, -1.0), 45.0); mv = Vector2.ZERO; await wait(0.8)
	# climbing: walk against the peak
	h.teleport(at(-96, -140), 0.0); G.rig.snap_to(h.global_position, 0.0); await wait(0.3)
	var goal := at(-122, -172); var t := 0.0; var climbed := 0.0; var y0 := h.global_position.y; var shot1 := false
	while t < 40.0 and h.global_position.y < y0 + 26.0:
		var d := goal - h.global_position; d.y = 0; mv = toward(d); look_to(d, get_process_delta_time())
		if h.state == Hero.CLIMB:
			climbed += get_process_delta_time(); mv = Vector2(0, 1)
			if climbed > 1.0 and not shot1: shot1 = true; await shot("m4", Vector3(2.6, 0.8, 1.6), 50.0)
			if climbed > 2.0 and h.stam < 30.0: h.stam = 100.0
		await frame(); t += get_process_delta_time()
	check("climbs the peak", climbed > 1.0 and h.global_position.y > y0 + 15.0, "climb time %.1f  up %.1f  %s" % [climbed, h.global_position.y - y0, st()]); mv = Vector2.ZERO
	# gliding from the mountain
	h.teleport(Vector3(-126.5, 109.0, -170), 0.0); await wait(0.4); var a := h.global_position; var dir := Vector3(0.6, 0, 1).normalized(); face_dir(dir); G.rig.snap_to(h.global_position, G.rig.yaw); mv = Vector2(0, 1); var opened := false; t = 0.0
	while t < 26.0:
		if h.state == Hero.AIR and h.velocity.y < -2.0: await tap("jump")
		if h.state == Hero.GLIDE and not opened: opened = true; await wait(1.5); await shot("m5"); await shot("m5b", Vector3(2.4, 0.2, -3.6), 50.0)
		if opened and h.state == Hero.GROUND: break
		await frame(); t += get_process_delta_time()
	mv = Vector2.ZERO
	var gd := Vector2(a.x - h.global_position.x, a.z - h.global_position.z).length(); check("glides far", opened and gd > 60.0, "%.0f m, %s" % [gd, st()])
	# swimming in the lake
	h.teleport(at(48, -215), 0.0); await wait(0.3); await go(Vector3(20, 0, -225), 1.0, 14.0, 1.0, false, false); check("swims", h.state == Hero.SWIM, st()); await shot("m6"); await shot("m6b", Vector3(1.8, 1.6, -2.4), 45.0)
	await go(at(48, -215), 1.0, 18.0); await wait(0.6); check("back on the shore", h.state == Hero.GROUND, st())
	# all five companions
	h.set_team(Roster.ORDER); for n: String in Roster.ORDER: h._swap = 0.0; await wait(0.2); if h.cur != n: h.swap(n)
	check("team of five", h.team.size() == 5, h.cur)
