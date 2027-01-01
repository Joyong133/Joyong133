class_name Menu extends Board
## 지도 · 모험 · 동료 · 가방 · 설정: a sheet of black lacquer in the room of stars.

const TABS := [["map", "지도"], ["scroll", "모험"], ["party", "동료"], ["bag", "가방"], ["gear", "설정"]]
const X := 64.0                  # the margins of the page
const W := 1432.0
const SIDE := 16.5               # degrees to the right: the left belongs to whoever stands there
var tab := 0
var body: Control
var tabs: Array[Button] = []
var line_: Control               # gold under the open tab
var pick_ := ""                  # chosen shrine
var who := "hani"
var item_ := "food"
var room: Room
var busy := false
var _first := true
var _seen: Array = []            # the view before the page was opened
var _held := false

func _ready() -> void:
	setup(Vector2i(1560, 1000), 1.86, true, "board"); room = Room.new(); room.top_level = true; G.main.add_child(room)
	for i in TABS.size():
		var b := bare(func(): show_tab(i)); put(root, b, X - 14 + i * 246, 26, 238, 88); var w := tw(TABS[i][1], 36) + 62; var im := img(pic(TABS[i][0]), 46, Ui.MIST); put(b, im, 119 - w * 0.5, 21); im.name = "I"; var l := lab(TABS[i][1], 36, Ui.MIST); put(b, l, 119 - w * 0.5 + 60, 18); l.name = "L"; tabs.append(b)
	line_ = Control.new(); line_.mouse_filter = Control.MOUSE_FILTER_IGNORE; put(root, line_, 0, 118, 200, 20)
	line_.draw.connect(func(): line_.draw_rect(Rect2(0, 8, 200, 4), Ui.GOLD); line_.draw_colored_polygon(PackedVector2Array([Vector2(88, 10), Vector2(100, -2), Vector2(112, 10), Vector2(100, 22)]), Color("fff1c4")))
	body = Control.new(); body.mouse_filter = Control.MOUSE_FILTER_IGNORE; put(root, body, 0, 0, 1560, 1000)
	var x := bare(func(): toggle(false), 44); put(root, x, X + W - 74, 32, 76, 76); put(x, img(pic("close"), 36, Ui.CREAM), 20, 20)

static func bare(cb: Callable, r := 20) -> Button:
	## a button that only shows itself under the pointer
	var b := btn("", 30, cb); b.add_theme_stylebox_override("normal", StyleBoxEmpty.new()); b.add_theme_stylebox_override("hover", style(Color(Ui.GOLD, 0.14), r, Color(Ui.GOLD, 0.35), 2)); b.add_theme_stylebox_override("pressed", style(Color(Ui.GOLD, 0.30), r)); return b

func place(_dist := 1.75, _drop := 0.0) -> void:
	room.place(); var h := G.rig.head(); var f := G.rig.flat()
	if G.vr: var b := Basis.looking_at(Basis(Vector3.UP, deg_to_rad(-SIDE)) * f, Vector3.UP); global_transform = Transform3D(b, h - b.z * 1.72 - Vector3(0, 0.05, 0))
	else: var b := Basis.looking_at(f, Vector3.UP); global_transform = Transform3D(b, h - b.z * 2.32 + b.x * 0.80)

func toggle(yes: bool, to := -1) -> void:
	if yes == on or busy: return
	busy = true; G.ctl.clear(); Sfx.ui("open" if yes else "close")
	if yes:
		G.paused = true; on = true; G.hud.hint_done("menu"); await G.rig.fade(1.0, 0.10); _seen = G.rig.hold(); room.enter(); place(); _a = 1.0; open(true); show_tab(to if to >= 0 else tab); _first = true; busy = false
		if not G.vr and not G.bot: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		G.rig.fade(0.0, 0.22)
	else:
		open(false); await G.rig.fade(1.0, 0.10); _a = 0.0; visible = false; beam.visible = false; room.leave(); G.rig.resume(_seen); G.save()
		if not G.vr and not G.bot: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		G.ctl.clear(); G.paused = false; busy = false; G.rig.fade(0.0, 0.22)

func tick(dt: float) -> void:
	super(dt)
	if not on or not room.up: _first = true; return
	if tab == 0 and room.isle:
		var o := room.isle; o.hot = "" if inside else o.under(ray_o, ray_d)
		if ray_down and not _held and o.hot != "": pick(o.hot)
		if o.hot == "" and pick_ != "": o.hot = pick_
	_held = ray_down
	if G.ctl.hit("menu") and not _first: toggle(false)
	_first = false

func show_tab(i: int) -> void:
	tab = i
	for c in body.get_children(): c.queue_free()
	for k in tabs.size(): var c := Color("fff3d2") if k == i else Ui.MIST; tabs[k].get_node("I").modulate = c; tabs[k].get_node("L").add_theme_color_override("font_color", c)
	line_.position.x = tabs[i].position.x + 19; var h := G.hero
	if i == 0: room.show_isle()
	else: room.show_who(who if i == 2 and who in G.st.party else h.cur, i == 2)
	match i:
		0: _map()
		1: _log()
		2: _party()
		3: _bag()
		4: _opts()
	draw()

func _head(t: String, sub := "", y := 158.0) -> void:
	put(body, lab(t, 60, Ui.CREAM, "title"), X, y)
	if sub != "": put(body, lab(sub, 28, Ui.MIST, "body"), X + 26 + tw(t, 60, "title"), y + 33)

static func para(t: String, size: int, w: float, c := Ui.MIST, f := "body") -> Label:
	## longer text: broken between words only, as Korean wants it
	var out := ""
	for q in t.split("\n"):
		var row := ""
		for word in q.split(" "):
			var n := word if row == "" else row + " " + word
			if row != "" and tw(n, size, f) > w: out += row + "\n"; row = word
			else: row = n
		out += row + "\n"
	var l := lab(out.trim_suffix("\n"), size, c, f); l.add_theme_constant_override("line_spacing", int(size * 0.16)); return l

static func gem(ic: String, d: float, c: Color, lit := true) -> Panel:
	## an icon on a round stone
	var p := Panel.new(); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; p.add_theme_stylebox_override("panel", style(Color(c.darkened(0.62), 0.95) if lit else Color(1, 1, 1, 0.05), int(d), Color(c, 0.85) if lit else Color(1, 1, 1, 0.16), 2, 0)); p.size = Vector2(d, d); p.custom_minimum_size = p.size
	var k := d * 0.66; put(p, img(pic(ic), k, c.lerp(Color.WHITE, 0.35) if lit else Color(1, 1, 1, 0.35)), (d - k) * 0.5, (d - k) * 0.5); return p

# ------------------------------------------------------------------ 지도
func _map() -> void:
	var L := G.land; var pl := G.main.places; put(body, tag("%d장" % L.n, Ui.GOLD, 28), X, 178); var x := X + 104.0; put(body, lab(L.ko, 66, Ui.CREAM, "title"), x, 150); put(body, lab(L.sub, 30, Ui.MIST, "title"), x + tw(L.ko, 66, "title") + 24, 188)
	var dens: Array = pl.camps.filter(func(c): return not c.wild); var i := 0
	for q: Array in [["sotdae", "솟대", G.st.lit.size(), L.shrines.size(), Color("9ff0d0")], ["chest", "보물함", G.st.chests.size(), pl.chests.size(), Color("ffd98a")], ["seed", "별씨", G.st.seeds.size(), L.seeds, Color("ffe36a")], ["camp", "요괴 소굴", dens.filter(func(c): return c.cleared or G.flag(Camp.flag(c.id))).size() if dens.size() else 0, dens.size(), Color("ff9a86")]]:
		var u := X + i * 361.0; put(body, gem(q[0], 70, q[4]), u, 268); put(body, lab(q[1], 24, Ui.MIST), u + 86, 264); var n := str(q[2]); put(body, lab(n, 38, Ui.CREAM), u + 86, 290); put(body, lab("/ %d" % q[3], 25, Ui.MIST), u + 94 + tw(n, 38), 303); put(body, bar(250, 8, float(q[2]) / maxf(q[3], 1.0), q[4]), u + 86, 342); i += 1
	put(body, rule(W), X, 378); var y := 402.0
	for k: String in L.rank:
		var s: Sotdae = pl.sotdae[k]; var c: Color = G.ELEM[s.el].col; var q: Array = L.shrines[k]; put(body, card(k == pick_), X, y, W, 86); put(body, gem(G.ELEM[s.el].id, 62, c, s.lit), X + 18, y + 12); put(body, lab(q[1], 34, Ui.CREAM if s.lit else Color(Ui.MIST, 0.8)), X + 104, y + 6); put(body, lab(q[0], 25, Ui.MIST, "body"), X + 104, y + 47)
		var far := "%dm" % int(s.global_position.distance_to(G.hero.global_position)); put(body, end(lab(far, 26, Color(Ui.MIST, 0.85)), 140), X + W - 400, y + 26)
		if s.lit: var b := btn("이동", 30, func(): _go(k), true, "sotdae"); b.set_meta("shrine", k); put(body, b, X + W - 226, y + 11, 206, 64); b.mouse_entered.connect(func(): pick_ = k)
		else: put(body, mid(lab("불이 꺼져 있다", 25, Color(Ui.MIST, 0.75)), 206), X + W - 226, y + 27)
		y += 94.0
	x = X + 6
	for q: Array in [["quest", "지금 할 일", Color("ffd257")], ["camp", "요괴 소굴", Color("ff9a86")], ["race", "연 경주", Color("ffb0d0")], ["wind", "하늘 바람길", Color("d6fff2")], ["sail", "하늘배", Color("fff0c8")]]: put(body, img(pic(q[0]), 32, q[2]), x, y + 6); put(body, lab(q[1], 24, Ui.MIST), x + 42, y + 5); x += 92.0 + tw(q[1], 24)

func pick(k: String) -> void:
	## the pin of a shrine on the model: once to choose, once more to go
	if pick_ == k and G.main.places.sotdae[k].lit: _go(k); return
	pick_ = k; Sfx.ui("move"); show_tab(0)

func _go(k: String) -> void:
	await toggle(false); G.main.travel(k)

# ------------------------------------------------------------------ 모험
func _log() -> void:
	_head("모험 일지", "따라갈 이야기를 고르면 길이 표시된다."); if G.quest == null: return
	var cur := G.quest.current(); var act: Array = G.quest.lines.filter(func(l): return l.on and not l.done); var y := 256.0
	for part: Array in [[false, "중심 이야기"], [true, "곁가지 이야기"]]:
		var l: Array = act.filter(func(q): return q.side == part[0])
		if l.is_empty(): continue
		put(body, lab(part[1], 26, Ui.GOLD), X, y); put(body, rule(W - 24 - tw(part[1], 26)), X + 24 + tw(part[1], 26), y + 14); y += 48.0; var two: bool = part[0] and l.size() > 2; var cw := (W - 20.0) * 0.5 if two else W; var i := 0
		for q: QuestLine in l:
			var sel: bool = cur == q; var h := 132.0 if not part[0] else 112.0; var b := btn("", 30, func(): G.quest.follow(q.id); show_tab(1), false, "", 18); b.add_theme_stylebox_override("normal", style(Color(Ui.GOLD, 0.13) if sel else Color(0.62, 0.72, 1.0, 0.05), 18, Ui.GOLD if sel else Color(Ui.GOLD, 0.22), 3 if sel else 1)); put(body, b, X + (i % 2) * (cw + 20.0) if two else X, y, cw, h)
			put(b, gem("quest" if not q.side else "side", h - 48, Color("ffd257") if not q.side else Color("9fd8ff")), 22, 24); var tx := h - 2.0; put(b, lab(q.ko, 36 if not q.side else 32, Ui.CREAM, "title"), tx, 14); var far := "" if q.at == Vector3.INF else "%dm" % int(q.at.distance_to(G.hero.global_position)); var gl := para(q.goal, 26, cw - tx - (190.0 if sel or far != "" else 30.0)); put(b, gl, tx, 66 if not q.side else 58)
			if gl.text.count("\n") > 0: gl.add_theme_font_size_override("font_size", 22); gl.position.y -= 6
			if sel: var t := tag("따라가는 중", Ui.GOLD, 22); put(b, t, cw - 178, 14)
			if far != "": put(b, end(lab(far, 28, Ui.MIST), 150), cw - 176, h - 54)
			i += 1
			if not two or i % 2 == 0: y += h + 14.0
		if two and i % 2 == 1: y += 126.0
		y += 14.0
	if act.is_empty(): put(body, lab("지금은 맡은 일이 없다. 섬을 마음껏 돌아보자.", 32, Ui.MIST, "body"), X, y); y += 70.0
	var dn: Array = G.quest.lines.filter(func(l): return l.done)
	if dn.is_empty() or y > 850.0: return
	var tt := "마친 이야기  %d" % dn.size(); put(body, lab(tt, 26, Ui.GOLD), X, y); put(body, rule(W - 24 - tw(tt, 26)), X + 24 + tw(tt, 26), y + 14); y += 46.0; var k := 0
	for l: QuestLine in dn:
		if y > 900.0: break
		var u := X + (k % 3) * (W / 3.0); put(body, img(pic("check"), 28, Color("9fe0b0")), u + 4, y + 6); put(body, lab(l.ko, 27, Ui.MIST, "title"), u + 44, y); k += 1
		if k % 3 == 0: y += 46.0

# ------------------------------------------------------------------ 동료
func _party() -> void:
	if not who in G.st.party: who = G.hero.cur
	var i: Dictionary = Roster.WHO[who]; var e: Dictionary = G.ELEM[i.el]; var h := G.hero; var c: Color = e.col; var x := X; var all: Array = Roster.all(); var gap := 14.0; var d := minf(116.0, (W - gap * (all.size() - 1)) / all.size())
	for n: String in all:
		var ok: bool = n in G.st.party; var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.disabled = not ok; var k: Color = G.ELEM[Roster.WHO[n].el].col
		for q: Array in [["normal", 0.30 if n != who else 0.75], ["hover", 0.6], ["pressed", 0.8], ["disabled", 0.06]]: b.add_theme_stylebox_override(q[0], style(Color(k.darkened(0.5), q[1]), int(d), Color("fff1c4") if n == who else Color(k, 0.45 if ok else 0.15), 4 if n == who else 2, 0))
		b.add_theme_stylebox_override("focus", StyleBoxEmpty.new()); put(body, b, x, 152, d, d); b.mouse_entered.connect(func(): Sfx.ui("move")); b.pressed.connect(func(): who = n; Sfx.ui("next"); show_tab(2)); var m := img(face(n), d - 8, Color.WHITE if ok else Color(0, 0, 0, 0.6)); put(b, m, 4, 4)
		if n in h.team and ok: put(body, gem(G.ELEM[Roster.WHO[n].el].id, 34, k), x + d - 32, 152 + d - 34)
		x += d + gap
	var y := 288.0; var name_w := tw(i.ko, 76, "title"); put(body, lab(i.ko, 76, Ui.CREAM, "title"), X, y); put(body, lab(i.title, 28, c.lerp(Color.WHITE, 0.45), "title"), X + name_w + 24, y + 20); put(body, tag(e.name, c, 22), X + name_w + 24, y + 58); y += 122.0; const CW := 640.0
	if i.has("about"): var a := para(i.about, 26, CW); put(body, a, X, y); y += 22.0 + 38.0 * (a.text.count("\n") + 1)
	put(body, rule(CW), X, y); y += 26.0; var atk: float = Roster.atk(who, G.st.lvl) * (1.0 + 0.07 * G.st.get("forge", 0))
	for q: Array in [["heart", "체력", "%d / %d" % [h.hp.get(who, 0), h.max_hp(who)], h.hp.get(who, 0.0) / h.max_hp(who), Color("8fdc6a")], ["sword", "공격력", str(int(atk)), clampf(atk / 160.0, 0.05, 1.0), Color("ff9a6a")], ["star", "%d단계" % G.st.lvl, "%d / %d" % [G.st.exp, Roster.need(G.st.lvl)], float(G.st.exp) / Roster.need(G.st.lvl), Color("8fc8ff")]]:
		put(body, img(pic(q[0]), 34, q[4]), X, y + 4); put(body, lab(q[1], 28, Ui.MIST), X + 50, y); put(body, bar(250, 12, q[3], q[4]), X + 184, y + 16); put(body, end(lab(q[2], 28, Ui.CREAM), CW - 446), X + 446, y); y += 50.0
	var feed: Dictionary = G.ELEM[(i.el + 1) % 5]; var beat: Dictionary = G.ELEM[(i.el + 2) % 5]; y += 22.0; put(body, gem(e.id, 58, c), X, y); x = X + 74.0
	for q: Array in [["살리는 기운", feed], ["이기는 기운", beat]]: put(body, lab(q[0], 24, Ui.MIST), x, y + 14); x += tw(q[0], 24) + 14.0; put(body, gem(q[1].id, 58, q[1].col), x, y); put(body, lab(q[1].name, 28, q[1].col.lerp(Color.WHITE, 0.4)), x + 70, y + 10); x += 156.0
	var same: Array = Crew.known(i.el)
	if same.size() > 1:
		if who in h.team: put(body, lab("%s 기운으로 함께 걷는 중" % e.name, 27, c.lerp(Color.WHITE, 0.3)), X, 868)
		else: put(body, btn("함께 가기", 32, func(): Crew.choose(who); Sfx.ui("open"); show_tab(2), true, "party"), X, 850, 300, 76)
	y = 288.0
	for q: Array in [[i.weapon, i.get("blow", "평타"), i.get("blow_d", ""), "", Color("ffe6b0")], [who + "_skill", i.skill, i.skill_d, "기다림 %d초" % i.cd, c], [Ui.burst(who), i.burst, i.burst_d, "기운 %d    기다림 %d초" % [i.cost, i.bcd], c]]:
		var p := card(); put(body, p, X + 690, y, W - 690, 206); put(p, gem(q[0], 104, q[4]), 24, 50); put(p, lab(q[1], 36, Ui.CREAM, "title"), 154, 20)
		if q[3] != "": put(p, end(lab(q[3], 22, Ui.GOLD), 260), W - 690 - 284, 32)
		put(p, para(q[2], 25, W - 690 - 184), 154, 76); y += 220.0

# ------------------------------------------------------------------ 가방
func things() -> Array:
	## [key, icon, name, words, how many, colour]
	var h := G.hero; var l := [["food", "food", "약과", "꿀에 절인 꽃 모양 과자. 하나 먹으면 함께 가는 모두의 체력이 절반쯤 돌아온다.", "%d개" % G.st.food, Color("ffdf9e")], ["coin", "coin", "엽전", "요괴를 물리치거나 보물함을 열면 모인다. 범쇠의 대장간과 만복의 봇짐, 버들의 화덕에서 쓸 수 있다.", "%d냥" % G.st.coin, Color("ffd257")],
		["seed", "seed", "별씨", "밤하늘에서 떨어진 별의 씨앗. 다섯 개를 모아 훈장 어른께 가져가면 숨과 몸을 기를 수 있다.", "%d개" % G.all_seeds(), Color("ffe36a")], ["forge", "forge", "벼린 무기", "대장간에서 벼릴수록 모두의 공격이 매서워진다.", "%d단" % G.st.get("forge", 0), Color("cfe0ff")],
		["breath", "stamina", "숨", "달리고, 벽을 타고, 연으로 나는 기력. 별씨로 기를 수 있다.", "%d" % h.stam_max, Color("bff0a8")], ["vigor", "heart", "몸", "별빛으로 튼튼해진 만큼 모두의 체력이 늘어난다.", "+%d%%" % (6 * G.st.get("vigor", 0)), Color("ff9a9a")], ["kite", "kite", "방패연", "하늬의 손에서 천 번을 난 연. 벼랑 끝에서 뛰어 공중에서 한 번 더 누르면 펼쳐진다.", "", Color("fff0d0")]]
	if G.st.flags.get("charm", false): l.append(["charm", "eye", "별씨 부적", "만복에게서 산 부적. 지도에 별씨가 반짝인다.", "", Color("ffe36a")])
	if G.st.flags.get("ended", false): l.append(["wind", "wind", "용의 바람", "이름을 부르면 서쪽에서 바람이 분다. 하늘연섬의 용이 건넨 숨결.", "", Color("a8f0e0")])
	if G.st.pearls.size(): l.append(["pearl", "water", "바다 진주", "물질로 건진 진주. 영등섬의 상군 할망이 진주의 말을 엮어 준다.", "%d개" % G.st.pearls.size(), Color("ffeeda")])
	for q: Array in [["sumbi", "stamina", "숨비 부적", "덕이 할망이 진주 다섯으로 엮은 부적. 헤엄쳐도 기력이 줄지 않는다.", Color("9fe8ff")], ["shellcord", "shield", "조개 갑옷끈", "덕이 할망이 진주 열로 엮은 끈. 모두가 받는 피해가 줄어든다.", Color("ffd9c8")], ["dragonpearl", "dragon", "용궁 진주", "열여섯 진주가 모여 깨어난 큰 진주. 터뜨리기 기운이 더 빨리 찬다.", Color("d8e6ff")],
			["l2_pebble", "earth", "몽돌이의 조약돌", "숨바꼭질에서 이기고 받은, 세상에서 두 번째로 아끼는 돌. 쥐고 있으면 숨이 길어진다.", Color("ffd98a")], ["l2_ended", "sail", "영등할망의 바람", "사람들의 숨에서 다시 태어난 바람. 귤꽃 냄새가 난다.", Color("ffb8cc")]]:
		if G.flag(q[0]): l.append([q[0], q[1], q[2], q[3], "", q[4]])
	return l

func _bag() -> void:
	_head("가방", "여행길에 지닌 것들"); var l := things(); var sel: Array = l[0]; const D := 196.0; const PX := X + 4 * (D + 16) + 24
	for q: Array in l: if q[0] == item_: sel = q
	for i in 16:
		var x := X + (i % 4) * (D + 16.0); var y := 256.0 + (i / 4) * (D * 0.80 + 14.0); var h := D * 0.80
		if i >= l.size(): put(body, card(false, 16, 0.025), x, y, D, h); continue
		var q: Array = l[i]; var on_: bool = q == sel; var b := btn("", 30, func(): item_ = q[0]; show_tab(3), false, "", 16); b.add_theme_stylebox_override("normal", style(Color(Ui.GOLD, 0.14) if on_ else Color(0.62, 0.72, 1.0, 0.06), 16, Ui.GOLD if on_ else Color(Ui.GOLD, 0.25), 3 if on_ else 1)); put(body, b, x, y, D, h); put(b, img(pic(q[1]), 84, q[5]), (D - 84) * 0.5, 14); put(b, mid(lab(q[4] if q[4] != "" else q[2], 25, Ui.CREAM if q[4] != "" else Ui.MIST), D), 0, h - 46)
	var w := X + W - PX; put(body, card(), PX, 256, w, 668); put(body, gem(sel[1], 168, sel[5]), PX + (w - 168) * 0.5, 290); put(body, mid(lab(sel[2], 50, Ui.CREAM, "title"), w), PX, 474)
	if sel[4] != "": put(body, mid(lab(sel[4], 32, Ui.GOLD), w), PX, 542)
	put(body, rule(w - 80), PX + 40, 600); put(body, para(sel[3], 28, w - 84), PX + 42, 624)
	if sel[0] == "food": put(body, btn("약과 먹기", 34, func(): G.hero.eat(); show_tab(3), true, "food"), PX + (w - 320) * 0.5, 818, 320, 80)

# ------------------------------------------------------------------ 설정
func _opts() -> void:
	var y := Opts.fill(body, X, 164.0, W, func(): show_tab(4)); y += 26.0
	put(body, btn("저장하기", 32, func(): G.save(); await toggle(false); G.hud.feed("save", "여정을 적어 두었다", Ui.GOLD), true, "save"), X, y, 300, 78); put(body, btn("정면 다시 맞추기", 32, func(): G.rig.recenter(); place()), X + 320, y, 400, 78); put(body, btn("처음 화면으로", 32, func(): await toggle(false); G.main.to_title(), false, "door"), X + 740, y, 380, 78)
