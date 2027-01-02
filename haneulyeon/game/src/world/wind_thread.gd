class_name WindThread
extends MeshInstance3D
## One of the silver threads somebody cut: it comes back from its island.
static var _strip: ArrayMesh
var k := 0.0
var want := 1.0
var speed := 0.5
var _pulse := -1.0
func _init() -> void:
	if _strip == null:
		var v := PackedVector3Array(); var u := PackedVector2Array(); var f := PackedInt32Array(); var n := 140
		for i in n + 1: for j in 2: v.append(Vector3(i, j, 0)); u.append(Vector2(float(i) / n, j))
		for i in n: var a := i * 2; f.append_array([a, a + 1, a + 3, a, a + 3, a + 2])
		var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_TEX_UV] = u; ar[Mesh.ARRAY_INDEX] = f; _strip = ArrayMesh.new(); _strip.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
	mesh = _strip; custom_aabb = AABB(Vector3.ONE * -2000.0, Vector3.ONE * 4000.0); cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var m := ShaderMaterial.new(); m.shader = load("res://shaders/thread.gdshader"); m.set_shader_parameter("seed", randf() * 9.0); material_override = m
func set_up(from: Vector3, to: Vector3, c: Color, wide := 0.03, sway := 1.0, sag := 0.0) -> void:
	for q: Array in [["from", from], ["to", to], ["col", c], ["wide", wide], ["sway", sway], ["sag", sag], ["k", k]]: material_override.set_shader_parameter(q[0], q[1])
func hand(p: Vector3) -> void: material_override.set_shader_parameter("from", p)
func send() -> void: _pulse = 1.0
func _process(dt: float) -> void:
	if k != want: k = move_toward(k, want, dt * speed); material_override.set_shader_parameter("k", k)
	if _pulse > -0.5: _pulse = maxf(_pulse - dt * 0.85, -1.0) if _pulse > 0.0 else -1.0; material_override.set_shader_parameter("pulse", _pulse)
