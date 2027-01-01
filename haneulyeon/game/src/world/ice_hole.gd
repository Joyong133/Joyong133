class_name IceHole extends Item
## 얼음낚시: sit by a hole in the ice, watch the red float, pull when it dives.
enum {FREE, CAST, WAIT, BITE, PULL}
const FISH := [["fish", "빙어", 0.74, 1], ["trout", "산천어", 0.21, 3], ["goldfish", "금빛 잉어", 0.05, 0]]      # prop, name, share, meals
var id := 0
var now := FREE
var luck := 0.0                        # grows while nothing precious bites
var _t := 0.0
var _till := 3.0
var _nib := 1.0
var _got: Array = []
var _rod: Node3D
var _bob: MeshInstance3D
var _line: MeshInstance3D
var _fish: MeshInstance3D
static var taught := false

func setup(i: int, p: Vector3) -> void:
	id = i; position = p; label = "얼음낚시"; reach = 1.9; tall = 0.7; mark = "fish"; tint = Color("9fe8ff")
	_bob = MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = 0.035; s.height = 0.085; s.radial_segments = 10; s.rings = 6; _bob.mesh = s; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color("f04a34"); _bob.material_override = m; _bob.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(_bob); _bob.visible = false
	_line = MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(0.006, 1.0, 0.006); _line.mesh = b; m = StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color("f6fbff"); _line.material_override = m; _line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _line.top_level = true; _line.extra_cull_margin = 2.0; add_child(_line); _line.visible = false

func ready_for(h: Hero) -> bool: return on and now == FREE and h.state == Hero.GROUND
func use(h: Hero) -> void:
	var d := global_position - h.global_position; d.y = 0; if d.length() < 0.1: d = h.fwd()
	d = d.normalized(); var p := global_position - d * 1.15; p.y = h.global_position.y; h.global_position = p; h.face = atan2(-d.x, -d.z); h.velocity = Vector3.ZERO; h.at_ease(); h._state(Hero.BUSY); Gear.draw(h.model, false); h.model.play("rod_cast", 0.15, 1.25); now = CAST; _t = 0.0
	_rod = Props.make("rod"); h.model.hand_r.add_child(_rod); _rod.transform = CharModel.GRIP_R * Transform3D(Basis(), Vector3(0, 0.02, 0)); _rod.scale *= 1.25
	if not taught: taught = true; G.hud.hint([["act", "빨간 찌가 쑥 들어가는 순간 당기세요. 살짝 까딱일 때는 기다립니다."], ["jump", "그만두기"]], "", 14.0)

func _stop() -> void:
	now = FREE; _bob.visible = false; _line.visible = false; if is_instance_valid(_rod): _rod.queue_free()
	if is_instance_valid(_fish): _fish.queue_free()
	_fish = null; var h := G.hero; if h.state == Hero.BUSY: h._state(Hero.GROUND); h.model.play("idle", 0.3)

func _process(dt: float) -> void:
	if now == FREE or G.paused: return
	var h := G.hero; _t += dt
	if h.state != Hero.BUSY: _stop(); return
	if now != PULL and _t > 0.3 and (G.ctl.hit("jump") or G.ctl.hit("dash") or G.ctl.move.length() > 0.7): _stop(); return
	var y := 0.02 + 0.006 * sin(G.world.clock * 2.2); var pulled := now in [WAIT, BITE] and (G.ctl.hit("act") or G.ctl.hit("atk"))
	match now:
		CAST:
			if _t > 0.9 and not _bob.visible: _bob.visible = true; _line.visible = true; Sfx.play("splash_s", global_position, -6.0, 1.3); Fx.ripple(global_position, 0.5)
			if _t > 1.3: now = WAIT; _t = 0.0; _till = randf_range(2.0, 5.6); _nib = randf_range(0.7, 1.8); h.model.play("fish", 0.4)
		WAIT:
			_nib -= dt
			if _nib < 0.18: y -= 0.028 * sin(clampf(_nib / 0.18, 0.0, 1.0) * PI)                       # only tasting
			if _nib <= 0.0: _nib = randf_range(0.9, 2.1); G.rumble("right", 0.15, 0.04)
			if pulled: _miss("너무 빨랐다"); return
			if _t > _till: now = BITE; _t = 0.0; _pick(); Sfx.play("splash_s", global_position, -2.0, 0.85); Fx.ripple(global_position, 0.8); G.rumble("right", 0.8, 0.22); Fx.number(global_position + Vector3(0, 1.0, 0), 0, Color("ffe08a"), 1.2, "!")
		BITE:
			y = -0.10 - 0.02 * sin(_t * 30.0)
			if pulled: _pull(); return
			if _t > (0.95 if _got[0] == "fish" else 0.72): _miss("놓쳤다"); return
		PULL:
			if is_instance_valid(_fish):
				var k := clampf((_t - 0.15) / 0.75, 0.0, 1.0); var a := global_position; var b: Vector3 = h.model.hand_r.global_position + Vector3(0, 0.12, 0); var q := a.lerp(b, k); q.y += sin(k * PI) * 1.1; _fish.global_position = q; _fish.rotation = Vector3(_t * 9.0 * (1.0 - k), h.face + PI * 0.5, 0.5 * sin(_t * 22.0) * (1.0 - 0.6 * k)); _fish.visible = _t > 0.15; y = 0.3
			if _t > 1.9: _stop(); return
	_bob.position = Vector3(0, y, 0); var r: Vector3 = _rod.global_transform * Vector3(0, 0.46, 0) if is_instance_valid(_rod) else global_position; var e := _bob.global_position if now != PULL or not is_instance_valid(_fish) else _fish.global_position; var v := e - r; var L := maxf(v.length(), 0.01)
	if _line.visible: _line.global_transform = Transform3D(Basis(Quaternion(Vector3.UP, v / L)) * Basis.from_scale(Vector3(1, L, 1)), (r + e) * 0.5)

func _pick() -> void:
	var x := randf() - luck; _got = FISH[0]
	if x < FISH[2][2]: _got = FISH[2]; luck = 0.0
	elif x < FISH[2][2] + FISH[1][2]: _got = FISH[1]
	else: luck += 0.012

func _pull() -> void:
	now = PULL; _t = 0.0; var h := G.hero; h.model.play("rod_catch", 0.1, 1.2, -1.0, true); _fish = Props.make(_got[0]); _fish.top_level = true; add_child(_fish); _fish.visible = false; _bob.visible = false; Fx.splash(global_position, 0.7); Sfx.play("splash", global_position, -3.0, 1.2); G.rumble("both", 0.6, 0.15)
	get_tree().create_timer(0.9).timeout.connect(func() -> void:
		Sfx.play("pick", global_position); Fx.motes(h.chest() + Vector3(0, 0.3, 0), Color("dff6ff"), 5, 0.9, 0.08, 1.0, -0.2); G.st.flags.l3_fish = int(G.st.flags.get("l3_fish", 0)) + 1
		if _got[3] > 0: G.st.food += int(_got[3]); G.hud.feed("food", "%s → 약과 %d개" % [_got[1], _got[3]], Color("bfeaff"))
		else: G.st.coin += 120; Sfx.jingle("treasure"); G.hud.feed("coin", "금빛 잉어! 엽전 120냥", Color("ffd257"))
		G.note.emit("fish", _got[0]))

func _miss(t: String) -> void: Fx.number(global_position + Vector3(0, 0.9, 0), 0, Color("cfe0ff"), 1.0, t); Sfx.play("splash_s", global_position, -4.0, 1.5); now = CAST; _t = 0.0; G.hero.model.play("rod_cast", 0.2, 1.25, -1.0, true); _bob.visible = false; _line.visible = false
