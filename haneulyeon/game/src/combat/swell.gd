class_name Swell extends MeshInstance3D
## 큰너울: a wave as high as a house that rolls over the land, takes along whatever it meets and breaks at the end.

const WIDE := 4.6               # half the width
const TALL := 3.5
const PACE := 9.5
static var live: Array[Swell] = []
static var _form: ArrayMesh
static var _top: ArrayMesh
var by: Hero
var dir := Vector3.FORWARD
var left := 1.6
var size := 1.0
var _t := 0.0
var _v := 0.0
var _hit := {}

static func roll(h: Hero, p: Vector3, d: Vector3, power: float) -> Swell:
	var s := Swell.new(); s.by = h; s.dir = Vector3(d.x, 0, d.z).normalized(); s.set_meta("pw", power)
	if _form == null: _form = _shape(); _top = _spray()
	s.mesh = _form; s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.extra_cull_margin = 4.0
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/swell.gdshader"); m.render_priority = 8; Fx._give(m); s.material_override = m
	var f := MeshInstance3D.new(); f.mesh = _top; f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; f.extra_cull_margin = 4.0; f.material_override = m; s.add_child(f)
	G.main.add_child(s); s.global_transform = Transform3D(Basis.looking_at(s.dir, Vector3.UP), p); live.append(s); s._ground(1.0)
	Fx.spirit(4, h.global_position + Vector3(0, 0.05, 0), 5.0, 1.8); Fx.ring(h.global_position, G.ELEM[4].col, 5.5, 0.7); Sfx.play("splash", p); Sfx.play("slam", p); G.rig.shake = 0.45; G.rumble("both", 1.0, 0.35)
	return s

static func _shape() -> ArrayMesh:
	## the section runs from the foot of the hollow front over the curling lip down the back; x spreads it, both ends run out flat
	var c := Curve3D.new(); c.bake_interval = 0.05
	for q: Array in [[-1.05, 0.0], [-0.62, 0.05], [-0.28, 0.20], [-0.10, 0.44], [-0.12, 0.68], [-0.30, 0.86], [-0.56, 0.90], [-0.74, 0.78], [-0.66, 0.92], [-0.44, 1.02], [-0.12, 1.02], [0.24, 0.86], [0.66, 0.54], [1.20, 0.20], [1.85, 0.0]]: c.add_point(Vector3(0, q[1], q[0]))
	var L := c.get_baked_length()
	return Fx._strip(36, 22, func(x: float, y: float) -> Vector3:
		var u := x * 2.0 - 1.0; var k := _high(u); var p := c.sample_baked(y * L, true); return Vector3(u * WIDE, p.y * TALL * k, _z(p.z, u, k)))

static func _high(u: float) -> float: return pow(maxf(1.0 - pow(absf(u), 3.6), 0.0), 0.62) * (0.88 + 0.08 * sin(u * 7.0 + 1.0) + 0.04 * sin(u * 19.0))
static func _z(z: float, u: float, k: float) -> float: return (z * (0.35 + 0.65 * k) + 0.55 * u * u) * 1.55

static func _spray() -> ArrayMesh:
	## a fringe of splashes that stands on the crest and leans forward
	var m := Fx._strip(36, 1, func(x: float, y: float) -> Vector3:
		var u := x * 2.0 - 1.0; var k := _high(u); return Vector3(u * WIDE, TALL * k * (0.98 + 0.42 * (1.0 - y)), _z(-0.34 - 0.30 * (1.0 - y), u, k)))
	var a := m.surface_get_arrays(0)
	for i in a[Mesh.ARRAY_TEX_UV].size(): a[Mesh.ARRAY_TEX_UV][i] += Vector2(0, 2)
	return Fx._commit(a[Mesh.ARRAY_VERTEX], a[Mesh.ARRAY_NORMAL], a[Mesh.ARRAY_TEX_UV], a[Mesh.ARRAY_INDEX])

func _ground(k: float) -> void:
	var y := G.world.height(global_position.x, global_position.z); var w := G.world.water(global_position.x, global_position.z)
	if w > y: y = w
	if Lava.on: y = maxf(y, Lava.on.level(global_position.x, global_position.z))
	if y > -900.0: global_position.y = lerpf(global_position.y, y - 0.05, k)

func tick(dt: float) -> void:
	_t += dt; left -= dt; _v -= dt; var was := global_position
	global_position += dir * PACE * dt; _ground(1.0 - exp(-7.0 * dt))
	if absf(global_position.y - was.y) > 3.0 * dt * 9.0 + 0.6: left = minf(left, 0.02)          # a cliff stops it
	size = smoothstep(0.0, 0.28, _t); material_override.set_shader_parameter("grow", size); material_override.set_shader_parameter("t", _t); material_override.set_shader_parameter("fade", smoothstep(0.0, 0.30, left + 0.30))
	if left > 0.0:
		var side := Vector3(-dir.z, 0, dir.x)
		if _v <= 0.0:
			_v = 0.07; var a := randf_range(-0.8, 0.8) * WIDE; var q := global_position + side * a; Fx.motes(q + Vector3(0, TALL * size * (1.0 - 0.5 * absf(a) / WIDE), 0) + dir * 0.6, Color(0.86, 0.97, 1.0, 0.95), 4, 0.6, 0.085, 1.3, 1.5, "motes", false)
			Fx.ripple(q + dir * 1.5 + Vector3(0, 0.08, 0), 1.9, true)
		for e: Foe in Hit.near(global_position, WIDE + 1.0):
			var d := e.global_position - global_position; var f := d.dot(dir)
			if absf(d.dot(side)) > WIDE * 0.9 + e.radius or f > 2.0 + e.radius or f < -2.2: continue
			if e.info.get("poise", 1.0) >= 4.0:                              # too heavy to be carried: the water strikes as long as it takes to pass
				if _t >= _hit.get(e, 0.0): _hit[e] = _t + 0.13; Hit.on(by, e, float(get_meta("pw")) * 0.28, G.WATER, "down")
			elif not _hit.has(e): _hit[e] = 99.0; Hit.on(by, e, float(get_meta("pw")) * 0.5, G.WATER, "down")
			e.drag(dir * PACE * 0.92 * dt)
		Breakable.sweep(global_position + dir * 1.5, WIDE * 0.8, G.WATER)
	elif not has_meta("broke"):
		set_meta("broke", true); var p := global_position + dir * 1.6; var c: Color = G.ELEM[4].col
		Fx.blast(p, c, 5.5); Fx.crown(p, c, 2.6, 3.6, 1.0); Fx.splash(p, 2.6); Hit.area(by, p, 5.6, float(get_meta("pw")) * 0.5, G.WATER, "up"); Sfx.play("splash", p); Sfx.play("slam", p); G.rig.shake = 0.5; G.rumble("both", 0.9, 0.25)
	if left < -0.3: live.erase(self); queue_free()

static func tick_all(dt: float) -> void:
	for s in live.duplicate(): if is_instance_valid(s): s.tick(dt)

static func clear() -> void:
	for s in live: if is_instance_valid(s): s.queue_free()
	live.clear()
