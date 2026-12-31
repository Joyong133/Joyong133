extends "res://dev/bot.gd"
func run() -> void:
	var h := G.hero; G.main.calm = 9999.0
	var c := Vector3(5, 0, -228); var p := c; var w := G.world
	while w.height(p.x, p.z) < w.water(p.x, p.z) + 0.35 or w.water(p.x, p.z) < -90: p += Vector3(1, 0, 0.35).normalized() * 0.5; if p.distance_to(c) > 120: break
	print("shore ", p, " ", w.height(p.x, p.z)); h.teleport(at(p.x, p.z), 0.0); G.rig.snap_to(h.global_position, 0.0); await wait(0.3)
	face_dir(c - p); await go(c, 60.0, 1.0)
	var t := 0.0
	while h.state != Hero.SWIM and t < 15.0: mv = toward(c - h.global_position); look_to(c - h.global_position, 0.03); await frame(); t += get_process_delta_time()
	for i in 90: look_to(c - h.global_position, 0.03); mv = toward(c - h.global_position); await frame()
	check("swims", h.state == Hero.SWIM, st() + " level %.2f" % w.water(h.global_position.x, h.global_position.z)); await shot("s1"); await shot("s2", Vector3(1.8, 1.9, -2.4), 45.0)
	mv = Vector2.ZERO; await wait(1.5); await shot("s3", Vector3(1.4, 1.9, -2.4), 45.0); check("treads water", h.model.cur == "swim_idle", st())
	await go(at(p.x + 3, p.z + 1), 1.0, 25.0); await wait(0.6); check("back on the shore", h.state == Hero.GROUND, st()); await shot("s4")
