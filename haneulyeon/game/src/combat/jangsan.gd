class_name Jangsan extends Foe
## 장산범: white hair down to the ground and voices it has taken from others. It hunts in circles, strikes with its hair,
## and when it grows dangerous for it, it hides among people one knows. They all call. Only one of them has the shadow of a beast.

enum {COME, PROWL, SWIPE, POUNCE, WHIRL, SPEARS, WAIL, LURE, DOWN, FLEE, GONE}
const PALE := Color("dfe9ff")
const CALLS := {
	hani = ["여기야, 이쪽으로 와!", "왜 나를 못 알아봐?"], danhwi = ["어이, 뭐 해! 이리 오라니까!", "나라고, 나!"], mujin = ["이쪽이오. 어서 오시오.", "길은 여기 있소."], eunbyeol = ["같이 가! 나 여기 있어!", "손 좀 잡아 줘…"],
	seolha = ["…추워요. 이리 오세요.", "저예요. 믿어 주세요."], yeoul = ["이쪽이야. 물소리 들리지?", "빨리 와, 늦기 전에."], hojin = ["총 내려. 나다.", "이쪽이다. 따라와."]}

class Figure extends Foe:
	## somebody one knows, or what looks like it
	var boss_: Jangsan
	var real := false
	var m: CharModel
	var age := 0.0
	func setup() -> void: pass
	func alive() -> bool: return is_instance_valid(boss_) and boss_.phase == LURE and age > 0.5
	func mid() -> Vector3: return global_position + Vector3(0, 1.05, 0)
	func ward(_h: Node3D, _how: String, _e: int) -> float: return 0.0
	func take(_d: float, _h: Node3D, _how: String, _e: int) -> void: boss_.touched(self)
	func set_aura(_e: int, _s: float) -> void: pass
	func status(_k: String, _s: float) -> void: pass
	func burn(_a: float, _b: float, _c: Color) -> void: pass
	func crack(_k: float) -> void: pass
	func drag(_d: Vector3) -> void: pass
	func tick(dt: float) -> void:
		age += dt; var d := G.hero.global_position - global_position; m.rotation.y = atan2(-d.x, -d.z); m.param("dissolve", clampf(1.0 - age / 0.5, 0.0, 1.0))
		if not real: m.set_shadow(global_position + Vector3(0, 0.02, 0), G.world.normal(global_position.x, global_position.z), 0.5 * minf(age, 1.0))

var rig: JangsanRig
var gust: Gust
var phase := COME
var clk := 0.0
var stage := 0
var n_atk := 0
var left := 0
var room := 13.0                     # how far from the middle it goes
var c := Vector3.ZERO
var flee_at := 0.0                   # the first time it gets away at this share of its life
var done := Callable()
var hold := false                    # listens, does not strike yet
var goal := Vector3.ZERO
var start_ := Vector3.ZERO
var figures: Array[Figure] = []
var _did := 0
var _tick := 0.0
var _later: Array = []
var _spikes: Array = []              # [node, age]
var _rows: Array = []
var _long := 3.0
var _last := -1
static var _tuft: ArrayMesh
static var _taught := false

func setup() -> void:
	boss = true; info = {ko = "장산범", hp = 5200.0, atk = 118.0, spd = 6.0, r = 0.85, tall = 1.95, scale = 1.18, exp = 700, coin = 300, poise = 21.0}
	radius = info.r; tall = info.tall; _size = info.scale; hp_max = info.hp * (1.0 + 0.22 * (lvl - 1)); hp = hp_max; poise = info.poise; el = G.METAL; c = home
	collision_layer = 4; collision_mask = 1; floor_snap_length = 0.5; floor_max_angle = deg_to_rad(55); _q.collision_mask = 1; var cs := CollisionShape3D.new(); var sh := CapsuleShape3D.new(); sh.radius = 0.6; sh.height = 1.9; cs.shape = sh; cs.position.y = 0.95; add_child(cs)
	rig = JangsanRig.new(); add_child(rig); rig.build(); beast = rig; rig.scale = Vector3.ONE * _size; rig.mi.lod_bias = 0.5; rig.mi.extra_cull_margin = 1.5; rig.anger = 0.6; gust = Gust.make(self, Color("86b8ff"), Color("f6faff"), 0.5); _face(face); _go2(COME)

func alive() -> bool: return state != DEAD and phase not in [FLEE, GONE]
func mid() -> Vector3: return global_position + Vector3(0, tall * 0.55, 0)
func power() -> float: return info.atk * (1.0 + 0.12 * (lvl - 1)) * (1.0 + 0.15 * stage)
func _go2(p: int) -> void: phase = p; t = 0.0; _did = 0; _tick = 0.0
func _after(s: float, f: Callable) -> void: _later.append([s, f])
func _snd(n: String, db := 0.0, k := 1.0, p := Vector3.INF) -> void: Sfx.play(n, mid() if p == Vector3.INF else p, db, k)
func _rest() -> void: rig.act = ""; rig.hit = -1.0; rig.wind = 0.0; _go2(PROWL)

# ------------------------------------------------------------------ the frame
func tick(dt: float) -> void:
	var h := G.hero; var d := h.global_position - global_position; _far = d.length(); _effects(dt); t += dt; clk += dt
	for i in range(_later.size() - 1, -1, -1):
		_later[i][0] -= dt
		if _later[i][0] <= 0.0: var f: Callable = _later[i][1]; _later.remove_at(i); if alive(): f.call()
	_hair(dt); var flat := Vector3(d.x, 0, d.z); var L := flat.length(); var v := Vector3.ZERO; var slow := 0.55 if st.has("frost") or st.has("stone") or st.has("mire") else 1.0; t -= dt * (1.0 - slow)
	rig.gaze = h.chest() if phase in [PROWL, SWIPE, SPEARS, COME] else Vector3.INF; rig.limp = move_toward(rig.limp, 1.0 if phase == DOWN else 0.0, dt * 4.0); rig.whirl = move_toward(rig.whirl, 1.0 if phase == WHIRL and _did > 0 else 0.0, dt * 3.0)
	match phase:
		COME:
			_turn(flat, 4.0, dt)
			if _did == 0 and t > 0.5: _did = 1; rig.act = "roar"; rig.wind = 1.0; rig.hit = 0.0; _snd("wail", 2.0); Fx.ring(global_position, PALE, 7.0, 0.9); G.rig.shake = 0.4; G.rumble("both", 0.7, 0.4)
			if _did == 1: rig.hit = t - 0.5
			if t > 2.1: _rest()
		PROWL: v = _prowl(h, flat, L, dt)
		SWIPE: v = _swipe(h, flat, L, dt)
		POUNCE: v = _pounce(h, flat, dt)
		WHIRL: v = _whirl(h, flat, L, dt)
		SPEARS: _spears(h, flat, dt)
		WAIL: _wail(h, flat, dt)
		LURE: _lure(h, dt)
		DOWN: if t > _long: poise = info.poise; _rest()
		FLEE:
			rig.fade(clampf(t / 0.7, 0.0, 1.0)); velocity.y = 0.0
			if fmod(t, 0.1) < dt and t < 0.9: _mist(global_position, 1.6)
			if t > 1.4: remove(); return
		GONE:
			rig.limp = 1.0; rig.shut = 1.0; rig.fade(clampf((t - 1.2) / 1.8, 0.0, 1.0))
			if t > 0.8 and t < 3.0 and fmod(t, 0.16) < dt: Fx.motes(mid(), PALE, 1, 1.4, 0.07, 2.2, -0.9); Fx.motes(mid() + Vector3(0, 0.4, 0), Color("ffe9a8"), 5, 2.0, 0.13, 1.6, -1.8)
			if t > 3.4: remove(); return
	var out_ := global_position - c; out_.y = 0
	if out_.length() > room and phase != COME: v -= out_.normalized() * (out_.length() - room) * 2.0
	if phase != LURE: _move(v * slow, dt)

func _next(L: float) -> void:
	n_atk += 1; var l: Array = [SWIPE, SWIPE, WHIRL, WAIL] if L < 4.6 else [POUNCE, SPEARS, POUNCE, WAIL] if L < 10.0 else [POUNCE, SPEARS]
	if n_atk <= 3: l = [[SWIPE if L < 5.0 else POUNCE, SPEARS, WHIRL][n_atk - 1]]
	elif n_atk % (6 - stage) == 4 - stage: l = [LURE]
	l = l.filter(func(x: int) -> bool: return x != _last) if l.any(func(x: int) -> bool: return x != _last) else l
	_last = l.pick_random(); left = {SWIPE: 1 + stage, POUNCE: [0, 2][stage]}.get(_last, 0); _go2(_last)

func _prowl(_h: Hero, flat: Vector3, L: float, dt: float) -> Vector3:
	var f := flat.normalized(); var side := Vector3(-f.z, 0, f.x) * _side; var ring := 5.4 + 0.8 * sin(clk * 0.7); var v := (side + f * clampf((L - ring) * 0.6, -1.0, 1.0)).normalized() * 2.7 if L < ring + 4.0 else f * float(info.spd)
	if fmod(t, 1.7) < dt and randf() < 0.3: _side = -_side
	_turn(v, 6.0, dt)
	if t > [1.35, 0.75][stage] and not hold and G.hero.alive() and absf(G.hero.global_position.y - global_position.y) < 5.0: _next(L)
	return fwd() * v.length() * clampf(fwd().dot(v.normalized()) + 0.2, 0.15, 1.0)

# ------------------------------------------------------------------ what it does
func _tell(sec: float, big := false) -> void:
	Fx.shape(3, "quad", Transform3D(Basis(), mid() + Vector3(0, 0.9, 0) + fwd() * 0.9), Color("ff6a4a") if big else Color("ffe08a"), sec, 0.25, 1.2, 1.5); _snd("glint", -4.0)

func _swipe(h: Hero, flat: Vector3, L: float, dt: float) -> Vector3:
	## left, right and both
	var last := left <= 0; var T := 0.46 if _did < 100 else 0.30; rig.act = "stomp" if last and stage > 0 else ("swipeL" if left % 2 == 1 else "swipeR")
	if t < T:
		rig.hit = -1.0; rig.wind = t / T; _turn(flat, 9.0, dt)
		if _did % 100 == 0 and t > 0.06: _did += 1; _tell(T, rig.act == "stomp"); if rig.act == "stomp": goal = global_position + fwd() * 1.9; Fx.warn(goal, 2.9, T - 0.06)
		return fwd() * (4.0 if L > 2.6 else 0.0)
	rig.hit = t - T
	if _did % 100 == 1:
		_did += 1; var f := fwd()
		if rig.act == "stomp":
			var q := global_position + f * 1.9; Fx.blast(q, PALE, 2.9); _snd("slam"); G.rig.shake = 0.4; G.rumble("both", 0.7, 0.18)
			if Vector2(h.global_position.x - q.x, h.global_position.z - q.z).length() < 2.9 and absf(h.global_position.y - q.y) < 1.7: h.damage(power() * 1.1, self, "heavy")
		else:
			_snd("swing_big"); Fx.shape(0, "arc", Transform3D(Basis.looking_at(f, Vector3.UP) * Basis(Vector3.BACK, 0.35 if rig.act == "swipeL" else -0.35) * Basis.from_scale(Vector3(-1.0 if rig.act == "swipeR" else 1.0, 1, 1) * 2.5), global_position + Vector3(0, 1.0, 0)), PALE, 0.30, 1.0, 1.0, 1.3)
			if L < 3.6 and absf(h.global_position.y - global_position.y) < 2.2 and (L < 1.0 or f.dot(flat / L) > 0.35): h.damage(power() * 0.72, self, "")
	if left > 0 and t > T + 0.30: left -= 1; _go2(SWIPE); _did = 100
	elif t > T + 0.95: _rest()
	return fwd() * 5.5 if t < T + 0.14 and L > 1.6 else Vector3.ZERO

func _pounce(h: Hero, flat: Vector3, dt: float) -> Vector3:
	var T := 0.62 if _did < 100 else 0.34; const A := 0.46; rig.act = "pounce"; rig.air = A
	if t < T:
		rig.hit = -1.0; rig.wind = t / T; _turn(flat, 9.0, dt)
		if _did % 100 == 0 and t > 0.12: _did += 1; goal = _inside(h.global_position + h.velocity * 0.22); Fx.warn(goal, 2.6, T - 0.12 + A); _tell(T, true); _snd("growl", 0.0, 1.15)
		return Vector3.ZERO
	var k := clampf((t - T) / A, 0.0, 1.0); rig.hit = t - T
	if _did % 100 == 1: _did += 1; start_ = global_position; _snd("whoosh", 2.0, 0.8)
	if _did % 100 == 2:
		rig.position.y = 1.9 * sin(k * PI); var q := goal - start_; q.y = 0; _turn(q, 12.0, dt)
		if k < 1.0: return (q / A).limit_length(30.0)
		_did += 1; rig.position.y = 0.0; Fx.ring(global_position, PALE, 2.8); Fx.dust(global_position, 2.2); _snd("slam"); G.rig.shake = 0.35; G.rumble("both", 0.6, 0.15); Breakable.sweep(global_position, 2.2, el)
		if Vector2(h.global_position.x - goal.x, h.global_position.z - goal.z).length() < 2.6 and absf(h.global_position.y - global_position.y) < 1.7: h.damage(power() * 1.0, self, "heavy"); _chill(8.0)
	if left > 0 and t > T + A + 0.22: left -= 1; _go2(POUNCE); _did = 100
	elif t > T + A + 0.85: _rest()
	return Vector3.ZERO

func _whirl(h: Hero, flat: Vector3, L: float, dt: float) -> Vector3:
	## it turns until the hair stands out like blades
	const T := 0.85; var D := 2.1 + 0.7 * stage; rig.act = ""
	if t < T:
		_turn(flat, 6.0, dt)
		if _did == 0 and t > 0.05: _did = 1; Fx.warn(global_position, 4.1, T); _tell(T, true); _snd("growl", 0.0, 0.85)
		return Vector3.ZERO
	if t < T + D:
		if _did == 1: _did = 2; _snd("whirl", 2.0)
		_face(face + 15.0 * dt); _tick -= dt
		if _tick <= 0.0:
			_tick = 0.20; for i in 2: Fx.shape(0, "arc", Transform3D(Basis(Vector3.UP, face + i * PI) * Basis.from_scale(Vector3.ONE * (3.4 - 0.9 * i)), global_position + Vector3(0, 0.9 + 0.5 * i, 0)), PALE, 0.26, 1.0, 1.0, 0.9)
			if L < 4.0 and h.global_position.y - global_position.y < 2.0: h.damage(power() * 0.42, self, "")
			if randf() < 0.4: Fx.dust(global_position + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2)), 1.4)
		return flat.normalized() * (3.4 + 0.8 * stage) if L > 0.8 else Vector3.ZERO
	rig.limp = 0.5                                                       # dizzy: the time to strike
	if t > T + D + 1.5: rig.limp = 0.0; _rest()
	return Vector3.ZERO

func _spears(h: Hero, flat: Vector3, dt: float) -> void:
	## the hair goes into the ground and comes out again elsewhere
	var T := 0.95 - 0.1 * stage; rig.act = "stomp"
	if t < T:
		rig.hit = -1.0; rig.wind = smoothstep(0.0, 0.7, t / T); _turn(flat, 8.0 if _did == 0 else 0.0, dt)
		if _did == 0 and t > 0.25:
			_did = 1; _tell(T, true); _rows.clear(); var n := 3 + 2 * stage; var a0 := atan2(-flat.x, -flat.z)
			for i in n:
				var a := a0 + (i - (n - 1) * 0.5) * 0.42
				for j in 6: var p := global_position + Vector3(-sin(a), 0, -cos(a)) * (1.9 + 1.55 * j); p.y = Props.top(p.x, p.z, global_position.y + 2.5); var w := T - 0.25 + j * 0.10; _rows.append([p, w]); if Vector2(p.x - c.x, p.z - c.z).length() < room + 3.0: Fx.warn(p, 0.92, w)
			for q: Array in _rows: var p: Vector3 = q[0]; _after(q[1], func(): _spike(p))
		return
	rig.hit = t - T
	if _did == 1: _did = 2; _snd("slam"); G.rig.shake = 0.35; Fx.dust(global_position + fwd() * 1.2, 2.0)
	if _did == 2 and stage > 0 and t > T + 0.9:
		_did = 3
		for i in 5: var a := TAU * i / 5.0 + randf(); var p := _inside(h.global_position + Vector3(cos(a), 0, sin(a)) * (1.5 if i > 0 else 0.0)); p.y = Props.top(p.x, p.z, c.y + 4.0); Fx.warn(p, 1.05, 0.75); _after(0.75, func(): _spike(p))
	if t > T + 1.5 + 0.5 * stage: _rest()

func _spike(p: Vector3) -> void:
	var n: MeshInstance3D
	for q: Array in _spikes: if q[1] > 0.9: n = q[0]; q[1] = 0.0; break
	if n == null:
		n = MeshInstance3D.new(); n.mesh = tuft(); n.material_override = CharModel.mat_for(Shot.plain(Color(0.90, 0.93, 1.0, 0.0)), false, false); n.top_level = true; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n); _spikes.append([n, 0.0])
	n.global_position = p - Vector3(0, 2.2, 0); n.set_meta("y", p.y); n.rotation = Vector3(randf_range(-0.2, 0.2), randf() * TAU, randf_range(-0.2, 0.2)); n.visible = true; _snd("spear", -3.0, randf_range(0.9, 1.15), p); Fx.motes(p + Vector3(0, 0.2, 0), Color(0.94, 0.97, 1.0, 0.9), 3, 0.5, 0.16, 0.8, 0.6, "up", false)
	var d := G.hero.global_position - p; if Vector2(d.x, d.z).length() < 1.0 and absf(d.y) < 1.6: G.hero.damage(power() * 0.6, self, "")

func _hair(dt: float) -> void:
	for q: Array in _spikes:
		q[1] += dt; var n: MeshInstance3D = q[0]; var a: float = q[1]; n.visible = a < 0.85
		if n.visible: n.global_position.y = float(n.get_meta("y")) - 2.2 * (1.0 - smoothstep(0.0, 0.07, a)) - 2.2 * smoothstep(0.42, 0.82, a)

static func tuft() -> ArrayMesh:
	if _tuft: return _tuft
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); var g := RandomNumberGenerator.new(); g.seed = 7
	for i in 9:
		var a := i * 2.4; var o := Vector3(cos(a), 0, sin(a)); var b := o * 0.05 * sqrt(float(i)) - Vector3(0, 0.15, 0); var H := g.randf_range(1.25, 2.0) * (1.0 - 0.045 * i); var w := 0.095 - 0.005 * i; var out_ := g.randf_range(0.05, 0.26); var P: Array = []
		for k in 5:
			var u := k / 4.0; var p := b + Vector3(0, H * u, 0) + o * out_ * u * u + Vector3(sin(u * 4.0 + a), 0, cos(u * 4.0 + a)) * 0.03; var r := w * pow(1.0 - u, 0.8) + 0.002; var ring: Array = []
			for j in 5: var q := TAU * j / 5.0; ring.append(p + Vector3(cos(q), 0, sin(q)) * r)
			P.append(ring)
		for k in 4:
			for j in 5:
				var n := (j + 1) % 5
				for v: Vector3 in [P[k][j], P[k + 1][n], P[k + 1][j], P[k][j], P[k][n], P[k + 1][n]]: s.set_color(Color(0.55 + 0.45 * clampf(v.y / 1.2, 0.0, 1.0), 0.45, 0, 1)); s.set_uv(Vector2(0.5, 0.5)); s.add_vertex(v)
	s.index(); s.generate_normals(); _tuft = s.commit(); return _tuft

func _wail(h: Hero, flat: Vector3, dt: float) -> void:
	## all the voices at once
	const T := 1.05; const R := 9.0; rig.act = "roar"
	if t < T:
		rig.hit = -1.0; rig.wind = t / T; _turn(flat, 5.0 if t < T - 0.35 else 0.0, dt)
		if _did == 0 and t > 0.1: _did = 1; _tell(T, true); _snd("inhale")
		if fmod(t, 0.09) < dt: Fx.motes(_mouth() + fwd() * 0.8, PALE, 0, 0.35, 0.06, 1.6, 0.0)
		if _did == 1 and t > T - 0.35: _did = 2; for i in 5: Fx.warn(global_position + fwd() * (1.6 + 1.6 * i), 0.9 + 0.72 * i, 0.35 + 0.03 * i)
		return
	rig.hit = t - T; var m := _mouth(); var f := fwd(); _tick -= dt
	if _did == 2: _did = 3; _snd("wail", 3.0); G.rig.shake = 0.5; G.rumble("both", 0.9, 0.5)
	if _tick <= 0.0 and t < T + 0.85:
		_tick = 0.14; var q := (f * R * 0.8 + Vector3(0, 0.9 - (m.y - global_position.y), 0)).normalized()
		Fx.shape(1, "ring", Transform3D(Basis.looking_at(q, Vector3.UP) * Basis(Vector3.RIGHT, PI / 2.0) * Basis.from_scale(Vector3.ONE * 2.6), m + q * 2.4), PALE, 0.5, 0.25, 1.6, 1.0); Fx.motes(m + q * R * 0.5, Color(0.92, 0.96, 1.0, 0.5), 3, 0.7, 0.5, 2.4, -0.1, "motes", false)
		var d := h.global_position - global_position; d.y = 0
		if d.length() < R and f.dot(d.normalized()) > cos(0.62): h.damage(power() * 0.24, self, ""); _chill(7.0); h.velocity += d.normalized() * 2.0
	var k := clampf((t - T) * 9.0, 0.0, 1.0) * clampf((T + 1.0 - t) * 5.0, 0.0, 1.0); gust.blow(m, m + f.rotated(Vector3.UP, 0.10 * sin(t * 13.0)) * R + Vector3(0, 0.9 - (m.y - global_position.y), 0), 8.5, k)
	if t > T + 1.7: _rest()

func _mouth() -> Vector3: return rig.sk.global_transform * rig.sk.get_bone_global_pose(rig.id.Head) * Vector3(0, -0.06, -0.28)
func _chill(x: float) -> void: if Frost.on: Frost.on.sap(x)
func _inside(p: Vector3) -> Vector3:
	var d := p - c; d.y = 0; d = d.limit_length(room - 0.5); var q := c + d; q.y = Props.top(q.x, q.z, c.y + 4.0); return q
func _mist(p: Vector3, k: float) -> void: Fx.motes(p + Vector3(0, 0.9, 0), Color(0.93, 0.96, 1.0, 0.85), 3, 1.3, 0.75 * k, 1.5 * k, -0.08, "motes", false)

# ------------------------------------------------------------------ borrowed faces
func _lure(h: Hero, dt: float) -> void:
	var l: Array = h.team.filter(func(n: String) -> bool: return n != h.cur and CALLS.has(n)); var n := mini(3 + stage, l.size())
	if n < 2: _rest(); return
	if _did == 0:
		_did = 1; rig.act = ""; rig.hit = -1.0; _snd("vanish"); _tick = 0.0; set_meta("true", randi() % n); set_meta("turn", randf() * TAU)
		for i in 3: _mist(global_position, 1.6)
	if t < 0.5: rig.fade(t / 0.5); return
	hidden = true
	if figures.size() < n and _did == 1:
		_tick -= dt
		if _tick <= 0.0:
			_tick = 0.12; var i := figures.size(); var a: float = float(get_meta("turn")) + i * TAU / n; var p := _inside(c + Vector3(cos(a), 0, sin(a)) * minf(room * 0.62, 7.5)); var f := Figure.new(); f.boss_ = self; f.real = i == int(get_meta("true")); f.kind = "figure"; f.radius = 0.5; f.tall = 1.75; f.info = info; f.el = -1; f.collision_layer = 0; f.collision_mask = 0
			G.main.add_child(f); f.global_position = p; f.home = p; f.m = CharModel.make(l[i], true, not f.real); f.add_child(f.m); f.m.scale = Vector3.ONE * float(Roster.WHO[l[i]].get("scale", 1.0)); f.m.param("dissolve", 1.0); f.set_meta("who", l[i]); G.foes.append(f); figures.append(f); _mist(p, 1.1)
			if f.real:                                                       # the body stays out of sight, its shadow does not
				global_position = p; var d := h.global_position - p; _face(atan2(-d.x, -d.z)); rig.fade(0.0); rig.mi.material_override = rig.mat.next_pass.next_pass; rig.scale = Vector3.ONE * _size * 1.15
		return
	if _did == 1:
		_did = 2; t = 1.0; _tick = 0.2
		for f in figures: f.m.play(["wave", "yell", "wave", "talk_b"][figures.find(f) % 4], 0.2, randf_range(0.9, 1.1))
		if not _taught: _taught = true; G.hud.hint([["lock", "모두 아는 얼굴이지만 진짜는 없다. 그림자가 짐승인 쪽이 장산범이다"]], "", 9.0)
	rig.tick(0.0, dt); var g := global_position; rig.shadow(g + Vector3(0, 0.03, 0), G.world.normal(g.x, g.z), 0.5 * clampf(t - 1.0, 0.0, 1.0)); _tick -= dt
	if _tick <= 0.0 and figures.size(): _tick = 1.25; var f: Figure = figures.pick_random(); var who := String(f.get_meta("who")); Fx.say(f.global_position + Vector3(0, 2.15, 0), CALLS[who].pick_random(), 2.0); f.m.talk(1.2); Sfx.play("lure", f.global_position, -2.0, randf_range(0.9, 1.15))
	if t > 11.0 - 1.5 * stage: unmask(); left = 0; _go2(POUNCE); _did = 100; return            # nobody saw through it

func touched(f: Figure) -> void:
	if phase != LURE: return
	if f.real:
		unmask(); _fall(4.2); Fx.number(mid() + Vector3(0, 1.2, 0), 0, Color("ffe08a"), 1.35, "들켰다!"); Fx.blast(global_position, Color("ffe08a"), 3.0); _snd("yelp", 2.0); G.rumble("both", 0.8, 0.2); return
	figures.erase(f); G.foes.erase(f); var p := f.global_position; Fx.number(p + Vector3(0, 2.0, 0), 0, PALE, 1.2, "가짜!"); Fx.blast(p, Color("9fdcff"), 2.6); _mist(p, 1.4); Sfx.play("ice_break", p); f.queue_free(); var h := G.hero
	if h.global_position.distance_to(p) < 5.0: h.damage(power() * 0.5, self, "heavy")
	_chill(18.0)

func unmask() -> void:
	for f in figures: if is_instance_valid(f): _mist(f.global_position, 1.0); G.foes.erase(f); f.queue_free()
	figures.clear(); hidden = false; rig.mi.material_override = rig.mat; rig.scale = Vector3.ONE * _size; rig.fade(0.0); var d := G.hero.global_position - global_position; _face(atan2(-d.x, -d.z))

# ------------------------------------------------------------------ what it takes
func _fall(sec: float) -> void:
	_later.clear(); gust.visible = false; _long = sec; rig.act = ""; rig.hit = -1.0; rig.position.y = 0.0; _go2(DOWN)
func ward(_h: Node3D, _how: String, _e: int) -> float: return 1.5 if phase == DOWN else 0.0 if phase in [LURE, COME] else 1.0
func take(d: float, _h: Node3D, how: String, _e: int) -> void:
	if phase in [FLEE, GONE, LURE, COME]: return
	hp -= d; _bar_t = 6.0; _mats("flash_col", Color(1, 1, 1, 0.6)); _fl = 0.6
	if flee_at > 0.0 and hp <= hp_max * flee_at: hp = hp_max * flee_at; gust.visible = false; _later.clear(); _snd("yelp", 2.0); rig.act = ""; _go2(FLEE); _done(); return
	if hp <= 0.0: _beaten(); return
	poise -= {"": 1.0, "push": 2.2, "up": 2.6, "down": 2.4, "stun": 2.0}.get(how, 1.0)
	if stage == 0 and hp < hp_max * 0.5 and phase in [PROWL, DOWN, SWIPE]: stage = 1; G.note.emit("boss_stage", 1); if Frost.on: Frost.on.weather(0.42)
	if poise <= 0.0 and phase in [PROWL, SWIPE, SPEARS, WAIL]: _fall(2.6); _snd("yelp"); Fx.ring(global_position, Color("ffe08a"), 2.6)
func burn(a: float, b: float, col: Color) -> void: super(a * 0.7, b, col)
func drag(_d: Vector3) -> void: pass
func _die() -> void: _beaten()                                            # a flame that burns on may finish it as well
func _done() -> void: if done.is_valid(): done.call()

func _beaten() -> void:
	if phase == GONE: return
	hp = 0.0; unmask(); gust.visible = false; _later.clear(); st.clear(); set_aura(-1, 0.0); rig.act = ""; rig.position.y = 0.0; _go2(GONE); collision_layer = 0; _snd("wail", 2.0, 1.15); G.main.slow(0.25, 1.1); G.main.reward(self); G.note.emit("kill", "jangsan"); if Frost.on: Frost.on.weather(-1.0)
	_done()

func remove() -> void:
	for f in figures: if is_instance_valid(f): G.foes.erase(f); f.queue_free()
	figures.clear(); super()
