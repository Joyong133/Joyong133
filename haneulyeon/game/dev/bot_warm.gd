extends "res://dev/bot.gd"
# after a warm start: is anything left over, and how long do first uses take?  -- bot=bot_warm warm=1
func run() -> void:
	var h := G.hero; G.main.calm = 9999.0; check("no monsters left from the rehearsal", G.foes.all(func(f): return f.global_position.distance_to(h.global_position) > 25.0), G.foes.size()); check("nothing glows", Fx._live.is_empty() and Shot.live.is_empty() and Rock.live.is_empty()); check("no shield", h.shield <= 0.0)
	h.set_team(Roster.ORDER); await wait(0.5); h.teleport(at(-20, 80), 0.0); G.rig.snap_to(h.global_position, 0.0); await wait(1.0)
	for i in 5: var a := i * TAU / 5.0; Foe.spawn(["goblin", "goblin", "boar", "shade", "mask"][i], i, 3, at(-20 + cos(a) * 5.0, 80 + sin(a) * 5.0), a)
	var m := G.main; m.calm = 0.0; var worst := []; var t := 0.0; var n := 0; m.set_process(false); Fx.set_process(false); var tot := 0.0
	while t < 40.0:
		btn["atk"] = n % 14 < 4; mv = Vector2(0, 0.4); btn["skill"] = n % 200 < 4; btn["burst"] = n % 260 < 4; h.energy[h.cur] = 100.0; h.hp[h.cur] = h.max_hp()
		if n % 150 == 0: h._swap = 0.0; h.swap(Roster.ORDER[(n / 150) % 5])
		var st_ := h.model.cur; await frame(); var dt := get_process_delta_time(); t += dt; n += 1; lap_.clear(); _a = Time.get_ticks_usec(); var a0 := _a
		drive(dt); G.ctl.flush(); m.menu.tick(dt); m.wheel.tick(dt); lap("bot"); h.tick(dt); lap("hero"); Shot.tick_all(dt); lap("shots"); Zone.tick_all(dt); lap("zones"); Rock.tick_all(dt); lap("rocks")
		for f: Foe in G.foes.duplicate(): if is_instance_valid(f): f.tick(dt)
		lap("foes"); m.places.tick(dt); lap("places"); G.rig.follow(h, dt); lap("rig"); m.world.tick(dt, G.rig.head(), G.rig.fwd(), h.global_position); lap("world"); G.hud.tick(dt); lap("hud"); m._music(dt); lap("music"); Fx._process(dt); lap("fx")
		var ms := (Time.get_ticks_usec() - a0) / 1000.0; tot += ms
		var big := []
		for q in lap_: if lap_[q] > 700: big.append("%s %.1f" % [q, lap_[q] / 1000.0])
		if ms > 3.5: worst.append([snappedf(ms, 0.1), snappedf(t, 0.1), h.cur, st_, h.model.cur, G.foes.size(), big])
		if G.foes.size() < 3: Foe.spawn(["goblin", "brute", "general", "mask"][n % 4], n % 5, 3, h.global_position + Vector3(5, 0.5, 2), 0.0)
	m.set_process(true); Fx.set_process(true); mv = Vector2.ZERO; btn.clear(); worst.sort_custom(func(p, q): return p[0] > q[0]); print("frames ", n, "  mean %.2f ms" % (tot / n), "  slow ones ", worst.size())
	for w in worst.slice(0, 18): print("   ", w)
	check("fight went on", true)
var lap_ := {}
var _a := 0
func lap(k: String) -> void: var b := Time.get_ticks_usec(); lap_[k] = b - _a; _a = b
