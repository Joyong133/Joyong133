class_name Game extends Node3D
## Boot, frame order and everything that touches several systems at once.

var world: World
var hero: Hero
var rig: Rig
var places: Places
var talk: Talk
var wheel: Wheel
var menu: Menu
var title: Title
var boss: Foe                   # the great one after the fight, for the last scene
var scene_foe: Foe              # moves although the game is paused
var calm := 0.0                 # seconds during which monsters ignore the hero
var dark := false
var playing := false
var bot: Node
var _slow_t := 0.0
var _mood := 0.0
var _fight := 0.0
var _cap: Label3D
var _dots: Array[MeshInstance3D] = []
var headset: Headset
static var _keep := []          # files that stay in memory, so that nothing is read from storage in the middle of play
static var _keep_land := []     # the same for the land around the hero
static var _kept := ""
static var next := {}           # set before the scene starts again: land to go to, and whether play goes on there at once

func _ready() -> void:
	G.main = self; get_tree().set_auto_accept_quit(true); Engine.time_scale = 1.0; G.paused = false; G.foes.clear(); Zone.live.clear(); Shot.live.clear(); Rock.live.clear(); Swell.live.clear(); Hit.seen.clear(); G.hud = null; G.quest = null; G.hero = null
	var known := G.load_save(true); var x := Headset.find(); var kind := ""; var mode := "free"; G.vr = x != null; var to := next; next = {}; var place: String = to.get("land", G.saved_land())
	for q in OS.get_cmdline_user_args():
		if q.begins_with("bot="): kind = q.trim_prefix("bot="); RenderingServer.render_loop_enabled = not OS.has_feature("editor")      # tests draw only what they save
		if q.begins_with("play="): mode = q.trim_prefix("play="); if mode in ["free", "new"] and to.is_empty(): place = "l1"
		if q.begins_with("land=") and to.is_empty(): place = q.trim_prefix("land=")
		if q == "stereo=1": G.vr = Headset.stand_in(get_viewport())
		if q.begins_with("xrscale=") and x: x.render_target_size_multiplier = float(q.trim_prefix("xrscale="))
	rig = Rig.new(); G.rig = rig; add_child(rig); rig.free = true; rig.cover(1.0)
	if x:
		headset = Headset.new(); add_child(headset); headset.start(x); await headset.tracked()
		if not known: G.opt.quality = Headset.usual()
	elif G.vr: await get_tree().process_frame; await get_tree().process_frame; rig.recenter()
	_cap = Ui.text("바람을 부르는 중…" if not to.get("go", false) else "하늘배가 구름을 가른다…", 0.075, Ui.CREAM, "title", HORIZONTAL_ALIGNMENT_CENTER, 125); _cap.top_level = true; add_child(_cap)
	for i in 5: var d := Ui.icon(G.ELEM[i].id, 0.10, Color.WHITE, G.ELEM[i].col.darkened(0.25), Color("fff3d0"), 126); d.position = Vector3((i - 2) * 0.16, -0.17, 0); _cap.add_child(d); _dots.append(d)
	_progress(0.0)
	for i in 3: _cap_at(); await get_tree().process_frame
	G.land = Land.make(place); await _fetch()
	world = World.new(); G.world = world; add_child(world); await world.build(); apply(); _progress(0.72)
	if kind != "":
		bot = load("res://dev/%s.gd" % kind).new(); G.bot = true
		if to.get("go", false): await begin(false, true)
		elif mode != "title": await begin(mode != "load", mode != "free")
		else: _title()
		add_child(bot)
	elif to.get("go", false): await begin(false, true)
	else: _title()

func _title() -> void:
	world.day_speed = 0.0; _vista(world.height(G.land.view[0].x, G.land.view[0].y) + G.land.view[1], G.land.view[2], G.land.view[3])
	_cap.visible = false; title = Title.new(); add_child(title); title.place(2.0 if G.vr else 1.55, 0.10 if G.vr else 0.02); title.open(true); Sfx.music("title"); rig.fade(0.0, 1.4)
	if not G.vr and not G.bot: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var r: Dictionary = await title.chosen
	await rig.fade(1.0, 0.8); title.queue_free(); title = null; Sfx.music("", 0.8)
	if r.land == G.land.id: await begin(r.fresh, true); return
	if r.fresh: G.reset()
	else: G.load_save()
	G.enter(r.land); G.st.begun = true; G.save(); _again({land = r.land, go = true})

func _vista(y: float, to: Vector3, h: float) -> void:
	world.set_hour(h); rig.stand(Vector3(G.land.view[0].x, y, G.land.view[0].y), to); world.trees.refresh(rig.head(), rig.fwd())

func begin(fresh: bool, story: bool) -> void:
	## build everything that depends on the save, then hand over to the player
	_cap.visible = true; _cap_at(); _progress(0.75); await get_tree().process_frame; await get_tree().process_frame
	if fresh: G.reset()
	else: G.load_save()
	G.enter(G.land.id); Crew.ready(); if G.bot and bot.has_method("prepare"): bot.prepare()
	G.st.begun = story; world.day_speed = World.DAY; world.set_hour(G.st.hour)
	hero = Hero.new(); G.hero = hero; add_child(hero); hero.stam_max = Hero.breath(); hero.stam = hero.stam_max; hero.set_team(Crew.row())
	for n: String in hero.team: hero._model(n); await get_tree().process_frame
	_progress(0.82)
	var s: Array = world.marks.spawn; var p := Vector3(s[0], world.height(s[0], s[2]), s[2]); var y := deg_to_rad(s[3] + 180.0)
	if G.st.pos.size() == 3 and not fresh: p = Vector3(G.st.pos[0], G.st.pos[1], G.st.pos[2])
	hero.teleport(p, y)
	await get_tree().physics_frame; await get_tree().physics_frame
	places = Places.new(); add_child(places); places.build(); _progress(0.9); await get_tree().process_frame
	var hud := Hud.new(); G.hud = hud; add_child(hud); talk = Talk.new(); add_child(talk); wheel = Wheel.new(); add_child(wheel); menu = Menu.new(); add_child(menu)
	rig.free = false; rig.snap_to(hero.global_position, hero.face); world.trees.refresh(rig.head(), rig.fwd()); apply()
	if not G.bot or "warm=1" in OS.get_cmdline_user_args(): await _warm()
	if not G.vr and not G.bot: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	_cap.visible = false; playing = true
	if story:
		var q := Quest.new(); G.quest = q; add_child(q); q.start()
		if q.line("main").i > 0: rig.fade(0.0, 0.8)
	else: rig.cover(0.0)

func apply() -> void:
	## settings that need doing, not just reading
	rig.first = G.opt.view == "first"; Sfx.volumes(); var q: int = G.opt.quality
	var e := headset.ease if headset else 0
	if world and world.grass: world.trees.quality = [0.62, 0.82, 1.0][q] * [1.0, 0.9, 0.8, 0.66][e]; world.grass.density = [0.45, 0.72, 1.0][q] * [1.0, 0.78, 0.58, 0.4][e]; world.air.quality = [0.45, 0.8, 1.0][q] * [1.0, 0.9, 0.7, 0.5][e]
	if G.vr: get_viewport().mesh_lod_threshold = [2.6, 2.0, 1.6][q] * [1.0, 1.3, 1.8, 2.6][e]
	if hero: hero.first_person(rig.first)

func sail(k: String, name_ := "") -> void:
	## to another land: the scene starts again there
	G.paused = true; Sfx.play("warp"); await rig.fade(1.0, 0.9, Color(1, 1, 1)); Sfx.music("", 0.6); G.save(); G.enter(k); G.st.pos = []; hero.safe_pos = Vector3.ZERO; G.save(); _again({land = k, go = true})

func _again(n: Dictionary) -> void:
	playing = false; next = n
	if G.quest: G.quest.queue_free(); G.quest = null
	await get_tree().process_frame; await get_tree().process_frame; get_tree().reload_current_scene()

func to_title() -> void:
	G.save(); await rig.fade(1.0, 0.6); Sfx.music("", 0.4); await get_tree().create_timer(0.4).timeout; _again({land = G.land.id})

func _input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: G.ctl.look += e.relative

func _process(dt0: float) -> void:
	var dt := minf(dt0, 0.05); var rt := minf(dt0 / maxf(Engine.time_scale, 0.05), 0.05)
	if _slow_t > 0.0:
		_slow_t -= rt
		if _slow_t <= 0.0 and not (wheel and wheel.open): Engine.time_scale = 1.0
	if world == null or not world.built: return
	if G.bot:
		if bot and bot.is_inside_tree(): bot.drive(dt)
	elif G.vr: G.ctl.poll_xr(rig.left, rig.right)
	else: G.ctl.poll_desktop()
	G.ctl.flush()
	if title: title.tick(rt)
	if not playing:
		world.tick(dt, rig.head(), rig.fwd(), rig.head() - Vector3(0, 50, 0)); return
	calm = maxf(calm - dt, 0.0); Foe.busy = maxf(Foe.busy - dt, 0.0)
	if talk.open: talk.tick(rt)
	menu.tick(rt)
	if menu.room.up: menu.room.tick(rt); _music(rt); return
	if not G.paused:
		if G.ctl.hit("menu"): menu.toggle(true)
		elif G.ctl.hit("map"): menu.toggle(true, 0)
		elif G.ctl.hit("view"): G.opt.view = "first" if G.opt.view == "third" else "third"; apply()
	if not G.paused:
		wheel.tick(rt); hero.tick(dt); Shot.tick_all(dt); Zone.tick_all(dt); Rock.tick_all(dt); Swell.tick_all(dt)
		for f: Foe in G.foes.duplicate():
			if is_instance_valid(f): f.tick(dt)
		places.tick(dt); G.st.time += dt
	else:
		for n in places.npcs: n.tick(dt)
		if scene_foe and is_instance_valid(scene_foe): scene_foe.tick(dt)
	if not rig.free: rig.follow(hero, dt)
	world.tick(dt, rig.head(), rig.fwd(), hero.global_position, G.paused)
	G.hud.tick(rt); _music(rt)

func _music(dt: float) -> void:
	## what plays depends on where we are, the hour, and whether somebody is after us
	_mood -= dt
	if _mood > 0.0: return
	_mood = 0.4; var p := hero.global_position; var hot := false
	for f: Foe in G.foes: hot = hot or (f.alive() and not f.boss and f.state not in [Foe.IDLE, Foe.HOME, Foe.DEAD] and f._far < 32.0)
	_fight = 5.0 if hot else _fight - 0.4
	var night := world.night(); var air: Dictionary = G.land.air(p)
	air.birds = 0.0 if night else air.get("birds", 0.5) * (1.0 if p.y < 80.0 else 0.2); air.wind = clampf((p.y - 40.0) / 70.0, 0.12, 0.9) if hero.state != Hero.GLIDE else 1.0; air.night = 0.5 if night else 0.0; air.water = world.near_water(p); Sfx.air(air)
	if G.paused or Sfx.track.begins_with("boss") or Sfx.track in ["still", "ascend", "credits"]: return
	if _fight > 0.0: Sfx.music(G.land.battle(), 0.5)
	elif dark or night: Sfx.music(G.land.night(), 2.5)
	else: Sfx.music(G.land.music(p), 2.5)

func slow(k: float, sec: float) -> void:
	if wheel and wheel.open: return
	Engine.time_scale = k; _slow_t = sec

func reward(f: Foe) -> void:
	var c: int = f.info.get("coin", 0); G.st.foes_down += 1; G.st.coin += c; hero.gain(9.0); gain_exp(f.info.get("exp", 5))

func gain_exp(x: int) -> void:
	G.st.exp += x
	while G.st.exp >= Roster.need(G.st.lvl):
		G.st.exp -= Roster.need(G.st.lvl); G.st.lvl += 1; hero.heal(9999.0, true); G.note.emit("level", G.st.lvl); Sfx.jingle("levelup"); Fx.swap(hero.global_position, Color("ffe08a"))

func defeated() -> void:
	calm = 8.0; if rig: await rig.fade(1.0, 0.8)
	hero.revive_all(); hero.teleport(hero.safe_pos, hero.face); rig.snap_to(hero.global_position, rig.view_yaw())
	if G.hud: G.hud.toast("다시 일어서자", "숨을 고르고, 약과를 먹고, 다시 한번", "heart", 3.0)
	await rig.fade(0.0, 0.8)

func travel(k: String) -> void:
	## to a lit shrine
	if not playing or G.paused or not hero.alive(): return
	G.paused = true; Fx.swap(hero.global_position, G.ELEM[G.land.shrines[k][2]].col); Sfx.play("warp"); await rig.fade(1.0, 0.45, Color(1, 1, 1))
	var s: Vector3 = places.sotdae[k].global_position; var c := Vector3(G.land.middle.x, 0, G.land.middle.y) - s; c.y = 0; c = c.normalized() * 4.2; var p := s + c; p.y = Props.top(p.x, p.z, s.y + 2.0); hero.teleport(p, atan2(-c.x, -c.z)); rig.snap_to(p, hero.face); world.trees.refresh(rig.head(), rig.fwd()); G.paused = false; calm = 3.0; await get_tree().create_timer(0.15).timeout
	Fx.swap(p, G.ELEM[G.land.shrines[k][2]].col); await rig.fade(0.0, 0.6, Color(1, 1, 1))

func room_up() -> bool: return menu != null and menu.room.up

func arrange() -> void:
	## the viewer has chosen a new front: pages that hang in the air come along
	if title: title.place(2.0 if G.vr else 1.55, 0.10 if G.vr else 0.02)
	if menu and menu.on: menu.place()
	if talk and talk.open: talk._place()
	if _cap and _cap.visible: _cap_at()

# ------------------------------------------------------------------ behind the curtain
func _progress(k: float) -> void:
	## five elements light up one after another
	for i in 5: var a := smoothstep(0.0, 1.0, k * 5.0 - i); _dots[i].material_override.set_shader_parameter("tint", Color(1, 1, 1, 0.25 + 0.75 * a)); _dots[i].material_override.set_shader_parameter("disc", G.ELEM[i].col.darkened(0.75 - 0.5 * a)); _dots[i].material_override.set_shader_parameter("rim", Color("fff3d0").darkened(0.7 - 0.7 * a)); _dots[i].visible = k < 1.0

func _fetch() -> void:
	## read every file on other threads while the headset keeps drawing
	var l := []; var n := 0; var own := "lands/" + G.land.id
	if _kept != own: _keep_land.clear()
	var mine := {}; var first := _keep.is_empty()
	for d: String in ["world", "chars", "anim", "ui", "audio/sfx", "audio/music", "audio/amb", own]:
		for f in ResourceLoader.list_directory("res://assets/" + d):
			if not f.get_extension() in ["png", "glb", "scn", "res", "ogg"]: continue
			var w := 2 if d == own else G.land.needs(f) if d in ["chars", "audio/music"] else 1; var p := "res://assets/%s/%s" % [d, f]
			if (w == 2 and _kept != own) or (w == 1 and first): l.append(p); mine[p] = w == 2
	for p: String in l: ResourceLoader.load_threaded_request(p)
	while n < l.size():
		var p: String = l[n]; var s := ResourceLoader.load_threaded_get_status(p)
		if s == ResourceLoader.THREAD_LOAD_IN_PROGRESS: _progress(0.6 * n / l.size()); _cap_at() if G.vr and n < 2 else null; await get_tree().process_frame; continue
		if s == ResourceLoader.THREAD_LOAD_LOADED: (_keep_land if mine[p] else _keep).append(ResourceLoader.load_threaded_get(p))
		n += 1
	_kept = own

func _warm() -> void:
	## everything a fight may need is drawn once now: shaders get compiled here and not at the first blow
	G.paused = true; var b := AudioServer.get_bus_index("Sfx"); AudioServer.set_bus_mute(b, true); var f := rig.flat(); var o := rig.head() + f * 7.0; var s := f.cross(Vector3.UP); var l: Array[Node] = []; o.y -= 1.0
	var k := G.land.kinds
	for i in k.size(): l.append(Foe.spawn(k[i], i % 5, 1, o + s * (i - 2.5) * 1.1, 0.0))
	await get_tree().process_frame; _progress(0.94)
	Swell.roll(hero, o, f, 1.0)
	if "ice" in G.land.shots or "hojin" in G.st.party: Baekho.spring(hero, o, f, 1.0); var g := Gust.make(self, Color.WHITE, Color.WHITE); l.append(g); g.blow(o, o + f * 2.0, 1.0)
	if G.land.id == "l3":                         # the last night and the morning after: the little sun, the threads, the kites
		var z := LittleSun.new(); z.size = 0.4; add_child(z); z.global_position = o + Vector3(0, 1.2, 0); l.append(z)
		var y := WindThread.new(); add_child(y); y.k = 1.0; y.set_up(o - s, o + s, Color.WHITE); l.append(y)
		var x := Kites.new(); add_child(x); x.set_up(rig.head(), f); l.append(x)
	for q: String in G.land.shots: Shot.fire(o + s * randf_range(-2.0, 2.0), Vector3.UP * 0.01, {look = q, el = 1})
	Rock.raise(hero, o, 0.4); Fx.rehearse(hero, o); await get_tree().process_frame; await get_tree().process_frame; _progress(0.98); await get_tree().process_frame
	for n in l:
		if n is Foe: G.foes.erase(n)
		n.queue_free()
	Rock.clear(); Shot.clear(); Swell.clear(); Fx.clear(); rig.shake = 0.0; hero.shield = 0.0; hero.shield_t = 0.0; AudioServer.set_bus_mute(b, false); G.paused = false

func _cap_at() -> void:
	var f := rig.flat(); _cap.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), rig.head() + f * 2.4)

func caption(t: String, secs: float) -> void:
	## a line of text on the closed curtain
	for d in _dots: d.visible = false
	_cap.text = t; _cap.visible = true; _cap_at(); _cap.pixel_size = 0.085 / 52.0; var tw := create_tween(); _cap.modulate.a = 0.0; _cap.outline_modulate.a = 0.0; tw.tween_property(_cap, "modulate:a", 1.0, 0.7); tw.tween_interval(secs - 1.4); tw.tween_property(_cap, "modulate:a", 0.0, 0.7)
	var e := 0.0
	while e < secs:
		await get_tree().process_frame; e += get_process_delta_time()
		if e > 0.4 and (G.ctl.hit("act") or G.ctl.hit("atk") or G.ctl.hit("jump")): break
	tw.kill(); _cap.visible = false

func curtain(big: String, small := "", secs := 4.0) -> void:
	## a chapter begins or ends: its name between two gold lines on the closed curtain
	var n := Node3D.new(); n.top_level = true; add_child(n); var f := rig.flat(); n.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), rig.head() + f * 2.4 - Vector3(0, 0.05, 0)); var w := Ui.width(big, 0.15, "title")
	for k: float in [-1.0, 1.0]: var l := Ui.quad(maxf(w * 0.75, 0.6), 0.010, Ui.mat("ui_line", {}, 121)); n.add_child(l); l.position = Vector3(k * maxf(w * 0.75, 0.6) * 0.5, -0.115, 0); if k < 0.0: l.rotation.z = PI
	var g := Ui.icon("quest", 0.045, Ui.GOLD, Color(0, 0, 0, 0), Color(0, 0, 0, 0), 122); n.add_child(g); g.position.y = -0.115; var b := Ui.text(big, 0.15, Ui.CREAM, "title", HORIZONTAL_ALIGNMENT_CENTER, 123); n.add_child(b); b.position.y = 0.02 if small != "" else 0.0
	if small != "": var t := Ui.text(small, 0.058, Ui.GOLD, "title", HORIZONTAL_ALIGNMENT_CENTER, 123); n.add_child(t); t.position.y = -0.20
	var e := 0.0
	while e < secs:
		Ui.set_alpha(n, clampf(minf(e / 0.8, (secs - e) / 0.7), 0.0, 1.0)); await get_tree().process_frame; e += get_process_delta_time()
		if e > 0.9 and e < secs - 0.7 and (G.ctl.hit("act") or G.ctl.hit("atk") or G.ctl.hit("jump")): e = secs - 0.7
	n.queue_free()

const CREDITS := "하늘연\n세 섬의 바람\n\n\n바람을 탄 이들\n하늬  ·  무진  ·  단휘  ·  설하  ·  은별\n여울  ·  호진\n\n하늘연섬\n은행나무 할매  ·  훈장 어른  ·  버들  ·  범쇠  ·  소리  ·  만복\n\n영등섬\n덕이 할망  ·  석돌  ·  삼춘  ·  연화  ·  몽돌이\n\n흰뫼\n구들할멈  ·  다온  ·  쇠비  ·  묵언스님\n어인마니  ·  막동  ·  솔네  ·  까동\n\n그리고\n천 년을 받쳐 준 용\n불을 품고 버틴 큰하르방\n추위를 혼자 마신 산군\n바람을 데려온 영등할망\n해를 안고 걸어온 소별왕\n\n언제나 배를 대 준 사공 마루\n\n\n몸의 바탕\nVRoid Project 견본 모델 (CC0)\n\n몸짓의 바탕\nMesh2Motion (CC0)\n\n글꼴\nIBM Plex Sans KR · 고운바탕 (SIL OFL)\n\n만든 도구\nGodot Engine · Blender · OpenXR\n\n\n끝까지 함께 날아 주셔서 고맙습니다"
func credits(kites: Kites, eye := Vector3.INF, to := Vector3.INF) -> void:
	## the names of everybody, in the morning, with kites all over the sky. The curtain is down before and after
	const H0 := 7.0; Sfx.music("credits", 1.0)
	if eye == Vector3.INF: _vista(world.height(G.land.view[0].x, G.land.view[0].y) + G.land.view[1], G.land.view[2] + Vector3(0, 8, 0), H0)
	else: world.set_hour(H0); rig.stand(eye, to)
	var l := Ui.text(CREDITS, 0.085, Ui.CREAM, "title", HORIZONTAL_ALIGNMENT_CENTER, 110); l.vertical_alignment = VERTICAL_ALIGNMENT_TOP; l.top_level = true; add_child(l)
	var f := rig.flat(); var o := rig.head() + f * 3.0; var h := CREDITS.count("\n") * 0.105 + 1.0; var t := 0.0; kites.set_up(rig.head(), f); l.global_position = o - Vector3(0, 9.0, 0); await rig.fade(0.0, 1.5)
	while t < 1.0:
		l.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), o + Vector3(0, lerpf(-1.5, h + 1.0, t), 0)); await get_tree().process_frame; t += get_process_delta_time() / (62.0 if not G.ctl.on("act") and not G.ctl.on("atk") else 9.0)
		world.set_hour(H0 + t * 1.4)
	await rig.fade(1.0, 1.2); l.queue_free(); Sfx.music("", 1.0)
