class_name Board extends Node3D
## A flat page in the air: ordinary 2D controls in a sub viewport, worked with a laser from the hand or the desktop mouse.

var vp: SubViewport
var quad: MeshInstance3D
var root: Control
var px := Vector2i(1600, 960)
var wide := 1.9
var beam: MeshInstance3D
var dot: MeshInstance3D
var on := false
var at := Vector2(-1, -1)
var _a := 0.0
var _press := false
var _redraw := 0.0
var _scroll := 0.0
var bot_point := Vector2(-1, -1)     # tests press here
var bot_press := false
var inside := false                  # the pointer is on the page
var ray_o := Vector3.ZERO
var ray_d := Vector3.ZERO
var ray_down := false
var back: MeshInstance3D             # lacquer behind the page

func setup(p: Vector2i, w: float, clear := true, art := "") -> void:
	px = p; wide = w; vp = SubViewport.new(); vp.size = px; vp.transparent_bg = clear; vp.disable_3d = true; vp.gui_embed_subwindows = true; vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; vp.handle_input_locally = true; vp.gui_disable_input = false; add_child(vp)
	root = Control.new(); root.size = Vector2(px); vp.add_child(root)
	quad = Ui.quad(wide, wide * px.y / px.x, Ui.mat("ui_tex", {tex = vp.get_texture()}, 90)); add_child(quad); visible = false
	if art != "": back = Ui.quad(wide, wide * px.y / px.x, Ui.mat("ui_lacquer", {art = load(Ui.DIR + art + ".png")}, 86)); add_child(back); back.position.z = -0.004
	beam = MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(0.0022, 0.0022, 1.0); beam.mesh = bm; beam.material_override = Ui.mat("ui_beam", {}, 96); beam.top_level = true; beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(beam); beam.visible = false
	dot = Ui.quad(0.022, 0.022, Ui.mat("ui_icon", {atlas = load(Ui.DIR + "icons.png"), cell = Vector2(7, 3), tint = Color(1, 1, 1, 0), disc = Color.WHITE, rim = Color("f4b94a"), inset = 0.01, shadow = 0.0}, 97)); add_child(dot); dot.visible = false

func place(dist := 1.7, drop := 0.06) -> void:
	var c := G.rig.cam; var f := G.rig.flat(); global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), c.global_position + f * dist - Vector3(0, drop, 0))
	if not G.vr: var b := c.global_basis.orthonormalized(); global_transform = Transform3D(b, c.global_position - b.z * dist)

func open(yes: bool) -> void:
	on = yes
	if yes: visible = true; draw()

func draw() -> void: vp.render_target_update_mode = SubViewport.UPDATE_ONCE

func tick(dt: float) -> void:
	_a = move_toward(_a, 1.0 if on else 0.0, dt * 6.0); visible = _a > 0.01; quad.material_override.set_shader_parameter("alpha", _a)
	if back: back.material_override.set_shader_parameter("alpha", _a)
	if not visible or not on: beam.visible = false; dot.visible = false; return
	_redraw -= dt
	if _redraw <= 0.0: _redraw = 0.08; draw()
	var o: Vector3; var d: Vector3; var down := false
	if G.vr: o = G.rig.right.global_position; d = -G.rig.right.global_basis.z; down = G.rig.right.get_float("trigger") > 0.5 or G.rig.right.is_button_pressed("ax_button")
	elif G.bot: o = global_position; d = Vector3.ZERO; down = bot_press
	else: var m := get_viewport().get_mouse_position(); o = G.rig.cam.project_ray_origin(m); d = G.rig.cam.project_ray_normal(m); down = Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
	var p := Vector2(-1, -1); var hit := Vector3.ZERO
	if G.bot: p = bot_point
	else:
		var n := global_basis.z.normalized(); var k := d.dot(n)
		if absf(k) > 0.05:
			var s := (global_position - o).dot(n) / k
			if s > 0.0: hit = o + d * s; var q := global_transform.affine_inverse() * hit; p = Vector2(q.x / wide + 0.5, 0.5 - q.y / (wide * px.y / px.x)) * Vector2(px)
	ray_o = o; ray_d = d; ray_down = down; inside = p.x >= 0.0 and p.y >= 0.0 and p.x < px.x and p.y < px.y; beam.visible = G.vr; dot.visible = G.vr and inside
	if G.vr: var L := o.distance_to(hit) if inside else 1.6; beam.global_transform = Transform3D(G.rig.right.global_basis.orthonormalized() * Basis.from_scale(Vector3(1, 1, L)), o + d * L * 0.5); dot.position = global_transform.affine_inverse() * hit + Vector3(0, 0, 0.002)
	if not inside and not _press: return
	if p != at: var e := InputEventMouseMotion.new(); e.position = p; e.global_position = p; e.relative = p - at; e.button_mask = MOUSE_BUTTON_MASK_LEFT if _press else 0; at = p; vp.push_input(e, true); draw()
	if down != _press:
		_press = down; var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = down; e.position = p; e.global_position = p; e.button_mask = MOUSE_BUTTON_MASK_LEFT if down else 0; vp.push_input(e, true); draw(); _redraw = 0.03
	var r := G.rig.right.get_vector2("primary").y if G.vr else 0.0; _scroll -= dt
	if absf(r) > 0.4 and _scroll <= 0.0: _scroll = 0.07; wheel(r > 0.0)

func wheel(up: bool) -> void:
	for d in [true, false]: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_WHEEL_UP if up else MOUSE_BUTTON_WHEEL_DOWN; e.pressed = d; e.position = at; e.global_position = at; vp.push_input(e, true)
	draw()

# ------------------------------------------------------------------ control helpers
static func lab(t: String, size: int, c := Color.WHITE, f := "ui", wrap := false) -> Label:
	var l := Label.new(); l.text = t; l.add_theme_font_override("font", Ui.font(f)); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", c); l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if wrap: l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l

static func style(c: Color, r := 16, line := Color(0, 0, 0, 0), w := 2, pad := 14) -> StyleBoxFlat:
	var s := StyleBoxFlat.new(); s.bg_color = c; s.set_corner_radius_all(r); s.anti_aliasing_size = 1.2; s.corner_detail = 12; s.set_content_margin_all(pad)
	if line.a > 0.0: s.border_color = line; s.set_border_width_all(w)
	return s

static func btn(t: String, size: int, cb: Callable, main := false, ic := "", r := 60) -> Button:
	## main: a slip of ivory paper; otherwise a thin gold line on the lacquer
	var b := Button.new(); b.text = t; b.add_theme_font_override("font", Ui.font("ui")); b.add_theme_font_size_override("font_size", size); b.focus_mode = Control.FOCUS_NONE
	var n := style(Ui.IVORY, r) if main else style(Color(0.62, 0.72, 1.0, 0.055), r, Color(Ui.GOLD, 0.42), 2); var h := style(Color("fffaf0"), r, Ui.GOLD, 4) if main else style(Color(Ui.GOLD, 0.20), r, Ui.GOLD, 3); var p := style(Color("e5d3a6"), r, Color.WHITE, 4) if main else style(Color(Ui.GOLD, 0.36), r, Ui.CREAM, 3)
	for q: Array in [["normal", n], ["hover", h], ["pressed", p], ["disabled", style(Color(1, 1, 1, 0.03), r, Color(1, 1, 1, 0.08), 2)], ["focus", StyleBoxEmpty.new()]]: b.add_theme_stylebox_override(q[0], q[1])
	var fc := Ui.INK if main else Ui.CREAM
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]: b.add_theme_color_override(k, fc)
	b.add_theme_color_override("font_disabled_color", Color(0.62, 0.68, 0.80, 0.55))
	if ic != "": b.icon = pic(ic); b.expand_icon = true; b.add_theme_constant_override("icon_max_width", int(size * 1.35)); b.add_theme_constant_override("h_separation", 10); for k in ["icon_normal_color", "icon_hover_color", "icon_pressed_color"]: b.add_theme_color_override(k, fc)
	b.mouse_entered.connect(func(): Sfx.ui("move")); b.pressed.connect(func(): Sfx.ui("next"); cb.call()); return b

static func card(sel := false, r := 18, a := 0.05) -> Panel:
	var p := Panel.new(); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; p.add_theme_stylebox_override("panel", style(Color(Ui.GOLD, 0.13) if sel else Color(0.62, 0.72, 1.0, a), r, Ui.GOLD if sel else Color(Ui.GOLD, 0.22), 3 if sel else 1, 0)); return p

static func bar(w: float, h: float, k: float, c: Color) -> Panel:
	var p := Panel.new(); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; p.add_theme_stylebox_override("panel", style(Color(0, 0, 0, 0.55), int(h), Color(1, 1, 1, 0.10), 1, 0)); p.custom_minimum_size = Vector2(w, h); p.size = Vector2(w, h)
	if k > 0.0: var f := Panel.new(); f.mouse_filter = Control.MOUSE_FILTER_IGNORE; f.add_theme_stylebox_override("panel", style(c, int(h), Color(0, 0, 0, 0), 0, 0)); p.add_child(f); f.position = Vector2(2, 2); f.size = Vector2(maxf((w - 4) * clampf(k, 0.0, 1.0), h - 4), h - 4)
	return p

static func rule(w: float, c := Color(0.94, 0.81, 0.55, 0.55)) -> Control:
	## a thin line that ends in a small diamond
	var r := Control.new(); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.custom_minimum_size = Vector2(w, 8); r.draw.connect(func(): r.draw_rect(Rect2(0, 3.5, w - 14, 1.6), Color(c, c.a * 0.8)); r.draw_colored_polygon(PackedVector2Array([Vector2(w - 12, 4), Vector2(w - 6, -2), Vector2(w, 4), Vector2(w - 6, 10)]), c)); return r

static func tag(t: String, c: Color, size := 24) -> PanelContainer:
	var p := PanelContainer.new(); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; var s := style(Color(c.darkened(0.5), 0.55), 40, Color(c, 0.8), 2, 6); s.content_margin_left = 18; s.content_margin_right = 18; s.content_margin_top = 3; s.content_margin_bottom = 4; p.add_theme_stylebox_override("panel", s); p.add_child(lab(t, size, c.lerp(Color.WHITE, 0.45))); return p

static func pic(n: String) -> AtlasTexture:
	var a := AtlasTexture.new(); a.atlas = load(Ui.DIR + "icons.png"); a.region = Rect2(Ui.cell(n) * 128.0, Vector2(128, 128)); a.filter_clip = true; return a

static func face(n: String) -> AtlasTexture:
	var a := AtlasTexture.new(); a.atlas = load(Ui.DIR + "faces.png"); a.region = Rect2(Ui.face_cell(n) * 256.0, Vector2(256, 256)); return a

static func img(t: Texture2D, w: float, c := Color.WHITE) -> TextureRect:
	var r := TextureRect.new(); r.texture = t; r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; r.custom_minimum_size = Vector2(w, w); r.size = Vector2(w, w); r.modulate = c; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; return r

static func put(p: Control, c: Control, x: float, y: float, w := 0.0, h := 0.0) -> Control:
	p.add_child(c); c.position = Vector2(x, y)
	if w > 0.0: c.size = Vector2(w, h if h > 0.0 else c.size.y); c.custom_minimum_size = Vector2(w, h)
	if c is Button and c.icon and c.text != "" and w > 0.0:             # picture and words stand together in the middle
		var fs: int = c.get_theme_font_size("font_size"); var iw := minf(c.get_theme_constant("icon_max_width"), h - 12.0); var all := iw + c.get_theme_constant("h_separation") + tw(c.text, fs); c.alignment = HORIZONTAL_ALIGNMENT_LEFT
		for k in ["normal", "hover", "pressed", "disabled"]: var s: StyleBox = c.get_theme_stylebox(k); s.content_margin_left = maxf((w - all) * 0.5 - 2.0, 12.0); s.content_margin_top = 6.0; s.content_margin_bottom = 6.0
	return c

static func mid(l: Label, w: float) -> Label: l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.custom_minimum_size.x = w; l.size.x = w; return l
static func end(l: Label, w: float) -> Label: l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; l.custom_minimum_size.x = w; l.size.x = w; return l
static func tw(t: String, size: int, f := "ui") -> float: return Ui.font(f).get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
