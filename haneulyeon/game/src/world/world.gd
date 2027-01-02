class_name World extends Node3D
## The land around the hero: ground, scenery, plants, water, sky, time of day and height queries.

const N := 513
const GRID := 1.25
const HALF := 320.0
const SUN := Vector3(-0.50, 0.70, 0.51) / 1.0009
const DIR := "res://assets/world/"        # what all lands share

var hs: PackedFloat32Array
var ws: PackedFloat32Array
var marks: Dictionary
var sun: PackedByteArray              # baked sunlight on the ground, 512 x 512
var mat_world: ShaderMaterial
var mat_far: ShaderMaterial
var mat_ground: ShaderMaterial
var mat_water: ShaderMaterial
var mat_fall: ShaderMaterial
var mat_leaf: ShaderMaterial
var tex: TextureLayered
var noise: Texture2D
var ground: Node3D                   # the pieces of the ground, and of everything built on it
var things: Node3D
var moving := {}                     # scenery that is not still: name -> node
var grass: Grass
var trees: Trees
var sky: Node3D
var air: Air
var hour := 9.0
const DAY := 24.0 / (60.0 * 24.0)           # game hours per second: one day in 24 minutes
var day_speed := DAY
var clock := 0.0
var _pal_t := -1.0
var plants := {}
var built := false

func build() -> void:
	var L := G.land; var shp: HeightMapShape3D = load(L.path("ground_shape.res"))
	hs = shp.map_data
	ws = (load(L.path("water.res")) as Image).get_data().to_float32_array()
	sun = (load(L.path("sunmap.res")) as Image).get_data()
	marks = JSON.parse_string(FileAccess.get_file_as_string(L.path("markers.json")))
	tex = load(DIR + "world_tex.png"); noise = load(DIR + "noise.png")
	var th := ImageTexture.create_from_image(load(L.path("height.res"))); Fx.ground(th)
	var tcol: Texture2D = load(L.path("ground_col.png")); var tmask: Texture2D = load(L.path("ground_mask.png"))
	mat_world = _mat("world", {tex = tex, cover = L.cover})
	var far: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(L.path("far.json"))); var hues := PackedVector3Array()
	for q: Array in far.pal: hues.append(Vector3(q[0], q[1], q[2]))
	var hues2 := PackedVector3Array()
	for q: Array in far.get("pal2", []): hues2.append(Vector3(q[0], q[1], q[2]))
	while hues2.size() < 32: hues2.append(Vector3(0.30, 0.22, 0.18))
	hues.resize(32); mat_far = _mat("trees_far", {far = load(L.path("far_trees.png")), pal = hues, pal2 = hues2})
	pal = L.light(); mat_ground = _mat("terrain", {t_soil = load(L.path("ground_soil.png")), layers = Vector3(L.layers[0], L.layers[1], L.layers[2]), beach = L.beach, glint = L.glint, strata = L.strata, crisp = L.crisp, ledge = L.ledge, frozen = float(L.cold), snow = L.cover, t_col = tcol, t_nrm = load(L.path("ground_nrm.png")), t_light = load(L.path("ground_light.png")), tex = tex})
	if L.cold: mat_ground.set_shader_parameter("cracks", load(DIR + "ice_lake.png"))
	mat_water = _mat("water", {t_h = th, noise = noise, clouds = load(DIR + "clouds.png")})
	mat_fall = _mat("fall", {noise = noise})
	var body := StaticBody3D.new(); body.collision_layer = 1; body.collision_mask = 0; body.name = "Ground"
	var cs := CollisionShape3D.new(); cs.shape = shp; cs.scale = Vector3(GRID, 1, GRID); body.add_child(cs); add_child(body)
	await _step(0.62)
	var t: Node3D = load(L.path("terrain.scn")).instantiate(); add_child(t); ground = t
	for m: MeshInstance3D in t.get_children(): m.material_override = mat_ground
	var s: Node3D = load(L.path("static.scn")).instantiate(); add_child(s); things = s
	for m: MeshInstance3D in s.get_children():
		var nm := String(m.name)
		if nm.begins_with("f_"): m.material_override = mat_far
		elif nm.begins_with("w_fall"): m.material_override = mat_fall
		elif nm in ["w_lava", "d_veins", "d_magma", "d_pool"]: m.material_override = _mat("lava", {tex = tex, noise = noise, shore = 1.0 if nm in ["w_lava", "d_veins"] else 0.0})
		elif nm == "d_lake": m.material_override = _mat("water", {t_h = th, noise = noise, clouds = load(DIR + "clouds.png"), lip = 0.06, mirror = 0.66, bowl = Vector3(marks.spot.crater[0], marks.spot.crater[2], 38.0), shallow = Color("8fd0dc"), deep = Color("2f7fa8")}); m.visible = false
		elif nm == "w_ice": m.material_override = _mat("ice", {cracks = load(DIR + "ice_lake.png"), noise = noise, t_h = th, t_col = tcol, t_light = load(L.path("ground_light.png"))})
		elif nm in ["w_pools", "w_brook"]: m.material_override = _mat("water", {t_h = th, noise = noise, clouds = load(DIR + "clouds.png"), shallow = Color("b9eee2"), deep = Color("3fb4c2"), mirror = 0.10 if nm == "w_pools" else 0.0})
		elif nm.begins_with("w_"): m.material_override = mat_water
		elif nm[0] == "i" or nm.begins_with("d_") and nm.ends_with("_c"): m.material_override = _ice("crystal")          # blades of clear ice
		elif nm.begins_with("d_") and nm.ends_with("_g"): m.material_override = _ice("crystal_glass")
		else: m.material_override = mat_world
		if nm.begins_with("d_"): moving[nm.substr(2)] = m
	await _step(0.65); add_child(load(L.path("collision.scn")).instantiate()); await _step(0.67)
	var pl: Node3D = load(L.path("plants.scn")).instantiate()
	mat_leaf = _mat("leaves", {cards = load(DIR + "leaf_cards.png"), tex = tex, cover = L.cover})
	for m: MeshInstance3D in pl.get_children():
		m.mesh.surface_set_material(0, mat_leaf if m.mesh.surface_get_name(0) == "cards" else mat_world)
		plants[String(m.name)] = m.mesh
	pl.free()
	trees = Trees.new(); add_child(trees); trees.build(self); await _step(0.69)
	grass = Grass.new(); add_child(grass); grass.build(self, th, tmask, tcol); await _step(0.71)
	_sky(); air = Air.new(); add_child(air); air.build(self)
	set_hour(hour); built = true

func _step(k: float) -> void: (get_parent()._progress(k) if get_parent() is Game else null); await get_tree().process_frame

func _mat(sh: String, p: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % sh)
	for k in p: m.set_shader_parameter(k, p[k])
	return m

var _clear := {}
func _ice(sh: String) -> ShaderMaterial:
	if not _clear.has(sh): _clear[sh] = _mat(sh, {noise = noise})
	return _clear[sh]

const STAR := Vector3(-0.66, 0.30, 0.69)           # where the second sun went in the end: every land sees it before the morning
var _dome: MeshInstance3D
func morning_star(k: float) -> void: _dome.material_override.set_shader_parameter("star", k)

func _sky() -> void:
	sky = Node3D.new(); sky.name = "Sky"; add_child(sky)
	var d := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 100.0; sm.height = 200.0; sm.radial_segments = 32; sm.rings = 16; d.mesh = sm
	d.material_override = _mat("sky", {clouds = load(DIR + "clouds.png")}); d.material_override.render_priority = -100
	d.extra_cull_margin = 16000.0; sky.add_child(d); _dome = d; if G.finished("l3"): morning_star(1.0)
	_sea()

func _sea() -> void:
	## the clouds below: rings that lie close together where one looks down from the rim, in six slices so that only what is in view is drawn
	var mat := _mat("cloudsea", {sea = load(DIR + "cloudsea.png"), noise = noise}); var rad: Array[float] = [130.0]
	while rad[-1] < 2400.0: rad.append(rad[-1] * (1.029 if rad[-1] < 520.0 else 1.052))
	const S := 36
	for n in 6:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for r in rad.size():
			for i in S + 1:
				var w := (n * S + i) * TAU / (S * 6); var gap := rad[r] * 0.032
				st.set_uv(Vector2(maxf(log(gap * 2048.0 / 1100.0) / log(2.0) - 0.6, 0.0), 0.0)); st.add_vertex(Vector3(cos(w) * rad[r], 0, sin(w) * rad[r]))
		for r in rad.size() - 1:
			for i in S:
				var a := r * (S + 1) + i; var b := a + 1; var q := S + 1
				for e in [a, a + q, b, b, a + q, b + q]: st.add_index(e)
		var c := MeshInstance3D.new(); c.mesh = st.commit(); c.material_override = mat; c.position.y = -95.0; add_child(c)
		c.custom_aabb = c.mesh.get_aabb().merge(AABB(Vector3(c.mesh.get_aabb().position.x, -110, c.mesh.get_aabb().position.z), Vector3(1, 220, 1)))

# ---------------------------------------------------------------- queries
func height(x: float, z: float) -> float:
	## ground height with the same triangles as the mesh; -1000 beyond the rim
	var fx := (x + HALF) / GRID; var fz := (z + HALF) / GRID
	var i := int(floorf(fx)); var k := int(floorf(fz))
	if i < 0 or k < 0 or i >= N - 1 or k >= N - 1: return -1000.0
	var u := fx - i; var v := fz - k; var o := k * N + i
	var a := hs[o]; var d := hs[o + N + 1]; var r: float
	if u > v: r = a + (hs[o + 1] - a) * (u - v) + (d - a) * v
	else: r = a + (hs[o + N] - a) * (v - u) + (d - a) * u
	return r if is_finite(r) else -1000.0

func normal(x: float, z: float) -> Vector3:
	var e := 0.7
	var a := height(x - e, z); var b := height(x + e, z); var c := height(x, z - e); var d := height(x, z + e)
	if minf(minf(a, b), minf(c, d)) < -900.0: return Vector3.UP
	return Vector3(a - b, 2.0 * e, c - d).normalized()

func water(x: float, z: float) -> float:
	## water surface level, -99 where there is none
	var i := int(roundf((x + HALF) / GRID)); var k := int(roundf((z + HALF) / GRID))
	return ws[k * N + i] if i >= 0 and k >= 0 and i < N and k < N else -99.0

func flood(p: Vector3, r: float) -> void:
	## new water where there was none: a round lake at the height of p
	for k in range(int((p.z - r + HALF) / GRID), int((p.z + r + HALF) / GRID) + 2):
		for i in range(int((p.x - r + HALF) / GRID), int((p.x + r + HALF) / GRID) + 2):
			if Vector2(i * GRID - HALF - p.x, k * GRID - HALF - p.z).length() < r and hs[k * N + i] < p.y: ws[k * N + i] = p.y

func near_water(p: Vector3) -> float:
	## how loud water is here, 0..1
	var best := 0.0
	for i in 12:
		var a := i * TAU / 12.0
		for r: float in [4.0, 11.0]:
			var l := water(p.x + cos(a) * r, p.z + sin(a) * r)
			if l > -90.0 and absf(l - p.y) < 14.0 and l > height(p.x + cos(a) * r, p.z + sin(a) * r): best = maxf(best, 0.8 if r < 5.0 else 0.4)
	return best

func lit(x: float, z: float) -> bool:
	var i := clampi(int((x + HALF) * 0.8), 0, 511); var k := clampi(int((z + HALF) * 0.8), 0, 511)
	return sun[k * 512 + i] > 110

# ---------------------------------------------------------------- time of day
var pal: Array = Land.DAY               # colours of the hours
const KEYS := ["g_sun_col", "g_shade_col", "g_amb_col", "g_fog_col", "g_fog_sun", "g_sky_mid", "g_sky_top", "g_cloud_a", "g_cloud_b"]

# the same colours in a snowstorm, by day and by night: everything drowns in one grey
const STORM := ["c3cde2", "8290b6", "3c4864", "b3c0d8", "c0cade", "a9b8d3", "93a4c4", "bccade", "9babca"]
const STORM_N := ["7488b2", "465580", "1a2542", "33456a", "3b4d73", "2d3e62", "1f2d4e", "4a5d86", "33456c"]
var storm := 0.0
var aurora := 0.0
var dark := 0.0                      # how much lamps and fires matter: 0 by day .. 1 by night

func set_hour(h: float) -> void:
	hour = fposmod(h, 24.0)
	var i := 0
	while pal[i + 1][0] < hour: i += 1
	var a: Array = pal[i]; var b: Array = pal[i + 1]
	var t := smoothstep(0.0, 1.0, (hour - a[0]) / (b[0] - a[0]))
	var n := lerpf(a[10], b[10], t)
	for k in KEYS.size():
		var c := Color(String(a[k + 1])).lerp(Color(String(b[k + 1])), t)
		if storm > 0.0: c = c.lerp(Color(STORM[k]).lerp(Color(STORM_N[k]), n), storm * 0.94)
		if k == 6: c.a = 1.0 - storm
		RenderingServer.global_shader_parameter_set(KEYS[k], c)
	dark = maxf(n, storm * 0.45); RenderingServer.global_shader_parameter_set("g_night", n); RenderingServer.global_shader_parameter_set("g_aurora", aurora * n * (1.0 - storm))
	RenderingServer.global_shader_parameter_set("g_fog_param", Vector4(lerpf(40.0, 5.0, storm), lerpf(0.0022, 0.026, storm), 0, 0.0))
	_pal_t = hour

func night() -> bool:
	return hour < 5.4 or hour > 19.4

func tick(dt: float, eye: Vector3, fwd: Vector3, hero: Vector3, still := false) -> void:
	clock += dt                          # wind and water never stop, the sun does while the game is paused
	if not still: hour = fposmod(hour + dt * day_speed, 24.0)
	if absf(hour - _pal_t) > 0.01: set_hour(hour)
	RenderingServer.global_shader_parameter_set("g_time", clock)
	if trees.stage.size() == 2 and hero.y > -900.0: var s0: Vector3 = trees.stage[0]; var s1: Vector3 = trees.stage[1]; var s2 := s0.move_toward(Vector3(s1.x, s0.y, s1.z), 1.1); RenderingServer.global_shader_parameter_set("g_hero", Vector4(s2.x, s0.y, s2.z, 2.3))          # in a scene the grass before the viewer's eyes lies down
	else: RenderingServer.global_shader_parameter_set("g_hero", Vector4(hero.x, hero.y, hero.z, 0.95))
	sky.position = Vector3(eye.x, 0, eye.z)
	if moving.has("ship"):
		var m: Node3D = moving.ship
		if not m.has_meta("at"): m.set_meta("at", m.transform)
		var a: Transform3D = m.get_meta("at"); m.transform = a * Transform3D(Basis.from_euler(Vector3(0.010 * sin(clock * 0.7), 0.0, 0.008 * sin(clock * 0.53 + 1.0))), Vector3(0, 0.07 * sin(clock * 0.9), 0))
	for k: String in G.land.turns:
		if moving.has(k): moving[k].rotate_object_local(G.land.turns[k][0], dt * G.land.turns[k][1])
	grass.follow(eye)
	trees.follow(eye, fwd); trees.open_view(eye, hero + Vector3(0, 1.2, 0), get_process_delta_time()); air.tick(get_process_delta_time(), self, eye, fwd); air.shine(get_process_delta_time(), self, (trees.stage[0] as Vector3).move_toward(trees.stage[1], 3.0) if trees.stage.size() == 2 else hero + Vector3(0, 1.0, 0))
