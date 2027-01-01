class_name CrabRig extends BeastRig
## 갑옷게: six legs in two alternating threes, one claw as a shield and a hammer, eyes that look round its edge.
var ph := 0.0
var _plume := Vector3.ZERO

func build() -> void: load_model("crab")

func tick(sp: float, dt: float) -> void:
	tm += dt; var amp := clampf(sp / 2.0, 0.0, 1.0) * (1.0 - limp); ph += dt * clampf(4.5 + sp * 2.6, 0.0, 24.0) * (1.0 if sp > 0.15 else 0.0)
	var k := ease_to(11.0, dt); var hard := ease_to(36.0, dt); var body := Vector3.ZERO; var lift := 0.025 * sin(ph * 2.0) * amp + 0.012 * sin(tm * 1.9) - 0.30 * limp
	var a := Vector3(0.05 * sin(tm * 1.7), 0.46 * guard, 0.0); var b := Vector3(0, 0.10 * guard, 0); var c := Vector3(0.0, -0.52 * guard, 0.0); var open := 0.10 + 0.10 * maxf(sin(tm * 1.3), 0.0)
	var s := Vector3(0.10 * sin(tm * 1.9 + 1.0), 0.12 * sin(tm * 1.1), 0.0); var snip := 0.18 + 0.18 * maxf(sin(tm * 2.7), 0.0); var mouth := 0.10 * sin(tm * 7.0)
	match act:
		"smash":
			if hit < 0.0: a = Vector3(1.35 * wind, 0.35 * wind, 0.0); c = Vector3(0.30 * wind, -0.35 * wind, 0.0); body.x = 0.17 * wind; lift += 0.05 * wind; open = 0.5 * wind
			else: k = hard; a = Vector3(-0.42, 0.30, 0.0); c = Vector3(-0.55, -0.30, 0.0); body.x = -0.15; lift -= 0.07; open = 0.0
		"sweep":
			if hit < 0.0: a = Vector3(0.05, -1.05 * wind, 0.0); c = Vector3(0.0, -0.45 * wind, 0.0); body.y = -0.38 * wind; open = 0.35 * wind
			else: k = hard; a = Vector3(-0.05, 1.25, 0.0); b = Vector3(0, 0.55, 0); c = Vector3(0, 0.15, 0); body.y = 0.42
		"bubbles":
			body.x = 0.22 * (wind if hit < 0.0 else maxf(1.0 - hit, 0.0)); a = Vector3(0.1, -0.35, 0.0); mouth = 0.45 * sin(tm * 34.0); s = Vector3(0.25, 0.35, 0.0); snip = 0.4 * absf(sin(tm * 11.0))
		"rush":
			if hit < 0.0: a = Vector3(-0.05, 0.46, 0.0); c = Vector3(0.0, -0.46, 0.0); body.x = 0.10 * wind; lift -= 0.07 * wind; amp = maxf(amp, 0.5); ph += dt * 16.0 * wind
			else: a = Vector3(0.05, 0.46, 0.0); c = Vector3(0.0, -0.46, 0.0); body.x = -0.10
	if limp > 0.01: a = a.lerp(Vector3(-0.35, -0.55, 0), limp); c = c.lerp(Vector3(-0.9, 0.0, 0.35), limp); s = s.lerp(Vector3(-0.3, 0.4, 0), limp); body = body.lerp(Vector3(0.05, 0.06 * sin(tm * 3.0), 0.10), limp)
	shift("Trunk", Vector3(0, lift, 0), k); to("Trunk", body + Vector3(0, 0, 0.035 * sin(ph) * amp), k)
	to("BigA", a, k); to("BigB", b, k); to("BigC", c, k); to("BigD", Vector3(0, 0, open), k)
	to("SmallA", s, k); to("SmallB", Vector3(0, 0.12 * sin(tm * 1.3), 0), k); to("SmallC", Vector3(0, -0.2, 0), k); to("SmallD", Vector3(snip, 0, 0), k)
	to("MouthL", Vector3(mouth, 0, 0.12 + mouth * 0.5)); to("MouthR", Vector3(mouth, 0, -0.12 - mouth * 0.5))
	for S: String in ["L", "R"]:
		var g := -1.0 if S == "L" else 1.0; to("Eye" + S, Vector3(0.10 * sin(tm * 2.1 + g) + 0.25 * body.x + 0.9 * limp, 0.16 * sin(tm * 0.9 + g), g * (-0.06 + 0.05 * sin(tm * 1.6 + g * 2.0)) - g * 0.5 * limp), k)
		for i in 3:
			var q := ph + PI * ((i + (1 if S == "R" else 0)) % 2); var up := maxf(cos(q), 0.0) * amp
			to("%s%da" % [S, i], Vector3(0, g * sin(q) * 0.30 * amp, g * (up * 0.34 + 0.42 * limp - lift * 0.9))); to("%s%db" % [S, i], Vector3(0, 0, g * (-up * 0.16 + 0.10 * limp)))
	var v := Vector3(-clampf(sp * 0.10, 0.0, 0.7) + 0.06 * sin(tm * 2.3) + body.x, -body.y, 0.07 * sin(tm * 1.7)); _plume = _plume.lerp(v, ease_to(6.0, dt)); to("Plume", _plume); to("Plume2", _plume * 0.9)
	to("Helm", Vector3(0.02 * sin(ph * 2.0) * amp, 0, 0.05 * sin(ph) * amp - 0.16 * limp), k)

func die(t: float) -> void:
	## over on its back, legs folded
	var x := clampf(t * 2.6, 0.0, 1.0); rotation.z = PI * x; position.y = sin(x * PI) * 0.7 + 1.02 * x; tm += 0.01
	for S: String in ["L", "R"]:
		var g := -1.0 if S == "L" else 1.0
		for i in 3: to("%s%da" % [S, i], Vector3(0, 0, g * 0.75 * x)); to("%s%db" % [S, i], Vector3(0, 0, -g * (1.35 + 0.12 * sin(t * 21.0 + i)) * x))
