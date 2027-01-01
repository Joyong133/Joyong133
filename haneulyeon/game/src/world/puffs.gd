class_name Puffs extends MultiMeshInstance3D
## Smoke over chimneys and beacons, steam over warm water: one mesh for all of it.
var _at := {}                    # name -> [first, how many, strength]
var _n := 0
var _list := []

func add(name_: String, p: Vector3, size: float, high: float, wide: float, count: int, sec: float, c := Color.WHITE, k := 1.0) -> void:
	_at[name_] = [_n, count, k]; _n += count
	for i in count: _list.append([p, size, high, wide, float(i) / count, 1.0 / sec, k, c])

func done() -> void:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; var q := QuadMesh.new(); q.size = Vector2(1, 1); mm.mesh = q; mm.instance_count = _list.size(); var r := RandomNumberGenerator.new(); r.seed = 7
	for i in _list.size():
		var l: Array = _list[i]; mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(l[1], l[2], maxf(l[3], 0.001))), l[0])); mm.set_instance_color(i, l[7]); mm.set_instance_custom_data(i, Color(l[4], l[5] * r.randf_range(0.9, 1.1), l[6], r.randf()))
	multimesh = mm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/puff.gdshader"); m.set_shader_parameter("noise", load("res://assets/world/noise.png")); m.render_priority = 4; material_override = m
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; custom_aabb = AABB(Vector3(-320, -50, -320), Vector3(640, 400, 640)); _list.clear()

func strength(name_: String, k: float) -> void:
	if not _at.has(name_): return
	for i in range(_at[name_][0], _at[name_][0] + _at[name_][1]): var c := multimesh.get_instance_custom_data(i); c.b = k; multimesh.set_instance_custom_data(i, c)
