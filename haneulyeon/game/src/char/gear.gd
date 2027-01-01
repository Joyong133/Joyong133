class_name Gear
## Weapons on the companions: worn on the back or hip, drawn into the hand for a fight, the bow bent by script.

const D := PI / 180.0

static func _xf(p: Vector3, r: Vector3) -> Transform3D:
	return Transform3D(Basis.from_euler(r * D), p)

static func _back(p: Vector3, tilt: float, edge := -90.0) -> Transform3D:
	## across the back: the shaft leans over a shoulder, the flat of the blade lies against the cloth
	return Transform3D(Basis(Vector3.BACK, tilt * D) * Basis(Vector3.UP, edge * D), p)

static func dress(m: CharModel, n: String) -> void:
	var g := {}
	match n:
		"hani":
			g.main = m.hold("hwando")
			g.sheath = _worn(m, "scabbard", "Hips", _xf(Vector3(-0.155, 0.02, -0.03), Vector3(118, 14, 6)))
			g.rest = _worn(m, "hwando", "Hips", _xf(Vector3(-0.155, 0.02, -0.03), Vector3(118, 14, 6)))
		"danhwi":
			g.main = m.hold("woldo"); g.rest = _worn(m, "woldo", "UpperChest", _back(Vector3(0.0, -0.10, 0.165), -31.0))
		"seolha":
			g.main = m.hold("gakgung", true); g.string = CharModel.weapon("bowstring"); g.main.add_child(g.string)
			g.arrow = CharModel.weapon("arrow"); g.main.add_child(g.arrow); g.arrow.visible = false
			g.rest = _worn(m, "gakgung", "UpperChest", _back(Vector3(0.02, -0.06, 0.185), -40.0))
		"eunbyeol":
			g.main = m.hold("mallet"); g.rest = _worn(m, "mallet", "UpperChest", _back(Vector3(-0.06, -0.26, 0.215), -36.0))
		"mujin":
			g.main = m.hold("brush"); g.rest = _worn(m, "brush", "UpperChest", _xf(Vector3(0.0, -0.08, 0.175), Vector3(0, 0, 150)))
		"yeoul":
			g.main = m.hold("jaksal"); g.rest = _worn(m, "jaksal", "UpperChest", _back(Vector3(-0.015, -0.16, 0.155), 31.0))
		"hojin":
			g.main = m.hold("chong", false, Transform3D(Basis(Vector3.RIGHT, -PI / 2.0), Vector3(0.0, 0.0, 0.0)))
			g.rest = _worn(m, "chong", "UpperChest", _back(Vector3(0.02, -0.16, 0.185), -33.0, 90.0))
	m.set_meta("gear", g); draw(m, false)

static func _worn(m: CharModel, w: String, bone: String, xf: Transform3D) -> MeshInstance3D:
	var n := CharModel.weapon(w); var a := m.attach(bone); a.add_child(n); n.transform = xf
	m.track(n)
	return n

static func draw(m: CharModel, on: bool) -> void:
	var g: Dictionary = m.get_meta("gear", {})
	if g.is_empty(): return
	g.main.visible = on; g.rest.visible = not on

static func turn(m: CharModel, on: bool) -> void:
	## the grip for a throw: the point looks out of the other side of the fist
	var g: Node3D = mainhand(m)
	if g: g.transform = CharModel.GRIP_R * (Transform3D(Basis(Vector3.BACK, PI), Vector3.ZERO) if on else Transform3D.IDENTITY)

static func mainhand(m: CharModel) -> Node3D:
	return m.get_meta("gear", {}).get("main")

static func bend(m: CharModel, k: float, nocked: bool) -> void:
	## pull the bow string towards the right hand; k 0..1
	var g: Dictionary = m.get_meta("gear", {})
	if not g.has("string"): return
	var s: MeshInstance3D = g.string; var a: MeshInstance3D = g.arrow
	s.scale = Vector3(1, 1.0 - 0.06 * k, 1.0 + 6.5 * k); s.position.z = -0.02 * 6.5 * k
	a.visible = nocked
	a.transform = Transform3D(Basis(Vector3.RIGHT, -PI / 2.0), Vector3(0.0, 0.02, 0.08 + 0.46 * k - 0.42))

static func tick(h: Hero, _dt: float) -> void:
	if h.cur != "seolha": return
	var m := h.model; var pull := 0.0; var nock := false
	if h.state == Hero.ATTACK and m.cur == "bow_hold": pull = 1.0; nock = true
	elif h.state == Hero.ATTACK and m.cur == "bow_rel": pull = clampf(1.0 - h._mt * 9.0, 0.0, 1.0); nock = h._hits == 0
	bend(m, pull, nock)
