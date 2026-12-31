extends "res://dev/bot.gd"
# scratch driver
func run() -> void:
	G.main.calm = 9999.0; var h := G.hero; var c := Vector3(92, 28, -236)
	print("ground ", G.world.height(92, -236), "  water ", G.world.water(92, -236), "  top ", Props.top(92.0, -236.0, 40.0))
	for i in 9:
		var p := c + Vector3((i % 3 - 1) * 1.2, 0, (i / 3 - 1) * 1.2); var sp := h.get_world_3d().direct_space_state; var q := PhysicsRayQueryParameters3D.create(p + Vector3(0, 8, 0), p + Vector3(0, -8, 0), 1); var r := sp.intersect_ray(q)
		print("  ray ", p, " -> ", r.get("position"), " n ", r.get("normal"), "  terrain ", G.world.height(p.x, p.z))
	for k in 6:
		var a := k * TAU / 6.0; var p := c + Vector3(sin(a), 0, cos(a)) * 6.0; p.y = Props.top(p.x, p.z, 45.0); h.teleport(p, 0.0); G.rig.snap_to(p, 0.0); await wait(0.5); var t := 0.0
		while t < 3.0:
			var d := c - h.global_position; d.y = 0; mv = toward(d) if d.length() > 0.5 else Vector2.ZERO; look_to(d, get_process_delta_time()); t += get_process_delta_time(); await frame()
		mv = Vector2.ZERO; await wait(0.3); print("from ", k, "  ", st(), " floor=", h.is_on_floor(), " wall=", h.is_on_wall())
		for s in 3:
			btn["jump"] = true; await wait(0.08); btn["jump"] = false; await wait(1.0); print("    jump ", s, "  ", st(), " floor=", h.is_on_floor(), " wall=", h.is_on_wall(), " ceil=", h.is_on_ceiling(), " wind=", Wind.at(h.global_position))
		for j in h.get_slide_collision_count(): var q := h.get_slide_collision(j); print("      hits ", q.get_collider().name if q.get_collider() else "?", " n ", q.get_normal(), " at ", q.get_position(), " depth ", q.get_depth())
		if h.state == Hero.GLIDE: h._state(Hero.AIR)
