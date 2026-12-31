class_name Menu extends Board
## 지도 · 모험 · 동료 · 가방 · 설정

const TABS := [["map", "지도"], ["scroll", "모험"], ["party", "동료"], ["bag", "가방"], ["gear", "설정"]]
var tab := 0
var body: Control
var tabs: Array[Button] = []
var figure: CharModel
var stage_: SubViewport          # small world with the companion on show
var pick_ := ""                  # chosen shrine
var who := "hani"
var _first := true

func _ready() -> void:
	setup(Vector2i(1600, 960), 1.92); var f := PageFrame.new(); f.size = Vector2(px); root.add_child(f)
	for i in TABS.size():
		var b := btn("", 34, func(): show_tab(i)); put(root, b, 34, 150 + i * 138, 150, 122); var im := img(pic(TABS[i][0]), 62, Ui.CREAM); put(b, im, 44, 10); im.name = "I"; var l := lab(TABS[i][1], 30, Ui.CREAM); put(b, l, 0, 76, 150, 36); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.name = "L"; tabs.append(b)
	put(root, img(pic("sotdae"), 74, Ui.GOLD), 70, 42)
	body = Control.new(); put(root, body, 210, 40, 1350, 880)
	var x := btn("닫기", 30, func(): toggle(false)); put(root, x, 1424, 36, 130, 58)
	_pre.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA; stage_ = SubViewport.new(); stage_.size = Vector2i(540, 800); stage_.own_world_3d = true; stage_.transparent_bg = true; stage_.msaa_3d = Viewport.MSAA_4X; stage_.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(stage_)
	var c := Camera3D.new(); c.fov = 30.0; stage_.add_child(c); c.position = Vector3(0, 1.02, -3.9); c.rotation.y = PI; c.current = true

func toggle(yes: bool, to := -1) -> void:
	if yes == on: return
	open(yes); G.paused = yes; G.ctl.clear(); Sfx.ui("open" if yes else "close")
	if yes:
		place(1.62 if G.vr else 1.55); G.hud.hint_done("menu"); show_tab(to if to >= 0 else tab)
		if not G.vr and not G.bot: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	else:
		_no_figure(); G.save()
		if not G.vr and not G.bot: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func tick(dt: float) -> void:
	super(dt)
	if on:
		if figure: figure.rotation.y += dt * 0.45
		if G.ctl.hit("menu") and not _first: toggle(false)
		_first = false
	else: _first = true

func show_tab(i: int) -> void:
	tab = i; _no_figure()
	for c in body.get_children(): c.queue_free()
	for k in tabs.size():
		var s := style(Color("f0c868") if k == i else Color(0.13, 0.18, 0.31, 0.75), 20, Color(Ui.GOLD, 0.0 if k == i else 0.35)); tabs[k].add_theme_stylebox_override("normal", s); var c := Color("2a2140") if k == i else Ui.CREAM; tabs[k].get_node("I").modulate = c; tabs[k].get_node("L").add_theme_color_override("font_color", c)
	match i:
		0: _map()
		1: _log()
		2: _party()
		3: _bag()
		4: _opts()
	draw()

func _head(t: String, sub := "") -> void:
	put(body, lab(t, 60, Ui.CREAM, "title"), 24, 4)
	if sub != "": put(body, lab(sub, 30, Ui.GOLD), 40 + Ui.font("title").get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 60).x, 28)

# ------------------------------------------------------------------ 지도
func _map() -> void:
	const M := 860.0
	var fr := Panel.new(); fr.add_theme_stylebox_override("panel", style(Color(0, 0, 0, 0.3), 12, Ui.GOLD, 3, 0)); put(body, fr, 10, 8, M + 8, M + 8); fr.clip_contents = true; var im := img(load(G.land.path("map.png")), M); im.custom_minimum_size = Vector2(M, M); put(fr, im, 4, 4, M, M)
	var uv := func(p: Vector3) -> Vector2: return Vector2((p.x + 320.0) / 640.0, (p.z + 320.0) / 640.0) * M
	var spot := func(p: Vector3, ic: String, s: float, c: Color) -> TextureRect:
		var o: Vector2 = uv.call(p); for d: Vector2 in [Vector2(2, 3)]: var b := img(pic(ic), s, Color(0.05, 0.06, 0.12, 0.8)); put(im, b, o.x - s * 0.5 + d.x, o.y - s * 0.5 + d.y)
		var t := img(pic(ic), s, c); put(im, t, o.x - s * 0.5, o.y - s * 0.5); return t
	for q: Array in [["연마을", 2, -44], ["은행나무 언덕", -72, 84], ["달못", 26, -166], ["마고봉", -118, -204], ["청대숲", 200, 44], ["단풍골", -40, 252], ["은억새 언덕", -214, 62], ["연 언덕", 152, 222], ["옛 절터", 166, -128]]:
		var l := lab(q[0], 26, Color(0.20, 0.15, 0.16), "title"); l.add_theme_color_override("font_outline_color", Color(1, 0.97, 0.88, 0.85)); l.add_theme_constant_override("outline_size", 9); var o: Vector2 = uv.call(Vector3(q[1], 0, q[2])); var w := Ui.font("title").get_string_size(q[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x; put(im, l, o.x - w * 0.5, o.y - 18)
	for c: Camp in G.main.places.camps: if not c.wild and not c.cleared: spot.call(c.pos, "camp", 34.0, Color("ff8a78"))
	for n in ["beomsoe", "bobusang", "hunjang", "beodeul"]: if Npc.by.has(n): spot.call(Npc.by[n].global_position, {beomsoe = "forge", bobusang = "coin", hunjang = "book", beodeul = "food"}[n], 26.0, Color("fff0c8"))
	for r: Race in G.main.places.races: if r.shown(): spot.call(r.global_position, "race", 38.0, Color("ff9ac0"))
	if G.st.flags.get("charm", false): for s: Seed in Seed.all: spot.call(s.global_position, "seed", 24.0, Color("ffe36a"))
	if G.main.places.gate.on: spot.call(G.main.places.gate.global_position, "wind", 44.0, Color("d6fff2"))
	var g: Vector3 = G.quest.goal_pos() if G.quest else Vector3.INF
	if g != Vector3.INF: spot.call(g, "quest", 46.0, Color("ffd257"))
	for k: String in G.main.places.sotdae:
		var s: Sotdae = G.main.places.sotdae[k]; var o: Vector2 = uv.call(s.global_position); var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.icon = pic("sotdae"); b.expand_icon = true; var on_ := s.lit; var c: Color = G.ELEM[s.el].col if on_ else Color(0.62, 0.66, 0.74)
		for q: Array in [["normal", 3 if k != pick_ else 6], ["hover", 6], ["pressed", 6]]: b.add_theme_stylebox_override(q[0], style(Color(c.darkened(0.55), 0.96), 34, Color.WHITE if q[1] > 3 else c, q[1], 6))
		b.add_theme_stylebox_override("focus", StyleBoxEmpty.new()); b.set_meta("shrine", k); b.pressed.connect(func(): pick_ = k; Sfx.ui("next"); show_tab(0)); put(im, b, o.x - 32, o.y - 32, 64, 64)
	var h := G.hero; var a: TextureRect = spot.call(h.global_position, "arrow", 40.0, Color("8fe8ff")); a.pivot_offset = Vector2(20, 20); a.rotation = -h.face
	# right column
	var x := M + 46.0; put(body, lab(G.land.ko, 50, Ui.CREAM, "title"), x, 70); put(body, lab("솟대 %d / %d     별씨 %d / %d" % [G.st.lit.size(), G.land.shrines.size(), G.st.seeds.size(), G.land.seeds], 28, Ui.GOLD), x, 140)
	put(body, lab("보물함 %d / %d" % [G.st.chests.size(), G.main.places.chests.size()], 28, Ui.GOLD), x, 180)
	if pick_ != "":
		var s: Sotdae = G.main.places.sotdae[pick_]; var i: Array = G.land.shrines[pick_]; put(body, img(pic(G.ELEM[s.el].id), 120, G.ELEM[s.el].col), x, 270); put(body, lab(i[1], 46, Ui.CREAM, "title"), x + 140, 276); put(body, lab(i[0], 30, Color(0.80, 0.86, 0.96)), x + 142, 340)
		if s.lit: put(body, btn("이곳으로 가기", 38, func(): _go(pick_), true, "sotdae"), x, 420, 420, 92)
		else: put(body, lab("아직 불이 꺼져 있다.\n직접 찾아가 불을 밝히면\n언제든 이곳으로 올 수 있다.", 30, Color(0.80, 0.84, 0.92), "body"), x, 420)
	else: put(body, lab("불을 밝힌 솟대를 고르면\n그곳으로 바로 갈 수 있다.", 32, Color(0.80, 0.84, 0.92), "body"), x, 290)
	var y := 640.0
	for q: Array in [["quest", "지금 할 일", Color("ffd257")], ["camp", "요괴 소굴", Color("ff8a78")], ["race", "연 경주", Color("ff9ac0")], ["wind", "하늘 바람길", Color("d6fff2")]]: put(body, img(pic(q[0]), 40, q[2]), x, y); put(body, lab(q[1], 28, Color(0.88, 0.91, 0.97)), x + 54, y + 3); y += 54

func _go(k: String) -> void:
	toggle(false); G.main.travel(k)

# ------------------------------------------------------------------ 모험
func _log() -> void:
	_head("모험 일지", "따라갈 이야기를 고르세요"); var y := 108.0; if G.quest == null: return
	var cur := G.quest.current(); var act: Array = G.quest.lines.filter(func(l): return l.on and not l.done)
	for l: QuestLine in act:
		var sel: bool = cur == l; var b := btn("", 30, func(): G.quest.follow(l.id); show_tab(1)); put(body, b, 20, y, 1260, 108)
		if sel: b.add_theme_stylebox_override("normal", style(Color(0.24, 0.27, 0.36, 0.95), 18, Ui.GOLD, 4))
		put(b, img(pic("quest" if not l.side else "side"), 62, Color("ffd257") if not l.side else Color("9fd8ff")), 22, 23); put(b, lab(l.ko, 36, Ui.CREAM), 104, 10); var g := l.goal
		if l.at != Vector3.INF: g += "    %dm" % int(l.at.distance_to(G.hero.global_position))
		put(b, lab(g, 28, Color(0.80, 0.86, 0.96), "body"), 104, 58)
		if sel: put(b, lab("따라가는 중", 26, Ui.GOLD), 1085, 36)
		y += 122.0
	if act.is_empty(): put(body, lab("지금은 맡은 일이 없다. 섬을 마음껏 돌아보자.", 34, Color(0.80, 0.86, 0.96), "body"), 40, y + 20); y += 90.0
	var dn: Array = G.quest.lines.filter(func(l): return l.done); put(body, lab("마친 이야기  %d" % dn.size(), 30, Ui.GOLD), 30, y + 14); y += 62.0; var x := 30.0
	for l: QuestLine in dn:
		var t := lab(l.ko, 28, Color(0.72, 0.78, 0.88)); put(body, img(pic("check"), 32, Color("a8e6a0")), x, y + 2); put(body, t, x + 40, y); x += 420.0
		if x > 1000.0: x = 30.0; y += 46.0

# ------------------------------------------------------------------ 동료
func _party() -> void:
	if not who in G.st.party: who = "hani"
	var i: Dictionary = Roster.WHO[who]; var e: Dictionary = G.ELEM[i.el]; var h := G.hero; _head(i.ko, i.title); var x := 30.0
	for n: String in Roster.ORDER:
		var ok: bool = n in G.st.party; var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.disabled = not ok; var c: Color = G.ELEM[Roster.WHO[n].el].col
		for q: Array in [["normal", 0.35 if n != who else 0.8], ["hover", 0.7], ["pressed", 0.8], ["disabled", 0.08]]: b.add_theme_stylebox_override(q[0], style(Color(c.darkened(0.45), q[1]), 60, c if n == who else Color(c, 0.35), 5 if n == who else 2, 0))
		b.add_theme_stylebox_override("focus", StyleBoxEmpty.new()); put(body, b, x, 100, 124, 124); b.pressed.connect(func(): who = n; Sfx.ui("next"); show_tab(2)); var m := img(face(n), 116, Color.WHITE if ok else Color(0, 0, 0, 0.55)); put(b, m, 4, 4); x += 140.0
	var y := 250.0; put(body, img(pic(e.id), 60, e.col), 30, y); put(body, lab("%s의 기운   ·   %d단계" % [e.name, G.st.lvl], 34, Ui.CREAM), 102, y + 8); y += 76.0
	for q: Array in [["체력", "%d / %d" % [h.hp.get(who, 0), h.max_hp(who)], h.hp.get(who, 0.0) / h.max_hp(who), Color("8fdc6a")], ["공격력", str(int(Roster.atk(who, G.st.lvl) * (1.0 + 0.07 * G.st.get("forge", 0)))), clampf(Roster.atk(who, G.st.lvl) / 90.0, 0.0, 1.0), Color("ff9a6a")], ["다음 단계", "%d / %d" % [G.st.exp, Roster.need(G.st.lvl)], float(G.st.exp) / Roster.need(G.st.lvl), Color("8fc8ff")]]:
		put(body, lab(q[0], 30, Color(0.78, 0.84, 0.94)), 34, y); var bg := Panel.new(); bg.add_theme_stylebox_override("panel", style(Color(0, 0, 0, 0.45), 10, Color(0, 0, 0, 0), 0, 0)); put(body, bg, 180, y + 10, 300, 20); var fg := Panel.new(); fg.add_theme_stylebox_override("panel", style(q[3], 8, Color(0, 0, 0, 0), 0, 0)); put(bg, fg, 3, 3, maxf(294.0 * clampf(q[2], 0.0, 1.0), 14.0), 14); put(body, lab(q[1], 28, Ui.CREAM), 500, y); y += 52.0
	y += 14.0
	for q: Array in [[who + "_skill", i.skill, i.skill_d, "기다림 %d초" % i.cd], ["dragon" if who == "hani" else who + "_burst", i.burst, i.burst_d, "기운 %d · 기다림 %d초" % [i.cost, i.bcd]]]:
		var p := Panel.new(); p.add_theme_stylebox_override("panel", style(Color(0.10, 0.14, 0.25, 0.9), 18, Color(e.col, 0.5), 2)); put(body, p, 26, y, 760, 172); put(p, img(pic(q[0]), 96, e.col), 20, 36); put(p, lab(q[1], 36, Ui.CREAM), 136, 14); put(p, lab(q[3], 24, Ui.GOLD), 136, 60); var d := lab(q[2], 25, Color(0.84, 0.88, 0.96), "body", true); put(p, d, 136, 90, 610, 74); y += 186.0
	figure = CharModel.make(who); stage_.add_child(figure); figure.scale = Vector3.ONE * i.scale; figure.rotation.y = 0.28; Gear.dress(figure, who); Gear.draw(figure, true); figure.play({hani = "idle_sword", danhwi = "idle_pole", mujin = "idle_pole", eunbyeol = "idle_fight", seolha = "idle_arms"}[who], 0.0); figure.express("fun", 0.4); figure.set_shadow(Vector3.ZERO, Vector3.UP, 0.35)
	var disc := img(_halo(e.col), 520.0); put(body, disc, 800, 330, 520, 520); var t := TextureRect.new(); t.texture = stage_.get_texture(); t.material = _pre; t.mouse_filter = Control.MOUSE_FILTER_IGNORE; put(body, t, 800, 80, 540, 800); stage_.render_target_update_mode = SubViewport.UPDATE_ALWAYS

func _halo(c: Color) -> GradientTexture2D:
	var g := Gradient.new(); g.colors = PackedColorArray([Color(c, 0.42), Color(c, 0.14), Color(c, 0.0)]); g.offsets = PackedFloat32Array([0.0, 0.55, 1.0]); _ht = GradientTexture2D.new(); _ht.gradient = g; _ht.width = 128; _ht.height = 128; _ht.fill = GradientTexture2D.FILL_RADIAL; _ht.fill_from = Vector2(0.5, 0.5); _ht.fill_to = Vector2(1.0, 0.5); return _ht
var _ht: GradientTexture2D
var _pre := CanvasItemMaterial.new()

func _no_figure() -> void:
	if figure: figure.queue_free(); figure = null; stage_.render_target_update_mode = SubViewport.UPDATE_DISABLED

# ------------------------------------------------------------------ 가방
func _bag() -> void:
	_head("가방", "엽전 %d냥" % G.st.coin); var y := 112.0; var x := 24.0; var h := G.hero
	var l := [["food", "약과", "먹으면 모두의 체력이 절반쯤 돌아온다.", "%d개" % G.st.food, Color("ffdf9e")], ["seed", "별씨", "다섯 개를 모아 훈장 어른께 가져가자.", "%d / %d" % [G.st.seeds.size(), G.land.seeds], Color("ffe36a")], ["forge", "벼린 무기", "범쇠에게 엽전을 주고 더 벼릴 수 있다.", "%d단" % G.st.get("forge", 0), Color("cfe0ff")], ["stamina", "숨", "달리기, 벽 타기, 연 타기에 쓰는 기력.", "%d" % h.stam_max, Color("bff0a8")], ["heart", "몸", "별빛으로 튼튼해진 만큼.", "+%d%%" % (6 * G.st.get("vigor", 0)), Color("ff9a9a")], ["kite", "방패연", "하늬의 손에서 천 번을 난 연.", "", Color("fff0d0")]]
	if G.st.flags.get("charm", false): l.append(["eye", "별씨 부적", "지도에 별씨가 반짝인다.", "", Color("ffe36a")])
	if G.st.flags.get("ended", false): l.append(["wind", "용의 바람", "이름을 부르면 서쪽에서 바람이 분다.", "", Color("a8f0e0")])
	for q: Array in l:
		var p := Panel.new(); p.add_theme_stylebox_override("panel", style(Color(0.10, 0.14, 0.25, 0.9), 18, Color(Ui.GOLD, 0.3), 2)); put(body, p, x, y, 634, 140); put(p, img(pic(q[0]), 92, q[4]), 22, 24); put(p, lab(q[1], 36, Ui.CREAM), 136, 20); put(p, lab(q[3], 32, Ui.GOLD), 420, 24); put(p, lab(q[2], 26, Color(0.82, 0.87, 0.95), "body"), 136, 76); x += 654.0
		if x > 700.0: x = 24.0; y += 156.0
	if x > 30.0: y += 156.0
	put(body, btn("약과 먹기", 34, func(): h.eat(); show_tab(3), true, "food"), 24, y + 10, 300, 84)

# ------------------------------------------------------------------ 설정
func _opts() -> void:
	_head("설정"); var at_ := [104.0]; var o: Dictionary = G.opt
	var row := func(t: String, l: Array, k: String) -> void:
		var y: float = at_[0]; put(body, lab(t, 34, Ui.CREAM), 40, y + 14); var x := 430.0
		for q: Array in l:
			var same: bool = o[k] == q[1] or (typeof(o[k]) in [TYPE_INT, TYPE_FLOAT] and typeof(q[1]) in [TYPE_INT, TYPE_FLOAT] and is_equal_approx(float(o[k]), float(q[1]))); put(body, btn(q[0], 30, func(): o[k] = q[1]; G.main.apply(); show_tab(4), same), x, y, 200, 66); x += 214.0
		at_[0] = y + 74.0
	row.call("시점", [["3인칭", "third"], ["1인칭", "first"]], "view"); row.call("카메라 거리", [["가깝게", 2.7], ["보통", 3.6], ["멀게", 4.6]], "dist"); row.call("고개 돌리기", [["끊어서", "snap"], ["부드럽게", "smooth"]], "turn"); row.call("멀미 줄이기", [["켜기", true], ["끄기", false]], "vignette"); row.call("눈높이", [["낮게", -0.25], ["보통", 0.0], ["높게", 0.3]], "height"); row.call("풍경", [["가볍게", 0], ["보통", 1], ["풍성하게", 2]], "quality")
	row.call("음악", [["끄기", 0.0], ["작게", 0.35], ["보통", 0.7], ["크게", 1.0]], "music"); row.call("효과음", [["끄기", 0.0], ["작게", 0.45], ["보통", 0.9], ["크게", 1.0]], "sfx"); row.call("초당 화면 수", [["숨기기", false], ["보이기", true]], "fps")
	var y: float = at_[0]; put(body, btn("저장하기", 32, func(): G.save(); G.hud.feed("save", "여정을 적어 두었다", Ui.GOLD); toggle(false), true, "save"), 40, y + 20, 280, 80); put(body, btn("정면 다시 맞추기", 32, func(): G.rig.recenter(); toggle(false)), 340, y + 20, 340, 80); put(body, btn("처음 화면으로", 32, func(): toggle(false); G.main.to_title(), false, "door"), 700, y + 20, 340, 80)
