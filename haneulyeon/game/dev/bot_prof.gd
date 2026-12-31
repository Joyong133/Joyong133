extends "res://dev/bot.gd"
# runs the main loop by hand with a stopwatch on every part: -- bot=bot_prof
var sum := {}
var _a := 0
func lap(k: String) -> void: var b := Time.get_ticks_usec(); sum[k] = sum.get(k, 0) + b - _a; _a = Time.get_ticks_usec()
func place(n: String, p: Vector3, foes := 0, walk := false) -> void:
	var h := G.hero; var m := G.main; h.teleport(at(p.x, p.z), 0.0); G.rig.snap_to(h.global_position, 0.0); await wait(1.5)
	for i in foes: var a := i * TAU / foes; Foe.spawn(["goblin", "goblin", "boar", "shade", "mask"][i % 5], i % 5, 3, at(p.x + cos(a) * 5.0, p.z + sin(a) * 5.0), a)
	if foes > 0: m.calm = 0.0; await wait(1.0)
	m.set_process(false); sum.clear(); var k := 300; var worst := 0
	for i in k:
		await frame(); var dt := 1.0 / 72.0
		if walk: mv = Vector2(0, 1); G.rig.yaw += 0.01
		if foes > 0: btn["atk"] = i % 12 < 4; mv = Vector2(0, 0.3)
		var f0 := Time.get_ticks_usec(); _a = f0
		drive(dt); G.ctl.flush(); lap("bot"); m.menu.tick(dt); m.wheel.tick(dt); lap("menu, wheel"); h.tick(dt); lap("hero"); Shot.tick_all(dt); Zone.tick_all(dt); Rock.tick_all(dt); lap("shots")
		for f: Foe in G.foes.duplicate(): if is_instance_valid(f): f.tick(dt)
		lap("foes"); m.places.tick(dt); lap("places"); G.rig.follow(h, dt); lap("rig"); m.world.tick(dt, G.rig.head(), G.rig.fwd(), h.global_position); lap("world"); G.hud.tick(dt); lap("hud"); m._music(dt); lap("music"); worst = maxi(worst, Time.get_ticks_usec() - f0)
	mv = Vector2.ZERO; btn["atk"] = false; m.set_process(true); var tot := 0.0; var r := ""
	for q in sum: tot += float(sum[q]) / k; r += "  %s %d" % [q, sum[q] / k]
	print("== %-22s total %4d us, worst %5d  %s" % [n, tot, worst, r])
	for f in G.foes.duplicate(): f.queue_free()
	G.foes.clear(); m.calm = 9999.0
func run() -> void:
	G.main.calm = 9999.0
	await place("plaza centre", Vector3(2, 0, 8)); await place("plaza walking", Vector3(10, 0, 14), 0, true); await place("ginkgo", Vector3(-56, 0, 46)); await place("ginkgo walking", Vector3(-56, 0, 46), 0, true); await place("fight with five", Vector3(-20, 0, 80), 5)
	check("measured", true)
