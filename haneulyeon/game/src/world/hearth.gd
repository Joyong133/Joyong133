class_name Hearth extends Item
## A brazier that waits for a hand, or for a spark: where it burns nobody freezes.
var flame: Flame
var lit := false
var wait := 0.0
var warm := []
var far := 6.0
var changed := Callable()

static func put(p: Vector3, size := 1.55, burning := false) -> Hearth:
	var n := Hearth.new(); G.main.add_child(n); n.global_position = p; var b := Props.make("brazier"); n.add_child(b); b.scale = Vector3.ONE * size
	n.flame = Flame.new(1.25 * size, Color("ff9a3c")); n.add_child(n.flame); n.flame.position.y = 1.08 * size; n.label = "화로에 불 붙이기"; n.reach = 2.6; n.tall = 1.9; n.mark = "fire"; n.tint = Color("ffb45a")
	var bd := StaticBody3D.new(); bd.set_meta("no_climb", true); bd.collision_layer = 1; bd.collision_mask = 0; var c := CollisionShape3D.new(); var s := CylinderShape3D.new(); s.radius = 0.42 * size; s.height = 1.2 * size; c.shape = s; c.position.y = 0.6 * size; bd.add_child(c); n.add_child(bd)
	if burning: n.light(true)
	return n

func ready_for(_h: Hero) -> bool: return on and not lit and wait <= 0.0
func shown() -> bool: return on and not lit
func use(_h: Hero) -> void: light()

func light(quiet := false) -> void:
	if lit: return
	lit = true; flame.want = 1.0; warm = [global_position, far]
	if Frost.on: Frost.on.fires.append(warm)
	if not quiet: Sfx.play("fire", global_position, 0.0, 1.1); Fx.motes(global_position + Vector3(0, 1.8, 0), Color("ffb45a"), 1, 1.0, 0.07, 1.4, -0.9); Fx.light(global_position + Vector3(0, 2, 0), Color("ff9a3c"), 9.0, 0.6)
	if changed.is_valid(): changed.call()

func out(sec := 6.0) -> void:
	if not lit: return
	lit = false; wait = sec; flame.want = 0.0; if Frost.on: Frost.on.fires.erase(warm)
	Sfx.play("steam", global_position, 0.0); Fx.motes(global_position + Vector3(0, 1.8, 0), Color(0.93, 0.95, 1.0, 0.8), 3, 1.6, 0.5, 1.6, -0.9, "up", false)
	if changed.is_valid(): changed.call()

func _process(dt: float) -> void:
	if not G.paused: wait = maxf(wait - dt, 0.0)
func _exit_tree() -> void:
	super(); if Frost.on and lit: Frost.on.fires.erase(warm)
