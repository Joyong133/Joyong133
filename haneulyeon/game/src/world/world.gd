class_name World extends Node3D
## The island: ground, scenery, plants, water, sky, time of day and height queries.

const N := 513
const G := 1.25
const HALF := 320.0
const DIR := "res://assets/world/"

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
var wheel: Node3D
var mochi: Node3D
var grass: Grass
var trees: Trees
var sky: Node3D
var hour := 9.0
const DAY := 24.0 / (60.0 * 24.0)           # game hours per second: one day in 24 minutes
var day_speed := DAY
var clock := 0.0
var _pal_t := -1.0
var plants := {}
var built := false

func build() -> void:
	var shp: HeightMapShape3D = load(DIR + "ground_shape.res")
	hs = shp.map_data
	ws = (load(DIR + "water.res") as Image).get_data().to_float32_array()
	sun = (load(DIR + "sunmap.res") as Image).get_data()
	marks = JSON.parse_string(FileAccess.get_file_as_string(DIR + "markers.json"))
	tex = load(DIR + "world_tex.png"); noise = load(DIR + "noise.png")
	var th := ImageTexture.create_from_image(load(DIR + "height.res"))
	var tcol: Texture2D = load(DIR + "ground_col.png"); var tmask: Texture2D = load(DIR + "ground_mask.png")
	mat_world = _mat("world", {tex = tex})
	mat_far = _mat("trees_far", {})
	mat_ground = _mat("terrain", {t_col = tcol, t_nrm = load(DIR + "ground_nrm.png"), t_light = load(DIR + "ground_light.png"), tex = tex})
	mat_water = _mat("water", {t_h = th, noise = noise, clouds = load(DIR + "clouds.png")})
	mat_fall = _mat("fall", {noise = noise})
	var body := StaticBody3D.new(); body.collision_layer = 1; body.collision_mask = 0; body.name = "Ground"
	var cs := CollisionShape3D.new(); cs.shape = shp; cs.scale = Vector3(G, 1, G); body.add_child(cs); add_child(body)
	await _step(0.62)
	var t: Node3D = load(DIR + "terrain.scn").instantiate(); add_child(t)
	for m: MeshInstance3D in t.get_children(): m.material_override = mat_ground
	var s: Node3D = load(DIR + "static.scn").instantiate(); add_child(s)
	for m: MeshInstance3D in s.get_children():
		var nm := String(m.name)
		if nm.begins_with("f_") or nm.begins_with("g_"): m.material_override = mat_far; m.extra_cull_margin = 0.5
		elif nm.begins_with("w_fall"): m.material_override = mat_fall
		elif nm.begins_with("w_"): m.material_override = mat_water
		else: m.material_override = mat_world
		if nm == "d_wheel": wheel = m
		if nm == "d_mochi": mochi = m
	await _step(0.65); add_child(load(DIR + "collision.scn").instantiate()); await _step(0.67)
	var pl: Node3D = load(DIR + "plants.scn").instantiate()
	mat_leaf = _mat("leaves", {cards = load(DIR + "leaf_cards.png"), tex = tex})
	for m: MeshInstance3D in pl.get_children():
		m.mesh.surface_set_material(0, mat_leaf if m.mesh.surface_get_name(0) == "cards" else mat_world)
		plants[String(m.name)] = m.mesh
	pl.free()
	trees = Trees.new(); add_child(trees); trees.build(self); await _step(0.69)
	grass = Grass.new(); add_child(grass); grass.build(self, th, tmask, tcol); await _step(0.71)
	_sky()
	set_hour(hour); built = true

func _step(k: float) -> void: get_parent()._progress(k); await get_tree().process_frame

func _mat(sh: String, p: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % sh)
	for k in p: m.set_shader_parameter(k, p[k])
	return m

func _sky() -> void:
	sky = Node3D.new(); sky.name = "Sky"; add_child(sky)
	var d := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 100.0; sm.height = 200.0; sm.radial_segments = 32; sm.rings = 16; d.mesh = sm
	d.material_override = _mat("sky", {clouds = load(DIR + "clouds.png")}); d.material_override.render_priority = -100
	d.extra_cull_margin = 16000.0; sky.add_child(d)
	var c := MeshInstance3D.new(); c.mesh = _disc(); c.material_override = _mat("cloudsea", {noise = noise}); c.position.y = -95.0; c.extra_cull_margin = 200.0; sky.add_child(c)

func _disc() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	const S := 56; const R := 30
	for r in R + 1:
		var rad := 2300.0 * pow(float(r) / R, 1.7)
		for i in S: st.add_vertex(Vector3(cos(i * TAU / S) * rad, 0, sin(i * TAU / S) * rad))
	for r in R:
		for i in S:
			var a := r * S + i; var b := r * S + (i + 1) % S
			for q in [a, a + S, b, b, a + S, b + S]: st.add_index(q)
	return st.commit()

# ---------------------------------------------------------------- queries
func height(x: float, z: float) -> float:
	## ground height with the same triangles as the mesh; -1000 beyond the rim
	var fx := (x + HALF) / G; var fz := (z + HALF) / G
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
	var i := int(roundf((x + HALF) / G)); var k := int(roundf((z + HALF) / G))
	return ws[k * N + i] if i >= 0 and k >= 0 and i < N and k < N else -99.0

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
# hour: sun, shade, ambient, fog, fog towards sun, sky low, sky top, cloud lit, cloud shade, night
const PAL := [
	[0.0, "8fa6e6", "5a65a8", "141a38", "2b3a70", "4a5c9c", "2c3f7c", "0b1233", "6f82c4", "303e78", 1.0],
	[4.6, "8fa0e0", "5c66a8", "161b3a", "35437a", "5d679f", "37488a", "0d1639", "7484c2", "333f78", 1.0],
	[6.0, "ffc9a0", "8c86b8", "3a3450", "e9b0a0", "ffc890", "f0b8a8", "4a74b8", "ffd9bd", "a48fb8", 0.25],
	[7.6, "fff0d2", "b8b2d6", "3a4054", "c6dcea", "ffe9c0", "9fd2ee", "2f72cc", "fffaf0", "a8b8de", 0.0],
	[12.0, "fffbf2", "c2bddb", "384052", "b8d6ed", "fff0d0", "8ccbf2", "2b6dd6", "fffffc", "a8bfeb", 0.0],
	[16.5, "fff3d8", "bdb4d4", "3c3e50", "c9d8e6", "ffe6b8", "a2cdea", "3270cc", "fff8ea", "acb8de", 0.0],
	[18.4, "ffbe85", "9a84b0", "42344c", "f2b08c", "ffc07a", "f7b58e", "5a72b4", "ffd2a8", "a884ac", 0.12],
	[19.6, "c49ac0", "6a68a6", "221f42", "7a6c9c", "b8809a", "7d78b4", "202c60", "a892c2", "4e4c84", 0.75],
	[21.0, "8fa6e6", "5a65a8", "141a38", "2b3a70", "4a5c9c", "2c3f7c", "0b1233", "6f82c4", "303e78", 1.0],
	[24.0, "8fa6e6", "5a65a8", "141a38", "2b3a70", "4a5c9c", "2c3f7c", "0b1233", "6f82c4", "303e78", 1.0]]
const KEYS := ["g_sun_col", "g_shade_col", "g_amb_col", "g_fog_col", "g_fog_sun", "g_sky_mid", "g_sky_top", "g_cloud_a", "g_cloud_b"]

func set_hour(h: float) -> void:
	hour = fposmod(h, 24.0)
	var i := 0
	while PAL[i + 1][0] < hour: i += 1
	var a: Array = PAL[i]; var b: Array = PAL[i + 1]
	var t := smoothstep(0.0, 1.0, (hour - a[0]) / (b[0] - a[0]))
	for k in KEYS.size():
		RenderingServer.global_shader_parameter_set(KEYS[k], Color(String(a[k + 1])).lerp(Color(String(b[k + 1])), t))
	RenderingServer.global_shader_parameter_set("g_night", lerpf(a[10], b[10], t))
	_pal_t = hour

func night() -> bool:
	return hour < 5.4 or hour > 19.4

func tick(dt: float, eye: Vector3, fwd: Vector3, hero: Vector3) -> void:
	clock += dt
	hour = fposmod(hour + dt * day_speed, 24.0)
	if absf(hour - _pal_t) > 0.01: set_hour(hour)
	RenderingServer.global_shader_parameter_set("g_time", clock)
	RenderingServer.global_shader_parameter_set("g_hero", Vector4(hero.x, hero.y, hero.z, 0.95))
	sky.position = Vector3(eye.x, 0, eye.z)
	if wheel: wheel.rotate_object_local(Vector3.RIGHT, dt * 0.55)
	grass.follow(eye)
	trees.follow(eye, fwd); trees.open_view(eye, hero + Vector3(0, 1.2, 0), get_process_delta_time())
