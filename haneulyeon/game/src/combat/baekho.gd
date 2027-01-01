class_name Baekho extends Swell
## 범울음: the white tiger of the mountain leaps out of the muzzle as light, runs down whatever stands before the hunter and roars.

class Shape extends PawRig:
	func build() -> void:
		load_model("baekho"); mat = ShaderMaterial.new(); mat.shader = load("res://shaders/spirit_beast.gdshader"); mat.set_shader_parameter("albedo_tex", load("res://assets/chars/baekho_body.png")); mat.set_shader_parameter("noise", Fx._noise); mat.render_priority = 9; mi.material_override = mat; mi.lod_bias = 0.5
	func glow(_dt: float) -> void: pass
	func param(k: String, v: Variant) -> void: mat.set_shader_parameter(k, v)
	func fade(x: float) -> void: mat.set_shader_parameter("life", 1.0 - x)
	func shadow(_p: Vector3, _n: Vector3, _k: float) -> void: pass

const LEAP := 0.42
const SPEED := 15.0
var rig: Shape
var from := Vector3.ZERO
var land := Vector3.ZERO
var ran := 0.0
var roar := -1.0
var beats := 0
var big := 2.1

static func spring(h: Hero, p: Vector3, d: Vector3, power: float) -> Baekho:
	var b := Baekho.new(); b.by = h; b.dir = Vector3(d.x, 0, d.z).normalized(); b.set_meta("pw", power); G.main.add_child(b); b.global_position = p; b.from = p
	b.land = h.global_position + b.dir * 4.6; var y := G.world.height(b.land.x, b.land.z); b.land.y = y if absf(y - h.global_position.y) < 4.0 else h.global_position.y
	b.rig = Shape.new(); b.add_child(b.rig); b.rig.build(); b.rig.anger = 1.0; b.rig.air = LEAP; b.rig.rotation.y = atan2(-b.dir.x, -b.dir.z); b.rig.act = "pounce"; b.rig.wind = 1.0; b.rig.hit = 0.0; b.rig.scale = Vector3.ONE * 0.1; live.append(b); return b

func _face(d: Vector3, k: float) -> void:
	var a := atan2(-d.x, -d.z); rig.rotation.y = lerp_angle(rig.rotation.y, a, k); dir = Vector3(-sin(rig.rotation.y), 0, -cos(rig.rotation.y))

func tick(dt: float) -> void:
	_t += dt; _v -= dt; var c := Color("dfe8ff"); var gold := Color("ffe2a0"); var pw := float(get_meta("pw"))
	if roar < 0.0 and _t < LEAP:                                               # out of the smoke, growing as it flies
		var k := _t / LEAP; var p := from.lerp(land, k); p.y = lerpf(from.y - 1.0, land.y, k) + 1.3 * sin(k * PI); global_position = p; rig.scale = Vector3.ONE * lerpf(0.25, big, smoothstep(0.0, 0.75, k)); rig.hit = _t; rig.tick(0.0, dt)
	elif roar < 0.0:
		if rig.act == "pounce" and _t > LEAP + 0.10: rig.act = ""; rig.hit = -1.0; Fx.ring(global_position, c, 3.4); Fx.dust(global_position, 2.2); Sfx.play("slam", global_position, -2.0); G.rig.shake = maxf(G.rig.shake, 0.3)
		var go: Foe = null; var bd := 1e9
		for e: Foe in Hit.near(global_position, 11.0):
			if _hit.has(e): continue
			var d := e.global_position - global_position; d.y = 0; var L := d.length(); var s := L * (1.7 - dir.dot(d / maxf(L, 0.1)))
			if s < bd: bd = s; go = e
		if go: _face(go.global_position - global_position, 1.0 - exp(-7.0 * dt))
		var q := global_position + dir * SPEED * dt; var y := G.world.height(q.x, q.z); var w := G.world.water(q.x, q.z); y = maxf(y, w); ran += SPEED * dt
		if absf(y - global_position.y) < 1.4: q.y = lerpf(global_position.y, y, 1.0 - exp(-12.0 * dt)); global_position = q
		else: ran = 99.0
		rig.tick(SPEED, dt)
		if _v <= 0.0: _v = 0.06; Fx.motes(global_position + Vector3(0, 1.3, 0) - dir * 1.2, c, 1, 0.7, 0.07, 1.5, -0.3); Fx.shape(3, "quad", Transform3D(Basis(), global_position + Vector3(0, 1.5, 0) - dir * 1.5), c, 0.4, 1.4, 2.4, 0.35)
		for e: Foe in Hit.near(global_position + dir * 0.8, 2.3):
			if _t < _hit.get(e, 0.0): continue
			_hit[e] = _t + 0.45; Hit.on(by, e, pw * 0.34, G.METAL, "down"); Fx.claw(e.mid(), 1.9); G.rig.shake = maxf(G.rig.shake, 0.2)
		if ran > 12.0 or (ran > 2.5 and go == null): roar = 0.0; rig.act = "roar"; rig.wind = 1.0; rig.hit = 0.0; Sfx.play("tiger", global_position, 3.0); Fx.spirit(6, global_position + Vector3(0, 0.05, 0) + dir * 1.2, 6.4, 2.1, false, 0.0, 0.5, gold, Fx.INK); Fx.spirit(6, global_position + Vector3(0, 4.9, 0), 2.7, 1.9, true, 0.35, 0.55, gold, {deep = Color("2a2f6a"), core = Color("fffbea")}); Fx.light(global_position + Vector3(0, 3, 0), c, 17.0, 1.6)
	else:
		roar += dt; rig.hit = roar; rig.tick(0.0, dt); var mouth := global_position + Vector3(0, 1.35 * big, 0) + dir * 1.3 * big
		if beats < 3 and roar > 0.12 + beats * 0.24:
			beats += 1; var o := global_position + dir * 1.0; Fx.ring(o, c, 4.5 + beats * 1.1, 0.55); Fx.shape(1, "ring", Transform3D(Basis.looking_at(dir, Vector3.UP) * Basis(Vector3.RIGHT, PI / 2.0) * Basis.from_scale(Vector3.ONE * (1.4 + beats * 0.5)), mouth + dir * beats * 0.7), gold, 0.45, 0.3, 1.6, 1.4)
			Hit.area(by, o, 6.6, pw * (0.5 if beats < 3 else 0.9), G.METAL, "" if beats < 3 else "push"); G.rig.shake = 0.5; G.rumble("both", 1.0, 0.2)
			for e: Foe in Hit.near(o, 6.6): e.status("mark", 8.0); e.status("stun", 0.5)
			if beats == 3: Fx.blast(o, c, 6.2)
		if roar > 0.85: rig.fade(smoothstep(0.85, 1.45, roar))
		if roar > 0.85 and _v <= 0.0: _v = 0.08; Fx.motes(global_position + Vector3(0, 1.4, 0), c, 5, 1.1, 0.09, 2.2, -1.0)
		if roar > 1.5: live.erase(self); queue_free()
