class_name Winter extends Foe
## The beasts of the snow: frost wolves that hunt in a pack, guardian posts held together by ice, lumps of snow in a bad mood.

const ICE := Color("9fdcff")
var ice := 0.0                   # what the shell of a post still holds off
var small := false
var _ice_t := 0.0
var _howl := 3.0
var _grow := 0.0
var _rush := 0.0                 # heart of the pack after a howl
var _nap := 0.0
var _track := 0.0

func setup() -> void:
	super(); shell = 0.0
	match kind:
		"wolf", "alpha":
			beast.param("glow_col", ICE if el == G.WATER else ICE.lerp(G.ELEM[el].col, 0.7)); beast.pose = ["", "", "sit", "lie", "sleep"].pick_random() if kind == "wolf" else ["sit", "lie"].pick_random(); beast.air = 0.42; _nap = randf_range(6.0, 20.0)
		"jangseung": ice = info.shell; beast.param("glow_col", ICE if el == G.WATER else ICE.lerp(G.ELEM[el].col, 0.6))

func shrink() -> void:
	## half of one that has been broken
	small = true; _size = 0.52; radius = 0.30; tall = 0.60; hp_max *= 0.34; hp = hp_max; info = info.duplicate(); info.merge({exp = 4, coin = 2, poise = 0.5, atk = info.atk * 0.55, spd = 4.2, near = 4.0}, true); beast.scale = Vector3.ONE * _size; poise = 0.5; state = AIR; velocity.y = 4.5; wait = randf_range(0.6, 1.6)

func wolf() -> bool: return beast is WolfRig
func power() -> float: return super() * (1.0 + _grow) * (1.25 if _rush > 0.0 else 1.0)
func lying() -> bool: return state == BLOW and mv.get("a", "") == "fall" and t > 0.24 and t < 1.6
func mid() -> Vector3: return global_position + fwd() * 1.2 + Vector3(0, 0.45, 0) if lying() else super()

func tick(dt: float) -> void:
	_rush = maxf(_rush - dt, 0.0); _howl -= dt
	if state != CHARGE and _grow > 0.0 and state != DEAD: _grow = maxf(_grow - dt * 0.7, 0.0); beast.scale = Vector3.ONE * _size * (1.0 + _grow)
	if wolf(): beast.anger = move_toward(beast.anger, 1.0 if state in [NOTICE, CHASE, WIND, BLOW, REST] else 0.0, dt * 4.0); beast.gaze = G.hero.chest() if state in [NOTICE, CHASE, WIND, REST] and _far < 30.0 else Vector3.INF
	if wolf() and state != IDLE: beast.pose = ""
	if kind == "snowball": beast.mood = 0.0 if state in [IDLE, HOME] else 1.0
	if kind == "jangseung" and state != DEAD:
		beast.ice = ice / info.shell if ice > 0.0 else 0.0
		if ice <= 0.0: _ice_t -= dt; if _ice_t <= 0.0 and not st.has("stun"): ice = info.shell; Fx.ring(global_position, ICE, 1.6); Fx.motes(mid(), ICE, 1, 0.7, 0.07, 1.4, 0.3); Sfx.play("freeze", global_position, -3.0)
	if _rush > 0.0 and fmod(_rush, 0.35) < dt and _far < 25.0: Fx.motes(global_position + Vector3(0, tall * 0.7, 0), ICE, 0, 0.6, 0.05, 0.7, -0.5)
	super(dt)

# ------------------------------------------------------------------ how they move
func _wander(dt: float) -> Vector3:
	if kind == "jangseung": return Vector3.ZERO                       # one takes it for a post by the road
	if wolf():
		_nap -= dt
		if _nap <= 0.0: _nap = randf_range(7.0, 18.0); beast.pose = ["", "", "sit", "lie"].pick_random()
		if beast.pose != "": return Vector3.ZERO
	return super(dt)

func _pick(L: float) -> Dictionary:
	if kind == "alpha" and _howl <= 0.0 and L < 16.0 and brood.any(func(f: Variant) -> bool: return is_instance_valid(f) and f != self and f.alive()): _howl = 17.0; return info.moves[3]
	var l: Array = info.moves.filter(func(m: Dictionary) -> bool: return L < m.reach and L > m.get("min", 0.0) and m.kind != "howl")
	return l.pick_random() if l.size() else {}

func _chase(h: Hero, flat: Vector3, L: float, dt: float) -> Vector3:
	if not wolf():
		var w := super(h, flat, L, dt)
		if kind == "jangseung": w *= 1.9 if beast.hop > 0.04 else 0.12        # it only gets on while it is in the air
		return w
	if wait <= 0.0 and busy <= 0.0 and absf(h.global_position.y - global_position.y) < 2.6:
		var m := _pick(L)
		if m.size(): _start(m); return Vector3.ZERO
	if st.has("root"): _turn(flat, 7.0, dt); return Vector3.ZERO
	# they run round the prey and never show it a broad side for long
	var f := flat.normalized(); var side := Vector3(-f.z, 0, f.x) * _side; var ring: float = info.near + 0.9 * sin(t * 0.9 + home.z); var v := f * float(info.spd)
	if fmod(t, 2.3) < dt and randf() < 0.3: _side = -_side
	if L < ring + 3.5: v = (side + f * clampf((L - ring) * 0.7, -1.1, 1.1)).normalized() * float(info.prowl) * (1.3 if _rush > 0.0 else 1.0)
	for e: Foe in G.foes:
		if e == self or not e.alive(): continue
		var q := global_position - e.global_position; q.y = 0; var w := radius + e.radius + 0.8
		if q.length() < w and q.length() > 0.01: v += q.normalized() * (w - q.length()) * 4.0
	v = v.limit_length(info.spd); _turn(v if v.length() > 0.5 else flat, 7.0, dt); return fwd() * v.length() * clampf(fwd().dot(v.normalized()) + 0.2, 0.15, 1.0)

func _march(dt: float) -> Vector3:
	var v := super(dt); return v * (1.9 if beast.hop > 0.04 else 0.12) if kind == "jangseung" else v

func _charge(h: Hero, flat: Vector3, dt: float) -> Vector3:
	## a lump of snow that rolls picks up more snow
	_grow = minf(_grow + dt * 0.42, 0.55); beast.scale = Vector3.ONE * _size * (1.0 + _grow); _track -= dt
	if _track <= 0.0 and Frost.on: _track = 0.07; Frost.on.mark(global_position, face, 2, 0.0, Vector2(0.55, 0.8) * _size * (1.0 + _grow), 0.8)
	var was := dealt; var v := super(h, flat, dt)
	if dealt != was and dealt == -2 and Frost.on: Frost.on.sap(6.0)
	return v * (1.0 + 0.25 * _grow)

# ------------------------------------------------------------------ what they do
func _wind(h: Hero, flat: Vector3, dt: float) -> void:
	var fresh := dealt == 0; super(h, flat, dt)
	if fresh and dealt == -1 and mv.kind == "fall":
		for i in 4: Fx.warn(global_position + fwd() * (0.55 + 0.95 * i), 0.78, float(mv.tele) + float(mv.hit) + 0.02)
	if state == WIND and mv.kind == "breath" and fmod(t, 0.09) < dt: Fx.motes(_mouth(), ICE, 0, 0.35, 0.07, 1.1, 0.0)

func _mouth() -> Vector3:
	var i: int = beast.id.get("Head", -1); return beast.sk.global_transform * beast.sk.get_bone_global_pose(i) * Vector3(0, -0.02, -0.26) if i >= 0 else mid()

func _own(h: Hero, f: Vector3, o: Vector3, p: float, L: float, dy: float) -> bool:
	match String(mv.kind):
		"bite":
			var q := o + f * 1.0 * _size + Vector3(0, tall * 0.62, 0); Fx.shape(0, "arc", Transform3D(Basis.looking_at(f, Vector3.UP) * Basis(Vector3.BACK, PI * 0.5 + randf_range(-0.3, 0.3)) * Basis.from_scale(Vector3.ONE * 0.75 * _size), q - f * 0.6), ICE, 0.22); Sfx.play("bite", o)
			var d := h.global_position - o; d.y = 0
			if L < mv.size + 0.3 and dy < 1.7 and (L < 0.9 or f.dot(d / L) > cos(deg_to_rad(mv.deg))): h.damage(p, self, ""); _chill(5.0)
			return true
		"howl":
			Sfx.play("howl_big", o, 2.0); Fx.ring(o, ICE, 6.0, 0.9); Fx.ring(o, ICE, 3.0, 0.7); Fx.light(o + Vector3(0, 2, 0), ICE, 12.0, 1.2)
			for e: Foe in G.foes:
				if e is Winter and e.wolf() and e.alive() and e.global_position.distance_to(o) < 22.0: e._rush = 8.0; e.wait = minf(e.wait, 0.5); if e.state == IDLE: e.alarm()
			return true
		"fall":
			for i in 3: Fx.dust(o + f * (0.9 + 1.1 * i), 1.5)
			var e := o + f * 2.4; Fx.ring(e, ICE, 2.0); Fx.motes(e + Vector3(0, 0.3, 0), ICE, 1, 0.7, 0.10, 1.9, 1.6, "up", false); Sfx.play("slam", e); G.rig.shake = maxf(G.rig.shake, 0.35); G.rumble("both", 0.6, 0.15); Breakable.sweep(e, 1.4, el)
			var d := h.global_position - o; var a := d.dot(f); var s := absf(d.dot(Vector3(-f.z, 0, f.x)))
			if a > -0.3 and a < mv.size + 0.3 and s < 1.05 and dy < 1.3: h.damage(p, self, "heavy"); _chill(8.0)
			return true
		"shards":
			for i in 5: Shot.fire(o + Vector3(0, tall * 0.62, 0) + f * 0.6, (h.chest() - o - Vector3(0, tall * 0.62, 0) + h.velocity * 0.15).normalized().rotated(Vector3.UP, (i - 2) * 0.15) * 14.0, {look = "ice", foe = true, dmg = p, el = G.WATER, by = self, life = 1.5, radius = 0.24})
			Sfx.play("shards", o); return true
		"toss":
			var from := o + Vector3(0, 1.1 * _size + 0.2, 0) + f * 0.3; var to := h.global_position + h.velocity * 0.45 + Vector3(randf_range(-0.5, 0.5), 0.4, randf_range(-0.5, 0.5)); var T := clampf(from.distance_to(to) / 11.0, 0.45, 1.15); var w := (to - from) / T; w.y += 7.0 * T
			Shot.fire(from, w, {look = "snow", size = 0.7 + 0.5 * _size, foe = true, dmg = p, el = G.WATER, by = self, life = 2.6, drop = 14.0, radius = 0.24}); Sfx.play("whoosh", o, -4.0); return true
		"breath":
			_cold(h); return true
	return false

func _chill(x: float) -> void: if Frost.on: Frost.on.sap(x)

func _cold(h: Hero) -> void:
	## frost out of the leader's throat, swept from side to side
	Sfx.play("blizz", global_position); set_meta("tick", 0.0); _sweep = 1.0 if randf() < 0.5 else -1.0; _sweep0 = face
	h.set_meta("cold", 0.0)

var gust: Gust
var _sweep := 1.0
var _sweep0 := 0.0
func _blow(h: Hero, flat: Vector3, L: float, dt: float) -> Vector3:
	var v := super(h, flat, L, dt)
	if state == BLOW and mv.kind == "breath" and t > mv.hit and t < mv.stop - 0.35:
		var k: float = (t - mv.hit) / (mv.stop - 0.35 - mv.hit); beast.aside = _sweep * lerpf(-1.0, 1.0, k); _sweep0 = lerp_angle(_sweep0, atan2(-flat.x, -flat.z), 1.0 - exp(-0.8 * dt)); var a := _sweep0 + _sweep * lerpf(-0.62, 0.62, k); _face(lerp_angle(face, _sweep0 + _sweep * lerpf(-0.35, 0.35, k), 1.0 - exp(-10.0 * dt))); var d := Vector3(-sin(a), 0, -cos(a)); var m := _mouth(); var tk: float = get_meta("tick") - dt
		if tk <= 0.0:
			tk = 0.09; var e := global_position + d * float(mv.size) * 0.72; e.y = Props.top(e.x, e.z, global_position.y + 2.0) + 0.5; var q := (e - m).normalized()
			for j in 2: Fx.motes(m + q * float(mv.size) * (0.30 + 0.42 * j + randf_range(0.0, 0.2)), Color(0.90, 0.96, 1.0, 0.62), 3, 0.75, 0.30 + 0.22 * j, 0.8 + 0.5 * j, -0.2, "motes", false)
			Fx.motes(m + q * float(mv.size) * 0.6, ICE, 5, 0.6, 0.06, 1.8, 0.4)
			var w := h.global_position - global_position; w.y = 0
			if L < mv.size and w.normalized().dot(d) > cos(0.36) and absf(h.global_position.y - global_position.y) < 2.0: h.damage(power() * float(mv.pw), self, ""); _chill(5.0)
		set_meta("tick", tk); if gust == null: gust = Gust.make(self, Color("5fb4ff"), Color("f2fbff"))
		gust.blow(m, m + (d * float(mv.size) + Vector3(0, 0.7 - (m.y - global_position.y), 0)), 3.4, minf(k * 8.0, 1.0) * minf((1.0 - k) * 6.0, 1.0))
	elif wolf(): beast.aside = 0.0; if gust: gust.visible = false
	return v

# ------------------------------------------------------------------ what they take
func ward(h: Node3D, how: String, e: int) -> float:
	if kind != "jangseung": return 1.0
	if ice <= 0.0: return 1.45 if lying() or st.has("stun") else 1.1
	ice -= float({"": 1.0, "push": 2.6, "up": 2.6, "down": 2.6, "stun": 2.6}.get(how, 1.0)) * (3.0 if e == G.FIRE else 1.0); Sfx.play("ice_hit", global_position); Fx.motes(mid() + (h.global_position - global_position).normalized() * 0.4, ICE, 1, 0.5, 0.08, 1.1, 1.2, "motes", false)
	if ice > 0.0: return 0.35
	ice = 0.0; _ice_t = 14.0; status("stun", 3.0); _go(REST); Fx.number(mid() + Vector3(0, 1.3, 0), 0, ICE, 1.25, "얼음 깨짐!"); Fx.blast(global_position, ICE, 2.2); for i in 2: Fx.motes(mid(), ICE, 1, 0.9, 0.16, 2.2, 1.8, "motes", false)
	Sfx.play("ice_break", global_position); G.rumble("both", 0.6, 0.15); return 1.0

func take(d: float, h: Node3D, how: String, e: int) -> void:
	if e == G.FIRE and kind == "snowball": d *= 1.3                    # snow and fire
	super(d, h, how, e)

func _die() -> void:
	if gust: gust.visible = false
	if kind == "snowball" and not small:
		for s: float in [-1.0, 1.0]:
			var b := Vector3(-fwd().z, 0, fwd().x) * s; var f: Winter = Foe.spawn("snowball", el, lvl, global_position + b * 0.5 + Vector3(0, 0.3, 0), face); f.shrink(); f._kick = b * 4.0; f.camp = camp; f.brood = brood; brood.append(f)
		Fx.motes(mid(), Color(0.95, 0.98, 1.0, 0.95), 3, 0.7, 0.3, 1.2, 0.2, "motes", false)
	super()
