extends "res://dev/bot.gd"
# the thing with the borrowed voices: every blow, the borrowed faces, the flight and the end.   play=free land=l3 only=a|b|lure|end
var b: Jangsan
func life() -> float: return G.hero.hp[G.hero.cur]

func stand(d: float) -> void: var h := G.hero; h.teleport(at(b.global_position.x + sin(b.face) * -d, b.global_position.z - cos(b.face) * d), atan2(sin(b.face), cos(b.face))); h._inv = 0.0; h.revive_all(); G.rig.snap_to(h.global_position, h.face)

func blow(p: int, n: String, d: float, times: Array, cam: Vector3, left := 0) -> void:
	b.hold = true; b.left = left; b._go2(Jangsan.PROWL); b.global_position = at(b.c.x, b.c.z - 3.0); b._face(PI); stand(d); await wait(0.3); b._face(PI); stand(d); var hp0 := life(); b._go2(p); var t := 0.0
	for j in times.size():
		while t < times[j]: await get_tree().process_frame; t += get_process_delta_time()
		await shot("%s_%d" % [n, j], cam)
	while b.phase == p and t < 7.0: await get_tree().process_frame; t += get_process_delta_time()
	check(n + " lands on someone who stands still", life() < hp0, "%.0f of %.0f in %.1f s" % [hp0 - life(), G.hero.max_hp(), t])

func run() -> void:
	var h := G.hero; var only := "a"
	for a in OS.get_cmdline_user_args(): if a.begins_with("only="): only = a.trim_prefix("only=")
	G.main.calm = 9999.0; G.st.joined = ["danhwi", "mujin", "eunbyeol", "seolha", "yeoul", "hojin"]; var l: Array = ["hani", "danhwi", "mujin", "hojin", "seolha"]; G.st.party = l.duplicate(); h.set_team(l); h.revive_all(); h._swap = 0.0; G.world.set_hour(16.0)
	var q: Array = G.world.marks.spot.den; var c := at(q[0], q[2]); h.teleport(c + Vector3(0, 0, 6), 0.0); G.rig.snap_to(h.global_position, 0.0); await wait(0.5); b = Foe.spawn("jangsan", 3, 22, c, PI); b.room = 11.0; G.hud.boss_show(b, "장산범 · 목소리를 훔치는 것"); var cam := Vector3(4.4, 1.9, 1.6)
	match only:
		"a":
			await wait(0.9); await shot("come"); await wait(1.6)
			await blow(Jangsan.SWIPE, "swipe", 2.6, [0.3, 0.52, 0.62, 0.95, 1.1], cam, 1); await blow(Jangsan.POUNCE, "pounce", 6.0, [0.5, 0.75, 0.95, 1.12], cam); await blow(Jangsan.WHIRL, "whirl", 3.6, [0.7, 1.2, 1.9, 3.3], cam)
		"b":
			await wait(2.4); await blow(Jangsan.SPEARS, "spears", 5.5, [0.8, 1.05, 1.25, 1.45], cam); await blow(Jangsan.WAIL, "wail", 5.0, [0.9, 1.2, 1.6], cam); b.stage = 1; await blow(Jangsan.SPEARS, "spears2", 5.5, [1.25, 2.3, 2.75], cam)
		"lure":
			await wait(2.4); b.hold = true; stand(5.0); b._go2(Jangsan.LURE); await wait(0.4); await shot("mist", cam); await wait(1.6); h.teleport(c, 0.0); var f0: Jangsan.Figure; var fake: Jangsan.Figure; await wait(1.0)
			check("faces one knows", b.figures.size() == 3, b.figures.size())
			for f in b.figures:
				if f.real: f0 = f
				else: fake = f
			check("one of them is the beast", f0 != null and fake != null)
			if f0:
				for f: Jangsan.Figure in [f0, fake]: var d := f.global_position - c; h.teleport(c + d.normalized() * (d.length() - 3.2), atan2(-d.x, -d.z)); G.rig.snap_to(h.global_position, h.face); await wait(0.5); await shot("true" if f.real else "false", Vector3(1.9, 1.9, 1.2))
				h.teleport(c, 0.0); await wait(0.3); await shot("all", Vector3(0.1, 9.5, 7.5)); var hp0 := life(); h.teleport(fake.global_position + Vector3(0, 0, 1.6), 0.0); await wait(0.1); Hit.on(h, fake, 1.0, 0); await wait(0.15); await shot("false_hit", cam); check("a wrong guess hurts", life() < hp0, hp0 - life()); check("and leaves the others", b.figures.size() == 2 and b.phase == Jangsan.LURE, b.figures.size())
				h.teleport(f0.global_position + Vector3(0, 0, 1.8), 0.0); await wait(0.1); Hit.on(h, f0, 1.0, 0); await wait(0.25); await shot("caught", cam); check("the right one lies open", b.phase == Jangsan.DOWN and b.figures.is_empty(), b.phase); await wait(1.2); await shot("down", cam); hp0 = b.hp; Hit.on(h, b, 1.0, 0); check("and can be struck", b.hp < hp0, hp0 - b.hp)
		"end":
			await wait(2.4); b.hold = true; b.flee_at = 0.6; var n := [0]; b.done = func(): n[0] += 1
			while b.phase != Jangsan.FLEE and n[0] == 0: Hit.on(h, b, 6.0, 1); await wait(0.05)
			await wait(0.4); await shot("flee", cam); check("it gets away the first time", n[0] == 1 and absf(b.hp / b.hp_max - 0.6) < 0.01, b.hp / b.hp_max); await wait(1.6); check("gone", G.foes.is_empty(), G.foes.size())
			b = Foe.spawn("jangsan", 3, 22, c, PI); b.room = 11.0; b.done = func(): n[0] += 1
			await wait(2.3); var t := 0.0; var hp0 := life(); var hurts := 0; h.teleport(c + Vector3(0, 0, 5), 0.0); var seen := {}
			while t < 75.0 and b and is_instance_valid(b) and b.alive():          # a plain fight: run up, strike, step aside now and then
				var d := b.global_position - h.global_position; seen[b.phase] = true; h.revive_all() if life() < h.max_hp() * 0.3 else null
				if b.phase == Jangsan.LURE and b.figures.size() and b._did == 2: for f in b.figures: if f.real: d = f.global_position - h.global_position
				d.y = 0; mv = toward(d) if d.length() > 2.0 else Vector2.ZERO; btn.atk = d.length() < 2.6 and fmod(t, 0.3) < 0.15; btn.skill = fmod(t, 2.0) < 0.1; btn.burst = fmod(t, 2.0) > 1.9; look_to(d, 0.03, 9.0); hurts += 1 if life() < hp0 else 0
				hp0 = life(); await frame(); t += get_process_delta_time()
			mv = Vector2.ZERO; btn.clear(); check("a plain fight gets on", not is_instance_valid(b) or b.hp < b.hp_max * 0.75, "%.0f s, %.0f%% left, %d hurts, phases %s" % [t, 100.0 * b.hp / b.hp_max if is_instance_valid(b) else 0.0, hurts, seen.keys()])
			if is_instance_valid(b) and b.alive(): b.hp = 5.0; b._fall(5.0); Hit.on(h, b, 5.0, 1)
			await wait(0.9); await shot("beaten", cam); await wait(1.0); await shot("beaten2", cam); await wait(2.5); check("it ends", n[0] == 2 and G.foes.is_empty(), "%d %d" % [n[0], G.foes.size()])
