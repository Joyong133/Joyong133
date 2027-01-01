class_name Turner extends Item
## A stone grandfather who looks the wrong way. Every push turns him an eighth of a circle; whoever holds his hand turns with him.
const STEP := TAU / 8.0
var node: Node3D
var k := 0                       # eighths still missing
var mate: Turner
var eyes: Array[MeshInstance3D] = []
var _yaw := 0.0                  # turned the right way
var _now := 0.0
var _busy := false
signal turned

func setup(n: Node3D, to: Vector3, off: int) -> Turner:
	## n faces +Z by itself; "to" is what he should look at
	node = n; k = off; position = n.global_position; reach = 2.5; tall = 2.2; label = "하르방 돌리기"; tint = Color("bfe9ff"); var d := to - position; _yaw = atan2(d.x, d.z); _now = _yaw - STEP * k; node.rotation.y = _now
	for s: float in [-1.0, 1.0]: var g := Fx.glow(0.46, Color("aef2ff"), 0.0); node.add_child(g); g.position = Vector3(s * 0.168, 2.14, 0.44); eyes.append(g)
	_glow(1.0 if right() else 0.0); return self

func right() -> bool: return k == 0
func ready_for(_h: Hero) -> bool: return on
func _glow(x: float) -> void:
	for g in eyes: g.visible = x > 0.01; g.material_override.set_shader_parameter("gain", 1.5 * x)

func use(h: Hero) -> void:
	if _busy or (mate and mate._busy): return
	h._state(Hero.BUSY); var d := position - h.global_position; h.face = atan2(-d.x, -d.z); h.model.play("push", 0.15, 1.5); turn()
	if mate: mate.turn()
	await get_tree().create_timer(1.0).timeout
	if h.state == Hero.BUSY: h._state(Hero.GROUND); h.model.play("idle", 0.25)

func speak(sec: float) -> void:
	## the eyes swell and fade with the words
	var tw := create_tween(); var n := maxi(int(sec / 0.42), 1)
	for i in n: tw.tween_method(_glow, 1.0, 1.9, 0.2); tw.tween_method(_glow, 1.9, 1.0, 0.22)

func turn() -> void:
	_busy = true; k = posmod(k - 1, 8); Sfx.play("grind", position); Fx.dust(position, 1.6); G.rumble("both", 0.35, 0.5); var a := _now; _now += STEP; _glow(0.0)
	var tw := create_tween(); tw.tween_method(func(x: float): node.rotation.y = lerpf(a, _now, x), 0.0, 1.0, 0.95).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT); await tw.finished
	_busy = false
	if right(): _glow(1.0); Sfx.play("glint", position); Fx.motes(position + Vector3(0, 2.3, 0), Color("aef2ff"), 5, 0.6, 0.08, 1.2, -0.3)
	turned.emit()
