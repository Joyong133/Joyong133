extends "res://dev/bot_tale3.gd"
# the hand-laid scenes of the third tale one after another, a picture for every new place of the viewer.   play=new land=l3 from=main:4 only=_gate,_grave [every=1: one for every line]   best with FPS=12
func run() -> void:
	await wait(1.0); var tk: Talk = G.main.talk; var t: Story = G.quest.story; tk.auto = false; var l := []; var all := false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("only="): l = a.trim_prefix("only=").split(",")
		if a == "every=1": all = true
	for s: String in l:
		while t._busy or G.paused: await frame()
		G.world.set_hour(13.0); var over := [false]; print("== ", s); _go(t, s, over); var n := 0; var last := Vector3.INF; var was := ""; var still := 0.0
		while not over[0]:
			await frame(); still += get_process_delta_time(); var e := G.rig.cam.global_position; var words: bool = tk._full != "" and tk._a > 0.95 and tk._n >= tk._full.length() and tk._want > 0.5
			if G.rig._fk < 0.04 and e.distance_to(last) > 0.3 and (words or tk._want < 0.5 and still > 0.9) or all and words and tk._full != was:
				last = e; was = tk._full; n += 1
				if n == 1: print("   cast ", ", ".join(tk.cast.keys().map(func(k): return "%s %s" % [k, str(tk.cast[k].global_position.snapped(Vector3.ONE * 0.1)) if is_instance_valid(tk.cast[k]) else "-"])))
				await shot("%s_%02d" % [s.trim_prefix("_"), n])
			if G.rig._fk > 0.1: still = 0.0
			if words: tk._done()
		await wait(0.3)
	check("scenes", true)

func _go(t: Story, s: String, over: Array) -> void:
	var tk: Talk = G.main.talk
	match s:
		"_edge": var w := Node3D.new(); G.main.places.add_child(w); w.global_position = Vector3(81.5, 27.9, 279.5); G.hero.teleport(at(87.6, 266.8), 0.0); await t._edge(w)
		"_tiger_child": t._people(11); await t._tiger_child()
		"_ending": t._people(28); var b: Sangun = Foe.spawn("sangun", 3, 24, t.court(), PI); G.main.boss = b; b.mail = 30.0; b._heavy(); G.hero.teleport(t.down(t.court() + Vector3(0, 0, 8)), 0.0); await wait(0.5); await t._ending(); await t._over()
		"_before_boss": G.hero.teleport(t.down(t.court() + Vector3(0, 0, 14)), 0.0); await t._before_boss(); if is_instance_valid(G.main.boss): (G.main.boss as Foe).remove(); G.main.boss = null
		"_den", "_voices": G.hero.teleport(t.down(t.spot("den") + Vector3(0, 0, 7)), 0.0); await t.call(s)
		"_grave": Clue.put(t.down(t.spot("grave") + Vector3(-0.42, 0, -1.47)), "무덤 앞에 놓인 것", Callable(), "pheasant", 1.0, 1.28).on = false; await t._grave()
		"_opens": await t._opens(); G.paused = false
		"_elder", "_feast", "_farewell":
			t._people(28); await t.begin("", 0.3); var k: Sangun = Foe.spawn("sangun", 3, 24, t.court(), PI); G.main.boss = k; G.main.scene_foe = k; tk.cast = {hani = G.hero.model}; tk.mouths["산군"] = func(x: float): k.rig.voice = x
			if s == "_elder": for n: String in G.st.party + ["hojin"]: if n != "hani" and not tk.cast.has(n): tk.add(n, t.court() + Vector3(0, 0, 6), t.court())
			await t.call(s, tk) if s != "_elder" else await t._elder(tk, k); t._busy = false; G.paused = false
		"_gate": G.hero.teleport(t.spot("gate") + Vector3(-5, 0.2, 5), 0.0); await t._gate()
		_: await t.call(s)
	over[0] = true
