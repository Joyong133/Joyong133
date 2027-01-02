class_name Kites
extends Node3D
## The sky over the three islands on the day the wind came back: everybody who has a kite lets it fly.
const N := 18
const DYES := ["fff3d8", "ffb7a6", "a9dcff", "ffe08a", "b9ecc0", "e2c9ff"]
var _mm: MultiMesh
var _strings: ImmediateMesh
var _l: Array = []               # place, ground, phase, size
var _f := Vector3.FORWARD

func set_up(eye: Vector3, f: Vector3) -> void:
	## all around what the viewer looks at, near ones and far ones
	_f = f; var s := Vector3(-f.z, 0, f.x); var r := RandomNumberGenerator.new(); r.seed = 7; var k := CharModel.weapon("kite")
	_mm = MultiMesh.new(); _mm.transform_format = MultiMesh.TRANSFORM_3D; _mm.use_colors = true; _mm.use_custom_data = true; _mm.mesh = k.mesh; _mm.instance_count = N
	for i in N:
		var a := deg_to_rad(lerpf(-50.0, 50.0, fmod(i * 0.618 + 0.21, 1.0))); var d := lerpf(15.0, 105.0, pow(float(i) / N, 1.25)); var h := deg_to_rad(r.randf_range(9.0, 33.0)); if absf(a) < 0.24 and d < 40.0: a = signf(a + 0.001) * r.randf_range(0.28, 0.5)
		var p := eye + (f * cos(a) + s * sin(a)) * d + Vector3(0, tan(h) * d, 0); var g := eye.lerp(p, 0.42) + s * sin(a) * 6.0; g.y = G.world.height(g.x, g.z); if g.y < -900.0: g.y = eye.y - 3.0
		_l.append([p, g, r.randf() * TAU, r.randf_range(1.35, 1.9)]); _mm.set_instance_color(i, Color.WHITE); var c := Color(DYES[i % DYES.size()]); c.a = 1.0; _mm.set_instance_custom_data(i, c)
	var n := MultiMeshInstance3D.new(); n.multimesh = _mm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/kites.gdshader"); m.set_shader_parameter("albedo_tex", load(CharModel.DIR + "weapons.png")); n.material_override = m; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.custom_aabb = AABB(eye - Vector3.ONE * 300.0, Vector3.ONE * 600.0); n.lod_bias = 0.5; add_child(n); k.free()
	_strings = ImmediateMesh.new(); var q := MeshInstance3D.new(); q.mesh = _strings; var t := StandardMaterial3D.new(); t.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; t.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; t.cull_mode = BaseMaterial3D.CULL_DISABLED; t.albedo_color = Color(1, 1, 1, 0.5); q.material_override = t; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.custom_aabb = n.custom_aabb; add_child(q); _process(0.0)

func place(i: int) -> Vector3: return _l[i % N][0] if _l.size() else global_position

func _process(_dt: float) -> void:
	if _mm == null: return
	var t: float = G.world.clock; var eye := G.rig.head(); _strings.clear_surfaces(); _strings.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in N:
		var a: Array = _l[i]; var w := Vector3(-_f.z, 0, _f.x) * (1.9 * sin(t * 0.43 + a[2]) + 0.5 * sin(t * 1.1 + a[2] * 2.0)) + Vector3(0, 1.1 * sin(t * 0.57 + a[2] * 1.7) + 0.25 * sin(t * 1.9 + a[2]), 0); var p: Vector3 = a[0] + w; var lean := 0.34 * cos(t * 0.43 + a[2])
		var z := (Vector3.DOWN * 0.80 + _f * 0.60).normalized(); var y := (_f * 0.80 + Vector3.UP * 0.60).normalized(); var b := Basis(y.cross(z), y, z); b = Basis(y, lean) * b; _mm.set_instance_transform(i, Transform3D(b.scaled(Vector3.ONE * a[3]), p))
		var tie: Vector3 = p + y * 0.85 * a[3]; var g: Vector3 = a[1]; var was := tie; var ws := Vector3.ZERO
		for j in 11:
			var x := j / 10.0; var c := tie.lerp(g, x) - Vector3(0, sin(x * PI) * tie.distance_to(g) * 0.07, 0); var d := c.distance_to(eye); var s := (c - was).cross(eye - c).normalized() * (0.006 + d * 0.00055) if j > 0 else Vector3.ZERO
			if j > 1: for v: Vector3 in [was - ws, was + ws, c + s, was - ws, c + s, c - s]: _strings.surface_add_vertex(v)
			was = c; ws = s
	_strings.surface_end()
