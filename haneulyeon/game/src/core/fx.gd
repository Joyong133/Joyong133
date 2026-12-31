extends Node3D
## Autoload "Fx": pooled spell effects, dust, numbers. Everything is a mesh plus one animated shader value, so a burst costs one draw call.

var _pool := {}
var _live: Array = []           # [node, mat, t, dur, grow from, grow to, follow, offset, spin]
var _mesh := {}
var _nums: Array[Label3D] = []
var _nl: Array = []
var _noise: Texture2D
var _shell: MeshInstance3D
var _loose: Array[Node] = []
var _light_t := 0.0
var _light_d := 1.0
var _light_c := Color.BLACK
var _light_p := Vector4.ZERO

func _ready() -> void:
	_noise = load("res://assets/world/noise.png")
	_mesh.arc = _arc(); _mesh.ring = _ring(); _mesh.pillar = _tube(1.0, 1.0, 24, 4); _mesh.cone = _tube(0.35, 1.0, 24, 6); _mesh.quad = QuadMesh.new(); _mesh.quad.size = Vector2(2, 2)
	var pl := PlaneMesh.new(); pl.size = Vector2(2, 2); _mesh.plane = pl; var sp := SphereMesh.new(); sp.radial_segments = 24; sp.rings = 12; sp.radius = 1.0; sp.height = 2.0; _mesh.shell = sp
	_mesh.beam = _beam(); _mesh.motes = _motes(26, 0.0); _mesh.up = _motes(26, 0.8); _mesh.flat = _motes(22, -1.0)
	var f: Font = load("res://assets/fonts/Jua-Regular.ttf")
	for i in 18:
		var l := Label3D.new(); l.font = f; l.font_size = 72; l.outline_size = 20; l.pixel_size = 0.0042; l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.no_depth_test = true; l.visible = false; l.render_priority = 50; l.outline_render_priority = 49; l.shaded = false; add_child(l); _nums.append(l)

func _process(dt: float) -> void:
	for i in range(_live.size() - 1, -1, -1):
		var e: Array = _live[i]; e[2] += dt / e[3]
		var n: MeshInstance3D = e[0]
		if e[2] >= 1.0 or (e[6] != null and not is_instance_valid(e[6])): n.visible = false; _pool[e[9]].append(n); _live.remove_at(i); continue
		e[1].set_shader_parameter("t", e[2])
		if e[4] != e[5]: n.scale = Vector3.ONE * lerpf(e[4], e[5], 1.0 - pow(1.0 - e[2], 2.2))
		if e[6]: n.global_position = e[6].global_position + e[7]
		if e[8] != 0.0: n.rotate_y(e[8] * dt)
	for i in range(_nl.size() - 1, -1, -1):
		var q: Array = _nl[i]; q[1] += dt; var l: Label3D = q[0]
		var k: float = q[1] / 0.85
		if k >= 1.0: l.visible = false; _nums.append(l); _nl.remove_at(i); continue
		l.position += q[2] * dt; q[2].y -= 3.4 * dt
		l.scale = Vector3.ONE * q[3] * (1.0 + 0.7 * maxf(0.0, 1.0 - k * 7.0)); l.modulate.a = smoothstep(1.0, 0.7, k); l.outline_modulate.a = l.modulate.a
	if _light_t > 0.0:
		_light_t -= dt; var a := clampf(_light_t / _light_d, 0.0, 1.0)
		RenderingServer.global_shader_parameter_set("g_fx_col", _light_c * a); RenderingServer.global_shader_parameter_set("g_fx_light", _light_p)

func rehearse(h: Node3D, p: Vector3) -> void:
	## one of everything and enough of the common ones: fills the pools and gets the shaders compiled
	var c := Color("ffd98a")
	for q in [["arc", 5, 0], ["ring", 8, 1], ["cone", 7, 2], ["quad", 7, 3], ["pillar", 2, 2], ["plane", 3, 5], ["shell", 2, 4], ["beam", 6, 6]]:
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
	_loose.clear(); _light_t = 0.0; RenderingServer.global_shader_parameter_set("g_fx_col", Color.BLACK)
	if is_instance_valid(_shell): _shell.visible = false

func light(p: Vector3, c: Color, r := 7.0, sec := 0.35) -> void:
	_light_p = Vector4(p.x, p.y, p.z, r); _light_c = c; _light_t = sec; _light_d = sec

func _take(kind: String, sh: String, mesh: String) -> Array:
	var key := kind + sh + mesh
	if not _pool.has(key): _pool[key] = []
	var n: MeshInstance3D
	if _pool[key].is_empty():
		n = MeshInstance3D.new(); n.mesh = _mesh[mesh]; var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % sh); m.render_priority = 10
		if sh == "fx_add": m.set_shader_parameter("noise", _noise)
		n.material_override = m; n.extra_cull_margin = 3.0; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n)
	else: n = _pool[key].pop_back()
	n.visible = true; n.transform = Transform3D.IDENTITY
	return [n, n.material_override, key]

func shape(kind: int, mesh: String, xf: Transform3D, c: Color, dur: float, s0 := 1.0, s1 := 1.0, gain := 1.0, follow: Node3D = null, spin := 0.0) -> MeshInstance3D:
	var g := _take("s", "fx_add", mesh); var n: MeshInstance3D = g[0]; var m: ShaderMaterial = g[1]
	n.global_transform = xf; if s0 != s1: n.scale = Vector3.ONE * s0
	elif s0 != 1.0: n.scale = Vector3.ONE * s0
	m.set_shader_parameter("kind", kind); m.set_shader_parameter("col", c); m.set_shader_parameter("core", c.lerp(Color.WHITE, 0.75)); m.set_shader_parameter("t", 0.0); m.set_shader_parameter("gain", gain); m.set_shader_parameter("seed", randf())
	_live.append([n, m, 0.0, dur, s0, s1, follow, xf.origin - follow.global_position if follow else Vector3.ZERO, spin, g[2]])
	return n

func motes(p: Vector3, c: Color, shape_ := 0, dur := 0.6, size := 0.08, reach := 1.4, fall := 0.6, mesh := "motes", add := true, swirl := 0.0, gain := 1.0) -> void:
	var g := _take("m", "motes_add" if add else "motes_mix", mesh); var m: ShaderMaterial = g[1]; g[0].position = p; g[0].rotation.y = randf() * TAU
	for k in {shape = shape_, size = size, reach = reach, fall = fall, col = c, swirl = swirl, gain = gain, t = 0.0}: m.set_shader_parameter(k, {shape = shape_, size = size, reach = reach, fall = fall, col = c, swirl = swirl, gain = gain, t = 0.0}[k])
	m.set_shader_parameter("core", c.lerp(Color.WHITE, 0.7 if add else 0.25))
	_live.append([g[0], m, 0.0, dur, 1.0, 1.0, null, Vector3.ZERO, 0.0, g[2]])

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
	if big: light(p, c, 7.0)

func ring(p: Vector3, c: Color, r: float, dur := 0.5) -> void:
	shape(1, "ring", Transform3D(Basis(), p + Vector3(0, 0.08, 0)), c, dur, r * 0.25, r, clampf(1.45 - r * 0.07, 0.75, 1.25))

func blast(p: Vector3, c: Color, r: float) -> void:
	ring(p, c, r); shape(2, "cone", Transform3D(Basis.from_scale(Vector3(r * 0.55, r * 0.75, r * 0.55)), p), c, 0.55, 1.0, 1.0, 1.1)
	motes(p + Vector3(0, 0.3, 0), c, 1, 0.7, 0.09, r * 0.9, 1.0, "up"); light(p + Vector3(0, 1, 0), c, r * 2.0, 0.5)

func dust(p: Vector3, k: float) -> void:
	motes(p + Vector3(0, 0.08, 0), Color(0.86, 0.80, 0.68, 0.75), 3, 0.5 + 0.2 * k, 0.22 * k, 0.75 * k, -0.12, "flat", false)

func splash(p: Vector3, k: float) -> void:
	motes(p, Color(0.80, 0.95, 1.0, 0.9), 4, 0.55, 0.07 * k, 1.1 * k, 1.5 * k, "up", false); ripple(p + Vector3(0, 0.03, 0), k)

func ripple(p: Vector3, k := 1.0) -> void:
	shape(1, "ring", Transform3D(Basis(), p), Color(0.8, 0.95, 1.0), 0.9, 0.2 * k, 1.25 * k, 0.6)

func dash(h: Node3D, c: Color) -> void:
	dust(h.global_position, 0.9); motes(h.global_position + Vector3(0, 0.9, 0), c, 1, 0.35, 0.05, 1.3, 0.0)

func swap(p: Vector3, c: Color) -> void:
	shape(2, "pillar", Transform3D(Basis.from_scale(Vector3(0.7, 2.2, 0.7)), p), c, 0.5, 1.0, 1.0, 1.0); ring(p, c, 1.5, 0.4); motes(p + Vector3(0, 0.9, 0), c, 5, 0.7, 0.08, 1.3, -0.3)

func glint(h: Node3D, c: Color) -> void:
	shape(3, "quad", Transform3D(Basis(), h.global_position + Vector3(0, 1.25, 0)), c, 0.35, 0.3, 1.3, 1.4)

func heal(h: Node3D) -> void:
	motes(h.global_position + Vector3(0, 0.3, 0), Color("8dffb0"), 5, 1.1, 0.08, 1.0, -1.1, "motes", true, 2.0); ring(h.global_position, Color("8dffb0"), 1.3)

func leaves(p: Vector3, c: Color, r := 2.0, n := 1) -> void:
	for i in n: motes(p, c, 2, 1.0 + 0.3 * i, 0.075, r, 0.4, "motes", false, 2.5)

func rune(p: Vector3, c: Color, r: float, dur: float) -> void:
	shape(5, "plane", Transform3D(Basis.from_scale(Vector3(r, 1, r)), p + Vector3(0, 0.12, 0)), c, dur, 1.0, 1.0, 1.2)

func whirl(p: Vector3, c: Color, r: float, h: float, dur: float) -> void:
	shape(7, "cone", Transform3D(Basis.from_scale(Vector3(r, h, r)), p), c, dur, 1.0, 1.0, 0.9, null, 3.0)

func shield(h: Node3D, on: bool) -> void:
	if not is_instance_valid(_shell):
		_shell = MeshInstance3D.new(); _shell.mesh = _mesh.shell; var m := ShaderMaterial.new(); m.shader = load("res://shaders/fx_add.gdshader"); m.set_shader_parameter("noise", _noise); m.set_shader_parameter("kind", 4); m.set_shader_parameter("t", 0.5)
		m.set_shader_parameter("col", Color("ffd98a")); m.set_shader_parameter("core", Color("fff6e0")); _shell.material_override = m; _shell.scale = Vector3(0.75, 1.05, 0.75); _shell.position.y = 0.92; h.add_child(_shell)
	if _shell.visible != on and not on: motes(h.global_position + Vector3(0, 1, 0), Color("ffd98a"), 1, 0.4, 0.06, 1.2, 0.5)
	_shell.visible = on

func _keep(kind: int, mesh: String, c: Color, t: float, gain: float) -> MeshInstance3D:
	var n := MeshInstance3D.new(); n.mesh = _mesh[mesh]; var m := ShaderMaterial.new(); m.shader = load("res://shaders/fx_add.gdshader"); m.render_priority = 9; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.extra_cull_margin = 1.0
	for k in {noise = _noise, kind = kind, t = t, gain = gain, col = c, core = c.lerp(Color.WHITE, 0.75), seed = 0.0}: m.set_shader_parameter(k, {noise = _noise, kind = kind, t = t, gain = gain, col = c, core = c.lerp(Color.WHITE, 0.75), seed = 0.0}[k])
	n.material_override = m; return n

func glow(size: float, c: Color, gain := 0.9) -> MeshInstance3D:
	## a star of light that stays; the caller adds it to the tree
	var n := _keep(3, "quad", c, 0.35, gain); n.scale = Vector3.ONE * size * 0.5; return n

func dome(r: float, c: Color) -> MeshInstance3D:
	var n := _keep(4, "shell", c, 0.5, 1.0); n.scale = Vector3.ONE * r; return n

func number(p: Vector3, v: float, c: Color, k := 1.0, txt := "") -> void:
	var l: Label3D
	if _nums.is_empty():
		var q: Array = _nl.pop_front(); l = q[0]
	else: l = _nums.pop_back()
	l.text = txt if txt != "" else str(int(maxf(v, 1.0))); l.modulate = c.lerp(Color.WHITE, 0.25); l.outline_modulate = Color(c.r * 0.18, c.g * 0.14, c.b * 0.16, 1.0); l.visible = true
	l.global_position = p + Vector3(randf_range(-0.25, 0.25), randf_range(0.0, 0.25), randf_range(-0.25, 0.25)); _nl.append([l, 0.0, Vector3(randf_range(-0.35, 0.35), 1.7, 0), k])

func moon(p: Vector3, c: Color) -> void:
	shape(4, "shell", Transform3D(Basis(), p + Vector3(0, 0.8, 0)), c, 0.8, 1.0, 5.5, 0.7); shape(3, "quad", Transform3D(Basis(), p + Vector3(0, 1.5, 0)), c, 0.6, 1.5, 6.0, 0.7)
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
	var hm := ShaderMaterial.new(); hm.shader = load("res://shaders/fx_add.gdshader"); hm.set_shader_parameter("noise", _noise); hm.set_shader_parameter("kind", 4); hm.set_shader_parameter("t", 0.5); hm.set_shader_parameter("col", c); hm.set_shader_parameter("core", Color.WHITE); hm.set_shader_parameter("gain", 1.6)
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

func _arc() -> ArrayMesh:       # forward is -Z; sweeps from right to left; crescent
	return _strip(28, 3, func(x: float, y: float) -> Vector3:
		var a := deg_to_rad(lerpf(-105, 105, x)); var w := 0.52 * pow(sin(PI * clampf(x, 0.02, 0.98)), 0.6); var r := 1.0 - w * (1.0 - y)
		return Vector3(-sin(a) * r, 0.05 * sin(PI * x), -cos(a) * r * 0.95))

func _ring() -> ArrayMesh:
	return _strip(48, 2, func(x: float, y: float) -> Vector3: var r: float = lerpf(0.55, 1.0, y); return Vector3(cos(x * TAU) * r, 0.0, sin(x * TAU) * r))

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
