class_name Hit
## Damage, the five elements and what happens when two of them meet.

# a generates (a+1)%5, a overcomes (a+2)%5.  Key = the two element numbers, low first.
const REACT := {
	"0,1": {id = "wildfire", ko = "들불", col = Color("ff9a3c")},
	"1,2": {id = "glaze", ko = "도자기 보호막", col = Color("ffd98a")},
	"2,3": {id = "vein", ko = "광맥", col = Color("ffe9a0")},
	"3,4": {id = "frost", ko = "서리", col = Color("bfe6ff")},
	"0,4": {id = "sprout", ko = "새움", col = Color("8dffb0")},
	"0,2": {id = "split", ko = "뿌리가름", col = Color("a8e05a")},
	"2,4": {id = "mire", ko = "진창", col = Color("c7a46a")},
	"1,4": {id = "steam", ko = "김폭발", col = Color("ffc4b0")},
	"1,3": {id = "molten", ko = "쇳물", col = Color("ff6a3c")},
	"0,3": {id = "thunder", ko = "벼락베기", col = Color("c9b2ff")}}
static var seen := {}

static func beats(a: int, b: int) -> bool: return (a + 2) % 5 == b

static func on(h: Hero, e: Foe, power: float, el: int, how := "", apply := true, at := Vector3.INF) -> void:
	if not is_instance_valid(e) or not e.alive(): return
	var c: Color = G.ELEM[el].col if el >= 0 else Color.WHITE; var p := e.mid() if at == Vector3.INF else at
	var crit: bool = randf() < 0.18 + float(h.buffs.get("eye", [0, 0.0])[1]) + (0.35 if e.st.has("mark") else 0.0)
	var d := h.atk() * power * randf_range(0.94, 1.06) * (1.75 if crit else 1.0)
	if el >= 0 and e.el >= 0:
		if e.el == el: d *= 0.55
		elif beats(el, e.el): d *= 1.4
	if e.st.has("split"): d *= 1.3
	if e.st.has("frost"): d *= 1.25
	d *= e.ward(h, how, el)
	Fx.hit(p, c, how != "" or power > 1.3); Fx.number(p + Vector3(0, 0.35, 0), d, c, 1.35 if crit else 1.0)
	Sfx.play("hit_big" if how != "" else "hit", p); G.rumble("right", 0.55 if how != "" else 0.35, 0.06)
	e.take(d, h, how, el)
	h.gain(2.6)
	if el >= 0 and apply and e.alive(): mix(h, e, el)

static func mix(h: Hero, e: Foe, el: int) -> void:
	if e.aura < 0 or e.aura == el: e.set_aura(el, 7.0); return
	var a := mini(e.aura, el); var b := maxi(e.aura, el); var r: Dictionary = REACT["%d,%d" % [a, b]]
	e.set_aura(-1, 0.0)
	var p := e.global_position; var k := h.atk()
	Fx.number(e.mid() + Vector3(0, 0.75, 0), 0, r.col, 1.15, r.ko); Sfx.play("react_" + r.id, p)
	if not seen.has(r.id): seen[r.id] = true; G.note.emit("react", r)
	match r.id:
		"wildfire":
			Fx.blast(p, r.col, 3.4); Fx.leaves(p + Vector3(0, 1, 0), Color("ffb45a"), 2.6, 2)
			for f in near(p, 3.4): f.burn(k * 0.42, 5.0, r.col)
		"glaze": h.give_shield(h.max_hp() * 0.34, 9.0); Fx.ring(p, r.col, 2.4); flat(h, e, k * 0.8, r.col)
		"vein":
			h.gain(17.0); Fx.motes(p + Vector3(0, 1, 0), r.col, 5, 0.9, 0.11, 2.2, -0.4); flat(h, e, k * 1.0, r.col); h.stam = minf(h.stam + 30.0, h.stam_max)
		"frost":
			Fx.ring(p, r.col, 2.8); Fx.motes(p + Vector3(0, 1, 0), r.col, 5, 0.8, 0.09, 1.8, 0.4)
			for f in near(p, 2.8): f.status("frost", 3.2)
		"sprout": h.heal(h.max_hp() * 0.11 + 30.0, true); Fx.heal(h); Fx.leaves(p + Vector3(0, 1, 0), Color("9be36a"), 2.0, 2); flat(h, e, k * 0.7, r.col)
		"split": Fx.ring(p, r.col, 2.4); Fx.leaves(p + Vector3(0, 0.6, 0), Color("8bbf4a"), 1.8); e.status("split", 8.0); e.status("root", 2.2); flat(h, e, k * 0.9, r.col)
		"mire":
			Fx.rune(p, r.col, 3.2, 5.0)
			for f in near(p, 3.2): f.status("mire", 6.0); flat(h, f, k * 0.6, r.col)
		"steam":
			Fx.blast(p, r.col, 4.0); Fx.dust(p + Vector3(0, 0.8, 0), 3.0); G.rig.shake = 0.35; G.rumble("both", 0.8, 0.14)
			for f in near(p, 4.0): flat(h, f, k * 1.9, r.col, "push")
		"molten": Fx.blast(p, r.col, 2.2); e.status("split", 5.0); e.burn(k * 0.75, 4.0, r.col); e.crack(3.0)
		"thunder":
			var l := near(p, 7.0); var last := e.mid(); G.rig.shake = 0.2
			for i in mini(l.size(), 4):
				var f: Foe = l[i]; var q := f.mid(); bolt(q + Vector3(randf_range(-1, 1), 7, randf_range(-1, 1)) if f == e else last, q, r.col); last = q; flat(h, f, k * 1.25, r.col, "stun")

static func flat(h: Hero, e: Foe, d: float, c: Color, how := "") -> void:
	if e.alive(): d *= e.ward(h, how, -1); Fx.number(e.mid() + Vector3(0, 0.3, 0), d, c, 0.95); e.take(d, h, how, -1)

static func bolt(a: Vector3, b: Vector3, c: Color) -> void:
	var p := a; var n := 5
	for i in n:
		var q := a.lerp(b, float(i + 1) / n)
		if i < n - 1: q += Vector3(randf_range(-0.4, 0.4), randf_range(-0.3, 0.3), randf_range(-0.4, 0.4))
		var d := q - p; var L := maxf(d.length(), 0.01)
		var up := Vector3.UP if absf(d.normalized().y) < 0.95 else Vector3.RIGHT
		Fx.shape(6, "beam", Transform3D(Basis.looking_at(d / L, up) * Basis.from_scale(Vector3(1.2, 1.2, L)), p), c, 0.28, 1.0, 1.0, 2.2); p = q
	Fx.light(b, c, 9.0, 0.3)

static func near(p: Vector3, r: float) -> Array:
	var l := []
	for e: Foe in G.foes:
		if not e.alive() or e.hidden: continue
		var d := e.global_position - p
		if absf(d.y) < r + e.tall and Vector2(d.x, d.z).length() < r + e.radius: l.append(e)
	l.sort_custom(func(a, b): return a.global_position.distance_squared_to(p) < b.global_position.distance_squared_to(p))
	return l

static func area(h: Hero, p: Vector3, r: float, power: float, el: int, how := "") -> int:
	var l := near(p, r)
	for e: Foe in l: on(h, e, power, el, how)
	Breakable.sweep(p, r, el)
	return l.size()

static func arc(h: Hero, r: float, deg: float, power: float, el: int, how := "") -> int:
	var f := h.fwd(); var o := h.global_position; var n := 0
	for e: Foe in near(o, r):
		var d := e.global_position - o; d.y = 0
		if d.length() > 0.9 + e.radius and f.dot(d.normalized()) < cos(deg_to_rad(deg)): continue
		on(h, e, power, el, how); n += 1
	Breakable.sweep(o + f * r * 0.55, r * 0.6, el)
	return n

static func line(h: Hero, r: float, w: float, power: float, el: int, how := "") -> int:
	var f := h.fwd(); var o := h.global_position; var n := 0
	for e: Foe in near(o + f * r * 0.5, r * 0.5 + 1.0):
		var d := e.global_position - o; var a := d.dot(f); var side := Vector2(d.x, d.z).distance_to(Vector2(f.x, f.z) * a)
		if a < -0.5 or a > r + e.radius or side > w + e.radius: continue
		on(h, e, power, el, how); n += 1
	Breakable.sweep(o + f * r * 0.5, r * 0.5, el)
	return n
