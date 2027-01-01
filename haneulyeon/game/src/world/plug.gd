class_name Plug extends Breakable
## A clot of clear ice where warm water wants to come out. Only fire makes short work of it.
var left := 9.0
var full := 9.0
var done := Callable()
var _b: Array[MeshInstance3D] = []
static var _told := false

static func put(p: Vector3, size := 1.0, f := Callable()) -> Plug:
	var n := Plug.new(); G.main.places.add_child(n); n.global_position = p; n.r = 1.35 * size; n.done = f
	for i in 9:
		var a := i * 2.4; var q := 0.0 if i == 0 else 0.30 + 0.085 * i; var k := (2.5 - 0.17 * i) * size; var m := MeshInstance3D.new(); m.mesh = Shot.icicle(); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(m); m.material_override = Shot.ice_mat(); m.position = Vector3(cos(a) * q, 0.62 * k - 0.35 * size, sin(a) * q) * Vector3(size, 1, size); m.scale = Vector3.ONE * k * Vector3(1.5, 1.0, 1.5); m.rotation = Vector3(sin(a) * 0.12 * i * 0.6, a * 1.7, -cos(a) * 0.12 * i * 0.6); m.extra_cull_margin = 1.0; n._b.append(m)
	var s := StaticBody3D.new(); s.set_meta("no_climb", true); s.collision_layer = 1; s.collision_mask = 0; var c := CollisionShape3D.new(); var y := CylinderShape3D.new(); y.radius = 1.0 * size; y.height = 2.2 * size; c.shape = y; c.position.y = 0.9 * size; s.add_child(c); n.add_child(s); return n

func struck(el: int) -> void:
	if left <= 0.0: return
	var k := 3.0 if el == G.FIRE else 0.45; left -= k; var p := global_position + Vector3(0, 0.9, 0); Sfx.play("steam" if el == G.FIRE else "ice_hit", p, -3.0)
	if el == G.FIRE: Fx.motes(p, Color(0.95, 0.98, 1.0, 0.8), 3, 1.1, 0.42, 1.6, -0.8, "up", false)
	else:
		Fx.motes(p, Color("bfe6ff"), 1, 0.6, 0.07, 1.5, 0.6)
		if not _told: _told = true; G.hud.hint([["wheel", "얼음이 너무 두껍다. 불의 기운을 쓰는 동료라면 금세 녹일 수 있다"]], "", 9.0)
	for i in _b.size(): _b[i].visible = float(_b.size() - i) / _b.size() <= left / full or i == 0
	if left <= 0.0: _gone()

func _gone() -> void:
	var p := global_position; Sfx.play("ice_break", p, 2.0); Sfx.play("steam", p, 3.0, 0.8); Fx.blast(p + Vector3(0, 0.8, 0), Color("bfe6ff"), 3.0); Fx.ring(p, Color("bfe6ff"), 5.0, 0.9); G.rig.shake = 0.3; G.rumble("both", 0.7, 0.3)
	for i in 4: Fx.motes(p + Vector3(0, 0.6 + i * 0.5, 0), Color(0.95, 0.98, 1.0, 0.85), 3, 2.2, 0.8, 2.6, -2.2, "up", false)
	if done.is_valid(): done.call()
	queue_free()
