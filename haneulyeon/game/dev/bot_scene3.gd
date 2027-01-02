extends "res://dev/bot_tale3.gd"
# the hand-laid scenes of the third tale one after another, a picture for every new place of the viewer.   play=new land=l3 from=main:4 only=_gate,_grave [every=1: one for every line]   best with FPS=12
func run() -> void:
	await wait(1.0); var tk: Talk = G.main.talk; var t: Story = G.quest.story; tk.auto = false; var l := []; var all := false; var beat := 0.0; var tick := 0.0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("only="): l = a.trim_prefix("only=").split(",")
		if a == "every=1": all = true
		if a.begins_with("beat="): beat = float(a.trim_prefix("beat="))             # a picture every so many seconds while nobody speaks
	for s: String in l:
		while t._busy or G.paused: await frame()
		G.ctl.set_raw("act", false); _film = true; G.world.set_hour(13.0); var over := [false]; print("== ", s); _go(t, s, over); var n := 0; var last := Vector3.INF; var was := ""; var still := 0.0
		while not over[0]:
			await frame(); still += get_process_delta_time(); var e := G.rig.cam.global_position; tick += get_process_delta_time(); var words: bool = tk._full != "" and tk._a > 0.95 and tk._n >= tk._full.length() and tk._want > 0.5
			if G.rig._fk < 0.04 and e.distance_to(last) > 0.3 and (words or tk._want < 0.5 and still > 0.9) or all and words and tk._full != was or beat > 0.0 and tick > beat and tk._want < 0.5 and G.rig._fk < 0.04:
				last = e; was = tk._full; n += 1; tick = 0.0
				if n == 1: print("   cast ", ", ".join(tk.cast.keys().map(func(k): return "%s %s" % [k, str(tk.cast[k].global_position.snapped(Vector3.ONE * 0.1)) if is_instance_valid(tk.cast[k]) else "-"])))
				await shot("%s_%02d" % [s.trim_prefix("_"), n])
				if "foes=1" in OS.get_cmdline_user_args(): print("      ", ", ".join(G.foes.map(func(f): return "%s %s %s rest %s" % [f.kind, f.global_position.snapped(Vector3.ONE * 0.1), f.rig.pose if f is Sangun else "", f.rest if f is Sangun else ""])))
			if G.rig._fk > 0.1: still = 0.0
			if words: tk._done()
		_film = false; await wait(0.3)
	check("scenes", true)

var _film := false
func drive(dt: float) -> void:
	## only looks on while a scene is filmed; between two scenes it helps the tale along
	clock += dt; frames += 1; mv = Vector2.ZERO
	if _film: btn.clear()
	elif G.main.talk.open: G.ctl.set_raw("act", fmod(clock, 0.4) < 0.1)

func _go(t: Story, s: String, over: Array) -> void:
	var tk: Talk = G.main.talk
	match s:
		"_edge": var w := Node3D.new(); G.main.places.add_child(w); w.global_position = Vector3(81.5, 27.9, 279.5); G.hero.teleport(at(87.6, 266.8), 0.0); await t._edge(w)
		"_tiger_child": t._people(11); await t._tiger_child()
		"_ending": t._people(28); var b: Sangun = Foe.spawn("sangun", 3, 24, t.court(), PI); G.main.boss = b; b.mail = 30.0; b._heavy(); G.hero.teleport(t.down(t.court() + Vector3(0, 0, 8)), 0.0); await wait(0.5); await t._ending(); await t._eve()
		"_before_boss": G.hero.teleport(t.down(t.court() + Vector3(0, 0, 14)), 0.0); await t._before_boss(); if is_instance_valid(G.main.boss): (G.main.boss as Foe).remove(); G.main.boss = null
		"_den", "_voices": G.hero.teleport(t.down(t.spot("den") + Vector3(0, 0, 7)), 0.0); await t.call(s)
		"_grave": Clue.put(t.down(t.spot("grave") + Vector3(-0.42, 0, -1.47)), "무덤 앞에 놓인 것", Callable(), "pheasant", 1.0, 1.28).on = false; await t._grave()
		"_opens": await t._opens(); G.paused = false
		"_dawn", "_share", "_rise", "_home", "_farewell":
			t._people(30); t._after(); G.hero.teleport(t.down(t.court() + Vector3(0, 0, 14)), 0.0); await wait(0.3); await t.begin()
			if s == "_dawn": t._set_dawn(); await t._three_winds(); await t._meet_him()
			elif s != "_farewell":
				t._set_dawn(); for n in ["sobyeol", "yeongdeung"]: t.bring(n, t._c + Vector3(-3, 0, 5), t._c)
				t._sun.visible = true; Reach.of(t._m)._k = 1.0
				for i in 3: var w := WindThread.new(); G.main.places.add_child(w); w.k = 1.0; w.set_up(t._knot.global_position, t._knot.global_position + t.THREADS[i][1], t.THREADS[i][2], 0.006, 1.0, 5.0 if i < 2 else 0.0); t._lines.append(w)
				if s == "_rise":
					t._ring_up(t._c + Vector3(-1.6, 0, 4.4)); t._sun.calm = 1.0; t._sun.heat = 0.0; t._sun.mood = 1.0
					for m in tk.cast.values(): Reach.of(m).want = 1.0; Reach.of(m)._k = 1.0
				elif s == "_home": G.world.morning_star(1.0); t._sun.visible = false
				await t.call(s); t._clear_dawn()
			else: await t._farewell()
		"_elder", "_feast":
			t._people(28); await t.begin("", 0.3); var k: Sangun = Foe.spawn("sangun", 3, 24, t.court(), PI); G.main.boss = k; G.main.scene_foe = k; tk.cast = {hani = G.hero.model}; tk.mouths["산군"] = func(x: float): k.rig.voice = x
			if s == "_elder": for n: String in G.st.party + ["hojin"]: if n != "hani" and not tk.cast.has(n): tk.add(n, t.court() + Vector3(0, 0, 6), t.court())
			await t.call(s, tk) if s != "_elder" else await t._elder(tk, k); t._busy = false; G.paused = false
		"_gate": G.hero.teleport(t.spot("gate") + Vector3(-5, 0.2, 5), 0.0); await t._gate()
		_: await t.call(s)
	over[0] = true
