class_name Wind extends Node3D
## A rising column of air: open the kite inside it and be carried up.
static var all: Array[Wind] = []
static var _mesh := {}
var r := 3.4
var h := 45.0
var power := 9.0
var on := true
var vis: MeshInstance3D
var k := 1.0
func _enter_tree() -> void: all.append(self)
func _exit_tree() -> void: all.erase(self)
func setup(p: Vector3, height: float, strength := 9.0, radius := 3.4) -> void:
	position = p; h = height; power = strength; r = radius; vis = MeshInstance3D.new(); vis.mesh = _tube(r * 0.9, h); var m := ShaderMaterial.new(); m.shader = load("res://shaders/updraft.gdshader"); m.set_shader_parameter("noise", load("res://assets/world/noise.png")); vis.material_override = m; vis.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(vis); vis.visibility_range_end = 190.0
var gust := 1.0                  # hot breath comes in gusts
var _hot := false
var _ph := 0.0
func steam() -> void:
	## the breath of the fire below: white billows, now strong, now weak
	_hot = true; _ph = position.x * 0.37 + position.z * 0.11; vis.material_override.shader = load("res://shaders/steam.gdshader")
func tick(_dt: float) -> void:
	if not _hot or not on: return
	var was := gust; gust = smoothstep(-0.55, 0.15, sin(G.world.clock * 0.9 + _ph)); vis.material_override.set_shader_parameter("gust", gust)
	if was < 0.12 and gust >= 0.12 and global_position.distance_squared_to(G.hero.global_position) < 1600.0: Sfx.play("steam", global_position, -4.0); Fx.motes(global_position + Vector3(0, 0.3, 0), Color(0.95, 0.98, 1.0, 0.7), 3, 1.3, 0.42, 1.6, -2.2, "up", false)
static func _tube(rad: float, hh: float) -> ArrayMesh:
	var key := Vector2(rad, hh)
	if _mesh.has(key): return _mesh[key]
	var v := PackedVector3Array(); var u := PackedVector2Array(); var u2 := PackedVector2Array(); var f := PackedInt32Array(); var n := 18; var rows := int(hh / 9.0) + 2
	for j in rows + 1:
		for i in n + 1: var a := i * TAU / n; var y := hh * j / rows; var q := rad * (1.0 + 0.10 * sin(y * 0.35)); v.append(Vector3(cos(a) * q, y, sin(a) * q)); u.append(Vector2(float(i) / n, y / 10.0)); u2.append(Vector2(float(j) / rows, 0))
	for j in rows: for i in n: var a := j * (n + 1) + i; f.append_array([a, a + 1, a + n + 2, a, a + n + 2, a + n + 1])
	var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_TEX_UV] = u; ar[Mesh.ARRAY_TEX_UV2] = u2; ar[Mesh.ARRAY_INDEX] = f; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); _mesh[key] = m; return m
static func at(p: Vector3) -> float:
	for w in all:
		if not w.on: continue
		var d := p - w.global_position
		if d.y > -1.5 and d.y < w.h and d.x * d.x + d.z * d.z < w.r * w.r: return w.power * (1.0 - smoothstep(w.h - 7.0, w.h, d.y) * 0.85) * (0.72 + 0.42 * w.gust if w._hot else 1.0)
	return 0.0
func show_on(yes: bool) -> void: on = yes; vis.visible = yes
