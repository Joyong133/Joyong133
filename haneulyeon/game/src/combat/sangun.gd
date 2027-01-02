class_name Sangun extends Foe
## 산군, lord of the white mountain. When the wind was cut he drew the whole winter into his own body so that the village should live.
## First the ice that grew on him has to come off. Then he hunts out of the snowstorm, and a burning brazier in his way is what trips him.
## What is left at the end is not an enemy but a cold no one can carry alone.

enum {COME, PROWL, CLAWS, POUNCE, TAIL, ROAR, BREATH, WAVE, STALK, DOWN, RAGE, HEAVE, CALM}
const SC := 2.3
const ICY := Color("9fd8ff")
const PIECES := ["IceTop", "LeftIce", "RightIce", "IceA", "IceB", "IceC"]

class Surge:
	var n: MeshInstance3D
	var c := Vector3.ZERO
	var r := 2.0
	var end := 16.0
	var pw := 0.7
	var hit := false

var rig: TigerRig
var gust: Gust
var c := Vector3.ZERO                # middle of the court
var room := 19.0
var phase := COME
var clk := 0.0
var stage := 0
var n_atk := 0
var left := 0
var mail := 30.0                    # what the ice still bears
var regrow := -1.0
var hearths: Array[Hearth] = []
var waves: Array[Surge] = []
var goal := Vector3.ZERO
var start_ := Vector3.ZERO
var done := Callable()
var hold := false                    # listens, does not strike yet
var rest := false                    # the tale is over, he only lives here
var end_at := 0.15                   # at this share of his life the fight turns into something else
var cold := 1.0                      # what is still in him, 1 .. 0, once they share it
var path: Array = []                 # where he walks when he is calm
var speed_ := 2.2
var _did := 0
var _tick := 0.0
var _later: Array = []
var _falls: Array = []
var _last := -1
var _long := 7.0
var _sweep := 1.0
var _sweep0 := 0.0
var _eyes: Array[MeshInstance3D] = []
var _told := {}

func setup() -> void:
	boss = true; info = {ko = "산군", hp = 10400.0, atk = 162.0, spd = 6.5, r = 1.7, tall = 3.3, scale = SC, exp = 2200, coin = 1200, poise = 34.0}
	radius = info.r; tall = info.tall; _size = SC; hp_max = info.hp * (1.0 + 0.22 * (lvl - 1)); hp = hp_max; poise = info.poise; el = G.METAL; c = home
	collision_layer = 4; collision_mask = 1; floor_snap_length = 0.6; floor_max_angle = deg_to_rad(55); _q.collision_mask = 1; var cs := CollisionShape3D.new(); var sh := CapsuleShape3D.new(); sh.radius = 1.15; sh.height = 3.2; cs.shape = sh; cs.position.y = 1.6; add_child(cs)
	rig = TigerRig.new(); add_child(rig); rig.build(); beast = rig; rig.scale = Vector3.ONE * SC; rig.mi.lod_bias = 0.6; rig.mi.extra_cull_margin = 1.5; rig.anger = 1.0; gust = Gust.make(self, Color("5fb4ff"), Color("f2fbff")); _face(face); _go2(COME)
	for i in 2: var e := Fx.glow(1.5, Color("7fd4ff"), 1.5); e.visible = false; e.top_level = true; add_child(e); _eyes.append(e)

func alive() -> bool: return state != DEAD and phase not in [HEAVE, CALM]
func mid() -> Vector3: return global_position + Vector3(0, tall * 0.52, 0) + fwd() * 0.5
func power() -> float: return info.atk * (1.0 + 0.12 * (lvl - 1)) * (1.0 + 0.14 * stage)
func _go2(p: int) -> void: phase = p; t = 0.0; _did = 0; _tick = 0.0
func _after(s: float, f: Callable) -> void: _later.append([s, f])
func _snd(n: String, db := 0.0, k := 1.0, p := Vector3.INF) -> void: Sfx.play(n, mid() if p == Vector3.INF else p, db, k)
func _rest() -> void: rig.act = ""; rig.hit = -1.0; rig.wind = 0.0; rig.aside = 0.0; gust.visible = false; _go2(PROWL)
func armoured() -> bool: return mail > 0.0

# ------------------------------------------------------------------ the frame
func tick(dt: float) -> void:
	var h := G.hero; var d := h.global_position - global_position; _far = d.length()
	if phase == CALM: _peace(dt); return
	_effects(dt); t += dt; clk += dt; var slow := 0.6 if st.has("frost") or st.has("stone") or st.has("mire") else 1.0; t -= dt * (1.0 - slow)
	for i in range(_later.size() - 1, -1, -1):
		_later[i][0] -= dt
		if _later[i][0] <= 0.0: var f: Callable = _later[i][1]; _later.remove_at(i); if alive(): f.call()
	_fall(dt, h); _surges(dt, h); var flat := Vector3(d.x, 0, d.z); var L := flat.length(); var v := Vector3.ZERO
	rig.gaze = h.chest() if phase in [PROWL, CLAWS, COME, ROAR] else Vector3.INF; rig.limp = move_toward(rig.limp, 1.0 if phase == DOWN else 0.45 if phase == HEAVE else 0.0, dt * 3.0); rig.heat = 1.0 + 0.5 * stage + (0.6 if phase in [ROAR, BREATH, RAGE, HEAVE] else 0.0); rig.anger = move_toward(rig.anger, -0.3 if phase in [DOWN, HEAVE] else 1.0, dt * 2.0)
	if regrow > 0.0 and phase == PROWL:
		regrow -= dt; if regrow <= 0.0: _go2(RAGE); _did = 100
	match phase:
		COME:
			_turn(flat, 3.0, dt)
			if _did == 0 and t > 0.7: _did = 1; rig.act = "roar"; rig.wind = 1.0; rig.hit = 0.0; _roar(1.0)
			if _did == 1: rig.hit = t - 0.7
			if t > 2.6: _rest()
		PROWL: v = _prowl(h, flat, L, dt)
		CLAWS: v = _claws(h, flat, L, dt)
		POUNCE: v = _pounce(h, flat, dt)
		TAIL: _tail(h, flat, L, dt)
		ROAR: _pillars(h, flat, dt)
		BREATH: _breath(h, flat, L, dt)
		WAVE: _wave(h, flat, dt)
		STALK: v = _stalk(h, dt)
		DOWN: if t > _long: poise = info.poise; _snd("growl", 2.0, 0.7); _rest()
		RAGE: _rage(flat, dt)
		HEAVE: v = _heave(dt)
	var out_ := global_position - c; out_.y = 0
	if out_.length() > room and phase not in [COME, STALK]: v -= out_.normalized() * (out_.length() - room) * 2.0
	_move(v * slow, dt)

func _roar(k: float) -> void:
	_snd("tiger", 3.0, 0.85 if k > 0.5 else 1.0); Fx.ring(global_position, ICY, 9.0 + 5.0 * k, 0.9); G.rig.shake = 0.45 + 0.25 * k; G.rumble("both", 0.9, 0.4)

func _next(L: float, back: bool) -> void:
	n_atk += 1; var l: Array = [CLAWS, CLAWS, BREATH, ROAR] if L < 6.5 else [POUNCE, ROAR, BREATH, POUNCE] if L < 14.0 else [POUNCE, ROAR]
	if back and L < 7.5 and _last != TAIL: l = [TAIL]
	elif n_atk <= 4 and stage == 0: l = [[CLAWS if L < 6.5 else POUNCE, ROAR, BREATH, POUNCE][n_atk - 1]]
	elif stage > 0 and n_atk % 5 == 3: l = [STALK]
	elif stage > 0: l.append(WAVE); l.append(WAVE)
	var m := l.filter(func(x: int) -> bool: return x != _last); if m.size(): l = m
	_last = l.pick_random(); left = {CLAWS: 1 + stage, POUNCE: [0, 1][stage], WAVE: 2, STALK: 2}.get(_last, 0); _go2(_last)

func _prowl(_h: Hero, flat: Vector3, L: float, dt: float) -> Vector3:
	## round and round, never taking the eyes off
	var f := flat.normalized(); var side := Vector3(-f.z, 0, f.x) * _side; var ring := 8.2 + 1.2 * sin(clk * 0.5); var v := (side + f * clampf((L - ring) * 0.45, -0.8, 1.0)).normalized() * 3.0 if L < ring + 5.0 else f * 6.5
	if fmod(t, 2.3) < dt and randf() < 0.3: _side = -_side
	var back := fwd().dot(f) < -0.35; var close := L < 6.2
	if close: _turn(f, 3.4, dt); v = Vector3.ZERO                                    # whoever comes near is looked in the eye
	else: _turn(v, 4.0, dt)
	if t > [1.9, 1.15][stage] and not hold and G.hero.alive() and absf(G.hero.global_position.y - global_position.y) < 7.0: _next(L, back)
	elif close and t > ([0.95, 0.6][stage] if not back else 0.75) and not hold and G.hero.alive(): _next(L, back)
	return Vector3.ZERO if close else fwd() * v.length() * clampf(fwd().dot(v.normalized()) + 0.2, 0.2, 1.0)

# ------------------------------------------------------------------ blows
func _tell(sec: float, big := false) -> void:
	Fx.shape(3, "quad", Transform3D(Basis(), _head() + Vector3(0, 0.8, 0) + fwd() * 0.6), Color("ff6a4a") if big else Color("ffe08a"), sec, 0.5, 2.2, 1.5); _snd("glint", -2.0)
func _head() -> Vector3: return rig.sk.global_transform * rig.sk.get_bone_global_pose(rig.id.Head).origin
func _mouth() -> Vector3: return rig.sk.global_transform * rig.sk.get_bone_global_pose(rig.id.Head) * Vector3(0, -0.02, -0.46)
func _chill(x: float) -> void: if Frost.on: Frost.on.sap(x)

func _hurt(p: Vector3, r: float, pw: float, how := "heavy", high := 2.0) -> bool:
	var h := G.hero; var q := h.global_position - p
	if Vector2(q.x, q.z).length() > r or absf(q.y) > high: return false
	h.damage(power() * pw, self, how); return true

func _claws(h: Hero, flat: Vector3, L: float, dt: float) -> Vector3:
	## left, right, and then both with the whole weight
	var last := left <= 0; var T := 0.62 if _did < 100 else 0.42; if last: T += 0.16
	rig.act = "stomp" if last else ("swipeL" if left % 2 == 1 else "swipeR")
	if t < T:
		rig.hit = -1.0; rig.wind = t / T; _turn(flat, 6.0, dt)
		if _did % 100 == 0 and t > 0.08:
			_did += 1; _tell(T, last)
			if last: goal = global_position + fwd() * 3.9; goal.y = Props.top(goal.x, goal.z, global_position.y + 3.0); Fx.warn(goal, 4.4, T - 0.08)
		return fwd() * (5.5 if L > 4.6 and not last else 0.0)
	rig.hit = t - T; var f := fwd()
	if _did % 100 == 1:
		_did += 1
		if last:
			Fx.blast(goal, ICY, 4.4); Fx.dust(goal, 3.0); _snd("slam", 3.0); _snd("quake", -3.0); G.rig.shake = 0.6; G.rumble("both", 1.0, 0.25); _hurt(goal, 4.4, 1.05); Breakable.sweep(goal, 4.0, el)
			if stage > 0: _ring(goal, 15.0, 0.7)
		else:
			var s := 1.0 if rig.act == "swipeR" else -1.0; _snd("claw", 2.0); _snd("swing_big", 0.0, 0.8); Fx.claw(global_position + f * 3.6 + Vector3(0, 1.5, 0), 2.6, ICY)
			Fx.shape(0, "arc", Transform3D(Basis.looking_at(f, Vector3.UP) * Basis(Vector3.BACK, -0.3 * s) * Basis.from_scale(Vector3(-s, 1, 1) * 4.3), global_position + Vector3(0, 1.4, 0)), ICY, 0.34, 1.0, 1.0, 1.4)
			if L < 6.0 and absf(h.global_position.y - global_position.y) < 2.6 and (L < 1.6 or f.dot(flat / L) > 0.25): h.damage(power() * 0.78, self, "heavy")
	if left > 0 and t > T + 0.36: left -= 1; _go2(CLAWS); _did = 100
	elif t > T + 1.15: _rest()
	return f * 7.0 if t < T + 0.14 and L > 3.0 and not last else Vector3.ZERO

func _pounce(h: Hero, flat: Vector3, dt: float) -> Vector3:
	var T := 0.85 if _did < 100 else 0.5; const A := 0.62; rig.act = "pounce"; rig.air = A
	if t < T:
		rig.hit = -1.0; rig.wind = t / T; _turn(flat, 7.0, dt)
		if _did % 100 == 0 and t > 0.15: _did += 1; goal = _inside(h.global_position + h.velocity * 0.25); Fx.warn(goal, 4.2, T - 0.15 + A); _tell(T, true); _snd("growl", 3.0, 0.75)
		return Vector3.ZERO
	var k := clampf((t - T) / A, 0.0, 1.0); rig.hit = t - T
	if _did % 100 == 1: _did += 1; start_ = global_position; _snd("whoosh", 4.0, 0.6); Fx.dust(global_position, 2.4)
	if _did % 100 == 2:
		rig.position.y = 3.6 * sin(k * PI); var q := goal - start_; q.y = 0; _turn(q, 12.0, dt)
		if k < 1.0: return (q / A).limit_length(38.0)
		_did += 1; rig.position.y = 0.0; Fx.blast(global_position, ICY, 4.2); Fx.dust(global_position, 3.4); _snd("slam", 4.0, 0.85); _snd("quake", -2.0); G.rig.shake = 0.7; G.rumble("both", 1.0, 0.3); Breakable.sweep(global_position, 4.0, el); _hurt(goal, 4.2, 1.1); _ring(goal, 11.0 + 5.0 * stage, 0.6)
	if left > 0 and t > T + A + 0.35: left -= 1; _go2(POUNCE); _did = 100
	elif t > T + A + 1.3: _rest()
	return Vector3.ZERO

func _tail(h: Hero, flat: Vector3, L: float, dt: float) -> void:
	## who stands behind him meets the tail
	const T := 0.5; rig.act = "tail"
	if t < T:
		rig.hit = -1.0; rig.wind = t / T
		if _did == 0: _did = 1; var r := Vector3(-fwd().z, 0, fwd().x); _sweep = 1.0 if r.dot(flat) > 0.0 else -1.0; var p := global_position - fwd() * 3.4; Fx.warn(p, 4.4, T); _tell(T)
		rig.aside = -_sweep * t / T; return
	rig.hit = t - T; var k := clampf((t - T) / 0.34, 0.0, 1.0); rig.aside = _sweep * lerpf(-1.0, 1.0, k); _face(face + _sweep * -2.6 * dt if k < 1.0 else face)
	if _did == 1:
		_did = 2; _snd("swing_big", 3.0, 0.65); Fx.shape(0, "arc", Transform3D(Basis.looking_at(-fwd(), Vector3.UP) * Basis.from_scale(Vector3(_sweep, 1, 1) * 5.0), global_position + Vector3(0, 0.9, 0)), ICY, 0.36, 1.0, 1.0, 1.2)
		if L < 7.0 and fwd().dot(flat / maxf(L, 0.1)) < 0.1 and absf(h.global_position.y - global_position.y) < 1.6: h.damage(power() * 0.75, self, "heavy")
	if t > T + 0.8: _rest()

func _pillars(h: Hero, flat: Vector3, dt: float) -> void:
	## he roars, and the roof of the sky comes down in spears
	const T := 1.0; rig.act = "roar"; var n := 9 + 4 * stage
	if t < T:
		rig.hit = -1.0; rig.wind = t / T; _turn(flat, 4.0, dt)
		if _did == 0 and t > 0.1: _did = 1; _tell(T, true); _snd("inhale", 3.0, 0.7)
		return
	rig.hit = t - T
	if _did == 1: _did = 2; _roar(0.6); left = n; var d := h.global_position - global_position; d.y = 0; if d.length() < 9.0: h.velocity += d.normalized() * 9.0
	_tick -= dt
	if _tick <= 0.0 and left > 0:
		_tick = 2.3 / n; left -= 1; var a := randf() * TAU; var r := 0.0 if left % 3 == 0 else randf_range(2.0, 7.0); spear(_inside(h.global_position + h.velocity * 0.4 + Vector3(cos(a), 0, sin(a)) * r), 0.95)
	if left <= 0 and t > T + 1.5: _rest()

func spear(p: Vector3, sec: float) -> void:
	p.y = Props.top(p.x, p.z, c.y + 5.0); Fx.warn(p, 1.9, sec); _falls.append([p, sec, null, 0.0])

func _fall(dt: float, h: Hero) -> void:
	for q: Array in _falls.duplicate():
		q[1] -= dt; var p: Vector3 = q[0]; var s: float = q[1]
		if s > 0.30: continue
		if q[2] == null:
			var n := MeshInstance3D.new(); n.mesh = Shot.icicle(); n.material_override = Shot.ice_mat(); n.top_level = true; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n); n.scale = Vector3(7.0, -5.2, 7.0); n.extra_cull_margin = 6.0; q[2] = n
		var m: MeshInstance3D = q[2]; m.global_position = p + Vector3(0, 1.75 + 15.0 * maxf(s, 0.0) / 0.30, 0)
		if s <= 0.0 and q[3] == 0.0:
			q[3] = 1.0; Fx.blast(p, ICY, 2.1); _snd("ice_hit", 0.0, randf_range(0.85, 1.1), p); G.rig.shake = maxf(G.rig.shake, 0.25); var d := h.global_position - p
			if Vector2(d.x, d.z).length() < 1.9 and absf(d.y) < 2.5 and alive(): h.damage(power() * 0.62, self, "heavy"); _chill(10.0)
		if s < -0.9 or not alive(): _shards(p + Vector3(0, 1.2, 0), 1.0); m.queue_free(); _falls.erase(q)

func _shards(p: Vector3, k: float) -> void:
	Fx.motes(p, Color(0.80, 0.93, 1.0), 1, 0.8, 0.16 * k, 2.6 * k, 1.6); Fx.motes(p, Color(0.90, 0.97, 1.0, 0.8), 3, 0.7, 0.34 * k, 1.5 * k, 0.1, "motes", false)

func _breath(h: Hero, flat: Vector3, L: float, dt: float) -> void:
	## the winter that is in him
	const T := 1.15; const D := 2.0; const R := 15.0; rig.act = "breath"
	if t < T:
		rig.hit = -1.0; rig.wind = t / T; _turn(flat, 5.0, dt)
		if _did == 0 and t > 0.1:
			_did = 1; _tell(T, true); _snd("inhale", 4.0, 0.6); _sweep = 1.0 if randf() < 0.5 else -1.0; _sweep0 = atan2(-flat.x, -flat.z)
		if fmod(t, 0.09) < dt: Fx.motes(_mouth() + fwd() * 1.2, ICY, 0, 0.4, 0.10, 2.4, 0.0)
		rig.aside = -_sweep * smoothstep(0.3, 1.0, t / T); return
	rig.hit = t - T; var k := clampf((t - T) / D, 0.0, 1.0); rig.aside = _sweep * lerpf(-1.0, 1.0, k); _sweep0 = lerp_angle(_sweep0, atan2(-flat.x, -flat.z), 1.0 - exp(-0.7 * dt)); var a := _sweep0 + _sweep * lerpf(0.72, -0.72, k); _face(lerp_angle(face, _sweep0 + _sweep * lerpf(0.40, -0.40, k), 1.0 - exp(-9.0 * dt)))
	var d := Vector3(-sin(a), 0, -cos(a)); var m := _mouth(); var w := minf(k * 9.0, 1.0) * minf((1.0 - k) * 7.0, 1.0); gust.blow(m, global_position + d * R + Vector3(0, 1.3, 0), 8.5, w)
	if _did == 1: _did = 2; _snd("blizz", 4.0, 0.9); G.rig.shake = 0.3; G.rumble("both", 0.6, 0.6)
	_tick -= dt
	if _tick <= 0.0 and k < 1.0:
		_tick = 0.10
		for j in 2: var q := global_position + d * R * (0.35 + 0.45 * j + randf_range(0.0, 0.2)); q.y = Props.top(q.x, q.z, global_position.y + 3.0) + 0.5; Fx.motes(q, Color(0.90, 0.96, 1.0, 0.62), 3, 0.9, 0.55 + 0.3 * j, 1.4 + 0.8 * j, -0.15, "motes", false)
		if L < R and flat.normalized().dot(d) > cos(0.26 + 0.35 / maxf(L, 1.0)) and absf(h.global_position.y - global_position.y) < 2.6: h.damage(power() * 0.24, self, ""); _chill(6.0)
	if t > T + D + 0.9: _rest()

func _ring(p: Vector3, end: float, pw: float) -> void:
	## frost that runs outward over the stones: jump
	var s := Surge.new(); s.c = Vector3(p.x, c.y, p.z); s.end = end; s.pw = pw; s.n = MeshInstance3D.new(); s.n.mesh = Fx._mesh.cup; s.n.material_override = Fx.mat(2, ICY, 0.42, 1.25, 4, {tile = 26.0, hug = 0.0}); s.n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.n.extra_cull_margin = 2.0; G.main.add_child(s.n); s.n.global_position = s.c - Vector3(0, 0.05, 0); waves.append(s); _snd("ice_hit", 0.0, 0.7, p)

func _surges(dt: float, h: Hero) -> void:
	for s in waves.duplicate():
		s.r += 9.0 * dt; var high := 1.0 * clampf((s.end - s.r) / 4.0, 0.0, 1.0); s.n.scale = Vector3(s.r, maxf(high, 0.01), s.r); s.n.rotate_y(0.2 * dt); var L := Vector2(h.global_position.x - s.c.x, h.global_position.z - s.c.z).length()
		if not s.hit and absf(L - s.r) < 0.7 and h.global_position.y - s.c.y < 0.8 and alive(): s.hit = true; h.damage(power() * s.pw, self, "heavy"); _chill(10.0)
		if s.r > s.end: s.n.queue_free(); waves.erase(s)

func _wave(_h: Hero, flat: Vector3, dt: float) -> void:
	## three times with both paws: three rings to jump
	var T := 0.85 if _did < 100 else 0.55; rig.act = "stomp"
	if t < T:
		rig.hit = -1.0; rig.wind = smoothstep(0.0, 0.8, t / T); _turn(flat, 3.0, dt); if _did == 0: _did = 1; _tell(T, true); if not _told.has("wave"): _told.wave = true; G.hud.hint([["jump", "얼음 물결은 뛰어넘는다"]], "", 6.0)
		return
	rig.hit = t - T
	if _did in [1, 100]: _did = 2; var p := global_position + fwd() * 2.4; Fx.dust(p, 2.6); _snd("slam", 3.0); G.rig.shake = 0.5; G.rumble("both", 0.9, 0.2); _ring(p, 24.0, 0.7); _hurt(p, 3.2, 0.8)
	if left > 0 and t > T + 0.42: left -= 1; _go2(WAVE); _did = 100
	elif t > T + 1.6: _rest()

# ------------------------------------------------------------------ out of the storm
func _stalk(h: Hero, dt: float) -> Vector3:
	## he is gone; two eyes light up in the white, and where they look he comes
	const GO := 1.25; rig.act = ""
	if _did == 0:
		_did = 1; _snd("vanish", 3.0, 0.7); if Frost.on: Frost.on.weather(1.0)
		for i in 4: Fx.motes(mid() + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2)), Color(0.93, 0.96, 1.0, 0.85), 3, 1.5, 1.4, 2.6, -0.06, "motes", false)
		if not _told.has("stalk"): _told.stalk = true; G.hud.hint([["fire", "눈보라 속에서 두 눈이 빛난다. 불붙은 화로를 사이에 두고 서면 산군이 불에 걸린다"]], "", 9.0)
	if _did == 1:
		rig.fade(clampf(t / 0.5, 0.0, 1.0)); if t < 1.1: return Vector3.ZERO
		hidden = true; _did = 2; t = 0.0
	if _did == 2:                                                            # he has chosen his place
		var a := randf() * TAU; if left == 0 and hearths.any(func(q: Hearth) -> bool: return q.lit): a = _behind(h)
		start_ = c + Vector3(cos(a), 0, sin(a)) * (room - 1.0); start_.y = Props.top(start_.x, start_.z, c.y + 5.0); global_position = start_; velocity = Vector3.ZERO; _did = 3; t = 0.0; _snd("growl", 3.0, 0.7); return Vector3.ZERO
	if _did == 3:
		var to_ := h.global_position - start_; to_.y = 0; if t < GO - 0.45: goal = _edge(start_, to_.normalized())
		_face(atan2(-to_.x, -to_.z)); rig.tick(0.0, 0.0); var k := smoothstep(0.0, 0.35, t); var right := Vector3(-fwd().z, 0, fwd().x)
		for i in 2: var e := _eyes[i]; e.visible = true; e.global_position = start_ + Vector3(0, 2.9, 0) + fwd() * 1.2 + right * (0.42 * (i * 2 - 1)); e.scale = Vector3.ONE * (0.55 + 0.9 * k) * (1.0 + 0.10 * sin(t * 20.0))
		if fmod(t, 0.12) < dt: Fx.motes(start_ + Vector3(0, 1.4, 0), Color(0.93, 0.96, 1.0, 0.7), 3, 1.2, 1.1, 2.0, -0.05, "motes", false)
		if _tick == 0.0 and t > GO - 0.45: _tick = 1.0; var d := goal - start_; for i in 8: var p := start_ + d * (i + 0.5) / 8.0; p.y = Props.top(p.x, p.z, c.y + 4.0); Fx.warn(p, 1.9, 0.45 + 0.07 * i)
		if t > GO: _did = 4; t = 0.0; rig.fade(0.0); hidden = false; for e in _eyes: e.visible = false
		else: return Vector3.ZERO
		_snd("tiger", 2.0, 1.15); set_meta("struck", false); for i in 2: Fx.motes(start_ + Vector3(0, 1.5, 0), Color(0.95, 0.98, 1.0, 0.9), 3, 0.9, 1.2, 3.2, 0.0, "motes", false)
	if _did == 4:                                                            # one long leap through the court
		var d := goal - start_; d.y = 0; var D := d.length() / 27.0; rig.act = "pounce"; rig.air = D; rig.hit = t; rig.position.y = 1.3 * sin(clampf(t / D, 0.0, 1.0) * PI); _turn(d, 20.0, dt); rig.fade(smoothstep(D * 0.85, D, t)); var q := h.global_position - global_position; q.y = 0
		if not get_meta("struck") and q.length() < 2.5 and absf(h.global_position.y - global_position.y) < 2.6: set_meta("struck", true); h.damage(power() * 1.0, self, "heavy"); _chill(12.0)
		for b in hearths:
			if b.lit and Vector2(b.global_position.x - global_position.x, b.global_position.z - global_position.z).length() < 2.5: _burnt(b); return Vector3.ZERO
		if t < D: return d.normalized() * 27.0
		hidden = true; rig.position.y = 0.0; rig.act = ""; rig.hit = -1.0; Fx.dust(global_position, 2.4)
		if left > 0: left -= 1; _did = 2; t = 0.0
		else: _did = 5; t = 0.0
	if _did == 5: rig.fade(1.0 - clampf(t / 0.5, 0.0, 1.0)); hidden = false; if Frost.on and t > 0.4: Frost.on.weather(0.62); _rest()
	return Vector3.ZERO

func _edge(p: Vector3, f: Vector3) -> Vector3:
	## where a line from p leaves the court
	var q := p - c; q.y = 0; var b := q.dot(f); var k := -b + sqrt(maxf(b * b - q.length_squared() + pow(room - 1.0, 2.0), 1.0)); return p + f * maxf(k, 10.0)

func _behind(h: Hero) -> float:
	## the last leap comes through a fire, if the hero stands well for it
	var best := randf() * TAU; var q := h.global_position - c
	for b in hearths:
		if not b.lit: continue
		var d := b.global_position - h.global_position; d.y = 0
		if d.length() < 9.0: var f := d.normalized(); var e := _edge(h.global_position, f) - c; best = atan2(e.z, e.x)
	if q.length() > room: return best
	return best

func _burnt(b: Hearth) -> void:
	b.out(9.0); rig.position.y = 0.0; rig.fade(0.0); hidden = false; for e in _eyes: e.visible = false
	var p := b.global_position; Fx.blast(p, G.ELEM[1].col, 4.0); Fx.light(p + Vector3(0, 2, 0), Color("ff9a3c"), 14.0, 0.8); _snd("steam", 3.0); Fx.motes(p + Vector3(0, 2, 0), Color(0.95, 0.96, 1.0, 0.85), 3, 1.8, 1.2, 3.0, -0.5, "up", false)
	Fx.number(mid() + Vector3(0, 2.2, 0), 0, Color("ffb45a"), 1.5, "불에 걸렸다!"); for n: String in PIECES: if rig.ice[n] > 0.0: _break(n)
	mail = 0.0; regrow = 26.0; if Frost.on: Frost.on.weather(0.62)
	_down(8.5)

# ------------------------------------------------------------------ what he takes
func _break(n: String) -> void:
	rig.ice[n] = 0.0; var p := rig.sk.global_transform * rig.sk.get_bone_global_pose(rig.id[n]).origin; _shards(p, 1.6); _snd("ice_break", 2.0, randf_range(0.85, 1.05), p); Fx.blast(Vector3(p.x, global_position.y, p.z), ICY, 2.0); G.rumble("both", 0.6, 0.15)

func _down(sec: float) -> void:
	_later.clear(); _long = sec; rig.act = ""; rig.hit = -1.0; rig.position.y = 0.0; rig.aside = 0.0; gust.visible = false; _go2(DOWN)

func ward(_h: Node3D, _how: String, _e: int) -> float:
	if phase in [COME, RAGE, HEAVE, CALM] or hidden: return 0.0
	return 1.5 if phase == DOWN else 0.35 if armoured() else 1.0

func take(d: float, _h: Node3D, how: String, e: int) -> void:
	if phase in [COME, RAGE, HEAVE, CALM]: return
	hp -= d; _mats("flash_col", Color(1, 1, 1, 0.4)); _fl = 0.4; var k: float = (1.0 if how == "" else 2.4) * (2.2 if e == G.FIRE else 1.0)
	if hp <= hp_max * end_at: hp = maxf(hp_max * end_at, 1.0); _heavy(); return
	if armoured():
		mail -= k; var n := PIECES.filter(func(x: String) -> bool: return rig.ice[x] > 0.0); var keep := ceili(maxf(mail, 0.0) / 5.0)
		while n.size() > keep: var x: String = n.pop_at(randi() % n.size()); _break(x)
		if mail <= 0.0: mail = 0.0; regrow = 30.0 - 6.0 * stage; Fx.number(mid() + Vector3(0, 2.2, 0), 0, Color("bfe9ff"), 1.4, "얼음 깨짐!"); _snd("tiger", 0.0, 1.25); if phase != STALK or _did < 2: _down(8.0)
	elif phase != DOWN:
		poise -= k; if poise <= 0.0 and phase not in [STALK, POUNCE]: _down(4.2); _snd("growl", 2.0, 1.2)
	if stage == 0 and hp < hp_max * 0.58 and phase in [PROWL, DOWN, CLAWS]: stage = 1; G.note.emit("boss_stage", 1); _later.clear(); gust.visible = false; rig.position.y = 0.0; _go2(RAGE)

func burn(a: float, b: float, col: Color) -> void: super(a * 0.6, b, col)
func drag(_d: Vector3) -> void: pass
func crack(k: float) -> void: if armoured(): take(0.0, null, "heavy" if k > 1.0 else "", -1)
func _die() -> void: hp = maxf(hp_max * end_at, 1.0); _heavy()

func _rage(flat: Vector3, dt: float) -> void:
	## the winter comes back to him
	var grow := _did >= 100; rig.act = "roar"; _turn(flat, 2.0, dt)
	if t < 0.7: rig.hit = -1.0; rig.wind = t / 0.7; if t < dt * 1.5: _snd("inhale", 3.0, 0.6)
	else:
		rig.hit = minf(t - 0.7, 0.8 if t < 2.0 else 9.0)
		if _did % 100 == 0:
			_did += 1; _roar(1.0); mail = 30.0; regrow = -1.0; poise = info.poise; for n: String in PIECES: rig.ice[n] = 1.0
			for i in 8: var a := i * TAU / 8.0; Fx.crown(global_position + Vector3(cos(a), 0.0, sin(a)) * 4.6, ICY, 1.4, 2.6, 1.1)
			if Frost.on and not grow: Frost.on.weather(0.62)
			if not grow: for i in 8: var a := i * TAU / 8.0 + 0.3; _after(0.35 + 0.05 * i, func(): spear(_inside(c + Vector3(cos(a), 0, sin(a)) * 11.0), 0.9))
			var d := G.hero.global_position - global_position; d.y = 0; if d.length() < 9.0: G.hero.velocity = d.normalized() * 12.0 + Vector3(0, 4.0, 0)
	if t > 2.6: _rest()

func _inside(p: Vector3) -> Vector3:
	var d := p - c; d.y = 0; d = d.limit_length(room - 0.5); var q := c + d; q.y = Props.top(q.x, q.z, c.y + 5.0); return q

# ------------------------------------------------------------------ the end that is none
func _heavy() -> void:
	## the strength goes out of him, the cold does not
	_later.clear(); st.clear(); set_aura(-1, 0.0); gust.visible = false; rig.position.y = 0.0; rig.act = ""; rig.hit = -1.0; rig.fade(0.0); hidden = false; for e in _eyes: e.visible = false
	for s in waves: s.n.queue_free()
	waves.clear(); _go2(HEAVE); collision_layer = 0; G.main.slow(0.25, 1.2); _snd("tiger", 3.0, 0.75); if Frost.on: Frost.on.weather(1.0)
	G.main.reward(self); G.note.emit("kill", "sangun"); if done.is_valid(): done.call()

func _heave(dt: float) -> Vector3:
	## he drags himself to the middle of his court; with every breath winter breaks out of him
	var d := c - global_position; d.y = 0; _tick -= dt; rig.shut = 0.25
	if _tick <= 0.0: _tick = 1.7; pulse(0.6 * cold)
	if d.length() > 0.6: _turn(d, 2.0, dt); return fwd() * 1.7 * clampf(fwd().dot(d.normalized()), 0.0, 1.0)
	return Vector3.ZERO

func pulse(k: float) -> void:
	var p := global_position; Fx.ring(p, ICY, 5.0 + 9.0 * k, 0.9); Fx.crown(p, ICY, 1.6 + 1.2 * k, 1.4 + 2.2 * k, 0.9); Fx.motes(mid(), Color(0.90, 0.96, 1.0, 0.7), 3, 1.4, 0.8, 3.0 * k + 1.0, 0.0, "motes", false); _snd("blizz", -6.0 + 8.0 * k, 1.1); G.rig.shake = maxf(G.rig.shake, 0.25 * k)

func share() -> void:
	## somebody has taken a part of it
	cold = maxf(cold - 0.2, 0.0); pulse(0.5); for n: String in PIECES: if rig.ice[n] > 0.0: _break(n); break
	if Frost.on: Frost.on.weather(cold * 0.8)
	if cold < 0.1: soothe()

func soothe() -> void:
	## himself again
	cold = 0.0; for n: String in PIECES: if rig.ice[n] > 0.0: _break(n)
	mail = 0.0; rig.limp = 0.0; _go2(CALM); if Frost.on: Frost.on.weather(0.0)

func still(pose := "lie") -> void:
	## for scenes: gentle from the first picture on
	collision_layer = 0; cold = 0.0; mail = 0.0; for n: String in PIECES: rig.ice[n] = 0.0; rig._ice[n] = 0.0; rig.size(n, Vector3.ONE * 0.001)
	_go2(CALM); t = 9.0; rig.pose = pose; rig.anger = -1.0; rig.heat = 0.72; rig._heat = 0.72; rig.limp = 0.0; gust.visible = false
	for i in 50: rig.tick(0.0, 0.05)

func _peace(dt: float) -> void:
	t += dt; clk += dt; rig.act = ""; rig.hit = -1.0; rig.heat = 0.72; rig.anger = move_toward(rig.anger, -1.0, dt); rig.limp = move_toward(rig.limp, 0.0, dt); rig.shut = move_toward(rig.shut, 0.0, dt); var v := Vector3.ZERO
	visible = _far < 190.0; if not visible: return
	if path.size():
		var d: Vector3 = path[0] - global_position; d.y = 0; rig.pose = ""
		if d.length() < 0.5: path.pop_front()
		else: _turn(d, 2.5, dt); v = fwd() * speed_ * clampf(fwd().dot(d.normalized()), 0.1, 1.0)
	if path.size() or not rest: _move(v, dt)            # at rest nothing may push him off his place

func remove() -> void:
	for s in waves: s.n.queue_free()
	waves.clear(); for q: Array in _falls: if q[2]: (q[2] as Node).queue_free()
	_falls.clear(); super()
