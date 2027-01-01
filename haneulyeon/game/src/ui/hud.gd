class_name Hud extends Node3D
## Everything the player reads while playing. Pieces sit at fixed angles around the viewer; in the headset the ring follows the head lazily.

const D := 2.0                   # metres from the eyes
var root: Node3D
var show_ := true                # wanted
var vis := 0.0
var _yaw := 0.0
var _turning := false
var clock := 0.0
# map and quest
var mini: MeshInstance3D
var marks: MultiMeshInstance3D
var north: Label3D
var q_box: Node3D
var q_icon: MeshInstance3D
var q_name: Label3D
var q_goal: Label3D
var q_dist: Label3D
var q_plate: MeshInstance3D
var _q_txt := ""
var _q_t := 0.0
# vitals
var hp_bar: MeshInstance3D
var hp_txt: Label3D
var lv_txt: Label3D
var sk: MeshInstance3D
var bu: MeshInstance3D
var sk_txt: Label3D
var food: Label3D
var party: MeshInstance3D
var _ghost := 1.0
var _hp_was := -1
var ring: MeshInstance3D
var _ring_a := 0.0
var _ring_g := 1.0
var chill: MeshInstance3D           # warmth, on the other side of the hero
var _chill_a := 0.0
var _chill_g := 1.0
# prompt, marker
var prompt: Node3D
var _p_item: Item
var goal: Node3D
var goal_i: MeshInstance3D
var goal_t: Label3D
var _goal_d := -1
# messages
var toast_: Node3D
var _toasts: Array = []
var _tt := 0.0
var feed_: Array = []
var hint_: Node3D
var _hint_t := 0.0
var _hint_k := ""
var boss: Node3D
var boss_foe: Foe
var boss_bar: MeshInstance3D
var _boss_g := 1.0
var hurt := 0.0
var fps_: Label3D

func _ready() -> void:
	root = Node3D.new(); add_child(root)
	mini = Ui.quad(0.38, 0.38, Ui.mat("ui_mini", {map = load(G.land.path("map.png"))}, 60)); _at(mini, -29.0, 13.5, Vector2(-0.845, 0.70))
	marks = MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; var q := QuadMesh.new(); q.size = Vector2(1, 1); mm.mesh = q; mm.instance_count = 24; mm.visible_instance_count = 0; marks.multimesh = mm; marks.material_override = Ui.mat("ui_marks", {atlas = load(Ui.DIR + "icons.png")}, 62); marks.extra_cull_margin = 0.5; mini.add_child(marks)
	q_box = Node3D.new(); _at(q_box, -29.0, 5.2, Vector2(-0.845, 0.36))
	q_icon = Ui.icon("quest", 0.056, Color("ffd257")); q_box.add_child(q_icon); q_icon.position = Vector3(-0.262, 0, 0.002)
	q_name = Ui.text("", 0.042, Ui.GOLD, "title", HORIZONTAL_ALIGNMENT_LEFT); q_box.add_child(q_name); q_name.position = Vector3(-0.225, 0, 0.002)
	q_goal = Ui.text("", 0.035, Ui.CREAM, "body", HORIZONTAL_ALIGNMENT_LEFT); q_goal.vertical_alignment = VERTICAL_ALIGNMENT_TOP; q_box.add_child(q_goal); q_goal.position = Vector3(-0.284, -0.034, 0.002)
	q_dist = Ui.text("", 0.032, Ui.GOLD, "ui", HORIZONTAL_ALIGNMENT_LEFT); q_dist.vertical_alignment = VERTICAL_ALIGNMENT_TOP; q_box.add_child(q_dist); q_dist.position = Vector3(-0.284, -0.080, 0.002)
	var v := Node3D.new(); _at(v, 0.0, -34.5, Vector2(0.0, -0.87))          # below the feet of the hero in the headset
	hp_bar = Ui.quad(0.68, 0.036, Ui.mat("ui_bar", {size = Vector2(0.68, 0.036), thick = 0.0185}, 60)); v.add_child(hp_bar)
	lv_txt = Ui.text("", 0.040, Ui.CREAM, "title", HORIZONTAL_ALIGNMENT_LEFT); v.add_child(lv_txt); lv_txt.position = Vector3(-0.318, 0.041, 0)
	hp_txt = Ui.text("", 0.029, Ui.CREAM); v.add_child(hp_txt); hp_txt.position = Vector3(0.04, 0.036, 0.002)
	var f := Ui.icon("food", 0.046, Color("ffdf9e")); v.add_child(f); f.position = Vector3(0.262, 0.040, 0); food = Ui.text("", 0.033, Ui.CREAM, "ui", HORIZONTAL_ALIGNMENT_LEFT); v.add_child(food); food.position = Vector3(0.288, 0.038, 0)
	var s := Node3D.new(); _at(s, 17.5, -20.0, Vector2(0.80, -0.72))
	sk = _button(0.142); s.add_child(sk); sk.position = Vector3(-0.088, -0.012, 0); bu = _button(0.196); s.add_child(bu); bu.position = Vector3(0.082, 0.004, 0); bu.material_override.set_shader_parameter("big", 1.0)
	sk_txt = Ui.text("", 0.044); s.add_child(sk_txt); sk_txt.position = Vector3(-0.088, -0.012, 0.004)
	for a in [["skill", -0.088], ["burst", 0.082]]: var g := Ui.glyph(a[0], 0.044); _lift(g, 4); s.add_child(g); g.position = Vector3(a[1], -0.098, 0.004)
	party = Ui.quad(0.288, 0.60, Ui.mat("ui_party", {faces = load(Ui.DIR + "faces.png"), atlas = load(Ui.DIR + "icons.png")}, 60)); _at(party, 31.0, 2.0, Vector2(0.905, 0.16))
	var cc := []
	for e in G.ELEM: cc.append(Vector3(e.col.r, e.col.g, e.col.b))
	party.material_override.set_shader_parameter("cols", cc)
	ring = Ui.quad(0.34, 0.34, Ui.mat("ui_ring", {}, 60)); ring.visible = false; add_child(ring); ring.top_level = true
	chill = Ui.quad(0.34, 0.34, Ui.mat("ui_ring", {}, 60)); chill.visible = false; add_child(chill); chill.top_level = true; var ci := Ui.icon("water", 0.075, Color("dff4ff"), Color(0.05, 0.10, 0.20, 0.85), Color("9fdcff"), 61); chill.add_child(ci); ci.position = Vector3(0.092, -0.215, 0.002); ci.scale.x = -1.0
	prompt = Node3D.new(); prompt.top_level = true; add_child(prompt); prompt.visible = false
	goal = Node3D.new(); goal.top_level = true; add_child(goal); goal.visible = false
	goal_i = Ui.icon("quest", 0.078, Color("ffd257"), Color(0, 0, 0, 0), Color(0, 0, 0, 0), 56); goal.add_child(goal_i); goal_t = Ui.text("", 0.036, Ui.CREAM, "ui", HORIZONTAL_ALIGNMENT_CENTER, 57); goal.add_child(goal_t); goal_t.position.y = -0.064
	toast_ = Node3D.new(); _at(toast_, 0.0, 14.0, Vector2(0.0, 0.44)); toast_.visible = false
	hint_ = Node3D.new(); _at(hint_, -25.0, -12.5, Vector2(-0.74, -0.24)); hint_.visible = false
	boss = Node3D.new(); _at(boss, 0.0, 21.0, Vector2(0.0, 0.80)); boss.visible = false
	boss_bar = Ui.quad(1.12, 0.046, Ui.mat("ui_bar", {size = Vector2(1.12, 0.046), thick = 0.021, col = Color("ff6a4a"), ticks = 10.0}, 60)); boss.add_child(boss_bar)
	var bt := Ui.text("", 0.060, Ui.CREAM, "title"); bt.name = "T"; boss.add_child(bt); bt.position.y = 0.058
	G.hero.swapped.connect(func(_n): _who(); _hp_was = -1); G.hero.hurt_by.connect(func(_d): hurt = 1.0); _who(); G.note.connect(_note)
	fps_ = Ui.text("", 0.030, Color("bff0a8")); _at(fps_, 22.0, 20.0, Vector2(0.90, 0.92)); fps_.visible = false
	Ui.set_alpha(root, 0.0)

func _button(size: float) -> MeshInstance3D: return Ui.quad(size, size, Ui.mat("ui_skill", {atlas = load(Ui.DIR + "icons.png")}, 60))

func _at(n: Node3D, yaw: float, pitch: float, flat: Vector2) -> void:
	## in the headset round the viewer (degrees), on a flat screen in a plane (parts of half the picture)
	if G.vr: var b := Basis(Vector3.UP, deg_to_rad(-yaw)) * Basis(Vector3.RIGHT, deg_to_rad(pitch)); n.transform = Transform3D(b, b * Vector3(0, 0, -D))
	else: var h := D * tan(deg_to_rad(34.0)); n.transform = Transform3D(Basis.from_scale(Vector3.ONE * 1.30), Vector3(flat.x * h * 16.0 / 9.0, flat.y * h, -D))
	root.add_child(n)

func _who() -> void:
	var h := G.hero; if h.cur == "": return
	var c: Color = G.ELEM[h.info().el].col
	sk.material_override.set_shader_parameter("cell", Ui.cell(h.cur + "_skill")); sk.material_override.set_shader_parameter("col", c)
	bu.material_override.set_shader_parameter("cell", Ui.cell(Ui.burst(h.cur))); bu.material_override.set_shader_parameter("col", c); _ghost = h.hp[h.cur] / h.max_hp()

func _note(k: String, d: Variant) -> void:
	match k:
		"level": toast("기운이 자랐다", "단계 %d" % d, "up")
		"react": pass

# ------------------------------------------------------------------ frame
func tick(dt: float) -> void:
	clock += dt; _follow(dt)
	vis = move_toward(vis, 1.0 if show_ and not G.paused else 0.0, dt * 4.0); root.visible = vis > 0.01
	Ui.set_alpha(root, vis) if vis < 1.0 or _was < 1.0 else null
	_was = vis
	_prompt(dt); _goal(dt); _stamina(dt); _cold(dt); _messages(dt)
	if not root.visible: return
	_map(); _vitals(dt); _quest(dt); _boss(dt); fps_.visible = G.opt.fps
	if G.opt.fps and Engine.get_process_frames() % 30 == 0: var hs := G.main.headset; fps_.text = "%d%s" % [roundi(hs.fps if hs else Engine.get_frames_per_second()), "  -%d" % hs.ease if hs and hs.ease > 0 else ""]

var _was := 0.0

func _follow(dt: float) -> void:
	var c := G.rig.cam
	if not G.vr: root.global_transform = c.global_transform.orthonormalized(); return
	var f := -c.global_basis.z; var y := atan2(-f.x, -f.z); var d := wrapf(y - _yaw, -PI, PI)
	if absf(d) > 0.42: _turning = true
	if _turning:
		_yaw += d * (1.0 - exp(-5.0 * dt))
		if absf(d) < 0.03: _turning = false
	if absf(d) > 1.6: _yaw = y
	root.global_transform = Transform3D(Basis(Vector3.UP, _yaw), c.global_position)

func _map() -> void:
	var h := G.hero; var p := h.global_position; var m := mini.material_override; var u := Vector2((p.x + 320.0) / 640.0, (p.z + 320.0) / 640.0); var f := G.rig.flat(); var a := atan2(f.x, -f.z)
	m.set_shader_parameter("centre", u); m.set_shader_parameter("turn", a); m.set_shader_parameter("night", 1.0 if G.world.night() else 0.0)
	var mm := marks.multimesh; var n := 0; var span := 0.12 * 640.0; const R := 0.19
	for q: Array in _marks_near():
		if n >= mm.instance_count: break
		var d: Vector3 = q[0] - p; var v := Vector2(d.x, d.z).rotated(-a) / span; var far := v.length()
		if far > 0.74:
			if not q[3]: continue
			v = v / far * 0.76
		var s: float = q[4]; mm.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3(s, s, 1)), Vector3(v.x * R, -v.y * R, 0.001))); mm.set_instance_color(n, q[2]); var c := Ui.cell(q[1]); mm.set_instance_custom_data(n, Color(c.x, c.y, q[5], 1.0)); n += 1
	var fa := wrapf(-h.face - a, -PI, PI); mm.set_instance_transform(n, Transform3D(Basis(Vector3.BACK, -fa) * Basis.from_scale(Vector3(0.036, 0.036, 1)), Vector3(0, 0, 0.002))); mm.set_instance_color(n, Color("8fe8ff")); var ac := Ui.cell("arrow"); mm.set_instance_custom_data(n, Color(ac.x, ac.y, 0.0, 1.0)); n += 1
	mm.visible_instance_count = n

func _marks_near() -> Array:
	## [position, icon, colour, keep at the rim, size, disc]
	var out := []
	if G.quest:
		var g: Vector3 = G.quest.goal_pos()
		if g != Vector3.INF: out.append([g, "quest", Color("ffd257"), true, 0.044, 0.0])
	for i: Item in Item.all:
		if i.mark != "" and i.shown(): out.append([i.global_position, i.mark, i.tint, false, 0.042, 1.0])
	for f: Foe in G.foes:
		if f.alive() and f.state >= Foe.CHASE and f.boss == false and out.size() < 20: out.append([f.global_position, "camp", Color("ff6a5a"), false, 0.026, 0.0])
	return out

func _vitals(dt: float) -> void:
	var h := G.hero; var x: float = h.hp[h.cur] / h.max_hp(); _ghost = maxf(move_toward(_ghost, x, dt * 0.45), x); var m := hp_bar.material_override
	m.set_shader_parameter("val", x); m.set_shader_parameter("ghost", _ghost); m.set_shader_parameter("shield", clampf(h.shield / h.max_hp(), 0.0, 1.0)); m.set_shader_parameter("col", Color("8fdc6a") if x > 0.3 else Color("ff6a4a"))
	var k: int = int(ceil(h.hp[h.cur])) * 100 + G.st.lvl
	if k != _hp_was: _hp_was = k; hp_txt.text = "%d / %d" % [int(ceil(h.hp[h.cur])), int(h.max_hp())]; lv_txt.text = "%s  %d단계" % [h.info().ko, G.st.lvl]; lv_txt.modulate = Color(G.ELEM[h.info().el].col).lerp(Color.WHITE, 0.62)
	var fd := str(G.st.food)
	if food.text != fd: food.text = fd
	var c: float = h.cd[h.cur] / h.info().cd; var sm := sk.material_override; sm.set_shader_parameter("cd", c); sm.set_shader_parameter("ready", 0.0 if c > 0.0 else 1.0); sm.set_shader_parameter("clock", clock)
	var ct := "" if h.cd[h.cur] <= 0.0 else ("%.1f" % h.cd[h.cur] if h.cd[h.cur] < 3.0 else str(int(ceil(h.cd[h.cur]))))
	if sk_txt.text != ct: sk_txt.text = ct
	var e: float = h.energy[h.cur] / h.info().cost; var bc: float = h.bcd[h.cur] / h.info().bcd; var bm := bu.material_override; bm.set_shader_parameter("energy", e); bm.set_shader_parameter("cd", bc); bm.set_shader_parameter("ready", 1.0 if e >= 1.0 and bc <= 0.0 else 0.0); bm.set_shader_parameter("clock", clock)
	var pm := party.material_override; var rows := []
	for n in h.team: rows.append(Vector4(Ui.FACES.find(n), h.hp[n] / h.max_hp(n), h.energy[n] / Roster.WHO[n].cost, Roster.WHO[n].el))
	while rows.size() < 5: rows.append(Vector4.ZERO)
	pm.set_shader_parameter("row", rows); pm.set_shader_parameter("count", h.team.size()); pm.set_shader_parameter("cur", h.team.find(h.cur)); pm.set_shader_parameter("clock", clock); party.visible = h.team.size() > 1

func _stamina(dt: float) -> void:
	var h := G.hero; var x := h.stam / h.stam_max; _ring_a = move_toward(_ring_a, 1.0 if x < 0.995 and not G.paused and h.alive() else 0.0, dt * (5.0 if x < 0.995 else 1.5)); _ring_g = maxf(move_toward(_ring_g, x, dt * 0.5), x)
	ring.visible = _ring_a > 0.01
	if not ring.visible: return
	var c := G.rig.cam; var p := h.global_position + Vector3(0, 1.05, 0); var r := c.global_basis.x; r.y = 0; r = r.normalized(); var at := p + r * 0.62
	if G.rig.first: at = c.global_position - c.global_basis.z * 1.6 + c.global_basis.x * 0.30 - c.global_basis.y * 0.12
	var d := c.global_position.distance_to(at); ring.global_transform = Transform3D(c.global_basis.orthonormalized().scaled(Vector3.ONE * clampf(d / 3.0, 0.4, 2.2)), at)
	var m := ring.material_override; m.set_shader_parameter("val", x); m.set_shader_parameter("ghost", _ring_g); m.set_shader_parameter("alpha", _ring_a); m.set_shader_parameter("col", Color("ffd85e") if x > 0.25 else (Color("ff6a4a") if fmod(clock, 0.4) < 0.2 else Color("ffb070")))

func _cold(dt: float) -> void:
	var f := Frost.on; var h := G.hero; if f == null: chill.visible = false; return
	var x := f.of(h.cur) * 0.01; _chill_a = move_toward(_chill_a, 1.0 if (x < 0.995 or f.felt > 0.05) and not G.paused and h.alive() and show_ else 0.0, dt * 3.0); _chill_g = maxf(move_toward(_chill_g, x, dt * 0.5), x); chill.visible = _chill_a > 0.01
	if not chill.visible: return
	var c := G.rig.cam; var r := c.global_basis.x; r.y = 0; r = r.normalized(); var at := h.global_position + Vector3(0, 1.05, 0) - r * 0.62
	if G.rig.first: at = c.global_position - c.global_basis.z * 1.6 - c.global_basis.x * 0.30 - c.global_basis.y * 0.12
	var d := c.global_position.distance_to(at); var b := c.global_basis.orthonormalized(); chill.global_transform = Transform3D(Basis(-b.x, b.y, b.z).scaled(Vector3.ONE * clampf(d / 3.0, 0.4, 2.2)), at)
	var m := chill.material_override; m.set_shader_parameter("val", x); m.set_shader_parameter("ghost", _chill_g); m.set_shader_parameter("alpha", _chill_a); m.set_shader_parameter("col", Color("ffb45e") if x > 0.5 else (Color("9fd8ff") if x > 0.25 or fmod(clock, 0.5) < 0.25 else Color("4f8cff"))); Ui.set_alpha(chill.get_child(0), _chill_a)

func _quest(dt: float) -> void:
	_q_t -= dt
	if _q_t > 0.0 or G.quest == null: return
	_q_t = 0.35; var i: Dictionary = G.quest.tracker(); q_box.visible = not i.is_empty()
	if i.is_empty(): return
	var g: Vector3 = G.quest.goal_pos(); var t: String = i.name + "|" + i.goal; q_dist.text = "%dm" % int(G.hero.global_position.distance_to(g)) if g != Vector3.INF else ""
	if t == _q_txt: return
	_q_txt = t; q_name.text = i.name; q_goal.text = Ui.wrap(i.goal, 0.58, 0.035); var n := q_goal.text.count("\n") + 1; var h := n * 0.0485; q_dist.position.y = -0.040 - h
	if q_plate: q_plate.queue_free()
	q_plate = Ui.panel(0.78, h + 0.142, 3, 57); q_box.add_child(q_plate); q_plate.position = Vector3(0.080, 0.036 - (h + 0.142) * 0.5, 0); Ui.set_alpha(q_plate, vis)

func _goal(_dt: float) -> void:
	## the marker floating over the place to go
	var g: Vector3 = G.quest.goal_pos() if G.quest else Vector3.INF; var h := G.hero; var d := h.global_position.distance_to(g) if g != Vector3.INF else 0.0
	goal.visible = show_ and not G.paused and g != Vector3.INF and d > 5.0
	if not goal.visible: return
	var c := G.rig.cam.global_position; var to := g + Vector3(0, 2.6, 0) - c; var L := to.length(); var k := minf(L, 9.0); goal.global_position = c + to / L * k + Vector3(0, 0.04 * sin(clock * 2.2) * k * 0.2, 0)
	goal.global_basis = Basis.looking_at(to / L, Vector3.UP).scaled(Vector3.ONE * k / 2.0)
	var n := int(d)
	if n != _goal_d: _goal_d = n; goal_t.text = "%dm" % n

func _prompt(_dt: float) -> void:
	var it := G.hero.item if show_ and not G.paused and G.hero.state in [Hero.GROUND, Hero.SWIM] else null
	if it != _p_item or (it and it.label != prompt.get_meta("l", "")):
		_p_item = it
		for c in prompt.get_children(): c.queue_free()
		if it:
			prompt.set_meta("l", it.label); var t := it.label; var gw := Ui.glyph_w("act", 0.058); var w := Ui.width(t, 0.042) + gw + 0.10; var p := Ui.panel(w, 0.082, 2, 65); p.material_override.set_shader_parameter("line", Color(Ui.GOLD, 0.80)); prompt.add_child(p)
			var g := Ui.glyph("act", 0.058); _lift(g, 6); prompt.add_child(g); g.position = Vector3(-w * 0.5 + 0.024 + gw * 0.5, 0, 0.002); var l := Ui.text(t, 0.042, Ui.CREAM, "ui", HORIZONTAL_ALIGNMENT_LEFT, 71); prompt.add_child(l); l.position = Vector3(-w * 0.5 + 0.044 + gw, 0, 0.002)
	prompt.visible = it != null
	if it == null: return
	var c := G.rig.cam.global_position; var at := it.global_position + Vector3(0, it.tall, 0); var to := at - c; var L := to.length(); prompt.global_position = c + to / L * minf(L, 2.2); prompt.global_basis = Basis.looking_at(to / L, Vector3.UP).scaled(Vector3.ONE * clampf(minf(L, 2.2) / 2.0, 0.5, 1.2))

func _lift(n: Node, k: int) -> void:
	if n is Label3D: n.render_priority += k; n.outline_render_priority += k
	elif n is MeshInstance3D and n.material_override: n.material_override.render_priority += k
	for c in n.get_children(): _lift(c, k)

# ------------------------------------------------------------------ messages
func toast(big: String, small := "", ic := "", sec := 3.2) -> void:
	_toasts.append([big, small, ic, sec])

func feed(ic: String, t: String, c := Color.WHITE) -> void:
	## something gained: slides in at the right
	var n := Node3D.new(); var w := Ui.width(t, 0.037) + 0.20; var p := Ui.panel(w, 0.066, 3, 58); n.add_child(p); p.position.x = w * 0.5; var i := Ui.icon(ic, 0.054, c, Color(0.10, 0.14, 0.27, 0.9), Color(Ui.GOLD, 0.8)); n.add_child(i); i.position = Vector3(0.042, 0, 0.001); var l := Ui.text(t, 0.037, Ui.CREAM, "ui", HORIZONTAL_ALIGNMENT_LEFT); n.add_child(l); l.position = Vector3(0.080, 0, 0.001)
	_at(n, 15.0, -7.5, Vector2(0.42, -0.30)); feed_.append([n, 0.0, n.position]); Ui.set_alpha(n, 0.0)
	if feed_.size() > 5: feed_[0][1] = 9.0

func hint(rows: Array, key := "", sec := 14.0) -> void:
	## tutorial card.  rows: [action or icon, text].  stays until the action named by key happens or time runs out
	for c in hint_.get_children(): c.queue_free()
	_hint_t = sec; _hint_k = key; var H := 0.0; var out := []
	for r: Array in rows:
		var acts: Array = r[0] if r[0] is Array else [r[0]]; var gw := 0.0
		for a in acts: gw += Ui.glyph_w(a, 0.060) + 0.012
		var t := Ui.wrap(r[1], 0.72 - gw, 0.034); var h := maxf(0.078, 0.052 * (t.count("\n") + 1) + 0.024); out.append([acts, t, gw, h]); H += h
	var pn := Ui.panel(0.88, H + 0.062, 0, 57); hint_.add_child(pn); var y := H * 0.5
	for q: Array in out:
		var x := -0.385
		for a in q[0]: var g := Ui.glyph(a, 0.060); hint_.add_child(g); var w := Ui.glyph_w(a, 0.060); g.position = Vector3(x + w * 0.5, y - q[3] * 0.5, 0.002); x += w + 0.012
		var l := Ui.text(q[1], 0.034, Ui.CREAM, "body", HORIZONTAL_ALIGNMENT_LEFT); hint_.add_child(l); l.position = Vector3(x + 0.008, y - q[3] * 0.5, 0.002); y -= q[3]
	hint_.visible = true; hint_.set_meta("a", 0.0); Ui.set_alpha(hint_, 0.0); Sfx.ui("hint")

func hint_done(k := "") -> void:
	if k == "" or k == _hint_k: _hint_t = minf(_hint_t, 0.6)

func _messages(dt: float) -> void:
	if _tt <= 0.0 and _toasts.size() and show_ and not G.paused:
		var q: Array = _toasts.pop_front(); _tt = q[3]; toast_.set_meta("len", q[3])
		for c in toast_.get_children(): c.queue_free()
		var two: bool = q[1] != ""; var H := 0.225 if two else 0.170; var w := Ui.width(q[0], 0.098, "title"); toast_.add_child(Ui.panel(maxf(w + 0.75, 1.35), H, 1, 57)); var b := Ui.text(q[0], 0.098, Ui.CREAM, "title"); toast_.add_child(b); b.position = Vector3(0, 0.024 if two else 0.0, 0.002)
		if two: var s := Ui.text(q[1], 0.041, Ui.GOLD, "ui"); toast_.add_child(s); s.position = Vector3(0, -0.062, 0.002)
		if q[2] != "": var i := Ui.icon(q[2], 0.125, Color.WHITE, Color(0.055, 0.080, 0.170, 0.96), Ui.GOLD, 59); toast_.add_child(i); i.position = Vector3(0, H * 0.5 + 0.040, 0.003)
		toast_.visible = true; Ui.set_alpha(toast_, 0.0)
	if _tt > 0.0:
		_tt -= dt; var L: float = toast_.get_meta("len", 3.0); Ui.set_alpha(toast_, clampf(minf((L - _tt) * 3.0, _tt * 2.0), 0.0, 1.0) * vis)
		if _tt <= 0.0: toast_.visible = false
	for i in range(feed_.size() - 1, -1, -1):
		var f: Array = feed_[i]; f[1] += dt; var n: Node3D = f[0]; var k := feed_.size() - 1 - i; var want: Vector3 = f[2] + Vector3(0, 0.076 * k * n.basis.y.length(), 0); n.position = n.position.lerp(want, 1.0 - exp(-10.0 * dt)); Ui.set_alpha(n, clampf(minf(f[1] * 5.0, (4.2 - f[1]) * 2.0), 0.0, 1.0) * vis)
		if f[1] > 4.2: n.queue_free(); feed_.remove_at(i)
	if hint_.visible:
		if vis > 0.9: _hint_t -= dt
		var a := move_toward(float(hint_.get_meta("a", 0.0)), 1.0 if _hint_t > 0.0 else 0.0, dt * 3.0); hint_.set_meta("a", a); Ui.set_alpha(hint_, a * vis)
		if _hint_k != "" and G.ctl.hit(_hint_k) and _hint_t > 1.5: _hint_t = 1.5
		if a <= 0.0 and _hint_t <= 0.0: hint_.visible = false

func timer(t: float, s: String) -> void:
	## the clock of a race; negative hides it
	if clock_ == null: clock_ = Ui.text("", 0.084, Color.WHITE, "ui"); _at(clock_, 0.0, 18.0, Vector2(0.0, 0.72)); clock_.add_child(Ui.panel(0.80, 0.210, 1, 57)); clock_.get_child(0).position.y = -0.024; clock2 = Ui.text("", 0.040, Ui.GOLD, "ui"); clock_.add_child(clock2); clock2.position.y = -0.074
	clock_.visible = t >= 0.0; clock_.text = "%.1f" % maxf(t, 0.0); clock2.text = s; clock_.modulate = Color.WHITE if t > 6.0 else Color("ff8a70")
var clock_: Label3D
var clock2: Label3D

func boss_show(f: Foe, nm: String) -> void:
	boss_foe = f; boss.visible = true; _boss_g = 1.0; (boss.get_node("T") as Label3D).text = nm

func _boss(dt: float) -> void:
	if not boss.visible: return
	if not is_instance_valid(boss_foe) or not boss_foe.alive(): boss.visible = false; return
	var x := boss_foe.hp / boss_foe.hp_max; _boss_g = maxf(move_toward(_boss_g, x, dt * 0.15), x); var m := boss_bar.material_override; m.set_shader_parameter("val", x); m.set_shader_parameter("ghost", _boss_g)
