class_name Reach
extends SkeletonModifier3D
## Both hands go where something is, to hold it or to warm it, on top of whatever the body is doing.
var at := Vector3.ZERO           # in the world
var apart := 0.17                # from its middle to each palm
var under := 0.0                 # 0 the palms face it from the sides .. 1 they carry it from below
var want := 1.0
var hands := 3                   # 1 left, 2 right, 3 both
var _k := 0.0

static func of(m: CharModel) -> Reach:
	if m.has_meta("reach"): return m.get_meta("reach")
	var r := Reach.new(); m.skel.add_child(r); m.skel.move_child(r, m.look.get_index() + 1 if m.look else 0); m.set_meta("reach", r); return r      # before the springs: sleeves follow the arms

func _process_modification_with_delta(dt: float) -> void:
	_k = move_toward(_k, want, dt * 1.5)
	if _k < 0.002: return
	var sk := get_skeleton(); var o := sk.global_transform.affine_inverse() * at; var k := smoothstep(0.0, 1.0, _k)
	for s in 2:
		if not hands & (1 << s): continue
		var n := "Left" if s == 0 else "Right"; var x := -1.0 if s == 0 else 1.0
		var ua := sk.find_bone(n + "UpperArm"); var la := sk.find_bone(n + "LowerArm"); var ha := sk.find_bone(n + "Hand"); var mf := sk.find_bone(n + "MiddleProximal")
		if ua < 0 or la < 0 or ha < 0: continue
		var was := [sk.get_bone_pose_rotation(ua), sk.get_bone_pose_rotation(la), sk.get_bone_pose_rotation(ha)]
		var a := sk.get_bone_global_pose(ua); var b := sk.get_bone_global_pose(la); var c := sk.get_bone_global_pose(ha); var l1 := a.origin.distance_to(b.origin); var l2 := b.origin.distance_to(c.origin)
		# where the palm lies and how the hand is turned
		var side := Vector3(x, 0, 0).lerp(Vector3(x * 0.62, -0.78, 0.0), under).normalized(); var palm := o + side * apart; var nm := (o - palm).normalized()
		var f := (Vector3(0, 0.62, -0.78).lerp(Vector3(-x * 0.34, 0.16, -0.92), under)); f = (f - nm * f.dot(nm)).normalized()
		var w := palm - f * 0.085 - nm * 0.018; var d := w - a.origin; var L := clampf(d.length(), absf(l1 - l2) + 0.02, (l1 + l2) * 0.985); var u := d.normalized(); w = a.origin + u * L
		var pole := Vector3(x * 0.62, -1.0, 0.30); pole = (pole - u * pole.dot(u)).normalized(); var ca := clampf((l1 * l1 + L * L - l2 * l2) / (2.0 * l1 * L), -1.0, 1.0); var e := a.origin + u * l1 * ca + pole * l1 * sqrt(maxf(1.0 - ca * ca, 0.0))
		a.basis = Basis(Quaternion((b.origin - a.origin).normalized(), (e - a.origin).normalized())) * a.basis; sk.set_bone_global_pose(ua, a)
		b = sk.get_bone_global_pose(la); c = sk.get_bone_global_pose(ha); var v := (w - b.origin).normalized(); b.basis = Basis(Quaternion((c.origin - b.origin).normalized(), v)) * b.basis
		# the hand: fingers along f, palm towards the thing. Half of the turn is taken by the forearm
		var r0 := sk.get_bone_global_rest(ha); var f0 := (sk.get_bone_global_rest(mf).origin - r0.origin).normalized() if mf >= 0 else Vector3(x, 0, 0); var n0 := Vector3.DOWN; n0 = (n0 - f0 * n0.dot(f0)).normalized()
		var q := Basis(f, nm, f.cross(nm)) * Basis(f0, n0, f0.cross(n0)).transposed() * r0.basis.orthonormalized()
		var now := (b.basis * sk.get_bone_rest(ha).basis) * (r0.basis.orthonormalized().inverse() * n0); now = now - v * now.dot(v); var to := nm - v * nm.dot(v)
		if now.length() > 0.1 and to.length() > 0.1: b.basis = Basis(v, now.signed_angle_to(to, v) * 0.5) * b.basis
		sk.set_bone_global_pose(la, b); c = sk.get_bone_global_pose(ha); c.basis = q; sk.set_bone_global_pose(ha, c)
		var i := 0
		for bone in [ua, la, ha]: sk.set_bone_pose_rotation(bone, was[i].slerp(sk.get_bone_pose_rotation(bone), k)); i += 1
