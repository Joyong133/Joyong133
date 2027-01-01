class_name SnowRig extends BeastRig
## 눈뭉치: trots on two lumps of snow, pulls them in to roll; the gourd on its head has to keep up.
var roll := 0.0
var rolling := 0.0
var mood := 0.0                # 1: angry
var _blink := 1.5
var _cap := 0.0
var ph := 0.0

func build() -> void: load_model("snowball")

func tick(sp: float, dt: float) -> void:
	tm += dt; var go := act == "roll" and hit >= 0.0; rolling = lerpf(rolling, 1.0 if go else 0.0, ease_to(12.0, dt)); ph += dt * (5.0 if sp > 0.3 else 0.0)
	if go: roll += maxf(sp, 3.0) * dt / (0.44 * maxf(global_basis.y.length(), 0.01))
	else: roll = lerpf(roll, roundf(roll / TAU) * TAU, ease_to(8.0, dt))
	var w := sin(ph * 2.0) if sp > 0.3 else 0.0; var y := 0.05 * absf(w) + 0.010 * sin(tm * 2.0); var sq := 1.0 + 0.018 * sin(tm * 2.0) + 0.05 * absf(w); var tilt := Vector3(0, 0, 0.10 * w); var arm := 0.35 * sin(tm * 2.6); var mouth := Vector3(1.0, 0.55, 1.0); var k := ease_to(14.0, dt)
	match act:
		"roll":
			if hit < 0.0: sq = 1.0 - 0.16 * wind; tilt = Vector3(0.35 * wind, 0, 0.04 * sin(tm * 34.0) * wind); arm = 1.0 * wind; mouth = Vector3(0.8, 1.5, 1.0)
		"toss":
			if hit < 0.0: tilt = Vector3(0.30 * wind, 0, 0); arm = 1.5 * wind; y += 0.05 * wind; mouth = Vector3(0.7, 1.3, 1.0)
			else: var e := exp(-hit * 5.0); tilt = Vector3(-0.45 * e, 0, 0); arm = -0.8 * e; y += 0.25 * sin(clampf(hit / 0.3, 0.0, 1.0) * PI); mouth = Vector3(1.3, 1.6, 1.0)
	if limp > 0.0: tilt = Vector3(0.10 * sin(tm * 3.0), 0, 0.14 * sin(tm * 2.3)); sq = 0.90; arm = -0.5; mouth = Vector3(0.8, 0.7, 1.0)
	to("Trunk", Vector3(tilt.x - roll, 0, tilt.z), 1.0 if rolling > 0.02 else k); shift("Trunk", Vector3(0, y - 0.03 * rolling, 0), k); size("Trunk", Vector3(1.0 / sqrt(sq), sq, 1.0 / sqrt(sq)))
	_cap = lerpf(_cap, 0.16 * rolling + y + (sq - 1.0) * 0.8 + 0.10 * absf(sin(tm * 11.0)) * rolling, ease_to(16.0, dt)); shift("Cap", Vector3(0, _cap, 0)); to("Cap", Vector3(tilt.x * 0.9 * (1.0 - rolling), 0, tilt.z + 0.14 * sin(tm * 13.0) * rolling), k)
	for S: String in ["Left", "Right"]:
		var s := -1.0 if S == "Left" else 1.0; to(S + "Twig", Vector3(0.2 * sin(tm * 3.0 + s), 0, s * arm), k); size(S + "Foot", Vector3.ONE * (1.0 - rolling)); shift(S + "Foot", Vector3(0, 0.07 * maxf(w * s, 0.0), 0.06 * w * s), k)
		to(S + "Brow", Vector3(0, 0, s * lerpf(-0.10, 0.50, mood)), k); shift(S + "Brow", Vector3(0, -0.018 * mood, 0), k)
	_blink -= dt; if _blink < -0.12: _blink = randf_range(1.2, 4.5)
	var e := 0.12 if _blink < 0.0 or limp > 0.0 else 1.0; size("LeftEye", Vector3(1, e, 1)); size("RightEye", Vector3(1, e, 1)); size("Mouth", mouth)

func die(t: float) -> void:
	var q := maxf(1.0 - t * 1.1, 0.08); size("Trunk", Vector3(1.0 + t * 0.5, q, 1.0 + t * 0.5)); shift("Trunk", Vector3(0, -0.36 * (1.0 - q), 0)); shift("Cap", Vector3(0, -0.66 * (1.0 - q), 0)); for S in ["LeftTwig", "RightTwig", "LeftBrow", "RightBrow"]: size(S, Vector3.ONE * maxf(1.0 - t, 0.01))
