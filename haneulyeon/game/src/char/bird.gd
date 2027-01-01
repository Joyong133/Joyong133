class_name Bird extends Puppet
## A puppet with a bill and wings: what people do with a hand he does with a folded wing, and when he is carried through the air the wings open.
var fly := false                 # someone moves him through the air
var _open := 0.0
var _beak := 0.0
var _flap := 0.0
var _flick := 0.0

func _process_modification_with_delta(dt: float) -> void:
	super(dt)
	var sk := get_skeleton(); if sk == null or not _id.has("Jaw"): return
	dt = minf(dt, 0.1); var up := fly or act in ["fly", "hop", "cheer", "dance_a", "surprised"]; _open = move_toward(_open, 1.0 if up else 0.0, dt * 6.0); _flap += dt * (15.0 if fly else 11.0)
	_beak = lerpf(_beak, _vis if voice > 0.0 else (0.55 if mood == "surprised" else 0.12 if mood in ["joy", "fun"] else 0.0), 1.0 - exp(-dt * 26.0)); sk.set_bone_pose_rotation(_id.Jaw, Quaternion(Vector3.RIGHT, -0.60 * _beak))
	_flick -= dt; if _flick < 0.0: _flick = randf_range(1.6, 4.5); _now["Tail"] = Vector3(0.55, 0, 0)
	_rot(sk, "Tail", Vector3(0.10 * sin(_clk * 1.1) + (0.20 if voice > 0.0 else 0.0) * sin(_clk * 9.0) - 0.20 * _open, 0.12 * sin(_clk * 0.7), 0), 1.0 - exp(-dt * 8.0)); _rot(sk, "Tail2", Vector3(0.10 * sin(_clk * 1.1 - 0.7) - 0.10 * _open, 0.10 * sin(_clk * 0.7 - 0.6), 0), 1.0 - exp(-dt * 6.0))
	var o := smoothstep(0.0, 1.0, _open); var q := sin(_flap); var q2 := sin(_flap - 0.9)
	for i in 2:
		var n: String = ["Left", "Right"][i]; var sg := -1.0 if i == 0 else 1.0; sk.set_bone_pose_scale(_id[n + "Arm"], Vector3.ONE * maxf(1.0 - o, 0.001)); sk.set_bone_pose_scale(_id[n + "Wing"], Vector3.ONE * maxf(o, 0.001))
		sk.set_bone_pose_rotation(_id[n + "Wing"], Quaternion.from_euler(Vector3(0.0, (1.0 - o) * 1.3 * sg, sg * (0.16 + 0.62 * q)))); sk.set_bone_pose_rotation(_id[n + "Wing2"], Quaternion.from_euler(Vector3(0.0, 0.0, sg * (0.10 + 0.55 * q2))))
