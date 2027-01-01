class_name Gust extends MeshInstance3D
## A breath that reaches far: frost, a scream, a storm out of one mouth. Lives as long as its owner, seen only while it blows.
static var _cone: ArrayMesh

static func make(owner_: Node3D, col: Color, core: Color, flat := 0.62) -> Gust:
	var g := Gust.new(); g.mesh = cone(); var m := ShaderMaterial.new(); m.shader = load("res://shaders/gust.gdshader"); m.set_shader_parameter("noise", Fx._noise); m.set_shader_parameter("col", col); m.set_shader_parameter("core", core); m.render_priority = 8
	g.material_override = m; g.top_level = true; g.visible = false; g.extra_cull_margin = 30.0; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.set_meta("flat", flat); owner_.add_child(g); return g

func blow(a: Vector3, b: Vector3, width: float, k := 1.0) -> void:
	## from a to b, so wide at its end; k zero and it is over
	visible = k > 0.02; if not visible: return
	var d := b - a; var L := maxf(d.length(), 0.1); global_transform = Transform3D(Basis.looking_at(d / L, Vector3.UP if absf(d.y / L) < 0.98 else Vector3.RIGHT) * Basis.from_scale(Vector3(width, width * float(get_meta("flat")), L)), a)
	var m: ShaderMaterial = material_override; m.set_shader_parameter("k", k); m.set_shader_parameter("floor_y", G.world.height(b.x, b.z) - 0.1)

static func cone() -> ArrayMesh:
	if _cone: return _cone
	var v := PackedVector3Array(); var n := PackedVector3Array(); var u := PackedVector2Array(); var u2 := PackedVector2Array(); var f := PackedInt32Array(); const A := 20; const R := 9
	for s in 3:
		var o := v.size(); var w: float = [0.50, 0.34, 0.17][s]
		for i in R + 1:
			var x := float(i) / R; var r := w * (0.10 + 0.90 * pow(x, 0.80))
			for j in A + 1: var a := TAU * j / A; v.append(Vector3(cos(a) * r, sin(a) * r, -x)); n.append(Vector3(cos(a), sin(a), 0.35).normalized()); u.append(Vector2(float(j) / A, x)); u2.append(Vector2(s, 0))
		for i in R: for j in A: var p := o + i * (A + 1) + j; f.append_array([p, p + 1, p + A + 2, p, p + A + 2, p + A + 1])
	var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_NORMAL] = n; ar[Mesh.ARRAY_TEX_UV] = u; ar[Mesh.ARRAY_TEX_UV2] = u2; ar[Mesh.ARRAY_INDEX] = f; _cone = ArrayMesh.new(); _cone.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); return _cone
