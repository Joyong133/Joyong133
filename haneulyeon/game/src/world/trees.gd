class_name Trees extends Node3D
## Near plants are instanced per kind and detail level, distant trees come from merged blocks that hide the ones drawn here.

const CELL := 32.0
const LOW := ["bush_", "mushroom", "reeds", "lotus"]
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
var quality := 1.0
var _queue: Array = []
var _c := Vector3.ZERO
var _f := Vector3.FORWARD
var _far: ShaderMaterial
var giant: Array = []

func build(w: World) -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/world/inst.json"))
	_far = w.mat_far
	for n: String in d.names:
		names.append(n)
		var low := LOW.any(func(p): return n.begins_with(p))
		r0.append(13.0 if low else (15.0 if n.begins_with("bamboo") else 21.0))
		r1.append((30.0 if n.begins_with("mush") else 44.0) if low else (62.0 if n.begins_with("bamboo") else 80.0))
		var row := []
		for q in 2:
			var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.mesh = w.plants[n + "_%d" % q]
			m.instance_count = 260 if q else 90; m.visible_instance_count = 0
			var mi := MultiMeshInstance3D.new(); mi.multimesh = m; mi.material_override = w.mat_world
			mi.custom_aabb = AABB(Vector3(-400, -100, -400), Vector3(800, 400, 800)); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi); row.append(m)
		mm.append(row)
	for e: Array in d.at:
		var i := kind.size()
		kind.append(int(e[0])); pos.append(Vector3(e[1], e[2], e[3])); scl.append(e[4])
		var c := Vector2i(floori(e[1] / CELL), floori(e[3] / CELL))
		if not cells.has(c): cells[c] = PackedInt32Array()
		cells[c].append(i)
	for q in 3:
		var mi := MeshInstance3D.new(); mi.mesh = w.plants["giant_0_%d" % q]; mi.material_override = w.mat_world
		mi.position = Vector3(d.giant[0], d.giant[1], d.giant[2]); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_begin = [0.0, 45.0, 150.0][q]; mi.visibility_range_end = [45.0, 150.0, 0.0][q]
		add_child(mi)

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

func refresh(eye: Vector3, fwd: Vector3) -> void:
	_queue.clear(); buf.clear(); follow(eye, fwd)
	while not _queue.is_empty(): follow(eye, fwd)
	_commit()

func _cell(l: PackedInt32Array) -> void:
	for i in l:
		var p := pos[i]; var k := kind[i]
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
