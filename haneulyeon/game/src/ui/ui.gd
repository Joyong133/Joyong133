class_name Ui
## Building blocks for the interface: text, icons, panels and button glyphs as plain 3D quads.

const DIR := "res://assets/ui/"
const NAMES := ["wood", "fire", "earth", "metal", "water", "sword", "seed", "coin",
	"hani_skill", "danhwi_skill", "mujin_skill", "eunbyeol_skill", "seolha_skill", "food", "kite", "stamina",
	"dragon", "danhwi_burst", "mujin_burst", "eunbyeol_burst", "seolha_burst", "chest", "lantern", "race",
	"quest", "side", "sotdae", "npc", "camp", "wind", "mask", "arrow",
	"b_a", "b_b", "b_x", "b_y", "t_l", "t_r", "g_l", "g_r",
	"s_l", "s_r", "c_l", "c_r", "b_menu", "key", "mouse", "lock",
	"map", "scroll", "party", "bag", "gear", "book", "save", "door",
	"hwando", "woldo", "brush", "mallet", "gakgung", "shield", "heart", "check",
	"up", "forge", "eye", "sail", "isle", "close", "star", "flower",
	"yeoul_skill", "yeoul_burst", "jaksal", "hojin_skill", "hojin_burst", "chong", "dodam_skill", "dodam_burst",
	"twin", "bari_skill", "bari_burst", "fan", "gangrim_skill", "gangrim_burst", "great", "cook", "fish", "claw", "bell", "sled"]
const FACES := ["hani", "danhwi", "mujin", "eunbyeol", "seolha", "bari", "gangrim", "dodam", "hojin", "yeoul"]
const GOLD := Color("efcf8c")
const CREAM := Color("fdf4e0")
const IVORY := Color("f3e8cd")           # paper of buttons and chosen things
const MIST := Color("b9c5de")            # quieter text
const INK := Color("1d2642")
const VR := {move = "s_l", look = "s_r", jump = "b_a", dash = "b_b", atk = "t_r", skill = "g_r", burst = "t_l", wheel = "g_l", act = "b_x", menu = "b_y", lock = "c_r"}
const PC := {move = "WASD", look = "마우스", jump = "Space", dash = "Shift", atk = "클릭", skill = "E", burst = "Q", wheel = "Tab", act = "F", menu = "Esc", lock = "R", food = "Z", map = "M"}
static var _font := {}
static var _quad := {}
static var _sh := {}

static func font(k := "ui") -> Font:        # ui labels and numbers, body longer texts, title names and headings
	if not _font.has(k):
		var p: String = {ui = "IBMPlexSansKR-SemiBold", body = "IBMPlexSansKR-Medium", title = "GowunBatang-Bold"}[k]; _font[k] = load("res://assets/fonts/%s.ttf" % p)
	return _font[k]

static func face_cell(n: String) -> Vector2: var i := maxi(FACES.find(n), 0); return Vector2(i % 5, i / 5)
static func burst(n: String) -> String: return "dragon" if n == "hani" else n + "_burst"
static func cell(n: String) -> Vector2:
	var i := maxi(NAMES.find(n), 0); return Vector2(i % 8, i / 8)

static func mat(sh: String, p := {}, pri := 60) -> ShaderMaterial:
	if not _sh.has(sh): _sh[sh] = load("res://shaders/%s.gdshader" % sh)
	var m := ShaderMaterial.new(); m.shader = _sh[sh]; m.render_priority = pri
	for k in p: m.set_shader_parameter(k, p[k])
	return m

static func quad(w: float, h: float, m: Material) -> MeshInstance3D:
	var k := Vector2(w, h)
	if not _quad.has(k): var q := QuadMesh.new(); q.size = k; _quad[k] = q
	var i := MeshInstance3D.new(); i.mesh = _quad[k]; i.material_override = m; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.extra_cull_margin = 0.5
	return i

static func icon(n: String, size: float, tint := Color.WHITE, disc := Color(0, 0, 0, 0), rim := Color(0, 0, 0, 0), pri := 62) -> MeshInstance3D:
	return quad(size, size, mat("ui_icon", {atlas = load(DIR + "icons.png"), cell = cell(n), tint = tint, disc = disc, rim = rim, inset = 0.70 if disc.a > 0.0 else 1.0}, pri))

static func face(n: String, size: float, pri := 62) -> MeshInstance3D:
	var c: Color = G.ELEM[Roster.WHO[n].el].col
	return quad(size, size, mat("ui_icon", {atlas = load(DIR + "faces.png"), cells = Vector2(5, 2), cell = face_cell(n), disc = c.darkened(0.25), rim = GOLD, inset = 1.0, shadow = 0.0, pop = 1.0}, pri))

static func panel(w: float, h: float, kind := 0, pri := 58) -> MeshInstance3D:        # 0 plate, 1 band, 2 pill, 3 plate that fades to the right
	return quad(w, h, mat("ui_panel", {size = Vector2(w, h), kind = kind, radius = minf(0.022, h * 0.5) if kind in [0, 3] else h * 0.5 - 0.002}, pri))

static func text(s: String, h: float, c := Color.WHITE, f := "ui", align := HORIZONTAL_ALIGNMENT_CENTER, pri := 64) -> Label3D:
	var l := Label3D.new(); l.font = font(f); l.font_size = 52; l.pixel_size = h / 52.0; l.outline_size = 12; l.modulate = c; l.outline_modulate = Color(0.03, 0.05, 0.10, 0.72)
	l.no_depth_test = true; l.shaded = false; l.double_sided = false; l.render_priority = pri; l.outline_render_priority = pri - 1; l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	l.horizontal_alignment = align; l.text = s; l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; l.line_spacing = 4.0
	return l

static func wrap(s: String, w: float, h: float, f := "body") -> String:
	## break lines at spaces only: Korean words stay whole.  w = width in metres, h = text height in metres
	var fo := font(f); var most := w / (h / 52.0); var out := ""
	for para in s.split("\n"):
		var line := ""
		for word in para.split(" "):
			var t := word if line == "" else line + " " + word
			if line != "" and fo.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 52).x > most: out += line + "\n"; line = word
			else: line = t
		out += line + "\n"
	return out.trim_suffix("\n")

static func width(s: String, h: float, f := "ui") -> float:
	return font(f).get_multiline_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 52).x * h / 52.0

static func light(p: MeshInstance3D, on: bool) -> void:
	## a pill that is chosen turns to paper
	var m := p.material_override; m.set_shader_parameter("top", Color(0.985, 0.955, 0.875, 0.98) if on else Color(0.060, 0.088, 0.185, 0.90)); m.set_shader_parameter("bottom", Color(0.920, 0.860, 0.740, 0.98) if on else Color(0.030, 0.042, 0.095, 0.92)); m.set_shader_parameter("line", Color(1.0, 0.97, 0.88, 1.0) if on else Color(GOLD, 0.6))

static func glyph(act: String, size: float) -> Node3D:
	## the button that does this, for the controls in use
	if G.vr or G.opt.get("glyphs", "") == "vr": return icon(VR.get(act, "b_x"), size)
	var n := Node3D.new(); var t: String = PC.get(act, act); var w := maxf(size, width(t, size * 0.5) + size * 0.44)
	var p := panel(w, size, 0, 61); p.material_override.set_shader_parameter("radius", size * 0.24); p.material_override.set_shader_parameter("top", Color(0.98, 0.96, 0.90, 0.96)); p.material_override.set_shader_parameter("bottom", Color(0.84, 0.82, 0.78, 0.96)); p.material_override.set_shader_parameter("line", Color(0.2, 0.25, 0.4, 0.9))
	n.add_child(p); var l := text(t, size * 0.5, INK); l.outline_size = 0; n.add_child(l); n.set_meta("w", w)
	return n

static func glyph_w(act: String, size: float) -> float:
	if G.vr or G.opt.get("glyphs", "") == "vr": return size
	var t: String = PC.get(act, act); return maxf(size, width(t, size * 0.5) + size * 0.44)

static func set_alpha(n: Node, a: float) -> void:
	## fade a whole group; labels keep their own colours
	if n is Label3D: n.transparency = 1.0 - a; n.modulate.a = a * n.get_meta("a", 1.0); n.outline_modulate.a = 0.72 * a * n.get_meta("a", 1.0)
	elif n is MeshInstance3D and n.material_override is ShaderMaterial: n.material_override.set_shader_parameter("alpha", a * n.get_meta("a", 1.0))
	for c in n.get_children(): set_alpha(c, a)
