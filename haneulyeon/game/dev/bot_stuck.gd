extends "res://dev/bot.gd"
# can the hero leave a place? pushes the stick in eight directions.   play=free land=l3 at=x,y,z
func run() -> void:
	var a := PackedFloat64Array()
	for q in OS.get_cmdline_user_args(): if q.begins_with("at="): a = q.trim_prefix("at=").split_floats(",")
	G.main.calm = 60.0; var h := G.hero; var free_ := 0
	for i in 8:
		h.teleport(Vector3(a[0], a[1], a[2]), 0.0); await wait(0.4); var o := h.global_position; var v := Vector3(cos(i * TAU / 8.0), 0, sin(i * TAU / 8.0)); var t := 0.0; var s := ""
		while t < 1.5: look_to(v, 0.03); mv = toward(v); await frame(); t += 1.0 / 36.0; if fmod(t, 0.3) < 0.03: s += " %.1f/%d%s" % [Vector3(h.velocity.x, 0, h.velocity.z).length(), h.state, "w" if h.is_on_wall() else ""]
		mv = Vector2.ZERO; var d := h.global_position - o; print("dir %d %s moved %.1f up %.1f  %s  ground there %.1f" % [i * 45, str(v.snapped(Vector3.ONE * 0.1)), Vector2(d.x, d.z).length(), d.y, s, G.world.height(o.x + v.x * 2.0, o.z + v.z * 2.0) - o.y]); free_ += int(Vector2(d.x, d.z).length() > 1.0)
	check("free", free_ > 4, "%d of 8" % free_)
