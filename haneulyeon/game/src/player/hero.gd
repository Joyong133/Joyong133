class_name Hero extends CharacterBody3D
## The character the player moves: walking, climbing, gliding, swimming and fighting. All companions share this body.

enum {GROUND, AIR, GLIDE, CLIMB, SWIM, DASH, ATTACK, HURT, DEAD, MANTLE, BUSY, SLED}
const NAMES := ["ground", "air", "glide", "climb", "swim", "dash", "attack", "hurt", "dead", "mantle", "busy", "sled"]
const WALK := 1.9
const RUN := 4.7
const SPRINT := 7.4
const GRAV := 16.0

signal swapped(n: String)
signal hurt_by(d: float)

var state := AIR
var team: Array[String] = []
var cur := ""
var models := {}
var model: CharModel
var hp := {}
var energy := {}
var cd := {}
var bcd := {}
var stam := 100.0
var stam_max := 100.0
var shield := 0.0
var shield_t := 0.0
var face := 0.0                   # heading of the body, yaw
var safe_pos := Vector3.ZERO
var ground_n := Vector3.UP
var target: Node3D                # locked or assisted enemy
var locked := false
var item: Item                    # thing in reach
var wind := 0.0                   # strength of the updraft here
var _t := 0.0                     # time in the current state
var _air := 0.0
var _kb := 0.0                    # wish to open the kite
var _top := 0.0
var _rest := 0.0
var _hold := 0.0                  # attack button held
var _buf := ""
var _buf_t := 0.0
var _mv := {}
var _mt := 0.0
var _hits := 0
var _fxs := 0
var _step := 0
var _step_t := 0.0
var _cn := Vector3.ZERO           # wall normal while climbing
var _push := 0.0
var _hang := 0.0
var _m0 := Vector3.ZERO
var _m1 := Vector3.ZERO
var _inv := 0.0                   # invulnerable
var _armed := 0.0
var _swap := 0.0
var _regen := 0.0
var _dashes := 0.0
var _foot := 0.0
var _aim := false
var kite: MeshInstance3D
var _q := PhysicsRayQueryParameters3D.new()
var _tail: Array = []
var buffs := {}                   # name -> [seconds, value]
var _slope := 0.0
var _inside := false              # first person
var _flip := false                # weapon turned round in the fist
var _lift := 0.0                  # raises the model to the surface while it swims flat

func _ready() -> void:
	collision_layer = 2; collision_mask = 1 | 16
	var cs := CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = 0.30; c.height = 1.62; cs.shape = c; cs.position.y = 0.81; add_child(cs)
	floor_max_angle = deg_to_rad(52); floor_snap_length = 0.42; safe_margin = 0.02; max_slides = 4
	_q.collision_mask = 1; _q.exclude = [get_rid()]
	kite = CharModel.weapon("kite"); kite.visible = false; add_child(kite)

func set_team(l: Array) -> void:
	team.assign(l)
	for n: String in team:
		if not hp.has(n): hp[n] = max_hp(n); energy[n] = 0.0; cd[n] = 0.0; bcd[n] = 0.0
	if not cur in team: swap(team[0], true)

func max_hp(n := cur) -> float: return Roster.hp(n, G.st.lvl) * (1.0 + 0.06 * G.st.get("vigor", 0))
static func breath() -> float: return 100.0 + 12.0 * G.st.get("breath", 0)
func info() -> Dictionary: return Roster.WHO[cur]
func alive() -> bool: return state != DEAD

func _model(n: String) -> CharModel:
	if not models.has(n):
		var m := CharModel.make(n); m.scale = Vector3.ONE * Roster.WHO[n].scale; m.visible = false; add_child(m); models[n] = m
		Gear.dress(m, n); _hollow(m)
	return models[n]

func swap(n: String, quiet := false) -> bool:
	if n == cur or not n in team or (not quiet and (_swap > 0.0 or state in [DEAD, HURT, MANTLE, BUSY])): return false
	if hp[n] <= 0.0: return false
	var old := model
	if state == ATTACK:                                       # leave the move while it still belongs to the one who made it
		if is_instance_valid(Shot.out): Shot.out.end()
		_state(GROUND if is_on_floor() else AIR); _mv = {}; _air = 0.0
	model = _model(n); cur = n; model.visible = true; model.process_mode = Node.PROCESS_MODE_INHERIT
	if old: old.visible = false; old.process_mode = Node.PROCESS_MODE_DISABLED
	if state == DASH: _state(GROUND if is_on_floor() else AIR)
	_step = 0; _buf = ""; _swap = 0.8; _aim = false; _pose()
	model.play("idle_fight" if state == GROUND else "air", 0.0)
	Gear.draw(model, _armed > 0.0); _bare()
	if not quiet:
		Fx.swap(global_position, G.ELEM[info().el].col); Sfx.play("swap", global_position); model.flash(G.ELEM[info().el].col)
	swapped.emit(n)
	return true

func teleport(p: Vector3, y: float) -> void:
	if _under(p): p.y = G.world.water(p.x, p.z) - 1.26          # afloat, never on the bed of the lake
	global_position = p + Vector3(0, 0.05, 0); velocity = Vector3.ZERO; face = y; safe_pos = p; _state(GROUND); kite.visible = false; _top = p.y; _pose(); reset_physics_interpolation()

func first_person(yes: bool) -> void:
	_inside = yes
	for n in models: _hollow(models[n])
	_bare()

func _bare() -> void:
	## seen from inside, a weapon would swing right before the eyes while the hands swim or climb
	if model: for w: Node3D in model.held.values(): w.visible = not (_inside and state in [SWIM, CLIMB, MANTLE])

func _hollow(k: CharModel) -> void:
	## seen from inside: the head disappears, arms and weapon stay but give way right before the eyes
	k.skel.set_bone_pose_scale(k.skel.find_bone("Head"), Vector3.ONE * (0.001 if _inside else 1.0)); k.clear_near(0.30 if _inside else 0.0)
	if k.face: k.face.visible = not _inside

func fwd() -> Vector3: return Vector3(-sin(face), 0, -cos(face))
func chest() -> Vector3: return global_position + Vector3(0, 1.15, 0)
func _pose() -> void: if model: model.rotation = Vector3(0, face, 0)

func _state(s: int) -> void:
	if s != state: _t = 0.0
	if state in [GLIDE, SLED] and s != state: kite.visible = false
	if state == ATTACK and s != ATTACK and model:
		if not model.visible: model.visible = true                # came up again, whatever ended the dive
		if _flip: _flip = false; Gear.turn(model, false)
	if s in [GROUND, SWIM, CLIMB, GLIDE, SLED]: _top = global_position.y
	state = s; _bare()

func _wish() -> Vector3:
	var f := G.rig.flat(); var r := Vector3(-f.z, 0, f.x)
	return (f * G.ctl.move.y + r * G.ctl.move.x).limit_length(1.0)

func _turn(d: Vector3, k: float, dt: float) -> void:
	if d.length_squared() > 0.001: face = lerp_angle(face, atan2(-d.x, -d.z), 1.0 - exp(-k * dt))

func ray(a: Vector3, b: Vector3) -> Dictionary:
	_q.from = a; _q.to = b
	return get_world_3d().direct_space_state.intersect_ray(_q)

func spend(x: float) -> bool:
	if stam <= 0.0: return false
	stam = maxf(stam - x, 0.0); _rest = 1.0
	return true

# ------------------------------------------------------------------ frame
func tick(dt: float) -> void:
	_t += dt; _inv -= dt; _swap -= dt; _step_t -= dt; _rest -= dt; _dashes = maxf(_dashes - dt, 0.0)
	if _buf_t > 0.0:
		_buf_t -= dt
		if _buf_t <= 0.0: _buf = ""
	for n in team: cd[n] = maxf(cd[n] - dt, 0.0); bcd[n] = maxf(bcd[n] - dt, 0.0)
	for k in buffs.keys():
		buffs[k][0] -= dt
		if buffs[k][0] <= 0.0: buffs.erase(k)
	if shield_t > 0.0:
		shield_t -= dt
		if shield_t <= 0.0: shield = 0.0; Fx.shield(self, false)
	if _rest <= 0.0 and state in [GROUND, ATTACK, DASH, BUSY, SLED] and stam < stam_max: stam = minf(stam + 34.0 * dt, stam_max)
	if _armed > 0.0:
		_armed -= dt
		if _armed <= 0.0: Gear.draw(model, false)
	_find_target(); _find_item()
	var c := G.ctl
	if state != DEAD and not G.paused: _buttons(c, dt)
	match state:
		GROUND: _ground(dt)
		AIR: _airborne(dt)
		GLIDE: _glide(dt)
		SLED: _sled(dt)
		CLIMB: _climb(dt)
		SWIM: _swim(dt)
		DASH: _dash(dt)
		ATTACK: _attack(dt)
		HURT: _hurt(dt)
		DEAD: velocity = Vector3(0, velocity.y - GRAV * dt, 0); move_and_slide()
		MANTLE: _mantle(dt)
		BUSY:
			if _deep.size(): _plumb(dt)
			elif carried: velocity = Vector3.ZERO
			else: velocity = Vector3(0, -2.0 if is_on_floor() else velocity.y - GRAV * dt, 0); move_and_slide()
	if G.rig.first and state in [GROUND, AIR, GLIDE, SWIM]: face = lerp_angle(face, G.rig.view_yaw(), 1.0 - exp(-16.0 * dt))        # seen from inside, the body faces where we look
	if global_position.y < -40.0: _fell()
	if is_on_floor() and state == GROUND and _t > 0.4 and G.world.height(global_position.x, global_position.z) > -900.0 and not (Lava.on and Lava.on.level(global_position.x, global_position.z) > -90.0): safe_pos = global_position
	_pose(); _tilt(dt); _shadow(); Gear.tick(self, dt)

func _buttons(c: Ctl, dt: float) -> void:
	_hold = _hold + dt if c.on("atk") else -99.0          # counts from a press seen here, not from one made in a menu
	if c.hit("atk"): _hold = 0.0; _want("atk")
	if c.hit("skill"): _want("skill")
	if c.hit("burst"): _want("burst")
	if c.hit("dash"): _want("dash")
	if c.hit("lock"): locked = not locked if target else false; G.note.emit("lock", locked)
	if c.hit("food"): eat()
	for i in 5:
		if c.hit("p%d" % i): swap(Crew.front(i))
	if c.hit("act") and item and state == CLIMB and not ray(global_position + Vector3(0, 0.3, 0), global_position - Vector3(0, 1.3, 0)).is_empty(): _state(GROUND)        # one step off the wall, and there it is
	if c.hit("act") and item and state in [GROUND, SWIM]: c.eat("act"); item.use(self)
	if state in [GROUND, AIR, GLIDE, SWIM] or (state == ATTACK and _can_chain()) or (state == DASH and _t > 0.24): _act()

func _want(k: String) -> void:
	_buf = k; _buf_t = 0.34

func _act() -> void:
	var b := _buf
	if b == "": return
	if b == "dash":
		if state in [GROUND, ATTACK, AIR] and _dashes < 0.9 and (state != AIR or _air < 0.9): _buf = ""; _start_dash()
		return
	if state == GLIDE and b != "atk": return
	if state == SWIM: return
	if b == "atk":
		if state == AIR or state == GLIDE:
			if global_position.y - _floor_y() > 1.7: _buf = ""; _plunge()
			return
		_buf = ""; _combo()
	elif b == "skill" and cd[cur] <= 0.0 and state != AIR: _buf = ""; Arts.skill(self)
	elif b == "burst" and energy[cur] >= info().cost and bcd[cur] <= 0.0 and state != AIR: _buf = ""; Arts.burst(self)

func _floor_y() -> float:
	var h := ray(global_position + Vector3(0, 0.3, 0), global_position - Vector3(0, 40, 0))
	return h.position.y if not h.is_empty() else -1000.0

# ------------------------------------------------------------------ on foot
func _ground(dt: float) -> void:
	if _gather(): return
	var w := _wish(); var L := w.length(); var c := G.ctl
	var top := WALK if L < 0.5 else RUN
	if L > 0.55 and c.on("dash") and _t > 0.05 and stam > 0.0: top = SPRINT; spend(14.0 * dt)
	if G.world.water(global_position.x, global_position.z) > global_position.y + 0.35: top *= 0.62
	var grip := 1.0 if Frost.on == null or not Frost.on.slick(global_position) else 0.13
	if top == SPRINT and Frost.on and is_on_floor() and Frost.on.snow(global_position) and get_floor_normal().dot(w.normalized()) > 0.13:
		_run += dt
		if _run > 0.28: _run = 0.0; ride(); return
	else: _run = move_toward(_run, 0.0, dt)
	if buffs.has("swift"): top *= 1.15
	if L > 0.15:
		_turn(w, 11.0, dt)
		var v := w.normalized() * top
		velocity.x = G.damp(velocity.x, v.x, 9.0 * grip, dt); velocity.z = G.damp(velocity.z, v.z, 9.0 * grip, dt)
	else:
		velocity.x = G.damp(velocity.x, 0, 12.0 * grip * grip, dt); velocity.z = G.damp(velocity.z, 0, 12.0 * grip * grip, dt)
	velocity.y = -2.0 if is_on_floor() else velocity.y - GRAV * dt
	_walk(dt)
	var sp := Vector2(velocity.x, velocity.z).length()
	if sp < 0.25: model.play("idle_fight" if _armed > 1.2 else ("idle_b" if _t > 9.0 and fmod(_t, 14.0) > 9.0 else "idle"), 0.22)
	elif sp < 2.5: model.play("walk", 0.18, sp / 1.45)
	elif sp < 5.8: model.play("run", 0.15, sp / 4.3)
	else: model.play("sprint", 0.15, sp / 6.8)
	_steps(sp, dt)
	if c.hit("jump"): _jump(); return
	if is_on_floor(): _air = 0.0
	else:
		_air += dt
		if _air > 0.12: _state(AIR); _top = global_position.y; model.play("fall", 0.25); return
	_try_climb(w, dt); _try_swim()

func _walk(dt: float) -> void:
	## slide along the ground and step over low edges
	var hv := Vector3(velocity.x, 0, velocity.z); var was := global_position
	move_and_slide()
	if hv.length() < 0.6 or not is_on_wall(): return
	var n := get_wall_normal()
	if n.dot(hv.normalized()) > -0.35: return
	var m := hv * dt + hv.normalized() * 0.10; var xf := global_transform
	if test_move(xf, Vector3(0, 0.46, 0)): return
	xf.origin.y += 0.46
	if test_move(xf, m): return
	xf.origin += m
	var hit := KinematicCollision3D.new()
	if test_move(xf, Vector3(0, -0.5, 0), hit) and hit.get_normal().y > 0.7:
		var up := 0.46 + hit.get_travel().y
		if up > 0.03 and up < 0.5: global_position = was + m + Vector3(0, up + 0.01, 0)

func _steps(sp: float, dt: float) -> void:
	if sp < 0.6: return
	_foot += sp * dt
	if _foot > (0.78 if sp < 2.5 else 1.45):
		_foot = 0.0
		var wl := G.world.water(global_position.x, global_position.z)
		if wl > global_position.y: Fx.splash(Vector3(global_position.x, wl, global_position.z), 0.4); Sfx.play("splash_s", global_position, -8.0)
		else:
			var white := Frost.on and Frost.on.snow(global_position); Sfx.play("crunch" if white else "step", global_position, -14.0 if sp < 2.5 else -9.0)
			if white: _side = -_side; Frost.on.mark(global_position + Vector3(cos(face), 0, -sin(face)) * 0.085 * _side, face, 0, _side, Vector2(0.14, 0.30))
			if sp > 6.0: Fx.dust(global_position, 0.5)

func _jump(k := 1.0) -> void:
	velocity.y = 7.3 * k; _state(AIR); _air = 0.2; _kb = 0.0; _top = global_position.y; model.play("jump", 0.08, 1.0, 0.0, true); Sfx.play("jump", global_position, -6.0)
	if global_position.y > -900: Fx.dust(global_position, 0.6)

func _airborne(dt: float) -> void:
	_air += dt
	var w := _wish()
	velocity.y = maxf(velocity.y - GRAV * dt, -26.0)
	_fling -= dt; var k := 2.6 * dt if _fling <= 0.0 else 0.0; velocity.x = lerpf(velocity.x, w.x * RUN, k if w.length() > 0.1 else k * 0.3); velocity.z = lerpf(velocity.z, w.z * RUN, k if w.length() > 0.1 else k * 0.3)
	if _mv.get("plunge", false):
		velocity = Vector3(0, -24.0, 0)
	else: _turn(w, 5.0, dt)
	move_and_slide()
	_top = maxf(_top, global_position.y)
	if is_on_floor(): _land(); return
	if _mv.get("plunge", false): return
	if _t > 0.42 and velocity.y < 1.0: model.play("fall" if _t > 0.8 else "air", 0.25)
	_kb = 0.45 if G.ctl.hit("jump") else _kb - dt          # a press that comes a little early still opens the kite
	if _kb > 0.0 and _air > 0.25 and stam > 2.0 and global_position.y - _floor_y() > (0.45 if wind > 0.0 else 1.75): _kb = 0.0; _open_kite(); return
	_try_climb(w, dt); _try_swim()

func _land() -> void:
	var drop := _top - global_position.y
	if _mv.get("plunge", false):
		_mv = {}; _state(ATTACK); _mt = 0.0; _hits = 9; _fxs = 9
		_mv = {a = "land", s = 1.0, hit = [], end = 0.25, stop = 0.5, go = [0, 0, 0], fx = []}
		var r := clampf(2.4 + drop * 0.12, 2.6, 5.0)
		Hit.area(self, global_position, r, 1.2 + minf(drop, 20.0) * 0.07, info().el, "down"); Fx.ring(global_position, G.ELEM[info().el].col, r); Fx.dust(global_position, 1.6)
		Sfx.play("slam", global_position); G.rig.shake = 0.3; G.rumble("both", 0.7, 0.15); model.play("land", 0.05); return
	_state(GROUND)
	if drop > 13.0:
		damage((drop - 13.0) * 0.055 * max_hp(), null, "fall")
	if drop > 3.0: model.play("land", 0.06); Fx.dust(global_position, 1.0); Sfx.play("land", global_position, -4.0)
	else: Sfx.play("step", global_position, -5.0)

func _plunge() -> void:
	arm(); _mv = {plunge = true}; _state(AIR); kite.visible = false; model.play("pound", 0.08, 1.0, 0.55, true); model.ap.speed_scale = 0.25; velocity = Vector3(0, 3.0, 0); Sfx.play("whoosh", global_position)

func _start_dash() -> void:
	if not spend(13.0): return
	var w := _wish()
	if w.length() > 0.15: face = atan2(-w.x, -w.z)
	_dashes += 0.45; _inv = 0.32; _state(DASH); model.play("dash", 0.05, 1.5, 0.0, true); Sfx.play("dash", global_position, -3.0); Fx.dash(self, G.ELEM[info().el].col)
	_step = 0; _aim = false

func _dash(dt: float) -> void:
	var k := clampf(1.0 - _t / 0.36, 0.0, 1.0); var f := fwd()
	velocity.x = f.x * (4.0 + 12.0 * k); velocity.z = f.z * (4.0 + 12.0 * k)
	velocity.y = -2.0 if is_on_floor() else maxf(velocity.y - GRAV * 0.5 * dt, -3.0)
	_walk(dt)
	if G.ctl.hit("jump") and is_on_floor(): _jump(); return
	if _t > 0.34: _state(GROUND if is_on_floor() else AIR); _air = 0.0
	_try_swim()

# ------------------------------------------------------------------ kite
func _open_kite() -> void:
	_state(GLIDE); kite.visible = true; _mv = {}; velocity.y = maxf(velocity.y, -1.0); model.play("glide", 0.2); Sfx.play("kite", global_position); Fx.dash(self, Color(1, 1, 1))

func _glide(dt: float) -> void:
	var w := _wish()
	_turn(w, 2.6, dt)
	var f := fwd(); var sp := 8.6 if w.length() > 0.2 else 4.6
	var want := f * sp
	velocity.x = G.damp(velocity.x, want.x, 1.9, dt); velocity.z = G.damp(velocity.z, want.z, 1.9, dt)
	var tired := stam <= 0.0 and wind <= 0.0
	var vy := (-1.35 if not tired else -4.6) + wind
	velocity.y = G.damp(velocity.y, vy, 2.6 if wind > 0.0 else 4.0, dt)
	if wind <= 0.0: stam = maxf(stam - 1.7 * dt, 0.0); _rest = 0.6
	else: stam = minf(stam + 22.0 * dt, stam_max)
	move_and_slide()
	var d := w.signed_angle_to(f, Vector3.UP) if w.length() > 0.2 else 0.0
	_slope = G.damp(_slope, clampf(d, -0.8, 0.8), 3.0, dt)
	_top = global_position.y
	if is_on_floor():
		if Frost.on and G.ctl.on("dash") and w.length() > 0.5 and Frost.on.snow(global_position): ride(); return
		_state(GROUND); model.play("land", 0.1); return
	if G.ctl.hit("jump") and _t > 0.3: _state(AIR); _air = 0.3; model.play("fall", 0.2); return
	if _t > 0.4: _try_climb(w, dt)
	_try_swim()

# ------------------------------------------------------------------ on the snow
var _run := 0.0                   # how long he has been running downhill
var _side := 1.0
var _sl := Vector3.ZERO           # speed over the snow, level
var _trail := 0.0
var _n := Vector3.UP
func ride(push := 6.0) -> void:
	## the kite goes under the feet and becomes a sled
	_sl = Vector3(velocity.x, 0, velocity.z); if _sl.length() < push: _sl = fwd() * push
	_state(SLED); _mv = {}; _air = 0.0; _trail = 0.0; _n = get_floor_normal() if is_on_floor() else Vector3.UP; kite.visible = true; _armed = 0.0; Gear.draw(model, false); model.play("rope", 0.15, 0.0, 0.40, true); Sfx.play("kite", global_position); Fx.dust(global_position, 1.2); G.note.emit("sled", null)

func _sled(dt: float) -> void:
	var w := _wish(); var sp := _sl.length(); var d := _sl / maxf(sp, 0.01); var fl := is_on_floor(); var white := Frost.on and (Frost.on.snow(global_position) or Frost.on.slick(global_position))
	if fl:
		_air = 0.0; var n := get_floor_normal(); _sl += Vector3(n.x, 0, n.z) * GRAV * 0.92 * dt; _sl -= d * minf((0.35 + 0.021 * sp * sp if white else 7.0) * dt, sp)
		if w.length() > 0.2:
			var a := clampf(d.signed_angle_to(w, Vector3.UP), -1.2, 1.2); _sl = _sl.rotated(Vector3.UP, a * maxf(2.3 - sp * 0.06, 0.9) * dt)
			if sp < 5.0: _sl += w * 4.0 * dt
			if d.dot(w) < -0.4: _sl *= exp(-1.3 * dt)
		velocity = Vector3(_sl.x, -(_sl.x * n.x + _sl.z * n.z) / maxf(n.y, 0.3) - 1.5, _sl.z); _top = global_position.y
		if G.ctl.hit("jump"): velocity.y = maxf(velocity.y, 0.0) + 5.6; _air = 0.05; floor_snap_length = 0.0; Sfx.play("jump", global_position, -6.0); Fx.dust(global_position, 1.0)
	else:
		_air += dt; velocity = Vector3(_sl.x, maxf(velocity.y - GRAV * dt, -24.0), _sl.z)
		if w.length() > 0.2: _sl = _sl.rotated(Vector3.UP, clampf(d.signed_angle_to(w, Vector3.UP), -1.0, 1.0) * 0.9 * dt)
		if G.ctl.hit("jump") and _air > 0.18 and stam > 2.0 and global_position.y - _floor_y() > 1.2: floor_snap_length = 0.42; _open_kite(); velocity.x = _sl.x; velocity.z = _sl.z; return
	var was := fl; move_and_slide(); floor_snap_length = 0.0 if not fl and velocity.y > 0.0 else 0.22
	if is_on_floor() and not was: Fx.dust(global_position, 1.5); Sfx.play("land", global_position, -6.0); G.rumble("both", 0.4, 0.08)
	_turn(_sl, 9.0, dt); _n = _n.slerp(get_floor_normal() if is_on_floor() else Vector3(-_sl.x * 0.02, 1.0, -_sl.z * 0.02).normalized(), 1.0 - exp(-9.0 * dt)).normalized(); _slope = G.damp(_slope, clampf(d.signed_angle_to(w, Vector3.UP), -0.7, 0.7) if w.length() > 0.2 and sp > 2.0 else 0.0, 5.0, dt)
	if is_on_floor():
		_trail += sp * dt; Sfx.amb("slide", clampf(sp / 13.0, 0.0, 1.0))
		if _trail > 0.42:
			_trail = 0.0; var r := Vector3(cos(face), 0, -sin(face)); for q: float in [-0.24, 0.24]: Frost.on.mark(global_position + r * q, face, 1, 1.0, Vector2(0.11, 0.56)) if Frost.on else null
			if sp > 4.0: for q: float in [-0.7, 0.7]: Fx.motes(global_position + r * q + d * 0.3 + Vector3(0, 0.05, 0), Color(0.96, 0.98, 1.0, 0.9), 0, 0.34, 0.020 + 0.0007 * sp, 0.30 + 0.024 * sp, 0.30, "up", false)        # flecks at both edges, no cloud: the viewer rides right behind
	if is_on_wall():
		var wn := get_wall_normal(); var into := -_sl.dot(wn)
		if into > sp * 0.45 and sp > 2.0:
			Fx.dust(global_position, 1.6); Sfx.play("land", global_position); G.rumble("both", 0.6, 0.12); _sl += wn * into * 1.25; _sl *= 0.45
			if into > 9.0: _off(); damage(max_hp() * 0.05, null, "heavy"); return
	if G.ctl.hit("dash") and _t > 0.3 or (is_on_floor() and sp < 1.7 and _t > 0.7): _off(); return
	_try_swim()
	if state != SLED: floor_snap_length = 0.42

func _off() -> void: floor_snap_length = 0.42; velocity = Vector3(_sl.x, -1.0, _sl.z) * 0.6; _state(GROUND if is_on_floor() else AIR); _air = 0.0; _run = -0.6; model.play("idle", 0.2); Fx.dust(global_position, 1.0)

# ------------------------------------------------------------------ climbing
func _try_climb(w: Vector3, dt: float) -> void:
	if _hang < 0.0: _hang = minf(_hang + dt, 0.0); _push = 0.0; return
	if w.length() < 0.3 or stam < 4.0 or (item and w.dot(item.global_position - global_position) > 0.0 and item.global_position.distance_squared_to(global_position) < (4.0 if state == GROUND else 2.0)): _push = 0.0; return        # what one can use is not climbed
	var d := w.normalized(); var o := global_position
	var h := ray(o + Vector3(0, 1.0, 0), o + Vector3(0, 1.0, 0) + d * 1.6); var n: Vector3 = h.get("normal", Vector3.UP)
	# a wall counts within reach of the arms, a slope too steep to walk as soon as the feet stand against it: whatever cannot be walked can be climbed
	var slope := n.y > 0.42; var near: bool = h.size() > 0 and ((o + Vector3(0, 0.3, 0) - h.position).dot(n) < 0.44 if slope else h.position.distance_to(o + Vector3(0, 1.0, 0)) < 0.72)
	if not near or h.collider.has_meta("no_climb") or n.y > 0.612 or n.y < -0.25 or d.dot(Vector3(n.x, 0, n.z).normalized()) > -0.5: _push = maxf(_push - dt * 2.0, 0.0); return
	var h2 := ray(o + Vector3(0, 1.75, 0), o + Vector3(0, 1.75, 0) + d * (1.0 + 2.2 * maxf(n.y, 0.0) / sqrt(1.0 - n.y * n.y)))
	if h2.is_empty():          # low wall: vault it
		if state == GROUND and _ledge(d, 1.95): return
	_push += dt
	if _push > ((0.26 if slope else 0.16) if state == GROUND else 0.03) and not h2.is_empty() and h2.normal.y < 0.66:
		_push = 0.0; _cn = h.normal; _state(CLIMB); velocity = Vector3.ZERO; Gear.draw(model, false); _armed = 0.0; model.play("climb", 0.2); Sfx.play("grab", o, -4.0)

func _climb(dt: float) -> void:
	var c := G.ctl; var m := c.move; var o := global_position
	if stam <= 0.0 or c.hit("dash"): _state(AIR); _air = 0.5; velocity = _cn * 2.0; model.play("fall", 0.2); return
	var into := -Vector3(_cn.x, 0, _cn.z).normalized()
	if into.length() < 0.5: _state(AIR); return
	var h := ray(o + Vector3(0, 0.95, 0) - into * 0.25, o + Vector3(0, 0.95, 0) + into * 1.1)
	if h.is_empty(): h = ray(o + Vector3(0, 0.95, 0) - into * 0.25, o + Vector3(0, 0.55, 0) + into * 1.3)
	if h.is_empty():
		if _ledge(into, 2.2): return
		_state(AIR); _air = 0.5; return
	_cn = _cn.lerp(h.normal, 1.0 - exp(-10.0 * dt)).normalized()
	var rt := Vector3.UP.cross(_cn).normalized(); var upv := _cn.cross(rt).normalized()
	var v := (rt * m.x + upv * m.y) * 2.0
	if c.hit("jump") and stam > 10.0: spend(16.0); _m0 = Vector3(0, 0.35, 0); Sfx.play("jump", o, -8.0)
	if _m0.y > 0.0 and _t > 0.1: _m0.y -= dt; v = upv * 5.0 + rt * m.x * 3.0
	if v.length() > 0.2: spend(7.5 * dt); _rest = 0.8
	var gap: float = (h.position - (o + Vector3(0, 0.95, 0))).dot(-_cn) - 0.36 - 0.58 * maxf(_cn.y, 0.0)
	velocity = v - _cn * clampf(gap * 9.0, -3.0, 3.0)
	move_and_slide()
	_hang = _hang + dt if m.y > 0.5 and global_position.distance_to(o) < 0.25 * dt else 0.0
	if _hang > 0.7 and not ray(global_position, global_position - Vector3(0, 2.6, 0)).is_empty(): _hang = -1.4; _state(AIR); _air = 0.5; velocity = _cn * 2.6; model.play("fall", 0.2); return        # a hat or a ledge bars the way up something small: let go of it
	face = lerp_angle(face, atan2(_cn.x, _cn.z), 1.0 - exp(-12.0 * dt))
	model.play("climb", 0.2, clampf(v.length() * 0.62, 0.0, 2.2) * (1.0 if m.y >= -0.1 else -1.0))
	if m.y > 0.1 or _m0.y > 0.0:
		var a := global_position + Vector3(0, 1.72, 0)
		if ray(a - into * 0.2, a + into * 1.0).is_empty() and _ledge(into, 2.3): return
	if _cn.y > 0.66: _state(GROUND); return
	if m.y < -0.1:
		if not ray(o + Vector3(0, 0.3, 0), o - Vector3(0, 0.12, 0)).is_empty(): _state(GROUND)
		else: _try_swim()

func _ledge(d: Vector3, reach: float, steps: Array = [0.55, 0.85, 1.15]) -> bool:
	## find standing room above the edge in front and pull up onto it
	var o := global_position
	for f: float in steps:
		var a := o + d * f + Vector3(0, reach + 0.25, 0)
		var h := ray(a, a - Vector3(0, reach, 0))
		if h.is_empty() or h.normal.y < 0.72 or h.collider.has_meta("no_climb"): continue
		var top: Vector3 = h.position
		if top.y - o.y < 0.35 or not ray(o + Vector3(0, 1.4, 0), Vector3(o.x, top.y + 0.6, o.z)).is_empty(): continue
		if not ray(top + Vector3(0, 0.15, 0), top + Vector3(0, 1.55, 0)).is_empty(): continue
		_m0 = o; _m1 = top + Vector3(0, 0.03, 0); _state(MANTLE); face = atan2(-d.x, -d.z); velocity = Vector3.ZERO
		model.play("mantle" if top.y - o.y > 1.1 else "jump", 0.1, 1.5, 0.0, true); return true
	return false

func _mantle(_dt: float) -> void:
	var L := (0.62 if _m1.y - _m0.y > 1.1 else 0.36) + maxf(Vector2(_m1.x - _m0.x, _m1.z - _m0.z).length() - 1.15, 0.0) * 0.4; var k := clampf(_t / L, 0.0, 1.0)
	var up := smoothstep(0.0, 0.72, k); var fw := smoothstep(0.45, 1.0, k)
	global_position = Vector3(lerpf(_m0.x, _m1.x, fw), lerpf(_m0.y, _m1.y, up), lerpf(_m0.z, _m1.z, fw))
	if k >= 1.0: velocity = Vector3.ZERO; _m0 = Vector3.ZERO; _state(GROUND); model.play("idle", 0.2)

# ------------------------------------------------------------------ water
func _under(p: Vector3) -> bool:
	## neck deep in water; past the rim, where the falls drop, only close to the surface
	var d := G.world.water(p.x, p.z) - p.y
	return d > 1.18 and d < (12.0 if G.world.height(p.x, p.z) > -900.0 else 6.0)

func _try_swim() -> void:
	if _under(global_position):
		var l := G.world.water(global_position.x, global_position.z)
		if state in [AIR, GLIDE]: Fx.splash(Vector3(global_position.x, l, global_position.z), 1.5); Sfx.play("splash", global_position)
		_mv = {}; _state(SWIM); _armed = 0.0; Gear.draw(model, false); velocity.y *= 0.2; _m0 = Vector3.ZERO

func _swim(dt: float) -> void:
	var l := G.world.water(global_position.x, global_position.z); var w := _wish()
	if l < -90.0: _state(AIR); return
	var diver := cur == "yeoul"; var fast := G.ctl.on("dash") and (stam > 0.0 or diver)        # the sea does not tire her
	_turn(w, 5.0, dt)
	var v := fwd() * (w.length() * ((6.6 if fast else 4.0) if diver else (4.2 if fast else 2.7)))
	velocity.x = G.damp(velocity.x, v.x, 4.0, dt); velocity.z = G.damp(velocity.z, v.z, 4.0, dt)
	velocity.y = clampf((l - 1.26 + sin(_t * 1.8) * 0.04 - global_position.y) * 5.0, -3.0, 3.0)
	if w.length() > 0.2 and not diver and not G.flag("sumbi"): spend((11.0 if fast else 3.0) * dt)
	else: stam = minf(stam + (16.0 if diver else 5.0) * dt, stam_max)
	move_and_slide()
	model.play(("swim_fast" if fast else "swim") if w.length() > 0.2 else "swim_idle", 0.3, 1.5 if fast else 1.0)
	_lift = G.damp(_lift, 0.46 if w.length() > 0.2 else 0.0, 4.0, dt)
	_foot += velocity.length() * dt
	if _foot > 1.5: _foot = 0.0; Fx.ripple(Vector3(global_position.x, l + 0.02, global_position.z)); Sfx.play("splash_s", global_position, -12.0)
	var d := w.normalized() if w.length() > 0.2 else fwd()
	if G.ctl.hit("jump") or w.length() > 0.2:
		if not ray(chest(), chest() + d * 0.9).is_empty():
			if _ledge(d, 2.4, [0.55, 0.85, 1.15, 1.5, 1.9, 2.2]): return       # banks are steep: pull out over a longer reach
			_try_climb(w, dt)
			if state == CLIMB: return
	if is_on_floor() and l - global_position.y < 1.12: _state(GROUND)
	if stam <= 0.0:
		damage(max_hp() * 0.12, null, "fall"); stam = 40.0; teleport(safe_pos, face); Fx.splash(global_position, 1.0)

var carried := false                # somebody else moves him: the raft
var _deep := {}                     # a dive that is under way: the place, how far down
func plumb(d: Dive) -> void:
	## head first to the bed of the sea and up again; the camera waits above
	_deep = {at = d, far = clampf(d.deep - 1.0, 0.9, 3.4), got = false}; _state(BUSY); velocity = Vector3.ZERO; model.play("swim_fast", 0.2, 1.4); Fx.splash(global_position + Vector3(0, 1.2, 0), 1.2); Sfx.play("dive", global_position)
	if G.rig.first: G.rig.fade(0.85, 0.5, Color("0b4a66"))

func _plumb(_dt: float) -> void:
	var k := 1.35; var l := G.world.water(global_position.x, global_position.z); var far: float = _deep.far
	var y := smoothstep(0.1, k, _t) - smoothstep(k + 0.9, k * 2.0 + 0.9, _t); _lift = 0.46 * (1.0 - y) - far * y; global_position.y = l - 1.26
	_pitch = -1.25 * smoothstep(0.0, 0.45, _t) * (1.0 - smoothstep(k - 0.3, k + 0.2, _t)) + 1.0 * smoothstep(k + 0.7, k + 1.1, _t) * (1.0 - smoothstep(k * 2.0 + 0.4, k * 2.0 + 0.9, _t))
	if fmod(_t, 0.22) < _dt and y > 0.15: Fx.motes(global_position + Vector3(0, _lift + 1.0, 0), Color(0.85, 0.98, 1.0, 0.8), 4, 0.9, 0.05, 0.4, -1.5, "up", false)
	if not _deep.got and _t > k + 0.35: _deep.got = true; model.play("pickup", 0.2, 1.2, 0.0, true)
	if _deep.got and _t > k + 1.0 and model.cur != "swim_fast": model.play("swim_fast", 0.25, 1.3)
	if _t > k * 2.0 + 1.0:
		var d: Dive = _deep.at; _deep = {}; _pitch = 0.0; _state(SWIM); G.rig.fade(0.0, 0.4, Color("0b4a66")) if G.rig.first else null
		if is_instance_valid(d): d.lift(self)
var _pitch := 0.0

var _fling := 0.0                # thrown: the stick does not steer yet
func toss(to: Vector3, up := 8.6) -> void:
	## thrown by fire or steam, in a bow to the place given
	var d := to - global_position; var vy := maxf(up, sqrt(2.0 * GRAV * maxf(d.y + 1.4, 0.1))); var t := (vy + sqrt(maxf(vy * vy - 2.0 * GRAV * d.y, 0.0))) / GRAV; d.y = 0.0
	_mv = {}; _deep = {}; _state(AIR); _air = 0.0; _top = global_position.y; velocity = (d / maxf(t, 0.3)).limit_length(15.0) + Vector3(0, vy, 0); _fling = t * 0.9; model.play("fall", 0.12); kite.visible = false
	if d.length() > 0.5: face = atan2(-d.x, -d.z)

func rescue() -> void:
	## back to the last firm ground
	G.paused = true; await G.rig.fade(1.0, 0.25); teleport(safe_pos, face); G.rig.snap_to(global_position, G.rig.view_yaw()); G.paused = false; G.note.emit("fell", null); G.rig.fade(0.0, 0.5)

func _fell() -> void:
	damage(max_hp() * 0.1, null, "fall")
	if state != DEAD: teleport(safe_pos, face); G.rig.snap_to(global_position, G.rig.view_yaw()); G.note.emit("fell", null)

# ------------------------------------------------------------------ fighting
func arm(sec := 5.0) -> void:
	if _armed <= 0.0: Gear.draw(model, true)
	_armed = sec

func _find_target() -> void:
	if locked and is_instance_valid(target) and target.alive() and target.global_position.distance_to(global_position) < 24.0: return
	locked = false
	var best: Node3D = null; var bs := 1e9; var f := G.rig.flat(); var r := 15.0 if cur in ["seolha", "mujin", "hojin"] else 8.0
	for e: Foe in G.foes:
		if not e.alive() or e.hidden: continue
		var d := e.global_position - global_position; var L := d.length()
		if L > r or absf(d.y) > (5.0 if r < 10.0 else 11.0): continue
		var s := L * (1.6 - 0.6 * f.dot(d / maxf(L, 0.01))) * (0.75 if e == target else 1.0)
		if s < bs: bs = s; best = e
	target = best

func _find_item() -> void:
	var b: Item = null; var bd := 1e9
	for i: Item in Item.all:
		if not i.ready_for(self): continue
		var d := i.global_position.distance_to(global_position)
		if d < i.reach and d < bd: bd = d; b = i
	item = b

func _can_chain() -> bool:
	if _mv.is_empty(): return true
	if _buf == "dash": return _mt > 0.12 or _hits > 0
	return _mt * _mv.s >= _mv.end - _mv.get("from", 0.0)

func _combo() -> void:
	var l: Array = info().combo
	if _step_t <= 0.0: _step = 0
	var i := _step % l.size(); _step += 1
	start(l[i])

func start(m: Dictionary) -> void:
	arm()
	if m.has("near") and target and is_instance_valid(target) and Vector2(target.global_position.x - global_position.x, target.global_position.z - global_position.z).length() < 2.5 + target.radius: m = m.near      # too close for a long barrel
	if is_instance_valid(Shot.out): Shot.out.end()        # the harpoon is back in the hand
	if _flip != m.get("flip", false): _flip = not _flip; Gear.turn(model, _flip)
	_mv = m; _mt = 0.0; _hits = 0; _fxs = 0
	if target and is_instance_valid(target):
		var d := target.global_position - global_position; d.y = 0
		if d.length() < 16.0: face = atan2(-d.x, -d.z)
	else:
		var w := _wish()
		if w.length() > 0.2: face = atan2(-w.x, -w.z)
	_state(ATTACK); _t = 0.0
	model.play(m.a, 0.07, m.s, m.get("from", 0.0), true)

func _attack(dt: float) -> void:
	if _mv.has("own"): _mv.own.call(self, dt); return          # a move that does everything itself
	var k0: float = _mv.get("from", 0.0) + _mt * _mv.s; _mt += dt; var k: float = _mv.get("from", 0.0) + _mt * _mv.s
	var f := fwd(); var g: Array = _mv.go; var sp := 0.0
	if k > g[0] and k0 < g[1]:
		sp = g[2]
		if target and is_instance_valid(target):
			var d := target.global_position - global_position; d.y = 0
			if d.length() < 1.15 + target.radius: sp = 0.0
	velocity.x = G.damp(velocity.x, f.x * sp, 18.0, dt); velocity.z = G.damp(velocity.z, f.z * sp, 18.0, dt)
	velocity.y = -2.0 if is_on_floor() else velocity.y - GRAV * dt
	_walk(dt)
	while _fxs < _mv.fx.size() and k >= _mv.fx[_fxs][0]:
		var x: Array = _mv.fx[_fxs]; _fxs += 1
		Fx.slash(self, x[1], x[2], x[3], G.ELEM[info().el].col); Sfx.play("swing" if x[3] < 1.3 else "swing_big", global_position)
	while _hits < _mv.hit.size() and k >= _mv.hit[_hits][0]:
		var h: Array = _mv.hit[_hits]; _hits += 1; Arts.strike(self, h)
	if _mv.has("call") and k >= _mv.call[0] and not _mv.get("called", false):
		_mv = _mv.duplicate(); _mv.called = true; _mv.call[1].call()
	# holding the button after the first swing gathers a charged blow
	if _gather(): return
	if k >= _mv.stop: _step_t = 0.35; _mv = {}; _state(GROUND); _air = 0.0
	elif _can_chain():
		_step_t = 0.45
		if G.ctl.hit("jump") and is_on_floor(): _mv = {}; _jump(); return
		if _wish().length() > 0.3 and _buf == "" and _mt * _mv.s > _mv.end + 0.08 - _mv.get("from", 0.0) and not G.ctl.on("atk"): _mv = {}; _state(GROUND); _air = 0.0
	_try_swim()

func _gather() -> bool:
	if _hold < 0.42 or stam < 12.0 or not _can_chain() or _mv.get("charge", false) or _mv.get("a", "") == "burst": return false
	_hold = -99.0; spend(18.0)
	var m: Dictionary = info().charge.duplicate(); m.charge = true; start(m); Fx.glint(self, G.ELEM[info().el].col); return true

func atk() -> float:
	var a: float = Roster.atk(cur, G.st.lvl) * (1.0 + 0.07 * G.st.get("forge", 0))
	if buffs.has("power"): a *= 1.0 + buffs.power[1]
	return a

func gain(e: float) -> void:
	if G.flag("dragonpearl"): e *= 1.15
	for n in team: energy[n] = minf(energy[n] + e * (1.0 if n == cur else 0.6), Roster.WHO[n].cost)

func heal(x: float, all := false) -> void:
	for n in (team if all else [cur]):
		if hp[n] > 0.0: hp[n] = minf(hp[n] + x, max_hp(n))

func eat() -> void:
	if G.st.food <= 0 or not alive() or hp[cur] >= max_hp(): return
	if Frost.on: Frost.on.thaw(35.0)
	G.st.food -= 1; heal(max_hp() * 0.45, true); Fx.heal(self); Sfx.play("eat", global_position); G.note.emit("food", G.st.food)

func at_ease() -> void:
	## for scenes: nothing of the fight clings to him
	if shield_t > 0.0: shield = 0.0; shield_t = 0.0; Fx.shield(self, false)

func give_shield(x: float, sec: float) -> void:
	shield = maxf(shield, x); shield_t = maxf(shield_t, sec); Fx.shield(self, true)

func damage(d: float, from: Node3D, how := "") -> void:
	if state == DEAD or (_inv > 0.0 and how != "fall") or G.paused:
		if state == DASH and how != "fall" and _inv > 0.0 and from: _dodge()
		return
	if state == BUSY and how != "fall": return
	if shield > 0.0:
		var a := minf(shield, d); shield -= a; d -= a
		if shield <= 0.0: shield_t = 0.0; Fx.shield(self, false); Sfx.play("break", global_position)
		if d <= 0.5: Sfx.play("guard", global_position); return
	if G.flag("shellcord"): d *= 0.92
	hp[cur] = maxf(hp[cur] - d, 0.0); hurt_by.emit(d); model.flash(Color(1, 0.35, 0.3)); G.rumble("both", 0.6, 0.12); G.rig.shake = maxf(G.rig.shake, 0.2)
	Fx.number(chest() + Vector3(0, 0.6, 0), d, Color("ff6a5a"), 0.8)
	Sfx.play("hurt", global_position)
	if hp[cur] <= 0.0: _down(); return
	if how in ["", "heavy"] and state in [GROUND, ATTACK, DASH, AIR]:
		if state == ATTACK and how == "" and _mv.get("armor", false): return
		_state(HURT); _inv = 0.7; _mv = {}
		if from:
			var v := global_position - from.global_position; v.y = 0; v = v.normalized(); face = atan2(v.x, v.z); velocity = v * (9.0 if how == "heavy" else 3.5) + Vector3(0, 3.0 if how == "heavy" else 0.0, 0)
		model.play("knock" if how == "heavy" else "hit", 0.05, 1.4, 0.0, true); _m1.x = 0.95 if how == "heavy" else 0.32
	elif state in [CLIMB, GLIDE] and d > 1.0: _state(AIR); _air = 0.5; kite.visible = false

func _dodge() -> void:
	if buffs.has("dodge"): return
	buffs.dodge = [1.6, 0.0]; Fx.glint(self, Color.WHITE); Sfx.play("dodge", global_position); gain(6.0); G.main.slow(0.35, 0.45)

func _hurt(dt: float) -> void:
	velocity.x = G.damp(velocity.x, 0, 4.0, dt); velocity.z = G.damp(velocity.z, 0, 4.0, dt)
	velocity.y = velocity.y - GRAV * dt
	move_and_slide()
	if _t > _m1.x and is_on_floor(): _m0 = Vector3.ZERO; _state(GROUND); _air = 0.0

func _down() -> void:
	model.play("die_a", 0.1); model.express("sorrow"); _state(DEAD); Sfx.play("down", global_position); velocity = Vector3.ZERO
	await get_tree().create_timer(1.5).timeout
	for n in team:
		if hp[n] > 0.0:
			_state(GROUND); swap(n, true); _inv = 1.5; Fx.swap(global_position, G.ELEM[info().el].col); return
	G.main.defeated()

func revive_all() -> void:
	for n in team: hp[n] = max_hp(n)
	shield = 0.0; stam = stam_max
	if state == DEAD: _state(GROUND)
	model.express(""); model.play("idle", 0.0)

# ------------------------------------------------------------------ looks
func _tilt(dt: float) -> void:
	if state == GLIDE:
		model.rotation = Vector3(-0.22 - velocity.y * 0.012, face, _slope * 0.55)
		var l := model.skel.global_transform * model.skel.get_bone_global_pose(model.skel.find_bone("LeftHand")); var r := model.skel.global_transform * model.skel.get_bone_global_pose(model.skel.find_bone("RightHand"))
		kite.global_transform = Transform3D(Basis(Vector3.UP, face) * Basis(Vector3.RIGHT, -0.10 + 0.03 * sin(_t * 3.0)) * Basis(Vector3.BACK, _slope * 0.5), (l.origin + r.origin) * 0.5)
	elif state == SLED:
		var b := Basis(Quaternion(Vector3.UP, _n)) * Basis(Vector3.UP, face); model.basis = (b * Basis(Vector3.BACK, _slope * 0.45) * Basis(Vector3.RIGHT, -0.10)).scaled(Vector3.ONE * info().scale); _lift = 0.05 + 0.03 * sin(_t * 9.0) * clampf(_sl.length() / 10.0, 0.0, 1.0)
		if model.look: model.look.on = true; model.look.target = global_position + _sl * 2.0 + Vector3(0, 1.3, 0)
		kite.global_transform = Transform3D(b * Basis(Vector3.BACK, _slope * 0.30) * Basis(Vector3.RIGHT, -0.20), global_position + _n * 0.13) * Transform3D(Basis(), Vector3(0, -0.93, 0.24))          # the sail lies on the snow, its lines under it
	else: _slope = 0.0
	if state != SLED and model.look and model.look.on and not G.paused and _slope == 0.0: model.look.on = false
	if state not in [SWIM, SLED] and _deep.is_empty(): _lift = 0.0
	model.position = Vector3(0, _lift, 0)
	if state == CLIMB: model.rotation = Vector3(clampf(-_cn.y * (0.9 + 0.2 * _cn.y), -0.72, 0.3), face, 0); model.position += _cn * 0.30 * maxf(_cn.y, 0.0)          # flat against the slope
	if _pitch != 0.0: model.rotation = Vector3(_pitch, face, 0)

func _shadow() -> void:
	var o := global_position; var h := ray(o + Vector3(0, 0.6, 0), o - Vector3(0, 14, 0))
	if h.is_empty() or state == SWIM: model.set_shadow(o - Vector3(0, 50, 0), Vector3.UP, 0.0); return
	model.set_shadow(h.position + h.normal * 0.02, h.normal, 0.5 * clampf(1.0 - (o.y - h.position.y) / 10.0, 0.0, 1.0) * (1.0 if G.world.lit(o.x, o.z) else 0.35))
