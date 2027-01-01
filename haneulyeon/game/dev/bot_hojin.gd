extends "res://dev/bot.gd"
# the hunter: shots near and far, the claws, the tiger of light.   play=free land=l3 [only=shots|skill|burst]
func run() -> void:
	var h := G.hero; var only := ""
	for a in OS.get_cmdline_user_args(): if a.begins_with("only="): only = a.trim_prefix("only=")
	G.main.calm = 9999.0; G.st.joined = ["danhwi", "mujin", "eunbyeol", "seolha", "yeoul", "hojin"]; var l: Array = ["hani", "danhwi", "mujin", "hojin", "seolha"]; G.st.party = l.duplicate(); h.set_team(l); h.revive_all(); h._swap = 0.0
	h.swap("hojin", true); var o := at(34, 44); h.teleport(o, 0.0); G.rig.snap_to(o, 0.0); G.world.set_hour(10.0); await wait(0.8); await shot("stand")
	var foes: Array[Foe] = []
	for q: Vector2 in [Vector2(0.4, -7.0), Vector2(-2.0, -8.5), Vector2(2.6, -9.2)]: var f := Foe.spawn("brute" if foes.is_empty() else "goblin", 4, 22, at(o.x + q.x, o.z + q.y), PI); f.hp_max *= 30.0; f.hp = f.hp_max; foes.append(f)
	var side := Vector3(2.6, 1.7, 3.4); await wait(0.4)
	if only in ["", "shots"]:
		var hp0 := foes[0].hp; btn.atk = true; await wait(0.10); await shot("shot1p"); await shot("shot1", side); btn.atk = false; await wait(0.05); await shot("shot1b", side); await wait(0.35); check("the ball strikes at a distance", foes[0].hp < hp0, hp0 - foes[0].hp)
		await tap("atk"); await wait(0.5); await tap("atk"); await wait(0.10); await shot("shot3", side); await wait(1.2)
		var s0 := h.stam; btn.atk = true; await wait(0.62); await shot("charged", side); await wait(0.06); await shot("charged_b", side); btn.atk = false; await wait(1.3); check("charged shot costs breath", h.stam < s0 + 1.0, h.stam - s0)
		h.teleport(at(foes[0].global_position.x, foes[0].global_position.z + 1.9), 0.0); await wait(0.3); btn.atk = true; await wait(0.1); btn.atk = false; await wait(0.18); await shot("butt", side); check("close by he uses the butt", h.model.cur == "two1", h.model.cur); await wait(1.5); h.teleport(o, 0.0); await wait(0.3)
	if only in ["", "skill"]:
		h._find_target(); await tap("skill"); await wait(0.06); await shot("claw1", side); await wait(0.06); await shot("claw2", side); await wait(0.10); await shot("claw3p"); await shot("claw3", side); await wait(0.2); await shot("claw4", side); check("marked", foes[0].st.has("mark"), foes[0].st); await wait(1.4); h.teleport(o, 0.0); await wait(0.3)
	if only in ["", "burst"]:
		h.energy["hojin"] = 65.0; h.bcd["hojin"] = 0.0; var hp0 := foes[0].hp; await tap("burst"); var far := Vector3(7.5, 2.8, 3.0); var seen := [0.60, 0.84, 1.05, 1.35, 1.6, 1.85, 2.1, 2.5]; var t := 0.08
		for i in seen.size():
			while t < seen[i]: await get_tree().process_frame; t += get_process_delta_time()
			await shot("tiger%02d" % i, far if i % 2 == 0 else Vector3.INF)
		await wait(1.5); check("the tiger bites", foes[0].hp < hp0 - 100.0, hp0 - foes[0].hp); check("nothing left behind", Swell.live.is_empty(), Swell.live.size())
