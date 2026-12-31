extends "res://dev/bot.gd"
# opens every chest, looks at every star, gathers, lights and travels between the shrines
var cap := CapsuleShape3D.new()
func room(p: Vector3) -> bool:
	## does a standing hero fit here
	var q := PhysicsShapeQueryParameters3D.new(); q.shape = cap; q.transform = Transform3D(Basis(), p + Vector3(0, 0.90, 0)); q.collision_mask = 1
	return G.hero.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()
func stand(p: Vector3, r: float) -> Vector3:
	## a spot at distance r from which p can be used
	for k in 12:
		var a := k * TAU / 12.0 + 0.2; var x := p.x + cos(a) * r; var z := p.z + sin(a) * r; var y := Props.top(x, z, p.y + 2.2)
		if absf(y - p.y) < 1.1 and room(Vector3(x, y + 0.04, z)): return Vector3(x, y, z)
	return Vector3.INF
func open_side(p: Vector3) -> int:
	var n := 0
	for k in 12:
		var a := k * TAU / 12.0; if G.hero.ray(p + Vector3(0, 1.0, 0), p + Vector3(cos(a) * 5.0, 1.6, sin(a) * 5.0)).is_empty(): n += 1
	return n
func run() -> void:
	cap.radius = 0.28; cap.height = 1.55; G.main.calm = 9999.0; var h := G.hero; var pl := G.main.places; h.set_team(["hani"]); var faults := []
	for c: Chest in pl.chests:
		var s := stand(c.global_position, 1.25); var why := ""
		if s == Vector3.INF: why = "no room beside it"
		elif open_side(s) < 2: why = "walled in"
		else:
			h.teleport(s, 0.0); if c.camp: c.camp.cleared = true
			await wait(0.25); var coin: int = G.st.coin
			if h.item != c: why = "prompt is %s, hero %s at %s, chest %s" % [h.item.label if h.item else "none", h.state, h.global_position.snapped(Vector3.ONE * 0.1), c.global_position.snapped(Vector3.ONE * 0.1)]
			else: await tap("act"); await wait(1.5); if not c.opened or G.st.coin <= coin or h.state != Hero.GROUND: why = "did not open (state %d)" % h.state
		if why != "": faults.append("chest %d at %s: %s" % [c.id, c.global_position.snapped(Vector3.ONE * 0.1), why])
	check("chests", faults.is_empty(), "%d chests\n     %s" % [pl.chests.size(), "\n     ".join(faults)]); faults = []
	var n := 0
	for s: Seed in Seed.all.duplicate():
		n += 1; var p := s.global_position; var fit := false
		for k in 14:
			var o := Vector3.ZERO if k == 0 else Vector3(cos(k * 1.1), [-0.5, 0.0, 0.5][k % 3], sin(k * 1.1)) * 1.0
			if room(p + o - Vector3(0, 1.15, 0)): fit = true; break
		var g := Props.top(p.x, p.z, p.y + 0.3)
		if not fit: faults.append("star %d at %s is inside something" % [s.id, p.snapped(Vector3.ONE * 0.1)])
		elif open_side(p - Vector3(0, 1.0, 0)) < 2: faults.append("star %d at %s is walled in" % [s.id, p.snapped(Vector3.ONE * 0.1)])
		elif p.y - g > 40.0 and Wind.at(p - Vector3(0, 6, 0)) <= 0.0: faults.append("star %d floats %.0f m above the ground" % [s.id, p.y - g])
	check("stars", faults.is_empty() and n == G.land.seeds, "%d stars\n     %s" % [n, "\n     ".join(faults)]); faults = []
	var s0: Seed = Seed.all[0]; var had: int = G.st.seeds.size(); h.teleport(s0.global_position - Vector3(0, 1.1, 0), 0.0); await wait(0.6); check("a star is taken", G.st.seeds.size() == had + 1, G.st.seeds)
	n = 0
	for p: Pick in pl.picks:
		n += 1; var s := stand(p.global_position, 1.0); var why := ""
		if s == Vector3.INF: why = "no room beside it"
		else:
			h.teleport(s, 0.0); await wait(0.2); var f: int = G.st.food
			if h.item != p: why = "prompt is %s" % (h.item.label if h.item else "none")
			else: await tap("act"); await wait(0.8); if p.again <= 0.0 or h.state != Hero.GROUND or (p.what == "basket" and G.st.food != f + 1): why = "not gathered (state %d)" % h.state
		if why != "": faults.append("%s at %s: %s" % [p.what, p.global_position.snapped(Vector3.ONE * 0.1), why])
	check("gathering", faults.is_empty(), "%d places\n     %s" % [n, "\n     ".join(faults)]); faults = []
	for k: String in pl.sotdae:
		var o: Sotdae = pl.sotdae[k]; var s := stand(o.global_position, 2.3); var why := ""
		if s == Vector3.INF: why = "no room beside it"
		else:
			h.teleport(s, 0.0); await wait(0.25)
			if h.item != o: why = "prompt is %s" % (h.item.label if h.item else "none")
			else:
				await tap("act"); await wait(4.5)
				if not k in G.st.lit or h.state != Hero.GROUND: why = "not lit (state %d)" % h.state
				else: h.hp.hani = 50.0; await wait(0.3); await tap("act"); await wait(1.0); if h.hp.hani < h.max_hp() - 1.0: why = "resting does not heal"
		if why != "": faults.append("%s: %s" % [k, why])
	for k: String in pl.sotdae:
		await G.main.travel(k); await wait(0.6); var d := h.global_position.distance_to(pl.sotdae[k].global_position)
		if d > 8.0 or not room(h.global_position + Vector3(0, 0.05, 0)) or h.state != Hero.GROUND or G.paused: faults.append("travel to %s ends %.1f m away, state %d" % [k, d, h.state])
	check("shrines", faults.is_empty(), "\n     ".join(faults))
