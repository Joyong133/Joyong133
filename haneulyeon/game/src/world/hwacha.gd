class_name Hwacha extends Item
## 화차: a cart full of fire arrows. It shoots away from whoever lights the fuse.
const LOAD := 11.0
const SPEED := 30.0
const DROP := 11.0
var wait := 0.0
var body: Node3D
var _back := 0.0
var _q: Array = []                     # [seconds to go, sideways, up]

static func put(p: Vector3, yaw := 0.0) -> Hwacha:
	var n := Hwacha.new(); G.main.places.add_child(n); n.global_position = p; n.body = Props.make("hwacha"); n.add_child(n.body); n.body.rotation.y = yaw; n.label = "화차 쏘기"; n.reach = 2.7; n.tall = 1.9; n.mark = "fire"; n.tint = Color("ffb45a")
	var s := StaticBody3D.new(); s.set_meta("no_climb", true); s.collision_layer = 1; s.collision_mask = 0; var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(1.5, 1.3, 1.5); c.shape = b; c.position.y = 0.75; s.add_child(c); n.add_child(s); return n

func _mark(o: Vector3, f: Vector3) -> Foe:
	## somebody in front of the cart; a few arrows always go astray
	if randf() < 0.15: return null
	var l := G.foes.filter(func(e: Foe) -> bool:
		if not e.alive() or e.hidden: return false
		var d := e.global_position - o; var L := Vector2(d.x, d.z).length(); return L > 2.0 and L < 30.0 and absf(d.y) < 9.0 and Vector3(d.x, 0, d.z).normalized().dot(f) > 0.80)
	return l.pick_random() if l.size() else null
func _lob(o: Vector3, p: Vector3, run: Vector3) -> Vector3:
	## the throw that comes down on a place, a little ahead of whoever runs
	var T := o.distance_to(p) / SPEED; p += Vector3(run.x, 0, run.z) * T * 0.8; T = maxf(o.distance_to(p) / SPEED, 0.05); return (p - o) / T + Vector3(0, DROP * T * 0.5, 0)

func ready_for(_h: Hero) -> bool: return on and wait <= 0.0
func shown() -> bool: return on
func use(h: Hero) -> void:
	var d := global_position - h.global_position; d.y = 0; wait = LOAD; var y := atan2(d.x, d.z); create_tween().tween_method(func(a: float) -> void: body.rotation.y = a, lerp_angle(y, body.rotation.y, 1.0), y, 0.28).set_trans(Tween.TRANS_BACK)
	h.face = atan2(-d.x, -d.z); h._state(Hero.BUSY); h.model.play("interact", 0.1, 1.5, -1.0, true); get_tree().create_timer(0.7).timeout.connect(func(): if h.state == Hero.BUSY: h._state(Hero.GROUND))
	Sfx.play("fire", global_position, 0.0, 1.5); for i in 26: _q.append([0.42 + i * 0.035, randf_range(-1.0, 1.0), randf_range(0.0, 1.0)])

func _process(dt: float) -> void:
	if G.paused: return
	if wait > 0.0:
		wait -= dt
		if wait <= 0.0: Sfx.play("lock", global_position); Fx.motes(global_position + Vector3(0, 1.6, 0), Color("ffe7a0"), 5, 0.8, 0.09, 0.8, -0.3)
	_back = move_toward(_back, 0.0, dt * 1.2); var f := Vector3(sin(body.rotation.y), 0, cos(body.rotation.y)); body.position = -f * _back
	for i in range(_q.size() - 1, -1, -1):
		_q[i][0] -= dt
		if _q[i][0] > 0.0: continue
		var q: Array = _q[i]; _q.remove_at(i); var s := Vector3(f.z, 0, -f.x); var o := global_position + f * 1.1 + Vector3(0, 1.35 + 0.35 * float(q[2]), 0) + s * 0.45 * float(q[1]); var v := (f + s * 0.34 * float(q[1]) + Vector3(0, 0.02 + 0.13 * float(q[2]), 0)).normalized() * SPEED
		var e := _mark(o, f)
		if e: v = _lob(o, e.mid() + Vector3(randf_range(-0.5, 0.5), randf_range(-0.3, 0.3), randf_range(-0.5, 0.5)), e.velocity)
		Shot.fire(o, v, {look = "arrow", el = G.FIRE, by = G.hero, power = 0.50, drop = DROP, life = 1.7, radius = 0.42, boom = 1.5}); _back = minf(_back + 0.035, 0.28); Fx.motes(o, Color("ffb45a"), 1, 0.4, 0.06, 0.8, 0.2)
		if i % 3 == 0: Sfx.play("bow", o, -2.0, randf_range(0.9, 1.15)); Fx.motes(o - f * 0.3, Color(0.85, 0.87, 0.93, 0.7), 3, 1.4, 0.42, 1.2, -0.4, "motes", false)
		if i % 6 == 0: G.rumble("both", 0.5, 0.06); G.rig.shake = 0.12; Fx.light(o, Color("ff9a3c"), 7.0, 0.15)
