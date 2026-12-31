class_name Zone extends Node3D
## A patch of ground that keeps acting for a while: whirlwinds, healing ponds, fire, falling arrows, enemy hazards.

static var live: Array[Zone] = []
var r := 3.0
var left := 3.0
var every := 0.5
var power := 0.5
var el := -1
var look := ""
var by: Node3D
var dmg := 0.0                 # hazard for the hero when greater than 0
var _t := 0.05
var _v := 0.0
var _beat := 0

static func make(h: Node3D, p: Vector3, rad: float, dur: float, step: float, pw: float, e: int, kind: String, hurts := 0.0) -> Zone:
	var z := Zone.new(); z.by = h; z.r = rad; z.left = dur; z.every = step; z.power = pw; z.el = e; z.look = kind; z.dmg = hurts
	G.main.add_child(z); z.global_position = p; live.append(z)
	if kind == "pond": Fx.rune(p, G.ELEM[e].col, rad, dur)
	if kind == "fire": Fx.rune(p, G.ELEM[e].col, rad, dur)
	return z

func tick(dt: float) -> void:
	left -= dt; _t -= dt; _v -= dt
	var c: Color = G.ELEM[el].col if el >= 0 else Color.WHITE; var p := global_position
	if look == "pull":
		for e: Foe in Hit.near(p, r + 1.0):
			var d := p - e.global_position; d.y = 0
			if d.length() > 0.7: e.drag(d.normalized() * minf(d.length() * 2.4, 5.0) * dt)
	if _v <= 0.0:
		var a := randf() * TAU; var q := p + Vector3(cos(a), 0, sin(a)) * r * sqrt(randf())
		match look:
			"fire": _v = 0.10; Fx.shape(2, "cone", Transform3D(Basis.from_scale(Vector3(0.5, randf_range(0.9, 1.7), 0.5)), q), c, 0.6, 1.0, 1.0, 1.2); Fx.motes(q + Vector3(0, 0.3, 0), c, 0, 0.7, 0.05, 0.7, -1.0)
			"pond": _v = 0.35; Fx.ripple(q + Vector3(0, 0.06, 0), 0.9)
			"rain":
				_v = 0.07; Fx.shape(6, "beam", Transform3D(Basis.looking_at(Vector3(0.12, -1, 0.05).normalized(), Vector3.RIGHT) * Basis.from_scale(Vector3(0.7, 0.7, 7.0)), q + Vector3(-0.8, 7, -0.3)), c, 0.28, 1.0, 1.0, 2.0); Fx.splash(q + Vector3(0, 0.1, 0), 0.7)
			"pull": _v = 0.3; Fx.leaves(p + Vector3(0, 0.6, 0), Color("a6e07c"), r * 0.7)
			_: _v = 0.5
	if _t <= 0.0:
		_t = every; _beat += 1
		if dmg > 0.0:
			var h := G.hero; var d := h.global_position - p
			if Vector2(d.x, d.z).length() < r and absf(d.y) < 1.6: h.damage(dmg, self, "zone")
		elif by is Hero:
			for e: Foe in Hit.near(p, r): Hit.on(by, e, power, el, "", _beat % 3 == 1)
			if look == "pond" and by.global_position.distance_to(p) < r + 0.6: by.heal(by.max_hp() * 0.028 + 12.0, true); Fx.motes(by.global_position + Vector3(0, 0.6, 0), Color("8dffb0"), 5, 0.8, 0.06, 0.7, -0.8)
			if look == "rain" or look == "pull": Sfx.play("splash_s" if look == "rain" else "swing", p, -6.0)
	if left <= 0.0: live.erase(self); queue_free()

static func tick_all(dt: float) -> void:
	for z in live.duplicate(): if is_instance_valid(z): z.tick(dt)

static func clear() -> void:
	for z in live: if is_instance_valid(z): z.queue_free()
	live.clear()
