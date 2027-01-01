class_name Clue extends Item
## Something the story wants looked at: a mitten in the snow, tracks, a bowl before a door.
var act := Callable()
var body: Node3D
var spark: MeshInstance3D
var _t := randf() * 6.0

static func put(p: Vector3, text: String, f := Callable(), what := "", size := 1.0, turn := 0.0) -> Clue:
	var n := Clue.new(); G.main.places.add_child(n); n.global_position = p; n.label = text; n.act = f; n.reach = 2.4; n.tall = 0.75; n.mark = "quest"; n.tint = Color("ffd257")
	if what != "": n.body = Props.make(what); n.add_child(n.body); n.body.scale = Vector3.ONE * size; n.body.rotation.y = turn
	n.spark = Fx.glow(0.55, Color("ffe7a0"), 0.9); n.add_child(n.spark); n.spark.position.y = 0.32; return n

func _process(dt: float) -> void:
	_t += dt; spark.scale = Vector3.ONE * (0.20 + 0.09 * sin(_t * 3.1)); spark.position.y = 0.32 + 0.05 * sin(_t * 1.7)
func use(h: Hero) -> void:
	on = false; Sfx.play("glint", global_position, -4.0); Fx.motes(global_position + Vector3(0, 0.3, 0), Color("ffe7a0"), 5, 0.9, 0.06, 0.8, -0.3); var d := global_position - h.global_position; h.face = atan2(-d.x, -d.z)
	if h.state == Hero.GROUND: h.model.play("kneel" if tall < 0.9 else "interact", 0.2, 1.3, -1.0, true); h._state(Hero.BUSY); get_tree().create_timer(0.9).timeout.connect(func(): if h.state == Hero.BUSY: h._state(Hero.GROUND))
	if act.is_valid(): act.call()
	else: queue_free()
