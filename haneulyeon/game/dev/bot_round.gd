extends "res://dev/bot.gd"
# do the foes find the way round huts, pots and walls?   play=free land=l1|l2|l3
func run() -> void:
	var h := G.hero; var w := G.world; G.main.calm = 9999.0; await wait(0.5); var good := 0; var all := 0; var cases := []
	var kind := "goblin"; for a in OS.get_cmdline_user_args(): if a.begins_with("kind="): kind = a.trim_prefix("kind=")
	var only := ""; for a in OS.get_cmdline_user_args(): if a.begins_with("only="): only = a.trim_prefix("only=").replace("_", " ")
	for c: Camp in G.main.places.camps:
		if c.wild: continue
		for a in 6: var q := a * TAU / 6.0 + 0.5; cases.append([c.pos + Vector3(sin(q), 0, cos(q)) * 9.6, c.pos + Vector3(-sin(q), 0, -cos(q)) * 4.0, "lair %d/%d" % [G.main.places.camps.find(c), a]])
	if G.land.id == "l3": cases.append([Vector3(-139.2, 66, -109.6), Vector3(-144, 66, -95), "wall"]); cases.append([Vector3(-131, 66, -113), Vector3(-143, 66, -95), "wall b"])
	if only != "": cases = cases.filter(func(c): return c[2] == only)
	for q: Array in cases:
		var p := at(q[0].x, q[0].z); if q[2].begins_with("wall"): p.y = 66.1
		h.revive_all(); h.teleport(p, 0.0); G.rig.snap_to(p, 0.0); await wait(0.2)
		for f in G.foes.duplicate(): f.queue_free()
		G.foes.clear(); G.main.calm = 0.0; var o := at(q[1].x, q[1].z); if q[2].begins_with("wall"): o.y = 66.1
		var f: Foe = Foe.spawn(kind, 1, 3, o, 0.0); f._go(Foe.CHASE); f.home = (o + p) * 0.5; var t := 0.0; var path := 0.0; var was := f.global_position; var hp: float = h.hp[h.cur]
		while t < (14.0 if kind != "jangseung" else 24.0) and f.alive():
			await frame(); var dt := get_process_delta_time(); t += dt; path += was.distance_to(f.global_position); was = f.global_position; h._inv = 1.0; h.hp[h.cur] = hp
			if only != "" and fmod(t, 0.5) < dt: print("      %.1f  (%.1f, %.1f, %.1f) %s hand %.0f try %.1f hit %.1f state %d" % [t, f.global_position.x, f.global_position.y, f.global_position.z, "feels" if f._feeler.on else "", f._feeler._hand, f._feeler._try, f._feeler._hit, f.state])
			if f.global_position.distance_to(h.global_position) < 2.6 + f.radius: break
		all += 1; var d := f.global_position.distance_to(h.global_position); var there: bool = d < 2.6 + f.radius or d < f.info.near + f.radius + 1.6          # the big ones keep their distance until they strike
		if there: good += 1
		print("   %s  %s  %.1f s  walked %.1f m for %.1f m, left %.1f  %s" % [q[2], "ok" if there else "STUCK", t, path, o.distance_to(p), d, "feels" if f._feeler.on else ""])
		if not there: await shot("stuck%d" % all, (f.global_position - h.global_position).normalized() * 2.0 + Vector3(0, 9, 0))
	check("finds the way", good >= all * 0.9, "%d of %d" % [good, all])
