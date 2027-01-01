class_name Dive extends Item
## 물질: a place where the bed of the sea glitters. The hero goes under and comes up with something in the hand.
var id := 0
var deep := 3.0
var again := 0.0
var float_: Node3D
var glint: MeshInstance3D
var _t := randf() * 6.0
var _b := 0.0

func setup(i: int, p: Vector3) -> void:
	id = i; var l := G.world.water(p.x, p.z); deep = clampf(l - p.y, 1.6, 6.0); position = Vector3(p.x, l, p.z); reach = 2.9; tall = 0.9; label = "물질하기"; tint = Color("9fe8ff")
	float_ = Props.make("tewak"); add_child(float_); float_.visibility_range_end = 75.0; glint = Fx.glow(1.5, Color("c8f6ff"), 0.8); add_child(glint); glint.position.y = -minf(deep * 0.5, 1.3)

func ready_for(h: Hero) -> bool: return on and again <= 0.0 and h.state == Hero.SWIM
func shown() -> bool: return again <= 0.0
func tick(dt: float) -> void:
	again = maxf(again - dt, 0.0); var d := global_position.distance_squared_to(G.rig.head()); visible = d < 6400.0
	if not visible: return
	_t += dt; float_.position.y = 0.06 * sin(_t * 1.3) - 0.03; float_.rotation = Vector3(0.10 * sin(_t * 1.1), _t * 0.12, 0.09 * sin(_t * 0.9 + 1.0)); glint.visible = again <= 0.0; glint.scale = Vector3.ONE * (0.7 + 0.18 * sin(_t * 2.1)); _b -= dt
	if _b <= 0.0 and glint.visible and d < 900.0: _b = 0.8; Fx.motes(global_position + Vector3(0, 0.05, 0), Color(0.85, 0.98, 1.0, 0.7), 4, 0.9, 0.035, 0.45, 0.2, "up", false)

func use(h: Hero) -> void: h.plumb(self)

func lift(h: Hero) -> void:
	## what the hand brought up
	again = 240.0; var first: bool = id not in G.st.pearls; Fx.splash(global_position, 1.3); Sfx.play("sumbi", global_position)
	if first:
		G.st.pearls.append(id); G.st.coin += 20; Sfx.play("pearl_shell", global_position); Fx.motes(h.chest() + Vector3(0, 0.5, 0), Color("fff4e0"), 5, 1.1, 0.11, 1.3, 0.1); Fx.light(h.chest(), Color("fff4e0"), 5.0, 0.6); G.hud.feed("seed", "진주 %d / %d" % [G.st.pearls.size(), G.world.marks.dive.size()], Color("ffeeda")); G.main.gain_exp(15); G.note.emit("pearl", id); G.save()
	else: G.st.food += 1; Sfx.play("pick", global_position); G.hud.feed("food", "소라 하나 → 약과 1개", Color("ffdf9e")); G.note.emit("shellfish", id)
