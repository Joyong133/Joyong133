class_name Lamp extends Breakable
## Stone lantern that takes fire from any blow of the fire element. A group of them opens something.
var fire: Flame
var lit := false
var group: Array = []
var done := Callable()
var _t := 0.0
var limit := 0.0                 # seconds it keeps burning alone, 0 = for good
func setup(p: Vector3, was := false) -> void:
	position = p; r = 0.7; var m := Props.make("lantern"); add_child(m); m.scale = Vector3.ONE * 1.1; fire = Flame.new(0.85, Color("ff8a3c"), was); add_child(fire); fire.position.y = 1.42; lit = was
func struck(el: int) -> void:
	if el == G.WATER and lit and not _all(): _out(); return
	if el != G.FIRE or lit: return
	lit = true; _t = limit; fire.want = 1.0; Fx.blast(global_position + Vector3(0, 1.6, 0), Color("ff9a4a"), 1.1); Sfx.play("ignite", global_position); G.rumble("right", 0.4, 0.1); G.note.emit("lamp", self)
	if _all() and done.is_valid(): done.call()
func _all() -> bool: return group.all(func(l): return l.lit)
func _out() -> void: lit = false; fire.want = 0.0; Fx.dust(global_position + Vector3(0, 1.5, 0), 0.6)
func tick(dt: float) -> void:
	if lit and limit > 0.0 and not _all():
		_t -= dt
		if _t <= 0.0: _out(); Sfx.play("hiss", global_position, -8.0)
