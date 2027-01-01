class_name Boulder extends Foe
## 불돌. Sleeps as a rock, wakes when somebody comes near, rolls after them and bursts. Struck hard it rolls where it was sent, water puts it out.
const BOOM := 3.1
const FUSE := 1.15
var rig: StoneRig
var cold := 0.0                  # seconds until it glows again
var fuse := -1.0
var run := Vector3.ZERO
var sent := 0.0                  # rolls because it was struck: bursts on whatever it meets
var air := false                 # thrown by the boss, on its way down
var _up := 0.0

func setup() -> void: super(); rig = beast

func _idle() -> String: return ""

func tick(dt: float) -> void:
	var h := G.hero; var d := h.global_position - global_position; _far = d.length(); _effects(dt)
	if state == DEAD: _dying(dt); return
	if _far > 80.0 and not air: return
	t += dt; var flat := Vector3(d.x, 0, d.z); var L := flat.length(); var still: bool = st.has("frost") or st.has("stone") or st.has("stun") or st.has("root")
	if st.has("frost") and cold <= 0.0: cool()
	if cold > 0.0:
		cold -= dt; rig.heat = 0.0 if cold > 1.2 else 1.0 - cold / 1.2
		if cold <= 0.0: cold = 0.0; rig.heat = 1.0; _go(CHASE); Fx.crown(global_position, G.ELEM[1].col, 0.7, 1.0); Sfx.play("ignite", global_position, -6.0)
	sent = maxf(sent - dt, 0.0)
	if air:
		velocity.y -= 16.0 * dt; velocity.x = run.x; velocity.z = run.z; move_and_slide(); rig.tick(6.0, dt); _look(dt)
		if is_on_floor() and velocity.y <= 0.0: air = false; home = global_position; run *= 0.4; _go(CHASE); Fx.dust(global_position, 1.4); Sfx.play("land", global_position)
		if t > 6.0: remove()
		return
	var want := Vector3.ZERO; var hold := 5.0
	if fuse >= 0.0:
		if not (st.has("frost") or st.has("stone")): fuse += dt
		rig.swell = clampf(fuse / FUSE, 0.0, 1.0); rig.heat = 1.0 + 0.9 * rig.swell * (0.6 + 0.4 * sin(fuse * 30.0)); want = run * 0.4; hold = 3.0
		if fuse >= FUSE: burst(); return
	elif cold > 0.0 or still: rig.sleep = move_toward(rig.sleep, 1.0, dt * 2.0)
	else:
		match state:
			IDLE:
				rig.sleep = move_toward(rig.sleep, 1.0, dt)
				if _sees(h, L) and L < 10.0: _go(NOTICE); rig.sleep = 0.0; rig._hop = 1.0; Fx.number(mid() + Vector3(0, 0.6, 0), 0, Color("ffd257"), 1.1, "!"); Sfx.play("notice_buldol", global_position); _turn(flat, 99.0, 1.0); if camp: camp.alarm()
			NOTICE: rig.sleep = 0.0; _turn(flat, 9.0, dt); if t > 0.7: _go(CHASE); Sfx.play("wind_buldol", global_position)
			CHASE:
				rig.sleep = 0.0; want = flat.normalized() * info.spd * (0.5 if st.has("mire") else 1.0); hold = 1.5              # heavy: it cannot turn on the spot
				if not h.alive() or global_position.distance_to(home) > 30.0: _go(HOME)
				elif L < 1.9 and absf(d.y) < 1.8 or t > 6.0: light_()
			HOME:
				want = (home - global_position) * Vector3(1, 0, 1); want = want.limit_length(4.0); hold = 3.0; if want.length() < 1.0 or t > 8.0: _go(IDLE)
			_: if t > 0.4: _go(CHASE)
	if sent > 0.0: want = run; hold = 0.1
	run = run.lerp(want, 1.0 - exp(-hold * dt)); var was := run
	if run.length() > 0.6: _face(atan2(-run.x, -run.z)); if fmod(t, 0.16) < dt: Fx.dust(global_position - run.normalized() * 0.4, 0.6)
	_move(run, dt)
	if is_on_wall() and was.length() > 3.0:
		if sent > 0.0 and cold <= 0.0: burst(); return
		run = was.bounce(get_wall_normal()) * Vector3(0.45, 0, 0.45); Sfx.play("rock", global_position, -6.0)
	if sent > 0.0:
		for e: Foe in Hit.near(global_position, radius + 0.35):
			if e == self or e is Boulder and e.fuse >= 0.0: continue
			if cold > 0.0: Hit.flat(h, e, h.atk() * 1.2, Color.WHITE, "push"); _die(); return
			burst(); return

func light_(quick := false) -> void:
	if fuse >= 0.0 or cold > 0.0: return
	fuse = FUSE * 0.35 if quick else 0.0; Fx.warn(global_position + run * 0.25, BOOM, FUSE - fuse); Sfx.play("charge", global_position, -4.0, 1.5)

func _die() -> void:
	if cold > 0.0: G.note.emit("ember", self)
	super()

func cool() -> void:
	if cold > 0.0: cold = 12.0; return
	cold = 12.0; fuse = -1.0; rig.swell = 0.0; run *= 0.3; _go(REST); Fx.motes(mid(), Color(0.92, 0.95, 1.0, 0.8), 3, 1.1, 0.34, 1.0, -1.1, "up", false); Fx.number(mid() + Vector3(0, 0.6, 0), 0, Color("bfe6ff"), 1.0, "식음"); Sfx.play("cool", global_position); G.note.emit("cooled", self)

func burst() -> void:
	var p := global_position; var h := G.hero; var c: Color = G.ELEM[1].col
	_go(DEAD); hp = 0.0; beast.visible = false; if bar: bar.visible = false
	Fx.blast(p, c, BOOM); Fx.ring(p, c, BOOM * 1.25, 0.6); Fx.dust(p, 2.2); Fx.motes(p + Vector3(0, 0.6, 0), Color("5b5560"), 1, 0.9, 0.16, 3.0, 2.4, "up", false); Sfx.play("burst_fire", p, -3.0); G.rig.shake = maxf(G.rig.shake, 0.35); G.rumble("both", 0.7, 0.15)
	var d := h.global_position - p
	if Vector2(d.x, d.z).length() < BOOM and absf(d.y) < 2.2: h.damage(power(), self, "heavy")
	for e: Foe in Hit.near(p, BOOM + 0.4):
		if e == self: continue
		if e is Harubang.Part: e.boss_.jolt(5.0)
		if e is Boulder: e.hp = minf(e.hp, 1.0); e.light_(true)
		else: Hit.flat(h, e, h.atk() * 2.6, c, "push")
	Breakable.sweep(p, BOOM, G.FIRE); G.main.reward(self); G.note.emit("kill", kind); if camp: camp.fallen(self)
	G.foes.erase(self); queue_free()

func ward(_h: Node3D, _how: String, e: int) -> float: return 2.2 if cold > 0.0 or e == G.WATER else 1.0

func take(d: float, h: Node3D, how: String, e: int) -> void:
	if state == DEAD: return
	hp -= d; _bar_t = 6.0; _mats("flash_col", Color(1, 1, 1, 0.75)); _fl = 0.75
	if e == G.WATER: cool()
	var v := global_position - h.global_position; v.y = 0; v = v.normalized() if v.length() > 0.05 else -fwd()
	run = v * ({"": 4.5, "down": 3.0}.get(how, 12.0) as float); sent = 0.25 if how == "" else 0.9; rig.sleep = 0.0
	if state in [IDLE, HOME]: _go(CHASE); if camp: camp.alarm()
	if hp > 0.0: return
	hp = 1.0
	if cold > 0.0: _die(); Fx.motes(mid(), Color("6a6570"), 1, 0.8, 0.15, 2.0, 2.4, "up", false); Sfx.play("break", global_position)
	else: light_(true)

func burn(_dps: float, _sec: float, _c: Color) -> void: light_()
func crack(_k: float) -> void: pass
func drag(d: Vector3) -> void: global_position += d

func toss(from: Vector3, to: Vector3, sec := 1.1) -> void:
	## thrown out of the fire: lands at the given place
	global_position = from; home = to; air = true; t = 0.0; var v := (to - from) / sec; run = Vector3(v.x, 0, v.z); velocity = Vector3(v.x, v.y + 8.0 * sec, v.z); rig.sleep = 0.0
