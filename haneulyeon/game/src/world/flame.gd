class_name Flame extends MeshInstance3D
## A living flame. k moves towards want.
static var _q: QuadMesh
static var all: Array[Flame] = []        # the nearest one shines on whoever stands there (air.gd)
var size := 1.0
var hue := Color.WHITE
var want := 0.0
var k := 0.0
func _init(size_: float, c: Color, lit := false) -> void:
	size = size_; hue = c
	if _q == null: _q = QuadMesh.new(); _q.size = Vector2(1, 1)
	mesh = _q; scale = Vector3.ONE * size; cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; extra_cull_margin = size
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/flame.gdshader"); m.set_shader_parameter("noise", load("res://assets/world/noise.png")); m.set_shader_parameter("col", c); m.set_shader_parameter("seed", randf() * 9.0); material_override = m
	want = 1.0 if lit else 0.0; k = want; _put()
func _put() -> void: visible = k > 0.01; material_override.set_shader_parameter("k", k)
func _process(dt: float) -> void:
	if absf(k - want) > 0.001: k = move_toward(k, want, dt * 1.6); _put()
func _enter_tree() -> void: all.append(self)
func _exit_tree() -> void: all.erase(self)
func tint(c: Color) -> void: hue = c; material_override.set_shader_parameter("col", c)
