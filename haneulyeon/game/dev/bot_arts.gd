extends "res://dev/bot.gd"
# every companion's combo, charged blow, skill and burst against a dummy that stands still, then the ten reactions
var dummy: Foe
func fresh(n := 1, el := -1, kind := "brute") -> void:
	for f in G.foes.duplicate(): f.queue_free()
	G.foes.clear(); await frame()
	for i in n:
		var f := Foe.spawn(kind, 0, 6, at(-20 + i * 2.2, 77.6), PI); f.el = el; f.hp_max = 90000.0; f.hp = f.hp_max; f.st["stun"] = 900.0
		if i == 0: dummy = f
	await wait(0.1)
func home() -> void:
	var h := G.hero; h.teleport(at(-20, 80), 0.0); h._mv = {}; h._step = 0; h._step_t = 0.0; h.stam = h.stam_max; h.target = null; await wait(0.25)
func lost() -> float: return dummy.hp_max - dummy.hp
func run() -> void:
	var h := G.hero; h.set_team(Roster.ORDER + Roster.LATER); G.st.lvl = 5; h.revive_all(); G.main.calm = 9999.0; G.world.set_hour(11.0); home(); G.rig.snap_to(h.global_position, 0.0); await wait(0.3)
	for n: String in Roster.all():
		h._swap = 0.0; h.swap(n, true); var w := h.info(); await fresh(); await home()
		# combo: as many presses as moves, spaced like a player's
		var last := 0.0; var hits := 0; var t := 0.0; var bt := 0.0; var seen := {}
		while t < 5.0:
			var dt := get_process_delta_time(); t += dt; bt -= dt
			if bt <= 0.0 and h._step < w.combo.size() + (0 if h.state == Hero.ATTACK else 1) and seen.size() < w.combo.size(): bt = 0.16; tap("atk")
			if h.state == Hero.ATTACK and h._step > 0: seen[h._step] = true
			if lost() > last + 0.5: hits += 1; last = lost()
			await frame()
		check(n + " combo", seen.size() >= w.combo.size() and hits >= w.combo.size(), "%d moves, %d hits, %.0f damage" % [seen.size(), hits, lost()])
		await fresh(); await home(); btn["atk"] = true; await wait(1.4); btn["atk"] = false; await wait(1.4); check(n + " charged blow", lost() > h.atk() * 1.2, "%.0f damage at atk %.0f" % [lost(), h.atk()])
		await fresh(2); await home(); h.shield = 0.0; h.hp[n] = h.max_hp() * 0.5; var hp0: float = h.hp[n]; h.cd[n] = 0.0; h.energy[n] = 0.0; await tap("skill"); await wait(3.0)
		var more := ""
		match n:
			"danhwi": more = "flame" if h.buffs.has("flame") else "NO FLAME"
			"seolha": more = "healed %.0f" % (h.hp[n] - hp0) if h.hp[n] > hp0 + 5.0 else "NO HEALING"
			"eunbyeol": more = "shield %.0f" % h.shield if h.shield > 10.0 else "NO SHIELD"
			"mujin": more = "rocks %d" % Rock.live.size() if Rock.live.size() > 0 else "NO ROCK"
			"hani": more = "dash %.1f m" % (h.global_position.distance_to(at(-20, 80)))
		check(n + " skill", lost() > h.atk() * 1.0 and not more.begins_with("NO"), "%.0f damage, energy %.0f, waits %.1f s, %s" % [lost(), h.energy[n], h.cd[n], more])
		await fresh(3); await home(); h.energy[n] = 100.0; h.bcd[n] = 0.0; await tap("burst"); await wait(6.5); var others := 0
		for f in G.foes: if f != dummy and f.hp < f.hp_max: others += 1
		check(n + " burst", lost() > h.atk() * 4.0 and others == 2 and h.state == Hero.GROUND, "%.0f damage, %d others hit, state %d" % [lost(), others, h.state])
	# reactions
	h._swap = 0.0; h.swap("hani", true)
	for k: String in Hit.REACT:
		var a := int(k[0]); var b := int(k[2]); var r: Dictionary = Hit.REACT[k]; await fresh(3); await home(); h.shield = 0.0; h.stam = 20.0; h.energy.hani = 0.0; h.hp.hani = 300.0
		for f in G.foes: f.set_aura(a, 9.0)
		dummy.set_aura(a, 9.0); var before := lost(); Hit.on(h, dummy, 0.01, b); await wait(0.15); var now := lost() - before; var got := {}
		for s in ["frost", "split", "root", "mire", "stun"]: if dummy.st.has(s) and dummy.st[s] < 100.0 or s == "stun" and dummy.st.get(s, 0.0) < 800.0: got[s] = snappedf(dummy.st.get(s, 0.0), 0.1)
		await wait(2.2); var later := lost() - before; var ot := 0.0
		for f in G.foes: if f != dummy: ot += f.hp_max - f.hp
		var ok := true
		match r.id:
			"wildfire": ok = later > now + 20.0 and ot > 20.0
			"glaze": ok = h.shield > 50.0
			"vein": ok = h.energy.hani > 12.0 and h.stam > 45.0
			"frost": ok = got.has("frost")
			"sprout": ok = h.hp.hani > 340.0
			"split": ok = got.has("split") and got.has("root")
			"mire": ok = got.has("mire") and ot > 10.0
			"steam": ok = now > 50.0 and ot > 50.0
			"molten": ok = later > now + 20.0 and got.has("split")
			"thunder": ok = now > 30.0 and ot > 30.0
		check("%s + %s = %s" % [G.ELEM[a].ko, G.ELEM[b].ko, r.ko], ok, "at once %.0f, later %.0f, others %.0f, states %s, shield %.0f, energy %.0f, hp %.0f, stamina %.0f" % [now, later, ot, got, h.shield, h.energy.hani, h.hp.hani, h.stam])
	# provisions
	G.st.food = 2; h.hp.hani = 100.0; await home(); await tap("food"); await wait(1.0); check("eating", G.st.food == 1 and h.hp.hani > 300.0, "%d left, hp %.0f" % [G.st.food, h.hp.hani])
