class_name BoarRig extends BeastRig
## Procedural gait for the four-legged boar: diagonal trot, gallop, pawing before a charge.
var ph := 0.0

func build() -> void: load_model("boar")

func tick(sp: float, dt: float) -> void:
	tm += dt; var run := clampf((sp - 4.0) / 4.0, 0.0, 1.0); var amp := clampf(sp / 3.0, 0.0, 1.0) * lerpf(0.42, 0.75, run); var paw := 1.0 if act == "charge" and hit < 0.0 else 0.0
	ph += dt * lerpf(6.0 + sp * 1.1, 17.0, run) * (1.0 if sp > 0.15 else 0.0)
	for l: Array in [["LeftFront", 0.0, 0.0], ["RightFront", PI, 0.5], ["LeftBack", PI, 2.7], ["RightBack", 0.0, 3.2]]:
		var a: float = ph + lerpf(l[1], l[2], run); var s := sin(a) * amp; var k := maxf(cos(a), 0.0) * amp
		if paw > 0.0 and l[0] == "RightFront": s = sin(tm * 11.0) * 0.55; k = maxf(cos(tm * 11.0), 0.0) * 0.9
		var back: bool = String(l[0]).ends_with("Back"); to(l[0] + "Up", Vector3(s, 0, 0)); to(l[0] + "Low", Vector3(k * (1.1 if back else -1.2), 0, 0))
	to("Chest", Vector3(sin(ph * (1.0 if run > 0.5 else 2.0)) * 0.05 * amp * 2.0 - paw * 0.10, 0, 0)); to("Head", Vector3(-sin(ph * 2.0) * 0.05 * amp - paw * 0.32 - run * 0.18 + sin(tm * 1.3) * 0.05 * (1.0 - amp), sin(tm * 0.7) * 0.2 * (1.0 - amp) * (1.0 - paw), 0)); to("Tail", Vector3(0.2, sin(tm * 6.0) * 0.4, 0))
	shift("Hips", Vector3(0, absf(sin(ph)) * 0.05 * amp - paw * 0.03, 0))
