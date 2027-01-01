class_name Wheel extends Node3D
## 오행 원반: hold the button, time slows, lean the stick to a companion, let go to change.

const R := 0.43
var open := false
var pick := 0
var disc: MeshInstance3D
var slots: Array = []
var name_: Label3D
var info_: Label3D
var _a := 0.0
var _m := Vector2.ZERO
var _clk := 0.0

func _ready() -> void:
	visible = false; disc = Ui.quad(R * 2.0, R * 2.0, Ui.mat("ui_wheel", {}, 80)); add_child(disc); var cc := []
	for e in G.ELEM: cc.append(Vector3(e.col.r, e.col.g, e.col.b))
	disc.material_override.set_shader_parameter("cols", cc)
	for i in 5:
		var n: String = Roster.ORDER[i]; var a := i * TAU / 5.0; var p := Vector3(sin(a), cos(a), 0) * R * 0.66; var f := Ui.face(n, 0.172, 84); add_child(f); f.position = p + Vector3(0, 0, 0.004); var e := Ui.icon(G.ELEM[i].id, 0.056, Color.WHITE, G.ELEM[i].col.darkened(0.40), Ui.GOLD, 86); add_child(e); e.position = p * 1.29 + Vector3(0, 0, 0.006); slots.append([f, e, n])
	name_ = Ui.text("", 0.060, Color.WHITE, "title", HORIZONTAL_ALIGNMENT_CENTER, 88); add_child(name_); name_.position = Vector3(0, 0.022, 0.006)
	info_ = Ui.text("", 0.027, Ui.GOLD, "ui", HORIZONTAL_ALIGNMENT_CENTER, 88); add_child(info_); info_.position = Vector3(0, -0.030, 0.006)

func tick(dt: float) -> void:
	var c := G.ctl; var h := G.hero; _clk += dt
	if not open and c.hit("wheel") and not G.paused and h.alive() and h.team.size() > 1 and h.state != Hero.BUSY:
		open = true; _m = Vector2.ZERO; pick = Roster.WHO[h.cur].el; Engine.time_scale = 0.12; G.main._slow_t = 0.0; Sfx.ui("open"); _show(); _refresh()
	if open:
		var v := c.move
		if not G.vr and not G.bot: _m = (_m + c.look * 0.01).limit_length(1.0); v = Vector2(_m.x, -_m.y) if v.length() < 0.3 else v; c.look = Vector2.ZERO
		if v.length() > 0.45:
			var i := posmod(roundi(atan2(v.x, v.y) / (TAU / 5.0)), 5)
			if i != pick: pick = i; _refresh(); Sfx.ui("move"); G.rumble("left", 0.2, 0.04)
		if not c.on("wheel"):
			open = false; Engine.time_scale = 1.0; var n: String = Crew.front(pick)
			if n in h.team and n != h.cur and h.swap(n): G.rumble("left", 0.4, 0.08)
			elif n != h.cur: Sfx.ui("no")
		c.move = Vector2.ZERO
	_a = move_toward(_a, 1.0 if open else 0.0, dt * 9.0); visible = _a > 0.01
	if visible: scale = Vector3.ONE * lerpf(0.86, 1.0, _a); Ui.set_alpha(self, _a); disc.material_override.set_shader_parameter("clock", _clk); _where()

func _show() -> void: visible = true; _where()
func _where() -> void:
	var c := G.rig.cam; var f := G.rig.flat()
	if G.vr or G.bot:
		if _a < 0.02: _anchor = Transform3D(Basis.looking_at((f * 1.15 + Vector3(0, -0.16, 0)).normalized(), Vector3.UP), f * 1.15 + Vector3(0, -0.16, 0))
		global_transform = Transform3D(_anchor.basis.scaled(scale), c.global_position + _anchor.origin)
	else: var b := c.global_basis.orthonormalized(); global_transform = Transform3D(b.scaled(scale), c.global_position - b.z * 1.05)
var _anchor := Transform3D()

func _refresh() -> void:
	var h := G.hero; disc.material_override.set_shader_parameter("pick", pick); var n: String = Crew.front(pick); var has := n in h.team
	for i in 5:
		var q: String = Crew.front(i); var ok: bool = q in h.team; slots[i][0].material_override.set_shader_parameter("cell", Ui.face_cell(q)); var dead: bool = ok and h.hp[q] <= 0.0; slots[i][0].scale = Vector3.ONE * (1.22 if i == pick else 1.0); slots[i][0].material_override.set_shader_parameter("tint", Color.WHITE if ok and not dead else Color(0.02, 0.03, 0.07)); slots[i][0].material_override.set_shader_parameter("rim", (Color(1.0, 0.97, 0.88) if i == pick else Ui.GOLD) if ok else Color(0.35, 0.4, 0.5))
	name_.text = Roster.WHO[n].ko if has else "?"; name_.modulate = Color(G.ELEM[pick].col).lerp(Color.WHITE, 0.45)
	var t: String = "%s의 기운" % G.ELEM[pick].name
	if has and h.hp[n] <= 0.0: t = "쓰러졌다"
	elif not has: t = "아직 만나지 못했다"
	elif h.target and is_instance_valid(h.target) and h.target.aura >= 0 and h.target.aura != pick: t = "%s + %s\n%s" % [G.ELEM[h.target.aura].name, G.ELEM[pick].name, Hit.REACT["%d,%d" % [mini(h.target.aura, pick), maxi(h.target.aura, pick)]].ko]
	info_.text = t
