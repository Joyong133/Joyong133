class_name PawRig extends BeastRig
## Every beast on four paws. The feet come down and stay with the ground while the body travels over them, the legs bend as far as they have to;
## moods, blows and rests are laid on top. Lengths are counted in heights of the shoulder, so the same rules move a wolf and a tiger.

const LEG := ["LeftFront", "RightFront", "LeftBack", "RightBack"]
const GAIT := [[0.25, 0.75, 0.0, 0.5], [0.0, 0.5, 0.5, 0.0], [0.52, 0.62, 0.0, 0.10]]          # when in the stride each foot comes down: walk, trot, leap
enum {POS, ROT, SPINE, CHEST, NECK, HEAD, TAIL, FEET, MISC = 11, ALL = 12}                     # FEET + 0..3; MISC = jaw, lids, brows
var sc := 1.0                  # size of the node in the world
var tall := 1.0
var ph := 0.0
var gaze := Vector3.INF        # what he looks at
var anger := 0.0               # -1 gentle .. 1 furious
var shut := 0.0                # 1: eyes closed
var voice := 0.0               # seconds he goes on speaking
var pose := ""                 # sit, lie, sleep: how he rests
var air := 0.5                 # seconds a pounce takes
var aside := 0.0               # where a breath or the tail sweeps to: -1 left .. 1 right
var feel := false              # the feet look for uneven ground
var sway := 0.0                # how fast he turns
var quick := 1.0
var _g := PackedVector3Array()
var _v := PackedVector3Array()
var _gait := PackedVector3Array([Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO])       # x = how far the paw is folded
var _low := PackedFloat32Array([0.0, 0.0, 0.0, 0.0])
var _leg := []
var _at := {}
var _arm := {}
var _tails: Array[int] = []
var _blink := 2.0
var _yaw := 0.0
var _loose := Vector3.ZERO

func load_model(n: String) -> void:
	super(n); _g.resize(ALL); _v.resize(ALL)
	for b: String in id:
		var i: int = id[b]; var p := sk.get_bone_parent(i); _arm[b] = sk.get_bone_rest(i).origin; _at[b] = _arm[b] + (_at[sk.get_bone_name(p)] if p >= 0 else Vector3.ZERO)
	tall = (_at.LeftFrontUp as Vector3).y
	for i in 4:
		var l: Array = []
		for q: String in (["Up", "Low", "Foot"] if i < 2 else ["Up", "Low", "Hock", "Foot"]): l.append([id[LEG[i] + q], _arm[LEG[i] + q]])
		_leg.append(l)
	for i in range(1, 9): if id.has("Tail%d" % i): _tails.append(id["Tail%d" % i])

func _act(_sp: float, _dt: float) -> void: pass          # what a kind adds of its own

func tick(sp: float, dt: float) -> void:
	tm += dt; sc = maxf(global_basis.y.length(), 0.01); _g.fill(Vector3.ZERO); voice = maxf(voice - dt, 0.0)
	sway = lerpf(sway, clampf(angle_difference(_yaw, rotation.y) / maxf(dt, 0.001), -6.0, 6.0), 1.0 - exp(-8.0 * dt)); _yaw = rotation.y
	var v := sp / sc; var fr := v / sqrt(9.8 * tall); var step := smoothstep(0.35, 1.3, absf(sway)) * 0.7 * smoothstep(0.25, 0.1, fr); var trot := smoothstep(0.50, 0.78, fr); var run := smoothstep(1.25, 1.65, fr); var amp := maxf(smoothstep(0.03, 0.22, fr), step)
	var freq := (0.85 + 0.62 * fr) / sqrt(tall) * lerpf(1.0, 0.86, run); ph = fposmod(ph + dt * freq * (1.0 if fr > 0.03 or step > 0.05 else 0.0), 1.0)
	var duty := lerpf(lerpf(0.66, 0.50, trot), 0.36, run); var span := minf(v / freq * duty, tall * lerpf(0.78, 1.05, run))
	for i in 4:
		var q := fposmod(ph - lerpf(lerpf(GAIT[0][i], GAIT[1][i], trot), GAIT[2][i], run), 1.0)
		if q < duty: _gait[i] = Vector3(0, 0, lerpf(-0.5, 0.5, q / duty) * span)
		else: var s := (q - duty) / (1.0 - duty); var l := sin(PI * s) * amp; _gait[i] = Vector3(l, l * tall * lerpf(0.13, 0.22, run), lerpf(0.5, -0.5, s * s * (3.0 - 2.0 * s)) * span)
	var a := ph * TAU; var idle := 1.0 - amp; var br := sin(tm * 1.7)
	_g[POS].y = tall * (0.006 * br * idle - 0.012 * cos(a * 2.0) * amp * (1.0 - run) + 0.055 * sin(a - 0.6) * run)
	_g[ROT] = Vector3(0.085 * sin(a + 1.1) * run, 0.045 * sin(a) * amp * (1.0 - run), 0.035 * sin(a) * amp * (1.0 - run))
	_g[SPINE].x = 0.20 * sin(a + 2.3) * run + 0.010 * br * idle; _g[CHEST] = Vector3(0.14 * sin(a + 2.0) * run - 0.008 * br, -0.05 * sin(a) * amp * (1.0 - run), 0.0)
	_g[NECK] = Vector3(0.04 * sin(a * 2.0 + 1.0) * amp * (1.0 - run) - 0.16 * run - 0.10 * sin(a + 1.1) * run + 0.018 * br * idle, 0.06 * sin(tm * 0.37) * idle, 0.0)
	_g[HEAD] = Vector3(0.10 * run - 0.05 * sin(a + 1.1) * run, 0.10 * sin(tm * 0.53 + 1.0) * idle, 0.03 * sin(tm * 0.41) * idle)
	_g[TAIL] = Vector3(-0.10 - 0.28 * run, clampf(-sway * 0.25, -0.5, 0.5), 0.0)
	_g[MISC] = Vector3(0.03 + 0.10 * run, shut, anger)
	if gaze != Vector3.INF and pose != "sleep":
		var d := global_basis.inverse() * (gaze - global_transform * (_at.Head as Vector3)); var y := clampf(atan2(-d.x, -d.z), -1.15, 1.15); var p := clampf(atan2(d.y, Vector2(d.x, d.z).length()), -0.75, 0.75)
		_g[NECK] += Vector3(p * 0.30, y * 0.45, 0); _g[HEAD] += Vector3(p * 0.55, y * 0.45, 0)
	match pose:
		"sit":
			_g[ROT].x += 0.56; _g[POS] += Vector3(0, -0.43, -0.02) * tall; _g[SPINE].x += 0.06; _g[NECK].x -= 0.30; _g[HEAD].x -= 0.26; _g[FEET + 2] += Vector3(-0.05, 0, -0.10) * tall; _g[FEET + 3] += Vector3(0.05, 0, -0.10) * tall; _g[TAIL] += Vector3(0.18, 0.55, 0)
		"lie", "sleep":
			_g[POS] += Vector3(0, -0.60, 0.06) * tall; _g[ROT].x += 0.03; _g[FEET] += Vector3(0.0, 0, -0.34) * tall; _g[FEET + 1] += Vector3(0.0, 0, -0.34) * tall; _g[FEET + 2] += Vector3(-0.10, 0, -0.34) * tall; _g[FEET + 3] += Vector3(0.10, 0, -0.34) * tall; _g[TAIL] += Vector3(0.22, 0.7, 0)
			if pose == "sleep": _g[NECK] = Vector3(-0.62 + 0.02 * br, 0.28, 0); _g[HEAD] = Vector3(0.10, 0.22, 0.20); _g[MISC] = Vector3(0, 1, -0.6)
		"bow": _g[ROT].x -= 0.34; _g[POS].y -= 0.04 * tall; _g[NECK].x -= 0.10; _g[HEAD].x -= 0.20; _g[MISC].y = maxf(_g[MISC].y, 0.5)
	var rate := 10.0
	if act != "": rate = 24.0 if hit >= 0.0 else 12.0; _blow(act, wind, hit)
	_act(sp, dt)
	if limp > 0.0: _g[POS] += Vector3(0, -0.20, 0.03) * tall * limp; _g[ROT].z += 0.05 * sin(tm * 2.0) * limp; _g[NECK].x -= 0.34 * limp; _g[HEAD] += Vector3(-0.22, 0, 0.12 * sin(tm * 2.6)) * limp; _g[MISC].x += (0.30 + 0.12 * sin(tm * 7.0)) * limp; _g[MISC].y = maxf(_g[MISC].y, 0.45 * limp); _g[TAIL].x += 0.3 * limp
	if voice > 0.0: _g[MISC].x += 0.10 + 0.20 * absf(sin(tm * 9.0) * sin(tm * 5.3))
	_blink -= dt
	if _blink < 0.0: _g[MISC].y = 1.0; if _blink < -0.12: _blink = randf_range(1.8, 5.5)
	var k := 1.0 - exp(-rate * quick * dt)
	for i in ALL: _v[i] = _v[i].lerp(_g[i], k)
	_v[MISC].y = lerpf(_v[MISC].y, _g[MISC].y, 1.0 - exp(-26.0 * dt))
	_stand(dt); glow(dt)

func _blow(a: String, w: float, h: float) -> void:
	## the moves: w = how far it is prepared, h = seconds since it broke loose
	var s := -1.0 if a.ends_with("L") else 1.0; var on := h >= 0.0
	match a:
		"swipeL", "swipeR":
			var i := FEET + (0 if s < 0.0 else 1); var out := Vector3(0.14 * s, 0.62, -0.16) * tall; var to_ := Vector3(-0.40 * s, 0.20, -0.62) * tall
			if not on: _g[i] += out * w; _g[CHEST].y -= 0.30 * s * w; _g[ROT] += Vector3(0.10, 0, -0.07 * s) * w; _g[NECK].y += 0.25 * s * w; _g[POS] += Vector3(0, -0.02, 0.10) * tall * w; _g[MISC].x += 0.45 * w
			else: var p := clampf(h / 0.13, 0.0, 1.0); var b := smoothstep(0.34, 0.62, h); _g[i] += out.lerp(to_, p) * (1.0 - b); _g[CHEST].y += lerpf(-0.30, 0.36, p) * s * (1.0 - b); _g[NECK].y -= 0.25 * s * p * (1.0 - b); _g[POS] += Vector3(0, -0.06, -0.16) * tall * p * (1.0 - b); _g[MISC].x += 0.8 * (1.0 - b)
		"stomp":
			if not on: _g[ROT].x += 0.72 * w; _g[POS] += Vector3(0, 0.0, 0.10) * tall * w; for i in 2: _g[FEET + i] += Vector3(0, 0.98, -0.10 + 0.08 * sin(tm * 9.0 + i * 3.0)) * tall * w
			_g[NECK].x -= 0.34 * w * (0.0 if on else 1.0); _g[HEAD].x -= 0.26 * w * (0.0 if on else 1.0); _g[MISC].x += 0.9 if on and h < 0.6 else 0.5 * w
			if on: var b := exp(-h * 5.0); _g[POS] += Vector3(0, -0.20, -0.06) * tall * b; _g[ROT].x -= 0.10 * b; for i in 2: _g[FEET + i] += Vector3(0.10 * (i * 2 - 1), 0, -0.14) * tall * b
		"pounce":
			if not on: _g[POS] += Vector3(0.0, -0.25, 0.13 + 0.006 * sin(tm * 30.0)) * tall * w; _g[ROT] += Vector3(-0.05, 0, 0.025 * sin(tm * 17.0)) * w; _g[NECK].x -= 0.12 * w; _g[HEAD].x += 0.16 * w; _g[FEET] += Vector3(0, 0, -0.10) * tall * w; _g[FEET + 1] += Vector3(0, 0, -0.10) * tall * w; _g[MISC].x += 0.25 * w
			else:
				var p := h / air; var b := clampf(1.0 - (p - 1.0) * 3.0, 0.0, 1.0) if p > 1.0 else 1.0; var q := clampf(p, 0.0, 1.0); _g[ROT].x += lerpf(0.42, -0.36, q) * b; _g[SPINE].x += lerpf(-0.16, 0.16, q) * b; _g[NECK].x += lerpf(-0.10, 0.26, q) * b; _g[MISC].x += 0.9 * b; _g[TAIL].x += lerpf(-0.30, 0.50, q) * b
				for i in 2: _g[FEET + i] += Vector3(0.05 * (i * 2 - 1), 0.30, -0.44).lerp(Vector3(0.08 * (i * 2 - 1), 0.02, -0.34), q) * tall * b; _g[FEET + 2 + i] += Vector3(0, 0.10, 0.52).lerp(Vector3(0, 0.34, -0.04), q) * tall * b
				if p > 1.0: _g[POS].y -= 0.17 * tall * exp(-(h - air) * 5.0)
		"bite":
			if not on: _g[NECK].x += 0.24 * w; _g[HEAD].x -= 0.10 * w; _g[POS].z += 0.12 * tall * w; _g[POS].y -= 0.06 * tall * w; _g[MISC].x += 0.8 * w
			else: var b := exp(-h * 3.4); _g[NECK].x -= 0.34 * b; _g[HEAD] += Vector3(0.10, 0, 0.16) * b; _g[POS].z -= 0.24 * tall * b; _g[MISC].x += 0.9 if h < 0.07 else 0.0
		"roar", "howl":
			var q := w if not on else (1.0 - smoothstep(0.9, 1.3, h) if a == "roar" else 1.0 - smoothstep(1.5, 2.0, h)); var x := 1.0 if on else 0.0
			if a == "roar":
				_g[POS] += Vector3(0.0, -0.10, 0.05 - 0.14 * x) * tall * q; _g[ROT].x -= 0.10 * q; _g[CHEST].x += 0.08 * q; _g[NECK] += Vector3(lerpf(0.24, 0.02, x), 0.030 * sin(tm * 47.0) * x, 0) * q; _g[HEAD] += Vector3(lerpf(-0.10, 0.16, x), 0, 0.035 * sin(tm * 39.0) * x) * q; _g[MISC].x += lerpf(0.10, 1.05, x) * q; for i in 2: _g[FEET + i] += Vector3(0.13 * (i * 2 - 1), 0, -0.10) * tall * q
			else: _g[ROT].x += 0.14 * q; _g[NECK].x += 0.52 * q; _g[HEAD].x += 0.42 * q; _g[MISC] += Vector3(0.34, 0.7, -0.4) * q; _g[POS].y -= 0.03 * tall * q
		"breath":
			if not on: _g[NECK].x += 0.30 * w; _g[HEAD].x -= 0.12 * w; _g[CHEST].x += 0.10 * w; _g[POS] += Vector3(0, 0.03, 0.10) * tall * w; _g[MISC].x += 0.25 * w
			else: _g[NECK] += Vector3(-0.20, aside * 0.42, 0); _g[HEAD] += Vector3(0.02, aside * 0.34, 0.02 * sin(tm * 41.0)); _g[CHEST].y += aside * 0.12; _g[POS] += Vector3(0, -0.05, -0.08) * tall; _g[MISC].x += 0.85
		"tail":
			_g[TAIL] += Vector3(-0.05, aside * 1.3, 0); _g[ROT].y -= aside * 0.10; _g[NECK].y -= aside * 0.3; _g[POS].y -= 0.08 * tall * maxf(w, 1.0 if on else 0.0)
		"sniff": _g[NECK].x -= 0.72 * w; _g[HEAD] += Vector3(-0.12 + 0.05 * sin(tm * 9.0), 0.25 * sin(tm * 1.3), 0) * w; _g[POS].y -= 0.05 * tall * w

func _stand(dt: float) -> void:
	var t2 := tall; var low := 0.0; var tip := 0.0
	if feel:
		var gp := global_transform; var on: bool = absf(G.world.height(gp.origin.x, gp.origin.z) - gp.origin.y) < 0.5; var kk := 1.0 - exp(-14.0 * dt)
		for i in 4:
			var q := gp * ((_at[LEG[i] + "Foot"] as Vector3) * Vector3(1, 0, 1) + _gait[i] * Vector3(0, 0, 1)); var d := 0.0
			if on: d = clampf((G.world.height(q.x, q.z) - gp.origin.y) / sc, -0.34 * t2, 0.34 * t2)
			_low[i] = lerpf(_low[i], d, kk)
		low = minf((_low[0] + _low[1]) * 0.5, (_low[2] + _low[3]) * 0.5); var run_ := (_at.LeftBackFoot as Vector3).z - (_at.LeftFrontFoot as Vector3).z; tip = atan2((_low[0] + _low[1] - _low[2] - _low[3]) * 0.5, run_) * 0.75; low = (_low[2] + _low[3]) * 0.5 * 0.85 + minf(low, 0.0) * 0.1
	var H := Basis.from_euler(_v[ROT] + Vector3(tip, 0, 0)); var oh: Vector3 = (_at.Hips as Vector3) + _v[POS] + Vector3(0, low, 0)
	sk.set_bone_pose_position(id.Hips, oh); sk.set_bone_pose_rotation(id.Hips, H.get_rotation_quaternion())
	var S := Basis.from_euler(_v[SPINE]); sk.set_bone_pose_rotation(id.Spine, S.get_rotation_quaternion()); S = H * S
	var C := Basis.from_euler(_v[CHEST]); sk.set_bone_pose_rotation(id.Chest, C.get_rotation_quaternion()); var oc := oh + H * (_arm.Spine as Vector3) + S * (_arm.Chest as Vector3); C = S * C
	var sunk := clampf(-_v[POS].y / t2 * 2.1, 0.0, 1.35)
	for i in 4:
		var l: Array = _leg[i]; var g := _gait[i]; var T: Vector3 = (_at[LEG[i] + "Foot"] as Vector3) + _v[FEET + i] + Vector3(0, g.y + _low[i], g.z); var fold := g.x + clampf(_v[FEET + i].y / t2 * 1.4, 0.0, 1.0)
		if i < 2:
			var W := _reach(l, C, oc, T, Vector3(0, 0.15, 1)); sk.set_bone_pose_rotation(l[2][0], (W.transposed() * Basis(Vector3.RIGHT, -fold * 0.95)).get_rotation_quaternion())
		else:
			var K := Basis(Vector3.RIGHT, sunk - fold * 0.55 - clampf(g.z / t2, 0.0, 0.5) * 0.7); var W := _reach(l, H, oh, T - K * (l[3][1] as Vector3), Vector3(0, 0.1, -1))
			sk.set_bone_pose_rotation(l[2][0], (W.transposed() * K).get_rotation_quaternion()); sk.set_bone_pose_rotation(l[3][0], (K.transposed() * Basis(Vector3.RIGHT, -fold * 0.8)).get_rotation_quaternion())
	_r("Neck", _v[NECK] - Vector3(tip * 0.4, 0, 0)); _r("Head", _v[HEAD] - Vector3(tip * 0.5, 0, 0)); _r("Jaw", Vector3(-0.62 * _v[MISC].x, 0, 0))
	for S_: String in ["Left", "Right"]:
		var s := -1.0 if S_ == "Left" else 1.0; _r(S_ + "Lid", Vector3(-1.50 * clampf(_v[MISC].y + 0.22 * maxf(_v[MISC].z, 0.0), 0.0, 1.0), 0, -0.20 * s * _v[MISC].z)); _r(S_ + "Brow", Vector3(0, 0, 0.62 * s * _v[MISC].z)); if id.has(S_ + "Brow"): shift(S_ + "Brow", Vector3(0, -0.016 * _v[MISC].z, 0))
		_r(S_ + "Ear", Vector3(-0.5 * maxf(_v[MISC].z, 0.0) + 0.10 * sin(tm * 2.1 + s), 0.3 * s * maxf(_v[MISC].z, 0.0), 0))
	var tb := H; var to := oh; var down := _v[POS].y < -0.25 * tall            # a tail of somebody lying down rests on the ground and does not go through it
	for i in _tails.size():
		var q := Quaternion.from_euler(Vector3(_v[TAIL].x * 0.45 + 0.05 * sin(tm * 1.9 - i * 0.9), _v[TAIL].y * 0.34 + (0.10 + 0.05 * i) * sin(tm * 1.35 - i * 0.75), 0))
		if down:
			to += tb * (_arm["Tail%d" % (i + 1)] as Vector3); var R := tb * Basis(q); var off: Vector3 = _arm["Tail%d" % mini(i + 2, _tails.size())]; var d := R * off; var L := d.length(); var y := clampf(0.055 * tall - to.y, -L * 0.98, L * 0.98)
			if d.y < y: var fl := Vector3(d.x, 0, d.z); fl = fl.normalized() if fl.length() > 0.001 else Vector3.BACK; R = Basis(Quaternion(d / L, (fl * sqrt(L * L - y * y) + Vector3(0, y, 0)) / L)) * R
			q = (tb.transposed() * R).get_rotation_quaternion(); tb = R
		sk.set_bone_pose_rotation(_tails[i], q)
	_loose = _loose.lerp(Vector3(clampf(_v[POS].z * 0.6, -0.5, 0.5) + 0.05 * sin(tm * 2.3), 0, clampf(sway * 0.12, -0.4, 0.4) + 0.04 * sin(tm * 1.6)), 1.0 - exp(-5.0 * dt)); _r("Scarf", _loose * 0.5)

func _r(b: String, v: Vector3) -> void: if id.has(b): sk.set_bone_pose_rotation(id[b], Quaternion.from_euler(v))

func _reach(l: Array, B: Basis, o: Vector3, T: Vector3, hint: Vector3) -> Basis:
	## two bones from a joint on the body to a point; the middle joint gives way towards hint
	var r1: Vector3 = l[1][1]; var r2: Vector3 = l[2][1]; var j := o + B * (l[0][1] as Vector3); var a := r1.length(); var b := r2.length(); var d := T - j; var L := clampf(d.length(), absf(a - b) + 0.03, (a + b) * 0.998); var n := d.normalized()
	var m := (hint - n * hint.dot(n)).normalized(); var c := clampf((a * a + L * L - b * b) / (2.0 * a * L), -1.0, 1.0); var k := j + (n * c + m * sqrt(1.0 - c * c)) * a
	var U := Basis(Quaternion((B * r1) / a, (k - j) / a)) * B; var W := Basis(Quaternion((U * r2) / b, (j + n * L - k) / b)) * U
	sk.set_bone_pose_rotation(l[0][0], (B.transposed() * U).get_rotation_quaternion()); sk.set_bone_pose_rotation(l[1][0], (U.transposed() * W).get_rotation_quaternion()); return W

func die(t: float) -> void:
	rotation.z = minf(t * t * 4.0, 1.45); position.y = -0.10 * minf(t * 2.0, 1.0) * tall; shut = 1.0
	if t < 0.1 and act == "": act = "die"
