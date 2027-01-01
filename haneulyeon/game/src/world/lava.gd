class_name Lava extends Node3D
## Streams and pools of fire. They burn whoever steps in and throw him back. Water turns their skin to stone for a while.
static var on: Lava
const HOLD := 24.0

class Crust extends StaticBody3D:
	## plates of cooled rock that swim on the fire
	var r := 3.0
	var left := HOLD
	var top := 0.0
	var m: MeshInstance3D
	var age := 0.0

var way := PackedVector3Array()       # the middle of the stream: x, level, z
var half := PackedFloat32Array()
var pools := {}                       # name -> [middle, radius]
var crusts: Array[Crust] = []
var _lo := Vector2.INF
var _hi := -Vector2.INF
var _hot := 0.0
var _burns := 0.0
var _v := 0.0
static var _plates := {}

func _enter_tree() -> void: on = self
func _exit_tree() -> void: if on == self: on = null

func build(l: Array) -> void:
	for q: Array in l: way.append(Vector3(q[0], q[2], q[1])); half.append(q[3]); _lo = _lo.min(Vector2(q[0], q[1]) - Vector2.ONE * (float(q[3]) + 6.0)); _hi = _hi.max(Vector2(q[0], q[1]) + Vector2.ONE * (float(q[3]) + 6.0))
	for k: float in [2.4, 3.4, 4.4]: plates(k)

func near(x: float, z: float) -> Array:
	## [middle of the stream there, distance from it, half width]; empty far away
	if x < _lo.x or z < _lo.y or x > _hi.x or z > _hi.y: return []
	var p := Vector2(x, z); var bd := 1e9; var o := []
	for i in way.size() - 1:
		var a := Vector2(way[i].x, way[i].z); var b := Vector2(way[i + 1].x, way[i + 1].z); var k := clampf((p - a).dot(b - a) / maxf((b - a).length_squared(), 0.001), 0.0, 1.0); var d := p.distance_to(a.lerp(b, k))
		if d < bd: bd = d; o = [way[i].lerp(way[i + 1], k), d, lerpf(half[i], half[i + 1], k)]
	return o

func level(x: float, z: float) -> float:
	## surface of the fire, -99 where there is none
	for k: String in pools:
		var q: Array = pools[k]
		if Vector2(x - q[0].x, z - q[0].z).length() < q[1]: return q[0].y
	var n := near(x, z); return n[0].y if n.size() and n[1] < n[2] + 0.5 else -99.0

func solid(p: Vector3) -> bool:
	for c in crusts:
		if Vector2(p.x - c.position.x, p.z - c.position.z).length() < c.r: return true
	return false

func tick(dt: float) -> void:
	_hot -= dt; _burns = maxf(_burns - dt * 0.25, 0.0); _v -= dt; var h := G.hero; var p := h.global_position; var l := level(p.x, p.z)
	for c in crusts.duplicate(): _age(c, dt)
	if l < -90.0: return
	if p.y < l + 0.10 and p.y > l - 5.0 and not (solid(p) and p.y > l - 0.2) and _hot <= 0.0 and h.state != Hero.DEAD: _burn(h, l)
	elif _v <= 0.0 and p.y < l + 9.0: _v = 0.35; var a := randf() * TAU; Fx.motes(Vector3(p.x + cos(a) * 4.0, l + 0.2, p.z + sin(a) * 4.0), Color("ffb060"), 1, 1.4, 0.07, 1.6, -0.9, "up")

func _burn(h: Hero, l: float) -> void:
	_hot = 0.55; _burns += 1.0; var p := h.global_position; Fx.crown(Vector3(p.x, l, p.z), G.ELEM[1].col, 1.0, 2.2, 0.8); Fx.spray(Vector3(p.x, l, p.z), G.ELEM[1].col, 2.0); Sfx.play("lava", p); h.damage(h.max_hp() * 0.14, null, "zone")
	if h.state == Hero.DEAD: return
	if _burns > 2.5: _burns = 0.0; h.rescue(); return
	h.global_position.y = maxf(p.y, l); h.toss(h.safe_pos if h.safe_pos.distance_to(p) < 16.0 else _bank(p, l))

func _bank(p: Vector3, l: float) -> Vector3:
	## the nearest ground that does not burn
	for r: float in [3.0, 5.0, 7.0, 9.0, 12.0]:
		for i in 12:
			var a := i * TAU / 12.0; var q := Vector3(p.x + cos(a) * r, 0, p.z + sin(a) * r); q.y = G.world.height(q.x, q.z)
			if q.y > l - 1.0 and q.y < l + 5.0 and level(q.x, q.z) < -90.0: return q
	return G.hero.safe_pos

func cool(p: Vector3, rad: float) -> void:
	## water has struck here
	var n := near(p.x, p.z)
	if n.is_empty() or n[1] > n[2] + rad * 0.8 or absf(n[0].y - p.y) > 3.6: return
	var c: Vector3 = n[0]; var d := Vector3(p.x - c.x, 0, p.z - c.z).limit_length(n[2] * 0.72); var q := Vector3(c.x + d.x, c.y, c.z + d.z); var r: float = [2.4, 3.4, 4.4][clampi(int(rad * 0.75), 0, 2)]
	for k in crusts:
		if Vector2(k.position.x - q.x, k.position.z - q.z).length() < k.r * 0.55: k.left = HOLD; return
	while crusts.size() >= 12: _gone(crusts[0])
	var b := Crust.new(); b.r = r; b.top = c.y + 0.24; b.collision_layer = 1; b.collision_mask = 0; var cs := CollisionShape3D.new(); var sh := CylinderShape3D.new(); sh.radius = r * 0.94; sh.height = 1.0; cs.shape = sh; cs.position.y = -0.5; b.add_child(cs)
	b.m = MeshInstance3D.new(); b.m.mesh = plates(r); b.m.material_override = G.world.mat_world; b.m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; b.add_child(b.m); b.m.rotation.y = randf() * TAU; add_child(b); b.global_position = Vector3(q.x, b.top, q.z); b.m.position.y = -0.9; crusts.append(b)
	Fx.motes(q + Vector3(0, 0.4, 0), Color(0.93, 0.96, 1.0, 0.8), 3, 1.6, 0.55, r * 1.1, -1.3, "up", false); Fx.ring(q + Vector3(0, 0.3, 0), Color("cfe6ff"), r * 1.2, 0.6); Sfx.play("cool", q); G.note.emit("cool", q)

func _age(c: Crust, dt: float) -> void:
	c.age += dt; c.left -= dt; var k := clampf(c.age / 0.45, 0.0, 1.0); c.m.position.y = lerpf(-0.9, 0.0, 1.0 - pow(1.0 - k, 3.0))
	if c.left < 4.0:
		c.m.position += Vector3(sin(c.age * 31.0), sin(c.age * 23.0) * 0.6, cos(c.age * 27.0)) * 0.012 * (4.0 - c.left) * 0.4; c.m.position.x *= 0.8; c.m.position.z *= 0.8
		if c.left < 0.0: c.m.position.y = c.left * 1.6; c.collision_layer = 0
		if c.left < -0.7: _gone(c)
	elif c.left < HOLD - 1.0 and fmod(c.age, 2.2) < dt: Fx.motes(c.position + Vector3(randf_range(-1, 1), 0.1, randf_range(-1, 1)) * c.r * 0.5, Color(0.9, 0.93, 1.0, 0.35), 3, 1.6, 0.30, 0.9, -1.0, "up", false)

func _gone(c: Crust) -> void: crusts.erase(c); c.queue_free()
func clear() -> void: while crusts.size(): _gone(crusts[0])

static func plates(r: float) -> ArrayMesh:
	## six-sided slabs, a hand's breadth apart, each a little askew
	if _plates.has(r): return _plates[r]
	var v := PackedVector3Array(); var n := PackedVector3Array(); var u := PackedVector2Array(); var u2 := PackedVector2Array(); var c := PackedColorArray(); var f := PackedInt32Array(); var g := RandomNumberGenerator.new(); g.seed = int(r * 10.0); const A := 0.78
	for i in range(-6, 7):
		for j in range(-6, 7):
			var o := Vector2(i * A * 1.5, (j + 0.5 * (absi(i) % 2)) * A * sqrt(3.0))
			if o.length() > r - 0.35: continue
			var h := g.randf_range(-0.10, 0.03); var t := Vector2(g.randf_range(-0.06, 0.06), g.randf_range(-0.06, 0.06)); var s := g.randf_range(0.79, 0.90); var tint := Color(0.52, 0.47, 0.50) * g.randf_range(0.78, 1.15); tint.a = 1.0; var e := PackedVector3Array()
			for k in 6: var a := k * PI / 3.0 + g.randf_range(-0.06, 0.06); var p := Vector2(cos(a), sin(a)) * A * s; e.append(Vector3(o.x + p.x, h + p.dot(t), o.y + p.y))
			var b := v.size(); v.append(Vector3(o.x, h + 0.02, o.y)); n.append(Vector3.UP); u.append(o * 0.45); u2.append(Vector2(22, 0)); c.append(tint)
			for k in 6: v.append(e[k]); n.append(Vector3.UP); u.append(Vector2(e[k].x, e[k].z) * 0.45); u2.append(Vector2(22, 0)); c.append(tint)
			for k in 6: f.append_array([b, b + 1 + k, b + 1 + (k + 1) % 6])
			for k in 6:
				var p := e[k]; var q := e[(k + 1) % 6]; var m := Vector3((p.x + q.x) * 0.5 - o.x, 0, (p.z + q.z) * 0.5 - o.y).normalized(); b = v.size()
				for w: Vector3 in [p, q, q - Vector3(0, 0.55, 0), p - Vector3(0, 0.55, 0)]: v.append(w); n.append(m); u.append(Vector2(k * 0.4 + (0.4 if w.x == q.x and w.z == q.z else 0.0), w.y * 0.45)); u2.append(Vector2(22, 0)); c.append(tint * Color(0.8, 0.62, 0.55, 1.0) if w.y < p.y - 0.3 else tint)
				f.append_array([b, b + 1, b + 2, b, b + 2, b + 3])
	# Godot wants the front faces clockwise
	for i in range(0, f.size(), 3):
		var q := (v[f[i + 1]] - v[f[i]]).cross(v[f[i + 2]] - v[f[i]])
		if q.dot(n[f[i]] + n[f[i + 1]]) > 0.0: var w := f[i + 1]; f[i + 1] = f[i + 2]; f[i + 2] = w
	var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_NORMAL] = n; ar[Mesh.ARRAY_TEX_UV] = u; ar[Mesh.ARRAY_TEX_UV2] = u2; ar[Mesh.ARRAY_COLOR] = c; ar[Mesh.ARRAY_INDEX] = f
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); _plates[r] = m; return m
