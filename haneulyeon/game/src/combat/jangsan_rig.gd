class_name JangsanRig extends PawRig
## 장산범: a long-armed thing under a curtain of white hair. Every strand hangs from its own pendulum.
const HAIR := ["Hair1", "Hair2", "Hair3", "Hair4", "Lock"]
var whirl := 0.0               # 1: spins with its hair flying
var _sw := PackedVector2Array()
var _sv := PackedVector2Array()
var _was := Vector3.INF
var _vel := Vector3.ZERO
var _spin := 0.0

func build() -> void:
	load_model("jangsan"); feel = true; quick = 1.15; _sw.resize(10); _sv.resize(10); param("glow_col", Color("a8d8ff"))

func _act(_sp: float, dt: float) -> void:
	if whirl > 0.0: _g[POS].y -= 0.10 * tall * whirl; _g[NECK].x -= 0.3 * whirl; _g[HEAD].x -= 0.2 * whirl
	_spin = lerpf(_spin, whirl, 1.0 - exp(-6.0 * dt))
	var p := global_position; var v := Vector3.ZERO if _was == Vector3.INF else (p - _was) / maxf(dt, 0.001); _was = p; var a := (v.limit_length(18.0) - _vel) * 4.0; _vel = _vel.lerp(v.limit_length(18.0), 1.0 - exp(-10.0 * dt))
	var B := global_basis.orthonormalized().inverse(); var lv := B * _vel; var la := (B * a).limit_length(20.0); var tail := Vector2.ZERO
	for i in 10:
		var s := -1.0 if i < 5 else 1.0; var j := i % 5; var back := float(j) * 0.25 if j < 4 else -0.3
		# a strand lags behind the body, flies out when it turns, and breathes with the wind
		var w := Vector2(-lv.z * 0.050 * -1.0 - la.z * 0.012 * -1.0, lv.x * -0.040 - la.x * 0.010 + s * (0.05 * absf(sway) + 1.05 * _spin) + sway * 0.10 * (1.0 - back)); w += Vector2(0.045 * sin(tm * 1.7 + i * 1.3), 0.035 * sin(tm * 1.3 + i * 2.1)) + Vector2(0.05 * sin(tm * 3.1 + i), 0) * clampf(_vel.length() * 0.3, 0.0, 1.0)
		w = Vector2(clampf(w.x, -0.9, 0.9), clampf(w.y, -1.3, 1.3) if s * w.y > 0.0 else clampf(w.y, -0.16, 0.16)); var f := (w - _sw[i]) * 46.0 - _sv[i] * 6.5; _sv[i] += f * minf(dt, 0.033); _sw[i] += _sv[i] * minf(dt, 0.033)
		if s * _sw[i].y < -0.18: _sw[i].y = -0.18 * s; _sv[i].y = 0.0
		sk.set_bone_pose_rotation(id[("Left" if s < 0.0 else "Right") + HAIR[j]], Quaternion.from_euler(Vector3(_sw[i].x, 0, _sw[i].y))); tail += _sw[i]
