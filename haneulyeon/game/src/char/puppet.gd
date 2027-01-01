class_name Puppet extends HeadLook
## Brings a small creature without motion files to life: hops, gestures, moods and a talking mouth, all by rule. Takes the same names as the motions of people.
const LEN := {greet = 2.2, clap = 2.0, cheer = 2.2, no = 1.5, interact = 1.6, taunt = 1.8, hop = 0.9, surprised = 1.2, talk = 2.4, talk_b = 2.4, listen = 2.6, confused = 2.4, dance_a = 4.0}
const LOOP := ["idle", "idle_b", "idle_arms", "talk", "talk_b", "listen", "confused", "dance_a", "walk", "run", "sit_ground", "sit_talk"]
var act := "idle"
var t := 0.0
var speed := 1.0
var mood := ""
var voice := 0.0                 # seconds he goes on speaking
var hopping := 0.0               # how fast he is moved over the ground
var pain := 0.0                  # 0..1: trembles
var _now := {}
var _off := {}
var _id := {}
var _clk := randf() * 20.0
var _blink := 1.5
var _vis := 0.0
var _vis_t := 0.0
var _jump := -1.0
var _idle := 4.0
var _sway := Vector2.ZERO
var _was := Vector3.INF

func start(a: String, sp := 1.0, restart := false) -> void:
	speed = sp
	if a == act and not restart: return
	act = a; t = 0.0
	if a in ["greet", "cheer", "surprised"]: _jump = 0.0
func looped(a: String) -> bool: return a in LOOP

func _rot(sk: Skeleton3D, b: String, v: Vector3, k: float) -> void:
	var q: Vector3 = _now.get(b, Vector3.ZERO); q = q.lerp(v, k); _now[b] = q; sk.set_bone_pose_rotation(_id[b], Quaternion.from_euler(q))
func _pos(sk: Skeleton3D, b: String, v: Vector3, k: float) -> void:
	var q: Vector3 = _off.get(b, Vector3.ZERO); q = q.lerp(v, k); _off[b] = q; var i: int = _id[b]; sk.set_bone_pose_position(i, sk.get_bone_rest(i).origin + q)

func _process_modification_with_delta(dt: float) -> void:
	var sk := get_skeleton()
	if sk == null: return
	if _id.is_empty():
		for i in sk.get_bone_count(): _id[sk.get_bone_name(i)] = i
	dt = minf(dt, 0.1); _clk += dt; t += dt * speed; voice = maxf(voice - dt, 0.0); var k := 1.0 - exp(-dt * 11.0); var s := sin(_clk * 1.9)
	# ground speed from his own path, for the sway of scarf and sprout
	var g := sk.global_position; var v := Vector3.ZERO if _was == Vector3.INF else (g - _was) / maxf(dt, 0.001); _was = g; v = sk.global_basis.orthonormalized().inverse() * v.limit_length(6.0); _sway = _sway.lerp(Vector2(v.x, v.z), 1.0 - exp(-dt * 6.0))
	var chest := Vector3(0.02 * s, 0, 0.025 * sin(_clk * 0.9)); var head := Vector3(0.03 * sin(_clk * 1.3), 0, 0.05 * sin(_clk * 0.7)); var arm := [Vector3(0.05 * s, 0, 0.06), Vector3(0.05 * s, 0, 0.06)]; var leg := [Vector3.ZERO, Vector3.ZERO]      # [left, right]; z outwards
	var y := 0.0; var sq := 1.0 + 0.014 * s; var turn := 0.0
	_idle -= dt
	if act in ["idle", "idle_b", "idle_arms"] and _idle < 0.0 and pain < 0.3: _idle = randf_range(5.0, 10.0); _jump = 0.0
	match act:
		"talk", "talk_b":
			var q := sin(t * (4.2 if act == "talk" else 5.4)); arm[1] = Vector3(0.9 + 0.35 * q, 0, 0.35); arm[0] = Vector3(0.25 - 0.2 * q, 0, 0.25); head += Vector3(0.10 * sin(t * 6.0), 0, 0.06 * q); y = 0.012 * absf(q)
		"greet":
			arm[1] = Vector3(0.1, 0, 2.5 + 0.42 * sin(t * 11.0)); head.z += 0.16
		"clap":
			var q := absf(sin(t * 8.0)); arm = [Vector3(1.35, -0.55 + 0.45 * q, 0.1), Vector3(1.35, 0.55 - 0.45 * q, 0.1)]; y = 0.03 * q
		"cheer", "dance_a":
			var q := absf(sin(t * 6.3)); y = 0.13 * q; sq = 0.93 + 0.12 * q; arm = [Vector3(0, 0, 2.5 - 0.3 * q), Vector3(0, 0, 2.5 - 0.3 * q)]; turn = sin(t * 3.15) * (0.7 if act == "dance_a" else 0.0)
		"no":
			turn = 0.0; head.y = 0.55 * sin(t * 9.5) * smoothstep(1.5, 0.9, t); arm = [Vector3(0.2, 0, 0.9), Vector3(0.2, 0, 0.9)]
		"listen", "confused":
			head.z = (0.28 if act == "confused" else 0.14) * (1.0 if sin(_clk * 0.5) > 0.0 else -1.0); arm[1] = Vector3(1.9, 0.5, 0.0) if act == "confused" else arm[1]
		"taunt":
			var q := sin(t * 9.0); leg[0].x = 0.5 * maxf(q, 0.0); leg[1].x = 0.5 * maxf(-q, 0.0); arm = [Vector3(-0.3, 0, 0.9), Vector3(-0.3, 0, 0.9)]; y = 0.03 * absf(q); chest.x = 0.12
		"interact":
			var q := sin(clampf(t / 1.5, 0.0, 1.0) * PI); chest.x = -0.75 * q; head.x = -0.25 * q; arm = [Vector3(0.3 * q, 0, 0.1), Vector3(0.3 * q, 0, 0.1)]
		"sit_ground", "sit_talk":
			y = -0.105; leg = [Vector3(1.35, 0, 0.12), Vector3(1.35, 0, 0.12)]; chest.x = -0.10; head.x -= 0.16; arm = [Vector3(0.5, 0, 0.15), Vector3(0.5, 0, 0.15)]
		"push":
			chest.x = -0.5; arm = [Vector3(1.5, 0, 0.1), Vector3(1.5, 0, 0.1)]; var q := sin(t * 8.0); leg[0].x = 0.4 * q; leg[1].x = -0.4 * q; head.x = 0.35
	if hopping > 0.1 or act in ["walk", "run"]:
		var f := 9.0 if act == "run" or hopping > 3.0 else 7.0; var q := absf(sin(_clk * f)); y += 0.15 * q; sq = 0.90 + 0.16 * q; var w := sin(_clk * f); leg = [Vector3(0.45 * w, 0, 0), Vector3(-0.45 * w, 0, 0)]; arm = [Vector3(-0.5 * w, 0, 0.5 + 0.4 * q), Vector3(0.5 * w, 0, 0.5 + 0.4 * q)]; chest.x = -0.10
	if _jump >= 0.0:
		_jump += dt / 0.46; var j := clampf(_jump, 0.0, 1.0); y += 0.20 * 4.0 * j * (1.0 - j); sq *= 1.0 + 0.16 * sin(j * PI * 2.0 - 0.6) * (1.0 - j)
		if _jump > 1.0: _jump = -1.0
	if mood == "sorrow": head.x -= 0.16; arm[0].z *= 0.5; arm[1].z *= 0.5
	elif mood == "angry": chest.x -= 0.06; head.x -= 0.10
	elif mood == "surprised": head.x += 0.12; arm[0].z = maxf(arm[0].z, 0.9); arm[1].z = maxf(arm[1].z, 0.9)
	if pain > 0.0: var q := pain * 0.05; chest += Vector3(sin(_clk * 41.0), 0, cos(_clk * 37.0)) * q; head += Vector3(cos(_clk * 33.0), 0, sin(_clk * 39.0)) * q
	# the look: eyes first, then the head
	var yaw := 0.0; var pitch := 0.0
	if on:
		var d := sk.global_basis.orthonormalized().inverse() * (target - (sk.global_transform * sk.get_bone_global_rest(_id.Head)).origin); yaw = atan2(-d.x, -d.z); pitch = clampf(atan2(d.y, Vector2(d.x, d.z).length()), -0.5, 0.7)
		if absf(yaw) > 1.9: yaw = 0.0; pitch = 0.0
		yaw = clampf(yaw, -0.9, 0.9)
	elif sin(_clk * 0.37) > 0.3: yaw = 0.35 * sin(_clk * 0.61); pitch = 0.12 * sin(_clk * 0.43)
	w = 1.0; var ke := 1.0 - exp(-dt * 16.0); var kh := 1.0 - exp(-dt * 6.0); _yaw = lerpf(_yaw, yaw, kh); _pitch = lerpf(_pitch, pitch, kh); var ey := clampf(yaw - _yaw, -0.45, 0.45) + 0.12 * yaw; var ep := clampf(pitch - _pitch, -0.35, 0.35) + 0.15 * pitch
	_rot(sk, "Chest", chest, k); _now["Head"] = (_now.get("Head", Vector3.ZERO) as Vector3).lerp(head, k); var hq: Vector3 = _now["Head"]; sk.set_bone_pose_rotation(_id.Head, Quaternion.from_euler(Vector3(hq.x + _pitch * 0.75, hq.y + _yaw * 0.80, hq.z)))
	_rot(sk, "Hips", Vector3(0, turn, 0), k); _pos(sk, "Hips", Vector3(0, y, 0), 1.0 - exp(-dt * 30.0)); sk.set_bone_pose_scale(_id.Hips, Vector3(1.0 / sqrt(sq), sq, 1.0 / sqrt(sq)))
	for i in 2:
		var n: String = ["Left", "Right"][i]; var sg := -1.0 if i == 0 else 1.0; var a: Vector3 = arm[i]; var l: Vector3 = leg[i]
		_rot(sk, n + "Arm", Vector3(a.x, a.y, a.z * sg), 1.0 - exp(-dt * 15.0)); _rot(sk, n + "Leg", Vector3(l.x, l.y, l.z * sg), 1.0 - exp(-dt * 18.0)); _rot(sk, n + "Eye", Vector3(ep, ey, 0), ke)
	# lids, brows and mouth
	_blink -= dt; var shut := clampf(1.0 - absf(_blink + 0.08) / 0.08, 0.0, 1.0) if _blink < 0.0 else 0.0
	if _blink < -0.16: _blink = randf_range(1.4, 4.6)
	var lid: float = {joy = 0.42, smile = 0.22, fun = 0.15, sorrow = 0.35, angry = 0.30, surprised = -0.12}.get(mood, 0.08) + pain * 0.5; lid = lerpf(lid, 1.0, shut); var br: Array = {joy = [0.010, -0.10], smile = [0.005, -0.06], fun = [0.008, 0.10], sorrow = [0.006, 0.42], angry = [-0.012, -0.46], surprised = [0.026, 0.05]}.get(mood, [0.0, 0.0])
	for i in 2:
		var n: String = ["Left", "Right"][i]; var sg := -1.0 if i == 0 else 1.0
		_rot(sk, n + "Lid", Vector3(-1.02 * lid, 0, (0.30 if mood == "angry" else (-0.25 if mood == "sorrow" else 0.0)) * sg), 1.0 - exp(-dt * 30.0)); _pos(sk, n + "Brow", Vector3(0, br[0], 0), k); _rot(sk, n + "Brow", Vector3(0, 0, -br[1] * sg), k)
	if voice > 0.0:
		_vis_t -= dt
		if _vis_t <= 0.0: _vis_t = randf_range(0.07, 0.15); _vis = randf_range(0.2, 1.0)
	else: _vis = 0.0
	var m: Vector2 = {joy = Vector2(1.25, 1.35), smile = Vector2(1.15, 1.0), fun = Vector2(1.1, 1.1), sorrow = Vector2(0.85, 0.75), angry = Vector2(0.95, 0.65), surprised = Vector2(0.62, 1.7)}.get(mood, Vector2(0.9, 0.62)); var sz: Vector3 = _off.get("mouth", Vector3.ONE); sz = sz.lerp(Vector3(m.x * (1.0 - 0.12 * _vis), m.y * (1.0 + 0.75 * _vis), 1.0), 1.0 - exp(-dt * 22.0)); _off["mouth"] = sz
	sk.set_bone_pose_scale(_id.Mouth, sz); _rot(sk, "Mouth", Vector3(0, 0, PI if mood in ["sorrow", "angry"] else 0.0), 1.0 if absf((_now.get("Mouth", Vector3.ZERO) as Vector3).z - (PI if mood in ["sorrow", "angry"] else 0.0)) > 0.1 else k)
	# things that hang and grow
	var wind := 0.14 * sin(_clk * 2.3) + 0.06 * sin(_clk * 5.1); _rot(sk, "Scarf", Vector3(-0.10 * _sway.y - 0.10 + wind * 0.5, 0, 0.10 * _sway.x + wind), 1.0 - exp(-dt * 7.0)); _rot(sk, "Scarf2", Vector3(-0.16 * _sway.y + wind, 0, 0.16 * _sway.x + wind * 1.3), 1.0 - exp(-dt * 5.0)); _rot(sk, "Sprout", Vector3(0.10 * _sway.y + y * 1.4 + wind * 0.7, 0, -0.10 * _sway.x - wind * 0.8 - 0.4 * hq.z), 1.0 - exp(-dt * 8.0))
