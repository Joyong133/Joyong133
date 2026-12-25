class_name Dress extends Node3D
## Roadside furniture generated from the route data: direction signs, speed limits, terminals and the rest area.  Child of KWorld.
const L := {"SHOP": 7, "OFF": 5, "CONC": 11, "GALV": 12, "RMETAL": 16, "PLAIN": 20, "LAMP": 21, "TILEW": 25, "ASPH": 26, "BRICKP": 23, "GLASSD": 30, "COMM": 6}
const LOTL := [[22.5, -36.0], [22.5, 0.0], [22.5, 36.0], [-9.0, -36.0], [-9.0, 0.0], [-9.0, 36.0]]
var W; var trip: Trip; var main; var items := []; var live := {}; var atlas: ShaderMaterial; var common: ShaderMaterial; var stat: ShaderMaterial; var glowm: ShaderMaterial; var font: Font; var boards := {}; var frame := 0
func _ready() -> void:
	var sh := load("res://shaders/sign.gdshader"); atlas = ShaderMaterial.new(); atlas.shader = sh; common = ShaderMaterial.new(); common.shader = sh; common.set_shader_parameter("tex", load("res://tex/signs_common.png")); font = load("res://fonts/NanumGothic-ExtraBold.ttf")
func load_route(t: Trip) -> void:
	trip = t
	for k in live: live[k].queue_free()
	live.clear(); items.clear(); atlas.set_shader_parameter("tex", load("res://tex/signs_%s.png" % t.id)); var S: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/%s_signs.json" % t.id)); var ln := t.length
	for q in S:
		if q.k == "guide": add_item(q.s, "guide", q.c, -1); continue
		var at: PackedFloat32Array = W.attr(q.s - 1000.0)
		if int(at[7]) > 1: continue
		if q.k == "rest": add_item(q.s - 2000.0, "board", q.c, 0); add_item(q.s - 1000.0, "board", q.c, 1); add_item(q.s - 160.0, "board", q.c, 3)
		else: add_item(q.s - 2000.0, "board", q.c, 0); add_item(q.s - 1000.0, "gantry", q.c, 1); add_item(q.s - 480.0, "board", q.c, 2); add_item(q.s - 120.0, "gantry", q.c, 3)
	var s := 3200.0; var i := 0
	while s < ln - 1500.0:
		var at: PackedFloat32Array = W.attr(s); var mw := int(at[6]) & 1; add_item(s, "common", (1 if at[9] < 26.5 or not mw else (0 if at[0] >= 4 else 1)) if mw else 2 if at[7] <= 1 else 3, -1); s += 5300.0
	s = 9000.0
	while s < ln - 9000.0: i += 1; add_item(s, "common", 5 if i % 3 else 7, -1); s += 14700.0
	s = 5200.0
	while s < 62000.0:
		if W.attr(s)[0] >= 4 and (int(W.attr(s)[6]) & 1): add_item(s, "bus", 4, -1)
		s += 2500.0
	for q in t.meta.tunnels:
		if (q.b - q.a) * 4.0 > 250.0: add_item(q.a * 4.0 - 180.0, "common", 6, -1); add_item(q.a * 4.0 - 2.0, "tname", q.name, (q.b - q.a) * 4.0)
	add_item(0.0, "terminal", 0, 0); add_item(ln, "terminal", 1, 0); add_item(t.s_of(t.rest_t()[0] + 1.0), "rest", 0, 0)
	items.sort_custom(func(a, b): return a.s < b.s)
func add_item(s: float, k: String, c, d) -> void: items.append({"s": s, "k": k, "c": c, "d": d, "id": items.size()})
func step(_p: PackedFloat64Array) -> void:
	frame += 1; area_globals()
	if frame % 7: return
	var a: PackedFloat64Array = W.anchor(); var made := 0
	for q in items:
		var d: float = q.s - trip.s; var big: bool = q.k == "terminal" or q.k == "rest"; var on := d > -140.0 and d < (1500.0 if big else 750.0)
		if on and not live.has(q.id):
			if made > 0 and main.ready_world: continue
			made += 1; var n := build(q)
			add_child(n); live[q.id] = n; n.set_meta("a", Vector2.INF)
		elif not on and live.has(q.id): live[q.id].queue_free(); live.erase(q.id)
		if on:
			var n: Node3D = live[q.id]
			if n.get_meta("a") != Vector2(a[0], a[1]): n.set_meta("a", Vector2(a[0], a[1])); n.transform = xf(q.s)
func area_globals() -> void:
	var o := Vector4.ZERO; var x := Vector4(1, 0, 0, 0); var nt: float = main.env.night
	if nt > 0.02:
		for id in live:
			var k: String = items_by_id(id)
			if k != "rest" and k != "terminal": continue
			var g: Transform3D = (live[id] as Node3D).global_transform
			if g.origin.length() < 700.0: var r := g.basis.x.normalized(); o = Vector4(g.origin.x, g.origin.y, g.origin.z, nt * 0.95); x = Vector4(r.x, r.y, r.z, 1.0 if k == "rest" else 0.0)
	RenderingServer.global_shader_parameter_set("lot_o", o); RenderingServer.global_shader_parameter_set("lot_x", x)
func items_by_id(id: int) -> String:
	for q in items: if q.id == id: return q.k
	return ""
func lamp_heads(n: Node3D, pos: Array, h: float) -> void: # lit heads and their halo
	begin()
	for q in pos: box(Vector3(q[0], h - 0.09, q[1]), Vector3(1.7, 0.05, 0.24), Color.WHITE)
	done(n, main.lamp_mat); var g := SurfaceTool.new(); g.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q in pos:
		for u in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]: g.set_normal(Vector3.UP); g.set_uv(u); g.set_uv2(Vector2(1.5, 0)); g.set_color(Color(1.0, 0.92, 0.76, 0.9)); g.add_vertex(Vector3(q[0], h - 0.15, q[1]))
	var i := MeshInstance3D.new(); i.mesh = g.commit(); i.material_override = main.glow_mat; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.extra_cull_margin = 8.0; n.add_child(i)
func xf(s: float) -> Transform3D: # route frame at s: x right, y up, -z along the route
	var p: PackedFloat64Array = W.pose(s, 0.0); return Transform3D(Basis(Vector3.UP, -p[3]), W.to_local_en(p[0], p[1], p[2]))
# ---- mesh helpers --------------------------------------------------------------------------------------------
var st: SurfaceTool
func begin() -> void: st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, u0: Vector2, u1: Vector2, col: Color) -> void: # a bottom-left, b bottom-right, c top-right, d top-left as seen from the front
	var P := [a, b, c, d]; var U := [Vector2(u0.x, u1.y), u1, Vector2(u1.x, u0.y), u0]; var ix := [0, 1, 2, 0, 2, 3] if (b - a).cross(c - a).dot(n) < 0.0 else [0, 2, 1, 0, 3, 2]
	for i in ix:
		st.set_normal(n); st.set_uv(U[i]); st.set_color(col); st.add_vertex(P[i])
func lay(k: String, r := 1.0, g := 1.0, b := 1.0) -> Color: return Color(r, g, b, (L[k] + 0.5) / 32.0)
func box(o: Vector3, s: Vector3, c: Color, t := 4.0) -> void: # o centre
	var h := s * 0.5
	for f in [[Vector3.RIGHT, Vector3.BACK], [Vector3.LEFT, Vector3.FORWARD], [Vector3.BACK, Vector3.LEFT], [Vector3.FORWARD, Vector3.RIGHT]]:
		var n: Vector3 = f[0]; var u: Vector3 = f[1]; var w := absf(u.dot(s)); var p := o + n * absf(n.dot(h)); var uu := u * w * 0.5; var vv := Vector3.UP * h.y; quad(p - uu - vv, p + uu - vv, p + uu + vv, p - uu + vv, n, Vector2(0, 0), Vector2(w / t, s.y / t), c)
	for k in [1.0, -1.0]:
		var p: Vector3 = o + Vector3.UP * h.y * k; quad(p + Vector3(-h.x, 0, h.z), p + Vector3(h.x, 0, h.z), p + Vector3(h.x, 0, -h.z), p + Vector3(-h.x, 0, -h.z), Vector3.UP * k, Vector2(0, 0), Vector2(s.x / t, s.z / t), c)
func done(par: Node3D, m: Material) -> void: var i := MeshInstance3D.new(); i.mesh = st.commit(); i.material_override = m; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; par.add_child(i)
func cell(c: int) -> Array: return [Vector2((c % 4) * 512 + 1, (c / 4) * 224 + 1) / Vector2(2048, 4096), Vector2((c % 4) * 512 + 511, (c / 4) * 224 + 223) / Vector2(2048, 4096)]
# text rendered once into a texture (terminal and rest-area name boards)
func text_mat(txt: String, w: int, h: int, bg: Color, fg: Color, size: int, lit := 0.6) -> ShaderMaterial:
	var key := txt + str(w)
	if boards.has(key): return boards[key]
	var vp := SubViewport.new(); vp.size = Vector2i(w, h); vp.render_target_update_mode = SubViewport.UPDATE_ONCE; vp.disable_3d = true; vp.transparent_bg = false; var r := ColorRect.new(); r.color = bg; r.size = Vector2(w, h); vp.add_child(r); var l := Label.new(); l.text = txt; l.add_theme_font_override("font", font); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", fg); l.size = Vector2(w, h); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; vp.add_child(l); add_child(vp); var m := ShaderMaterial.new(); m.shader = atlas.shader; m.set_shader_parameter("tex", vp.get_texture()); m.set_shader_parameter("lit", lit); boards[key] = m; return m
func board_quad(par: Node3D, m: Material, c: Vector3, w: float, h: float, n: Vector3) -> void: var u := Vector3.UP.cross(n) * w * 0.5; var v := Vector3.UP * h * 0.5; begin(); quad(c - u - v, c + u - v, c + u + v, c - u + v, n, Vector2.ZERO, Vector2.ONE, Color.WHITE); done(par, m)
func build(q: Dictionary) -> Node3D:
	var at: PackedFloat32Array = W.attr(q.s); var fl := int(at[6]); var tn := fl & 4; var hw := at[0] * at[1] * 0.5; var R := at[2] + hw + (3.6 if fl & 1 else 1.2); var n := Node3D.new(); var g := lay("GALV", 0.70, 0.72, 0.74)
	match q.k:
		"board", "gantry", "guide":
			if tn: return n
			var bw := 5.9; var bh := bw * 224.0 / 512.0; var y0 := 5.7 if q.k != "guide" else 5.5; var cx: float = R - 1.9 - bw * 0.5 if q.k != "guide" else R - 1.2 - bw * 0.5; begin(); var c := cell(q.c); quad(Vector3(cx - bw / 2, y0, 0), Vector3(cx + bw / 2, y0, 0), Vector3(cx + bw / 2, y0 + bh, 0), Vector3(cx - bw / 2, y0 + bh, 0), Vector3.BACK, c[0], c[1], Color.WHITE)
			if q.d >= 0:
				var x0: float = q.d * 256.0 / 2048.0; quad(Vector3(cx + bw / 2 - 2.6, y0 + bh + 0.05, 0), Vector3(cx + bw / 2, y0 + bh + 0.05, 0), Vector3(cx + bw / 2, y0 + bh + 0.70, 0), Vector3(cx + bw / 2 - 2.6, y0 + bh + 0.70, 0), Vector3.BACK, Vector2(x0, 4032.0 / 4096.0), Vector2(x0 + 0.125, 1.0), Color.WHITE)
			done(n, atlas); begin(); var top := y0 + bh + 0.5
			if q.k == "gantry": # full portal across the carriageway
				var xl := at[2] - hw - (1.0 if fl & 1 else 0.3); box(Vector3(R + 0.3, top / 2, 0.3), Vector3(0.38, top, 0.38), g); box(Vector3(xl - 0.4, top / 2, 0.3), Vector3(0.38, top, 0.38), g)
				for y in [y0 + 0.5, y0 + bh - 0.3]: box(Vector3((R + xl) / 2, y, 0.3), Vector3(R - xl + 0.7, 0.22, 0.22), g)
				var k := xl
				while k < R: box(Vector3(k, y0 + bh / 2 + 0.1, 0.3), Vector3(0.09, bh - 0.9, 0.09), g); k += 1.6
			else: box(Vector3(R + 0.2, top / 2, 0.25), Vector3(0.34, top, 0.34), g); box(Vector3((cx + R) / 2 - 0.8, y0 + 0.7, 0.22), Vector3(R - cx + 2.0, 0.18, 0.18), g); box(Vector3((cx + R) / 2 - 0.8, y0 + bh - 0.6, 0.22), Vector3(R - cx + 2.0, 0.18, 0.18), g)
			done(n, stat)
		"common", "bus":
			if tn: return n
			var i := int(q.c); var a := Vector2(i % 4, i / 4) * Vector2(0.25, 0.5); var x: float = R - 0.9 if q.k == "common" else at[2] - hw - 0.7; var y := 2.7; var w := 1.35
			if q.k == "bus": y = 3.0; w = 1.2
			begin(); quad(Vector3(x - w / 2, y, 0), Vector3(x + w / 2, y, 0), Vector3(x + w / 2, y + w, 0), Vector3(x - w / 2, y + w, 0), Vector3.BACK, a + Vector2(0.003, 0.006), a + Vector2(0.247, 0.494), Color.WHITE); done(n, common); begin(); box(Vector3(x, (y + w) / 2, 0.06), Vector3(0.09, y + w - 0.1, 0.09), g); done(n, stat)
		"tname": if String(q.c) != "": board_quad(n, text_mat("%s  %s" % [q.c, ("%d m" % int(q.d)) if q.d < 1000 else "%.1f km" % (q.d / 1000.0)], 768, 128, Color(0.93, 0.92, 0.88), Color(0.10, 0.11, 0.12), 66, 0.15), Vector3(at[2], 9.6, 0.3), 9.0, 1.5, Vector3.BACK)
		"terminal": path = own_path(q.s); terminal(n, int(q.c))
		"rest": path = own_path(q.s); rest(n)
	return n
# path of our own coach around station s in the local frame of that station; parked vehicles must keep clear of it
func own_path(s: float) -> PackedVector2Array:
	var o := PackedVector2Array(); var x := xf(s).affine_inverse(); var k := -170.0
	while k <= 170.0:
		if s + k > -2.0 and s + k < trip.length + 2.0: var p: PackedFloat64Array = W.pose(s + k, 0.0); var q: Vector3 = x * W.to_local_en(p[0], p[1], p[2]); o.append(Vector2(q.x, q.z))
		k += 2.0
	return o
var path: PackedVector2Array
func clear_of(q: Array, half: float) -> bool:
	var f := Vector2(sin(q[2]), cos(q[2])) * half; var c := Vector2(q[0], q[1])
	for p in path: if p.distance_to(Geometry2D.get_closest_point_to_segment(p, c - f, c + f)) < 3.3: return false
	return true
func coaches(n: Node3D, pos: Array, mi: int = 5) -> void: # pos: [x, z, yaw]
	pos = pos.filter(func(q): return clear_of(q, 6.0 if mi == 5 else 2.4))
	if pos.is_empty(): return
	var T: Traffic = main.traffic; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = T.meshes[mi]; mm.instance_count = pos.size(); var C := [Color(.80, .81, .82), Color(.62, .06, .05), Color(.06, .16, .42), Color(.80, .81, .82), Color(.12, .34, .26), Color(.74, .70, .60)]
	for i in pos.size(): mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, pos[i][2]), Vector3(pos[i][0], 0.02, pos[i][1]))); mm.set_instance_color(i, C[(i * 7 + int(absf(pos[i][1]))) % 6])
	var q := MultiMeshInstance3D.new(); q.multimesh = mm; q.material_override = T.car_mat; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(q)
func glass_front(par: Node3D, x: float, y0: float, z0: float, z1: float, h: float, tex: String) -> void:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/hall.gdshader"); m.set_shader_parameter("tex", load("res://tex/%s.png" % tex)); begin(); quad(Vector3(x, y0, z0), Vector3(x, y0, z1), Vector3(x, y0 + h, z1), Vector3(x, y0 + h, z0), Vector3.LEFT, Vector2(0.0, 1.0 - h / 4.6), Vector2((z1 - z0) / 8.0, 1.0), Color.WHITE); done(par, m)
func terminal(n: Node3D, arr: int) -> void: # platform on the door side, canopy, departure hall
	var zo := 0.0; var root := n
	while zo < 18.0:
		var ok := true
		for p in path: if p.x > 0.7 and p.x < 27.0 and p.y > -22.6 + zo and p.y < 26.6 + zo: ok = false
		if ok: break
		zo += 1.0
	n = Node3D.new(); n.position.z = zo; root.add_child(n); var x0 := 2.35; var wh := Vector3(3.6, 0.17, 46.0); var g := lay("PLAIN", 0.80, 0.82, 0.84); begin(); box(Vector3(x0 + 1.8, 0.085, 2.0), wh, lay("TILEW", 0.9, 0.9, 0.88), 2.0)
	for i in 6:
		var z := -17.0 + i * 7.6; box(Vector3(x0 + 2.0, 2.45, z), Vector3(0.34, 4.6, 0.34), lay("PLAIN", 0.88, 0.88, 0.86)); box(Vector3(x0 + 2.9, 0.55, z + 3.0), Vector3(0.5, 0.06, 1.9), lay("PLAIN", 0.35, 0.22, 0.12)); box(Vector3(x0 + 3.12, 0.80, z + 3.0), Vector3(0.06, 0.5, 1.9), lay("PLAIN", 0.35, 0.22, 0.12))
	box(Vector3(x0 + 1.2, 4.95, 2.0), Vector3(7.4, 0.42, 48.0), lay("PLAIN", 0.86, 0.87, 0.88)); box(Vector3(x0 - 2.52, 4.95, 2.0), Vector3(0.06, 0.62, 48.0), lay("PLAIN", 0.10, 0.22, 0.42))
	box(Vector3(x0 + 13.0, 7.2, 2.0), Vector3(18.6, 14.2, 46.4), lay("OFF", 0.95, 0.95, 0.93), 12.0); done(n, stat); glass_front(n, x0 + 3.59, 0.17, -21.0, 25.0, 4.58, "hall")
	begin()
	for i in 12:
		var z := -19.0 + i * 3.9; box(Vector3(x0 + 0.4, 4.72, z), Vector3(0.16, 0.05, 1.3), Color(1, 1, 1, 1))
	done(n, main.lamp_mat); var dest: String = trip.meta.dest; var nm: String = trip.meta.terminal if arr else trip.meta.origin
	for i in 5:
		var z := -13.2 + i * 7.6; board_quad(n, text_mat(("%d  %s 우등" % [i + 5, ["대전", "%s" % dest, "전주", "청주", "진주"][i]]) if not arr else ("하차 %d" % (i + 1)), 512, 112, Color(0.05, 0.12, 0.30), Color(1, 1, 1), 62, 0.9), Vector3(x0 + 0.1, 4.30, z), 2.6, 0.57, Vector3.BACK)
	board_quad(n, text_mat(nm, 1024, 128, Color(0.94, 0.95, 0.96), Color(0.06, 0.20, 0.48), 84, 0.7), Vector3(x0 + 3.55, 5.9, -6.0), 13.0, 1.62, Vector3.LEFT); board_quad(n, text_mat(nm, 1024, 128, Color(0.94, 0.95, 0.96), Color(0.06, 0.20, 0.48), 84, 0.7), Vector3(x0 + 10.0, 12.2, 25.4), 13.0, 1.62, Vector3.BACK)
	coaches(root, [[-3.8, 0.4, 0.0], [-7.6, -0.3, 0.0], [-15.2, 0.6, 0.0], [-19.0, 0.0, 0.0]] if not arr else [[-3.8, 1.0, 0.0], [-11.4, -0.5, 0.0], [-15.2, 0.3, 0.0]]); coaches(root, [[0.1, 16.5, 0.0]] if arr else [[0.0, 14.6, 0.0]])
func rest(n: Node3D) -> void: # coach park, car park, food hall
	var x0 := 45.0; begin(); box(Vector3(x0 + 10.0, 3.3, 0.0), Vector3(16.0, 6.6, 84.0), lay("PLAIN", 0.90, 0.89, 0.86), 8.0); box(Vector3(x0 + 0.2, 4.35, 0.0), Vector3(4.4, 0.35, 86.0), lay("PLAIN", 0.62, 0.30, 0.10)); box(Vector3(x0 + 11.0, 7.4, 0.0), Vector3(9.0, 2.0, 30.0), lay("RMETAL", 0.45, 0.47, 0.50)); box(Vector3(x0 + 0.0, 0.08, 0.0), Vector3(5.6, 0.16, 88.0), lay("BRICKP", 0.95, 0.9, 0.86))
	for i in 12: box(Vector3(x0 - 1.7, 2.2, -38.5 + i * 7.0), Vector3(0.22, 4.1, 0.22), lay("PLAIN", 0.85, 0.85, 0.83))
	for q in LOTL: box(Vector3(q[0], 5.5, q[1]), Vector3(0.16, 11.0, 0.16), lay("GALV", 0.7, 0.72, 0.74)); box(Vector3(q[0], 11.0, q[1]), Vector3(1.9, 0.12, 0.3), lay("GALV", 0.7, 0.72, 0.74))
	done(n, stat); glass_front(n, x0 + 1.94, 0.1, -40.0, 40.0, 4.1, "hall_rest"); board_quad(n, text_mat(trip.meta.rest, 1024, 160, Color(0.95, 0.95, 0.93), Color(0.02, 0.32, 0.20), 108, 0.7), Vector3(x0 + 1.9, 5.45, -4.0), 15.0, 2.34, Vector3.LEFT)
	board_quad(n, text_mat("화장실  TOILET", 512, 96, Color(0.05, 0.22, 0.50), Color.WHITE, 58, 0.8), Vector3(x0 + 1.9, 5.2, 26.0), 6.0, 1.12, Vector3.LEFT); board_quad(n, text_mat("한식 · 우동 · 호두과자 · 커피", 1024, 96, Color(0.62, 0.10, 0.06), Color(1, 0.95, 0.8), 58, 0.8), Vector3(x0 + 1.9, 5.2, -26.0), 11.0, 1.03, Vector3.LEFT)
	coaches(n, [[11.4, -18.5, 0.0], [15.2, 0.3, 0.0], [-3.8, 0.2, 0.0], [-7.6, -0.4, 0.0], [7.6, -44.0, 0.0], [0.0, -43.5, 0.0], [19.0, 44.4, 0.0], [3.8, 43.6, 0.0]]); var P := [[], [], [], []]; var rng := RandomNumberGenerator.new(); rng.seed = 5
	for i in 44:
		for r in 2: if rng.randf() < 0.62: P[rng.randi() % 4].append([26.5 + r * 5.0, -55.0 + i * 2.5, PI / 2 if rng.randf() < 0.6 else -PI / 2])
	for k in 4:
		if P[k].size(): coaches(n, P[k], k)
	begin()
	for i in 20: box(Vector3(x0 - 0.2, 4.15, -38.0 + i * 4.0), Vector3(0.14, 0.04, 1.4), Color.WHITE)
	done(n, main.lamp_mat); lamp_heads(n, LOTL, 11.0)
