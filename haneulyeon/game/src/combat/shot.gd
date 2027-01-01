class_name Shot extends Node3D
## Anything that flies: arrows, ink waves, fire balls from masks, thrown rocks, the harpoon that comes back on its line.

static var live: Array[Shot] = []
var v := Vector3.ZERO
var life := 2.0
var power := 1.0
var el := -1
var foe := false              # thrown by an enemy
var by: Node3D
var how := ""
var pierce := false
var radius := 0.35
var drop := 0.0
var home := 0.0
var _hit := {}
var _trail := 0.0
var _q := PhysicsRayQueryParameters3D.new()
var boom := 0.0
var dmg := 0.0
var back := 0                 # 1: turns round at the end, 2: on its way home
var _line: MeshInstance3D
static var out: Shot          # the weapon that has left the hand

static func fire(from: Vector3, vel: Vector3, o: Dictionary) -> Shot:
	var s := Shot.new()
	for k in o:
		if k != "look" and k != "size": s.set(k, o[k])
	s.v = vel; G.main.add_child(s); s.global_position = from
	var c: Color = G.ELEM[s.el].col if s.el >= 0 else Color.WHITE
	match o.get("look", ""):
		"arrow":
			var a := CharModel.weapon("arrow"); a.rotation.x = -PI / 2; s.add_child(a); s._glow(c, 0.30); s._tail(c, 1.7, 1.0)
		"ball": s._glow(Color("fff4d8"), 0.34); s._glow(Color.WHITE, 0.16); s._tail(Color("ffe2a8"), 4.2, 0.75)
		"wave":
			var m := MeshInstance3D.new(); m.mesh = Fx._mesh.arc; m.material_override = Fx.mat(0, c, 0.42, 1.4); m.extra_cull_margin = 1.0; m.scale = Vector3.ONE * 1.25; m.rotation.z = randf_range(-0.5, 0.5); s.add_child(m)
		"bubble":
			var m := MeshInstance3D.new(); m.mesh = Fx._mesh.shell; m.material_override = Fx.mat(4, c, 0.0, 1.15); m.scale = Vector3.ONE * randf_range(0.26, 0.42); m.extra_cull_margin = 1.0; s.add_child(m)
		"straw":
			var m := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = 0.0; cy.bottom_radius = 0.035; cy.height = 0.85; cy.radial_segments = 4; cy.rings = 0; m.mesh = cy; m.rotation.x = -PI / 2; var lm := StandardMaterial3D.new(); lm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; lm.albedo_color = Color("f2dc9a"); m.material_override = lm; s.add_child(m); s._tail(c, 0.9, 0.6)
		"fire": s._glow(c, 0.60); s._glow(Color.WHITE, 0.25); s._tail(c, 1.5, 2.6)
		"jaksal":
			var a := CharModel.weapon("jaksal"); a.rotation.x = -PI / 2; a.position.z = 0.9; a.scale = Vector3.ONE * 1.12; s.add_child(a); s._glow(c, 0.55); s._tail(c, 2.6, 1.9); out = s; s.back = 1
			var l := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = 0.011; cy.bottom_radius = 0.011; cy.height = 1.0; cy.radial_segments = 4; cy.rings = 0; cy.cap_top = false; cy.cap_bottom = false; l.mesh = cy
			var lm := StandardMaterial3D.new(); lm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; lm.albedo_color = Color("f3e6c8"); l.material_override = lm; l.top_level = true; l.extra_cull_margin = 4.0; s.add_child(l); s._line = l; s._rope()
			if s.by is Hero: Gear.mainhand(s.by.model).visible = false
		"magma": s.add_child(lump(1.15)); s._glow(Color("ff8a3a"), 1.3); s._tail(Color("ff8a3a"), 3.2, 5.0)
		"ice":
			var m := MeshInstance3D.new(); m.mesh = icicle(); m.material_override = ice_mat(); m.rotation.x = -PI / 2; m.scale = Vector3.ONE * o.get("size", 1.0); m.extra_cull_margin = 1.0; s.add_child(m); s._glow(c, 0.34); s._tail(c, 1.3, 0.9)
		"snow":
			var m := MeshInstance3D.new(); var sp := SphereMesh.new(); sp.radius = 0.19; sp.height = 0.37; sp.radial_segments = 9; sp.rings = 5; m.mesh = sp; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/char_toon.gdshader"); mt.set_shader_parameter("albedo_tex", plain(Color(0.94, 0.97, 1.0, 0.0))); m.material_override = mt; m.scale = Vector3.ONE * o.get("size", 1.0); s.add_child(m); s._tail(Color("eaf4ff"), 0.8, 1.2)
		"rock":
			var m := MeshInstance3D.new(); var sp := SphereMesh.new(); sp.radius = 0.28; sp.height = 0.5; sp.radial_segments = 7; sp.rings = 4; m.mesh = sp
			var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/char_toon.gdshader"); mt.set_shader_parameter("albedo_tex", load("res://assets/chars/general_body.png")); m.material_override = mt; s.add_child(m)
	s._aim(); live.append(s)
	return s

static func plain(c: Color) -> Texture2D:
	if not _plain.has(c): var im := Image.create(4, 4, false, Image.FORMAT_RGBA8); im.fill(c); _plain[c] = ImageTexture.create_from_image(im)
	return _plain[c]
static var _plain := {}

static func icicle() -> Mesh:
	## a six-sided crystal, tip down the +Y axis, 0.78 long, 0.15 thick, with younger ones grown to its head
	if _spike: return _spike
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var no := 0
	for q: Array in [[Vector3.ZERO, Basis.IDENTITY, 1.0], [Vector3(0.050, -0.06, 0.03), Basis(Vector3.BACK, -0.13), 0.66], [Vector3(-0.045, -0.12, 0.035), Basis(Vector3.BACK, 0.16) * Basis(Vector3.RIGHT, 0.1), 0.54], [Vector3(0.0, -0.16, -0.055), Basis(Vector3.RIGHT, -0.20), 0.46]]:
		var rings := [[0.39, 0.0], [0.16, 0.046], [-0.20, 0.075], [-0.33, 0.060], [-0.39, 0.022]]; var xf := Transform3D((q[1] as Basis).scaled(Vector3.ONE * float(q[2])), q[0]); if no == 0: xf = Transform3D.IDENTITY
		for i in 6:
			no += 1; var a0 := i * TAU / 6.0 + 0.2; var a1 := a0 + TAU / 6.0
			for k in rings.size() - 1:
				var A: Array = rings[k]; var B: Array = rings[k + 1]; var p := [Vector3(cos(a0) * A[1], A[0], sin(a0) * A[1]), Vector3(cos(a1) * A[1], A[0], sin(a1) * A[1]), Vector3(cos(a1) * B[1], B[0], sin(a1) * B[1]), Vector3(cos(a0) * B[1], B[0], sin(a0) * B[1])]
				var n := ((p[2] - p[0]) as Vector3).cross(p[3] - p[1]).normalized(); if n.dot((p[2] as Vector3) * Vector3(1, 0, 1)) < 0.0: n = -n
				var uv := [Vector2(0.0, 0.5 - A[0] / 0.78), Vector2(1.0, 0.5 - A[0] / 0.78), Vector2(1.0, 0.5 - B[0] / 0.78), Vector2(0.0, 0.5 - B[0] / 0.78)]
				for t: int in ([0, 2, 3] if k == 0 else [0, 1, 2, 0, 2, 3]): st.set_normal((xf.basis * n).normalized()); st.set_uv(uv[t]); st.set_uv2(Vector2(no + k * 0.31, 0)); st.add_vertex(xf * (p[t] as Vector3))
			var e: Array = rings[-1]; st.set_normal((xf.basis * Vector3.DOWN).normalized())
			for v: Vector3 in [Vector3(0, e[0], 0), Vector3(cos(a0) * e[1], e[0], sin(a0) * e[1]), Vector3(cos(a1) * e[1], e[0], sin(a1) * e[1])]: st.set_uv(Vector2(0.5, 1.0)); st.set_uv2(Vector2(no, 0)); st.add_vertex(xf * v)
	_spike = st.commit(); return _spike
static func ice_mat() -> ShaderMaterial:
	if _ice == null: _ice = ShaderMaterial.new(); _ice.shader = load("res://shaders/icicle.gdshader"); _ice.set_shader_parameter("noise", Fx._tex.noise)
	return _ice
static var _ice: ShaderMaterial
static var _spike: ArrayMesh

static func lump(k: float) -> MeshInstance3D:
	## a sleeping 불돌, as the grandfather throws them
	if _lump == null:
		var r: Node3D = load("res://assets/chars/buldol.glb").instantiate(); _lump = r.find_children("*", "MeshInstance3D", true, false)[0].mesh; r.free()
	var m := MeshInstance3D.new(); m.mesh = _lump; m.material_override = CharModel.mat_for(load("res://assets/chars/buldol_body.png"), false, false); m.scale = Vector3.ONE * k; m.lod_bias = 0.25; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.extra_cull_margin = 1.0; return m
static var _lump: Mesh

func _glow(c: Color, r: float) -> void:
	var m := MeshInstance3D.new(); m.mesh = Fx._mesh.quad; m.material_override = Fx.mat(3, c, 0.15); m.scale = Vector3.ONE * r; m.extra_cull_margin = 1.0; add_child(m)

func _tail(c: Color, L: float, w: float) -> void:
	var m := MeshInstance3D.new(); m.mesh = Fx._mesh.beam; m.material_override = Fx.mat(6, c, 0.10, 1.2, -1 if el != 2 else 5); m.scale = Vector3(w, w, L); m.position.z = L; m.extra_cull_margin = 1.0; add_child(m)

func _aim() -> void:
	if v.length() > 0.1: basis = Basis.looking_at(v.normalized(), Vector3.UP if absf(v.normalized().y) < 0.98 else Vector3.RIGHT)

func _ready() -> void:
	_q.collision_mask = 1

func _rope() -> void:
	if _line == null or not (by is Hero) or by.model.hand_r == null: return
	var a: Vector3 = by.model.hand_r.global_position; var b := global_position + global_basis.z * 1.7; var d := b - a; var L := d.length()
	_line.visible = L > 0.3
	if L > 0.3: _line.global_transform = Transform3D(Basis(Quaternion(Vector3.UP, d / L)) * Basis.from_scale(Vector3(1, L, 1)), (a + b) * 0.5)

func _home() -> void:
	## the line goes tight, the way back strikes once more
	back = 2; life = 2.0; _hit.clear(); drop = 0.0; home = 0.0; Sfx.play("whoosh", global_position, -4.0); v = -v

func tick(dt: float) -> void:
	life -= dt
	if life <= 0.0:
		if back == 1: _home()
		else: end(); return
	if back == 2:
		var q: Vector3 = (by.chest() if by is Hero else global_position) - global_position; v = q.normalized() * 30.0
		if q.length() < 0.9 or q.length() < v.length() * dt: G.rumble("right", 0.45, 0.06); Sfx.play("grab", global_position, -4.0); end(); return
		var w := global_position + v * dt; _touch(global_position, w); global_position = w; basis = Basis.looking_at(-v.normalized(), Vector3.UP if absf(v.normalized().y) < 0.98 else Vector3.RIGHT); _rope(); return
	v.y -= drop * dt
	if home > 0.0:
		var t: Node3D = G.hero if foe else by.target if by is Hero else null
		if t and is_instance_valid(t): v = v.lerp((t.global_position + Vector3(0, 1.0, 0) - global_position).normalized() * v.length(), 1.0 - exp(-home * dt))
	var a := global_position; var b := a + v * dt
	_q.from = a; _q.to = b
	var h := get_world_3d().direct_space_state.intersect_ray(_q)
	if not h.is_empty(): b = h.position
	_touch(a, b)
	if not is_inside_tree() or life <= 0.0: return
	global_position = b; _aim(); _rope()
	if not h.is_empty():
		Fx.hit(b, G.ELEM[el].col if el >= 0 else Color.WHITE)
		if back == 1: _home()
		else: end()
		return
	_trail -= dt
	if _trail <= 0.0: _trail = 0.05; Fx.motes(b, G.ELEM[el].col if el >= 0 else Color(0.8, 0.8, 0.8), 0, 0.35, 0.05, 0.25, 0.0)

func _touch(a: Vector3, b: Vector3) -> void:
	if foe:
		var c := G.hero.global_position + Vector3(0, 0.9, 0); var p := Geometry3D.get_closest_point_to_segment(c, a, b); var d := c - p
		if Vector2(d.x, d.z).length() < 0.38 + radius and absf(d.y) < 0.95 + radius: G.hero.damage(dmg, by if is_instance_valid(by) else self, how); end()
		return
	for e: Foe in G.foes:
		if _hit.has(e) or not e.alive() or e.hidden: continue
		var c := e.mid(); var p := Geometry3D.get_closest_point_to_segment(c, a, b); var d := c - p
		if Vector2(d.x, d.z).length() < e.radius + radius and absf(d.y) < e.tall * 0.55 + radius:
			_hit[e] = true; Hit.on(by, e, power, el, how, true, p)
			if not pierce: end(); return
	Breakable.sweep(b, 0.7, el)

func end() -> void:
	if boom > 0.0 and life > -1.0:
		life = -2.0; Fx.blast(global_position, G.ELEM[el].col if el >= 0 else Color.WHITE, boom)
		if foe:
			if G.hero.global_position.distance_to(global_position) < boom: G.hero.damage(dmg, self, "heavy")
		else: Hit.area(by, global_position, boom, power, el, "push")
	life = -2.0; live.erase(self); queue_free()
	if out == self:
		out = null
		if by is Hero and is_instance_valid(by) and by.models.has("yeoul"): Gear.draw(by.models["yeoul"], by.cur == "yeoul" and by._armed > 0.0)

static func tick_all(dt: float) -> void:
	for s in live.duplicate(): if is_instance_valid(s) and s.life > -1.0: s.tick(dt)

static func clear() -> void:
	if is_instance_valid(out): out.end()
	out = null
	for s in live: if is_instance_valid(s): s.queue_free()
	live.clear()
