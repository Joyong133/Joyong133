class_name StoneRig extends BeastRig
## 불돌: a lump of lava with a temper. Sits on two stubs, pulls them in to roll, swells before it bursts.
var roll := 0.0
var rolling := 0.0
var swell := 0.0
var sleep := 1.0
var _blink := 1.0
var _hop := 0.0

func build() -> void: load_model("buldol"); param("glow_col", Color("ff8a3a"))

func tick(sp: float, dt: float) -> void:
	tm += dt; rolling = lerpf(rolling, 1.0 if sp > 1.0 else 0.0, ease_to(9.0, dt)); _hop = maxf(_hop - dt * 2.6, 0.0)
	if sp > 1.0: roll += sp * dt / 0.50
	else: roll = lerpf(roll, roundf(roll / TAU) * TAU, ease_to(7.0, dt))
	var bob := (0.018 * sin(tm * 1.6) * sleep + 0.02 * absf(sin(tm * 4.0)) * (1.0 - sleep)) * (1.0 - rolling); var q := 1.0 + swell * (0.16 + 0.07 * sin(tm * 34.0))
	to("Trunk", Vector3(-roll, 0, 0.05 * sin(tm * 2.0) * (1.0 - rolling))); shift("Trunk", Vector3(0, bob + 0.5 * (q - 1.0) + sin(_hop * PI) * 0.35, 0)); size("Trunk", Vector3(q, q * (1.0 - 0.03 * sin(tm * 1.6) * sleep), q))
	for S: String in ["L", "R"]: size("Foot" + S, Vector3.ONE * (1.0 - rolling)); shift("Foot" + S, Vector3(0, sin(_hop * PI) * 0.35, 0))
	_blink -= dt; if _blink < -0.13: _blink = randf_range(1.2, 4.0)
	var shut := maxf(sleep, 1.0 if _blink < 0.0 else 0.0); var k := ease_to(22.0, dt); to("LidL", Vector3(-1.15 * shut, 0, 0), k); to("LidR", Vector3(-1.15 * shut, 0, 0), k)
	var f := (1.0 - 0.85 * rolling) * clampf(heat, 0.0, 1.0) * (1.0 - 0.55 * sleep); size("Fire", Vector3(f, f * (1.0 + 0.16 * sin(tm * 15.0) + 0.10 * sin(tm * 23.0) + swell * 0.6), f)); to("Fire", Vector3(0.12 * sin(tm * 7.0), tm * 0.6, 0.12 * sin(tm * 6.1)))
	glow(dt)

func die(t: float) -> void: size("Trunk", Vector3.ONE * maxf(1.0 - t * 0.15, 0.1))
