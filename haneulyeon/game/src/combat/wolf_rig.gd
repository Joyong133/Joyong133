class_name WolfRig extends PawRig
## 서리늑대: lean and quick, head low when it stalks.
func build() -> void: load_model("wolf"); feel = true; quick = 1.3; param("glow_col", Color("7fe0ff"))

func _act(sp: float, _dt: float) -> void:
	if act == "" and pose == "" and anger > 0.0 and sp / sc < 4.0: _g[NECK].x -= 0.30 * anger; _g[HEAD].x += 0.20 * anger; _g[POS].y -= 0.04 * tall * anger; _g[TAIL].x -= 0.25 * anger
