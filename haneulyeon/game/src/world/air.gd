class_name Air extends Node3D
## What makes the air visible: petals, leaves, snow or sand on the wind, the glare of the sun, beams between the trees, light around the lamps.

const LOOK := {
	petals = [0, "ffe0ea", "ff9fc4", 0.050, Vector3(0.9, -0.55, 0.35)], ginkgo = [0, "ffe15a", "f0b52c", 0.075, Vector3(0.7, -0.75, 0.3)], maple = [0, "ff7a3a", "d8341e", 0.075, Vector3(0.8, -0.8, 0.3)], green = [0, "b8e27a", "6fb35a", 0.062, Vector3(1.0, -0.5, 0.3)],
	fluff = [1, "fffaf0", "f6ecd2", 0.045, Vector3(1.7, 0.12, 0.6)], snow = [1, "ffffff", "e4eeff", 0.042, Vector3(0.8, -1.3, 0.4)], flies = [2, "d6ff7a", "ffe27a", 0.060, Vector3(0.12, 0.06, 0.1)], spores = [2, "8fe0ff", "c79bff", 0.065, Vector3(0.15, 0.22, 0.1)],
	sand = [3, "ffe6b0", "f0c98a", 0.045, Vector3(5.5, -0.15, 1.6)], blizzard = [3, "ffffff", "dce7ff", 0.050, Vector3(9.5, -2.6, 3.4)], rain = [4, "cfe4ff", "e8f4ff", 0.060, Vector3(1.2, -13.0, 0.5)], ember = [5, "ffb14a", "ff5a24", 0.045, Vector3(0.5, 0.9, 0.2)], spray = [1, "ffffff", "dff6ff", 0.030, Vector3(2.4, 0.3, 0.8)]}
var bits: MultiMeshInstance3D
var glare: MeshInstance3D
var beams: MultiMeshInstance3D
var halos: MultiMeshInstance3D
var now := ""
var amount := 0.0
var quality := 1.0
var _t := 0.0
var _want := ["", 0.0]
var _sun := 0.0
var _see := 1.0

static func _mat(n: String) -> ShaderMaterial: var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % n); return m

func _many(n: int, mat: ShaderMaterial, colours := false) -> MultiMeshInstance3D:
	var q := QuadMesh.new(); q.size = Vector2(1, 1); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = q; mm.instance_count = n
	var r := RandomNumberGenerator.new(); r.seed = 3
	for i in n: mm.set_instance_transform(i, Transform3D.IDENTITY); mm.set_instance_color(i, Color.WHITE); mm.set_instance_custom_data(i, Color(r.randf(), r.randf(), r.randf(), (i + 0.5) / n))
	var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.material_override = mat; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; o.custom_aabb = AABB(Vector3(-2000, -500, -2000), Vector3(4000, 1500, 4000)); add_child(o); return o

func build(w: World) -> void:
	bits = _many(260, _mat("drift")); bits.visible = false
	glare = MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(2, 2); glare.mesh = q; glare.material_override = _mat("glare"); glare.material_override.render_priority = 40; glare.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(glare)
	var l: Array = w.marks.get("shaft", [])
	if l.size():
		beams = _many(l.size(), _mat("shaft"))
		for i in l.size(): var p: Array = l[i]; beams.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(p[4], p[3], 1)), Vector3(p[0], p[1], p[2])))
	l = w.marks.get("glow", [])
	if l.size():
		halos = _many(l.size(), _mat("halo"))
		for i in l.size(): var p: Array = l[i]; halos.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * p[3]), Vector3(p[0], p[1], p[2]))); halos.multimesh.set_instance_color(i, Color(String(p[4])) if p.size() > 4 else Color("ffb060"))

var _lamp := []                  # the light that falls on the people: [place, colour, reach, strength, how much it flickers]
var _next := []
var _lk := 0.0
var _lt := 0.0
var _lc := 0.0
func shine(dt: float, w: World, p: Vector3) -> void:
	## the fire or the lantern next to the hero, or next to whoever stands on stage
	_lt -= dt; _lc += dt
	if _lt <= 0.0:
		_lt = 0.2; _next = []; var best := 0.03; var k: float = w.dark
		for f in Flame.all:
			if f.k < 0.3 or not f.is_visible_in_tree(): continue
			var q := f.global_position; var far := 3.2 + 3.4 * f.size; var d := q.distance_to(p)
			if d > far: continue
			var s := lerpf(0.26, 1.0, k) * clampf(0.55 + 0.34 * f.size, 0.6, 1.1); var v := s * (1.0 - d / far) * (1.3 if _lamp.size() and _lamp[0] == q else 1.0)
			if v > best: best = v; _next = [q, f.hue, far, s, 1.0]
		if k > 0.05:
			for a: Array in w.marks.get("glow", []):
				var q := Vector3(a[0], a[1], a[2]); var d := q.distance_to(p)
				if d > 5.2: continue
				var s: float = k * clampf(0.34 + 0.12 * a[3], 0.3, 0.6); var v := s * (1.0 - d / 5.2) * (1.3 if _lamp.size() and _lamp[0] == q else 1.0)
				if v > best: best = v; _next = [q, Color(String(a[4])) if a.size() > 4 else Color("ffa854"), 5.2, s, 0.25]
	var same: bool = _next.size() > 0 and _lamp.size() > 0 and _lamp[0] == _next[0]
	if same: _lamp = _next
	_lk = move_toward(_lk, 1.0 if same else 0.0, dt * 3.0)
	if _lk <= 0.0 and not same: _lamp = _next
	if _lamp.is_empty(): Fx.ember_c = Color.BLACK; return
	var z: Vector3 = _lamp[0]; var c: Color = _lamp[1]; var e: float = _lamp[3] * _lk * (1.0 + float(_lamp[4]) * (0.07 * sin(_lc * 11.0) + 0.05 * sin(_lc * 19.0 + 1.3)))
	Fx.ember_p = Vector4(z.x, z.y + 0.25, z.z, -_lamp[2]); Fx.ember_c = Color(c.r, c.g * 0.92, c.b * 0.80) * e

func tick(dt: float, w: World, eye: Vector3, fwd: Vector3) -> void:
	# what flies about changes only after the old kind has gone
	_t -= dt
	if _t <= 0.0: _t = 0.5; _want = G.land.air_of(eye, w.night(), w.hour)
	var to: float = _want[1] * quality if _want[0] == now else 0.0
	amount = move_toward(amount, to, dt * 0.35)
	if amount <= 0.0 and _want[0] != now and _want[0] != "":
		now = _want[0]; var a: Array = LOOK[now]; var m: ShaderMaterial = bits.material_override
		for q: Array in [["kind", a[0]], ["col_a", Color(String(a[1]))], ["col_b", Color(String(a[2]))], ["size", a[3]], ["drift", a[4]]]: m.set_shader_parameter(q[0], q[1])
	bits.visible = amount > 0.004
	if bits.visible: bits.material_override.set_shader_parameter("amount", amount); bits.multimesh.visible_instance_count = clampi(ceili(amount * bits.multimesh.instance_count), 1, bits.multimesh.instance_count)
	# glare: only when the sun is in sight, weaker in the shade of a tree or behind a hill
	var d: Vector3 = World.SUN; var c := fwd.dot(d); var see := 1.0 if w.lit(eye.x, eye.z) or eye.y > w.height(eye.x, eye.z) + 9.0 else 0.30
	_see = move_toward(_see, see, dt * 1.8); _sun = smoothstep(0.35, 0.85, c) * _see * lerpf(1.0, 0.35, clampf((19.4 - w.hour) * -1.0, 0.0, 1.0) if w.hour > 12.0 else (1.0 if w.hour < 5.0 else 0.0))
	glare.visible = _sun > 0.01
	if glare.visible: glare.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP).scaled(Vector3.ONE * 25.0), eye + d * 50.0); glare.material_override.set_shader_parameter("k", _sun)
	if beams: var k := 0.0 if w.night() else 1.0; beams.visible = k > 0.0
	if halos: halos.visible = w.hour > 17.6 or w.hour < 6.6
