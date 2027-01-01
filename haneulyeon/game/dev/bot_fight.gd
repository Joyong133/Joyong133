extends "res://dev/bot.gd"
# who fights which monsters: arg set=<hero>:<foe,foe>
func run() -> void:
	var h := G.hero; var who := "hani"; var foes := ["goblin", "goblin", "goblin"]; var lvl := 1
	for a in OS.get_cmdline_user_args():
		if a.begins_with("set="): var q := a.trim_prefix("set=").split(":"); who = q[0]; foes = Array(q[1].split(",")); if q.size() > 2: lvl = int(q[2])
	var team: Array = Roster.ORDER.duplicate(); if not who in team: team[4] = who
	h.set_team(team); G.st.lvl = lvl; h.revive_all(); h._swap = 0.0; if h.cur != who: h.swap(who, true)
	var c := at(4, 27) if G.land.id == "l1" else at(-128, 130); h.teleport(c, 0.0); G.rig.snap_to(c, 0.0); G.main.calm = 0.0; G.main.dark = true
	var i := 0
	var mine: Array[Foe] = []
	for k: String in foes: mine.append(Foe.spawn(k, [1, 2, 0, 3, 4][i % 5], lvl, at(c.x - 3.0 + i * 2.5, c.z - 8.0 - (i % 2) * 2.0), PI)); i += 1
	await wait(0.5); await shot(who + "_0")
	var t := 0.0; var n := 0; var dodge := 0.0; var low := 1.0; var bt := 0.0; var used := {}
	var tr := 0.0
	while t < 75.0:
		var dt := get_process_delta_time(); t += dt; dodge -= dt; bt -= dt; tr += dt
		if tr > 1.5:
			tr = 0.0; var q := ""
			for f: Foe in G.foes: q += " %s:%d/%d st%d d%.1f y%.1f" % [f.kind, f.hp, f.hp_max, f.state, f.global_position.distance_to(h.global_position), f.global_position.y - h.global_position.y]
			print("%4.0f n%d en%.0f bt%.2f %s %s cd%.1f tgt=%s |%s" % [t, n, h.energy[who], bt, str(btn), st(), h.cd[who], h.target.kind if h.target else "-", q])
		var e: Foe = null; var bd := 1e9
		for f in mine.filter(func(x): return is_instance_valid(x)):
			if f.alive() and f.global_position.distance_to(h.global_position) < bd: bd = f.global_position.distance_to(h.global_position); e = f
		if e == null: break
		low = minf(low, h.hp[h.cur] / h.max_hp())
		var d := e.global_position - h.global_position; look_to(d, dt); var danger := false
		for f: Foe in G.foes: danger = danger or (f.state in [Foe.WIND, Foe.BLOW, Foe.CHARGE] and f.global_position.distance_to(h.global_position) < 4.5 and f.t > 0.12)
		var far: float = 9.0 if who in ["seolha", "mujin"] else 2.2
		mv = toward(d) if bd > far else Vector2.ZERO
		if danger and dodge < 0.0 and randf() < 0.55: dodge = 1.1; mv = toward(Vector3(-d.z, 0, d.x)); tap("dash")
		elif h.cd[who] <= 0.0 and bd < 6.0 and h.state != Hero.ATTACK: 
			tap("skill")
			if not used.has("s"): used.s = 1; await wait(0.42); await shot(who + "_skill")
		elif h.energy[who] >= h.info().cost and h.bcd[who] <= 0.0 and bd < 7.0: 
			tap("burst")
			if not used.has("b"): used.b = 1; await wait(1.25); await shot(who + "_burst"); await wait(0.35); await shot(who + "_burst2")
		elif bd < far + 1.0 and bt <= 0.0:
			bt = 0.22; tap("atk"); n += 1
			if n == 3 or n == 9: await wait(0.14); await shot(who + "_a%d" % n)
		await frame()
	var left := 0
	for f in mine: left += int(is_instance_valid(f) and f.alive())
	check("%s beats %s" % [who, str(foes)], left == 0 and h.alive(), "%.0fs, lowest hp %.0f%%, level %d, energy %.0f, anim %s" % [t, low * 100.0, G.st.lvl, h.energy[who], h.model.cur])
