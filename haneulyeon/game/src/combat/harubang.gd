class_name Harubang extends Foe
## 큰하르방: the guardian who stopped the mouth of the mountain with his own body when the wind was cut. The fire he swallowed has gone to his head.
## He stands to the waist in lava. Each hand is hit for itself; struck often enough he sinks forward and the head comes within reach.

enum {COME, WAIT, PALM, SWEEP, CLAP, ROCKS, WAVE, BREATH, CALL, ERUPT, DOWN, RAGE, CALM}
const SC := 1.35
const HOT := Color("ff7a2c")

class Part extends Foe:
	var boss_: Harubang
	var what := "hand"
	var box: CollisionShape3D
	func setup() -> void: pass
	func alive() -> bool: return is_instance_valid(boss_) and boss_.alive() and boss_.phase not in [COME, RAGE]
	func mid() -> Vector3: return global_position + Vector3(0, tall * 0.5, 0)
	func ward(_h: Node3D, _how: String, _e: int) -> float: return boss_.weak(self)
	func take(d: float, _h: Node3D, how: String, e: int) -> void: boss_.struck(d, self, how, e)
	func set_aura(e: int, s: float) -> void: boss_.set_aura(e, s); aura = e; aura_t = s
	func status(k: String, s: float) -> void: boss_.status(k, s)
	func burn(a: float, b: float, c: Color) -> void: boss_.burn(a, b, c)
	func crack(k: float) -> void: boss_.jolt(k)
	func tick(_dt: float) -> void: aura = boss_.aura
	func drag(_d: Vector3) -> void: pass

class Hand:
	var s := 1.0                     # -1 his left (-x), 1 his right (+x), as he looks along -z
	var p := Vector3.ZERO            # wrist
	var b := Basis()
	var tp := Vector3.ZERO
	var tb := Basis()
	var k := 4.0
	var curl := 0.25
	var tc := 0.25
	var part: Part
	var held := false                # lies on the ground after a blow
	func palm() -> Vector3: return p + b * Vector3(0, 0, -1.5)

class Surge:
	var n: MeshInstance3D
	var r := 5.0
	var hit := false

var rig: BeastRig
var o := Vector3.ZERO                # where he stands
var c := Vector3.ZERO                # middle of the floor
var phase := COME
var clk := 0.0
var stage := 0
var n_atk := 0
var left := 0
var who := 0                         # the hand that acts
var hands: Array[Hand] = []
var head: Part
var now := {lean = 0.0, bow = 0.0, turn = 0.0, roll = 0.0, sink = 11.5, push = 0.0, hx = 0.0, hy = 0.0, jaw = 0.0, brow = 0.5, shut = 0.0, low = 0.0}
var want := now.duplicate()
var goal := Vector3.ZERO
var aim := 0.0
var far := 9.0
var kids: Array[Boulder] = []
var waves: Array[Surge] = []
var beam: MeshInstance3D
var lumps: Array[MeshInstance3D] = []
var done := Callable()
var eyes := Vector3.INF              # what he looks at instead of the hero
var say := 0.0                       # the jaw moves with the words
var _did := 0
var _tick := 0.0
var _later: Array = []
var _lost := 0.0                     # taken while he lies down
var _pool: MeshInstance3D
var soft := false                   # the eyes of the old man instead of the eyes of the fire
var hold := false                   # listens, does not strike yet
var rest := false                   # the tale is over: he only sits there
var near := 0.0                     # 0..1: bends down to those before him, once he is calm
var lap := Vector3.INF              # the calm one holds a palm out there, for somebody small

func setup() -> void:
	boss = true; hidden = true; info = {ko = "큰하르방", hp = 9600.0, atk = 158.0, r = 1.0, tall = 2.0, scale = SC, exp = 1500, coin = 800, poise = 32.0}
	c = home; c.y = G.world.height(c.x, c.z); var q: Array = G.world.marks.spot.get("pool", [c.x, c.y - 0.45, c.z - 17.0, 6.4]); o = Vector3(q[0], q[1], q[2])
	radius = info.r; tall = info.tall; hp_max = info.hp * (1.0 + 0.22 * (lvl - 1)); hp = hp_max; poise = info.poise; el = G.FIRE; collision_layer = 0; collision_mask = 0; global_position = o
	rig = BeastRig.new(); add_child(rig); rig.load_model("harubang"); beast = rig; rig.scale = Vector3.ONE * SC; var d := c - o; rig.rotation.y = atan2(-d.x, -d.z); rig.mat.shader = load("res://shaders/char_stone.gdshader"); rig.param("grain", load("res://assets/chars/grain.png")); rig.param("glow_col", HOT); rig.mi.extra_cull_margin = 12.0; rig.mi.lod_bias = 0.6
	rig.shadow(Vector3(c.x, c.y + 0.03, c.z), Vector3.UP, 0.42)
	for s: float in [-1.0, 1.0]:
		var h := Hand.new(); h.s = s; h.p = Vector3(s * 4.0, -4.0, -4.0); h.b = flat(Vector3.FORWARD); h.tp = h.p; h.tb = h.b; hands.append(h); h.part = _part("hand", 1.9, 1.5, Vector3(3.1, 1.2, 4.6)); h.part.box.position = Vector3(0, 0.4, 0)
	head = _part("head", 2.3, 3.8, Vector3.ZERO)
	beam = MeshInstance3D.new(); beam.mesh = Fx._mesh.beam; var m := ShaderMaterial.new(); m.shader = load("res://shaders/breath.gdshader"); m.set_shader_parameter("noise", Fx._noise); m.set_shader_parameter("col", Color("ff6a1e")); m.set_shader_parameter("core", Color("fff0b0")); beam.material_override = m; beam.top_level = true; beam.visible = false; beam.extra_cull_margin = 40.0; add_child(beam)
	if not G.world.marks.spot.has("pool"): _stand_in()
	_go2(COME); _body(0.0)

func _part(w: String, r: float, h: float, box: Vector3) -> Part:
	var p := Part.new(); p.boss_ = self; p.what = w; p.radius = r; p.tall = h; p.info = info; p.el = G.FIRE; p.collision_layer = 0; p.collision_mask = 0; p.hidden = true
	if box != Vector3.ZERO: var cs := CollisionShape3D.new(); var sh := BoxShape3D.new(); sh.size = box; cs.shape = sh; p.add_child(cs); p.box = cs
	G.main.add_child(p); G.foes.append(p); return p

func _stand_in() -> void:
	## tests in other lands: a round of fire under his feet
	_pool = MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = 6.4; cy.bottom_radius = 6.4; cy.height = 0.2; _pool.mesh = cy; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color("ff6a20"); _pool.material_override = m; add_child(_pool); _pool.position.y = 0.5

func alive() -> bool: return state != DEAD and phase != CALM
func mid() -> Vector3: return head.global_position if head else global_position
func fwd() -> Vector3: return (c - o).normalized()
func power() -> float: return info.atk * (1.0 + 0.12 * (lvl - 1)) * (1.0 + 0.12 * stage)
func loc(p: Vector3) -> Vector3: return rig.global_transform.affine_inverse() * p
func wor(p: Vector3) -> Vector3: return rig.global_transform * p
func floor_() -> float: return (c.y - o.y) / SC
func _go2(p: int) -> void: phase = p; t = 0.0; _did = 0; _tick = 0.0; beam.visible = false
func _after(s: float, f: Callable) -> void: _later.append([s, f])
func _snd(n: String, p := Vector3.INF, db := 0.0, k := 1.0) -> void: Sfx.play(n, head.global_position if p == Vector3.INF else p, db, k)

# ------------------------------------------------------------------ the frame
func tick(dt: float) -> void:
	var h := G.hero; _far = h.global_position.distance_to(o)
	if rest: visible = _far < 150.0; if not visible: return
	t += dt; clk += dt; _effects(dt)
	var slow := 0.55 if st.has("frost") or st.has("stone") or st.has("mire") else 1.0; t -= dt * (1.0 - slow)
	for i in range(_later.size() - 1, -1, -1):
		_later[i][0] -= dt
		if _later[i][0] <= 0.0: var f: Callable = _later[i][1]; _later.remove_at(i); if alive(): f.call()
	kids = kids.filter(is_instance_valid)
	want = {lean = 0.0, bow = 0.0, turn = 0.0, roll = 0.0, sink = 0.0, push = 0.0, hx = 0.0, hy = 0.0, jaw = 0.0, brow = 0.5 + 0.2 * stage, shut = 0.0, low = 0.0}
	var q := loc(h.global_position); var a := atan2(-q.x, -q.z); var L := Vector2(q.x, q.z).length(); want.turn = clampf(a * 0.55, -0.5, 0.5)
	match phase:
		COME: _come()
		WAIT:
			_rest(0); _rest(1); want.lean = -0.05
			if t > [1.5, 1.15, 0.85][stage] and h.alive() and not hold: _next(L)
		PALM: _palm(h, q, L)
		SWEEP: _sweep(h, L)
		CLAP: _clap(h, q, L)
		ROCKS: _rocks(h)
		WAVE: _wave()
		BREATH: _breath(h, q, dt)
		CALL: _call(h)
		ERUPT: _erupt(h)
		DOWN: _down_()
		RAGE: _rage()
		CALM: _calm(dt)
	_surges(dt, h); _body(dt)
	if phase in [WAIT, DOWN] and (hp < hp_max * 0.64 and stage == 0 or hp < hp_max * 0.32 and stage == 1):
		stage += 1; G.note.emit("boss_stage", stage); _go2(RAGE)

func _next(L: float) -> void:
	n_atk += 1; var l: Array; var away := L * SC > 17.5; left = 0
	if n_atk <= 4: l = [[PALM, PALM, SWEEP, ROCKS][n_atk - 1]]
	elif away: l = [[ROCKS, WAVE, BREATH], [ROCKS, WAVE, BREATH, CALL], [WAVE, BREATH, CALL, ERUPT]][stage]
	else: l = [[PALM, SWEEP, PALM, WAVE, BREATH], [PALM, CLAP, SWEEP, WAVE, BREATH, CALL], [PALM, CLAP, SWEEP, WAVE, BREATH, ERUPT, CALL]][stage]
	if kids.size() > 1: l = l.filter(func(x): return x != CALL)
	l = l.filter(func(x): return x != get_meta("last", -1)) if l.size() > 1 else l
	var p: int = l.pick_random(); set_meta("last", p); left = [0, 1, 2][stage] if p == PALM else ([0, 1, 2][stage] if p == WAVE else 0)
	who = 1 if loc(G.hero.global_position).x > 0.0 else 0; _go2(p); _snd("hum", Vector3.INF, -3.0)

# ------------------------------------------------------------------ hands
func flat(d: Vector3) -> Basis: d.y = 0; return Basis.looking_at(d.normalized(), Vector3.UP)
func grip(f: Vector3, q: Vector3) -> Basis:
	## fingers along f, palm towards q
	var y := -q.normalized(); var z := -(f - q.normalized() * f.dot(q.normalized())).normalized(); return Basis(y.cross(z), y, z)

func _rest(i: int, k := 3.0) -> void:
	## the hands lean on the rim, fingers drumming
	var h := hands[i]; h.held = false; var d := Vector3(h.s * 0.28, 0, -1.0); _reach(h, Vector3(h.s * 4.7, floor_() + 0.42 + 0.08 * sin(clk * 1.4 + i * 2.0), -5.0), flat(d), k, 0.10 + 0.12 * maxf(sin(clk * 3.0 + i), 0.0))

func _reach(h: Hand, p: Vector3, b: Basis, k := 4.0, curl := 0.15) -> void: h.tp = p; h.tb = b; h.k = k; h.tc = curl

func _slam(p: Vector3, r: float, pw: float, how := "heavy") -> void:
	## p in the world
	p.y = c.y; Fx.blast(p, G.ELEM[1].col, r); Fx.ring(p, G.ELEM[1].col, r * 1.5, 0.7); Fx.dust(p, 3.2); Fx.motes(p + Vector3(0, 0.5, 0), Color("6a6570"), 1, 0.9, 0.16, r, 2.4, "up", false); _snd("slam", p); _snd("quake", p, -5.0); G.rig.shake = maxf(G.rig.shake, 0.55); G.rumble("both", 0.9, 0.22)
	var h := G.hero; var d := h.global_position - p
	if Vector2(d.x, d.z).length() < r and absf(d.y) < 1.7: h.damage(power() * pw, self, how)
	Breakable.sweep(p, r, G.FIRE)

# ------------------------------------------------------------------ what he does
func _come() -> void:
	want.sink = lerpf(11.5, 0.0, smoothstep(0.6, 3.4, t)); now.sink = want.sink; want.shut = 1.0 if t < 3.6 else 0.0; want.hx = 0.25 if t < 3.6 else 0.0; rig.heat = 0.7 + 0.5 * smoothstep(3.4, 4.6, t)
	if fmod(t, 0.16) < 0.03 and t < 3.4: var a := randf() * TAU; Fx.crown(o + Vector3(cos(a), 0.3, sin(a)) * randf_range(2.0, 5.0), G.ELEM[1].col, 1.2, 2.6, 0.8); G.rig.shake = maxf(G.rig.shake, 0.18); _snd("lava", o)
	if _did == 0 and t > 0.2: _did = 1; _snd("quake", o)
	for i in 2:
		var h := hands[i]; var t0 := 2.1 + i * 0.65
		if t < t0: _reach(h, Vector3(h.s * 4.4, floor_() + 5.0 * smoothstep(t0 - 1.1, t0 - 0.2, t) - 3.5 * smoothstep(t0 - 0.9, t0 - 1.4, t), -4.4), flat(Vector3(h.s * 0.28, 0, -1)), 7.0, 0.5)
		else: _rest(i, 16.0)
		if t > t0 + 0.12 and _did == 1 + i: _did += 1; _slam(wor(hands[i].tp + hands[i].tb * Vector3(0, 0, -1.4)), 3.0, 0.0, "")
	if t > 4.3: want.jaw = 1.0; want.lean = 0.22; want.hx = 0.20; want.turn = 0.0
	if t > 4.5 and _did == 3: _did = 4; _roar()
	if t > 6.6: _go2(WAIT)

func _roar() -> void:
	_snd("grandpa"); G.rig.shake = 0.8; G.rumble("both", 0.9, 0.8); Fx.ring(o + Vector3(0, 1.0, 0), G.ELEM[1].col, 17.0, 1.2); Fx.light(head.global_position, HOT, 30.0, 1.2); rig.heat = 1.8

func _palm(h: Hero, q: Vector3, L: float) -> void:
	var hd := hands[who]; _rest(1 - who); var T := 0.62 - 0.10 * stage; var W := 0.80 - 0.06 * stage; var d := Vector3(q.x, 0, q.z).normalized()
	if t < T:
		goal = q + loc(h.global_position + h.velocity * 0.28) - loc(h.global_position); var g := Vector2(goal.x, goal.z); g = g.normalized() * clampf(g.length(), 5.6, 14.5); goal = Vector3(g.x, floor_(), g.y)
		_reach(hd, goal + Vector3(0, 6.4, 0) - d * 1.5, flat(d) * Basis(Vector3.RIGHT, 0.45), 6.5, -0.35); want.lean = 0.10; want.hx = 0.05
	elif _did == 0: _did = 1; Fx.warn(wor(goal), 3.3, W); _snd("whoosh", wor(hd.p))
	elif t < T + W:
		var x := clampf((t - T - W + 0.13) / 0.13, 0.0, 1.0); d = Vector3(goal.x, 0, goal.z).normalized(); _reach(hd, goal + Vector3(0, lerpf(7.2, 0.40, x * x), 0) - d * 1.5, flat(d) * Basis(Vector3.RIGHT, 0.45 * (1.0 - x)), 8.0 if x == 0.0 else 60.0, 0.0); want.lean = 0.12 if x == 0.0 else -0.35; want.bow = 0.0 if x == 0.0 else -0.2
	elif _did == 1: _did = 2; hd.p = hd.tp; hd.b = hd.tb; hd.held = true; _slam(wor(goal), 3.2, 1.1)
	else:
		want.lean = -0.28; want.bow = -0.16; want.hx = 0.2; hd.tc = 0.05 + 0.12 * absf(sin(clk * 9.0)); var hold := 0.45 if left > 0 else 2.7 - 0.3 * stage
		if t > T + W + hold:
			hd.held = false
			if left > 0: left -= 1; who = 1 - who; _go2(PALM); t = 0.12
			else: _go2(WAIT)

func _arc_at(a: float, r: float, y: float) -> Vector3: return Vector3(sin(a) * r, y, -cos(a) * r)

func _sweep(h: Hero, L: float) -> void:
	## one arm wipes the floor: jump over it
	var hd := hands[who]; _rest(1 - who); var s := hd.s; var A := 1.22; var T := 1.25 - 0.1 * stage; var D := 0.85 - 0.08 * stage; var y := floor_() + 0.95
	if t < T:
		far = clampf(L, 7.0, 12.0); _reach(hd, _arc_at(s * A, far - 1.5, y + 0.6), grip(_arc_at(s * A, 1.0, 0.0), Vector3(-s * cos(A), 0, -s * s * sin(A))), 6.0, 0.10); want.roll = -s * 0.10; want.turn = clampf(-s * A * 0.5, -0.6, 0.6); want.lean = -0.10
		if _did == 0 and t > 0.35:
			_did = 1; _snd("rock", wor(hd.p))
			for i in 7: var f := i / 6.0; Fx.warn(wor(_arc_at(s * lerpf(A, -A * 0.85, f), far, floor_())), 2.3, T - t + 0.08 + D * f)
	elif t < T + D:
		var k := smoothstep(0.0, 1.0, (t - T) / D); var a := s * lerpf(A, -A * 0.85, k); var f := _arc_at(a, 1.0, 0.0); _reach(hd, _arc_at(a, far - 1.5, y), grip(f, Vector3(-s * cos(a), 0, -s * sin(a))), 60.0, 0.05); hd.p = hd.tp; hd.b = hd.tb; want.roll = s * 0.14; want.turn = clampf(-a * 0.7, -0.8, 0.8); want.lean = -0.30
		if _did == 1: _did = 2; _snd("swing_big", wor(hd.p), 2.0, 0.6); _snd("quake", wor(hd.p), -6.0)
		_tick -= 0.016
		if _tick <= 0.0: _tick = 0.05; var g := wor(_arc_at(a, far, floor_())); Fx.dust(g, 2.0); Fx.crown(g, G.ELEM[1].col, 0.9, 0.9, 0.5); G.rig.shake = maxf(G.rig.shake, 0.25)
		var e := h.global_position - wor(hd.palm()); e.y = 0
		if _did == 2 and e.length() < 2.5 and h.global_position.y - c.y < 1.15: _did = 3; h.damage(power() * 1.0, self, "heavy")
	else:
		var a := -s * A * 0.85; hd.held = true; _reach(hd, _arc_at(a, far - 1.5, floor_() + 0.42), flat(_arc_at(a, 1.0, 0.0)), 9.0, 0.1); want.turn = clampf(-a * 0.5, -0.6, 0.6); want.lean = -0.18
		if t > T + D + 2.2 - 0.3 * stage: hd.held = false; _go2(WAIT)

func _clap(h: Hero, q: Vector3, L: float) -> void:
	var T := 1.15 - 0.08 * stage
	if t < 0.55: aim = atan2(q.x, -q.z); far = clampf(L, 6.5, 12.5)
	elif _did == 0: _did = 1; Fx.warn(wor(_arc_at(aim, far, floor_())), 3.0, T - 0.55 + 0.14); _snd("rock", wor(_arc_at(aim, far, 1.0)))
	var k := clampf((t - T) / 0.14, 0.0, 1.0); want.lean = -0.12 - 0.2 * k; want.turn = clampf(-aim * 0.6, -0.5, 0.5)
	for hd in hands:
		var a := aim + hd.s * lerpf(0.62, 0.085, k * k); var f := _arc_at(a, 1.0, 0.0); hd.held = k >= 1.0
		_reach(hd, _arc_at(a, far - 1.5, floor_() + 1.15), grip(f, Vector3(-hd.s * cos(a), 0, -hd.s * sin(a))), 7.0 if k == 0.0 else 70.0, 0.0)
	if k >= 1.0 and _did == 1: _did = 2; _slam(wor(_arc_at(aim, far, floor_())), 3.0, 1.15)
	if t > T + 2.7: for hd in hands: hd.held = false
	if t > T + 2.7: _go2(WAIT)

func _rocks(h: Hero) -> void:
	## both hands scoop sleeping fire stones out of the lava
	var N := 4 + 2 * stage; want.lean = 0.10; want.hx = -0.05
	for i in 2:
		var hd := hands[i]; var up := smoothstep(0.75, 1.35, t); var y := lerpf(-2.2, 7.6, up); _reach(hd, Vector3(hd.s * lerpf(3.4, 4.8, up), y, -3.0), grip(Vector3(hd.s * 0.5, 0.25, -1), Vector3(0, lerpf(-1.0, 1.0, up), 0.05)) if t > 0.5 else flat(Vector3.FORWARD), 6.0 if t < 1.35 else 9.0, -0.1)
	if _did == 0 and t > 0.55: _did = 1; _snd("lava", o); Fx.crown(o + Vector3(0, 0.3, 0), G.ELEM[1].col, 3.5, 3.0, 0.9)
	if _did == 1 and t > 0.95: _did = 2; for i in N: var m := Shot.lump(1.15); add_child(m); m.top_level = true; lumps.append(m); m.set_meta("i", i)
	for m in lumps: var i: int = m.get_meta("i"); var hd := hands[i % 2]; m.global_position = wor(hd.palm() + hd.b * Vector3(0, -0.9 - 0.9 * (i / 2), 0) + Vector3(sin(i * 2.4 + clk), 0, cos(i * 2.4 + clk)) * 0.5); m.rotation = Vector3(clk * 1.3 + i, clk + i * 2.0, 0)
	_tick -= get_process_delta_time()
	if t > 1.65 and _tick <= 0.0 and lumps.size():
		_tick = 0.46 - 0.07 * stage; var m: MeshInstance3D = lumps.pop_front(); var from := m.global_position; m.queue_free(); var to := h.global_position + h.velocity * randf_range(0.2, 0.6) + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * (1.0 if randf() < 0.6 else 4.0); to.y = c.y; var T := clampf(from.distance_to(to) / 15.0, 0.9, 1.6); var v := (to - from) / T; v.y += 8.0 * T
		Shot.fire(from, v, {look = "magma", foe = true, dmg = power() * 0.62, el = G.FIRE, by = self, life = T + 0.5, drop = 16.0, radius = 0.6, how = "heavy", boom = 2.5}); Fx.warn(to, 2.5, T); _snd("fireball", from); hands[n_atk % 2].p += Vector3(0, 0.3, -0.8); n_atk += 1
	if t > 1.65 and lumps.is_empty() and _did == 2: _did = 3; t = 2.0
	if _did == 3 and t > 3.0: _go2(WAIT)

func _wave() -> void:
	## both fists on the rim: rings of fire run over the floor
	var T := 1.05 if _did == 0 else 0.0; var k := clampf((t - T + 0.13) / 0.13, 0.0, 1.0)
	if _did == 0:
		want.lean = 0.24 if k == 0.0 else -0.30; want.hx = -0.1
		for hd in hands: _reach(hd, Vector3(hd.s * 2.7, lerpf(9.6, floor_() + 0.45, k * k), lerpf(-3.4, -5.6, k)), flat(Vector3(-hd.s * 0.15, 0, -1)), 7.0 if k == 0.0 else 60.0, 0.9)
		if t > 0.3 and _tick == 0.0: _tick = 1.0; _snd("charge", Vector3.INF, -2.0, 0.8)
		if k >= 1.0:
			_did = 1; _snd("slam", o + fwd() * 7.0); _snd("quake", o, -2.0); G.rig.shake = 0.7; G.rumble("both", 1.0, 0.3); var s := Surge.new(); s.r = 5.6 * SC; s.n = MeshInstance3D.new(); s.n.mesh = Fx._mesh.cup; s.n.material_override = Fx.mat(2, G.ELEM[1].col, 0.42, 1.25, 1, {tile = 30.0, hug = 0.0}); s.n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.n.extra_cull_margin = 2.0; G.main.add_child(s.n); s.n.global_position = Vector3(o.x, c.y - 0.05, o.z); waves.append(s)
			for hd in hands: hd.held = true
	else:
		want.lean = -0.22; for hd in hands: hd.tc = 0.8
		if left > 0 and t > 1.95: left -= 1; for hd in hands: hd.held = false
		if left >= 0 and not hands[0].held: _go2(WAVE); t = 0.45; return
		if t > 1.05 + (2.3 if left <= 0 else 1.0): _go2(WAIT)

func _surges(dt: float, h: Hero) -> void:
	for s in waves.duplicate():
		s.r += 9.5 * dt; var high := 1.15 * clampf((34.0 - s.r) / 8.0, 0.0, 1.0); s.n.scale = Vector3(s.r, maxf(high, 0.01), s.r); s.n.rotate_y(0.15 * dt)
		var d := Vector2(h.global_position.x - o.x, h.global_position.z - o.z).length()
		if not s.hit and absf(d - s.r) < 0.75 and h.global_position.y - c.y < 0.85 and alive(): s.hit = true; h.damage(power() * 0.8, self, "heavy")
		if s.r > 34.0: s.n.queue_free(); waves.erase(s)

func mouth() -> Vector3: return wor(rig.sk.get_bone_global_pose(rig.id.Head) * Vector3(0, 0.62, -1.35))

func _breath(h: Hero, q: Vector3, dt: float) -> void:
	_rest(0); _rest(1); var T := 1.55 - 0.12 * stage; var D := 2.5
	if t < T:
		want.lean = 0.26; want.hx = 0.12; want.jaw = clampf(t * 1.4, 0.0, 1.0); rig.heat = 1.0 + 1.3 * t / T; aim = atan2(q.x, -q.z)
		if fmod(t, 0.08) < dt: Fx.motes(mouth() + Vector3(0, 0, 0), HOT, 1, 0.4, 0.14, 2.6, 0.0)
		if _did == 0 and t > 0.3: _did = 1; _snd("charge", Vector3.INF, 2.0, 0.7); who = 1 if aim > 0.0 else 0
	elif t < T + D:
		if _did == 1: _did = 2; _snd("breath", Vector3.INF, 2.0, 0.85); far = clampf(Vector2(q.x, q.z).length(), 7.0, 20.0)
		var k := (t - T) / D; var s := -1.0 if who == 0 else 1.0; aim = lerp_angle(aim, atan2(q.x, -q.z), 1.0 - exp(-0.55 * dt)); far = lerpf(far, clampf(Vector2(q.x, q.z).length(), 7.0, 20.0), 1.0 - exp(-0.8 * dt)); var a := aim + s * lerpf(0.85, -0.85, smoothstep(0.0, 1.0, k)); var g := wor(_arc_at(a, far, floor_() + 0.05)); var m := mouth()
		want.lean = -0.10; want.bow = -0.12; want.jaw = 1.0; want.hy = clampf(-a * 0.55, -0.7, 0.7); want.turn = clampf(-a * 0.45, -0.5, 0.5); want.hx = clampf(-0.5 + far * 0.018, -0.5, 0.0); rig.heat = 2.2; _fire(m, g, minf(k * 8.0, 1.0) * minf((1.0 - k) * 8.0, 1.0))
		_tick -= dt
		if _tick <= 0.0:
			_tick = 0.10; n_atk += 1; Fx.crown(g, G.ELEM[1].col, 1.5, 1.7, 0.6); Fx.motes(g + Vector3(0, 0.4, 0), HOT, 1, 0.7, 0.10, 2.2, -0.2, "up"); var e := Geometry3D.get_closest_point_to_segment(h.chest(), m, g)
			if e.distance_to(h.chest()) < 1.15 or Vector2(g.x - h.global_position.x, g.z - h.global_position.z).length() < 1.7 and h.global_position.y - g.y < 1.0: h.damage(power() * 0.6, self, "")
			if n_atk % 3 == 0: Zone.make(self, g, 1.7, 3.2 + stage, 0.5, 0.0, G.FIRE, "fire", power() * 0.20)
	else:
		beam.visible = false; rig.heat = 0.75; want.lean = -0.25; want.bow = -0.20; want.hx = -0.15; want.jaw = 0.45 + 0.25 * sin(clk * 5.0); want.low = 0.4; want.shut = 0.35
		for hd in hands: hd.held = true
		if t > T + D + 2.4: for hd in hands: hd.held = false
		if t > T + D + 2.4: rig.heat = 1.0; _go2(WAIT)

func _fire(a: Vector3, b: Vector3, k: float) -> void:
	beam.visible = true; var L := a.distance_to(b); beam.global_transform = Transform3D(Basis.looking_at((b - a) / L, Vector3.UP) * Basis.from_scale(Vector3(8.0 * k + 0.4, 8.0 * k + 0.4, L)), a); Fx.light(b, HOT, 12.0, 0.2)

func _call(h: Hero) -> void:
	## he coughs up fire stones
	_rest(0); _rest(1); want.jaw = 1.0 if t > 0.45 and t < 1.9 else 0.2; want.lean = 0.22 if t < 0.8 else -0.14
	if _did == 0 and t > 0.3: _did = 1; _snd("lava"); _snd("grandpa", Vector3.INF, -6.0, 1.15)
	if _did >= 1 and _did <= 2 + stage and t > 0.55 + _did * 0.28:
		_did += 1; var a := randf() * TAU; var to := h.global_position + Vector3(cos(a), 0, sin(a)) * randf_range(5.0, 7.5); var off := to - c; off.y = 0; to = c + off.limit_length(22.0)
		if Vector2(to.x - o.x, to.z - o.z).length() < 9.0 * SC: to = o + (to - o).normalized() * 9.5 * SC
		to.y = c.y; var b: Boulder = Foe.spawn("buldol", G.FIRE, lvl, mouth(), 0.0); b.toss(mouth(), to); kids.append(b); _snd("fireball"); Fx.motes(mouth(), HOT, 1, 0.5, 0.12, 2.0, 0.4)
	if t > 2.9: _go2(WAIT)

func _erupt(h: Hero) -> void:
	## arms in the fire to the elbow: it breaks out of the ground elsewhere
	want.lean = -0.16; want.hx = 0.10; rig.heat = 1.5 + 0.4 * sin(clk * 9.0); G.rig.shake = maxf(G.rig.shake, 0.10)
	for hd in hands: _reach(hd, Vector3(hd.s * 4.0, -2.4, -3.4), flat(Vector3.FORWARD) * Basis(Vector3.RIGHT, -1.0), 7.0, 0.3)
	_tick -= get_process_delta_time()
	if t > 0.7 and _tick <= 0.0 and _did < 4 + stage:
		_did += 1; _tick = 0.78 - 0.08 * stage; var p := h.global_position; var v := h.velocity * 0.7; geyser(Vector3(p.x + v.x, c.y, p.z + v.z))
		for i in 1 + stage: var a := randf() * TAU; var g := p + Vector3(cos(a), 0, sin(a)) * randf_range(3.6, 8.0); g.y = c.y; if Vector2(g.x - c.x, g.z - c.z).length() < 25.0: geyser(g)
	if _did >= 4 + stage and t > 0.7 + (5 + stage) * 0.72: rig.heat = 1.0; _go2(WAIT)

func geyser(p: Vector3) -> void:
	Fx.warn(p, 2.3, 1.05)
	_after(1.05, func():
		Fx.crown(p, G.ELEM[1].col, 1.5, 5.2, 1.0); Fx.crown(p, G.ELEM[1].col, 2.3, 1.6, 0.8); Fx.spray(p, G.ELEM[1].col, 3.0); Fx.light(p + Vector3(0, 2, 0), HOT, 9.0, 0.5); _snd("geyser", p, -3.0); G.rig.shake = maxf(G.rig.shake, 0.25)
		var d := G.hero.global_position - p
		if Vector2(d.x, d.z).length() < 2.2 and absf(d.y) < 4.0: G.hero.damage(power() * 0.75, self, "heavy"))

func _down_() -> void:
	## he sinks forward: chin on the rim, the time to climb on and strike
	var k := smoothstep(0.0, 0.55, t); var up := smoothstep(0.0, 0.8, t - 7.4); var x := k * (1.0 - up); want.lean = -0.55 * x; want.bow = -0.52 * x; want.sink = 2.55 * x; want.push = 1.9 * x; want.hx = 0.62 * x; want.turn = 0.0; want.shut = 0.45 * x; want.low = 0.35 * x; want.jaw = 0.25 + 0.15 * sin(clk * 4.0); want.brow = -0.5; rig.heat = 0.55
	for hd in hands: hd.held = x > 0.9; _reach(hd, Vector3(hd.s * 4.9, floor_() + 0.40, -5.4), flat(Vector3(hd.s * 0.5, 0, -1)), 9.0, 0.1 + 0.1 * sin(clk * 3.0))
	if _did == 0 and t > 0.5: _did = 1; var p := o + fwd() * 7.0; Fx.dust(p + Vector3(0, 0.4, 0), 4.0); Fx.ring(Vector3(p.x, c.y, p.z), Color("ffd98a"), 7.0, 0.7); _snd("slam", p); _snd("quake", p, -3.0); G.rig.shake = 0.7; G.rumble("both", 1.0, 0.3)
	if _did == 1 and (_lost > hp_max * 0.17 and t > 3.0 or stage < 2 and hp < hp_max * [0.64, 0.32, 0.0][stage] and t > 2.0): t = maxf(t, 7.4)
	if t > 7.9 and _did == 1:
		_did = 2; rig.heat = 1.0; _snd("grandpa", Vector3.INF, -4.0, 1.1); Fx.ring(Vector3(o.x, c.y, o.z), G.ELEM[1].col, 13.0, 0.7); var d := G.hero.global_position - o; d.y = 0
		if d.length() < 11.5 and G.hero.global_position.y - c.y < 2.0: G.hero.velocity = d.normalized() * 13.0 + Vector3(0, 5.0, 0)
	if t > 8.4: poise = info.poise * (1.0 + 0.25 * stage); _go2(WAIT)

func _rage() -> void:
	## more fire than one body can hold
	want.lean = 0.28 if t > 0.5 else -0.2; want.jaw = 1.0 if t > 0.5 else 0.0; want.hx = 0.2; rig.heat = 1.0 + 1.2 * smoothstep(0.3, 0.9, t); want.brow = 1.0
	for hd in hands: hd.held = false; _reach(hd, Vector3(hd.s * 6.2, 7.5, -2.5), grip(Vector3(hd.s * 0.6, 1.0, -0.3), Vector3(-hd.s * 0.3, 0, -1)), 5.0, -0.2)
	if _did == 0 and t > 0.55: _did = 1; _roar(); for i in 10: var a := i * TAU / 10.0; Fx.crown(o + Vector3(cos(a), 0.2, sin(a)) * 5.8, G.ELEM[1].col, 1.3, 2.4, 1.0)
	if t > 2.7: rig.heat = 1.0 + 0.15 * stage; _go2(ERUPT if stage > 1 else CALL)

func _calm(dt: float) -> void:
	## the fire is out. An old man of stone, awake again
	rig.heat = move_toward(rig.heat, 0.0, dt * 0.45); want.brow = -0.35; want.shut = 0.18 if t < 1.6 or t > 3.4 else 1.0; soft = soft or t > 2.4; want.low = 0.16; want.hx = lerpf(-0.16, 0.34, near); want.lean = -0.07 - 0.34 * near; want.bow = -0.30 * near; want.sink = 1.3 * near; want.push = 1.2 * near; want.turn *= 0.7 * (1.0 - near)
	for i in 2: _rest(i, 2.2); hands[i].tc = 0.12
	if lap != Vector3.INF:
		var q := loc(lap); var h := hands[1 if q.x > 0.0 else 0]; var f := Vector3(-h.s * 0.45, 0, -1.0).normalized(); _reach(h, q - f * 1.5, grip(f, Vector3(0, 1, 0)), 2.6, 0.22)

# ------------------------------------------------------------------ the body follows
func _body(dt: float) -> void:
	var k := 1.0 - exp(-(4.5 if phase not in [PALM, SWEEP, WAVE, CLAP, DOWN] else 8.0) * dt) if dt > 0.0 else 1.0
	for q: String in want: now[q] = lerpf(now[q], want[q], k if q not in ["jaw", "shut", "low"] else 1.0 - exp(-9.0 * dt) if dt > 0.0 else 1.0)
	var r := rig; var br := sin(clk * 1.25); r.to("Trunk", Vector3(now.lean, now.turn * 0.45, now.roll)); r.shift("Trunk", Vector3(0.05 * sin(clk * 0.6), 0.05 * br - now.sink, -now.push)); r.to("Chest", Vector3(now.bow + 0.025 * sin(clk * 1.25 + 0.6), now.turn * 0.35, now.roll * 0.6))
	# the eyes find the hero, the head comes after
	var look := eyes if eyes != Vector3.INF else G.hero.chest() if G.hero else c; var hp_ := r.sk.get_bone_global_pose(r.id.Chest) * Vector3(0, 4.1, -1.0); var d := loc(look) - hp_; var yaw := clampf(atan2(-d.x, -d.z) - now.turn * 0.8, -1.0, 1.0); var pit := clampf(atan2(d.y, Vector2(d.x, d.z).length()) - now.lean - now.bow, -0.9, 0.5)
	var hx: float = now.hx + pit * 0.35; var hy: float = now.hy + yaw * 0.5; r.to("Head", Vector3(hx + 0.02 * sin(clk * 1.25 + 1.2), hy, 0.03 * sin(clk * 0.7)), k)
	say = maxf(say - dt, 0.0); var jaw: float = maxf(now.jaw, 0.25 + 0.25 * sin(clk * 13.0) if say > 0.0 else 0.0); r.to("Jaw", Vector3(-0.40 * jaw, 0, 0)); r.shift("Jaw", Vector3(0, -0.10 * jaw, 0))
	if phase == RAGE or phase == COME or fmod(clk, 4.3) > 0.16: pass
	else: now.shut = maxf(now.shut, 0.95)
	for s: String in ["L", "R"]:
		var g := -1.0 if s == "L" else 1.0; r.size("Eye" + s, Vector3.ONE * (0.01 if soft else 1.0)); r.size("Calm" + s, Vector3.ONE * (1.0 if soft else 0.01)); r.to("Calm" + s, Vector3(clampf(pit - hx, -0.3, 0.3), clampf(yaw - hy, -0.35, 0.35), 0), 0.4); r.to("Eye" + s, Vector3(clampf(pit - hx, -0.35, 0.35), clampf(yaw - hy + now.turn * 0.0, -0.45, 0.45), 0), 0.4); r.to("Lid" + s, Vector3(-0.95 * now.shut - 0.12 * maxf(now.brow, 0.0), 0, g * 0.10 * now.brow)); r.to("Low" + s, Vector3(0.95 * now.low, 0, 0)); r.to("Brow" + s, Vector3(0, 0, g * 0.26 * now.brow)); r.shift("Brow" + s, Vector3(0, -0.10 * now.brow - 0.18 * now.shut, 0))
	r.to("Tree0", Vector3(0.05 * sin(clk * 1.9), 0, 0.05 * sin(clk * 1.5))); r.to("Tree1", Vector3(0.05 * sin(clk * 1.7 + 1.0), 0, 0.06 * sin(clk * 1.3 + 2.0)))
	var chest := r.sk.get_bone_global_pose(r.id.Chest)
	for i in 2:
		var h := hands[i]; var f := 1.0 - exp(-h.k * dt) if dt > 0.0 else 1.0; h.p = h.p.lerp(h.tp, f); h.b = Basis(h.b.get_rotation_quaternion().slerp(h.tb.orthonormalized().get_rotation_quaternion(), f)); h.curl = lerpf(h.curl, h.tc, 1.0 - exp(-10.0 * dt)); _arm(h, chest, "L" if h.s < 0.0 else "R")
		var q := wor(h.palm()); h.part.global_transform = Transform3D(Basis(Vector3.UP, rig.rotation.y + h.b.get_euler().y), Vector3(q.x, q.y - 0.45, q.z)); h.part.hidden = q.y > c.y + 2.6 or q.y < c.y - 0.6 or not h.part.alive(); h.part.collision_layer = 16 if h.held and q.y < c.y + 1.6 else 0
	var hd := r.sk.get_bone_global_pose(r.id.Head); var hc := wor(hd * Vector3(0, 1.4, -0.25)); head.global_position = hc - Vector3(0, head.tall * 0.5, 0); head.hidden = not head.alive(); head.radius = 2.5 if phase == DOWN else 1.6
	r.glow(dt); global_position = o

func _arm(h: Hand, chest: Transform3D, s: String) -> void:
	## rocks on a string of fire, from the shoulder over the elbow to the wrist
	var a := chest * Vector3(h.s * 2.35, 1.20, -0.05); var w := h.p + h.b * Vector3(0, 0.06, 0.30); var L := a.distance_to(w); var k := clampf(L * 0.36, 1.2, 4.6)
	var p1 := a + Vector3(h.s * 1.0, 0.55, -0.35).normalized() * k; var p2 := w + (h.b * Vector3(0, 0.50, 1.0)).normalized() * k; var P := PackedVector3Array(); var C := PackedFloat32Array([0.0])
	for i in 17: P.append(a.bezier_interpolate(p1, p2, w, i / 16.0)); if i > 0: C.append(C[i - 1] + P[i].distance_to(P[i - 1]))
	var all := C[16]; var at := func(f: float) -> Array:
		var x := f * all; var i := 1
		while i < 16 and C[i] < x: i += 1
		var u := clampf((x - C[i - 1]) / maxf(C[i] - C[i - 1], 0.001), 0.0, 1.0); return [P[i - 1].lerp(P[i], u), (P[mini(i + 1, 16)] - P[maxi(i - 2, 0)]).normalized()]
	var z := clampf(all / 7.6, 0.62, 1.55); var fat := clampf(1.34 - 0.12 * z, 1.02, 1.26)
	for i in 4: var q: Array = at.call([0.125, 0.375, 0.625, 0.875][i]); _bone("Arm%s%d" % [s, i], q[0], q[1], Vector3(fat, fat, z))
	for i in 5: var q: Array = at.call([0.02, 0.25, 0.50, 0.75, 0.985][i]); _bone("Hot%s%d" % [s, i], q[0], q[1], Vector3([1.45, 1.35, 1.25, 1.15, 1.0][i], [1.45, 1.35, 1.25, 1.15, 1.0][i], maxf(z * 1.15, 1.0)))
	rig.sk.set_bone_pose(rig.id["Hand" + s], Transform3D(h.b.scaled(Vector3.ONE * 1.14), h.p)); rig.to("Fing" + s, Vector3(-1.15 * h.curl, 0, 0)); rig.to("Thumb" + s, Vector3(-0.7 * h.curl, h.s * 0.5 * h.curl, 0))

func _bone(n: String, p: Vector3, d: Vector3, s: Vector3) -> void:
	rig.sk.set_bone_pose(rig.id[n], Transform3D(Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.96 else Vector3.FORWARD) * Basis.from_scale(s), p))

func _look(_dt: float) -> void: pass

# ------------------------------------------------------------------ being hit
func weak(p: Part) -> float:
	if p.what == "head": return 1.55 if phase == DOWN else 0.7
	for h in hands: if h.part == p: return 1.0 if h.held else 0.75
	return 1.0

func struck(d: float, p: Part, how: String, e: int) -> void:
	if not alive() or phase in [COME, RAGE]: return
	hp -= d; _mats("flash_col", Color(1, 1, 1, 0.35)); _fl = 0.35
	if phase == DOWN: _lost += d
	elif p.what == "hand": jolt((1.0 if how == "" else 2.4) * (1.7 if e == G.WATER else 1.0))
	else: jolt(0.35)
	if hp <= 0.0 and alive(): hp = 0.0; _beaten()

func take(d: float, _h: Node3D, how: String, e: int) -> void: struck(d, head, how, e)

func jolt(k: float) -> void:
	if phase in [DOWN, RAGE, COME, CALM]: return
	poise -= k
	if poise > 0.0: return
	beam.visible = false; _later.clear(); _lost = 0.0
	for m in lumps: m.queue_free()
	lumps.clear(); _go2(DOWN); _snd("grandpa", Vector3.INF, -3.0, 0.9); Fx.number(head.global_position + Vector3(0, 3.0, 0), 0, Color("ffe08a"), 2.0, "무너짐!"); G.rumble("both", 0.8, 0.25)

func crack(k: float) -> void: jolt(k)
func drag(_d: Vector3) -> void: pass
func status(k: String, sec: float) -> void:
	if k in ["root", "stun"]: return
	super(k, sec)
func burn(_a: float, _b: float, _c: Color) -> void: pass          # he is fire himself

func _beaten() -> void:
	beam.visible = false; set_aura(-1, 0.0); st.clear(); _later.clear(); _go2(CALM)
	for m in lumps: m.queue_free()
	lumps.clear()
	for s in waves: s.n.queue_free()
	waves.clear()
	for b in kids: if is_instance_valid(b) and b.alive(): b.cool(); b.cold = 999.0
	G.main.slow(0.25, 1.2); _snd("grandpa"); Fx.motes(head.global_position + Vector3(0, 2, 0), Color(0.92, 0.95, 1.0, 0.8), 3, 2.0, 0.6, 4.0, -1.0, "up", false); G.main.reward(self); G.note.emit("kill", "harubang")
	if done.is_valid(): done.call()

func still() -> void:
	## for scenes: calm from the first picture on
	_go2(CALM); t = 9.0; soft = true; rig.heat = 0.0; rig._heat = 0.0; now.sink = 0.0
	for i in 60: clk += 0.05; want = now.duplicate(); want.merge({turn = 0.0, roll = 0.0, sink = 0.0, push = 0.0, jaw = 0.0, bow = 0.0, hy = 0.0}, true); _calm(0.05); _body(0.05)

func seat() -> Vector3: var h := hands[1 if loc(lap).x > 0.0 else 0]; return wor(h.palm() + h.b * Vector3(0, -0.34, 0))         # where somebody small can stand on that palm

func remove() -> void:
	for h in hands: G.foes.erase(h.part); h.part.queue_free()
	G.foes.erase(head); head.queue_free()
	for s in waves: s.n.queue_free()
	for b in kids: if is_instance_valid(b): b.remove()
	super()
