class_name Foe extends CharacterBody3D
## Monsters. They laze around a camp, notice the hero, take turns attacking and always show a blow before it lands.

enum {IDLE, NOTICE, CHASE, WIND, BLOW, REST, HIT, AIR, LIE, GETUP, HELD, HOME, DEAD, CHARGE}

const KIND := {
	goblin = {ko = "도깨비", model = "dokkaebi", hp = 165.0, atk = 62.0, spd = 3.5, r = 0.42, tall = 1.45, scale = 0.98, exp = 14, coin = 6, poise = 1.0, club = 1.0, near = 1.7,
		moves = [
			{a = "sword3", s = 1.15, hold = 0.40, tele = 0.22, hit = 0.62, stop = 1.25, kind = "arc", size = 2.0, deg = 65, pw = 1.0, lunge = 6.0, reach = 2.3},
			{a = "slash1", s = 1.2, hold = 0.20, tele = 0.25, hit = 0.34, hit2 = 0.92, stop = 1.5, kind = "arc", size = 1.9, deg = 70, pw = 0.7, lunge = 4.0, reach = 2.0},
			{a = "leap", s = 1.2, hold = 0.42, tele = 0.30, hit = 1.10, stop = 1.9, kind = "ring", size = 2.1, pw = 1.4, how = "heavy", lunge = 7.0, reach = 6.0, min = 3.4}]},
	brute = {ko = "왕도깨비", model = "dokkaebi", hp = 820.0, atk = 98.0, spd = 2.9, r = 0.72, tall = 2.3, scale = 1.55, exp = 70, coin = 40, poise = 5.0, club = 1.25, near = 2.5,
		moves = [
			{a = "two2", s = 1.0, hold = 0.42, tele = 0.45, hit = 0.70, stop = 1.7, kind = "arc", size = 3.3, deg = 75, pw = 1.0, how = "heavy", lunge = 5.0, reach = 3.4},
			{a = "golf", s = 1.7, hold = 0.95, tele = 0.40, hit = 1.38, stop = 2.6, kind = "arc", size = 3.3, deg = 95, pw = 0.9, how = "heavy", lunge = 4.0, reach = 3.2, from = 0.45},
			{a = "leap", s = 0.95, hold = 0.42, tele = 0.45, hit = 1.10, stop = 2.0, kind = "ring", size = 3.6, pw = 1.35, how = "heavy", lunge = 9.0, reach = 10.0, min = 4.5}]},
	mask = {ko = "탈불", model = "", hp = 120.0, atk = 46.0, spd = 3.0, r = 0.45, tall = 1.0, scale = 1.0, exp = 16, coin = 7, poise = 0.6, near = 9.0, fly = 1.9,
		moves = [{a = "", tele = 0.75, hit = 0.0, stop = 0.55, kind = "ball", size = 0.0, pw = 1.0, reach = 17.0}, {a = "", tele = 0.9, hit = 0.0, stop = 0.7, kind = "fan", size = 0.0, pw = 0.8, reach = 12.0}]},
	general = {ko = "돌장군", model = "general", hp = 1250.0, atk = 120.0, spd = 1.9, r = 0.95, tall = 2.7, scale = 1.12, exp = 95, coin = 55, poise = 9.0, near = 2.6, armor = 0.45,
		moves = [
			{a = "two2", s = 0.8, hold = 0.40, tele = 0.55, hit = 0.70, stop = 1.7, kind = "ring", size = 3.4, pw = 1.2, how = "heavy", lunge = 3.0, reach = 3.4},
			{a = "slash1", s = 0.85, hold = 0.20, tele = 0.45, hit = 0.34, hit2 = 0.92, stop = 1.7, kind = "arc", size = 3.2, deg = 80, pw = 0.85, how = "heavy", lunge = 3.0, reach = 3.2},
			{a = "throw", s = 0.75, hold = 0.18, tele = 0.55, hit = 0.33, stop = 1.2, kind = "rock", size = 0.0, pw = 1.0, reach = 18.0, min = 6.0},
			{a = "pound", s = 0.85, hold = 0.60, tele = 0.65, hit = 0.93, stop = 2.0, kind = "wave", size = 7.5, pw = 1.3, how = "heavy", lunge = 0.0, reach = 7.0, from = 0.25}]},
	boar = {ko = "멧돼지", model = "boar", hp = 260.0, atk = 74.0, spd = 4.0, r = 0.55, tall = 1.1, scale = 1.05, exp = 18, coin = 0, poise = 2.0, near = 7.0, wild = true,
		moves = [{a = "charge", tele = 0.85, hit = 0.0, stop = 0.0, kind = "charge", size = 0.0, pw = 1.0, reach = 12.0}]},
	shade = {ko = "어둑시니", model = "eoduk", hp = 300.0, atk = 66.0, spd = 2.5, r = 0.5, tall = 1.8, scale = 1.0, exp = 34, coin = 15, poise = 1.5, near = 1.9, night = true,
		moves = [{a = "scratch", s = 1.15, hold = 0.32, tele = 0.35, hit = 0.53, stop = 1.4, kind = "arc", size = 2.3, deg = 75, pw = 1.0, lunge = 5.0, reach = 2.6}]},
	crab = {ko = "갑옷게", model = "", hp = 430.0, atk = 76.0, spd = 2.7, r = 0.75, tall = 1.25, scale = 0.92, exp = 32, coin = 15, poise = 3.5, near = 2.3, shell = 9.0,
		moves = [
			{a = "smash", tele = 0.72, hit = 0.14, stop = 0.90, kind = "ring", size = 2.3, pw = 1.15, how = "heavy", lunge = 4.0, reach = 3.1},
			{a = "sweep", tele = 0.55, hit = 0.14, stop = 0.75, kind = "arc", size = 2.7, deg = 85, pw = 0.9, lunge = 3.5, reach = 3.0},
			{a = "bubbles", tele = 0.75, hit = 0.08, hit2 = 0.50, stop = 1.0, kind = "bubble", size = 0.0, pw = 0.6, reach = 14.0, min = 4.0},
			{a = "rush", tele = 0.85, hit = 0.0, stop = 0.0, kind = "charge", size = 0.0, pw = 1.0, reach = 12.0, min = 4.5}]},
	straw = {ko = "그슨새", model = "", hp = 290.0, atk = 64.0, spd = 3.4, r = 0.55, tall = 2.0, scale = 1.0, exp = 30, coin = 13, poise = 1.5, near = 4.2, fly = 0.35,
		moves = [
			{a = "dive", tele = 0.75, hit = 0.34, stop = 1.0, kind = "ring", size = 2.3, pw = 1.2, how = "heavy", lunge = 7.0, reach = 10.0, min = 3.0},
			{a = "spin", tele = 0.60, hit = 0.05, stop = 1.9, kind = "spin", size = 2.2, pw = 0.55, lunge = 0.0, reach = 5.0},
			{a = "darts", tele = 0.65, hit = 0.06, stop = 0.8, kind = "dart", size = 0.0, pw = 0.6, reach = 14.0, min = 4.0}]},
	buldol = {ko = "불돌", model = "", hp = 120.0, atk = 92.0, spd = 7.5, r = 0.55, tall = 1.1, scale = 0.95, exp = 16, coin = 6, poise = 2.0, near = 1.5, moves = []},
	wolf = {ko = "서리늑대", model = "", hp = 205.0, atk = 58.0, spd = 5.4, r = 0.5, tall = 1.0, scale = 1.05, exp = 22, coin = 4, poise = 1.4, near = 4.4, prowl = 2.9,
		moves = [
			{a = "pounce", tele = 0.55, hit = 0.42, stop = 0.95, kind = "ring", size = 1.6, pw = 1.0, lunge = 9.0, reach = 8.5, min = 3.0},
			{a = "bite", tele = 0.38, hit = 0.12, stop = 0.62, kind = "bite", size = 2.1, deg = 55, pw = 0.8, lunge = 6.0, reach = 2.7}]},
	alpha = {ko = "우두머리 늑대", model = "", hp = 980.0, atk = 84.0, spd = 5.0, r = 0.72, tall = 1.45, scale = 1.46, exp = 85, coin = 34, poise = 4.5, near = 4.8, prowl = 2.5,
		moves = [
			{a = "pounce", tele = 0.70, hit = 0.46, stop = 1.05, kind = "ring", size = 2.7, pw = 1.35, how = "heavy", lunge = 9.0, reach = 11.0, min = 3.6},
			{a = "bite", tele = 0.45, hit = 0.14, stop = 0.70, kind = "bite", size = 2.9, deg = 60, pw = 1.0, lunge = 7.0, reach = 3.5},
			{a = "breath", tele = 0.85, hit = 0.05, stop = 1.75, kind = "breath", size = 7.5, pw = 0.34, reach = 7.0, min = 2.0},
			{a = "howl", tele = 0.40, hit = 0.20, stop = 2.0, kind = "howl", size = 0.0, pw = 0.0, reach = 18.0}]},
	jangseung = {ko = "언장승", model = "", hp = 640.0, atk = 92.0, spd = 2.3, r = 0.46, tall = 2.35, scale = 1.0, exp = 46, coin = 22, poise = 6.0, near = 2.6, shell = 6.0,
		moves = [
			{a = "stomp", tele = 0.62, hit = 0.62, stop = 1.15, kind = "ring", size = 2.5, pw = 1.1, how = "heavy", lunge = 9.0, reach = 9.0, min = 3.2},
			{a = "fall", tele = 0.85, hit = 0.24, stop = 2.15, kind = "fall", size = 3.5, pw = 1.45, how = "heavy", reach = 3.5, lock = true},
			{a = "shards", tele = 0.70, hit = 0.06, stop = 0.9, kind = "shards", size = 0.0, pw = 0.62, reach = 15.0, min = 4.5}]},
	snowball = {ko = "눈뭉치", model = "", hp = 150.0, atk = 50.0, spd = 3.1, r = 0.46, tall = 0.95, scale = 0.86, exp = 14, coin = 7, poise = 1.0, near = 5.5,
		moves = [
			{a = "roll", tele = 0.70, hit = 0.0, stop = 0.0, kind = "charge", size = 0.0, pw = 1.0, reach = 12.0, min = 3.0},
			{a = "toss", tele = 0.55, hit = 0.05, hit2 = 0.38, stop = 0.85, kind = "toss", size = 0.0, pw = 0.7, reach = 14.0, min = 3.0}]}}
const HIDE := [Color("3aa08a"), Color("d8452f"), Color("d9a02c"), Color("d5d6e0"), Color("3b56a8")]

var kind := "goblin"
var el := 0
var lvl := 1
var hp := 100.0
var hp_max := 100.0
var radius := 0.4
var tall := 1.5
var info: Dictionary
var state := IDLE
var home := Vector3.ZERO
var camp: Node = null
var brood: Array = []             # those it came with: what it splits into belongs to them too
var hidden := false
var way: Array = []               # places to pass before it turns to the hero, such as a gate
var st := {}                      # frost, stone, root, mire, split, stun -> seconds
var aura := -1
var aura_t := 0.0
var model: CharModel
var beast: BeastRig
var mask: Node3D
var bar: MeshInstance3D
var t := 0.0
var face := 0.0
var mv := {}
var mt := 0.0
var dealt := 0
var wait := 1.0
var poise := 0.0
var _burn := []
var _vk := Vector3.ZERO
var _goal := Vector3.ZERO
var _side := 1.0
var _bar_t := 0.0
var _size := 1.0
var _q := PhysicsRayQueryParameters3D.new()
var _far := 0.0
var _feeler := Feeler.new(self)
var _pose := ""
var boss := false
var shell := 0.0                 # what the shield claw still holds off
var _shell_t := 0.0
static var busy := 0.0            # one blow at a time feels fair: seconds until the next attacker may start

static func _born(k: String) -> Foe:
	match k:
		"imugi": return Imugi.new()
		"harubang": return Harubang.new()
		"jangsan": return Jangsan.new()
		"sangun": return Sangun.new()
		"buldol": return Boulder.new()
		"wolf", "alpha", "jangseung", "snowball": return Winter.new()
	return Foe.new()

static func spawn(k: String, element: int, level: int, p: Vector3, y := 0.0) -> Foe:
	var f: Foe = _born(k)
	f.kind = k; f.el = element; f.lvl = level; G.main.add_child(f); f.home = p; f.face = y; f.global_position = p; f._goal = p; f.setup(); G.foes.append(f); return f

func setup() -> void:
	info = KIND[kind]; radius = info.r; tall = info.tall; _size = info.scale; hp_max = info.hp * (1.0 + 0.24 * (lvl - 1)); hp = hp_max; poise = info.poise
	collision_layer = 4; collision_mask = 1; floor_snap_length = 0.5; floor_max_angle = deg_to_rad(55); _q.collision_mask = 1; _side = [-1.0, 1.0].pick_random()
	var cs := CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = minf(radius, 0.6); c.height = maxf(tall, c.radius * 2.0 + 0.05); cs.shape = c; cs.position.y = c.height * 0.5; add_child(cs)
	if kind == "mask":
		mask = Node3D.new(); add_child(mask); mask.position.y = info.fly; var m := CharModel.weapon("talmask"); m.scale = Vector3.ONE * 1.5; mask.add_child(m); mask.set_meta("m", m)
		var fl := MeshInstance3D.new(); fl.mesh = Fx._mesh.cone; fl.material_override = Fx.mat(7, G.ELEM[el].col, 0.5, 1.3); fl.scale = Vector3(0.62, 1.15, 0.62); fl.position = Vector3(0, -0.42, 0.22); mask.add_child(fl)
	elif info.model == "" or kind == "boar":
		beast = {boar = BoarRig, crab = CrabRig, straw = StrawRig, buldol = StoneRig, wolf = WolfRig, alpha = WolfRig, jangseung = PostRig, snowball = SnowRig}[kind].new(); add_child(beast); beast.build(); beast.scale = Vector3.ONE * _size; shell = info.get("shell", 0.0)
		if kind == "crab" and el != G.FIRE: beast.param("dye", Color(HIDE[el], 0.9))
		if kind == "straw" and el >= 0: beast.param("glow_col", Color("7dffc8").lerp(G.ELEM[el].col, 0.45))
	else:
		model = CharModel.make(info.model, false); add_child(model); model.scale = Vector3.ONE * _size
		if info.has("club"):
			var w := model.hold("club"); w.transform = CharModel.GRIP_R * Transform3D(Basis.from_scale(Vector3.ONE * 1.15 * info.club), Vector3.ZERO); w.position.x += 0.02
		if kind in ["goblin", "brute"]: model.param("dye", Color(HIDE[el], 0.94))
		if kind == "general": model.param("glow_col", G.ELEM[el].col)
		_play(_idle())
	_make_bar(); rotation.y = 0.0; _face(0.0)

func _idle() -> String:
	match kind:
		"goblin": return ["dance_a", "dance_b", "sit_ground", "idle_b", "cheer", "talk"].pick_random()
		"brute": return ["sit_ground", "idle_arms"].pick_random()
		"general": return "idle_arms"
		"shade": return "shade_idle"
	return "idle"

func alive() -> bool: return state != DEAD
func mid() -> Vector3: return global_position + Vector3(0, info.fly if kind == "mask" else tall * 0.58 + _lift, 0)
func fwd() -> Vector3: return Vector3(-sin(face), 0, -cos(face))

func _play(a: String, blend := 0.15, s := 1.0, from := -1.0, again := false) -> void:
	if model: model.play(a, blend, s, from, again)

func _go(s: int) -> void: state = s; t = 0.0

# ------------------------------------------------------------------ frame
func tick(dt: float) -> void:
	var h := G.hero; var d := h.global_position - global_position; _far = d.length()
	_effects(dt)
	if state == DEAD: _dying(dt); return
	if _far > 80.0: return
	t += dt; wait -= dt
	var flat := Vector3(d.x, 0, d.z); var L := flat.length(); var v := Vector3.ZERO
	var slow: float = 0.45 if st.has("mire") else 1.0
	if st.has("frost") or st.has("stone") or st.has("stun"):
		if model: model.ap.speed_scale = 0.0
		if state in [WIND, BLOW, CHARGE]: _go(REST)
		if beast: beast.act = ""; beast.limp = 1.0 if st.has("stun") else 0.0
		_still = st.has("frost") or st.has("stone"); _move(Vector3.ZERO, dt); _still = false; return
	match state:
		IDLE:
			if _sees(h, L): _notice()
			elif beast or mask: v = _wander(dt)
		NOTICE:
			_turn(flat, 9.0, dt)
			if t > (0.75 if kind != "general" else 1.5): _go(CHASE); wait = randf_range(0.2, 1.2)
		CHASE: v = (_chase(h, flat, L, dt) if way.is_empty() else _march(dt)) * slow
		WIND: _wind(h, flat, dt)
		BLOW: v = _blow(h, flat, L, dt)
		REST:
			_turn(flat, 3.0, dt)
			if t > mv.get("rest", 0.35): _go(CHASE); wait = randf_range(0.7, 2.0) * (1.6 if kind == "general" else 1.0)
		HIT:
			if t > 0.38: _go(CHASE); wait = maxf(wait, 0.35)
		AIR:
			if is_on_floor() and t > 0.12: _go(LIE); Fx.dust(global_position, 1.0); Sfx.play("land", global_position)
		LIE:
			_play("die_b", 0.1, 1.6)
			if t > 1.0: _go(GETUP); _play("getup", 0.12, 1.5, -1.0, true)
		GETUP:
			if t > (0.8 if model else 0.4): _go(CHASE); wait = 0.6
		HOME:
			v = _to(home, info.spd * 1.5, dt); hp = minf(hp + hp_max * 0.4 * dt, hp_max)
			if global_position.distance_to(home) < 1.2 or t > 9.0: _go(IDLE); _play(_idle(), 0.3)
		CHARGE: v = _charge(h, flat, dt)
	if way.is_empty() and state in [CHASE, REST] and (global_position.distance_to(home) > 34.0 or not h.alive() or L > 30.0): _go(HOME)
	if kind == "shade": _shade(h, L, dt)
	if state in [CHASE, HOME] and v.length_squared() > 0.04: v = _feeler.way(v, home if state == HOME else h.global_position if way.is_empty() else way[0], dt)
	elif _feeler.on and state not in [CHASE, REST]: _feeler.stop()
	_move(v, dt)

func _sees(h: Hero, L: float) -> bool:
	if not h.alive() or G.main.calm > 0.0: return false
	if absf(h.global_position.y - global_position.y) > 9.0: return false
	return L < (13.0 if not info.has("wild") else 8.0)

func _notice() -> void:
	_go(NOTICE); Fx.number(mid() + Vector3(0, tall * 0.5, 0), 0, Color("ffd257"), 1.2, "!"); Sfx.play("notice_" + kind, global_position)
	_play("cheer" if kind == "goblin" else ("yell" if kind in ["brute", "general"] else "shade_walk"), 0.15, 1.5)
	if camp: camp.alarm()

func alarm() -> void:
	if state == IDLE and G.hero.alive(): _go(NOTICE); _play("cheer" if kind == "goblin" else "yell", 0.15, 1.3)

func _turn(d: Vector3, k: float, dt: float) -> void:
	if d.length_squared() > 0.01: _face(lerp_angle(face, atan2(-d.x, -d.z), 1.0 - exp(-k * dt)))

func _face(a: float) -> void:
	face = a
	if model: model.rotation.y = a
	if beast: beast.rotation.y = a
	if mask: mask.rotation.y = a

func _to(p: Vector3, sp: float, dt: float) -> Vector3:
	var d := p - global_position; d.y = 0
	if d.length() < 0.35: return Vector3.ZERO
	_turn(d, 7.0, dt); _walk(sp); return d.normalized() * sp

func _walk(sp: float) -> void:
	if not model: return
	if sp < 0.3: _play("idle_fight" if kind != "shade" else "idle_fight", 0.2)
	elif kind == "general": _play("mon_walk", 0.25, sp / 1.7)
	elif kind == "shade": _play("shade_walk", 0.25, sp / 1.6)
	elif sp < 2.6: _play("walk_f", 0.2, sp / (1.5 * _size))
	else: _play("mon_run" if kind == "brute" else "run", 0.2, sp / (4.0 * _size))

func _wander(dt: float) -> Vector3:
	if t > 4.0: t = randf_range(0.0, 2.0); var a := randf() * TAU; _goal = home + Vector3(cos(a), 0, sin(a)) * randf_range(1.0, 5.0)
	return _to(_goal, 1.1, dt)

func _pick(L: float) -> Dictionary:
	var l: Array = info.moves.filter(func(m: Dictionary) -> bool: return L < m.reach and L > m.get("min", 0.0))
	return l.pick_random() if l.size() else {}

func _chase(h: Hero, flat: Vector3, L: float, dt: float) -> Vector3:
	_turn(flat, 7.0, dt)
	var can: bool = wait <= 0.0 and busy <= 0.0 and absf(h.global_position.y - global_position.y) < 2.6
	if can:
		var m := _pick(L)
		if m.size(): _start(m); return Vector3.ZERO
	var n: float = info.near; var f := flat.normalized(); var side := Vector3(-f.z, 0, f.x) * _side; var v := Vector3.ZERO
	if st.has("root"): _walk(0.0); return Vector3.ZERO
	if wait <= 0.0 or L > n + 4.0:
		if L > n * 0.9: v = f * info.spd
		elif L < n * 0.55: v = -f * 1.6
	else:                                             # hold back and circle until it is our turn
		var ring := n + 1.8
		v = side * 1.3 + f * clampf(L - ring, -1.0, 1.0) * 1.8
		if fmod(t, 3.1) < dt: _side = -_side if randf() < 0.4 else _side
	for e: Foe in G.foes:
		if e == self or not e.alive(): continue
		var q := global_position - e.global_position; q.y = 0; var w := radius + e.radius + 0.35
		if q.length() < w and q.length() > 0.01: v += q.normalized() * (w - q.length()) * 5.0
	v = v.limit_length(info.spd); _walk(v.length()); return v

func _march(dt: float) -> Vector3:
	## the way in first; whoever meets the hero on it turns on him
	var d: Vector3 = way[0] - global_position; d.y = 0
	if d.length() < 1.2: way.pop_front()
	if _far < 4.2 and absf(G.hero.global_position.y - global_position.y) < 2.0: way = []
	if way.is_empty(): home = global_position; return Vector3.ZERO
	var v := d.normalized() * float(info.spd)
	for e: Foe in G.foes:
		if e == self or not e.alive(): continue
		var q := global_position - e.global_position; q.y = 0; var w := radius + e.radius + 0.25
		if q.length() < w and q.length() > 0.01: v += q.normalized() * (w - q.length()) * 4.0
	v = v.limit_length(info.spd); _turn(v, 7.0, dt); _walk(v.length()); return v

func _over(v: Vector3, was: Vector3, dt: float) -> void:
	## logs, steps and low edges do not stop anybody
	var d := v.normalized(); if get_wall_normal().dot(d) > -0.35: return
	var m := v * dt + d * 0.10; var x := global_transform
	if test_move(x, Vector3(0, 0.5, 0)): return
	x.origin.y += 0.5
	if test_move(x, m): return
	x.origin += m; var hit := KinematicCollision3D.new()
	if test_move(x, Vector3(0, -0.54, 0), hit) and hit.get_normal().y > 0.6:
		var up := 0.5 + hit.get_travel().y
		if up > 0.03 and up < 0.54: global_position = was + m + Vector3(0, up + 0.01, 0)

func _start(m: Dictionary) -> void:
	mv = m; mt = m.get("from", 0.0); dealt = 0; _go(WIND); busy = 0.55 if kind in ["goblin", "mask", "straw", "wolf", "snowball"] else 0.95
	if beast: beast.act = m.a; beast.wind = 0.0; beast.hit = -1.0
	if model: _play(m.a, 0.12, m.s, m.get("from", 0.0), true)
	Sfx.play("wind_" + kind, global_position, -4.0)

func _wind(h: Hero, flat: Vector3, dt: float) -> void:
	if not mv.get("lock", false): _turn(flat, 8.0, dt)
	var tele: float = mv.tele * (1.25 if G.st.lvl < 3 else 1.0)
	if model:
		if mt < mv.hold: mt += dt * mv.s; t = 0.0
		else: model.ap.speed_scale = 0.06
	if t < 0.03 and dealt == 0 and (not model or mt >= mv.hold):
		dealt = -1; Fx.shape(3, "quad", Transform3D(Basis(), mid() + Vector3(0, tall * 0.42, 0) + fwd() * radius), Color("ff6a4a") if mv.get("how", "") == "heavy" else Color("ffe08a"), 0.45, 0.25, 0.95 * maxf(_size, 1.0), 1.5); Sfx.play("glint", global_position, -5.0)
		if mv.kind in ["ring", "wave"]:
			var p := global_position
			if mv.get("lunge", 0.0) > 6.0: p = h.global_position; _goal = p
			elif mv.kind == "ring" and beast: p = global_position + fwd() * (1.3 * _size + mv.lunge * mv.hit)
			Fx.warn(p, mv.size, tele + (maxf(mv.hit - mv.hold, 0.0) / mv.s if model else mv.hit))
	if beast: beast.wind = smoothstep(0.0, 0.75, t / tele)
	if mask: mask.scale = Vector3.ONE * (1.0 + 0.35 * t / tele)
	if t > tele:
		if mv.kind == "charge": dealt = 0; _go(CHARGE); _vk = flat.normalized(); beast.hit = 0.0; return
		_go(BLOW); dealt = 0
		if model: model.ap.speed_scale = mv.s

func _blow(h: Hero, flat: Vector3, L: float, dt: float) -> Vector3:
	var v := Vector3.ZERO; var rate: float = mv.s if model else 1.0
	if model: mt += dt * rate
	else: mt = t; if beast: beast.hit = t
	if mt < mv.hit and mv.get("lunge", 0.0) > 0.0:
		_turn(flat, 4.0, dt)
		if mv.kind == "ring" and mv.lunge > 6.0:
			var q := _goal - global_position; q.y = 0; v = q / maxf((mv.hit - mt) / rate, 0.05) if q.length() > 0.2 else Vector3.ZERO; v = v.limit_length(16.0 if model else 26.0)
		elif L > radius + 0.75: v = fwd() * mv.lunge
	if dealt == 0 and mt >= mv.hit: dealt = 1; _deal(h)
	if dealt == 1 and mv.has("hit2") and mt >= mv.hit2: dealt = 2; _deal(h)
	if mv.kind == "spin" and mt < mv.stop - 0.25:                     # a top of straw drifts after the hero
		v = flat.normalized() * 3.6 if L > 0.8 else Vector3.ZERO
		if fmod(t, 0.30) < dt:
			Fx.shape(0, "arc", Transform3D(Basis(Vector3.UP, randf() * TAU) * Basis.from_scale(Vector3.ONE * mv.size * 0.75), global_position + Vector3(0, 0.9, 0)), Color("f0d58a"), 0.3); Sfx.play("swing_big", global_position, -4.0); Fx.leaves(global_position + Vector3(0, 0.8, 0), Color("e6c678"), 1.4)
			if L < mv.size and absf(h.global_position.y - global_position.y) < 1.8: h.damage(power() * float(mv.pw), self, "")
	if mt >= mv.stop:
		_go(REST); if mask: mask.scale = Vector3.ONE
		if beast: beast.act = ""; beast.hit = -1.0
	return v

func power() -> float: return info.atk * (1.0 + 0.13 * (lvl - 1)) * (0.8 if st.has("split") else 1.0)

func _deal(h: Hero) -> void:
	var f := fwd(); var o := global_position; var how: String = mv.get("how", ""); var p: float = power() * float(mv.pw); var c: Color = G.ELEM[el].col
	var d := h.global_position - o; var dy := absf(d.y); d.y = 0; var L := d.length()
	if _own(h, f, o, p, L, dy): return
	match mv.kind:
		"arc":
			Fx.shape(0, "arc", Transform3D(Basis.looking_at(f, Vector3.UP) * Basis(Vector3.BACK, randf_range(-0.4, 0.4)) * Basis.from_scale(Vector3.ONE * mv.size * 0.72), o + Vector3(0, tall * 0.5, 0)), c, 0.28); Sfx.play("swing_big", o)
			if L < mv.size + 0.3 and dy < 2.2 and (L < 0.9 or f.dot(d / L) > cos(deg_to_rad(mv.deg))): h.damage(p, self, how)
		"ring":
			var q := o + f * (0.9 * _size if mv.get("lunge", 0.0) < 6.0 else 0.0); Fx.ring(q, c, mv.size); Fx.dust(q, 1.2 * _size); Sfx.play("slam", q); G.rig.shake = maxf(G.rig.shake, 0.2)
			if Vector2(h.global_position.x - q.x, h.global_position.z - q.z).length() < mv.size and dy < 1.7: h.damage(p, self, how)
		"wave":
			Fx.ring(o, c, mv.size, 0.8); Fx.blast(o + f * 1.2, c, 2.4); Sfx.play("slam", o); G.rig.shake = 0.4; G.rumble("both", 0.6, 0.2)
			if L < mv.size and h.is_on_floor() and h.global_position.y - o.y < 1.0: h.damage(p, self, how)      # jump over it
		"ball": Shot.fire(mid() + f * 0.5, (h.chest() - mid() + h.velocity * 0.18).normalized() * 11.0, {look = "fire", foe = true, dmg = p, el = el, by = self, life = 2.6, radius = 0.3, home = 0.5}); Sfx.play("fireball", o)
		"fan":
			for a: float in [-0.35, 0.0, 0.35]: Shot.fire(mid() + f * 0.5, (h.chest() - mid()).normalized().rotated(Vector3.UP, a) * 9.0, {look = "fire", foe = true, dmg = p, el = el, by = self, life = 2.4, radius = 0.3})
			Sfx.play("fireball", o)
		"bubble":
			for i in 3: Shot.fire(o + Vector3(0, 0.75, 0) + f * 0.7, (h.chest() - o - Vector3(0, 0.75, 0)).normalized().rotated(Vector3.UP, randf_range(-0.28, 0.28)) * randf_range(4.6, 6.6) + Vector3(0, randf_range(0.0, 1.2), 0), {look = "bubble", foe = true, dmg = p, el = G.WATER, by = self, life = randf_range(2.6, 3.6), radius = 0.34, home = 0.55})
			Sfx.play("splash_s", o)
		"dart":
			for i in 5: Shot.fire(mid() + f * 0.5, (h.chest() - mid() + h.velocity * 0.15).normalized().rotated(Vector3.UP, (i - 2) * 0.13) * 15.0, {look = "straw", foe = true, dmg = p, el = el, by = self, life = 1.3, radius = 0.22})
			Sfx.play("swing_big", o)
		"rock":
			var from := o + Vector3(0, tall * 0.9, 0) + f * 0.8; var to := h.global_position + h.velocity * 0.35; var T := clampf(from.distance_to(to) / 14.0, 0.6, 1.4); var w := (to - from) / T; w.y += 8.0 * T
			Shot.fire(from, w, {look = "rock", foe = true, dmg = p, el = -1, by = self, life = 3.0, drop = 16.0, radius = 0.4, how = "heavy", boom = 2.2}); Fx.warn(to, 2.2, T); Sfx.play("whoosh", o)

func _own(_h: Hero, _f: Vector3, _o: Vector3, _p: float, _L: float, _dy: float) -> bool: return false       # blows only one kind knows

func _charge(h: Hero, flat: Vector3, dt: float) -> Vector3:
	_vk = _vk.lerp(flat.normalized(), 1.0 - exp(-0.9 * dt)).normalized(); _face(atan2(-_vk.x, -_vk.z))
	if fmod(t, 0.14) < dt: Fx.dust(global_position - _vk * 0.6, 0.8); Sfx.play("step", global_position, -4.0)
	if dealt >= 0 and flat.length() < 1.15 and absf(h.global_position.y - global_position.y) < 1.2: dealt = -2; h.damage(power(), self, "heavy")
	if t > 1.5 or is_on_wall() and t > 0.2:
		if is_on_wall(): status("stun", 1.6); Sfx.play("slam", global_position); Fx.dust(global_position + _vk, 1.4)
		mv = {rest = 1.0}; _go(REST)
		if beast: beast.act = ""; beast.hit = -1.0
	return _vk * (10.5 if kind == "boar" else 8.5)

func _shade(h: Hero, L: float, dt: float) -> void:
	## Korean folk tale: it grows while you stare at it and shrinks when you look away
	if L > 22.0 or state == IDLE: return
	var to := (mid() - G.rig.head()).normalized(); var seen := G.rig.fwd().dot(to) > (0.93 if G.vr else 0.90)
	_size = clampf(_size + (0.16 if seen else -0.34) * dt, 0.55, 2.3); model.scale = Vector3.ONE * _size; tall = 1.8 * _size; radius = 0.5 * _size
	if G.world and not G.world.night() and not G.main.dark: hp -= hp_max * 0.05 * dt; if hp <= 0.0: _die()

func _move(v: Vector3, dt: float) -> void:
	if state == AIR or _vk.y > 0.0: pass
	velocity.x = v.x; velocity.z = v.z
	if _wet(global_position): _soak += dt
	else: _soak = 0.0
	if _soak > 0.7: _soak = 0.0; Fx.splash(global_position + Vector3(0, 0.6, 0), 1.4); global_position = home + Vector3(0, 0.3, 0); velocity = Vector3.ZERO; _kick = Vector3.ZERO; Fx.dust(global_position, 1.2)
	if v.length() > 0.2 and _wet(global_position + v.normalized() * 1.1): velocity.x = 0.0; velocity.z = 0.0
	if _kick.length() > 0.2 and _wet(global_position + _kick.normalized() * 0.9): _kick = Vector3.ZERO
	if _kick.length() > 0.2: velocity.x += _kick.x; velocity.z += _kick.z; _kick = _kick.lerp(Vector3.ZERO, 1.0 - exp(-7.0 * dt))
	velocity.y = velocity.y - 16.0 * dt if not is_on_floor() else maxf(velocity.y, -1.0)
	var was := global_position; move_and_slide()
	if v.length_squared() > 0.5 and is_on_wall() and state in [CHASE, HOME, IDLE]: _over(Vector3(v.x, 0, v.z), was, dt)
	if G.world.height(global_position.x, global_position.z) < -900.0 and global_position.y < home.y - 25.0: global_position = home; velocity = Vector3.ZERO
	if global_position.y < G.world.height(global_position.x, global_position.z) - 0.6: global_position.y = G.world.height(global_position.x, global_position.z) + 0.1
	if mask: mask.position.y = info.fly + sin(t * 2.4 + home.x) * 0.16
	if beast and not _still:
		if not (st.has("stun")): beast.limp = 0.0
		if kind == "crab":
			beast.guard = 1.0 if shell > 0.0 and state in [NOTICE, CHASE] else 0.0
			if shell <= 0.0: _shell_t -= dt; if _shell_t <= 0.0: shell = info.shell; Fx.ring(global_position, G.ELEM[el].col, 1.4); Sfx.play("glint", global_position, -6.0)
		if info.has("fly"): _lift = lerpf(_lift, info.fly + 0.10 * sin(t * 2.2 + home.x) + (1.5 * beast.wind if state == WIND and mv.a == "dive" else 0.0) - (0.35 if state == BLOW and mv.a == "dive" and t > mv.hit - 0.1 else 0.0) - 0.3 * beast.limp, 1.0 - exp(-(16.0 if state == BLOW else 6.0) * dt)); beast.position.y = _lift
		if _far < 45.0 or beast.act != "": beast.tick(maxf(Vector2(velocity.x, velocity.z).length(), 0.35 if kind == "jangseung" and v.length_squared() > 0.04 else 0.0), dt)          # a post that stands at a wall hops on
	_look(dt)

var _still := false
var _lift := 0.0
var _soak := 0.0
func _wet(p: Vector3) -> bool:
	## deep water: monsters do not go there
	var l := G.world.water(p.x, p.z); return l > -90.0 and l - G.world.height(p.x, p.z) > 0.9 and l > p.y + 0.5
var _kick := Vector3.ZERO
func drag(d: Vector3) -> void:
	if info.poise < 4.0 and state != DEAD: global_position += d

func _look(_dt: float) -> void:
	var o := global_position
	if _far < 26.0:
		_q.from = o + Vector3(0, 0.5, 0); _q.to = o - Vector3(0, 6, 0)
		var h := get_world_3d().direct_space_state.intersect_ray(_q)
		if not h.is_empty():
			var k := 0.5 * (1.0 if G.world.lit(o.x, o.z) else 0.35)
			if model: model.set_shadow(h.position + h.normal * 0.02, h.normal, k)
			elif beast: beast.shadow(h.position + h.normal * 0.02, h.normal, k)
			elif mask: var m: ShaderMaterial = mask.get_meta("m").material_override.next_pass.next_pass; m.set_shader_parameter("ground_p", h.position + h.normal * 0.02); m.set_shader_parameter("ground_n", h.normal); m.set_shader_parameter("strength", k * 0.7)

# ------------------------------------------------------------------ being hit
func ward(h: Node3D, how: String, e: int) -> float:
	## how much of a blow comes through
	if info.has("armor"): return 1.0 if st.has("split") or st.has("stun") else float(info.armor)
	if kind != "crab": return 1.0
	if shell <= 0.0: return 1.5 if st.has("stun") else 1.1
	var d := h.global_position - global_position; d.y = 0
	if not (state in [NOTICE, CHASE, CHARGE] or state == WIND and mv.a in ["bubbles", "rush"]) or d.length() > 0.1 and fwd().dot(d.normalized()) < 0.15 or st.has("split"): return 1.0
	shell -= float({"": 1.0, "push": 2.6, "up": 2.6, "down": 2.6, "stun": 2.6}.get(how, 1.0)) * (2.2 if e >= 0 and Hit.beats(e, el) else 1.0); Sfx.play("clank", global_position); Fx.hit(global_position + fwd() * 0.8 + Vector3(0, 0.9, 0), Color("ffe3a0"))
	if shell > 0.0: return 0.20
	_shell_t = 9.0; status("stun", 3.2); _go(REST); Fx.number(mid() + Vector3(0, 0.9, 0), 0, Color("ffe08a"), 1.25, "껍데기 깨짐!"); Fx.blast(global_position + fwd() * 0.7, Color("ffe08a"), 1.8); Sfx.play("shell_break", global_position); G.rumble("both", 0.6, 0.15); return 1.0

func take(d: float, h: Node3D, how: String, _e: int) -> void:
	if state == DEAD: return
	hp -= d; _bar_t = 6.0; _mats("flash_col", Color(1, 1, 1, 0.75)); _fl = 0.75
	if state == IDLE or state == HOME: _go(CHASE); wait = 0.8; if camp: camp.alarm()
	if hp <= 0.0: _die(); return
	poise -= {"": 1.0, "push": 2.2, "up": 2.6, "down": 2.4, "stun": 2.0}.get(how, 1.0)
	if poise > 0.0: return
	poise = info.poise
	var v := global_position - h.global_position; v.y = 0; v = v.normalized() if v.length() > 0.05 else -fwd()
	if st.has("frost") or st.has("stone"): return
	if how == "up" and info.poise < 4.0: _go(AIR); velocity.y = 6.2; _kick = v * 2.0; _play("knock", 0.05, 1.3, 0.0, true)
	elif how == "push" and info.poise < 4.0: _go(AIR); velocity.y = 3.0; _kick = v * 9.0; _play("knock", 0.05, 1.5, 0.0, true)
	elif how == "stun": status("stun", 1.2)
	else: _go(HIT); _kick = v * (4.0 if how == "" else 6.0) / maxf(_size, 1.0); _play("hit_head" if randf() < 0.5 else "hit", 0.04, 1.5, 0.0, true)
	if mask: mask.scale = Vector3.ONE

func burn(dps: float, sec: float, c: Color) -> void: _burn = [dps, sec, c, 0.0]
func crack(k: float) -> void: poise -= k
func status(k: String, sec: float) -> void:
	if boss and k in ["frost", "stone", "root", "stun"]: sec *= 0.35
	st[k] = maxf(st.get(k, 0.0), sec)
	if k in ["frost", "stone"]: _mats("flash_col", Color(0.72, 0.88, 1.0, 0.45) if k == "frost" else Color(0.55, 0.50, 0.42, 0.6)); Sfx.play("freeze" if k == "frost" else "rock", global_position)

func set_aura(e: int, sec: float) -> void:
	aura = e; aura_t = sec; _mats("aura", Color(G.ELEM[e].col, 0.55) if e >= 0 else Color(0, 0, 0, 0))

var _fl := 0.0
func _mats(k: String, v: Variant) -> void:
	if model: model.param(k, v)
	elif beast: beast.param(k, v)
	elif mask: mask.get_meta("m").material_override.set_shader_parameter(k, v)

func _effects(dt: float) -> void:
	for k in st.keys():
		st[k] -= dt
		if st[k] <= 0.0:
			st.erase(k)
			if k in ["frost", "stone"]: _mats("flash_col", Color(1, 1, 1, 0)); Fx.motes(mid(), Color("cfeaff") if k == "frost" else Color("cbb28a"), 1, 0.5, 0.08, 1.4, 0.8)
			if model and k in ["frost", "stone", "stun"]: model.ap.speed_scale = 1.0
	if aura_t > 0.0:
		aura_t -= dt
		if aura_t <= 0.0: set_aura(-1, 0.0)
		elif fmod(aura_t, 0.5) < dt and _far < 25.0: Fx.motes(mid(), G.ELEM[aura].col, 0, 0.7, 0.045, 0.8, -0.5)
	if _fl > 0.0 and not st.has("frost") and not st.has("stone"): _fl = maxf(_fl - dt * 6.0, 0.0); _mats("flash_col", Color(1, 1, 1, _fl))
	if _burn.size() and state != DEAD:
		_burn[1] -= dt; _burn[3] += dt
		if _burn[3] > 0.5: _burn[3] = 0.0; hp -= _burn[0] * 0.5; _bar_t = 5.0; Fx.number(mid(), _burn[0] * 0.5, _burn[2], 0.7); Fx.motes(mid(), _burn[2], 0, 0.6, 0.08, 0.7, -1.0); if hp <= 0.0: _die(); return
		if _burn[1] <= 0.0: _burn = []
	if bar:
		_bar_t -= dt; bar.visible = _bar_t > 0.0 and _far < 30.0 and state != DEAD
		if bar.visible: bar.position.y = (info.fly + 0.85 if kind == "mask" else tall + 0.35 + _lift); bar.material_override.set_shader_parameter("k", clampf(hp / hp_max, 0.0, 1.0))

func _make_bar() -> void:
	bar = MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(1, 1); bar.mesh = q; bar.extra_cull_margin = 1.0; var m := ShaderMaterial.new(); m.shader = load("res://shaders/bar.gdshader"); m.render_priority = 40
	m.set_shader_parameter("col", Color("ff5b4a")); m.set_shader_parameter("mark", G.ELEM[el].col if el >= 0 else Color.WHITE); m.set_shader_parameter("size", Vector2(0.95 * maxf(info.scale, 0.9), 0.085)); bar.material_override = m; bar.visible = false; add_child(bar)

func _die() -> void:
	hp = 0.0; _go(DEAD); set_aura(-1, 0.0); velocity = Vector3.ZERO; collision_layer = 0; if bar: bar.visible = false
	st.clear(); if model: model.ap.speed_scale = 1.0
	_play("die_b" if randf() < 0.5 else "die_a", 0.08, 1.3); Sfx.play("die_" + kind, global_position)
	G.main.reward(self)
	if camp: camp.fallen(self)
	G.note.emit("kill", kind)

func _dying(dt: float) -> void:
	t += dt
	if t > 0.7:
		_mats("dissolve", clampf((t - 0.7) / 0.7, 0.0, 1.0))
		if beast: beast.fade(clampf((t - 0.7) / 0.7, 0.0, 1.0))
		if fmod(t, 0.12) < dt: Fx.motes(global_position + Vector3(0, tall * 0.35, 0), G.ELEM[el].col if el >= 0 else Color.WHITE, 0, 0.9, 0.07, 1.0, -1.2)
	if mask: mask.position.y = maxf(mask.position.y - dt * 2.5, 0.2); mask.rotation.x = minf(t * 2.0, 1.4)
	if beast: beast.die(t)
	if t > 1.45: G.foes.erase(self); queue_free()

func remove() -> void:
	G.foes.erase(self); queue_free()
