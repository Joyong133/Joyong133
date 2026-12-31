class_name Chest extends Item
## Treasure. Camp chests stay sealed until their camp is cleared.
var id := 0
var tier := 0
var lid: MeshInstance3D
var opened := false
var camp: Camp
var _seal: MeshInstance3D
var extra := {}                  # special contents

func setup(i: int, t: int, p: Vector3, y: float) -> void:
	id = i; tier = t; position = p; rotation.y = y; reach = 2.0; tall = 0.95; label = "보물함 열기"; mark = "chest"; tint = [Color("d9a868"), Color("ff8a6a"), Color("c9b8ff")][t]
	var n := G.world.normal(p.x, p.z) if absf(G.world.height(p.x, p.z) - p.y) < 1.0 else Vector3.UP
	var b := Props.make("chest%d" % t); add_child(b); lid = Props.make("lid%d" % t); b.add_child(lid); lid.position = Vector3(0, 0.50, -0.28)
	b.basis = Basis(Quaternion(Vector3.UP, (basis.inverse() * n).normalized())); opened = i in G.st.chests or float(i) in G.st.chests
	if opened: lid.rotation.x = -1.75; on = false
	scale = Vector3.ONE * (1.0 + 0.12 * t)

func shown() -> bool: return not opened and global_position.distance_to(G.hero.global_position) < 55.0
func ready_for(_h: Hero) -> bool: return on and not opened and visible
func seal(yes: bool) -> void:
	if opened: return
	if yes and _seal == null:
		_seal = Fx.dome(1.15, Color("ff5a4a")); add_child(_seal); _seal.position.y = 0.35
	if not yes and _seal: _seal.queue_free(); _seal = null; Fx.blast(global_position + Vector3(0, 0.6, 0), Color("ffd98a"), 1.6); Sfx.play("break", global_position)
	label = "봉인된 보물함" if yes else "보물함 열기"

func use(h: Hero) -> void:
	if camp and not camp.cleared: G.hud.toast("봉인되어 있다", "둘레의 요괴를 모두 물리쳐야 열린다"); Sfx.ui("no"); return
	opened = true; on = false; G.st.chests.append(id); h._state(Hero.BUSY); var d := global_position - h.global_position; h.face = atan2(-d.x, -d.z); h.model.play("chest", 0.15); Sfx.play("chest", global_position)
	var tw := create_tween(); tw.tween_interval(0.35); tw.tween_property(lid, "rotation:x", -1.9, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	await get_tree().create_timer(0.6).timeout
	var c: Color = [Color("ffe08a"), Color("ffd257"), Color("e6d0ff")][tier]; Fx.blast(global_position + Vector3(0, 0.7, 0), c, 1.4 + tier * 0.4); Fx.motes(global_position + Vector3(0, 0.8, 0), c, 5, 1.3, 0.12, 1.6, 0.4); Fx.light(global_position + Vector3(0, 1, 0), c, 6.0, 0.8); Sfx.play("treasure", global_position)
	var coin: int = [25, 60, 110][tier]; var ex: int = [18, 45, 80][tier]; var fd: int = [1, 2, 2][tier]
	G.st.coin += coin; G.st.food += fd; G.hud.feed("coin", "엽전 %d냥" % coin, Color("ffd257")); G.hud.feed("food", "약과 %d개" % fd, Color("ffdf9e"))
	if extra.has("text"): G.hud.feed(extra.icon, extra.text, Ui.GOLD)
	G.main.gain_exp(ex); G.note.emit("chest", id); await get_tree().create_timer(0.55).timeout
	if h.state == Hero.BUSY: h._state(Hero.GROUND)
	G.save()
