extends "res://dev/bot.gd"
# pictures of strikes, skills and bursts.   -- bot=bot_fx play=free who=hani,mujin only=combo,skill,burst,react hour=10
func arg(k: String, d: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with(k + "="): return a.trim_prefix(k + "=")
	return d
func foes(n: int) -> void:
	for f in G.foes.duplicate(): f.queue_free()
	G.foes.clear(); await frame()
	for i in n:
		var f := Foe.spawn(["brute", "goblin", "goblin", "mask"][i % 4], [0, 3, 1, 2][i % 4], 6, at(-20 + [0.0, 2.6, -2.6, 0.8][i % 4], 76.6 - [0.0, 0.8, 0.6, 3.0][i % 4]), PI); f.hp_max = 90000.0; f.hp = f.hp_max; f.st["stun"] = 900.0
	await wait(0.2)
func home() -> void:
	var h := G.hero; h.teleport(at(-20, 80), 0.0); h._mv = {}; h._step = 0; h._step_t = 0.0; h.stam = h.stam_max; h.target = null; G.rig.snap_to(h.global_position, 0.0); await wait(0.3)
func series(n: String, times: Array) -> void:
	var t := 0.0
	for i in times.size():
		while t < times[i]: await frame(); t += get_process_delta_time()
		await shot("%s_%d" % [n, i], Vector3(2.5, 1.7, 4.2) if not "burst" in n else Vector3(3.6, 2.4, 6.4), 58.0)
func run() -> void:
	var h := G.hero; h.set_team(Array(arg("who", "hani,danhwi,mujin,eunbyeol,seolha").split(","))); G.st.lvl = 5; h.revive_all(); G.main.calm = 9999.0; G.world.set_hour(float(arg("hour", "10"))); G.hud.visible = false; G.opt.view = "third"
	var only := arg("only", "combo,skill,burst").split(",")
	for n: String in arg("who", "hani,danhwi,mujin,eunbyeol,seolha").split(","):
		h._swap = 0.0; h.swap(n, true); await wait(0.8)
		if "combo" in only:
			await foes(1); await home(); btn["atk"] = false; var w := h.info(); var c0 := Time.get_ticks_msec()
			for k in 2:
				var want: int = [2, w.combo.size()][k]; var t := 0.0
				while h._step < want and t < 5.0: await tap("atk", 0.06); await wait(0.08); t += 0.15
				var mv_: Dictionary = h._mv; var at_: float = mv_.fx[0][0] / 1.0 if mv_.get("fx", []).size() else 0.25
				while h._mv == mv_ and h.model.time() < at_ + 0.12 and h.state == Hero.ATTACK: await frame()
				await shot("%s_combo_%d" % [n, k], Vector3(0.9, 2.2, 3.9), 62.0)
			await wait(1.6)
		if "skill" in only: await foes(3); await home(); h.cd[n] = 0.0; tap("skill"); await series(n + "_skill", [0.35, 0.62, 0.95]); await wait(1.5)
		if "warn" in only:
			await foes(4); await home(); Fx.warn(at(-20, 79), 3.6, 1.2); Fx.warn(at(-24, 84), 2.2, 1.0); await wait(0.6); await shot(n + "_warn_0", Vector3(0.9, 2.4, 4.4), 62.0)
			for f in G.foes: f.st.clear(); f.set("hp", f.hp_max)
			for k in 3:
				var t := 0.0; var s0 := Shot.live.size()
				while t < 6.0 and Shot.live.size() <= s0: await frame(); t += get_process_delta_time()
				await wait(0.25 + 0.1 * k); await shot("%s_warn_%d" % [n, k + 1], Vector3(1.2, 2.2, 4.6), 62.0)
		if "burst" in only: await foes(4); await home(); h.energy[n] = 100.0; h.bcd[n] = 0.0; tap("burst"); await series(n + "_burst", [0.7, 1.35, 1.75, 2.4]); await wait(3.0)
		if "throw" in only:
			await foes(3); await home(); btn["atk"] = true; await wait(0.95); btn["atk"] = false; await series(n + "_throw", [0.05, 0.28, 0.5, 0.75])
		if "front" in only:          # the burst seen from where it goes
			await foes(0); await home(); h.energy[n] = 100.0; h.bcd[n] = 0.0; tap("burst"); var t := 0.0
			while t < 1.6: await frame(); t += get_process_delta_time()
			for q: Array in [[Vector3(3.5, 1.8, 8.5), 0], [Vector3(-7.0, 2.2, 1.0), 1]]:
				var o: Vector3 = Swell.live[0].global_position; var cam := Camera3D.new(); G.main.add_child(cam); cam.position = o + Vector3(q[0].x, q[0].y, -q[0].z); cam.look_at(o + Vector3(0, 1.6, 0)); cam.fov = 60.0; G.rig.free = true; G.rig.cam.global_transform = cam.global_transform; cam.queue_free()
				await shot("%s_front_%d" % [n, q[1]], Vector3.INF); G.rig.free = false
