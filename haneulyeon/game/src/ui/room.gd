class_name Room extends Node3D
## 별자리 방: where the pages hang. The night of an old star chart, clouds below, a companion on a lotus stone or the land as a model.

const VR := {side = -28.0, far = 2.45, eye = 1.60, map = -26.0, at = Vector3(0, 1.20, -1.42)}      # where the companion stands and the model lies: degrees to the left, metres
const FLAT := {side = -19.0, far = 3.15, eye = 1.02, map = -21.5, at = Vector3(0, 0.80, -2.02)}     # the same on a flat screen, through a longer lens
const POSE := {hani = "idle_sword", danhwi = "idle_pole", mujin = "idle_pole", eunbyeol = "idle_fight", seolha = "idle_arms"}
const LIGHT := {g_sun_col = "fff4e2", g_shade_col = "aeb0e0", g_amb_col = "39426a", g_fog_col = "1a2450", g_fog_sun = "2b3a70"}
var dome: MeshInstance3D
var deck: MeshInstance3D
var stone: Node3D
var top: MeshInstance3D
var halo: MeshInstance3D
var isle: Isle
var figure: CharModel
var who := ""
var up := false
var turn := 0.0
var clock := 0.0
var _tint := Color("62a8ff")
var _hid: Array = []
var _grab := false
var _fov := 68.0
var _armed := false

func _ready() -> void:
	visible = false; var chart: Texture2D = load(Ui.DIR + "starmap.png"); var art: Texture2D = load(Ui.DIR + "pedestal.png")
	dome = MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = 40.0; s.height = 80.0; s.radial_segments = 40; s.rings = 20; dome.mesh = s; dome.material_override = Ui.mat("ui_room", {chart = chart, noise = load("res://assets/world/noise.png"), mid = Vector3(0.10, 0.34, -1.0)}, -90); dome.extra_cull_margin = 100.0; add_child(dome)
	deck = _flat(5.6, art); add_child(deck); stone = Node3D.new(); add_child(stone)
	var c := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = 0.66; cy.bottom_radius = 0.60; cy.height = 0.16; cy.radial_segments = 48; cy.rings = 1; c.mesh = cy; c.position.y = 0.08; c.material_override = _plain(Color(0.030, 0.045, 0.095)); stone.add_child(c)
	for q: Array in [[0.665, 0.155, 0.007], [0.625, 0.035, 0.005]]: var r := MeshInstance3D.new(); var t := TorusMesh.new(); t.inner_radius = q[0] - q[2]; t.outer_radius = q[0] + q[2]; t.rings = 48; t.ring_segments = 8; r.mesh = t; r.position.y = q[1]; r.material_override = _plain(Color(0.86, 0.70, 0.42)); stone.add_child(r)
	top = _flat(1.32, art); top.position.y = 0.162; stone.add_child(top)
	halo = Ui.quad(1.7, 2.5, Ui.mat("ui_lotus", {kind = 1, art = art}, 2)); halo.position = Vector3(0, 1.35, -0.45); stone.add_child(halo)

func _flat(w: float, art: Texture2D) -> MeshInstance3D: var m := MeshInstance3D.new(); var p := PlaneMesh.new(); p.size = Vector2(w, w); m.mesh = p; m.material_override = Ui.mat("ui_lotus", {art = art}, 1); return m
func _plain(c: Color) -> StandardMaterial3D: var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = c.linear_to_srgb() if false else c; m.disable_fog = true; return m

# ------------------------------------------------------------------ in and out
func enter() -> void:
	## the world goes dark for a blink and is put away
	if up: return
	up = true; _hid.clear()
	for p: Node in [G.main, Fx]:
		for c in p.get_children():
			if c is Node3D and c.visible and not c in [G.rig, G.main.menu, self]: _hid.append(c); c.visible = false
	visible = true; for k: String in LIGHT: RenderingServer.global_shader_parameter_set(k, Color(LIGHT[k]))
	RenderingServer.global_shader_parameter_set("g_night", 0.0); RenderingServer.global_shader_parameter_set("g_fx_col", Color.BLACK); _fov = G.rig.cam.fov
	if not G.vr: G.rig.cam.fov = 50.0
	place()

func leave() -> void:
	if not up: return
	up = false; visible = false; nobody(); G.rig.cam.fov = _fov
	for c in _hid: if is_instance_valid(c): c.visible = true
	_hid.clear(); RenderingServer.global_shader_parameter_set("g_sun_dir", World.SUN); G.world.set_hour(G.world.hour)

func lay() -> Dictionary: return VR if G.vr else FLAT

func place() -> void:
	var l := lay(); var f := G.rig.flat(); var h := G.rig.head(); global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), Vector3(h.x, h.y - l.eye, h.z)); var b := Basis(Vector3.UP, deg_to_rad(-l.side)); stone.transform = Transform3D(b, b * Vector3(0, 0, -l.far))
	RenderingServer.global_shader_parameter_set("g_sun_dir", (global_basis * Vector3(0.55, 0.62, 0.56)).normalized())

func tint(c: Color) -> void:
	_tint = c
	for m in [dome, deck, top, halo]: m.material_override.set_shader_parameter("tint", c)

# ------------------------------------------------------------------ who stands there
func show_who(n: String, armed := true) -> void:
	if isle: isle.visible = false
	stone.visible = true; tint(G.ELEM[Roster.WHO[n].el].col)
	if who == n and figure and _armed == armed: return
	nobody(); who = n; _armed = armed; figure = CharModel.make(n); stone.add_child(figure); figure.position.y = 0.165; figure.scale = Vector3.ONE * Roster.WHO[n].scale; Gear.dress(figure, n); Gear.draw(figure, armed); turn = 0.0
	figure.play(POSE.get(n, Roster.WHO[n].get("pose", "idle")) if armed else "idle", 0.0); figure.express("smile", 0.5); figure.lod(0); figure.set_shadow(top.global_position, Vector3.UP, 0.45)

func nobody() -> void:
	who = ""; if figure: figure.queue_free(); figure = null

func show_isle() -> void:
	nobody(); stone.visible = false; tint(Color("7fb4e8"))
	if isle == null: isle = Isle.new(); add_child(isle); isle.build()
	isle.visible = true; turn = 0.0; var b := Basis(Vector3.UP, deg_to_rad(-lay().map)); isle.transform = Transform3D(b * Basis(Vector3.RIGHT, deg_to_rad(27.0)), b * lay().at); isle.pin()

func tick(dt: float) -> void:
	clock += dt; G.world.clock += dt; RenderingServer.global_shader_parameter_set("g_time", G.world.clock); RenderingServer.global_shader_parameter_set("g_eye", G.rig.head())
	for m in [dome, deck, top, halo]: m.material_override.set_shader_parameter("clock", clock)
	var c := G.ctl; var d := c.turn * 1.9 * dt if G.vr or G.bot else 0.0
	if not G.vr and not G.bot:
		var hold := Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT); var x := get_viewport().get_mouse_position().x
		if hold and not _was: _grab = not G.main.menu.inside
		if hold and _grab and _was: d = (x - _x) * 0.007
		_was = hold; _x = x
	turn += d
	if figure:
		figure.rotation.y = PI + turn; var b := cos(turn) > 0.35
		if figure.look: figure.look.on = b; figure.look.target = G.rig.head()
		figure.set_shadow(top.global_position, Vector3.UP, 0.45)
	if isle and isle.visible: var q := Basis(Vector3.UP, deg_to_rad(-lay().map)); isle.basis = q * Basis(Vector3.RIGHT, deg_to_rad(27.0)) * Basis(Vector3.UP, turn); isle.tick(dt)
var _was := false
var _x := 0.0
