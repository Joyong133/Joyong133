class_name Imugi extends Foe
## The serpent that waited a thousand years. Head steers, body follows its trail; beaten, it receives the pearl and rises as a dragon.

enum {COME, ROAM, REAR, LUNGE, BREATH, RAINY, CLIMBUP, SLAM, TIRED, ASCEND, CALM}
const SC := 2.05
const SEG := 0.4
const R := 24.0

class Part extends Foe:
	var boss_: Imugi
	func setup() -> void: pass
	func alive() -> bool: return is_instance_valid(boss_) and boss_.alive() and boss_.phase != COME
	func mid() -> Vector3: return global_position + Vector3(0, 0.4, 0)
	func take(d: float, h: Node3D, how: String, e: int) -> void: boss_.take(d * 0.62, h, "", e)
	func set_aura(e: int, s: float) -> void: boss_.set_aura(e, s); aura = e; aura_t = s
	func status(k: String, s: float) -> void: boss_.status(k, s)
	func burn(a: float, b: float, c: Color) -> void: boss_.burn(a, b, c)
	func tick(_dt: float) -> void: aura = boss_.aura
	func drag(_d: Vector3) -> void: pass

var phase := COME
var c := Vector3.ZERO            # arena centre
var head: Node3D
var hs: Skeleton3D
var bs: Skeleton3D
var bmat: ShaderMaterial
var hmat: ShaderMaterial
var pos := Vector3.ZERO
var vel := Vector3.ZERO
var trail := PackedVector3Array()
var parts: Array[Part] = []
var ang := 0.0
var clk := 0.0
var jaw := 0.0
var _jaw := 0.0
var turn := 1.0
var goal := Vector3.ZERO
var n_atk := 0
var left := 0                    # bites still to come in this rush
var stage := 0
var beam: MeshInstance3D
var antler: MeshInstance3D
var pearl: MeshInstance3D
var _did := false
var _tick := 0.0
var _aim := Vector3.ZERO
var facing := Vector3.FORWARD
var done := Callable()

func setup() -> void:
	boss = true; info = {ko = "이무기", hp = 10000.0, atk = 162.0, r = 1.4, tall = 1.9, scale = SC, exp = 900, coin = 500, poise = 26.0}
	c = home; radius = info.r; tall = info.tall; hp_max = info.hp * (1.0 + 0.22 * (lvl - 1)); hp = hp_max; poise = info.poise; el = 4
	collision_layer = 0; collision_mask = 0
	var hr: Node3D = load("res://assets/chars/imugi_head.glb").instantiate(); head = Node3D.new(); head.top_level = true; add_child(head); head.add_child(hr); hs = hr.find_children("*", "Skeleton3D", true, false)[0]
	hmat = CharModel.mat_for(load("res://assets/chars/imugi_head_body.png")); for m: MeshInstance3D in hr.find_children("*", "MeshInstance3D", true, false): m.material_override = hmat; m.extra_cull_margin = 3.0
	var br: Node3D = load("res://assets/chars/imugi_body.glb").instantiate(); var hold := Node3D.new(); hold.top_level = true; add_child(hold); hold.add_child(br); bs = br.find_children("*", "Skeleton3D", true, false)[0]
	bmat = CharModel.mat_for(load("res://assets/chars/imugi_body_body.png")); for m: MeshInstance3D in br.find_children("*", "MeshInstance3D", true, false): m.material_override = bmat; m.custom_aabb = AABB(Vector3(-400, -400, -400), Vector3(800, 800, 800))
	antler = CharModel.weapon("antlers"); hr.add_child(antler); antler.visible = false
	pearl = CharModel.weapon("pearl"); head.add_child(pearl); pearl.position = Vector3(0, -0.42, -0.85); pearl.visible = false; pearl.material_override = Ui.mat("pearl", {}, 0); pearl.add_child(Fx.glow(1.5, Color("ffd98a"), 0.55))
	beam = MeshInstance3D.new(); beam.mesh = Fx._mesh.beam; var m := ShaderMaterial.new(); m.shader = load("res://shaders/breath.gdshader"); m.set_shader_parameter("noise", Fx._noise); beam.material_override = m; beam.top_level = true; beam.visible = false; beam.extra_cull_margin = 40.0; add_child(beam)
	for i in 5:
		var p := Part.new(); p.boss_ = self; p.radius = 0.85; p.tall = 1.5; p.info = info; p.el = 4; G.main.add_child(p); G.foes.append(p); parts.append(p); p.set_meta("i", 3 + i * 5)
	pos = c + Vector3(0, -14, 34); vel = Vector3(0, 9, -4)
	_go2(COME)

func alive() -> bool: return state != DEAD and phase != ASCEND and phase != CALM
func mid() -> Vector3: return pos
func fwd() -> Vector3: return facing
func _go2(p: int) -> void: phase = p; t = 0.0; _did = false; _tick = 0.0

func tick(dt: float) -> void:
	t += dt; clk += dt; _far = G.hero.global_position.distance_to(pos); _effects(dt)
	var h := G.hero; var hp_ := h.global_position; var want := pos + vel; var sp := 9.0; var agile := 2.4
	if st.has("frost") or st.has("stone"): dt *= 0.45
	jaw = 0.12 + 0.05 * sin(clk * 2.0)
	match phase:
		COME:                                            # out of the clouds, once around the altar, a roar
			ang += dt * 0.95; var k := clampf(t / 3.6, 0.0, 1.0); want = c + Vector3(cos(ang + 1.57) * 17.0, lerpf(1.0, 8.0, sin(k * PI)), sin(ang + 1.57) * 17.0); sp = 15.0; agile = 3.2
			if t > 4.2: jaw = 0.9; want = hp_ + (c - hp_).normalized() * 9.0 + Vector3(0, 3.6, 0); sp = 7.0; _face_to(h.chest(), dt)
			if t > 5.0 and not _did: _did = true; Sfx.play("roar", pos); G.rig.shake = 0.6; G.rumble("both", 0.8, 0.6); Fx.ring(pos, Color("9fd0ff"), 9.0, 0.9)
			if t > 6.2: _go2(ROAM)
		ROAM:
			ang += dt * turn * (0.62 + 0.10 * stage); var r := 13.0 + 4.0 * sin(clk * 0.7); want = c + Vector3(cos(ang) * r, 2.4 + 1.5 * sin(clk * 1.3), sin(ang) * r); sp = 10.0 + stage
			if t > (2.7 - 0.6 * stage) and h.alive(): _next(h)
		REAR:                                            # rears up: the bite is coming
			var d := pos - hp_; d.y = 0; want = hp_ + d.normalized() * 7.5 + Vector3(0, 4.4, 0); sp = 9.0; agile = 5.0; jaw = 0.85; _face_to(h.chest(), dt)
			if not _did and t > 0.35: _did = true; Fx.shape(3, "quad", Transform3D(Basis(), pos + facing * 1.2), Color("ff6a4a"), 0.6, 0.6, 2.2, 1.5); Sfx.play("glint", pos); Sfx.play("hiss", pos)
			if t > (0.95 if left >= stage else 0.62): goal = hp_ + h.velocity * 0.18; vel = (goal + Vector3(0, 0.5, 0) - pos).normalized() * 24.0; _go2(LUNGE); Sfx.play("whoosh", pos)
		LUNGE:
			jaw = 0.75 if not _did else 0.05; want = goal + Vector3(0, 0.75, 0) if t < 0.42 else pos + Vector3(vel.x, 0.0, vel.z) + Vector3(0, 0.8 - (pos.y - c.y), 0); sp = 24.0 if t < 0.42 else 11.0; agile = 12.0 if t < 0.42 else 2.0
			if not _did and pos.distance_to(h.chest()) < 2.0: _did = true; h.damage(power(), self, "heavy")
			if t > 0.75:
				if left > 0 and h.alive(): left -= 1; _go2(REAR)
				else: _go2(TIRED)
		BREATH:
			var d := pos - hp_; d.y = 0; want = hp_ + d.normalized() * 11.0 + Vector3(0, 3.6, 0) if t < 0.9 else pos; sp = 8.0; agile = 5.0; jaw = 1.0
			if t < 1.05:
				_face_to(h.chest(), dt)
				if fmod(t, 0.09) < dt: Fx.motes(pos + facing * 1.3, Color("9fd0ff"), 0, 0.35, 0.09, 1.2, 0.0)
				if not _did and t > 0.3: _did = true; Sfx.play("charge", pos); turn = [-1.0, 1.0].pick_random()
			else:
				var k := clampf((t - 1.05) / 1.9, 0.0, 1.0); var f0 := (hp_ - pos); f0.y = 0
				if _tick == 0.0: _tick = 0.01; _aim = hp_; Sfx.play("breath", pos)
				var base := _aim - pos; base.y = 0; var a := lerpf(-0.62, 0.62, smoothstep(0.0, 1.0, k)) * turn; var g := pos + base.rotated(Vector3.UP, a) * 1.06; g.y = c.y + 0.05
				_aim = _aim.lerp(hp_, 1.0 - exp(-0.5 * dt)); _breath(pos + facing * 1.0, g, sin(k * PI)); facing = facing.lerp((g - pos).normalized(), 1.0 - exp(-12.0 * dt)).normalized()
				_tick -= dt
				if _tick < 0.0:
					_tick = 0.10; Fx.splash(g, 1.6); var q := Geometry3D.get_closest_point_to_segment(h.chest(), pos, g)
					if q.distance_to(h.chest()) < 0.95 or (Vector2(g.x - hp_.x, g.z - hp_.z).length() < 1.5 and hp_.y - g.y < 0.9): h.damage(power() * 0.55, self, "")
				if k >= 1.0: beam.visible = false; _go2(TIRED if stage < 2 else ROAM)
		RAINY:                                           # circles high while the sky marks the ground
			ang += dt * turn * 1.1; want = c + Vector3(cos(ang) * 10.0, 9.0, sin(ang) * 10.0); sp = 13.0; agile = 3.0
			_tick -= dt
			if _tick <= 0.0 and t < 3.4 + stage * 0.6:
				_tick = 0.42 - 0.08 * stage; var q := hp_ + h.velocity * 0.5 if randf() < 0.45 else c + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * 17.0
				q.y = c.y; _strike(q, 2.6)
			if t > 5.0: _go2(CLIMBUP if stage > 0 else ROAM)
		CLIMBUP:
			want = Vector3(hp_.x, c.y + 13.0, hp_.z); sp = 16.0; agile = 4.0; jaw = 0.6
			if t > 1.0 and not _did: _did = true; goal = hp_; goal.y = c.y; Fx.rune(goal, Color("ff5a3c"), 6.5, 1.2); Sfx.play("hiss", pos)
			if t > 1.75: vel = Vector3(0, -30, 0); _go2(SLAM)
		SLAM:
			want = goal + Vector3(0, 0.6, 0); sp = 32.0; agile = 14.0; jaw = 0.4
			if not _did and pos.y < c.y + 1.8:
				_did = true; Fx.blast(goal, Color("9fd0ff"), 6.5); Fx.ring(goal, Color("9fd0ff"), 9.0, 0.8); Fx.dust(goal, 3.0); Sfx.play("slam", goal); G.rig.shake = 0.7; G.rumble("both", 1.0, 0.35)
				var L := Vector2(hp_.x - goal.x, hp_.z - goal.z).length()
				if L < 6.3 and hp_.y - c.y < 1.6: h.damage(power() * 1.25, self, "heavy")
			if t > 0.6: _go2(TIRED)
		TIRED:                                           # low and slow: the time to hit back
			var d := pos - hp_; d.y = 0; want = hp_ + d.normalized() * 3.1 + Vector3(0, 1.15 + 0.12 * sin(clk * 2.0), 0); sp = 3.2; agile = 3.0; jaw = 0.35 + 0.15 * sin(clk * 5.0); _face_to(h.chest(), dt * 0.7)
			if t > (4.3 if st.has("down") else 2.6 - 0.3 * stage): _go2(ROAM); t = 1.0; vel = Vector3(0, 6, 0)
		ASCEND: _ascend(dt); return
		CALM:
			want = c + (hp_ - c).normalized() * -3.5 + Vector3(0, 2.1 + 0.15 * sin(clk), 0); sp = 2.6; agile = 2.0; jaw = 0.05; _face_to(h.chest(), dt)
	var fence := pos - c; fence.y = 0
	if phase != COME and fence.length() > R: want -= fence.normalized() * (fence.length() - R) * 2.0
	_steer(want, sp, agile, dt)
	if phase not in [REAR, BREATH, TIRED, CALM] and not (phase == COME and t > 4.2) and vel.length() > 0.5: facing = facing.lerp(vel.normalized(), 1.0 - exp(-7.0 * dt)).normalized()
	_draw(dt)
	global_position = Vector3(pos.x, c.y if pos.y < c.y + 3.6 else pos.y - 1.0, pos.z); hidden = phase == COME or pos.y > c.y + 5.0
	if phase in [LUNGE, ROAM] and st.has("down"): st.erase("down")
	if hp < hp_max * 0.62 and stage == 0 or hp < hp_max * 0.30 and stage == 1:
		stage += 1; Sfx.play("roar", pos); G.rig.shake = 0.5; G.note.emit("boss_stage", stage)
		if phase in [ROAM, TIRED]: _go2(RAINY)

func _next(h: Hero) -> void:
	n_atk += 1; turn = -turn if randf() < 0.3 else turn
	var l := [REAR, REAR, BREATH] if stage == 0 else ([REAR, BREATH, CLIMBUP, RAINY] if stage == 1 else [REAR, BREATH, CLIMBUP, RAINY, CLIMBUP])
	left = stage; _go2(l[n_atk % l.size()] if n_atk < 6 else l.pick_random())

func _strike(p: Vector3, r: float) -> void:
	Fx.rune(p, Color("7fb6ff"), r, 1.15)
	get_tree().create_timer(1.05).timeout.connect(func():
		if not is_instance_valid(self) or not alive(): return
		Hit.bolt(p + Vector3(randf_range(-1, 1), 13, randf_range(-1, 1)), p, Color("9fd0ff")); Fx.blast(p, Color("9fd0ff"), r); Sfx.play("thunder", p, -4.0)
		var d := G.hero.global_position - p
		if Vector2(d.x, d.z).length() < r and absf(d.y) < 2.0: G.hero.damage(power() * 0.7, self, ""))

func power() -> float: return info.atk * (1.0 + 0.12 * (lvl - 1)) * (1.0 + 0.12 * stage)

func _steer(want: Vector3, sp: float, agile: float, dt: float) -> void:
	var d := want - pos; var v := d.normalized() * minf(sp, d.length() * 3.0 + 0.2); vel = vel.lerp(v, 1.0 - exp(-agile * dt)); pos += vel * dt
	if phase != COME and phase != ASCEND: pos.y = maxf(pos.y, c.y + 0.75)

func _face_to(p: Vector3, dt: float) -> void:
	var d := (p - pos).normalized(); facing = facing.lerp(d, 1.0 - exp(-5.0 * dt)).normalized()

func _draw(dt: float) -> void:
	_jaw = lerpf(_jaw, jaw, 1.0 - exp(-12.0 * dt)); var ji := hs.find_bone("Jaw"); hs.set_bone_pose_rotation(ji, Quaternion(Vector3.RIGHT, -_jaw * 0.6))
	for i in hs.get_bone_count():
		var n := hs.get_bone_name(i)
		if n.begins_with("whisk"):
			var s := -1.0 if n.contains("L") else 1.0; var k := float(n.get_slice("_", 1).to_int()); hs.set_bone_pose_rotation(i, hs.get_bone_rest(i).basis.get_rotation_quaternion() * Quaternion.from_euler(Vector3(sin(clk * 2.4 - k * 0.7) * 0.16, s * sin(clk * 1.9 - k * 0.6) * 0.18, 0)))
	var up := Vector3.UP if absf(facing.y) < 0.97 else Vector3(vel.x, 0, vel.z).normalized() + Vector3(0.01, 0, 0)
	head.global_transform = Transform3D(Basis.looking_at(facing, up).scaled(Vector3.ONE * SC), pos)
	var neck := pos - facing * 0.32 * SC
	# follow the leader: every joint keeps its distance to the one before it and may only bend a little
	var N := bs.get_bone_count(); var L := SEG * SC; var pts := PackedVector3Array(); var back := -facing
	if trail.size() != N + 1:
		trail.resize(N + 1)
		for i in N + 1: trail[i] = neck + back * L * i
	trail[0] = neck; var sag := 5.0 if phase in [TIRED, CALM] else (1.2 if phase in [REAR, LUNGE, SLAM] else 0.0)
	if sag > 0.0: for i in range(2, N + 1): trail[i].y -= sag * dt * minf(i / 6.0, 1.6)
	for i in range(1, N + 1):
		var d := trail[i] - trail[i - 1]; d = d.normalized() if d.length() > 0.001 else back
		var bend := back.angle_to(d); var most := 0.24 if i < 4 else 0.40
		if bend > most: d = back.slerp(d, most / bend).normalized() if bend < 3.1 else back.rotated(Vector3.UP, most)
		var q := trail[i - 1] + d * L
		if phase != COME and phase != ASCEND: q.y = maxf(q.y, c.y + 0.55)
		trail[i] = q; back = (q - trail[i - 1]).normalized()
	pts = trail.duplicate()
	for i in N + 1:
		var dir := (trail[mini(i + 1, N)] - trail[maxi(i - 1, 0)]).normalized(); var sd := dir.cross(Vector3.UP); if sd.length() < 0.1: sd = Vector3.RIGHT
		var k := clampf((i - 1) / 8.0, 0.0, 1.0); pts[i] += sd.normalized() * sin(clk * 2.6 - i * 0.55) * 0.20 * k * SC
	bs.global_transform = Transform3D(Basis(), pts[0]); var prev := Transform3D()
	for i in N:
		var z := (pts[i + 1] - pts[i]); z = z.normalized() if z.length() > 0.01 else -facing
		var x := Vector3.UP.cross(z); x = x.normalized() if x.length() > 0.05 else Vector3.RIGHT
		var g := Transform3D(Basis(x, z.cross(x), z).scaled(Vector3.ONE * SC), pts[i] - pts[0]); var l := prev.affine_inverse() * g if i > 0 else g
		bs.set_bone_pose_position(i, l.origin); bs.set_bone_pose_rotation(i, l.basis.get_rotation_quaternion()); bs.set_bone_pose_scale(i, l.basis.get_scale()); prev = g
	for p in parts:
		var q := pts[p.get_meta("i")]; p.global_position = q - Vector3(0, 0.4, 0); p.hidden = q.y > c.y + 3.0 or not alive()
	var gp := Vector3(pos.x, c.y + 0.02, pos.z); var on := 0.45 if Vector2(pos.x - c.x, pos.z - c.z).length() < 28.0 and pos.y > c.y - 0.5 else 0.0
	for m in [hmat, bmat]: var s: ShaderMaterial = m.next_pass.next_pass; s.set_shader_parameter("ground_p", gp); s.set_shader_parameter("ground_n", Vector3.UP); s.set_shader_parameter("strength", on)

func _breath(a: Vector3, b: Vector3, k: float) -> void:
	beam.visible = true; var L := a.distance_to(b); beam.global_transform = Transform3D(Basis.looking_at((b - a) / L, Vector3.UP) * Basis.from_scale(Vector3(5.0 * k + 0.4, 5.0 * k + 0.4, L)), a); Fx.light(b, Color("9fd0ff"), 9.0, 0.2)

func _mats(k: String, v: Variant) -> void:
	for m in [hmat, bmat]: m.set_shader_parameter(k, v)

func status(k: String, sec: float) -> void:
	if k in ["root", "stun"]: return
	super(k, sec)

func drag(_d: Vector3) -> void: pass

func take(d: float, _h: Node3D, how: String, _e: int) -> void:
	if not alive() or phase == COME: return
	hp -= d * (1.35 if phase == TIRED else 1.0); _mats("flash_col", Color(1, 1, 1, 0.5)); _fl = 0.5
	if phase != TIRED: poise -= 1.0 if how == "" else 2.5        # lying low it is hit harder, but cannot be thrown down again and again
	if hp <= 0.0: hp = 0.0; _beaten(); return
	if poise <= 0.0 and phase in [ROAM, REAR, BREATH]:
		poise = info.poise * (1.0 + 0.3 * stage); beam.visible = false; st["down"] = 5.0; _go2(TIRED); Sfx.play("hiss", pos); Fx.number(pos + Vector3(0, 1.5, 0), 0, Color("ffe08a"), 1.4, "무너짐!"); G.rumble("both", 0.7, 0.2)

func crack(k: float) -> void:
	if phase != TIRED: poise -= k

func _beaten() -> void:
	beam.visible = false; set_aura(-1, 0.0); st.clear(); _go2(CALM); G.main.slow(0.25, 1.2); Sfx.play("roar", pos); Fx.blast(pos, Color("9fd0ff"), 6.0); G.main.reward(self); G.note.emit("kill", "imugi")
	if done.is_valid(): done.call()

func gift() -> void:                                     # the pearl shaped from the five energies
	pearl.visible = true; antler.visible = true; antler.scale = Vector3.ONE * 0.01; var tw := create_tween(); tw.tween_property(antler, "scale", Vector3.ONE, 1.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for m in [hmat, bmat]: var t2 := create_tween(); t2.tween_method(func(x): m.set_shader_parameter("aura", Color(1.0, 0.85, 0.45, x)), 0.0, 0.75, 2.0)

func ascend() -> void: _go2(ASCEND); Sfx.play("roar", pos)

func _ascend(dt: float) -> void:
	ang += dt * (0.9 + 0.12 * t); var r := 9.0 + 3.0 * sin(t * 0.5); var want := c + Vector3(cos(ang) * r, 3.0 + t * t * 0.55, sin(ang) * r); _steer(want, 9.0 + t * 2.2, 3.4, dt); facing = facing.lerp(vel.normalized(), 1.0 - exp(-7.0 * dt)).normalized(); jaw = 0.15; _draw(dt)
	global_position = pos; hidden = true
	if fmod(t, 0.10) < dt: Fx.motes(trail[randi() % trail.size()], [Color("ffe08a"), Color("9fd0ff"), Color("a8f0c8")].pick_random(), 5, 1.4, 0.16, 1.6, 0.8)
	if t > 17.0: remove()

func remove() -> void:
	for p in parts: G.foes.erase(p); p.queue_free()
	parts.clear(); super()
