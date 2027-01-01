class_name Pick extends Item
## Something to gather: persimmons, mushrooms, a lost kite. Comes back after a while unless it belongs to a quest.
const FOOD := {basket = "감 하나", tangerine = "귤 하나"}
var what := "basket"
var again := 0.0
var once := false
var body: Node3D
func setup(w: String, p: Vector3, l: String) -> void:
	what = w; position = p; label = l; reach = 1.7; tall = 0.55
	if w == "kite": body = CharModel.weapon("kite"); body.scale = Vector3.ONE * 0.55; body.rotation = Vector3(1.1, randf() * 6.0, 0.2); tall = 0.7; reach = 2.6
	else: body = Props.make(w)
	add_child(body)
func ready_for(_h: Hero) -> bool: return on and again <= 0.0 and visible
func tick(dt: float) -> void:
	if again > 0.0:
		again -= dt
		if again <= 0.0 and not once: body.visible = true
func use(h: Hero) -> void:
	again = 600.0; body.visible = false; Fx.leaves(global_position + Vector3(0, 0.3, 0), Color("ffcf7a"), 0.8); Sfx.play("pick", global_position)
	if h.state == Hero.GROUND: h.model.play("pickup", 0.12, 2.0, 0.5, true); h._state(Hero.BUSY); get_tree().create_timer(0.45).timeout.connect(func(): if h.state == Hero.BUSY: h._state(Hero.GROUND))
	if FOOD.has(what): G.st.food += 1; G.hud.feed("food", "%s → 약과 1개" % FOOD[what], Color("ffdf9e"))
	G.note.emit("pick", what)
