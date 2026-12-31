class_name Sotdae extends Item
## A shrine pole of one direction. Lit ones heal, save and carry the hero from place to place.
const INFO := {centre = ["은행나무 언덕", "흙의 솟대", 2], south = ["단풍골", "불의 솟대", 1], north = ["달못", "물의 솟대", 4], west = ["은억새 언덕", "쇠의 솟대", 3], east = ["청대숲", "나무의 솟대", 0]}
var key := ""
var lit := false
var el := 0
var fires: Array[Flame] = []
var beam: MeshInstance3D

func setup(k: String, p: Vector3) -> void:
	key = k; el = INFO[k][2]; position = p; reach = 3.0; tall = 1.7; mark = "sotdae"; lit = k in G.st.lit; var c: Color = G.ELEM[el].col
	for i in 3:
		var a := i * TAU / 3.0 + 0.6; var q := Vector3(cos(a), 0, sin(a)) * 1.85; q.y = G.world.height(p.x + q.x, p.z + q.z) - p.y; var b := Props.make("brazier"); add_child(b); b.position = q; b.scale = Vector3.ONE * 1.1; b.visibility_range_end = 80.0
		var f := Flame.new(1.15, c, lit); add_child(f); f.position = q + Vector3(0, 0.60, 0); f.visibility_range_end = 80.0; fires.append(f)
	beam = MeshInstance3D.new(); beam.mesh = Flame._q; var m := ShaderMaterial.new(); m.shader = load("res://shaders/pillar.gdshader"); m.set_shader_parameter("col", c); m.set_shader_parameter("k", 1.0 if lit else 0.0); beam.material_override = m; beam.extra_cull_margin = 120.0; beam.position.y = 5.5; beam.visible = lit; beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(beam)
	_name()

func _name() -> void: label = "%s에서 쉬기" % INFO[key][1] if lit else "%s에 불 밝히기" % INFO[key][1]; tint = G.ELEM[el].col if lit else Color(0.62, 0.66, 0.75)
func shown() -> bool: return true

func use(h: Hero) -> void:
	if not lit:
		var no: String = G.quest.bar(key) if G.quest else ""
		if no != "": G.hud.toast("아직 때가 아니다", no); Sfx.ui("no"); return
		light_up(h); return
	h.revive_all(); h.heal(9999.0, true); Fx.heal(h); Fx.ring(global_position + Vector3(0, 0.1, 0), G.ELEM[el].col, 4.0, 0.9); Sfx.play("rest", global_position); G.st.food = maxi(G.st.food, 3); G.save(); G.hud.feed("save", "기운을 채우고 여정을 적었다", Ui.GOLD); G.note.emit("rest", key)

func light_up(h: Hero) -> void:
	lit = true; on = false; G.st.lit.append(key); var c: Color = G.ELEM[el].col; h._state(Hero.BUSY); h.model.play("cast_in", 0.15); var d := global_position - h.global_position; h.face = atan2(-d.x, -d.z)
	Sfx.play("charge", global_position)
	for i in 3: await get_tree().create_timer(0.38).timeout; fires[i].want = 1.0; Fx.blast(fires[i].global_position, c, 0.9); Sfx.play("ignite", fires[i].global_position)
	h.model.play("burst", 0.2, 1.2, 0.9); await get_tree().create_timer(0.7).timeout
	beam.visible = true; var tw := create_tween(); tw.tween_method(func(x): beam.material_override.set_shader_parameter("k", x), 4.0, 1.0, 2.4)
	Fx.ring(global_position + Vector3(0, 0.1, 0), c, 14.0, 1.6); Fx.swap(global_position + Vector3(0, 1.0, 0), c); Fx.motes(global_position + Vector3(0, 2.5, 0), c, 5, 2.4, 0.20, 5.0, -0.5); Fx.light(global_position + Vector3(0, 2, 0), c, 18.0, 1.6); Sfx.jingle("light"); G.rumble("both", 0.8, 0.5); G.rig.shake = 0.35
	h.revive_all(); h.heal(9999.0, true); await get_tree().create_timer(1.1).timeout
	h._state(Hero.GROUND); h.model.play("idle", 0.3); on = true; _name(); G.hud.toast("%s 기운이 돌아왔다" % G.ELEM[el].name, "%s  ·  솟대 %d / 5" % [INFO[key][0], G.st.lit.size()], G.ELEM[el].id, 4.0); G.main.gain_exp(40 + 25 * G.st.lit.size()); G.note.emit("light", key); G.save()
