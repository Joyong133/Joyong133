class_name Rock extends Node3D
## Mujin paints a peak: an ink-wash rock that rises, hums now and then and crumbles.

static var live: Array[Rock] = []
static var _mesh: ArrayMesh
var h: Hero
var left := 10.0
var t := 0.0
var k := 1.0
var pulse := true
var _p := 2.0
var mi: MeshInstance3D

static func raise(who: Hero, p: Vector3, dur: float, scale_ := 1.0, beats := true) -> void:
	var r := Rock.new(); r.h = who; r.left = dur; r.k = scale_; r.pulse = beats; G.main.add_child(r); r.global_position = p; r.rotation.y = randf() * TAU
	if _mesh == null: _mesh = _build()
	r.mi = MeshInstance3D.new(); r.mi.mesh = _mesh; var m := ShaderMaterial.new(); m.shader = load("res://shaders/inkrock.gdshader"); m.set_shader_parameter("noise", Fx._noise); r.mi.material_override = m; r.add_child(r.mi); live.append(r)
	Fx.dust(p, 2.0); Fx.ring(p, G.ELEM[2].col, 2.6 * scale_); Fx.crown(p, G.ELEM[2].col, 1.5 * scale_, 1.5 * scale_, 0.8); Sfx.play("rock", p)
	while live.size() > 7: live[0]._end()

static func _build() -> ArrayMesh:
	var g := RandomNumberGenerator.new(); g.seed = 5; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q in [[0.0, 0.0, 2.9, 0.85], [0.75, 0.25, 1.9, 0.6], [-0.65, 0.45, 1.55, 0.55], [0.1, -0.7, 1.3, 0.5]]:
		var S := 9; var R := 6; var rings := []
		for r in R + 1:
			var y := float(r) / R; var l := []
			for s in S:
				var a := TAU * s / S; var w: float = q[3] * (pow(1.0 - y, 0.62) * 0.92 + 0.05) * g.randf_range(0.80, 1.14)
				l.append(Vector3(q[0] + cos(a) * w, y * q[2] - 0.1, q[1] + sin(a) * w))
			rings.append(l)
		for r in R: for s in S:
			var a: Vector3 = rings[r][s]; var b: Vector3 = rings[r][(s + 1) % S]; var c: Vector3 = rings[r + 1][(s + 1) % S]; var d: Vector3 = rings[r + 1][s]
			for tri in [[a, b, c], [a, c, d]]:
				for v: Vector3 in tri: st.set_uv(Vector2(v.x + v.z, v.y / q[2])); st.add_vertex(v)
	st.generate_normals(); return st.commit()

func tick(dt: float) -> void:
	t += dt; left -= dt
	var up := 1.0 - pow(1.0 - clampf(t / 0.28, 0.0, 1.0), 3.0); var down := clampf(left / 0.35, 0.0, 1.0)
	mi.scale = Vector3(1, maxf(up * down, 0.01), 1) * k
	if pulse:
		_p -= dt
		if _p <= 0.0 and left > 0.5:
			_p = 2.2; Fx.ring(global_position, G.ELEM[2].col, 3.6, 0.7); Sfx.play("pulse", global_position, -6.0)
			for e: Foe in Hit.near(global_position, 3.6): Hit.on(h, e, 0.55, 2)
			if h.global_position.distance_to(global_position) < 7.0: h.give_shield(h.max_hp() * 0.16, 6.0)
	if left <= 0.0: _end()

func _end() -> void:
	Fx.dust(global_position + Vector3(0, 0.6, 0), 1.6); live.erase(self); queue_free()

static func tick_all(dt: float) -> void:
	for r in live.duplicate(): if is_instance_valid(r): r.tick(dt)

static func clear() -> void:
	for r in live: if is_instance_valid(r): r.queue_free()
	live.clear()
