class_name Title extends Board
## 첫 화면: the land at dawn, the name in mother-of-pearl, and where to go from here.

signal chosen(r: Dictionary)         # {fresh, land}
var logo: MeshInstance3D
var page := "main"                   # main, sure, lands, opts
var _t := 0.0

func _ready() -> void:
	setup(Vector2i(1560, 1000), 1.90, true, "board"); logo = Ui.quad(1.44, 1.44 * 860.0 / 1500.0, Ui.mat("ui_logo", {tex = load(Ui.DIR + "logo.png")}, 92)); add_child(logo); logo.position = Vector3(0.02, 0.40, 0.01); show_page("main")

func show_page(k: String) -> void:
	page = k; back.visible = k in ["lands", "opts"]; logo.visible = k in ["main", "sure"]
	for c in root.get_children(): c.queue_free()
	match k:
		"main": _main()
		"sure": _sure()
		"lands": _lands()
		"opts": _opts()
	draw()

static func pill(t: String, size: int, cb: Callable, main := false, ic := "") -> Button:
	## a button that floats in front of the landscape and carries its own ground
	var b := btn(t, size, cb, main, ic)
	if not main: b.add_theme_stylebox_override("normal", style(Color(0.035, 0.055, 0.12, 0.80), 60, Color(Ui.GOLD, 0.75), 2)); b.add_theme_stylebox_override("hover", style(Color(0.16, 0.17, 0.24, 0.92), 60, Color("fff1c4"), 3))
	return b

func _main() -> void:
	var has := G.has_save() and G.saved_game(); var y := 520.0; const PW := 460.0; const PX := (1560.0 - PW) * 0.5
	if has: put(root, pill("이어하기", 46, func(): _go({fresh = false, land = G.saved_land()}), true, "kite"), PX, y, PW, 108); y += 124.0
	put(root, pill("새로 시작", 40 if has else 46, func(): show_page("sure") if has else _go({fresh = true, land = "l1"}), not has, "scroll"), PX, y, PW, 90 if has else 108); y += 106.0 if has else 124.0
	if Land.ALL.filter(func(k): return Land.known(k)).size() > 1: put(root, pill("장 선택", 40, func(): show_page("lands"), false, "isle"), PX, y, PW, 90); y += 106.0
	put(root, pill("설정", 32, func(): show_page("opts"), false, "gear"), PX, y, PW * 0.5 - 8, 76); put(root, pill("그만하기", 32, func(): get_tree().quit(), false, "door"), PX + PW * 0.5 + 8, y, PW * 0.5 - 8, 76)

func _sure() -> void:
	var p := Panel.new(); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; p.add_theme_stylebox_override("panel", style(Color(0.035, 0.055, 0.12, 0.86), 28, Color(Ui.GOLD, 0.7), 2, 0)); put(root, p, 330, 520, 900, 340)
	put(root, mid(lab("처음부터 시작할까요?", 44, Ui.CREAM, "title"), 900), 330, 552); put(root, mid(lab("지금까지의 여정은 지워집니다.", 30, Ui.MIST, "body"), 900), 330, 622)
	put(root, pill("돌아가기", 36, func(): show_page("main"), true), 380, 712, 390, 92); put(root, pill("처음부터 시작한다", 36, func(): _go({fresh = true, land = "l1"})), 790, 712, 390, 92)

func _top(t: String, sub: String) -> void:
	put(root, lab(t, 56, Ui.CREAM, "title"), 70, 34); put(root, lab(sub, 27, Ui.MIST, "body"), 98 + tw(t, 56, "title"), 64); var x := Menu.bare(func(): show_page("main"), 44); put(root, x, 1422, 32, 76, 76); put(x, img(pic("close"), 36, Ui.CREAM), 20, 20)

# ------------------------------------------------------------------ 장 선택
func _lands() -> void:
	## three painted cards, the whole picture of an island with its name at the foot
	_top("장 선택", "어느 섬으로 떠날까요?"); var d: Dictionary = G._read().get("st", {}); var has: bool = d.get("begun", false); const CW := 458.0; const CH := 752.0; var x := 64.0
	var g := Gradient.new(); g.offsets = PackedFloat32Array([0.0, 0.34, 0.62, 1.0]); g.colors = PackedColorArray([Color(0.02, 0.04, 0.12, 0.0), Color(0.02, 0.04, 0.12, 0.62), Color(0.02, 0.04, 0.12, 0.88), Color(0.02, 0.03, 0.09, 0.96)]); var gt := GradientTexture2D.new(); gt.gradient = g; gt.fill_to = Vector2(0, 1); gt.width = 4; gt.height = 256
	for i in Land.ALL.size():
		var k: String = Land.ALL[i]; var here := Land.known(k); var b := btn("", 30, func(): _go({fresh = not has, land = k}), false, "", 26); b.disabled = not here; b.add_theme_stylebox_override("normal", style(Color(0.62, 0.72, 1.0, 0.10), 26, Color(Ui.GOLD, 0.60), 2)); put(root, b, x, 166, CW, CH); x += CW + 29.0
		if not here: put(b, mid(lab("%d장" % (i + 1), 40, Color(Ui.MIST, 0.6), "title"), CW), 0, 340); continue
		var L := Land.make(k); var f := L.path("card.png"); var r := Panel.new(); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW; r.add_theme_stylebox_override("panel", style(Color(0.10, 0.14, 0.26), 19, Color(0, 0, 0, 0), 0, 0)); put(b, r, 8, 8, CW - 16, CH - 16)
		if ResourceLoader.exists(f): var im := img(load(f), CW - 16); im.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; put(r, im, 0, 0, CW - 16, CH - 16)
		var sh := img(gt, CW - 16); sh.stretch_mode = TextureRect.STRETCH_SCALE; put(r, sh, 0, 286, CW - 16, CH - 302)
		b.mouse_entered.connect(func(): r.self_modulate = Color(1.3, 1.3, 1.3); r.modulate = Color(1.10, 1.10, 1.08)); b.mouse_exited.connect(func(): r.self_modulate = Color.WHITE; r.modulate = Color.WHITE)
		put(b, tag("%d장" % L.n, Ui.GOLD, 27), 24, 24); put(b, mid(lab(L.ko, 58, Ui.CREAM, "title"), CW), 0, 398); put(b, mid(lab(L.sub, 27, Ui.GOLD, "title"), CW), 0, 474); var a := Menu.para(L.about, 24, CW - 76); put(b, a, 38, 520)
		var q: Dictionary = d if d.get("land", "l1") == k else d.get("lands", {}).get(k, {}); var lit: int = q.get("lit", []).size() if has else 0; var done: bool = int(q.get("quest", {}).get("side", {}).get("main", 0)) >= 99 if has else false
		for e in 5: var j := Menu.gem(G.ELEM[e].id, 34, G.ELEM[e].col, L.shrines.keys().any(func(n): return L.shrines[n][2] == e and n in q.get("lit", [])) if has else false); put(b, j, CW * 0.5 + (e - 2) * 46 - 17, 652)
		var s := "이야기를 마쳤다" if done else ("여행하는 중" if has and (lit > 0 or d.get("land", "l1") == k) else "아직 가 보지 않은 섬"); put(b, mid(lab(s, 23, Color("a8f0d0") if done else (Ui.CREAM if lit > 0 else Color(Ui.MIST, 0.8))), CW), 0, 702)

# ------------------------------------------------------------------ 설정
func _opts() -> void: _top("설정", ""); Opts.fill(root, 64, 176, 1432, func(): show_page("opts"))

func _go(r: Dictionary) -> void:
	if not on: return
	open(false); Sfx.jingle("start"); chosen.emit(r)

func tick(dt: float) -> void:
	super(dt); _t += dt
	if visible: var m := logo.material_override; m.set_shader_parameter("alpha", _a * clampf(_t * 0.6, 0.0, 1.0)); m.set_shader_parameter("clock", _t); logo.position.y = 0.40 + 0.008 * sin(_t * 0.8)
