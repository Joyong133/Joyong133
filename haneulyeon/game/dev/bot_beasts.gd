extends "res://dev/bot.gd"
# creatures in chosen moments of a move.   -- bot=bot_beasts land=l2 out=<dir> only=crab,straw,buldol el=4 at=x,z
func arg(k: String, d: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with(k + "="): return a.trim_prefix(k + "=")
	return d
func snap(f: Foe, n: String, side: Vector3, fov := 42.0, up := 0.75) -> void:
	var o := f.global_position; var b := Basis(Vector3.UP, f.face); var p := o + b * side; p.y = maxf(p.y, G.world.height(p.x, p.z) + 0.25)
	G.rig.free = true; G.rig.cam.global_position = p; G.rig.cam.look_at(o + Vector3(0, up, 0)); await shot(n, Vector3.INF, fov); G.rig.free = false
func until(f: Foe, c: Callable, tmax := 9.0) -> bool:
	var t := 0.0
	while t < tmax and is_instance_valid(f):
		if c.call(): return true
		await frame(); t += get_process_delta_time()
	return false
func run() -> void:
	var h := G.hero; var q := arg("at", "-120,122").split(","); var o := at(float(q[0]), float(q[1])); G.st.lvl = 8; h.set_team(["hani", "yeoul"]); h.revive_all(); G.main.calm = 0.0; G.world.set_hour(float(arg("hour", "10"))); G.hud.visible = false
	var only := arg("only", "crab,straw,buldol").split(","); var el := int(arg("el", "4")); var side := Vector3(1.9, 1.3, -3.3)
	for k: String in only:
		h.teleport(o + Vector3(0, 0.1, 0), 0.0); G.rig.snap_to(h.global_position, 0.0); h.hp[h.cur] = 99999.0
		var f := Foe.spawn(k, el if k != "buldol" else 1, 5, at(o.x, o.z - 6.5), PI); f.hp = 99999.0; f.hp_max = f.hp
		await wait(0.3); await snap(f, k + "_idle", side)
		if k == "buldol":
			await until(f, func(): return f.state == Foe.NOTICE and f.t > 0.25); await snap(f, k + "_wake", side)
			await until(f, func(): return f.state == Foe.CHASE and f.t > 0.35); await snap(f, k + "_roll", side)
			await until(f, func(): return f.fuse > 0.8); await snap(f, k + "_fuse", side * 1.5)
			var p := f.global_position; await until(f, func(): return false, 0.55)
			G.rig.free = true; G.rig.cam.global_position = p + Vector3(4, 3, 6); G.rig.cam.look_at(p + Vector3(0, 0.6, 0)); await shot(k + "_burst", Vector3.INF, 60.0); G.rig.free = false
			h.teleport(o + Vector3(0, 0.1, 0), 0.0); var g := Foe.spawn(k, 1, 5, at(o.x, o.z - 9.0), PI); await until(g, func(): return g.state == Foe.CHASE and g.t > 0.3); g.take(5.0, h, "", 4); await wait(1.0); await snap(g, k + "_cold", side); g.remove(); continue
		await until(f, func(): return f.state == Foe.CHASE and f.t > 0.5); await snap(f, k + "_guard", side)
		for m: Dictionary in f.info.moves:
			h.teleport(o + Vector3(0, 0.1, 0), 0.0); f.global_position = at(o.x, o.z - maxf(float(m.get("min", 1.0)) + 0.8, 2.4)); f._go(Foe.CHASE); f.wait = 99.0; await wait(0.25); f._start(m)
			await until(f, func(): return f.state == Foe.WIND and f.t > m.tele * 0.85); await snap(f, "%s_%s_0" % [k, m.a], side * 1.15)
			if m.kind == "charge": await until(f, func(): return f.state == Foe.CHARGE and f.t > 0.3)
			else: await until(f, func(): return f.state == Foe.BLOW and f.t > m.hit + (0.05 if m.kind != "spin" else 0.6))
			await snap(f, "%s_%s_1" % [k, m.a], side * 1.25); await until(f, func(): return f.state == Foe.CHASE)
		if k == "crab": f.status("stun", 5.0); await wait(0.9); await snap(f, k + "_stun", side)
		f._die(); await wait(0.55); await snap(f, k + "_die", side, 42.0, 0.4); await wait(1.2)
	check("all seen", true)
