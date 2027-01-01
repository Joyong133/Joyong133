extends "res://dev/bot.gd"
# the grandfather of stone.  mode=pics: every move in pictures.  mode=still: a hero who only stands there.  default: a full fight without pictures.   lvl=15
func arg(k: String, d: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with(k + "="): return a.trim_prefix(k + "=")
	return d
func view(n: String, p: Vector3, to: Vector3, fov := 60.0) -> void:
	G.rig.free = true; G.rig.cam.global_position = p; G.rig.cam.look_at(to); await shot(n, Vector3.INF, fov); G.rig.free = false
func run() -> void:
	var mode := arg("mode", "fight"); var lvl := int(arg("lvl", "15")); var h := G.hero; var a: Array = G.world.marks.spot.crater; var c := Vector3(a[0], a[1], a[2]); var won := [false]
	var l := Roster.ORDER.duplicate(); l.erase("seolha"); l.append("yeoul"); h.set_team(l); G.st.lvl = lvl; h.revive_all(); h.teleport(c + Vector3(0, 0.3, 3), 0.0); G.rig.snap_to(h.global_position, 0.0); G.main.calm = 0.0; G.world.set_hour(float(arg("hour", "15")))
	if G.world.has_method("show_part"): G.world.show_part("magma", false)
	var mg: Node = G.world.find_child("d_magma", true, false); if mg: mg.visible = false
	await wait(0.4); print(st(), " floor ", G.world.height(c.x, c.z))
	var b: Harubang = Foe.spawn("harubang", 1, lvl, c, 0.0); var o := b.o
	b.done = func(): won[0] = true
	if mode == "pics":
		G.hud.visible = false; var only := arg("only", "").split(",", false); var e := c + Vector3(6.5, 3.2, 12); var tgt := o + Vector3(0, 5.5, 3)
		var see := func(n: String) -> bool: return only.is_empty() or n in only
		for s: Array in [["come", 2.0], ["come2", 4.9]]:
			while b.t < s[1]: await frame()
			if see.call("come"): await view(s[0], e, tgt)
		while b.phase == Harubang.COME: await frame()
		await wait(0.8); if see.call("wait"): await view("wait", e, tgt); await view("face", o + Vector3(3.5, 8.2, 10), o + Vector3(0, 8.0, 0), 40.0)
		for s: Array in [["palm", Harubang.PALM, [0.55, 1.2, 1.46, 2.2]], ["sweep", Harubang.SWEEP, [1.0, 1.55, 1.9, 2.8]], ["clap", Harubang.CLAP, [0.9, 1.35]], ["rocks", Harubang.ROCKS, [0.7, 1.6, 2.6]], ["wave", Harubang.WAVE, [0.8, 1.3, 1.9]], ["breath", Harubang.BREATH, [1.3, 2.3, 3.2, 4.6]], ["call", Harubang.CALL, [1.3, 2.4]], ["erupt", Harubang.ERUPT, [1.6, 2.6]], ["rage", Harubang.RAGE, [1.2]], ["down", Harubang.DOWN, [0.7, 3.0]], ["calm", Harubang.CALM, [4.0]]]:
			if not see.call(s[0]): continue
			h.teleport(c + Vector3(1.0, 0.2, -4.0), 0.0); h.hp[h.cur] = 99999.0; b.stage = 1 if s[0] == "clap" else 0; b.left = 0; b.who = 1; b._go2(s[1]); var i := 0
			for t_: float in s[2]:
				while b.phase == s[1] and b.t < t_: h.hp[h.cur] = 99999.0; await frame()
				await view("%s_%d" % [s[0], i], e, tgt + Vector3(0, -1.5, 3)); i += 1
			if s[0] == "down": await view("down_near", o + Vector3(5.5, 2.6, 13), o + Vector3(0, 2.2, 6))
			if s[0] == "calm": await view("calm_face", o + Vector3(3.0, 7.0, 10), o + Vector3(0, 7.6, 0), 42.0)
			for z in Zone.live: z.left = 0.0
			for k in b.kids: if is_instance_valid(k): k.remove()
			h.teleport(c + Vector3(0, 0.2, 9.0), 0.0); await wait(1.0)
		check("seen", true); return
	if mode == "still":
		var lost := {}; h.hurt_by.connect(func(d): lost[b.phase] = lost.get(b.phase, []) + [int(d)]); var s0 := 0.0
		while s0 < 100.0:
			s0 += get_process_delta_time()
			if h.state != Hero.DEAD and h.hp[h.cur] < h.max_hp() * 0.4: h.hp[h.cur] = h.max_hp()
			if h.state == Hero.DEAD: h.revive_all()
			await frame()
		print("hits by phase ", lost); check("a hero who stands still gets hurt", lost.size() > 2, "max hp %d" % h.max_hp()); return
	var t := 0.0; var dodge := 0.0; var bt := 0.0; var tr := 0.0; var downs := 0; var sw := 6.0; var phases := {}; var low := 1.0; var sinks := 0; var was := -1
	while t < 320.0 and not won[0]:
		var dt := get_process_delta_time(); t += dt; dodge -= dt; bt -= dt; tr += dt; sw -= dt; low = minf(low, h.hp[h.cur] / h.max_hp())
		if h.state == Hero.DEAD: downs += 1; await wait(2.2)
		if b.phase != was: was = b.phase; if was == Harubang.DOWN: sinks += 1
		if tr > 15.0: tr = 0.0; print("%4.0f %s %s hp%.0f%% boss %.0f/%.0f ph%d st%d poise %.0f" % [t, h.cur, st(), 100.0 * h.hp[h.cur] / h.max_hp(), b.hp, b.hp_max, b.phase, b.stage, b.poise])
		phases[b.phase] = phases.get(b.phase, 0.0) + dt
		var e: Foe = null; var bd := 1e9
		for f: Foe in G.foes:
			if f is Harubang.Part and f.what == "head" and b.phase != Harubang.DOWN: continue
			if f.alive() and not f.hidden and f.global_position.distance_to(h.global_position) < bd: bd = f.global_position.distance_to(h.global_position); e = f
		var tgt: Vector3 = e.global_position if e and bd < 15.0 else c + Vector3(0, 0, -3); var d := tgt - h.global_position; d.y = 0; var L := d.length() - (e.radius if e else 0.0); look_to((b.o - h.global_position) if e == null else d, dt)
		var danger := false; var jump := false
		if b.phase == Harubang.PALM and b._did == 1 and b.wor(b.goal).distance_to(h.global_position) < 4.2: danger = true
		if b.phase == Harubang.CLAP and b._did == 1 and b.t > 0.8: danger = true
		if b.phase == Harubang.SWEEP and b._did == 2 and b.wor(b.hands[b.who].palm()).distance_to(h.global_position) < 6.0: jump = true
		for s in b.waves: if absf(Vector2(h.global_position.x - b.o.x, h.global_position.z - b.o.z).length() - s.r) < 2.6: jump = true
		for k in b.kids: if is_instance_valid(k) and k.fuse > 0.3 and k.global_position.distance_to(h.global_position) < 4.0: danger = true
		mv = toward(d) if L > 1.6 else Vector2.ZERO
		if b.phase == Harubang.BREATH and b.t > 1.4 and b.t < 4.2: mv = toward(Vector3(-d.z, 0, d.x), 1.0)
		if jump and h.state in [Hero.GROUND, Hero.ATTACK] and randf() < 0.5: tap("jump")
		elif danger and dodge < 0.0 and randf() < 0.3: dodge = 0.9; mv = toward(h.global_position - b.wor(b.goal) if b.phase == Harubang.PALM else Vector3(-d.z, 0, d.x)); tap("dash")
		elif sw < 0.0:
			sw = 7.0; h._swap = 0.0; var q := h.team.filter(func(n): return n != h.cur and h.hp[n] > 0.0)
			if q.size(): h.swap(q.pick_random())
		if dodge > 0.35: pass
		elif h.hp[h.cur] < 0.35 * h.max_hp() and G.st.food > 0: tap("food")
		elif h.cd[h.cur] <= 0.0 and L < 3.5 and h.state == Hero.GROUND: tap("skill")
		elif h.energy[h.cur] >= h.info().cost and h.bcd[h.cur] <= 0.0 and L < 4.0 and h.state == Hero.GROUND: tap("burst")
		elif L < 2.6 and bt <= 0.0: bt = 0.22; tap("atk")
		await frame()
	check("boss calmed", won[0], "%.0fs, %d companions down, lowest hp %.0f%%, sank %d times, left %.0f%%, phases %s" % [t, downs, low * 100, sinks, 100.0 * b.hp / b.hp_max, str(phases)])
