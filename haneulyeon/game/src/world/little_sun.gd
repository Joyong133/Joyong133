class_name LittleSun
extends Node3D
## The second sun, as small as a child. Somebody has carried it for a very long time.
var heat := 1.0                  # 1 wild .. 0 calm
var calm := 0.0                  # where it is going
var mood := 0.0                  # 0 crying .. 1 asleep and smiling
var star := 0.0
var size := 0.155
var look := Vector3.ZERO         # whom it faces
var steams := true
var glow := 1.0                  # how far its light reaches
var ball: MeshInstance3D
var fire: Flame
var _t := 0.0
var _b := Basis()
static var _ball: SphereMesh

func _ready() -> void:
	if _ball == null: _ball = SphereMesh.new(); _ball.radius = 1.0; _ball.height = 2.0; _ball.radial_segments = 32; _ball.rings = 16
	var noise: Texture2D = load("res://assets/world/noise.png"); ball = MeshInstance3D.new(); ball.mesh = _ball; ball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var m := ShaderMaterial.new(); m.shader = load("res://shaders/sunling.gdshader"); m.set_shader_parameter("noise", noise); ball.material_override = m; add_child(ball)
	fire = Flame.new(1.5, Color("ffb054"), true); var f := ShaderMaterial.new(); f.shader = load("res://shaders/sunling_fire.gdshader"); f.set_shader_parameter("noise", noise); f.set_shader_parameter("seed", randf()); fire.material_override = f; add_child(fire); fire.extra_cull_margin = 3.0; _put()

func _put() -> void:
	ball.basis = _b.scaled(Vector3.ONE * maxf(size * (1.0 - star * 0.9), 0.0001)); fire.scale = Vector3.ONE * size * 6.0; fire.size = lerpf(1.1, 1.9, heat) * glow; ball.visible = star < 0.98
	for m: ShaderMaterial in [ball.material_override, fire.material_override]: m.set_shader_parameter("heat", heat); m.set_shader_parameter("mood", mood); m.set_shader_parameter("star", star)
	fire.tint(Color("ff9a3c").lerp(Color("ffd488"), 1.0 - heat))

func _process(dt: float) -> void:
	heat = lerpf(heat, 1.0 - calm, 1.0 - exp(-dt * 1.3)); _t -= dt
	if look != Vector3.ZERO:
		var d := look - global_position; d.y *= 0.5
		if d.length() > 0.1: _b = _b.slerp(Basis.looking_at(d.normalized(), Vector3.UP), 1.0 - exp(-dt * 4.0)).orthonormalized()
	_put()
	if _t < 0.0 and steams:
		_t = lerpf(1.4, 0.55, heat); var p := global_position
		if heat > 0.25: Fx.motes(p, Color(1.0, 0.58, 0.20), 0, 1.3, 0.014, 0.42, -0.9)
