class_name StrawRig extends BeastRig
## 그슨새: a rain cape of straw that nobody wears. Three tiers follow each other round, two arms of twisted rope.
var turn := 0.0
var _puff := 0.0
var _blink := 1.0
var _mouth := 0.0

func build() -> void: load_model("straw"); param("glow_col", Color("7dffc8"))

func tick(sp: float, dt: float) -> void:
	tm += dt; var k := ease_to(8.0, dt); var hard := ease_to(26.0, dt); var lean := -clampf(sp * 0.075, 0.0, 0.5); var puff := 0.06 * sin(tm * 2.2); var mouth := 0.0; var L := Vector3(0.10 * sin(tm * 1.6), 0.0, 0.10 + 0.08 * sin(tm * 1.3)); var R := Vector3(0.10 * sin(tm * 1.6 + 2.0), 0.0, 0.10 + 0.08 * sin(tm * 1.3 + 1.6)); var bend := 0.10
	match act:
		"dive":
			mouth = 1.0
			if hit < 0.0: puff = 0.9 * wind; L = Vector3(0.9, 0.0, 1.5) * wind; R = L; lean = 0.25 * wind
			else: k = hard; puff = -0.25 if hit < 0.25 else 1.3; L = Vector3(1.3, 0, 0.5) if hit < 0.25 else Vector3(0.3, 0, 1.2); R = L; lean = -0.5 if hit < 0.25 else 0.0
		"spin":
			mouth = 1.0; var w := wind if hit < 0.0 else 1.0; puff = 1.4 * w; L = Vector3(0, 0, 1.25) * w; R = L; bend = 0.05; lean = 0.0
			turn += dt * (5.0 * wind if hit < 0.0 else 17.0 * clampf((1.75 - hit) * 3.0, 0.0, 1.0))
		"darts":
			mouth = 1.0
			if hit < 0.0: L = Vector3(-0.3, 0.9, 0.9) * wind; R = L; lean = 0.22 * wind; puff = 0.5 * wind
			else: k = hard; L = Vector3(1.25, -0.5, 0.35); R = L; lean = -0.30
	if act != "spin": turn = lerp_angle(turn, 0.0, ease_to(5.0, dt))
	if limp > 0.0: lean = 0.0; puff = -0.3; L = Vector3(0, 0, -0.15); R = L
	_puff = lerpf(_puff, puff, k); _mouth = lerpf(_mouth, mouth, ease_to(10.0, dt)); var q := 1.0 + 0.28 * _puff
	to("Low", Vector3(lean * 0.9 + 0.04 * sin(tm * 1.9), turn + 0.10 * sin(tm * 1.1), 0.05 * sin(tm * 1.5))); size("Low", Vector3(q, 1.0 - 0.10 * _puff, q)); size("Mid", Vector3(1.0 / q * (1.0 + 0.12 * _puff), 1.0 / (1.0 - 0.10 * _puff), 1.0 / q * (1.0 + 0.12 * _puff)))
	to("Mid", Vector3(-lean * 0.25 + 0.03 * sin(tm * 1.9 - 0.8), 0.10 * sin(tm * 1.1 - 0.9), 0.04 * sin(tm * 1.5 - 0.8)), k); to("Top", Vector3(-lean * 0.35 + 0.05 * sin(tm * 1.3), 0.14 * sin(tm * 0.8), 0.06 * sin(tm * 1.5 - 1.6)), k)
	to("Tuft", Vector3(-lean * 1.2 + 0.10 * sin(tm * 2.6), 0, 0.10 * sin(tm * 2.1)), ease_to(5.0, dt))
	for S: String in ["L", "R"]:
		var g := -1.0 if S == "L" else 1.0; var v := L if S == "L" else R; to("Arm%s0" % S, Vector3(v.x, v.y * g, v.z * g), k)
		for i in range(1, 4): to("Arm%s%d" % [S, i], Vector3(v.x * 0.35 + bend * sin(tm * 2.0 - i * 0.8), 0, g * (v.z * 0.22 + 0.06 * sin(tm * 1.7 - i * 0.9))), k)
	_blink -= dt; if _blink < -0.14: _blink = randf_range(1.5, 4.5)
	var e := 1.0 if _blink > 0.0 else 0.08
	if limp > 0.0: e = 0.15
	size("EyeL", Vector3(1, e * (1.0 + 0.35 * _mouth), 1)); size("EyeR", Vector3(1, e * (1.0 + 0.35 * _mouth), 1)); size("Mouth", Vector3(1.0 + 0.10 * _mouth, 1.0 + 1.1 * _mouth, 1))

func die(t: float) -> void:
	## the light goes out and an empty cape sinks to the ground
	position.y = maxf(position.y - 0.022 - t * 0.02, -0.25); var x := clampf(t * 1.6, 0.0, 1.0); size("Low", Vector3(1.0 + 0.35 * x, 1.0 - 0.45 * x, 1.0 + 0.35 * x)); size("EyeL", Vector3(1, 1.0 - x, 1)); size("EyeR", Vector3(1, 1.0 - x, 1)); size("Mouth", Vector3(1, 1.0 - x, 1)); to("Top", Vector3(0.0, 0.0, 0.5 * x)); to("ArmL0", Vector3(0, 0, 0.35 * x)); to("ArmR0", Vector3(0, 0, -0.35 * x))
