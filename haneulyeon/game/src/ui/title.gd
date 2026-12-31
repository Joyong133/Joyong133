class_name Title extends Board
## 첫 화면: the island at dawn, the name in the air, three buttons.

signal chosen(new_game: bool)
const Y := 0.70
var logo: Node3D
var _sure := false
var _t := 0.0

func _ready() -> void:
	setup(Vector2i(900, 620), 0.98); logo = Node3D.new(); add_child(logo)
	var a := Ui.text("하늘연", 0.42, Color("fffaf0"), "title", HORIZONTAL_ALIGNMENT_CENTER, 92); a.outline_size = 10; a.outline_modulate = Color(0.10, 0.20, 0.42, 0.9); logo.add_child(a); var s := Ui.text("다섯 기운의 섬", 0.082, Color("ffe9b8"), "title", HORIZONTAL_ALIGNMENT_CENTER, 92); s.position.y = -0.27; logo.add_child(s)
	for i in 5: var d := Ui.icon(G.ELEM[i].id, 0.072, Color.WHITE, G.ELEM[i].col.darkened(0.25), Color("fff3d0"), 92); logo.add_child(d); d.position = Vector3((i - 2) * 0.115, 0.30, 0)
	logo.position = Vector3(0, Y, 0); _build()

func _build() -> void:
	for c in root.get_children(): c.queue_free()
	var y := 40.0; var has := G.has_save() and G.saved_game()
	if _sure:
		put(root, _centre("처음부터 시작하면 지금까지의 여정이 지워집니다.", 34), 0, 40, 900, 50); put(root, btn("처음부터 시작한다", 40, func(): _go(true), true), 230, 130, 440, 96); put(root, btn("돌아가기", 38, func(): _sure = false; _build()), 230, 246, 440, 86); return
	if has: put(root, btn("이어하기", 46, func(): _go(false), true, "kite"), 230, y, 440, 104); y += 124.0
	put(root, btn("새로 시작", 42 if has else 46, func(): _new(has), not has, "scroll"), 230, y, 440, 96); y += 114.0
	put(root, btn("고개 돌리기: %s" % ("끊어서" if G.opt.turn == "snap" else "부드럽게"), 30, func(): G.opt.turn = "smooth" if G.opt.turn == "snap" else "snap"; _build()), 230, y, 440, 74); y += 90.0
	put(root, btn("그만하기", 30, func(): get_tree().quit()), 230, y, 440, 74); draw()

func _centre(t: String, s: int) -> Label: var l := lab(t, s, Ui.CREAM, "jua"); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.add_theme_color_override("font_outline_color", Color(0.05, 0.08, 0.18, 0.9)); l.add_theme_constant_override("outline_size", 12); return l
func _new(has: bool) -> void:
	if has: _sure = true; _build()
	else: _go(true)
func _go(n: bool) -> void:
	if not on: return
	open(false); Sfx.jingle("start"); chosen.emit(n)
func tick(dt: float) -> void:
	super(dt); _t += dt; logo.visible = visible
	if visible: Ui.set_alpha(logo, _a * clampf(_t * 0.5, 0.0, 1.0)); logo.position.y = Y + 0.012 * sin(_t * 0.8)
