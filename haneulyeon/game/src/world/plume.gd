class_name Plume extends MeshInstance3D
## Fire and smoke that stand over the mouth of a mountain. Seen from far away; who comes near walks through embers instead.
var k := 1.0
var want := 1.0
var _halo: MeshInstance3D

func setup(p: Vector3, r: float, h: float) -> void:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var u := PackedVector2Array(); var f := PackedInt32Array(); const S := 26; const R := 16
	for j in R + 1:
		var y := float(j) / R; var q := r * (1.0 - 0.18 * sin(minf(y * 5.0, PI)) + 1.55 * pow(y, 1.5))
		for i in S + 1: var a := i * TAU / S; v.append(Vector3(cos(a) * q, h * y, sin(a) * q)); n.append(Vector3(cos(a), -0.25 * y, sin(a)).normalized()); u.append(Vector2(float(i) / S, y))
	for j in R: for i in S: var a := j * (S + 1) + i; f.append_array([a, a + S + 2, a + 1, a, a + S + 1, a + S + 2])
	var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_NORMAL] = n; ar[Mesh.ARRAY_TEX_UV] = u; ar[Mesh.ARRAY_INDEX] = f; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); mesh = m
	var s := ShaderMaterial.new(); s.shader = load("res://shaders/plume.gdshader"); s.set_shader_parameter("noise", G.world.noise if G.world else load("res://assets/world/noise.png")); s.render_priority = -6; material_override = s; cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; extra_cull_margin = 60.0; position = p
	_halo = MeshInstance3D.new(); var b := QuadMesh.new(); b.size = Vector2(2, 2); _halo.mesh = b; var g := ShaderMaterial.new(); g.shader = load("res://shaders/beacon.gdshader"); g.render_priority = -5; _halo.material_override = g; _halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _halo.extra_cull_margin = 200.0; _halo.scale = Vector3.ONE * r * 3.4; _halo.position.y = r * 0.7; add_child(_halo)

func _process(dt: float) -> void:
	k = move_toward(k, want, dt * 0.35); visible = k > 0.01
	if visible: material_override.set_shader_parameter("k", k); _halo.material_override.set_shader_parameter("k", k)
