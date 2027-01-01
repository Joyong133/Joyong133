class_name Frost extends Node3D
## What the cold does in a land of snow: storms that swallow the way, warmth that runs out of whoever walks in front, tracks, breath, slippery ice, light in the north wind.
static var on: Frost
const PRINTS := 240
const HARDY := {seolha = 0.6, danhwi = 0.6, hojin = 0.5}        # the north is home to them, or the fire is
var warm := {}                       # companion -> 0..100
var fires := []                      # [place, radius]: where one gets warm
var storm := 0.0                     # here and now
var force := -1.0                    # weather the story wants, 0..1; below zero the place decides
var felt := 0.0                      # how much the cold bites right now
var bite := 1.0                      # the tale may want the storm for the eyes more than for the bones
var puffs: Puffs
var _prints: MultiMeshInstance3D
var _k := 0
var _bare: PackedByteArray
var _bite := 0.0
var _br := 2.0
var _told := false
var _lights: Node3D

func _enter_tree() -> void: on = self
func _exit_tree() -> void:
	if on == self: on = null
	if is_instance_valid(_lights): _lights.queue_free()

func build() -> void:
	var L := G.land; var w := G.world; var f := L.path("bare.res")
	if ResourceLoader.exists(f): _bare = (load(f) as Image).get_data()
	fires = L.warmth().duplicate()
	puffs = Puffs.new(); add_child(puffs)
	var n := 0
	for q: Array in w.marks.get("smoke", []): puffs.add("chimney%d" % n, Vector3(q[0], q[1], q[2]), 0.85, 8.5, 0.06, 8, 7.0, Color(0.70, 0.73, 0.82), 0.92); n += 1
	L.smoke(puffs); puffs.done()
	_prints = MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; var q := PlaneMesh.new(); q.size = Vector2(1, 1); mm.mesh = q; mm.instance_count = PRINTS
	for i in PRINTS: mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3(0, -500, 0))); mm.set_instance_color(i, Color.WHITE); mm.set_instance_custom_data(i, Color(-1000, 0, 1, 0))
	_prints.multimesh = mm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/print.gdshader"); m.render_priority = -20; _prints.material_override = m; _prints.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _prints.custom_aabb = AABB(Vector3(-320, -50, -320), Vector3(640, 400, 640)); add_child(_prints)
	_lights = MeshInstance3D.new(); _lights.mesh = _curtains(); m = ShaderMaterial.new(); m.shader = load("res://shaders/aurora.gdshader"); m.set_shader_parameter("noise", load("res://assets/world/noise.png")); m.render_priority = -99; _lights.material_override = m; _lights.extra_cull_margin = 16000.0; _lights.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; w.sky.add_child(_lights)
	storm = L.storm(G.hero.global_position); w.storm = storm; w.aurora = 1.0 if G.finished(L.id) or G.flag("%s_clear" % L.id) else 0.35; w.set_hour(w.hour)

static func _curtains() -> ArrayMesh:
	## three long bands over the north: where they hang, how far, how high
	var v := PackedVector3Array(); var u := PackedVector2Array(); var u2 := PackedVector2Array(); var f := PackedInt32Array(); const C := 96; const R := [0.0, 0.05, 0.16, 0.34, 0.60, 1.0]
	for q: Array in [[0, 19.0, -6.4, 1.9, 5.6, 0.5], [1, 18.0, -3.1, 2.5, 6.4, -0.8], [2, 26.0, -12.0, 2.2, 6.6, 1.6]]:
		var b := v.size()
		for i in C + 1:
			for k: float in R: var s := float(i) / C; v.append(Vector3((s - 0.5) * q[1] + q[5], lerpf(q[3], q[4], k), q[2] - 2.2 * (s - 0.5) * (s - 0.5) * 4.0 * -1.0)); u.append(Vector2(s, k)); u2.append(Vector2(q[0], 0))
		for i in C: for j in R.size() - 1: var a := b + i * R.size() + j; f.append_array([a, a + 1, a + R.size() + 1, a, a + R.size() + 1, a + R.size()])
	var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_TEX_UV] = u; ar[Mesh.ARRAY_TEX_UV2] = u2; ar[Mesh.ARRAY_INDEX] = f; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); return m

# ------------------------------------------------------------------ the ground
func bare(x: float, z: float) -> float:
	if _bare.is_empty(): return 0.0
	return _bare[clampi(int((z + 320.0) * 0.8), 0, 511) * 512 + clampi(int((x + 320.0) * 0.8), 0, 511)] / 255.0

func slick(p: Vector3) -> bool:
	## on the ice of the lake
	return absf(p.y - G.land.ice) < 0.25 and absf(G.world.height(p.x, p.z) - G.land.ice) < 0.03 and bare(p.x, p.z) < 0.6

func snow(p: Vector3) -> bool:
	return bare(p.x, p.z) < 0.45 and absf(G.world.height(p.x, p.z) - p.y) < 0.5 and not slick(p) and G.world.water(p.x, p.z) < p.y

func mark(p: Vector3, yaw: float, kind: int, side: float, size: Vector2, k := 1.0) -> void:
	if not snow(p): return
	var n := G.world.normal(p.x, p.z); if n.y < 0.62: return
	var f := Vector3(-sin(yaw), 0, -cos(yaw)); var x := f.cross(n).normalized(); var z := x.cross(n).normalized(); p.y = G.world.height(p.x, p.z) + 0.012
	var mm := _prints.multimesh; mm.set_instance_transform(_k, Transform3D(Basis(x * size.x, n * 0.1, z * size.y), p)); mm.set_instance_custom_data(_k, Color(G.world.clock, kind, side, k)); _k = (_k + 1) % PRINTS

# ------------------------------------------------------------------ warmth
func near_fire(p: Vector3) -> bool:
	for q: Array in fires: if p.distance_squared_to(q[0]) < q[1] * q[1]: return true
	return false

func of(n: String) -> float: return warm.get(n, 100.0)
func sap(x: float) -> void: warm[G.hero.cur] = maxf(of(G.hero.cur) - x, 0.0)                       # a blow that takes the warmth with it
func thaw(x: float) -> void: for n in G.hero.team: warm[n] = minf(of(n) + x, 100.0)
func weather(k: float, now := false, sharp := 1.0) -> void:
	force = k; bite = sharp
	if now: storm = k if k >= 0.0 else G.land.storm(G.hero.global_position); G.world.storm = storm; G.world.set_hour(G.world.hour)

func tick(dt: float) -> void:
	var h := G.hero; var p := h.global_position; var w := G.world; var want: float = force if force >= 0.0 else G.land.storm(p); storm = move_toward(storm, want, dt * 0.24)
	if absf(w.storm - storm) > 0.004 or (storm != w.storm and storm in [0.0, 1.0]): w.storm = storm; w.set_hour(w.hour)
	var fire := near_fire(p); felt = 0.0 if fire else smoothstep(0.30, 0.75, storm) * bite
	for n in h.team:
		var x := of(n)
		if fire: x += 42.0 * dt
		elif felt > 0.0 and n == h.cur: x -= 5.2 * felt * HARDY.get(n, 1.0) * (0.5 if G.flag("l3_gloves") else 1.0) * dt
		else: x += (5.6 if felt > 0.0 else 12.0) * dt
		warm[n] = clampf(x, 0.0, 100.0)
	if felt > 0.0 and h.alive():
		if of(h.cur) < 48.0 and not _told and G.hud.show_: _told = true; G.hud.hint([["wheel", "찬 바람이 몸을 파고든다. 동료와 자리를 바꾸면 뒤에 선 사람은 몸이 녹는다"], ["save", "모닥불과 더운물 곁에서는 모두가 따뜻해진다"]], "", 12.0)
		_bite -= dt
		if of(h.cur) <= 0.0 and _bite <= 0.0: _bite = 1.6; h.damage(h.max_hp() * 0.06, null, "zone"); Fx.motes(h.chest(), Color("cfeaff"), 5, 0.8, 0.09, 1.0, 0.6); Sfx.play("freeze", p, -4.0)
	_br -= dt
	if _br <= 0.0 and not fire: _br = randf_range(2.6, 3.6) * (0.55 if h.state in [Hero.SLED, Hero.DASH] or h.velocity.length() > 6.0 else 1.0); _breathe()

func _breathe() -> void:
	## white clouds before the mouths of everybody who is near
	var l: Array = [G.hero.model]
	for n in G.main.places.npcs: if n._far < 9.0 and n.m.visible and n.key != "kkadong" and not n.m.has_meta("cold"): l.append(n.m)
	for m: CharModel in l: puff(m)

func puff(m: CharModel) -> void:
	var i := m.skel.find_bone("Head"); if i < 0: return
	var t := m.skel.global_transform * m.skel.get_bone_global_pose(i); var f := -m.global_basis.z.normalized()
	Fx.motes(t.origin + f * 0.20 + Vector3(0, 0.02, 0), Color(0.94, 0.97, 1.0, 0.17), 3, 1.1, 0.062, 0.24, -0.20, "motes", false)
