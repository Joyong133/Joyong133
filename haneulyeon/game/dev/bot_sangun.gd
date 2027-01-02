extends "res://dev/bot.gd"
# the lord of the white mountain: every blow, the ice, the hunt out of the storm, the end.   play=free land=l3 only=a|b|rage|ice|stalk|end|fight
var b: Sangun
func life() -> float: return G.hero.hp[G.hero.cur]
func stand(d: float, side := 0.0) -> void: var h := G.hero; var a := b.face + side; h.teleport(at(b.global_position.x - sin(a) * d, b.global_position.z - cos(a) * d), b.face + PI); h._inv = 0.0; h.revive_all(); Frost.on.warm.clear(); G.rig.snap_to(h.global_position, h.face)

func blow(p: int, n: String, d: float, times: Array, cam: Vector3, left := 0, side := 0.0, fov := 0.0) -> void:
	b.hold = true; b._go2(Sangun.PROWL); b.global_position = at(b.c.x, b.c.z - 3.0); b._face(PI); stand(d, side); await wait(0.35); b._face(PI); stand(d, side); var hp0 := life(); b.left = left; b._go2(p); var t := 0.0
	for j in times.size():
		while t < times[j]: await get_tree().process_frame; t += get_process_delta_time()
		await shot("%s_%d" % [n, j], cam, fov if fov > 0.0 else 62.0)
	while b.phase == p and t < 8.0: await get_tree().process_frame; t += get_process_delta_time()
	if p != Sangun.RAGE: check(n + " lands on someone who stands still", life() < hp0, "%.0f of %.0f in %.1f s, warmth %.0f" % [hp0 - life(), G.hero.max_hp(), t, Frost.on.of(G.hero.cur)])

func run() -> void:
	var h := G.hero; var only := "a"
	for a in OS.get_cmdline_user_args(): if a.begins_with("only="): only = a.trim_prefix("only=")
	G.main.calm = 9999.0; G.st.joined = ["danhwi", "mujin", "eunbyeol", "seolha", "yeoul", "hojin"]; var l: Array = ["hani", "danhwi", "mujin", "hojin", "seolha"]; G.st.party = l.duplicate(); h.set_team(l); h.revive_all(); h._swap = 0.0; G.world.set_hour(20.6); G.world.aurora = 1.0
	var q: Array = G.world.marks.spot.court; var c := at(q[0], q[2]); h.teleport(c + Vector3(0, 0, 11), 0.0); G.rig.snap_to(h.global_position, 0.0); Frost.on.weather(0.25, true); await wait(0.5); b = Foe.spawn("sangun", 3, 24, c - Vector3(0, 0, 3), PI); G.hud.boss_show(b, "산군 · 흰뫼의 주인"); var cam := Vector3(7.5, 2.8, 4.2)
	for i in 4: var a := PI * 0.25 + i * PI / 2.0; var p := at(c.x + cos(a) * 11.5, c.z + sin(a) * 11.5); b.hearths.append(Hearth.put(p))
	match only:
		"a":
			await wait(1.1); await shot("come"); await wait(1.8)
			await blow(Sangun.CLAWS, "claws", 5.0, [0.45, 0.72, 1.1, 1.75, 1.95], cam, 2); await blow(Sangun.POUNCE, "pounce", 11.0, [0.7, 1.1, 1.3, 1.6, 2.0], cam); await blow(Sangun.TAIL, "tail", 4.6, [0.4, 0.62, 0.9], cam, 0, PI)
		"rage":
			await wait(2.7); await blow(Sangun.RAGE, "rage", 8.0, [0.3, 0.62, 0.78, 0.95, 1.2, 1.6, 2.1, 2.5], cam)
		"b":
			await wait(2.7); await blow(Sangun.ROAR, "roar", 9.0, [0.8, 1.3, 2.2, 2.9], cam); await blow(Sangun.BREATH, "breath", 8.0, [0.9, 1.5, 2.1, 2.7], cam); b.stage = 1; await blow(Sangun.WAVE, "wave", 9.0, [0.7, 1.3, 1.9], cam, 2)
		"ice":
			await wait(2.7); b.hold = true; stand(5.0); await wait(0.2); await shot("mail", cam); var hp0 := b.hp; Hit.on(h, b, 1.0, 0); check("the ice holds most of it", hp0 - b.hp > 0.0 and b.armoured(), hp0 - b.hp); var n := 1
			while b.armoured() and n < 60: Hit.on(h, b, 1.0, 0); n += 1; await wait(0.08); if n == 16: await shot("half", cam)
			check("blows take the ice off", not b.armoured(), n); await wait(0.5); check("and he goes down", b.phase == Sangun.DOWN, b.phase); await shot("down", cam); hp0 = b.hp; Hit.on(h, b, 1.0, 0); check("then it hurts", b.hp < hp0, hp0 - b.hp); b.t = 99.0; await wait(0.3); b.regrow = 0.05; await wait(1.4); await shot("grows", cam); await wait(2.0); check("the ice comes back", b.armoured() and b.rig._ice.IceTop > 0.9, b.mail); h.swap("danhwi", true); await wait(0.3); n = 0
			while b.armoured() and n < 60: Hit.on(h, b, 1.0, 1); n += 1; await wait(0.05)
			check("fire does it twice as fast", n < 20, n); b.hp = b.hp_max * 0.57; b.t = 99.0; await wait(0.2); Hit.on(h, b, 0.2, 0); await wait(0.1); check("the second part begins", b.stage == 1 and b.phase == Sangun.RAGE, b.phase); await wait(1.2); await shot("rage", cam); await wait(1.3); await shot("rage2", cam)
		"stalk":
			await wait(2.7); b.hold = true; b.stage = 1; stand(8.0); b.left = 0; b._go2(Sangun.STALK); await wait(0.45); await shot("fades", cam); while b._did < 3: await frame()
			await wait(0.75); var d := b.start_ - h.global_position; look_to(d, 0.05, 30.0); await shot("eyes", Vector3(0.9, 2.2, 3.0)); var hp0 := life(); while b._did == 3: await frame()
			await wait(0.28); await shot("leaps", cam); while b.phase == Sangun.STALK: await frame()
			check("who stands in his way is hit", life() < hp0, hp0 - life()); await wait(1.2); var f: Hearth = b.hearths[0]; f.use(h); await wait(0.6); check("a brazier burns", f.lit and Frost.on.near_fire(f.global_position)); h.revive_all(); h._inv = 0.0
			d = (c - f.global_position).normalized(); h.teleport(f.global_position + d * 5.5, 0.0); G.rig.snap_to(h.global_position, 0.0); b.left = 0; b._go2(Sangun.STALK); while b._did < 4 and b.phase == Sangun.STALK: await frame()
			hp0 = life(); await wait(0.12); await shot("towards", Vector3(6.0, 3.0, 2.0)); while b.phase == Sangun.STALK: await frame()
			check("the fire trips him", b.phase == Sangun.DOWN and not b.armoured() and not f.lit, "%d %s" % [b.phase, f.lit]); check("before he reaches the hero", life() >= hp0, hp0 - life()); await wait(0.25); await shot("burnt", cam); await wait(1.0); await shot("burnt2", cam)
		"end":
			await wait(2.7); b.hold = true; var n := [0]; b.done = func(): n[0] += 1
			stand(5.0); b.stage = 1; b.mail = 0.0; b.hp = b.hp_max * 0.155; Hit.on(h, b, 9.0, 1); Hit.on(h, b, 9.0, 1); await wait(0.5); check("the fight ends before he dies", n[0] == 1 and b.phase == Sangun.HEAVE and b.hp > 0.0, "%d %d" % [n[0], b.phase]); await wait(2.0); await shot("heave", cam)
			for i in 5: b.share(); await wait(0.7); if i in [1, 4]: await shot("share%d" % i, cam)
			check("they carried it with him", b.phase == Sangun.CALM and b.cold < 0.1, b.cold); await wait(1.5); await shot("calm", cam); b.rig.pose = "lie"; b.rig.gaze = h.chest(); await wait(1.5); await shot("lies", Vector3(4.4, 1.8, 2.6)); b.path = [b.c + Vector3(6, 0, 2)]; await wait(1.5); await shot("walks", cam); await wait(3.0); check("he goes where one asks him", b.path.is_empty(), b.path)
			b.remove(); await wait(0.1); b = Foe.spawn("sangun", 1, 24, c, PI); b.still("sit"); h.teleport(c + Vector3(1.6, 0, 3.4), 0.0); b.rig.gaze = h.chest(); await wait(0.6); await shot("sits", Vector3(4.4, 1.8, 2.6)); b.rig.pose = "bow"; await wait(1.0); await shot("bows", Vector3(4.4, 1.8, 2.6)); b.rig.pose = "sleep"; await wait(1.5); await shot("sleeps", Vector3(4.4, 1.8, 2.6))
		"fight":
			await wait(2.7); var t := 0.0; var hp0 := life(); var hurts := 0; var seen := {}; var downs := 0; var was := 0; b.stage = 0; for f in b.hearths: f.light(true)
			while t < 110.0 and is_instance_valid(b) and b.alive():               # run up, strike, use what is ready, change the one in front
				var d := b.global_position - h.global_position; d.y = 0; seen[b.phase] = true; if b.phase == Sangun.DOWN and was != Sangun.DOWN: downs += 1
				was = b.phase; if life() < h.max_hp() * 0.3: h.revive_all()
				mv = toward(d) if d.length() > 3.0 else Vector2.ZERO; btn.atk = d.length() < 3.8 and fmod(t, 0.3) < 0.15; btn.skill = fmod(t, 2.0) < 0.1; btn.burst = fmod(t, 2.0) > 1.9; btn.jump = b.waves.any(func(s: Sangun.Surge) -> bool: return absf(Vector2(h.global_position.x - s.c.x, h.global_position.z - s.c.z).length() - s.r) < 2.2); look_to(d, 0.05, 9.0)
				if fmod(t, 9.0) < 0.02: h.swap(h.team[(h.team.find(h.cur) + 1) % 5])
				if life() < hp0: hurts += 1
				hp0 = life(); await frame(); t += get_process_delta_time()
				if fmod(t, 12.0) < get_process_delta_time(): await shot("f%02d" % int(t / 12.0), Vector3(1.2, 3.0, 6.0))
			mv = Vector2.ZERO; btn.clear(); check("a plain fight gets on", b.hp < b.hp_max * 0.9, "%.0f s, %.0f%% left, %d hurts, %d times down, stage %d, phases %s" % [t, 100.0 * b.hp / b.hp_max, hurts, downs, b.stage, seen.keys()])
