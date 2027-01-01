class_name Arts
## Strikes, elemental skills and bursts of the companions.

static func strike(h: Hero, x: Array) -> void:
	var el: int = h.info().el; var how: String = x[5] if x.size() > 5 else ""; var pw: float = x[1]
	match x[2]:
		"arc": Hit.arc(h, x[3] * (1.12 if h.buffs.has("flame") else 1.0), x[4], pw * (1.25 if h.buffs.has("flame") else 1.0), el, how)
		"line": Hit.line(h, x[3], x[4], pw * (1.25 if h.buffs.has("flame") else 1.0), el, how)
		"ring":
			Hit.area(h, h.global_position + h.fwd() * 0.8, x[3], pw, el, how)
			if how != "": var p := h.global_position + h.fwd() * 1.0; Fx.ring(p, G.ELEM[el].col, x[3]); Fx.dust(p, 1.6); Sfx.play("slam", p); G.rig.shake = 0.25; G.rumble("both", 0.6, 0.1)
		"shot", "pierce":
			var from := h.global_position + Vector3(0, 1.38, 0) + h.fwd() * 0.55
			var d := aim(h, from).rotated(Vector3.UP, deg_to_rad(x[4]))
			var big: bool = x[2] == "pierce"
			Shot.fire(from, d * x[3], {look = "arrow", power = pw, el = el, by = h, pierce = big, life = 1.6, drop = 0.0 if h.target else 3.0, radius = 0.42 if big else 0.32, home = 0.0 if big or x[4] != 0 else 6.0})
			Sfx.play("bow" if not big else "bow_big", from); Fx.motes(from, G.ELEM[el].col, 1, 0.3, 0.045, 0.6, 0.0); G.rumble("right", 0.4, 0.05)
			if big: Fx.shape(6, "beam", Transform3D(Basis.looking_at(d, Vector3.UP) * Basis.from_scale(Vector3(1.4, 1.4, 14)), from), G.ELEM[el].col, 0.4, 1.0, 1.0, 1.6)
		"gun", "cannon":            # powder, smoke and a ball too fast to see
			var from := muzzle(h); var d := aim(h, from).rotated(Vector3.UP, deg_to_rad(x[4])); var big: bool = x[2] == "cannon"
			Shot.fire(from, d * x[3], {look = "ball", power = pw, el = el, by = h, pierce = big, life = 0.42, radius = 0.45 if big else 0.34, how = how}); flash(from, d, big)
		"tide":                     # an arc that throws up the water
			var q := h.global_position + h.fwd() * 1.7; Hit.arc(h, x[3], x[4], pw, el, how); Fx.crown(q, G.ELEM[el].col, 1.15, 2.1, 0.7); Fx.ring(q, G.ELEM[el].col, 2.6); Fx.splash(q, 1.3); Sfx.play("splash", q, -3.0); G.rig.shake = 0.2; G.rumble("right", 0.6, 0.1)
		"hurl":
			var from := h.global_position + Vector3(0, 1.45, 0) + h.fwd() * 0.7; var d := aim(h, from)
			Shot.fire(from, d * x[3], {look = "jaksal", power = pw, el = el, by = h, pierce = true, life = 0.50, radius = 0.55, how = how}); Sfx.play("bow_big", from); Sfx.play("swing_big", from); G.rumble("right", 0.7, 0.08)
			Fx.shape(3, "quad", Transform3D(Basis(), from), G.ELEM[el].col, 0.25, 0.4, 1.3, 1.2)
		"wave":
			var from := h.global_position + Vector3(0, 1.0, 0) + h.fwd() * 0.6; var d := aim(h, from).rotated(Vector3.UP, deg_to_rad(x[4]))
			Shot.fire(from, d * 17.0, {look = "wave", power = pw, el = el, by = h, pierce = true, life = x[3] / 17.0, radius = 0.75 if x[3] < 18 else 1.2, how = how})

static func muzzle(h: Hero) -> Vector3:
	var g := Gear.mainhand(h.model); var p := h.global_position + Vector3(0, 1.36, 0) + h.fwd() * 0.85
	if g == null or not g.is_visible_in_tree(): return p
	var q := g.global_transform * Vector3(0, 1.10, 0.02); return q if q.distance_to(p) < 0.9 else p

static func flash(p: Vector3, d: Vector3, big := false, far := false) -> void:
	var k := 1.7 if big else 1.0; Fx.shape(3, "quad", Transform3D(Basis(), p + d * 0.12), Color("fff0c8"), 0.14, 0.5 * k, 1.25 * k, 2.0); Fx.shape(6, "beam", Transform3D(Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT) * Basis.from_scale(Vector3(1.5 * k, 1.5 * k, (1.7 if not big else 16.0))), p), Color("ffd98a"), 0.13 if not big else 0.35, 1.0, 1.0, 2.0)
	Fx.motes(p + d * 0.2, Color("ffd27a"), 1, 0.25, 0.035 * k, 0.9 * k, 0.4); Fx.motes(p + d * 0.5, Color(0.86, 0.88, 0.94, 0.55), 3, 1.1, 0.20 * k, 0.55 * k, -0.25, "motes", false); Fx.light(p, Color("ffd9a0"), 8.0 * k, 0.16); Sfx.play("gun_big" if big else "gun", p); if not far: G.rumble("right", 0.9 if big else 0.55, 0.08); G.rig.shake = maxf(G.rig.shake, 0.22 if big else 0.06)
	if big: Fx.ring(p - Vector3(0, 1.25, 0), Color("ffe6b0"), 2.2)

static func roar(h: Hero, dt: float) -> void:
	## 범울음: the match burns down, then the mountain answers
	var t := h._mt; h._mt += dt; h._inv = 0.3; h.velocity = Vector3(G.damp(h.velocity.x, 0.0, 9.0, dt), -2.0 if h.is_on_floor() else h.velocity.y - Hero.GRAV * dt, G.damp(h.velocity.z, 0.0, 9.0, dt)); h._walk(dt); var c := Color("dfe8ff")
	if t < 0.55:
		if int(t / 0.07) != int(h._mt / 0.07): var p := muzzle(h); Fx.motes(p, Color("ffe2a0"), 1, 0.3, 0.05, 0.9, 0.0, "motes", true, 3.0); Fx.shape(3, "quad", Transform3D(Basis(), p), c, 0.16, 0.9, 0.15, 1.3)
		if h._mt >= 0.55:
			var p := muzzle(h); var d := h.fwd(); h.model.play("rifle_fire", 0.03, 0.75, 0.0, true); flash(p, d, true); Baekho.spring(h, p, d, 3.4); h.velocity = -d * 8.0; G.rig.shake = 0.4; G.rumble("both", 1.0, 0.2); Fx.dust(h.global_position, 1.6)
	if h._mt > 1.55: h._mv = {}; h._state(Hero.GROUND); h._air = 0.0

static func aim(h: Hero, from: Vector3) -> Vector3:
	if h.target and is_instance_valid(h.target): return (h.target.mid() - from).normalized()
	return (h.fwd() + Vector3(0, 0.03, 0)).normalized()

static func _go(h: Hero, m: Dictionary) -> void:
	h.start(m); h._inv = maxf(h._inv, 0.25)

static func skill(h: Hero) -> void:
	var w := h.info(); var c: Color = G.ELEM[w.el].col; var o := h.global_position
	h.cd[h.cur] = w.cd; h.model.express("angry"); Sfx.play("skill_" + G.ELEM[w.el].id, o); Fx.glint(h, c)
	match h.cur:
		"hani":
			_go(h, {a = "sworddash", s = 1.35, from = 0.0, hit = [], end = 0.72, stop = 1.05, go = [0.02, 0.36, 15.0], fx = [[0.05, 10, 1, 1.5], [0.28, -14, -1, 1.6]], call = [0.30, func():
				var p := h.global_position + h.fwd() * 1.6; Fx.whirl(p, c, 2.4, 3.2, 1.3); Fx.spirit(0, p, 3.6, 1.4); Fx.leaves(p + Vector3(0, 0.8, 0), Color("a6e07c"), 2.6, 3); Zone.make(h, p, 3.6, 1.2, 0.3, 0.55, w.el, "pull")]})
			h._inv = 0.45
		"danhwi":
			_go(h, {a = "staff1", s = 1.6, hit = [], end = 1.5, stop = 2.1, go = [0.3, 1.0, 5.0], fx = [[0.45, 2, 1, 1.8], [0.80, -3, 1, 1.9]], armor = true, call = [0.60, func():
				Hit.area(h, h.global_position, 4.2, 2.0, w.el, "push"); Fx.blast(h.global_position, c, 4.2); Fx.rune(h.global_position, c, 2.4, 1.0); h.buffs.flame = [10.0, 1.0]; G.rig.shake = 0.3; G.rumble("both", 0.8, 0.15)]})
		"seolha":
			_go(h, {a = "cast_in", s = 0.9, hit = [], end = 0.50, stop = 0.62, go = [0, 0, 0], fx = [], call = [0.40, func():
				Fx.ring(h.global_position, c, 4.0, 0.7); Fx.crown(h.global_position, c, 2.5, 1.5, 0.8); Fx.splash(h.global_position, 1.6); Hit.area(h, h.global_position, 4.0, 1.3, w.el); Zone.make(h, h.global_position, 4.0, 8.0, 1.0, 0.35, w.el, "pond")]})
		"eunbyeol":
			_go(h, {a = "pound", s = 1.45, from = 0.30, hit = [], end = 1.45, stop = 2.0, go = [0.5, 0.9, 5.0], fx = [[0.82, 85, 1, 1.5]], armor = true, call = [0.93, func():
				var p := h.global_position + h.fwd() * 0.9; Hit.area(h, p, 4.0, 2.1, w.el, "push"); Fx.blast(p, c, 3.8); Fx.rune(p, c, 2.8, 1.1); h.give_shield(h.max_hp() * 0.42, 12.0); Sfx.play("slam", p); G.rig.shake = 0.35; G.rumble("both", 0.9, 0.15)]})
		"mujin":
			_go(h, {a = "cast", s = 0.75, hit = [], end = 0.5, stop = 0.58, go = [0, 0, 0], fx = [[0.1, 60, 1, 1.3]], call = [0.30, func():
				var p: Vector3 = h.target.global_position if h.target else h.global_position + h.fwd() * 3.5
				p.y = maxf(G.world.height(p.x, p.z), h.global_position.y - 2.0) if absf(G.world.height(p.x, p.z) - h.global_position.y) < 3.0 else h.global_position.y
				Fx.rune(p, c, 3.2, 1.6); Rock.raise(h, p, 10.0); Hit.area(h, p, 3.2, 1.9, w.el, "up")]})

		"hojin":
			_go(h, {a = "rifle_fire", s = 1.2, hit = [], end = 0.70, stop = 1.05, go = [0.02, 0.34, -12.5], fx = [], call = [0.08, func():
				var from := muzzle(h); var d := aim(h, from); var p: Vector3 = h.target.mid() if h.target else from + d * 6.5
				for a: float in [-0.10, 0.0, 0.10]: Shot.fire(from, d.rotated(Vector3.UP, a) * 60.0, {look = "ball", power = 0.55, el = w.el, by = h, pierce = true, life = 0.30, radius = 0.40})
				flash(from, d, false); Fx.dust(h.global_position, 1.2); Fx.dash(h, c)
				var tw := h.create_tween(); tw.tween_interval(0.10); tw.tween_callback(func():
					var l := Hit.near(p - Vector3(0, 0.8, 0), 3.0); Fx.claw(p, 2.5); Fx.ring(p - Vector3(0, 0.7, 0), c, 3.0); Sfx.play("claw", p); G.rig.shake = 0.3; G.rumble("both", 0.8, 0.12); Breakable.sweep(p, 2.6, w.el)
					for e: Foe in l: Hit.on(h, e, 1.55, w.el, "down"); e.status("mark", 9.0); Fx.number(e.mid() + Vector3(0, 0.9, 0), 0, Color("ffe6b0"), 1.0, "급소"))]}); h._inv = 0.45
		"yeoul":
			Fx.splash(o + h.fwd() * 0.5, 1.4); Fx.crown(o, c, 1.0, 1.3, 0.55); Sfx.play("splash", o)
			_go(h, {a = "dive", s = 1.0, hit = [], end = 99.0, stop = 99.0, go = [0, 0, 0], fx = [], armor = true, own = under}); h._inv = 2.2

static func under(h: Hero, dt: float) -> void:
	## 물숨: the earth is water for the length of a breath. Steered with the stick, held for a longer way
	var t := h._mt; var c: Color = G.ELEM[G.WATER].col; var p := h.global_position; h._mt += dt; h._inv = 0.3
	if h.model.visible: h.model.visible = false; h.model.set_shadow(p, Vector3.UP, 0.0)
	var w := h._wish(); h._turn(w, 7.0, dt); var v := h.fwd() * lerpf(13.0, 9.0, clampf(t / 0.3, 0.0, 1.0)); h.velocity = Vector3(v.x, -3.0 if h.is_on_floor() else h.velocity.y - Hero.GRAV * dt, v.z); h._walk(dt)
	h._air = 0.0 if h.is_on_floor() else h._air + dt
	if int(t / 0.07) != int(h._mt / 0.07):
		var q := h.global_position + h.fwd() * 0.3; var n := int(h._mt / 0.07); Breakable.sweep(q + h.fwd() * 0.9, 1.5, G.WATER); Fx.crown(q, c, 0.62, 0.55 + 0.25 * sin(n * 1.7), 0.45)
		if n % 2 == 0: Fx.ripple(q + Vector3(0, 0.06, 0), 1.5, Fx._on(q) > 0.5); Fx.motes(q + Vector3(0, 0.2, 0), Color(0.80, 0.95, 1.0, 0.9), 4, 0.45, 0.06, 0.9, 1.4, "up", false)
		if n % 3 == 0:
			Sfx.play("splash_s", q, -4.0)
			for e: Foe in Hit.near(q, 1.5): Hit.on(h, e, 0.38, G.WATER, "", n % 6 == 0)
	for e: Foe in Hit.near(p, 1.6): e.drag(h.fwd() * 7.0 * dt)
	if h._mt < 0.5 or (h._mt < 1.55 and h._air < 0.15 and G.ctl.on("skill")): return
	p = h.global_position; h.model.visible = true; Fx.blast(p, c, 3.6); Fx.crown(p, c, 1.1, 3.6, 0.9); Fx.splash(p, 1.9); Hit.area(h, p, 3.8, 2.3, G.WATER, "up"); Sfx.play("splash", p); Sfx.play("skill_water", p, -3.0); G.rig.shake = 0.3; G.rumble("both", 0.8, 0.14)
	h._mv = {}; h._state(Hero.AIR); h._air = 0.3; h._kb = 0.0; h._top = p.y; h.velocity = h.fwd() * 2.0 + Vector3(0, 8.6, 0); h.model.play("air", 0.06)

static func burst(h: Hero) -> void:
	var w := h.info(); var c: Color = G.ELEM[w.el].col
	h.energy[h.cur] = 0.0; h.bcd[h.cur] = w.bcd; h._inv = 1.6
	Fx.swap(h.global_position, c); Fx.rune(h.global_position, c, 2.6, 1.6); Sfx.play("burst", h.global_position); Sfx.play("burst_" + G.ELEM[w.el].id, h.global_position); G.rumble("both", 0.5, 0.4); G.note.emit("burst", h.cur); G.main.slow(0.45, 0.30)
	h.model.express("angry")
	match h.cur:
		"hani":
			_go(h, {a = "swordx", s = 1.5, hit = [[0.23, 1.5, "arc", 4.0, 140], [0.70, 1.5, "arc", 4.0, 140], [1.23, 1.7, "arc", 4.2, 140]], end = 2.1, stop = 2.6, go = [0.1, 1.5, 3.0], fx = [[0.14, 20, 1, 2.2], [0.60, -24, -1, 2.3], [1.13, 8, 1, 2.4], [1.42, 70, 1, 2.6]], armor = true, call = [1.50, func():
				var p := h.global_position + h.fwd() * 2.2; Fx.dragon(p, c); Fx.whirl(p, c, 4.0, 5.5, 3.2); Fx.spirit(0, p, 5.4, 3.2); Fx.ring(p, c, 6.5, 0.7); Fx.leaves(p + Vector3(0, 1.2, 0), Color("a6e07c"), 4.0, 4); Hit.area(h, p, 5.0, 2.6, w.el, "up"); Zone.make(h, p, 5.0, 3.0, 0.4, 0.75, w.el, "pull")]})
		"danhwi":
			_go(h, {a = "leap", s = 1.25, hit = [], end = 1.7, stop = 2.2, go = [0.35, 1.05, 6.0], fx = [[0.95, 85, 1, 2.6]], armor = true, call = [1.10, func():
				var p := h.global_position + h.fwd() * 1.3; Fx.blast(p, c, 6.5); Fx.spirit(1, p + Vector3(0, 2.3, 0), 3.9, 2.0, true, 1.1, 0.4); Fx.light(p + Vector3(0, 3, 0), c, 16.0, 1.6); Hit.area(h, p, 6.5, 5.6, w.el, "up"); Zone.make(h, p, 5.0, 6.0, 0.8, 0.55, w.el, "fire"); Sfx.play("slam", p); G.rig.shake = 0.6; G.rumble("both", 1.0, 0.3)]})
		"seolha":
			_go(h, {a = "bow_rel", s = 0.9, hit = [], end = 0.8, stop = 1.0, go = [0, 0, 0], fx = [], armor = true, call = [0.10, func():
				var p: Vector3 = h.target.global_position if h.target else h.global_position + h.fwd() * 7.0
				Fx.shape(6, "beam", Transform3D(Basis.looking_at(Vector3(0.1, 1, 0).normalized(), Vector3.RIGHT) * Basis.from_scale(Vector3(3, 3, 22)), h.global_position + Vector3(0, 1.6, 0)), c, 0.7, 1.0, 1.0, 1.8); Zone.make(h, p, 5.5, 5.0, 0.35, 0.72, w.el, "rain"); Fx.spirit(4, p, 5.8, 5.2); Fx.ring(p, c, 6.0, 0.8)]})
		"eunbyeol":
			_go(h, {a = "pound", s = 0.9, from = 0.20, hit = [], end = 1.5, stop = 2.2, go = [0.4, 0.9, 6.0], fx = [[0.80, 85, 1, 3.0]], armor = true, call = [0.93, func():
				var p := h.global_position + h.fwd() * 2.4; Fx.moon(p, c); Fx.blast(p, c, 7.0); Hit.area(h, p, 7.0, 6.0, w.el, "down"); Sfx.play("slam", p); G.rig.shake = 0.6; G.rumble("both", 1.0, 0.3); h.give_shield(h.max_hp() * 0.3, 8.0)]})
			var g := Gear.mainhand(h.model); var tw := h.create_tween(); tw.tween_property(g, "scale", Vector3.ONE * 2.6, 0.5); tw.tween_interval(0.9); tw.tween_property(g, "scale", Vector3.ONE, 0.3)
		"mujin":
			var spot: Vector3 = h.target.global_position if h.target else h.global_position + h.fwd() * 5.0
			Fx.spirit(2, spot, 6.4, 4.2)                      # one breath of the brush, then the mountain stands where it was painted
			_go(h, {a = "burst", s = 1.9, hit = [], end = 2.6, stop = 3.4, go = [0, 0, 0], fx = [[0.4, 40, 1, 2.4], [1.0, -40, -1, 2.6]], armor = true, call = [1.9, func():
				var p := spot
				for i in 5:
					var a := TAU * i / 5.0 + 0.3; var q := p + Vector3(cos(a), 0, sin(a)) * (0.0 if i == 0 else 2.7); q.y = maxf(G.world.height(q.x, q.z), p.y - 1.0); Rock.raise(h, q, 5.0, 1.7 if i == 0 else 1.1, false)
				Fx.blast(p, c, 6.5); Hit.area(h, p, 6.5, 5.2, w.el, "up"); G.rig.shake = 0.6; G.rumble("both", 1.0, 0.3)
				for e: Foe in Hit.near(p, 6.5): e.status("stone", 3.5)]})
		"hojin": _go(h, {a = "rifle_idle", s = 1.0, hit = [], end = 99.0, stop = 99.0, go = [0, 0, 0], fx = [], armor = true, own = roar}); h._inv = 2.0
		"yeoul":
			_go(h, {a = "two2", s = 1.05, hit = [], end = 1.2, stop = 1.75, go = [0, 0, 0], fx = [[0.58, 80, 1, 2.3]], armor = true, call = [0.68, func(): Swell.roll(h, h.global_position - h.fwd() * 2.2, h.fwd(), 5.6)]})
