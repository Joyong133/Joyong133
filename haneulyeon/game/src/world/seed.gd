class_name Seed extends Node3D
## A fallen star: touch it to keep it. Hunjang turns them into stamina and health.
static var all: Array[Seed] = []
var id := 0
var m: MeshInstance3D
var halo: MeshInstance3D
var t := randf() * 6.0
var gone := false
func _enter_tree() -> void: all.append(self)
func _exit_tree() -> void: all.erase(self)
func setup(i: int, p: Vector3) -> void:
	id = i; position = p; m = Props.make("star"); add_child(m); m.scale = Vector3.ONE * 1.35; m.visibility_range_end = 45.0; halo = Fx.glow(1.5, Color("ffd86a")); add_child(halo)
func tick(dt: float) -> void:
	if gone: return
	var d := global_position.distance_to(G.rig.head()); visible = d < 115.0
	if not visible: return
	t += dt; m.rotation.y = t * 1.3; m.position.y = sin(t * 1.7) * 0.14; halo.position.y = m.position.y
	if global_position.distance_to(G.hero.chest()) < 1.45: _take()
func _take() -> void:
	gone = true; G.st.seeds.append(id); Sfx.play("seed", global_position); Fx.motes(global_position, Color("ffe08a"), 5, 1.2, 0.14, 1.8, -0.2); Fx.light(global_position, Color("ffe08a"), 6.0, 0.6); G.rumble("both", 0.4, 0.15)
	G.hud.feed("seed", "별씨 %d / %d" % [G.st.seeds.size(), Places.SEEDS], Color("ffe08a")); G.main.gain_exp(12); G.note.emit("seed", id); G.save()
	var tw := create_tween(); tw.set_parallel(); tw.tween_property(self, "scale", Vector3.ONE * 0.05, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN); tw.tween_property(self, "global_position", G.hero.chest(), 0.35); await tw.finished; queue_free()
