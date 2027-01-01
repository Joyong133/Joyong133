extends Node3D
## Autoload "Fx": pooled spell effects, dust, numbers. Everything is a mesh plus one animated shader value, so a burst costs one draw call.
## The shapes are painted (tools/uigen/fxart.py), a hand for every element: strokes of wind, tongues of flame, ink and gold, blades of light, splashes.

const LOOK := [                 # deep, colour, core
	[Color("0f5a46"), Color("3fd6a0"), Color("f2fff4")], [Color("8f1a10"), Color("ff7a2c"), Color("fff3c8")], [Color("141014"), Color("5b4a3a"), Color("ffd257")],
	[Color("7b86b8"), Color("dfe6ff"), Color.WHITE], [Color("1a5a9c"), Color("5fc4f4"), Color("f4fdff")]]
const GOLD := [Color("8a5a14"), Color("ffbe4a"), Color("fff3c8")]       # the light of the earth; its strokes are ink
const USUAL := {tile = 2.0, hug = 0.0, fill = 0.0}
const INK := {deep = Color("171a3c"), col = Color("ffb23e"), core = Color("fffbea"), solid = 1.0}       # gold on lacquer, for the signs of the tiger
const SPRAY := [2, 1, 0, 5, 4, 1]                                       # what flies about: leaves, sparks, blots, stars, drops

var _pool := {}
var _live: Array = []           # [node, mat, t, dur, grow from, grow to, follow, offset, spin, pool, rise, size]
var _mesh := {}
var _nums: Array[Label3D] = []
var _nl: Array = []
var _noise: Texture2D
var _tex := {}                  # what every spell material needs to be given
var _shell: MeshInstance3D
var _loose: Array[Node] = []
var _light_t := 0.0
var _light_d := 1.0
var _light_c := Color.BLACK
var _light_p := Vector4.ZERO
var ember_p := Vector4.ZERO      # the fire or lamp nearby, set by air.gd
var ember_c := Color.BLACK
var _shown_p := Vector4.ZERO
var _shown_c := Color.BLACK

func _ready() -> void:
	_noise = load("res://assets/world/noise.png"); _tex = {noise = _noise, shapes = load("res://assets/fx/fx_shapes.png"), circles = load("res://assets/fx/fx_circles.png"), spirits = load("res://assets/fx/fx_spirits.png")}
	_mesh.arc = _arc(); _mesh.ring = _ring(); _mesh.cup = _tube(0.84, 1.10, 32, 5); _mesh.cone = _tube(0.35, 1.0, 24, 6); _mesh.disc = _disc(); _mesh.sheet = _sheet(); _mesh.quad = QuadMesh.new(); _mesh.quad.size = Vector2(2, 2)
	var sp := SphereMesh.new(); sp.radial_segments = 24; sp.rings = 12; sp.radius = 1.0; sp.height = 2.0; _mesh.shell = sp
	_mesh.beam = _beam(); _mesh.motes = _motes(26, 0.0); _mesh.up = _motes(26, 0.8); _mesh.flat = _motes(22, -1.0)
	var f: Font = load("res://assets/fonts/IBMPlexSansKR-SemiBold.ttf")
	for i in 18:
		var l := Label3D.new(); l.font = f; l.font_size = 72; l.outline_size = 20; l.pixel_size = 0.0042; l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.no_depth_test = true; l.visible = false; l.render_priority = 50; l.outline_render_priority = 49; l.shaded = false; add_child(l); _nums.append(l)

func _process(dt: float) -> void:
	for i in range(_live.size() - 1, -1, -1):
		var e: Array = _live[i]; e[2] += dt / e[3]
		var n: MeshInstance3D = e[0]
		if e[2] >= 1.0 or (e[6] != null and not is_instance_valid(e[6])): n.visible = false; _pool[e[9]].append(n); _live.remove_at(i); continue
		e[1].set_shader_parameter("t", e[2])
		if e[4] != e[5]: n.scale = e[11] * lerpf(e[4], e[5], 1.0 - pow(1.0 - e[2], 2.2))
		if e[10] != 0.0: n.position.y += e[10] * dt
		if e[6]: n.global_position = e[6].global_position + e[7]
		if e[8] != 0.0: n.rotate_y(e[8] * dt)
	for i in range(_nl.size() - 1, -1, -1):
		var q: Array = _nl[i]; q[1] += dt; var l: Label3D = q[0]
		var k: float = q[1] / 0.85
		if k >= 1.0: l.visible = false; _nums.append(l); _nl.remove_at(i); continue
		l.position += q[2] * dt; q[2].y -= 3.4 * dt
		l.scale = Vector3.ONE * q[3] * (1.0 + 0.7 * maxf(0.0, 1.0 - k * 7.0)); l.modulate.a = smoothstep(1.0, 0.7, k); l.outline_modulate.a = l.modulate.a
	var lc := ember_c; var lp := ember_p
	if _light_t > 0.0:
		_light_t -= dt; var f := _light_c * clampf(_light_t / _light_d, 0.0, 1.0)
		if f.r + f.g + f.b > (lc.r + lc.g + lc.b) * 0.7: lc = f; lp = _light_p          # a flash outshines the lamp
	if lc != _shown_c or lp != _shown_p: _shown_c = lc; _shown_p = lp; RenderingServer.global_shader_parameter_set("g_fx_col", lc); RenderingServer.global_shader_parameter_set("g_fx_light", lp)

func rehearse(h: Node3D, p: Vector3) -> void:
	## one of everything and enough of the common ones: fills the pools and gets the shaders compiled
	var c := Color("ffd98a")
	for q in [["arc", 5, 0], ["ring", 8, 1], ["cup", 7, 2], ["quad", 7, 3], ["cone", 2, 7], ["disc", 4, 5], ["shell", 2, 4], ["beam", 9, 6], ["sheet", 1, 8]]:
		for i: int in q[1]: shape(q[2], q[0], Transform3D(Basis(), p), c, 0.4)
	for q in [["motes", true, 12], ["motes", false, 6], ["up", true, 5], ["up", false, 5], ["flat", false, 6]]:
		for i: int in q[2]: motes(p, c, i % 6, 0.4, 0.08, 1.0, 0.5, q[0], q[1])
	shield(h, true); number(p, 1.0, c); dragon(p, c, 3.2, 7.0, 0.4)

func clear() -> void:
	## nothing keeps glowing
	for e: Array in _live: e[0].visible = false; _pool[e[9]].append(e[0])
	_live.clear()
	for q: Array in _nl: q[0].visible = false; _nums.append(q[0])
	_nl.clear()
	for n in _loose: if is_instance_valid(n): n.queue_free()
	_loose.clear(); _light_t = 0.0; ember_c = Color.BLACK
	if is_instance_valid(_shell): _shell.visible = false

func light(p: Vector3, c: Color, r := 7.0, sec := 0.35) -> void:
	_light_p = Vector4(p.x, p.y, p.z, r); _light_c = c; _light_t = sec; _light_d = sec

func _take(kind: String, sh: String, mesh: String) -> Array:
	var key := kind + sh + mesh
	if not _pool.has(key): _pool[key] = []
	var n: MeshInstance3D
	if _pool[key].is_empty():
		n = MeshInstance3D.new(); n.mesh = _mesh[mesh]; var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % sh); m.render_priority = 10
		if sh == "fx_add": _give(m)
		else: m.set_shader_parameter("noise", _tex.noise)
		n.material_override = m; n.extra_cull_margin = 3.0; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n)
	else: n = _pool[key].pop_back()
	n.visible = true; n.transform = Transform3D.IDENTITY
	return [n, n.material_override, key]

func _give(m: ShaderMaterial) -> void:
	for k: String in _tex: m.set_shader_parameter(k, _tex[k])

func ground(h: Texture2D) -> void:
	## the height map of the land, so that seals and shock waves lie on the slope
	_tex.t_h = h
	for l: Array in _pool.values(): for n: MeshInstance3D in l: n.material_override.set_shader_parameter("t_h", h)
	for e: Array in _live: e[1].set_shader_parameter("t_h", h)

func _on(p: Vector3) -> float: return 1.0 if G.world and absf(G.world.height(p.x, p.z) - p.y) < 0.7 else 0.0

func style_of(c: Color) -> int:
	for i in 5: if c.is_equal_approx(G.ELEM[i].col): return i
	return 5

func _deepen(c: Color, s: float, v: float) -> Color:
	var h := 0.63 if c.s < 0.10 else c.h; return Color.from_hsv(h, maxf(c.s, minf(c.s + 0.22, s)), c.v * v, c.a)

func paint(m: ShaderMaterial, kind: int, c: Color, style := -1) -> void:
	## colours and hand of a material. An element's own colour brings its palette, any other colour makes its own
	var own := style_of(c); if style < 0: style = own
	var l: Array = LOOK[own] if own < 5 else [Color(c.darkened(0.55), 1.0), c, c.lerp(Color.WHITE, 0.8)]
	var light_ := kind in [3, 4, 5, 7]; if own == 2 and light_: l = GOLD
	if G.land and G.land.cover > 0.0 and not (own == 2 and not light_): l = [_deepen(l[0], 0.52, 0.70), _deepen(l[1], 0.34, 0.97), l[2]]      # light in front of snow needs body
	m.set_shader_parameter("kind", kind); m.set_shader_parameter("style", style); m.set_shader_parameter("deep", l[0]); m.set_shader_parameter("col", l[1]); m.set_shader_parameter("core", l[2]); m.set_shader_parameter("solid", 1.0 if own == 2 and not light_ else 0.0)

func shape(kind: int, mesh: String, xf: Transform3D, c: Color, dur: float, s0 := 1.0, s1 := 1.0, gain := 1.0, follow: Node3D = null, spin := 0.0, style := -1, more := {}) -> MeshInstance3D:
	var g := _take("s", "fx_add", mesh); var n: MeshInstance3D = g[0]; var m: ShaderMaterial = g[1]
	n.global_transform = xf; var size := n.scale; n.scale = size * s0
	paint(m, kind, c, style); m.set_shader_parameter("t", 0.0); m.set_shader_parameter("gain", gain); m.set_shader_parameter("seed", randf())
	for k: String in USUAL: m.set_shader_parameter(k, more.get(k, USUAL[k]))
	for k: String in ["deep", "col", "core", "solid"]: if more.has(k): m.set_shader_parameter(k, more[k])
	_live.append([n, m, 0.0, dur, s0, s1, follow, xf.origin - follow.global_position if follow else Vector3.ZERO, spin, g[2], more.get("rise", 0.0), size])
	return n

func motes(p: Vector3, c: Color, shape_ := 0, dur := 0.6, size := 0.08, reach := 1.4, fall := 0.6, mesh := "motes", add := true, swirl := 0.0, gain := 1.0) -> void:
	var g := _take("m", "motes_add" if add else "motes_mix", mesh); var m: ShaderMaterial = g[1]; g[0].position = p; g[0].rotation.y = randf() * TAU
	for k in {shape = shape_, size = size, reach = reach, fall = fall, col = c, swirl = swirl, gain = gain, t = 0.0}: m.set_shader_parameter(k, {shape = shape_, size = size, reach = reach, fall = fall, col = c, swirl = swirl, gain = gain, t = 0.0}[k])
	m.set_shader_parameter("core", c.lerp(Color.WHITE, 0.7 if add else 0.25))
	_live.append([g[0], m, 0.0, dur, 1.0, 1.0, null, Vector3.ZERO, 0.0, g[2], 0.0, Vector3.ONE])

# ------------------------------------------------------------------ recipes
func slash(h: Node3D, tilt: float, sweep: float, size: float, c: Color) -> void:
	## arc in front of the fighter; tilt rolls it, sweep -1/1 sets the direction, 0 is a thrust
	var f: Vector3 = h.fwd(); var b := Basis.looking_at(f, Vector3.UP); var p: Vector3 = h.global_position + Vector3(0, 1.08, 0) + f * 0.25
	if sweep == 0.0:
		shape(6, "beam", Transform3D(b * Basis.from_scale(Vector3(1, 1, 2.4 * size)), p + f * 0.3), c, 0.24, 1.0, 1.0, 1.4)
		motes(p + f * 2.2 * size, c, 1, 0.3, 0.05, 0.9, 0.1); return
	b = b * Basis(Vector3.BACK, deg_to_rad(tilt)) * Basis.from_scale(Vector3(sweep, 1, 1) * 1.55 * size)
	shape(0, "arc", Transform3D(b, p), c, 0.30, 1.0, 1.0, 1.25)

func hit(p: Vector3, c: Color, big := false) -> void:
	shape(3, "quad", Transform3D(Basis(), p), c, 0.20 if not big else 0.30, 0.35, 0.75 if not big else 1.5, 1.2)
	motes(p, c, 1, 0.35 if not big else 0.55, 0.045 if not big else 0.07, 1.0 if not big else 2.0, 0.5)
	var a := randf_range(-0.9, 0.9); var side: Vector3 = G.rig.cam.global_basis.x if G.rig else Vector3.RIGHT; var d := (side * cos(a) + Vector3.UP * sin(a)).normalized(); var L := 1.5 if not big else 2.8     # the cut itself
	shape(6, "beam", Transform3D(Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.9 else Vector3.RIGHT) * Basis.from_scale(Vector3(0.34, 0.34, L)), p - d * L * 0.5), c, 0.18, 1.0, 1.0, 1.5)
	if big: light(p, c, 7.0)

func ring(p: Vector3, c: Color, r: float, dur := 0.5, style := -1) -> void:
	## a wave that runs over the ground
	shape(1, "ring", Transform3D(Basis(), p + Vector3(0, 0.08, 0)), c, dur, r * 0.25, r, clampf(1.45 - r * 0.07, 0.75, 1.25), null, 0.0, style, {tile = 4.0, hug = _on(p)})

func crown(p: Vector3, c: Color, r: float, h: float, dur := 0.7, style := -1, gain := 1.1) -> void:
	## flames, splashes, blades or peaks that shoot up in a circle
	shape(2, "cup", Transform3D(Basis.from_scale(Vector3(r, h, r)), p - Vector3(0, 0.05, 0)), c, dur, 0.72, 1.0, gain, null, 0.0, style, {tile = maxf(roundf(TAU * r / (h * 2.0)), 1.0), hug = _on(p)})

func spray(p: Vector3, c: Color, r: float, style := -1) -> void:
	if style < 0: style = style_of(c)
	motes(p + Vector3(0, 0.3, 0), Color("a6e07c") if style == 0 else Color("2a2226") if style == 2 else c, SPRAY[style], 0.8, [0.085, 0.09, 0.10, 0.12, 0.09, 0.09][style], r * 0.9, -0.4 if style == 1 else 1.0, "up", not style in [0, 2])

func blast(p: Vector3, c: Color, r: float, style := -1) -> void:
	ring(p, c, r, 0.55, style); crown(p, c, r * 0.46, r * 0.40, 0.75, style)
	if r > 3.0: crown(p, c, r * 0.24, r * 0.62, 0.95, style)
	spray(p, c, r, style); light(p + Vector3(0, 1, 0), c, r * 2.0, 0.5)

func claw(p: Vector3, r: float, c := Color("ffe6b0")) -> void:
	## three cuts through the air, seen from wherever one stands
	spirit(5, p, r, 0.60, true, 0.0, 0.9, c, INK); shape(3, "quad", Transform3D(Basis(), p), Color("eef3ff"), 0.18, r * 0.5, r * 1.1, 1.3); motes(p, c, 1, 0.4, 0.05, r * 0.6, 0.5); light(p, c, 7.0, 0.3)

func spirit(i: int, p: Vector3, r: float, dur: float, up := false, rise := 0.0, s0 := 1.0, c := Color(0, 0, 0, 0), more := {}) -> void:
	## the guardian of an element: lying on the ground or standing and turned to the viewer
	var b := Basis()
	if up: var d: Vector3 = G.rig.head() - p; d.y = 0.0; b = Basis.looking_at(-d.normalized() if d.length() > 0.1 else Vector3.FORWARD, Vector3.UP)
	shape(8, "sheet" if up else "disc", Transform3D(b * Basis.from_scale(Vector3.ONE * r), p), G.ELEM[i].col if c.a == 0.0 else c, dur, s0, 1.0, 1.0, null, 0.0, i, {hug = 0.0 if up else _on(p), rise = rise}.merged(more))

func warn(p: Vector3, r: float, dur: float, c := Color("ff4a30")) -> void:
	## here it will strike: the seal fills until the blow falls
	shape(5, "disc", Transform3D(Basis.from_scale(Vector3(r, 1, r)), p + Vector3(0, 0.12, 0)), c, dur, 1.0, 1.0, 1.2, null, 0.0, 5, {hug = _on(p), fill = 1.0})

func dust(p: Vector3, k: float) -> void:
	motes(p + Vector3(0, 0.08, 0), Color(0.95, 0.97, 1.0, 0.85) if Frost.on and (Frost.on.snow(p) or Frost.on.slick(p)) else Color(0.86, 0.80, 0.68, 0.75), 3, 0.5 + 0.2 * k, 0.22 * k, 0.75 * k, -0.12, "flat", false)

func splash(p: Vector3, k: float) -> void:
	motes(p, Color(0.80, 0.95, 1.0, 0.9), 4, 0.55, 0.07 * k, 1.1 * k, 1.5 * k, "up", false); ripple(p + Vector3(0, 0.03, 0), k)

func ripple(p: Vector3, k := 1.0, land := false) -> void:
	shape(1, "ring", Transform3D(Basis(), p), Color(0.8, 0.95, 1.0), 0.9, 0.2 * k, 1.25 * k, 0.6, null, 0.0, 4, {tile = 4.0, hug = 1.0 if land else 0.0})

func dash(h: Node3D, c: Color) -> void:
	dust(h.global_position, 0.9); motes(h.global_position + Vector3(0, 0.9, 0), c, 1, 0.35, 0.05, 1.3, 0.0)

func swap(p: Vector3, c: Color) -> void:
	crown(p, c, 0.95, 1.7, 0.6); ring(p, c, 1.7, 0.45); spray(p + Vector3(0, 0.6, 0), c, 1.4)

func glint(h: Node3D, c: Color) -> void:
	shape(3, "quad", Transform3D(Basis(), h.global_position + Vector3(0, 1.25, 0)), c, 0.35, 0.3, 1.3, 1.4)

func heal(h: Node3D) -> void:
	motes(h.global_position + Vector3(0, 0.3, 0), Color("8dffb0"), 5, 1.1, 0.08, 1.0, -1.1, "motes", true, 2.0); rune(h.global_position, Color("8dffb0"), 1.4, 1.1, 0)

func leaves(p: Vector3, c: Color, r := 2.0, n := 1) -> void:
	for i in n: motes(p, c, 2, 1.0 + 0.3 * i, 0.075, r, 0.4, "motes", false, 2.5)

func rune(p: Vector3, c: Color, r: float, dur: float, style := -1) -> void:
	shape(5, "disc", Transform3D(Basis.from_scale(Vector3(r, 1, r)), p + Vector3(0, 0.12, 0)), c, dur, 1.0, 1.0, 1.2, null, 0.0, style, {hug = _on(p)})

func whirl(p: Vector3, c: Color, r: float, h: float, dur: float) -> void:
	shape(7, "cone", Transform3D(Basis.from_scale(Vector3(r, h, r)), p), c, dur, 1.0, 1.0, 1.0, null, 3.0)

func shield(h: Node3D, on: bool) -> void:
	if not is_instance_valid(_shell):
		_shell = _keep(4, "shell", Color("ffd98a"), 0.5, 1.0); _shell.scale = Vector3(0.75, 1.05, 0.75); _shell.position.y = 0.92; h.add_child(_shell)
	if _shell.visible != on and not on: motes(h.global_position + Vector3(0, 1, 0), Color("ffd98a"), 1, 0.4, 0.06, 1.2, 0.5)
	_shell.visible = on

func mat(kind: int, c: Color, t: float, gain := 1.0, style := -1, more := {}) -> ShaderMaterial:
	## the same light for something that stays: shots, flames under a mask, seals on chests
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/fx_add.gdshader"); m.render_priority = 9; _give(m); paint(m, kind, c, style)
	m.set_shader_parameter("t", t); m.set_shader_parameter("gain", gain)
	for k: String in more: m.set_shader_parameter(k, more[k])
	return m

func _keep(kind: int, mesh: String, c: Color, t: float, gain: float) -> MeshInstance3D:
	var n := MeshInstance3D.new(); n.mesh = _mesh[mesh]; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.extra_cull_margin = 1.0; n.material_override = mat(kind, c, t, gain); return n

func glow(size: float, c: Color, gain := 0.9) -> MeshInstance3D:
	## a star of light that stays; the caller adds it to the tree
	var n := _keep(3, "quad", c, 0.35, gain); n.scale = Vector3.ONE * size * 0.5; return n

func soft(size: float, c: Color, day := 0.35, far := 120.0) -> MultiMeshInstance3D:
	## a round glow without rays, for a fire or a lantern; the caller adds it to the tree
	var n := MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = _mesh.quad; mm.instance_count = 1; mm.set_instance_transform(0, Transform3D()); mm.set_instance_color(0, c); mm.set_instance_custom_data(0, Color(randf(), 0, 0))
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/halo.gdshader"); m.set_shader_parameter("day", day); m.set_shader_parameter("far", far); n.multimesh = mm; n.material_override = m; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.extra_cull_margin = size; n.scale = Vector3.ONE * size * 0.5; return n

func dome(r: float, c: Color) -> MeshInstance3D:
	var n := _keep(4, "shell", c, 0.5, 1.0); n.scale = Vector3.ONE * r; return n

func number(p: Vector3, v: float, c: Color, k := 1.0, txt := "") -> void:
	var l: Label3D
	if _nums.is_empty():
		var q: Array = _nl.pop_front(); l = q[0]
	else: l = _nums.pop_back()
	l.text = txt if txt != "" else str(int(maxf(v, 1.0))); l.modulate = c.lerp(Color.WHITE, 0.25); l.outline_modulate = Color(c.r * 0.18, c.g * 0.14, c.b * 0.16, 1.0); l.visible = true
	l.global_position = p + Vector3(randf_range(-0.25, 0.25), randf_range(0.0, 0.25), randf_range(-0.25, 0.25)); _nl.append([l, 0.0, Vector3(randf_range(-0.35, 0.35), 1.7, 0), k])

func say(p: Vector3, txt: String, sec := 1.8, c := Color("e9f1ff")) -> void:
	## words that hang in the cold air for a moment
	var l := Ui.text(txt, 0.20, c, "title", HORIZONTAL_ALIGNMENT_CENTER, 50); l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; add_child(l); l.global_position = p; l.modulate.a = 0.0; l.outline_modulate = Color(0.08, 0.10, 0.24, 0.0); _loose = _loose.filter(is_instance_valid); _loose.append(l)
	var tw := l.create_tween(); tw.tween_property(l, "modulate:a", 1.0, 0.3); tw.parallel().tween_property(l, "outline_modulate:a", 0.9, 0.3); tw.parallel().tween_property(l, "position:y", p.y + 0.35, sec); tw.tween_property(l, "modulate:a", 0.0, 0.4); tw.parallel().tween_property(l, "outline_modulate:a", 0.0, 0.4); tw.tween_callback(l.queue_free)

func moon(p: Vector3, c: Color) -> void:
	## the full moon with its rabbit rises behind the blow
	spirit(3, p + Vector3(0, 3.1, 0), 3.4, 1.9, true, 0.5, 0.45); shape(4, "shell", Transform3D(Basis(), p + Vector3(0, 0.8, 0)), c, 0.7, 1.0, 5.5, 0.5)
	for i in 3: motes(p + Vector3(0, 0.6 + i, 0), Color("fff3c4"), 5, 1.2 + 0.2 * i, 0.13, 4.5, 0.6)

func dragon(p: Vector3, c: Color, r := 3.2, h := 7.0, dur := 2.6) -> void:
	## spirit dragon of the wood element: helix body drawn by a shader, head placed with the same formula
	var root := Node3D.new(); add_child(root); root.global_position = p; _loose = _loose.filter(is_instance_valid); _loose.append(root)
	var m := MeshInstance3D.new()
	if not _mesh.has("tube"): _mesh.tube = _strip(120, 12, func(_x: float, _y: float) -> Vector3: return Vector3.ZERO)
	m.mesh = _mesh.tube; m.custom_aabb = AABB(Vector3(-r - 1, -1, -r - 1), Vector3(r * 2 + 2, h * 1.6, r * 2 + 2))
	var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/dragon.gdshader")
	for k in {noise = 0, col = 0}: mt.set_shader_parameter(k, _noise if k == "noise" else c)
	mt.set_shader_parameter("radius", r); mt.set_shader_parameter("height", h); mt.set_shader_parameter("girth", 0.36); m.material_override = mt; root.add_child(m)
	var hd: Node3D = load("res://assets/chars/imugi_head.glb").instantiate(); root.add_child(hd); var an: Node3D = load("res://assets/chars/antlers.glb").instantiate(); hd.add_child(an)
	var hm := mat(4, c, 0.5, 1.6)
	for x: MeshInstance3D in hd.find_children("*", "MeshInstance3D", true, false): x.material_override = hm
	hd.scale = Vector3.ONE * 1.25
	var at := func(u: float) -> Vector3:
		var a := u * 11.0; var q := r * (0.30 + 0.75 * sin(clampf(u, 0.0, 1.0) * 2.4)); return Vector3(cos(a) * q, 0.3 + h * u * u * 1.1 + 0.25 * sin(u * 26.0), sin(a) * q)
	var step := func(t: float) -> void:
		mt.set_shader_parameter("t", t); hm.set_shader_parameter("t", 0.02 + t * 0.97); var u := t * 1.75; var a: Vector3 = at.call(u); var b: Vector3 = at.call(u + 0.02)
		hd.transform = Transform3D(Basis.looking_at((b - a).normalized(), Vector3.UP).scaled(Vector3.ONE * 1.25), a)
	step.call(0.0)
	var tw := root.create_tween(); tw.tween_method(step, 0.0, 1.0, dur); tw.tween_callback(root.queue_free)
	light(p + Vector3(0, 2, 0), c, 14.0, dur)

# ------------------------------------------------------------------ meshes
func _commit(v: PackedVector3Array, n: PackedVector3Array, u: PackedVector2Array, f: PackedInt32Array, u2 := PackedVector2Array()) -> ArrayMesh:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_TEX_UV] = u; a[Mesh.ARRAY_INDEX] = f
	if u2.size(): a[Mesh.ARRAY_TEX_UV2] = u2
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m

func _strip(cols: int, rows: int, at: Callable) -> ArrayMesh:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var u := PackedVector2Array(); var f := PackedInt32Array()
	for r in rows + 1: for c in cols + 1:
		var x := float(c) / cols; var y := float(r) / rows; v.append(at.call(x, y)); u.append(Vector2(x, y)); n.append(Vector3.UP)
	for r in rows: for c in cols:
		var i := r * (cols + 1) + c; f.append_array([i, i + 1, i + cols + 2, i, i + cols + 2, i + cols + 1])
	return _commit(v, n, u, f)

func _arc() -> ArrayMesh:       # forward is -Z; sweeps from right to left; a crescent whose inner edge hangs lower, so that it shows its face to someone behind the fighter
	return _strip(28, 3, func(x: float, y: float) -> Vector3:
		var a := deg_to_rad(lerpf(-105, 105, x)); var w := 0.52 * pow(sin(PI * clampf(x, 0.02, 0.98)), 0.6); var r := 1.0 - w * (1.0 - y)
		return Vector3(-sin(a) * r, 0.05 * sin(PI * x) - 0.55 * w * (1.0 - y), -cos(a) * r * 0.95))

func _disc() -> ArrayMesh:      # flat, seen from above; uv.y 0 lies towards -Z
	var m := _strip(32, 5, func(x: float, y: float) -> Vector3: return Vector3(cos(x * TAU) * y, 0.0, sin(x * TAU) * y)); var a := m.surface_get_arrays(0)
	for i in a[Mesh.ARRAY_VERTEX].size(): var v: Vector3 = a[Mesh.ARRAY_VERTEX][i]; a[Mesh.ARRAY_TEX_UV][i] = Vector2(v.x, v.z) * 0.5 + Vector2(0.5, 0.5)
	return _commit(a[Mesh.ARRAY_VERTEX], a[Mesh.ARRAY_NORMAL], a[Mesh.ARRAY_TEX_UV], a[Mesh.ARRAY_INDEX])

func _sheet() -> ArrayMesh:     # upright, faces +Z
	return _strip(16, 4, func(x: float, y: float) -> Vector3: return Vector3(x * 2.0 - 1.0, 1.0 - y * 2.0, 0.0))

func _ring() -> ArrayMesh:
	return _strip(48, 3, func(x: float, y: float) -> Vector3: var r: float = lerpf(0.55, 1.0, y); return Vector3(cos(x * TAU) * r, 0.0, sin(x * TAU) * r))

func _tube(r0: float, r1: float, s: int, rows: int) -> ArrayMesh:   # uv.y 1 at the bottom
	return _strip(s, rows, func(x: float, y: float) -> Vector3: var r: float = lerpf(r1, r0, pow(y, 0.8)); return Vector3(cos(x * TAU) * r, 1.0 - y, sin(x * TAU) * r))

func _beam() -> ArrayMesh:      # two crossed strips along -Z, length 1
	var v := PackedVector3Array(); var n := PackedVector3Array(); var u := PackedVector2Array(); var f := PackedInt32Array()
	for k in 2:
		var s := Vector3(0.16, 0, 0) if k == 0 else Vector3(0, 0.16, 0); var b := v.size()
		for q in [[-s, 0, 0], [s, 0, 1], [Vector3(0, 0, -1) + s, 1, 1], [Vector3(0, 0, -1) - s, 1, 0]]: v.append(q[0]); u.append(Vector2(q[1], q[2])); n.append(Vector3.UP)
		f.append_array([b, b + 1, b + 2, b, b + 2, b + 3])
	return _commit(v, n, u, f)

func _motes(count: int, up: float) -> ArrayMesh:
	var g := RandomNumberGenerator.new(); g.seed = 11 + count
	var v := PackedVector3Array(); var n := PackedVector3Array(); var u := PackedVector2Array(); var u2 := PackedVector2Array(); var f := PackedInt32Array()
	for i in count:
		var d := Vector3(g.randfn(), g.randfn(), g.randfn()).normalized()
		if up > 0.0: d = (Vector3(d.x, absf(d.y) + up, d.z)).normalized()
		if up < 0.0: d = Vector3(d.x, absf(d.y) * 0.25, d.z).normalized()
		var s := Vector2(g.randf_range(0.35, 1.0), g.randf()); var b := v.size()
		for q in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]: v.append(d * 0.01); n.append(d); u.append(q); u2.append(s)
		f.append_array([b, b + 1, b + 2, b, b + 2, b + 3])
	return _commit(v, n, u, f, u2)
