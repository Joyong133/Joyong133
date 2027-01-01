class_name Frozen extends Node3D
## Somebody who followed the voice and has slept in the ice ever since, standing, just as the cold found them. The ice itself belongs to the scenery (d_ice0 ..).
const POSE := [["makdong", "listen", 0.9, 0.0], ["solne", "push", 0.5, 0.0], ["makdong", "walk", 0.28, 0.25], ["solne", "listen", 1.4, -0.2], ["makdong", "greet", 0.75, 0.0]]          # who, what they were doing, at which moment, turned a little
static var all := {}
var m: CharModel
var i := 0
var awake := false
var body: StaticBody3D          # nobody walks through a block of ice
var _t := 0.0

static func put(k: int, pl: Node) -> Frozen:
	if all.has(k): return all[k]
	var a: Array = G.world.marks.spot["ice%d" % k]; var q: Array = POSE[k]; var n := Frozen.new(); n.i = k; pl.add_child(n); n.global_position = Vector3(a[0], a[1] + 0.06, a[2]); n.rotation.y = deg_to_rad(a[3] + 180.0) + float(q[3]); all[k] = n
	n.m = CharModel.make(q[0], false); n.add_child(n.m); n.m.detail(0.5); n.m.express("blink", 1.0); n.m.set_shadow(n.global_position, Vector3.UP, 0.0); n._hold()
	n.body = StaticBody3D.new(); n.body.set_meta("no_climb", true); n.body.collision_layer = 1; var s := CollisionShape3D.new(); var y := CylinderShape3D.new(); y.radius = 0.74; y.height = 2.2; s.shape = y; s.position.y = 1.1; n.body.add_child(s); n.add_child(n.body); return n

func _hold() -> void:
	## one pose, and the blue of the ice on everything
	var q: Array = POSE[i]; m.param("flash_col", Color(0.46, 0.68, 0.92, 0.36)); m.play(q[1], 0.0, 1.0, q[2]); m.ap.advance(0.0); m.ap.pause(); m.set_process(false); var f := m.face
	if f: var b := f.find_blend_shape_by_name("blink"); if b >= 0: f.set_blend_shape_value(b, 1.0)

func _process(dt: float) -> void:
	_t -= dt
	if _t <= 0.0: _t = 0.4; visible = G.rig.head().distance_squared_to(global_position) < 2000.0

func _exit_tree() -> void: if all.get(i) == self: all.erase(i)

func wake() -> void:
	## the blue leaves the face, and the knees give way
	awake = true; m.set_process(true); m.ap.play(); m.express(""); m.play("shake", 0.5, 0.85); create_tween().tween_method(func(x: float): m.param("flash_col", Color(0.46, 0.68, 0.92, x)), 0.36, 0.0, 1.5); if body: body.queue_free(); m.set_shadow(global_position + Vector3(0, 0.02, 0), Vector3.UP, 0.5)
	await get_tree().create_timer(1.9).timeout
	if is_inside_tree(): m.play("sit_ground", 0.5)

static func ice(k: int, on: bool) -> void:
	for s: String in ["", "_c", "_g"]: if G.world.moving.has("ice%d%s" % [k, s]): G.world.moving["ice%d%s" % [k, s]].visible = on
