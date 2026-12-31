extends "res://dev/bot.gd"
func run() -> void:
	var h := G.hero; G.main.calm = 9999.0
	h.teleport(at(-30, 26), 0.0); await wait(0.5); mv = Vector2(0, 1); await wait(0.4); await tap("dash", 0.05); await wait(0.06); check("dash", h.state == Hero.DASH and h.velocity.length() > 7.0, st()); mv = Vector2.ZERO; await wait(0.8)
	var top := Vector3(0, -99, 0)
	for x in range(-170, -70, 2): for z in range(-220, -130, 2):
		var y := G.world.height(x, z)
		if y > top.y: top = Vector3(x, y, z)
	print("highest ", top); h.teleport(top, 0.0); await wait(0.4); var a := h.global_position; print("summit ", st()); var dir := Vector3(0.6, 0, 1).normalized(); face_dir(dir); G.rig.snap_to(h.global_position, G.rig.yaw); mv = Vector2(0, 1); var opened := false; var t := 0.0; var n := 0.0; var n2 := 0
	while t < 45.0:
		if h.state == Hero.AIR and h.velocity.y < -2.0: await tap("jump")
		if h.state == Hero.GLIDE:
			opened = true; n2 += 1
			if n2 == 90: await shot("g0")
			if n2 == 300: await shot("g1"); await shot("g2", Vector3(2.4, 0.2, -3.6), 50.0)
		if opened and h.state == Hero.GROUND: break
		await frame(); t += get_process_delta_time(); n += get_process_delta_time()
	print(st()); mv = Vector2.ZERO
	var gd := Vector2(a.x - h.global_position.x, a.z - h.global_position.z).length(); check("glides far", opened and gd > 60.0, "%.0f m, %s" % [gd, st()])
