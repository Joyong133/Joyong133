class_name Isle extends Node3D
## The land as a model on a table: the real ground, houses and trees made small, with a pin for everything that is known.

const SIZE := 1.06               # metres for the whole 640
const K := SIZE / 640.0
var base := Node3D.new()
var pins: Array = []             # [node, place, key of a shrine or "", scale now]
var hot := ""                    # shrine under the pointer
var arrow: MeshInstance3D
var _mats: Array[ShaderMaterial] = []

func build() -> void:
	var w := G.world; add_child(base); base.scale = Vector3.ONE * K; base.position.y = -20.0 * K
	var ground := _mat(0); var rock := _mat(1); var wet := _mat(2); var leaf := _mat(3); var wood: ShaderMaterial = w.mat_world.duplicate(); wood.set_shader_parameter("wind", 0.0)
	for k in ["t_col", "t_soil", "t_nrm", "t_light"]: ground.set_shader_parameter(k, w.mat_ground.get_shader_parameter(k))
	for m: MeshInstance3D in w.ground.get_children(): _copy(m, ground)
	for m: MeshInstance3D in w.things.get_children():
		var n := String(m.name)
		if n.begins_with("w_"): _copy(m, wet)
		elif n == "d_rim": _copy(m, rock)
		elif n.begins_with("d_") or (n.begins_with("c") and n.ends_with("_0")): _copy(m, wood)
	# trees: one soft drop each, in the colour of its leaves
	var t := w.trees; var far: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(G.land.path("far.json"))); var hue := {}; var at: Array = []
	for i in far.names.size(): var c: Array = far.pal[i]; hue[far.names[i]] = Color(c[0], c[1], c[2])
	for i in t.kind.size():
		var n: String = t.names[t.kind[i]].rsplit("_", true, 1)[0]
		if t.crown.has(n) and hue.has(n): at.append([t.pos[i], t.crown[n], t.scl[i], hue[n]])
	at.append([Vector3(t.giant[0], t.giant[1], t.giant[2]), t.crown.giant, 1.15, hue.get("giant", Color.WHITE)])
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; var s := SphereMesh.new(); s.radius = 1.0; s.height = 2.0; s.radial_segments = 7; s.rings = 4; mm.mesh = s; mm.instance_count = at.size()
	for i in at.size():
		var q: Array = at[i]; var c: Array = q[1]; var top: float = (c[0] + c[1]) * q[2]; var r: float = c[2] * q[2] * 0.96; mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(r, top * 0.40, r)), q[0] + Vector3(0, top * 0.62, 0))); mm.set_instance_color(i, q[3] * (0.9 + 0.2 * fposmod(sin(i * 12.9898) * 43758.5, 1.0)))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = leaf; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; base.add_child(mi)

func _mat(k: int) -> ShaderMaterial: var m := ShaderMaterial.new(); m.shader = load("res://shaders/ui_island.gdshader"); m.set_shader_parameter("kind", k); return m
func _copy(m: MeshInstance3D, mat: Material) -> void:
	var c := MeshInstance3D.new(); c.mesh = m.mesh; c.transform = m.transform; c.material_override = mat; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; base.add_child(c)

# ------------------------------------------------------------------ pins
func pin() -> void:
	## puts up everything the player knows about right now
	for p: Array in pins: p[0].queue_free()
	pins.clear(); var pl: Places = G.main.places
	var told := G.land.shrines.values().map(func(q): return q[0])
	for q: Array in G.land.labels: if not q[0] in told: _name(q[0], Vector3(q[1], maxf(G.world.height(q[1], q[2]), 0.0), q[2]))
	for c: Camp in pl.camps:
		if not c.wild and not c.cleared: _spot(c.pos, "camp", 0.030, Color("ff9a86"))
	for n: String in {beomsoe = "forge", bobusang = "coin", hunjang = "book", beodeul = "food", maru = "sail"}:
		if Npc.by.has(n): _spot(Npc.by[n].global_position, {beomsoe = "forge", bobusang = "coin", hunjang = "book", beodeul = "food", maru = "sail"}[n], 0.026, Color("fff0c8"))
	for r: Race in pl.races: if r.shown(): _spot(r.global_position, "race", 0.032, Color("ffb0d0"))
	if G.st.flags.get("charm", false): for s: Seed in Seed.all: _spot(s.global_position, "seed", 0.018, Color("ffe36a"))
	if pl.gate and pl.gate.on: _spot(pl.gate.global_position, "wind", 0.040, Color("d6fff2"))
	for k: String in pl.sotdae:
		var s: Sotdae = pl.sotdae[k]; var c: Color = G.ELEM[s.el].col; var n := _spot(s.global_position, "sotdae", 0.056, Color.WHITE if s.lit else Color(0.72, 0.76, 0.84), c.darkened(0.35) if s.lit else Color(0.20, 0.24, 0.34), Color("fff0cc") if s.lit else Color(0.5, 0.55, 0.65), 0.060); pins[-1][2] = k; var l := Ui.text(G.land.shrines[k][0], 0.0225, Color("fff8e6") if s.lit else Color("ccd4e6"), "title", HORIZONTAL_ALIGNMENT_CENTER, 91); l.outline_modulate = Color(0.08, 0.09, 0.20, 0.95); l.outline_size = 14; n.add_child(l); l.position.y = -0.045
		if s.lit: var ring := Ui.icon(G.ELEM[s.el].id, 0.026, Color.WHITE, c.darkened(0.2), Color("fff0cc"), 92); n.add_child(ring); ring.position = Vector3(0.024, 0.024, 0.001)
	var g: Vector3 = G.quest.goal_pos() if G.quest else Vector3.INF
	if g != Vector3.INF: _spot(g, "quest", 0.046, Color("ffd257"), Color(0, 0, 0, 0), Color(0, 0, 0, 0), 0.085)
	_spot(G.hero.global_position, "arrow", 0.042, Color("8fe8ff"), Color(0.05, 0.12, 0.24, 0.9), Color("8fe8ff"), 0.030); arrow = pins[-1][3]

func _spot(p: Vector3, ic: String, s: float, tint: Color, disc := Color(0, 0, 0, 0), rim := Color(0, 0, 0, 0), lift := 0.022) -> Node3D:
	var n := Node3D.new(); add_child(n); n.position = _at(p) + Vector3(0, lift, 0); var i := Ui.icon(ic, s, tint, disc, rim, 90); n.add_child(i)
	if lift > 0.025: var st := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(0.0014, lift, 0.0014); st.mesh = b; st.material_override = Ui.mat("ui_beam", {}, 88); st.top_level = false; n.add_child(st); st.position.y = -lift * 0.5; st.set_meta("stem", true)
	pins.append([n, p, "", i]); return n

func _name(t: String, p: Vector3) -> void:
	var n := Node3D.new(); add_child(n); n.position = _at(p) + Vector3(0, 0.012, 0); var l := Ui.text(t, 0.0225, Color("fff8e6"), "title", HORIZONTAL_ALIGNMENT_CENTER, 86); l.outline_modulate = Color(0.08, 0.09, 0.20, 0.95); l.outline_size = 14; n.add_child(l); pins.append([n, p, "", null])

func _at(p: Vector3) -> Vector3: return base.position + p * K

func tick(dt: float) -> void:
	## pins look at the viewer and keep upright
	var e := G.rig.head(); var inv := global_basis.orthonormalized().inverse()
	for q: Array in pins:
		var n: Node3D = q[0]; var d := n.global_position - e; n.basis = inv * Basis.looking_at(d.normalized(), Vector3.UP); var want := (1.35 if q[2] != "" and q[2] == hot else 1.0) * (1.0 if G.vr else 1.32); var s: float = G.damp(n.get_meta("s", 1.0 if G.vr else 1.32), want, 14.0, dt); n.set_meta("s", s); n.scale = Vector3.ONE * s
		for c in n.get_children():
			if c.has_meta("stem"): c.global_basis = global_basis.orthonormalized(); c.position = n.global_basis.inverse() * (global_basis.orthonormalized() * Vector3(0, -c.mesh.size.y * 0.5, 0)); c.visible = global_basis.y.y > 0.2
	if is_instance_valid(arrow): arrow.rotation.z = -(G.hero.face * -1.0) + rotation.y

func under(o: Vector3, d: Vector3) -> String:
	## the shrine the pointer means
	var best := ""; var bd := 0.038
	for q: Array in pins:
		if q[2] == "": continue
		var v: Vector3 = q[0].global_position - o; var t := v.dot(d)
		if t > 0.0 and (v - d * t).length() < bd: bd = (v - d * t).length(); best = q[2]
	return best
