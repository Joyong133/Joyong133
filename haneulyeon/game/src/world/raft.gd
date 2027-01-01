class_name Raft extends Item
## 테우: a raft of cedar logs that carries the hero from one shore to the other.
const SPEED := 5.4
var ends: Array[Vector3] = []
var bend := Vector3.ZERO         # how far the middle of the way swings out, round rocks
var names := ["", ""]
var here := 0                    # the shore where it lies
var node: Node3D
var v := 0.0
var u := 0.0                     # where on the way, 0 the first shore, 1 the second
var going := false
var _hop := -1.0
var _a := Vector3.ZERO
var _b := Vector3.ZERO
var _t := 0.0
var _w := 0.0

func setup(a: Array, to: Array) -> void:
	ends = [Vector3(a[0], a[1], a[2]), Vector3(a[3], a[4], a[5])]; names = to; node = G.world.moving.raft; reach = 7.4; tall = 1.9; mark = "sail"; tint = Color("bfe9ff"); bend = Vector3(a[6], 0, a[7]) if a.size() > 7 else Vector3.ZERO; position = ends[0]; node.global_transform = Transform3D(Basis(Vector3.UP, _yaw(0, 1) + PI), ends[0])

func way(u: float) -> Vector3: var c := (ends[0] + ends[1]) * 0.5 + bend * 2.0; return ends[0].lerp(c, u).lerp(c.lerp(ends[1], u), u)
func _yaw(a: int, b: int) -> float: var d := way(0.15 if a == 0 else 0.85) - ends[a]; return atan2(-d.x, -d.z)          # the bow points along the way from shore a
func ready_for(h: Hero) -> bool: return on and not going and h.state in [Hero.GROUND, Hero.SWIM]
func shore(i: int) -> Vector3:
	## firm ground behind the landing
	var d := ends[i] - ends[1 - i]; d.y = 0; d = d.normalized()
	for k in range(4, 40):
		var p := ends[i] + d * k * 0.5; p.y = Props.top(p.x, p.z, ends[i].y + 7.0)
		if p.y > ends[i].y + 0.25: p += d * 0.9; p.y = Props.top(p.x, p.z, ends[i].y + 7.0); return p
	return ends[i]

func use(h: Hero) -> void:
	var i := 0 if h.global_position.distance_to(ends[0]) < h.global_position.distance_to(ends[1]) else 1; going = true; h.carried = true; h._state(Hero.BUSY); h.velocity = Vector3.ZERO
	if i != here: await G.rig.fade(1.0, 0.25); here = i; u = float(i); node.global_transform = Transform3D(Basis(Vector3.UP, _yaw(i, 1 - i) + PI), ends[i]); await G.rig.fade(0.0, 0.3)
	_a = h.global_position; _b = deck(); _hop = 0.0; h.model.play("jump", 0.1); Sfx.play("jump", _a)

func deck() -> Vector3: return node.to_global(Vector3(0, 0.33, 1.75))

func tick(dt: float) -> void:
	_t += dt; var h := G.hero
	if not going: position = ends[0] if h.global_position.distance_squared_to(ends[0]) < h.global_position.distance_squared_to(ends[1]) else ends[1]; label = "테우 타기  →  %s" % names[1 if position == ends[0] else 0]
	var p := node.global_position; var to := ends[1 - here]; var yaw := node.rotation.y; var d := to - p; d.y = 0
	if going and _hop < 0.0 and h.carried:
		v = minf(move_toward(v, SPEED, dt * 1.8), maxf(d.length() * 0.9, 0.25)); var sg := 1.0 if here == 0 else -1.0; var L := ends[0].distance_to(ends[1]) + bend.length() * 0.8; var was := p; u = clampf(u + sg * v * dt / L, 0.0, 1.0); p = way(u); var g := way(clampf(u + sg * 0.03, 0.0, 1.0)) - was; yaw = lerp_angle(yaw, atan2(-g.x, -g.z), 1.0 - exp(-1.3 * dt)); _w -= dt
		if _w <= 0.0: _w = 0.28; var f := -node.global_basis.z; Fx.ripple(p - f * 2.4 + Vector3(0, 0.04, 0), 1.2); Fx.motes(p + f * 2.5 + Vector3(0, 0.1, 0), Color(0.88, 0.97, 1.0, 0.85), 4, 0.5, 0.05, 0.8, 1.2, "up", false)
		if fmod(_t, 2.4) < dt: Sfx.play("oar", p, -2.0)
		if d.length() < 0.3 or u == (1.0 if here == 0 else 0.0): here = 1 - here; u = float(here); v = 0.0; _a = deck(); _b = shore(here); _hop = 0.0; h.model.play("jump", 0.1); Sfx.play("jump", p)
	p.y = ends[0].y - 0.02 + 0.045 * sin(_t * 1.25); node.global_transform = Transform3D(Basis(Vector3.UP, yaw) * Basis.from_euler(Vector3(0.016 * sin(_t * 1.1), 0, 0.020 * sin(_t * 0.83 + 1.0))), p)
	if not going: return
	if _hop >= 0.0:
		_hop += dt / 0.62; var k := minf(_hop, 1.0); var on_raft := _b.distance_to(deck()) < 1.2
		if on_raft: _b = deck()
		h.global_position = _a.lerp(_b, k) + Vector3(0, 4.0 * k * (1.0 - k) * (1.1 + maxf(_b.y - _a.y, 0.0) * 0.35), 0); var q := _b - _a; h.face = atan2(-q.x, -q.z) if Vector2(q.x, q.z).length() > 0.3 else h.face
		if k >= 1.0:
			_hop = -1.0; Sfx.play("land", _b)
			if on_raft: h.model.play("idle", 0.2); h.face = _yaw(here, 1 - here); Fx.ripple(node.global_position, 2.2)
			else: h.carried = false; going = false; h._state(Hero.GROUND); h.safe_pos = _b; h.model.play("land", 0.1); G.note.emit("raft", here)
	elif h.carried: h.global_position = deck()
