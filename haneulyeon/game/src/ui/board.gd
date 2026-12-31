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
var _rel := Transform3D()          # where the page hangs, seen from the rig
var bot_point := Vector2(-1, -1)     # tests press here
var bot_press := false

func setup(p: Vector2i, w: float, clear := true) -> void:
	px = p; wide = w; vp = SubViewport.new(); vp.size = px; vp.transparent_bg = clear; vp.disable_3d = true; vp.gui_embed_subwindows = true; vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; vp.handle_input_locally = true; vp.gui_disable_input = false; add_child(vp)
	root = Control.new(); root.size = Vector2(px); vp.add_child(root)
	quad = Ui.quad(wide, wide * px.y / px.x, Ui.mat("ui_tex", {tex = vp.get_texture()}, 90)); add_child(quad); visible = false
	beam = MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(0.0022, 0.0022, 1.0); beam.mesh = bm; beam.material_override = Ui.mat("ui_beam", {}, 96); beam.top_level = true; beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(beam); beam.visible = false
	dot = Ui.quad(0.022, 0.022, Ui.mat("ui_icon", {atlas = load(Ui.DIR + "icons.png"), cell = Vector2(7, 3), tint = Color(1, 1, 1, 0), disc = Color.WHITE, rim = Color("f4b94a"), inset = 0.01, shadow = 0.0}, 97)); add_child(dot); dot.visible = false

func place(dist := 1.7, drop := 0.06) -> void:
	var c := G.rig.cam; var f := G.rig.flat(); global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), c.global_position + f * dist - Vector3(0, drop, 0))
	if not G.vr: var b := c.global_basis.orthonormalized(); global_transform = Transform3D(b, c.global_position - b.z * dist)
	_rel = G.rig.global_transform.affine_inverse() * global_transform

func hang() -> void:
	## the page keeps its place in the room around the viewer when a setting moves the view through the world
	if visible: global_transform = G.rig.global_transform * _rel

func open(yes: bool) -> void:
	on = yes
	if yes: visible = true; draw()

func draw() -> void: vp.render_target_update_mode = SubViewport.UPDATE_ONCE

func tick(dt: float) -> void:
	_a = move_toward(_a, 1.0 if on else 0.0, dt * 6.0); visible = _a > 0.01; quad.material_override.set_shader_parameter("alpha", _a)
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
	var inside := p.x >= 0.0 and p.y >= 0.0 and p.x < px.x and p.y < px.y; beam.visible = G.vr; dot.visible = G.vr and inside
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
static func lab(t: String, size: int, c := Color.WHITE, f := "jua", wrap := false) -> Label:
	var l := Label.new(); l.text = t; l.add_theme_font_override("font", Ui.font(f)); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", c); l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if wrap: l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l

static func style(c: Color, r := 16, line := Color(0, 0, 0, 0), w := 2, pad := 14) -> StyleBoxFlat:
	var s := StyleBoxFlat.new(); s.bg_color = c; s.set_corner_radius_all(r); s.anti_aliasing_size = 1.2; s.corner_detail = 10; s.set_content_margin_all(pad)
	if line.a > 0.0: s.border_color = line; s.set_border_width_all(w)
	return s

static func btn(t: String, size: int, cb: Callable, main := false, ic := "") -> Button:
	var b := Button.new(); b.text = t; b.add_theme_font_override("font", Ui.font("jua")); b.add_theme_font_size_override("font_size", size); b.focus_mode = Control.FOCUS_NONE
	var a := Color("f0c868") if main else Color(0.13, 0.18, 0.31, 0.92); var h := Color("ffe29a") if main else Color(0.22, 0.30, 0.50, 0.97)
	b.add_theme_stylebox_override("normal", style(a, 18, Color(0.95, 0.82, 0.52, 0.0 if main else 0.45))); b.add_theme_stylebox_override("hover", style(h, 18, Color(1.0, 0.90, 0.62, 1.0), 3)); b.add_theme_stylebox_override("pressed", style(h.darkened(0.12), 18, Color.WHITE, 3)); b.add_theme_stylebox_override("disabled", style(Color(0.10, 0.12, 0.19, 0.7), 18)); b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	var fc := Color("2a2140") if main else Color("fff6e2")
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]: b.add_theme_color_override(k, fc)
	b.add_theme_color_override("font_disabled_color", Color(0.5, 0.54, 0.62))
	if ic != "": b.icon = pic(ic); b.expand_icon = true; b.add_theme_constant_override("icon_max_width", int(size * 1.35)); b.add_theme_constant_override("h_separation", 10); for k in ["icon_normal_color", "icon_hover_color", "icon_pressed_color"]: b.add_theme_color_override(k, fc)
	b.mouse_entered.connect(func(): Sfx.ui("move")); b.pressed.connect(func(): Sfx.ui("next"); cb.call()); return b

static func pic(n: String) -> AtlasTexture:
	var a := AtlasTexture.new(); a.atlas = load(Ui.DIR + "icons.png"); a.region = Rect2(Ui.cell(n) * 128.0, Vector2(128, 128)); a.filter_clip = true; return a

static func face(n: String) -> AtlasTexture:
	var a := AtlasTexture.new(); a.atlas = load(Ui.DIR + "faces.png"); a.region = Rect2(Ui.FACES.find(n) * 256, 0, 256, 256); return a

static func img(t: Texture2D, w: float, c := Color.WHITE) -> TextureRect:
	var r := TextureRect.new(); r.texture = t; r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; r.custom_minimum_size = Vector2(w, w); r.size = Vector2(w, w); r.modulate = c; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; return r

static func put(p: Control, c: Control, x: float, y: float, w := 0.0, h := 0.0) -> Control:
	p.add_child(c); c.position = Vector2(x, y)
	if w > 0.0: c.size = Vector2(w, h if h > 0.0 else c.size.y); c.custom_minimum_size = Vector2(w, h)
	return c
