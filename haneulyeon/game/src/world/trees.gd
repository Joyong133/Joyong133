class_name Trees extends Node3D
## Near plants are instanced per kind and detail level, distant trees come from merged blocks that hide the ones drawn here.

const CELL := 32.0
const LOW := ["bush_", "mushroom", "reeds", "lotus", "low_"]
var names: PackedStringArray
var kind: PackedInt32Array
var pos: PackedVector3Array
var scl: PackedFloat32Array
var cells := {}
var mm: Array = []           # [kind][level] -> MultiMesh
var buf: Array = []
var cnt: PackedInt32Array
var r0: PackedFloat32Array
var r1: PackedFloat32Array
var _big: Array[MeshInstance3D] = []         # the great tree, near and further away
var quality := 1.0:
	set(v):
		quality = v
		if _big.size() == 2: _big[0].visibility_range_end = 45.0 * v; _big[1].visibility_range_begin = 45.0 * v; _big[1].visibility_range_end = 150.0 * v
var _queue: Array = []
var _c := Vector3.ZERO
var _f := Vector3.FORWARD
var _far: ShaderMaterial
var giant: Array = []
var crown := {}              # leaves of a tree at size 1: middle, half height, radius
const REACH := 6.0
var stage: Array = []        # [where the viewer stands, what the viewer looks at] in a scene: nothing grows between them
var _crown: Array = []       # per kind, null for low plants
var _slots: Array = []       # trees that make room for the view: [index, radius now, seconds to stay, place]
var _look := 0.0
var _cut := true

func build(w: World) -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(G.land.path("inst.json")))
	_far = w.mat_far; giant = d.giant; crown = d.crown
	for i in 4: _slots.append([-1, 0.0, 0.0, Vector3(0, -1000, 0)])
	for n: String in d.names:
		names.append(n)
		var low := LOW.any(func(p): return n.begins_with(p))
		r0.append(13.0 if low else (15.0 if n.begins_with("bamboo") else 21.0))
		r1.append((30.0 if n.begins_with("mush") else 44.0) if low else (62.0 if n.begins_with("bamboo") else 80.0))
		var row := []
		for q in 2:
			var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.mesh = w.plants[n + "_%d" % q]
			m.instance_count = 260 if q else 90; m.visible_instance_count = 0
			var mi := MultiMeshInstance3D.new(); mi.multimesh = m
			mi.custom_aabb = AABB(Vector3(-400, -100, -400), Vector3(800, 400, 800)); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi); row.append(m)
		mm.append(row); _crown.append(crown.get(n.rsplit("_", true, 1)[0]))
	for e: Array in d.at:
		var i := kind.size()
		kind.append(int(e[0])); pos.append(Vector3(e[1], e[2], e[3])); scl.append(e[4])
		var c := Vector2i(floori(e[1] / CELL), floori(e[3] / CELL))
		if not cells.has(c): cells[c] = PackedInt32Array()
		cells[c].append(i)
	for q in 2:
		var mi := MeshInstance3D.new(); mi.mesh = w.plants["giant_0_%d" % q]
		mi.position = Vector3(d.giant[0], d.giant[1], d.giant[2]); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi); _big.append(mi)
	quality = quality

func follow(eye: Vector3, fwd: Vector3) -> void:
	if _queue.is_empty():
		_commit()
		_c = eye; _f = Vector3(fwd.x, 0, fwd.z).normalized()
		var R := 80.0 * quality; var a := Vector2i(floori((eye.x - R) / CELL), floori((eye.z - R) / CELL)); var b := Vector2i(floori((eye.x + R) / CELL), floori((eye.z + R) / CELL))
		for z in range(a.y, b.y + 1): for x in range(a.x, b.x + 1):
			if not cells.has(Vector2i(x, z)): continue
			var o := Vector2(x * CELL + 16.0 - eye.x, z * CELL + 16.0 - eye.z)
			if o.length() > R + 23.0: continue
			if o.length() > 40.0 and o.normalized().dot(Vector2(_f.x, _f.z)) < -0.25: continue
			_queue.append(cells[Vector2i(x, z)])
		buf.clear()
		for k in names.size(): buf.append([PackedFloat32Array(), PackedFloat32Array()])
		if _queue.is_empty(): _commit(); return
	for step in 7:
		if _queue.is_empty(): break
		_cell(_queue.pop_back())

func open_view(eye: Vector3, hero: Vector3, dt: float) -> void:
	## leaves between the eye and the hero, and around the eye, give way
	RenderingServer.global_shader_parameter_set("g_eye", eye)
	_look -= dt
	if _look <= 0.0 or _cut:
		_look = 0.08; var m := (eye + hero) * 0.5; var half := eye.distance_to(hero) * 0.5; var hits := []
		if half < 8.0:
			for z in range(floori((m.z - 9.0) / CELL), floori((m.z + 9.0) / CELL) + 1): for x in range(floori((m.x - 9.0) / CELL), floori((m.x + 9.0) / CELL) + 1):
				for i: int in cells.get(Vector2i(x, z), PackedInt32Array()):
					if _crown[kind[i]] == null: continue
					var p := pos[i]; var c: Array = _crown[kind[i]]; var s := scl[i]; var far := Vector2(p.x - m.x, p.z - m.z).length()
					if far < c[2] * s + half and _through(p, c, s, eye, hero): hits.append([far, i, p])
			var gp := Vector3(giant[0], giant[1], giant[2])
			if _through(gp, crown.giant, 1.0, eye, hero): hits.append([0.0, -2, gp])
		hits.sort_custom(func(a, b): return a[0] < b[0])
		for h: Array in hits.slice(0, 4):
			var free := -1
			for k in 4:
				if _slots[k][0] == h[1]: free = k; break
				if free < 0 and _slots[k][1] <= 0.0 and _slots[k][2] <= 0.0: free = k
			if free >= 0: _slots[free][0] = h[1]; _slots[free][3] = h[2]; _slots[free][2] = 0.5
	for k in 4:
		var s: Array = _slots[k]
		if s[0] == -1: continue
		s[2] -= dt; var to := REACH if s[2] > 0.0 else 0.0; s[1] = to if _cut else move_toward(s[1], to, dt * (20.0 if to > 0.0 else 12.0))
		RenderingServer.global_shader_parameter_set("g_open%d" % k, Vector4(s[3].x, s[3].y, s[3].z, s[1]))
		if s[1] <= 0.0 and s[2] <= 0.0: s[0] = -1
	_cut = false

func _through(p: Vector3, c: Array, s: float, a: Vector3, b: Vector3) -> bool:
	for i in 5:
		var q := a.lerp(b, i * 0.25) - p; var h: float = (q.y - c[0] * s) / (c[1] * s); var r: float = Vector2(q.x, q.z).length() / (c[2] * s)
		if r * r + h * h * h * h < 1.0: return true
	return false

func refresh(eye: Vector3, fwd: Vector3) -> void:
	_cut = true
	_queue.clear(); buf.clear(); follow(eye, fwd)
	while not _queue.is_empty(): follow(eye, fwd)
	_commit()

func _in_the_way(p: Vector3, r := 0.0) -> bool:
	## in a scene: between the viewer and the faces. r = how far the leaves reach
	var e: Vector3 = stage[0]; var v := Vector2(stage[1].x - e.x, stage[1].z - e.z); var L := v.length(); var q := Vector2(p.x - e.x, p.z - e.z)
	if q.length() < 2.3 + r: return true
	if L > 14.0 or L < 0.1: return q.length() < 2.8 + r
	v /= L; var a := q.dot(v); return a > -0.5 and a < L + 0.9 + r and absf(q.cross(v)) < 0.7 + a * 0.62 + r

func _cell(l: PackedInt32Array) -> void:
	var scene_ := stage.size() == 2
	for i in l:
		var p := pos[i]; var k := kind[i]
		if scene_ and _in_the_way(p, _crown[k][2] * scl[i] * 0.8 if _crown[k] != null else 0.0): continue
		var dx := p.x - _c.x; var dz := p.z - _c.z; var dy := p.y - _c.y
		var d := sqrt(dx * dx + dz * dz)
		if d > r1[k] * quality: continue
		if d > 14.0 and (dx * _f.x + dz * _f.z) < -0.17 * d: continue
		var q := 0 if d + absf(dy) * 0.5 < r0[k] * quality else 1
		var s := scl[i]
		buf[k][q].append_array(PackedFloat32Array([s, 0, 0, p.x, 0, s, 0, p.y, 0, 0, s, p.z]))

func _commit() -> void:
	if buf.is_empty(): return
	for k in names.size():
		for q in 2:
			var m: MultiMesh = mm[k][q]; var b: PackedFloat32Array = buf[k][q]
			var n := mini(b.size() / 12, m.instance_count)
			if n == 0:
				if m.visible_instance_count != 0: m.visible_instance_count = 0
				continue
			b.resize(m.instance_count * 12)
			m.buffer = b; m.visible_instance_count = n
	_far.set_shader_parameter("centre", _c); _far.set_shader_parameter("reach", quality)
