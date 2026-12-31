class_name Grass extends Node3D
## Rings of tufts that follow the viewer. All tiles of a ring share one instance buffer; the shader plants them on the ground.

class Ring:
	var size: float; var reach: float; var inner: float; var mm: MultiMesh; var mat: ShaderMaterial
	var kind := 0
	var pool: Array[MultiMeshInstance3D] = []; var used := {}
var rings: Array[Ring] = []
var w: World
var _last := Vector2(1e9, 1e9)
var density := 1.0:
	set(v):
		density = v
		for r in rings: r.mm.visible_instance_count = int(r.mm.instance_count * density)
var tiles: PackedByteArray       # strongest grass / silver / flower value per 8 m cell

func build(world: World, th: Texture2D, tmask: Texture2D, tcol: Texture2D) -> void:
	w = world
	tiles = (load("res://assets/world/tiles.res") as Image).get_data()
	#      kind size inner reach per-m2 mesh
	for q in [[0, 10.0, 0.0, 16.0, 5.0, _tuft(4, 2, 0.42, 0.030, 0.16)], [0, 20.0, 15.0, 40.0, 1.8, _tuft(4, 1, 0.46, 0.055, 0.24)], [0, 40.0, 37.0, 84.0, 0.42, _tuft(5, 1, 0.52, 0.13, 0.5)],
			[1, 10.0, 0.0, 13.0, 0.75, _plume(5, 7)], [1, 20.0, 12.0, 38.0, 0.62, _plume_low(5, 0.034)], [1, 40.0, 35.0, 92.0, 0.19, _plume_low(6, 0.062)],
			[2, 10.0, 0.0, 12.0, 0.55, _flower()], [2, 20.0, 11.0, 38.0, 0.50, _flower_low()]]:
		var r := Ring.new(); r.kind = q[0]; r.size = q[1]; r.inner = q[2]; r.reach = q[3]
		r.mat = ShaderMaterial.new(); r.mat.shader = load("res://shaders/grass.gdshader")
		for k in {t_h = th, t_mask = tmask, t_col = tcol, kind = float(q[0]), reach = r.reach, inner = r.inner}: r.mat.set_shader_parameter(k, {t_h = th, t_mask = tmask, t_col = tcol, kind = float(q[0]), reach = r.reach, inner = r.inner}[k])
		var n := int(q[4] * r.size * r.size)
		var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_colors = true; m.use_custom_data = true; m.mesh = q[5]; m.instance_count = n
		var rng := RandomNumberGenerator.new(); rng.seed = 7
		var g := ceili(sqrt(n)); var c := r.size / g
		var order := []                                # shuffled, so that fewer instances still cover the whole tile
		for i in n: order.append(i)
		seed(11); order.shuffle(); randomize()
		for k in n:
			var i: int = order[k]; var x := ((i % g) + rng.randf()) * c; var z := (i / g + rng.randf()) * c
			var s := rng.randf_range(0.75, 1.25) * (1.0 if q[0] != 1 else rng.randf_range(0.85, 1.2))
			m.set_instance_transform(k, Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s, s)), Vector3(x, 0, z)))
			m.set_instance_color(k, Color.WHITE)      # without it the vertex colour arrives as black
			m.set_instance_custom_data(k, Color(rng.randf(), rng.randf(), rng.randf(), 1))
		r.mm = m; rings.append(r)

func follow(eye: Vector3) -> void:
	var p := Vector2(eye.x, eye.z)
	if p.distance_to(_last) < 2.0: return
	_last = p
	for r in rings: _place(r, eye)

func _place(r: Ring, eye: Vector3) -> void:
	var R := r.reach; var S := r.size; var keep := {}; var want := []
	for z in range(floori((eye.z - R) / S), floori((eye.z + R) / S) + 1): for x in range(floori((eye.x - R) / S), floori((eye.x + R) / S) + 1):
		var nx := clampf(eye.x, x * S, (x + 1) * S); var nz := clampf(eye.z, z * S, (z + 1) * S)
		if Vector2(nx - eye.x, nz - eye.z).length() > R + 2.0: continue
		if r.inner > 0.0:
			var fx := maxf(absf(x * S - eye.x), absf((x + 1) * S - eye.x)); var fz := maxf(absf(z * S - eye.z), absf((z + 1) * S - eye.z))
			if Vector2(fx, fz).length() < r.inner - 2.0: continue
		var c := Vector2i(x, z); keep[c] = true
		if not r.used.has(c): want.append(c)
	for c in r.used.keys():
		if not keep.has(c):
			var o: MultiMeshInstance3D = r.used[c]; o.visible = false; r.pool.append(o); r.used.erase(c)
	for c: Vector2i in want:
		var top := 0
		for tz in range(floori(c.y * S / 8.0), ceili((c.y + 1) * S / 8.0)): for tx in range(floori(c.x * S / 8.0), ceili((c.x + 1) * S / 8.0)):
			var a := tx + 40; var b := tz + 40
			if a >= 0 and b >= 0 and a < 80 and b < 80: top = maxi(top, tiles[(b * 80 + a) * 3 + r.kind])
		if top < 16: continue
		var lo := 1e9; var hi := -1e9
		for k in 9:
			var h := w.height((c.x + (k % 3) * 0.5) * S, (c.y + (k / 3) * 0.5) * S)
			if h > -900.0: lo = minf(lo, h); hi = maxf(hi, h)
		if hi < -900.0: continue
		var m: MultiMeshInstance3D
		if r.pool.is_empty():
			m = MultiMeshInstance3D.new(); m.multimesh = r.mm; m.material_override = r.mat; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m)
		else: m = r.pool.pop_back()
		m.position = Vector3(c.x * S, 0, c.y * S); m.custom_aabb = AABB(Vector3(-1, lo - 3.0, -1), Vector3(S + 2, hi - lo + 7.0, S + 2)); m.visible = true
		r.used[c] = m

func _mesh(v: PackedVector3Array, u: PackedVector2Array, c: PackedColorArray, f: PackedInt32Array) -> ArrayMesh:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = u; a[Mesh.ARRAY_INDEX] = f
	if c.size(): a[Mesh.ARRAY_COLOR] = c
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m

func _tuft(blades: int, segs: int, h: float, wd: float, spread: float) -> ArrayMesh:
	var v := PackedVector3Array(); var u := PackedVector2Array(); var f := PackedInt32Array()
	var g := RandomNumberGenerator.new(); g.seed = blades * 10 + segs
	for i in blades:
		var a := i * TAU / blades + g.randf() * 0.9; var o := Vector3(cos(a), 0, sin(a)) * spread * g.randf_range(0.3, 1.0)
		var s := Vector3(-sin(a + g.randf()), 0, cos(a + g.randf())) * wd; var l := Vector3(cos(a), 0, sin(a)) * h * g.randf_range(0.25, 0.6); var hh := h * g.randf_range(0.7, 1.15)
		var b := v.size()
		v.append(o - s); v.append(o + s); u.append(Vector2(0, 0)); u.append(Vector2(1, 0))
		if segs == 2:
			var m := o + l * 0.30 + Vector3(0, hh * 0.55, 0); v.append(m - s * 0.8); v.append(m + s * 0.8); u.append(Vector2(0, 0.55)); u.append(Vector2(1, 0.55))
			v.append(o + l + Vector3(0, hh, 0)); u.append(Vector2(0.5, 1)); f.append_array([b, b + 1, b + 3, b, b + 3, b + 2, b + 2, b + 3, b + 4])
		else:
			v.append(o + l * 0.8 + Vector3(0, hh, 0)); u.append(Vector2(0.5, 1)); f.append_array([b, b + 1, b + 2])
	return _mesh(v, u, PackedColorArray(), f)

func _plume_low(n: int, wd: float) -> ArrayMesh:        # from a few steps away: a stem and a soft head
	var v := PackedVector3Array(); var u := PackedVector2Array(); var c := PackedColorArray(); var f := PackedInt32Array()
	var g := RandomNumberGenerator.new(); g.seed = 5
	for i in n:
		var a := i * TAU / n + g.randf(); var d := Vector3(cos(a), 0, sin(a)); var o := d * g.randf_range(0.05, 0.36); var s := Vector3(-d.z, 0, d.x)
		var h := g.randf_range(1.00, 1.45); var lean := d * g.randf_range(0.10, 0.30); var b := v.size(); var top := o + lean + Vector3(0, h, 0)
		var low := top - Vector3(0, 0.20, 0) - lean * 0.16; var tip := top + lean * 0.75 + Vector3(0, 0.10, 0); var mid := low.lerp(tip, 0.55) + Vector3(0, 0.05, 0)
		for q in [[o - s * 0.012, 0.0, "8d8f52"], [o + s * 0.012, 0.0, "8d8f52"], [low, 0.70, "c2b47c"], [mid - s * wd, 0.88, "ddd2bb"], [mid + s * wd, 0.88, "ebe3d2"], [tip, 1.0, "f3eee4"]]:
			v.append(q[0]); u.append(Vector2(0, q[1])); c.append(Color(String(q[2])))
		f.append_array([b, b + 1, b + 2, b + 2, b + 3, b + 4, b + 3, b + 5, b + 4])
	return _mesh(v, u, c, f)

func _flower_low() -> ArrayMesh:
	var v := PackedVector3Array(); var u := PackedVector2Array(); var c := PackedColorArray(); var f := PackedInt32Array()
	var pal := ["ffffff", "ffc23a", "c9a2ff", "ff93b4"]
	for i in 4:
		var a := i * 1.7; var o := Vector3(cos(a), 0, sin(a)) * (0.10 + 0.09 * i); var h := 0.26 + 0.07 * (i % 3); var col := Color(String([pal[0], pal[1], pal[2], pal[3]][i]))
		var top := o + Vector3(cos(a) * 0.05, h, sin(a) * 0.05); var b := v.size()
		for q in [Vector3(-0.060, 0.028, 0), Vector3(0, -0.010, 0.060), Vector3(0.060, 0.028, 0), Vector3(0, 0.040, -0.060)]: v.append(top + q.rotated(Vector3.UP, a)); u.append(Vector2(0, 0.6)); c.append(col)
		f.append_array([b, b + 1, b + 2, b, b + 2, b + 3])
	return _mesh(v, u, c, f)

func _plume(n: int, strands: int) -> ArrayMesh:         # silver grass: thin stems, feathery heads bowing one way
	var v := PackedVector3Array(); var u := PackedVector2Array(); var c := PackedColorArray(); var f := PackedInt32Array()
	var g := RandomNumberGenerator.new(); g.seed = n
	for i in n:
		var a := i * TAU / n + g.randf(); var d := Vector3(cos(a), 0, sin(a)); var o := d * g.randf_range(0.05, 0.36); var s := Vector3(-d.z, 0, d.x)
		var h := g.randf_range(1.00, 1.45); var lean := d * g.randf_range(0.10, 0.30); var b := v.size()
		var top := o + lean + Vector3(0, h, 0)
		for q in [[o - s * 0.010, 0.0, "8d8f52"], [o + s * 0.010, 0.0, "8d8f52"], [top, 0.72, "c2b47c"]]:
			v.append(q[0]); u.append(Vector2(0, q[1])); c.append(Color(String(q[2])))
		f.append_array([b, b + 1, b + 2])
		var side := lean.normalized()
		for k in strands:      # fine strands along the upper stem
			b = v.size(); var y := -0.030 * k; var w2 := side.rotated(Vector3.UP, (k % 3 - 1) * 0.85 + g.randf_range(-0.2, 0.2))
			var root := top + Vector3(0, y, 0) - lean * (k * 0.028); var len := 0.15 + 0.012 * k
			var end := root + w2 * (len * 0.62) + Vector3(0, 0.20 - k * 0.030, 0); var mid := root.lerp(end, 0.5) + Vector3(0, 0.030, 0); var n2 := w2.cross(Vector3.UP) * 0.0080 + Vector3(0, 0.0055, 0)
			for q in [[root, 0.74, "c9b98e"], [mid - n2, 0.86, "ddd2bb"], [mid + n2, 0.86, "ebe3d2"], [end, 1.0, "f3eee4"]]:
				v.append(q[0]); u.append(Vector2(0, q[1])); c.append(Color(String(q[2])))
			f.append_array([b, b + 1, b + 2, b + 1, b + 3, b + 2])
		if i % 2 == 0:       # leaf blade
			b = v.size(); var l := d.rotated(Vector3.UP, 0.9)
			for q in [[o - l.cross(Vector3.UP) * 0.02, 0.0], [o + l.cross(Vector3.UP) * 0.02, 0.0], [o + l * 0.42 + Vector3(0, 0.62, 0), 0.5]]: v.append(q[0]); u.append(Vector2(0, q[1])); c.append(Color("a9ab66"))
			f.append_array([b, b + 1, b + 2])
	return _mesh(v, u, c, f)

func _flower() -> ArrayMesh:
	var v := PackedVector3Array(); var u := PackedVector2Array(); var c := PackedColorArray(); var f := PackedInt32Array()
	var g := RandomNumberGenerator.new(); g.seed = 5
	var pal := [["ffffff", "ffd34a"], ["ffc23a", "d9762a"], ["c9a2ff", "fff0a0"], ["ff93b4", "fff0b0"]]
	for i in 4:
		var a := i * 1.7; var o := Vector3(cos(a), 0, sin(a)) * (0.10 + 0.09 * i); var h := 0.26 + 0.07 * (i % 3); var p: Array = pal[(i / 2 + 0) % 4 if i < 2 else 2 + i % 2]
		var top := o + Vector3(cos(a) * 0.05, h, sin(a) * 0.05); var b := v.size()
		for q in [o - Vector3(0.008, 0, 0), o + Vector3(0.008, 0, 0), top]: v.append(q); u.append(Vector2(0, q.y * 1.6)); c.append(Color(0.45, 0.62, 0.30, 0.55))
		f.append_array([b, b + 1, b + 2]); b = v.size()
		v.append(top + Vector3(0, 0.012, 0)); u.append(Vector2(0, 0.6)); c.append(Color(String(p[1])))
		for k in 10:
			var t := k * TAU / 10.0; var r := 0.062 if k % 2 == 0 else 0.030
			v.append(top + Vector3(cos(t) * r, 0.020 if k % 2 == 0 else 0.004, sin(t) * r)); u.append(Vector2(0, 0.6)); c.append(Color(String(p[0])))
		for k in 10: f.append_array([b, b + 1 + k, b + 1 + (k + 1) % 10])
	return _mesh(v, u, c, f)
