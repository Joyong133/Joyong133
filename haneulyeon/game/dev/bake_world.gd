extends SceneTree
# dev only: godot --headless --path game --script res://dev/bake_world.gd -- <work dir> <land>   raw arrays from tools/worldgen/bake.py -> engine resources in assets/lands/<land>; "props" instead of a land: the shared things in assets/world
const N := 513
const G := 1.25
var dir := ""
var to := ""

func _init():
	dir = OS.get_cmdline_user_args()[0]; to = OS.get_cmdline_user_args()[1]
	var t := Time.get_ticks_msec()
	if to == "props": to = "res://assets/world/"; _plants("props"); quit(); return
	to = "res://assets/lands/%s/" % to; DirAccess.make_dir_recursive_absolute(to)
	_static()
	print("static ", Time.get_ticks_msec() - t)
	_plants("plants")
	print("plants ", Time.get_ticks_msec() - t)
	_terrain()
	print("terrain ", Time.get_ticks_msec() - t)
	_heights()
	_sun()
	for f in ["markers", "inst"]:
		DirAccess.copy_absolute(dir + "/" + f + ".json", ProjectSettings.globalize_path(to + f + ".json"))
	quit()

func _read(n: String) -> Array:
	return [FileAccess.get_file_as_bytes(dir + "/" + n + ".bin"), JSON.parse_string(FileAccess.get_file_as_string(dir + "/" + n + ".json"))]

func _sl(b: PackedByteArray, r: Array) -> PackedByteArray:
	return b.slice(int(r[0]), int(r[0]) + int(r[1]))

func _arrays(b: PackedByteArray, m: Dictionary) -> Array:
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = _sl(b, m.v).to_vector3_array()
	a[Mesh.ARRAY_NORMAL] = _sl(b, m.n).to_vector3_array()
	a[Mesh.ARRAY_TEX_UV] = _sl(b, m.uv).to_vector2_array()
	a[Mesh.ARRAY_TEX_UV2] = _sl(b, m.uv2).to_vector2_array()
	a[Mesh.ARRAY_COLOR] = _sl(b, m.c).to_color_array()
	a[Mesh.ARRAY_INDEX] = _sl(b, m.f).to_int32_array()
	return a

func _mesh(a: Array, lod: bool) -> ArrayMesh:
	var im := ImporterMesh.new()
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, null, "", Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
	if lod: im.generate_lods(60.0, 25.0, [])
	return im.get_mesh()

func _add(root: Node, n: Node, nm: String):
	n.name = nm; root.add_child(n); n.owner = root

func _save(root: Node, p: String):
	var ps := PackedScene.new(); ps.pack(root)
	print(p, " ", ResourceSaver.save(ps, p, ResourceSaver.FLAG_COMPRESS)); root.free()

func _static():
	var r := _read("static"); var b: PackedByteArray = r[0]
	var root := Node3D.new(); root.name = "Static"
	var col := Node3D.new(); col.name = "Collision"
	for m in r[1]:
		var nm: String = m.name
		if m.has("col"):
			var sh := ConcavePolygonShape3D.new(); sh.set_faces(_sl(b, m.col).to_vector3_array()); sh.backface_collision = false
			var sb := StaticBody3D.new(); sb.collision_layer = 1; sb.collision_mask = 0; _add(col, sb, nm)
			var cs := CollisionShape3D.new(); cs.shape = sh; sb.add_child(cs); cs.owner = col
			continue
		var mi := MeshInstance3D.new(); mi.mesh = _mesh(_arrays(b, m), nm[0] == "c" or nm[0] == "d")
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		if m.has("tier") and int(m.tier) > 0:
			mi.visibility_range_end = 135.0 if int(m.tier) == 1 else 62.0
		if nm.begins_with("f_"): mi.custom_aabb = mi.mesh.get_aabb().grow(float(m.hw))            # trees on the horizon: corners are opened by the shader
		if m.has("xf"):
			var x: Array = m.xf
			mi.transform = Transform3D(Vector3(x[0],x[1],x[2]), Vector3(x[3],x[4],x[5]), Vector3(x[6],x[7],x[8]), Vector3(x[9],x[10],x[11]))
		_add(root, mi, nm)
	_save(root, to + "static.scn"); _save(col, to + "collision.scn")

func _plants(what: String):
	var r := _read(what); var root := Node3D.new(); root.name = what.capitalize()
	var card := {}
	for m in r[1]:
		if String(m.name).ends_with("_c"): card[String(m.name).trim_suffix("_c")] = m
	for m in r[1]:
		if String(m.name).ends_with("_c"): continue
		var a := _arrays(r[0], m)
		if card.has(m.name):               # stem and leaves in one piece: solid parts have 64 added to their texture layer
			while a[Mesh.ARRAY_VERTEX].size() % 4 != 0:             # the shader tells the corners of a card by the number of the vertex
				a[Mesh.ARRAY_VERTEX].append(Vector3.ZERO); a[Mesh.ARRAY_NORMAL].append(Vector3.UP); a[Mesh.ARRAY_TEX_UV].append(Vector2.ZERO); a[Mesh.ARRAY_TEX_UV2].append(Vector2.ZERO); a[Mesh.ARRAY_COLOR].append(Color.WHITE)
			var b := _arrays(r[0], card[m.name]); var u: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2]; var n0: int = a[Mesh.ARRAY_VERTEX].size(); var f: PackedInt32Array = b[Mesh.ARRAY_INDEX]
			for i in u.size(): u[i].x += 64.0
			for i in f.size(): f[i] += n0
			a[Mesh.ARRAY_TEX_UV2] = u; b[Mesh.ARRAY_INDEX] = f
			for k in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2, Mesh.ARRAY_COLOR, Mesh.ARRAY_INDEX]: a[k].append_array(b[k])
		var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, null, "cards" if card.has(m.name) else "solid", Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
		var mi := MeshInstance3D.new(); mi.mesh = im.get_mesh(); _add(root, mi, m.name)
	_save(root, to + what + ".scn")

func _terrain():
	var h := FileAccess.get_file_as_bytes(dir + "/h513.bin").to_float32_array()
	var rim := FileAccess.get_file_as_bytes(dir + "/r513.bin").to_float32_array()          # metres inside the edge
	var sink := FileAccess.get_file_as_bytes(dir + "/s513.bin").to_float32_array()
	var root := Node3D.new(); root.name = "Terrain"
	const C := 64
	for cz in 8: for cx in 8:
		var v := PackedVector3Array(); var any := false
		for z in C + 1: for x in C + 1:
			var i := (cz * C + z) * N + cx * C + x; var p := Vector3((cx * C + x) * G - 320.0, h[i] - sink[i], (cz * C + z) * G - 320.0)
			if rim[i] > 0.0: any = true
			else:                          # what would stick out over the edge is pulled back to it
				var r := Vector2(p.x, p.z).length(); var k := (r + rim[i]) / r; var fx := (p.x * k + 320.0) / G; var fz := (p.z * k + 320.0) / G; var ix := clampi(int(fx), 0, N - 2); var iz := clampi(int(fz), 0, N - 2); fx -= ix; fz -= iz; var q := iz * N + ix
				p = Vector3(p.x * k, lerpf(lerpf(h[q], h[q + 1], fx), lerpf(h[q + N], h[q + N + 1], fx), fz), p.z * k)
			v.append(p)
		if not any: continue
		# skirt ring: copies of the border, lowered
		var ring := PackedInt32Array()
		for x in C: ring.append(x)
		for z in C: ring.append(z * (C + 1) + C)
		for x in C: ring.append(C * (C + 1) + C - x)
		for z in C: ring.append((C - z) * (C + 1))
		var s0 := v.size()
		for i in ring: v.append(v[i] - Vector3(0, 2.2, 0))
		var lods := {}; var base := PackedInt32Array()
		var key := {1: 0.0, 2: 0.11, 4: 0.30, 8: 0.75}
		for st: int in [1, 2, 4, 8]:
			var f := PackedInt32Array(); var kept := {}
			for z in range(0, C, st): for x in range(0, C, st):
				var a := z * (C + 1) + x; var b := a + st; var c := a + st * (C + 1); var d := c + st
				var g := (cz * C + z) * N + cx * C + x
				var r0 := maxf(maxf(rim[g], rim[g + st]), maxf(rim[g + st * N], rim[g + st * N + st]))
				if r0 <= 0.0: continue
				kept[Vector2i(x, z)] = true; f.append_array([a, b, d, a, d, c])
			for i in range(0, ring.size(), st):
				var o := i % C; var e: Vector2i = [Vector2i(o, 0), Vector2i(C - st, o), Vector2i(C - st - o, C - st), Vector2i(0, C - st - o)][i / C]
				if not kept.has(e): continue
				var j := (i + st) % ring.size()
				f.append_array([ring[i], s0 + i, s0 + j, ring[i], s0 + j, ring[j]])
			if st == 1: base = f
			else: lods[key[st]] = f
		var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_INDEX] = base
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar, [], lods)
		var mi := MeshInstance3D.new(); mi.mesh = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _add(root, mi, "T_%d_%d" % [cx, cz])
	_save(root, to + "terrain.scn")
	var hs := h.duplicate()
	for i in hs.size():
		if rim[i] < 0.2: hs[i] = NAN
	var shp := HeightMapShape3D.new(); shp.map_width = N; shp.map_depth = N; shp.map_data = hs
	ResourceSaver.save(shp, to + "ground_shape.res", ResourceSaver.FLAG_COMPRESS)

func _heights():
	var im := Image.create_from_data(1024, 1024, false, Image.FORMAT_RF, FileAccess.get_file_as_bytes(dir + "/h1024.bin")); im.convert(Image.FORMAT_RH)
	ResourceSaver.save(im, to + "height.res", ResourceSaver.FLAG_COMPRESS)
	ResourceSaver.save(Image.create_from_data(80, 80, false, Image.FORMAT_RGB8, FileAccess.get_file_as_bytes(dir + "/tiles.bin")), to + "tiles.res")
	im = Image.create_from_data(N, N, false, Image.FORMAT_RF, FileAccess.get_file_as_bytes(dir + "/w513.bin"))
	ResourceSaver.save(im, to + "water.res", ResourceSaver.FLAG_COMPRESS)

func _sun():
	var im := Image.load_from_file(ProjectSettings.globalize_path(to + "ground_light.png"))
	im.convert(Image.FORMAT_RGB8); im.resize(512, 512, Image.INTERPOLATE_BILINEAR)
	var d := im.get_data(); var o := PackedByteArray(); o.resize(512 * 512)
	for i in o.size(): o[i] = d[i * 3]
	var src := FileAccess.get_file_as_string("res://src/lands/%s.gd" % to.get_base_dir().get_file()); var cv := RegEx.create_from_string("\\bcover = ([0-9.]+)").search(src)          # the script itself cannot be used here: no autoloads
	if cv and float(cv.get_string(1)) > 0.0:          # where the snow is trodden away
		var b := PackedByteArray(); b.resize(512 * 512)
		for i in b.size(): b[i] = d[i * 3 + 2]
		ResourceSaver.save(Image.create_from_data(512, 512, false, Image.FORMAT_L8, b), to + "bare.res", ResourceSaver.FLAG_COMPRESS)
	print("sunmap ", ResourceSaver.save(Image.create_from_data(512, 512, false, Image.FORMAT_L8, o), to + "sunmap.res", ResourceSaver.FLAG_COMPRESS))
