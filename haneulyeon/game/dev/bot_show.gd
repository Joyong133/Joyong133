extends "res://dev/bot.gd"
# pictures for the readme: only=party,view,fight,burst,glide,boss,talk,night,maple,lake   run at 1600x900; in the second land (land=l2): six,isle2,port,yeoul,camellia,boss2,menu; in the third (land=l3): seven,isle3,village3,hojin,sled,boss3,lair
func run() -> void:
	var only: Array = ["party", "view", "fight", "glide", "boss", "talk", "night", "maple", "lake"]
	for a in OS.get_cmdline_user_args(): if a.begins_with("only="): only = Array(a.trim_prefix("only=").split(","))
	G.main.calm = 9999.0; var h := G.hero; h.set_team(Roster.ORDER)
	for k: String in only: await call("pic_" + k); print("done ", k)

func bare(yes: bool) -> void:
	## without the instruments
	G.hud.visible = not yes

func cam(n: String, p: Vector3, to: Vector3, fov: float) -> void:
	G.rig.free = true; var c := G.rig.cam; var of := c.fov; c.global_position = p; c.look_at(to); c.fov = fov; await wait(0.1); await shot(n)
	c.fov = of; c.transform = Transform3D(Basis(), G.rig._base); G.rig.free = false

func pic_party() -> void:
	var h := G.hero; bare(true); G.world.set_hour(8.8); var o := at(-46, 40); h._swap = 0.0; h.swap("hani", true)
	var f := (Vector3(0, 0, 0) - o); f.y = 0; f = f.normalized(); var s := Vector3(-f.z, 0, f.x); h.teleport(o + f * 0.3, atan2(-f.x, -f.z)); await wait(0.3)
	var clips := {hani = "idle_sword", mujin = "idle", danhwi = "idle_pole", seolha = "idle_b", eunbyeol = "idle"}; var place := {hani = [0.0, 0.35], mujin = [-1.15, -0.1], danhwi = [1.1, -0.15], seolha = [-2.1, 0.12], eunbyeol = [2.0, 0.2]}
	h.model.express("smile", 0.7)
	for n: String in Roster.ORDER:
		if n == "hani": continue
		var m: CharModel = h.models[n] if h.models.has(n) else h._model(n)
		var p: Vector3 = o + s * place[n][0] + f * place[n][1]; p.y = G.world.height(p.x, p.z); m.visible = true; m.top_level = true; m.global_transform = Transform3D(Basis(Vector3.UP, atan2(-f.x, -f.z) + float(place[n][0]) * 0.10).scaled(Vector3.ONE * Roster.WHO[n].scale), p); m.play(clips[n], 0.0); m.set_shadow(p, Vector3(G.world.height(p.x - 0.4, p.z) - G.world.height(p.x + 0.4, p.z), 0.8, G.world.height(p.x, p.z - 0.4) - G.world.height(p.x, p.z + 0.4)).normalized()); m.express("smile" if n != "danhwi" else "joy", 0.6); Gear.draw(m, n in ["danhwi", "eunbyeol", "mujin"])
	await wait(1.4); var c := o + f * 5.4 + Vector3(0, 1.25, 0); c.y = maxf(c.y, G.world.height(c.x, c.z) + 0.6); await cam("party", c, o + Vector3(0, 1.05, 0), 38.0)
	for n: String in Roster.ORDER: var m: CharModel = h.models[n]; m.top_level = false; m.visible = n == h.cur; m.position = Vector3.ZERO; m.rotation = Vector3.ZERO
	bare(false)

func stand_at(x: float, z: float, tx: float, tz: float, hour: float, who := "hani") -> void:
	var h := G.hero; h._swap = 0.0
	if h.cur != who: h.swap(who, true)
	var p := at(x, z); var d := Vector3(tx - x, 0, tz - z); h.teleport(p, atan2(-d.x, -d.z)); G.world.set_hour(hour); G.rig.snap_to(h.global_position, h.face); h.energy[who] = 999.0; h.hp[who] = h.max_hp(); await wait(1.4)

func pic_view() -> void: await stand_at(-50, 34, 0, 4, 8.6); await shot("view")
func pic_maple() -> void: await stand_at(-6, 205, -20, 180, 15.5, "danhwi"); mv = Vector2(0, 1); await wait(1.1); await shot("maple"); mv = Vector2.ZERO; await wait(0.4)
func pic_lake() -> void: await stand_at(99, -219, 80, -233, 6.9, "seolha"); await shot("lake")
func pic_night() -> void: await stand_at(-13, -3, 12, 12, 21.0, "hani"); await shot("night")
func pic_talk() -> void:
	var tk: Talk = G.main.talk; var n: Npc = Npc.by.halmae; G.hero.teleport(n.global_position + Vector3(0, 0.2, 2.0), 0.0); G.world.set_hour(9.4); tk.stage(n); await wait(1.4); tk.line("halmae", "바람이 너를 데려왔구나. 잘 왔다, 얘야.", "joy"); await wait(1.2); await shot("talk"); tk._go.emit(); await wait(0.3); tk.close(); await wait(1.0)

func pic_glide() -> void:
	var h := G.hero; h._swap = 0.0; h.swap("hani", true); G.world.set_hour(9.6); h.teleport(Vector3(-96, 124, -140), 0.0); G.rig.snap_to(h.global_position, PI); await wait(0.1); h.global_position.y += 3.0; h._state(Hero.AIR); h.velocity.y = -4.0; await wait(0.1); await tap("jump"); mv = Vector2(0, 1); await wait(2.5); await shot("glide"); bare(true); await shot("glide_side", Vector3(3.0, 0.4, -4.4), 52.0); bare(false); mv = Vector2.ZERO

func pic_fight() -> void:
	var h := G.hero; await stand_at(-20, 80, -20, 60, 10.2, "danhwi")
	for i in 4: Foe.spawn(["goblin", "goblin", "mask", "general"][i], [0, 3, 1, 2][i], 3, at(-24 + i * 2.6, 75.5 - (i % 2)), PI)
	G.main.calm = 0.0; await wait(1.5); await tap("atk", 0.12); await wait(0.2); await shot("fight"); h.energy[h.cur] = 999.0; await wait(0.4); await tap("burst", 0.1); await wait(1.0); await shot("burst"); G.main.calm = 9999.0
	for f in G.foes.duplicate(): f.queue_free()
	G.foes.clear(); await wait(1.0)

func pic_boss() -> void:
	var h := G.hero; var a: Array = G.world.marks.spot.altar; var c := Vector3(a[0], a[1], a[2]); G.world.set_hour(18.0); h._swap = 0.0; h.swap("seolha", true); G.st.lvl = 9; h.revive_all(); h.teleport(c + Vector3(0, 0.1, 10), 0.0); G.rig.snap_to(h.global_position, 0.0); G.main.calm = 0.0; await wait(0.4)
	var b: Imugi = Foe.spawn("imugi", 4, 9, c, 0.0); b.done = func(): pass
	await wait(5.6)
	for q in [[Imugi.REAR, 0.7], [Imugi.BREATH, 1.6]]:
		b._go2(q[0]); var t := 0.0; h.hp[h.cur] = h.max_hp()
		while t < q[1]: look_to(b.pos - h.global_position, get_process_delta_time()); await frame(); t += get_process_delta_time()
		await shot("boss%d" % q[0])

# ------------------------------------------------------------------ the second land
func crew() -> void:
	var l: Array = ["hani", "danhwi", "mujin", "eunbyeol", "yeoul"]; G.st.joined = {l1 = ["danhwi", "mujin", "eunbyeol", "seolha"], l2 = ["yeoul"]}; G.st.party = ["hani", "danhwi", "mujin", "eunbyeol", "seolha", "yeoul"]; G.hero.set_team(l); G.hero.revive_all()

func pic_six() -> void:
	## all six on the beach, the mountain of fire behind them
	crew(); var h := G.hero; h.set_team(G.st.party.duplicate()); bare(true); G.world.set_hour(9.2); var o := at(-47, 66); h._swap = 0.0; h.swap("hani", true)
	var f := o - Vector3(8, 0, -150); f.y = 0; f = f.normalized(); var s := Vector3(-f.z, 0, f.x); h.teleport(o + f * 0.35, atan2(-f.x, -f.z)); await wait(0.3); h.model.express("smile", 0.7)
	var clips := {mujin = "idle", danhwi = "idle_pole", seolha = "idle_b", eunbyeol = "wave", yeoul = "cheer"}; var place := {mujin = [-1.0, -0.25], danhwi = [1.05, -0.2], seolha = [-1.95, 0.15], eunbyeol = [1.95, 0.25], yeoul = [-2.9, -0.15]}
	for n: String in clips:
		var m: CharModel = h.models[n] if h.models.has(n) else h._model(n); var p: Vector3 = o + s * place[n][0] + f * place[n][1]; p.y = G.world.height(p.x, p.z); m.visible = true; m.top_level = true
		m.process_mode = Node.PROCESS_MODE_INHERIT; m.global_transform = Transform3D(Basis(Vector3.UP, atan2(-f.x, -f.z) + float(place[n][0]) * 0.09).scaled(Vector3.ONE * Roster.WHO[n].scale), p); m.play(clips[n], 0.0); m.set_shadow(p, G.world.normal(p.x, p.z), 1.0); m.express("joy" if n in ["eunbyeol", "yeoul"] else "smile", 0.7)
	await wait(0.9); var c := o + f * 6.3 + s * -0.45 + Vector3(0, 0.95, 0); await cam("party", c, o + s * -0.45 + Vector3(0, 1.62, 0), 42.0)
	for n: String in clips: var m: CharModel = h.models[n]; m.top_level = false; m.visible = false; m.position = Vector3.ZERO; m.rotation = Vector3.ZERO
	bare(false); crew()
func pic_isle2() -> void: crew(); await stand_at(-64, 92, 8, -150, 9.0, "hani"); await shot("isle2")
func pic_port() -> void: crew(); await stand_at(-112, 50, -66, 34, 19.2, "hani"); mv = Vector2(0, 1); await wait(0.9); await shot("port"); mv = Vector2.ZERO
func pic_camellia() -> void: crew(); await stand_at(-176, -84, -205, -110, 11.0, "hani"); mv = Vector2(0, 1); await wait(1.0); await shot("camellia"); mv = Vector2.ZERO
func pic_yeoul() -> void:
	crew(); await stand_at(-54, 60, -40, 40, 10.0, "yeoul"); var h := G.hero
	for i in 3: Foe.spawn("crab", 4, 12, at(-51.0 + i * 3.0, 53.0 - (i % 2) * 2.0), PI)
	G.main.calm = 0.0; await wait(0.8); h.energy.yeoul = 999.0; await tap("burst", 0.1); await wait(0.95); await shot("yeoul"); await wait(0.25); await shot("yeoul_b"); G.main.calm = 9999.0
	for f in G.foes.duplicate(): f.queue_free()
	G.foes.clear(); await wait(0.5)
func pic_menu() -> void: crew(); var m: Menu = G.main.menu; G.world.set_hour(10.0); m.who = "yeoul"; m.toggle(true, 2); await wait(1.8); await shot("menu"); m.toggle(false); await wait(0.8)
func pic_boss2() -> void:
	crew(); var h := G.hero; G.land.crater(1); G.world.set_hour(17.0); G.st.lvl = 14; h.revive_all(); var a: Array = G.world.marks.spot.crater; var c := Vector3(a[0], a[1], a[2]); h._swap = 0.0; h.swap("seolha", true); h.teleport(c + Vector3(3, 0.1, 13), 0.0); G.rig.snap_to(h.global_position, 0.0)
	var b: Harubang = null
	for f: Foe in G.foes: if f is Harubang: b = f
	if b == null: b = Foe.spawn("harubang", 1, 14, c, 0.0)
	G.main.calm = 0.0; await wait(5.0)
	for q in [[Harubang.BREATH, 1.7], [Harubang.PALM, 1.0], [Harubang.SWEEP, 1.1]]:
		b._go2(q[0]); var t := 0.0; h.hp[h.cur] = h.max_hp()
		while t < q[1]: look_to(c + Vector3(0, 0, -14) - h.global_position, get_process_delta_time()); await frame(); t += get_process_delta_time()
		await shot("boss2_%d" % q[0])

# ------------------------------------------------------------------ the third land
func crew3(sky := 0.0) -> void:
	G.st.joined = {l1 = ["danhwi", "mujin", "eunbyeol", "seolha"], l2 = ["yeoul"], l3 = ["hojin"]}; G.st.party = ["hani", "danhwi", "mujin", "eunbyeol", "seolha", "yeoul", "hojin"]; G.hero.set_team(["hani", "danhwi", "mujin", "hojin", "seolha"]); G.hero.revive_all(); G.world.aurora = sky
	if Frost.on: Frost.on.weather(0.0, true)
func pic_seven() -> void:
	## all seven on the ice, the white mountain behind them
	crew3(); var h := G.hero; h.set_team(G.st.party.duplicate()); bare(true); G.world.set_hour(9.6); var o := at(14, 52); h._swap = 0.0; h.swap("hani", true)
	var f := o - Vector3(-14, 0, -170); f.y = 0; f = f.normalized(); var s := Vector3(-f.z, 0, f.x); h.teleport(o + f * 0.35, atan2(-f.x, -f.z)); await wait(0.3); h.model.express("smile", 0.7)
	var clips := {mujin = "idle", danhwi = "idle_pole", seolha = "idle_b", eunbyeol = "wave", yeoul = "cheer", hojin = "idle_arms"}; var place := {mujin = [-1.0, -0.25], danhwi = [1.05, -0.2], seolha = [-1.95, 0.15], eunbyeol = [1.95, 0.25], yeoul = [-2.9, -0.15], hojin = [2.95, -0.2]}
	for n: String in clips:
		var m: CharModel = h.models[n] if h.models.has(n) else h._model(n); var p: Vector3 = o + s * place[n][0] + f * place[n][1]; p.y = G.world.height(p.x, p.z); m.visible = true; m.top_level = true
		m.process_mode = Node.PROCESS_MODE_INHERIT; m.global_transform = Transform3D(Basis(Vector3.UP, atan2(-f.x, -f.z) + float(place[n][0]) * 0.09).scaled(Vector3.ONE * Roster.WHO[n].scale), p); m.play(clips[n], 0.0); m.set_shadow(p, G.world.normal(p.x, p.z), 1.0); m.express("joy" if n in ["eunbyeol", "yeoul"] else "smile", 0.7)
	await wait(0.9); var c := o + f * 6.0 + Vector3(0, 0.60, 0); await cam("party3", c, o + Vector3(0, 0.60 + 6.0 * tan(deg_to_rad(11.0)), 0), 44.0)
	for n: String in clips: var m: CharModel = h.models[n]; m.top_level = false; m.visible = false; m.position = Vector3.ZERO; m.rotation = Vector3.ZERO
	bare(false); crew3()
func pic_isle3() -> void: crew3(); await stand_at(22, 58, -10, -190, 9.4, "hani"); await shot("isle3")
func pic_village3() -> void:
	crew3(1.0); var i := 0
	for q: Array in [[-102, 97, -126, 84], [-106, 106, -118, 80], [-112, 104, -116, 78], [-96, 92, -126, 90]]: i += 1; await stand_at(q[0], q[1], q[2], q[3], 21.2, "hani"); mv = Vector2(0, 1); await wait(0.7); await shot("village3_%d" % i); mv = Vector2.ZERO
func pic_hojin() -> void:
	crew3(); await stand_at(20, 60, 30, 36, 10.0, "hojin"); var h := G.hero
	for i in 3: Foe.spawn("wolf", 4, 22, at(23.5 + i * 2.6, 51.0 - (i % 2) * 2.0), PI)
	G.main.calm = 0.0; await wait(0.7); h.energy.hojin = 999.0; await tap("burst", 0.1)
	for i in 5: await wait(0.28); await shot("hojin_%d" % i)
	G.main.calm = 9999.0
	for f in G.foes.duplicate(): f.queue_free()
	G.foes.clear(); await wait(0.5)
func pic_sled() -> void:
	## down the river of ice
	crew3(); var h := G.hero; G.world.set_hour(9.6); h.teleport(at(-4, -134), PI); G.rig.snap_to(h.global_position, PI); await wait(0.5); var n := 0; var t := 0.0
	for q: Array in [[2, -122], [11, -108], [17, -94], [19, -78], [14, -62], [6, -46]]:
		var p := at(q[0], q[1]); var u := 0.0
		while u < 8.0:
			var dt := get_process_delta_time(); var d := p - h.global_position; d.y = 0; u += dt; t += dt
			if d.length() < 5.0: break
			look_to(d, dt); mv = toward(d); btn.dash = h.state != Hero.SLED; await frame()
			if h.state == Hero.SLED and t > 1.6 + n * 0.9 and n < 9: n += 1; bare(true); await shot("sled_%d" % n, Vector3([-2.4, 2.2, 1.2][n % 3], [-1.0, -1.3, -0.7][n % 3], [-4.0, -3.4, -4.4][n % 3]), 62.0); bare(false)
	mv = Vector2.ZERO; btn.dash = false; await wait(6.0)
func pic_boss3() -> void:
	crew3(1.0); var h := G.hero; G.world.set_hour(20.6); G.st.lvl = 26; var q: Array = G.world.marks.spot.court; var c := at(q[0], q[2]); h._swap = 0.0; h.swap("hani", true); h.revive_all(); h.teleport(c + Vector3(1.2, 0.1, 4.6), 0.0); G.rig.snap_to(h.global_position, 0.0); Frost.on.weather(0.25, true); G.main.calm = 0.0
	var b: Sangun = Foe.spawn("sangun", 3, 24, c - Vector3(0, 0, 3), PI); G.hud.boss_show(b, "산군 · 흰뫼의 주인"); await wait(3.4)
	for k in [[Sangun.ROAR, 1.3], [Sangun.CLAWS, 0.74], [Sangun.BREATH, 1.8]]:
		b.global_position = at(c.x, c.z - 2.0); b._go2(k[0]); var t := 0.0; h.hp[h.cur] = h.max_hp()
		while t < k[1]: look_to(b.global_position - h.global_position, get_process_delta_time()); await frame(); t += get_process_delta_time()
		await shot("boss3_%d" % k[0])
	b.queue_free(); G.foes.clear(); G.main.calm = 9999.0; await wait(0.5)
func pic_lair() -> void:
	## a quarrel in the lair of the goblins (any land): camp=1
	var n := 1
	for a in OS.get_cmdline_user_args(): if a.begins_with("camp="): n = int(a.trim_prefix("camp="))
	var h := G.hero; var c: Vector3 = G.main.places.camps[n].pos; G.main.calm = 0.0; G.st.lvl = 6; h.revive_all(); h._swap = 0.0; h.swap("danhwi", true); G.world.set_hour(16.6)
	for i in 6:
		var a := i * TAU / 6.0; var p := at(c.x + sin(a) * 7.6, c.z + cos(a) * 7.6); G.main.calm = 9999.0; h.teleport(p, a); G.rig.snap_to(p, a); await wait(0.9); await shot("lair_%d" % i)

