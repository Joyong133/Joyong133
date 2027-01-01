extends "res://dev/bot.gd"
# snow: storm, warmth, tracks, sled, ice, night sky.   only=sky,sled,cold,ice
func run() -> void:
	var h := G.hero; var only := ""; G.main.calm = 9999.0
	for a in OS.get_cmdline_user_args(): if a.begins_with("only="): only = a.trim_prefix("only=")
	var f := G.main.places.frost; check("the cold is there", f != null)
	if only == "" or "sky" in only:
		G.world.set_hour(22.0); G.world.aurora = 1.0; h.teleport(at(4, 58), 0.0); G.rig.snap_to(h.global_position, 0.0); G.world.clock = 40.0; await wait(1.0); await shot("sky1"); G.rig.snap_to(h.global_position, 0.5); await wait(0.3); await shot("sky2")
		h.teleport(at(-112, 78), 0.0); G.rig.snap_to(h.global_position, 0.25); await wait(0.6); await shot("sky3")
	if only == "" or "pool" in only:
		G.world.set_hour(9.0); h.teleport(at(-186, 20), 0.0); G.rig.snap_to(h.global_position, 0.75); await wait(2.0); await shot("pool"); h.teleport(at(-80, 120), 0.0); G.rig.snap_to(h.global_position, 1.1); await wait(1.5); await shot("smoke")
	if only == "" or "cold" in only:
		G.world.set_hour(10.0); h.teleport(at(40, -150), 0.0); G.rig.snap_to(h.global_position, 0.6); await wait(4.0); await shot("storm1"); check("storm on the ridge", f.storm > 0.7, f.storm); var a := f.of(h.cur); await wait(3.0); check("warmth runs out", f.of(h.cur) < a - 8.0, "%.0f -> %.0f" % [a, f.of(h.cur)])
		f.warm[h.cur] = 3.0; var hp: float = h.hp[h.cur]; await wait(3.0); check("the frozen one is hurt", h.hp[h.cur] < hp, "%.0f -> %.0f" % [hp, h.hp[h.cur]]); await shot("storm2")
		if h.team.size() > 1: var o := h.cur; h._swap = 0.0; h.swap(h.team[1]); await wait(4.0); check("who stands behind gets warm", f.of(o) > 15.0, f.of(o))
		h.teleport(at(-132, 92), 0.0); await wait(3.0); check("warm at the hearth", f.of(h.cur) > 90.0 and f.storm < 0.3, "%.0f storm %.2f" % [f.of(h.cur), f.storm]); h.revive_all()
	if only == "" or "sled" in only:
		G.world.set_hour(10.0); f.weather(0.0, true); h.teleport(at(-4, -134), PI); G.rig.snap_to(h.global_position, PI); await wait(0.5); var t := 0.0; var fast := 0.0; var on := 0.0; var n := 0
		for q: Array in [[2, -122], [11, -108], [17, -94], [19, -78], [14, -62], [6, -46], [2, -31], [4, -16]]:
			var p := at(q[0], q[1]); var u := 0.0
			while u < 8.0:
				var d := p - h.global_position; d.y = 0
				if d.length() < 5.0: break
				look_to(d, get_process_delta_time()); mv = toward(d); btn.dash = h.state != Hero.SLED; await frame(); u += get_process_delta_time(); t += get_process_delta_time()
				if h.state == Hero.SLED: on += get_process_delta_time(); fast = maxf(fast, h.velocity.length())
			n += 1
			if n in [2, 4, 6]: await shot("sled%d" % n); await shot("sled%db" % n, Vector3(-2.4, 1.1, -3.2), 50.0)
			print("   %d  %s  on sled %.1f s" % [n, st(), on])
		mv = Vector2.ZERO; btn.dash = false; check("rides down the river of ice", on > 4.0 and fast > 9.0, "%.1f s on the sled of %.1f, fastest %.1f m/s" % [on, t, fast]); await wait(12.0); check("comes to rest", h.state == Hero.GROUND, st()); await shot("sled9")
		h.teleport(at(-52, 128), PI); await wait(0.4); h.ride(9.0); await wait(0.2); await tap("jump"); await wait(0.12); check("hops with the sled", h.state == Hero.SLED and not h.is_on_floor(), st()); await wait(1.5)
	if only == "" or "ice" in only:
		G.world.set_hour(10.0); h.teleport(Vector3(-4, 21.1, 52), 0.0); await wait(0.3); check("on the ice", f.slick(h.global_position), h.global_position); mv = Vector2(0, 1); G.rig.snap_to(h.global_position, 0.0); await wait(1.6); mv = Vector2.ZERO; var p := h.global_position; await wait(1.5); check("slides on", h.global_position.distance_to(p) > 1.2, "%.1f m" % h.global_position.distance_to(p)); await shot("ice")
		h.teleport(at(-84, 84), 0.0); G.rig.snap_to(h.global_position, 1.8); mv = Vector2(0, 1); await wait(2.2); mv = Vector2.ZERO; await wait(0.4); await shot("steps", Vector3(1.2, 2.2, 2.0), 55.0)
