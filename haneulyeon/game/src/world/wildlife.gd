class_name Wildlife extends Node3D
## Gulls over the shore and the dolphins that live in the inner sea.
const CYCLE := 2.0               # one leap and the dive after it
var gulls: MultiMeshInstance3D
var pod: Array[MeshInstance3D] = []
var _wait := 5.0
var _t := -1.0
var _from := Vector3.ZERO
var _way := Vector3.ZERO
var _was := []
var _cry := 4.0
var _flocks := []

func build(flocks: Array, dolphins: int) -> void:
	## flocks: [x, y, z, radius, how many]
	_flocks = flocks; var n := 0
	for f: Array in flocks: n += int(f[4])
	if n:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = Props.mesh("gull"); mm.instance_count = n; var g := RandomNumberGenerator.new(); g.seed = 11; var i := 0
		for f: Array in flocks:
			for k in int(f[4]):
				mm.set_instance_transform(i, Transform3D(Basis(), Vector3(f[0] + g.randf_range(-6, 6), f[1] + g.randf_range(-3, 5), f[2] + g.randf_range(-6, 6)))); mm.set_instance_color(i, Color.WHITE)
				mm.set_instance_custom_data(i, Color(g.randf(), f[3] * g.randf_range(0.7, 1.3) / 10.0, g.randf_range(0.8, 1.25) * (1.0 if g.randf() < 0.6 else -1.0), g.randf_range(1.0, 3.0))); i += 1
		gulls = MultiMeshInstance3D.new(); gulls.multimesh = mm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/gull.gdshader"); gulls.material_override = m; gulls.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; gulls.custom_aabb = AABB(Vector3(-400, 0, -400), Vector3(800, 200, 800)); add_child(gulls)
	for k in dolphins: var d := Props.make("dolphin"); add_child(d); d.visible = false; d.scale = Vector3.ONE * (1.25 - 0.12 * k); pod.append(d); _was.append(-1.0)

func _deep(p: Vector3) -> bool:
	var l := G.world.water(p.x, p.z); return l > -90.0 and l - G.world.height(p.x, p.z) > 3.0 and absf(l - _from.y) < 0.3

func _find(e: Vector3) -> bool:
	for k in 7:
		var a := randf() * TAU; var r := randf_range(22.0, 62.0); var p := e + Vector3(cos(a) * r, 0, sin(a) * r); var l := G.world.water(p.x, p.z)
		if l < -90.0 or absf(l - e.y) > 45.0: continue
		_from = Vector3(p.x, l, p.z); var b := randf() * TAU; _way = Vector3(cos(b), 0, sin(b)); var ok := true
		for q in 8: ok = ok and _deep(_from + _way * q * 6.0)
		if ok: return true
	return false

func tick(dt: float) -> void:
	var e := G.rig.head(); _cry -= dt
	if _cry <= 0.0:
		_cry = randf_range(5.0, 13.0)
		for f: Array in _flocks:
			var p := Vector3(f[0], f[1], f[2])
			if p.distance_to(e) < 75.0 and not G.world.night(): Sfx.play("gull", p + Vector3(randf_range(-20, 20), 0, randf_range(-20, 20)), -7.0, randf_range(0.9, 1.15)); break
	if pod.is_empty(): return
	if _t < 0.0:
		_wait -= dt
		if _wait <= 0.0:
			if _find(G.hero.global_position): _t = 0.0
			_wait = 1.5
		return
	_t += dt; var live := false; var side := Vector3(_way.z, 0, -_way.x)
	for i in pod.size():
		var t := _t - i * 0.42; var d := pod[i]; var k := t / CYCLE
		if t < 0.0 or k >= 3.0: d.visible = false; live = live or t < 0.0; continue
		live = true; var u := fmod(k, 1.0) / 0.62; var y := -1.5; var vy := 0.0
		if u < 1.0: y = -1.5 + 4.1 * 4.0 * u * (1.0 - u) * (1.0 - 0.12 * i); vy = 4.1 * 4.0 * (1.0 - 2.0 * u) / (0.62 * CYCLE)
		var p := _from + _way * (t * 7.2) + side * ((i - 1) * 2.1) + Vector3(0, y, 0); d.visible = y > -1.4; d.global_position = p; d.global_basis = Basis.looking_at(Vector3(_way.x * 7.2, vy, _way.z * 7.2).normalized(), Vector3.UP).scaled(Vector3.ONE * (1.25 - 0.12 * i))
		if (y > 0.0) != (_was[i] > 0.0): Fx.splash(Vector3(p.x, _from.y, p.z), 1.5 if y < 0.0 else 0.9); Sfx.play("splash", p, -5.0 if y < 0.0 else -11.0, randf_range(0.8, 1.0))
		_was[i] = y
	if not live: _t = -1.0; _wait = randf_range(14.0, 30.0)
