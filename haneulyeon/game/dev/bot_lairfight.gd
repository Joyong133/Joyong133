extends "res://dev/bot.gd"
# a whole quarrel in a lair: the camp wakes, everybody fights, the chest opens.   play=free land=l1|l2|l3 camp=0
func run() -> void:
	var h := G.hero; var n := 0
	for a in OS.get_cmdline_user_args(): if a.begins_with("camp="): n = int(a.trim_prefix("camp="))
	var c: Camp = G.main.places.camps[n]; var party: Array = ["hani", "danhwi", "mujin", "eunbyeol", "seolha"]; G.st.party = party.duplicate(); h.set_team(party); h.revive_all(); G.st.lvl = maxi(G.st.lvl, {l1 = 6, l2 = 14, l3 = 23}[G.land.id]); G.st.food = 12; h.revive_all(); G.world.set_hour(17.0); G.main.calm = 0.0
	var o := at(c.pos.x + 9.0, c.pos.z + 9.0); h.teleport(o, atan2(9.0, 9.0)); G.rig.snap_to(o, h.face); await wait(1.0); var t := 0.0; var cd := 0.0; var dg := 0.0; var pic := 0; var n0 := c.foes.size(); var far := 0.0; var still := {}
	while t < 90.0 and not c.cleared:
		var dt := get_process_delta_time(); t += dt; cd -= dt; dg -= dt; for k in btn: btn[k] = false
		var e: Foe = null; var bd := 99.0
		for f: Foe in c.foes: if is_instance_valid(f) and f.alive() and f.global_position.distance_to(h.global_position) < bd: bd = f.global_position.distance_to(h.global_position); e = f
		for f: Foe in c.foes:
			if not is_instance_valid(f) or not f.alive(): continue
			if f.state == Foe.CHASE and Vector2(f.velocity.x, f.velocity.z).length() < 0.25 and f.global_position.distance_to(h.global_position) > 5.0: still[f] = still.get(f, 0.0) + dt
		if e == null: await frame(); continue
		var d := e.global_position - h.global_position; look_to(d, dt); mv = toward(d) if bd > 2.0 else Vector2.ZERO
		for f: Foe in c.foes: if is_instance_valid(f) and f.state in [Foe.WIND, Foe.BLOW] and f.global_position.distance_to(h.global_position) < 4.0 and dg < 0.0: dg = 1.1; mv = toward(Vector3(-d.z, 0, d.x)); btn.dash = true
		if cd <= 0.0 and bd < 3.4 + e.radius: cd = 0.18; btn[("burst" if h.energy[h.cur] >= h.info().cost and h.bcd[h.cur] <= 0.0 else ("skill" if h.cd[h.cur] <= 0.0 else "atk"))] = true
		if fmod(t, 6.0) < dt: h.swap(party[(party.find(h.cur) + 1) % party.size()])
		if h.hp[h.cur] < h.max_hp() * 0.35: btn.food = true
		if h.is_on_wall() and h.state == Hero.GROUND and bd > 3.0 and fmod(t, 0.9) < dt: btn.jump = true
		if t > 1.2 + pic * 2.4 and pic < 12: pic += 1; await shot("q%02d" % pic)
		await frame()
	mv = Vector2.ZERO; var st := 0.0
	for f in still: st += still[f]
	check("the lair is quiet", c.cleared, "%d foes in %.0f s, stood about for %.1f s" % [n0, t, st]); await wait(1.5); if c.chest: look_to(c.chest.global_position - h.global_position, 1.0, 20.0); await wait(0.5); await shot("after")
