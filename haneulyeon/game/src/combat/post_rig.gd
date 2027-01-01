class_name PostRig extends BeastRig
## 언장승: a guardian post that hops, leans back and lets itself fall. Ice holds it together until somebody breaks it.
var ice := 1.0
var ph := 0.0
var _ice := 1.0
var _up := 0.0
var _tilt := Vector3.ZERO
var hop := 0.0                 # height of the hop at this moment, metres

func build() -> void: load_model("jangseung"); param("glow_col", Color("8fe6ff"))

func tick(sp: float, dt: float) -> void:
	tm += dt; var go := sp > 0.3; var f := 2.1 if go else 0.0
	if go or fposmod(ph, 1.0) > 0.06: ph += dt * (f if go else 2.1)
	else: ph = 0.0
	var q := fposmod(ph, 1.0); var up := maxf(sin(clampf((q - 0.12) / 0.76, 0.0, 1.0) * PI), 0.0); var y := 0.34 * up; var tilt := Vector3(-0.14 * sin(q * TAU) if go else 0.0, 0.0, 0.10 * (1.0 if int(ph) % 2 == 0 else -1.0) * up); var sq := 1.0 - 0.10 * maxf(1.0 - absf(q - 0.02) * 11.0, 0.0) * (1.0 if go else 0.0)
	var arm := Vector3(0.25 * sin(tm * 1.9), 0, 0.10 * sin(tm * 1.3)) + Vector3(0, 0, 0.55) * up; var hand := Vector3(0.2 * sin(tm * 2.3), 0, 0); var crown := Vector3(0.04 * sin(tm * 1.4), 0.10 * sin(tm * 0.7), 0.03 * sin(tm * 1.1)); var jaw := 0.10 + 0.10 * absf(sin(tm * 6.5)) * up; var post := Vector3(0.03 * sin(tm * 1.2), 0, 0.02 * sin(tm * 0.9)); var k := ease_to(14.0, dt)
	match act:
		"stomp":
			if hit < 0.0: y = -0.02; sq = 1.0 - 0.16 * wind; tilt = Vector3(-0.10 * wind, 0, 0.03 * sin(tm * 30.0) * wind); arm = Vector3(0, 0, 1.9 * wind); jaw = 0.5 * wind
			else: y = 2.1 * maxf(sin(clampf(hit / 0.62, 0.0, 1.0) * PI), 0.0); tilt = Vector3(0.10 - 0.3 * clampf(hit / 0.62, 0.0, 1.0), 0, 0); arm = Vector3(0, 0, 1.9 if hit < 0.62 else 0.5); sq = 1.0 if hit < 0.62 else 1.0 - 0.22 * exp(-(hit - 0.62) * 9.0); jaw = 0.5; k = ease_to(40.0, dt)
		"fall":
			if hit < 0.0: tilt = Vector3(0.34 * wind, 0, 0.05 * sin(tm * 26.0) * wind); arm = Vector3(0.9 * wind, 0, 1.3 * wind); jaw = 0.55 * wind
			else:
				var a := clampf(hit / 0.24, 0.0, 1.0); var b := smoothstep(1.55, 2.1, hit); var bump := 0.10 * absf(sin((hit - 0.24) * 16.0)) * exp(-(hit - 0.24) * 7.0) if hit > 0.24 else 0.0; tilt = Vector3(lerpf(0.34, -1.50, a * a) + bump, 0, 0.0) * (1.0 - b); y = 0.24 * a * (1.0 - b) + 0.5 * sin(b * PI); arm = Vector3(2.4, 0, 0.9) * (1.0 - b); jaw = 0.5; k = ease_to(44.0 if b <= 0.0 else 16.0, dt)
				if hit > 0.5 and b <= 0.0: arm += Vector3(0.35 * sin(tm * 13.0), 0, 0.3); hand = Vector3(0.4 * sin(tm * 15.0), 0, 0)
		"shards":
			if hit < 0.0: crown.x = 0.20 * wind; post.x = 0.12 * wind; arm = Vector3(-0.5 * wind, 0, 1.5 * wind); jaw = 0.75 * wind
			else: var e := exp(-hit * 4.0); crown.x = -0.30 * e; post.x = -0.20 * e; arm = Vector3(1.5 * e, 0, 0.5); jaw = 0.7 * e
	if limp > 0.0: tilt = Vector3(0.10 * sin(tm * 2.3), 0, 0.16 * sin(tm * 3.1)) * limp; y = 0.0; arm = Vector3(0.1, 0, -0.1); crown = Vector3(-0.15, 0.3 * sin(tm * 4.0), 0.1 * sin(tm * 5.0)); jaw = 0.35
	hop = y; to("Base", tilt, k); shift("Base", Vector3(0, y, 0), 1.0 if act == "" else k); size("Base", Vector3(1.0 / sqrt(sq), sq, 1.0 / sqrt(sq))); to("Post", post, k); to("Crown", crown, k); to("Jaw", Vector3(-jaw * 0.35, 0, 0), ease_to(20.0, dt)); shift("Jaw", Vector3(0, -0.07 * jaw, 0), ease_to(20.0, dt)); to("Hat", Vector3(0.05 * sin(tm * 3.0) + 0.14 * up, 0, 0.04 * sin(tm * 2.2)), k); shift("Hat", Vector3(0, 0.10 * up * (1.0 if act == "" else 0.3), 0), k)
	for S: String in ["Left", "Right"]:
		var s := -1.0 if S == "Left" else 1.0; to(S + "Arm", Vector3(arm.x, 0, arm.z * s), k); to(S + "Hand", Vector3(hand.x, 0, 0.25 * s * arm.z), k)
	_ice = lerpf(_ice, ice, ease_to(10.0, dt)); for b in ["ShellA", "ShellB", "ShellC"]: size(b, Vector3.ONE * _ice)
	glow(dt)

func die(t: float) -> void:
	tm += 0.016; var a := clampf(t * 2.2, 0.0, 1.0); to("Base", Vector3(1.50 * a * a, 0, 0)); shift("Base", Vector3(0, 0.24 * a, 0))
