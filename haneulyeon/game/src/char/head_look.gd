class_name HeadLook
extends SkeletonModifier3D
## Turns head and neck toward a world point, inside comfortable limits.
var target := Vector3.ZERO
var on := false
var w := 0.0
var _yaw := 0.0
var _pitch := 0.0

func _process_modification_with_delta(dt: float) -> void:
	var sk := get_skeleton()
	if sk == null: return
	var h := sk.find_bone("Head"); var n := sk.find_bone("Neck")
	if h < 0: return
	var want := 0.0
	if on:
		var chest := sk.global_transform * sk.get_bone_global_pose(sk.find_bone("UpperChest"))
		var hp := (sk.global_transform * sk.get_bone_global_pose(h)).origin
		var d := chest.basis.orthonormalized().inverse() * (target - hp)
		var yaw := atan2(-d.x, -d.z); var pitch := atan2(d.y, Vector2(d.x, d.z).length())
		if absf(yaw) < 1.75: want = 1.0
		var k := 1.0 - exp(-dt * 7.0)
		_yaw = lerpf(_yaw, clampf(yaw, -1.1, 1.1), k); _pitch = lerpf(_pitch, clampf(pitch, -0.5, 0.5), k)
	w = lerpf(w, want, 1.0 - exp(-dt * 6.0))
	if w < 0.01: return
	for q in [[n, 0.4], [h, 0.6]]:
		var i: int = q[0]; var f: float = q[1] * w
		sk.set_bone_pose_rotation(i, Quaternion(Vector3.UP, _yaw * f) * Quaternion(Vector3.RIGHT, _pitch * f) * sk.get_bone_pose_rotation(i))
