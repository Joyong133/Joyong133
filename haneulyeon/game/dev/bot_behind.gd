extends "res://dev/bot.gd"
# the hero close to a hut, the hut between him and the viewer: does the eye come nearer?   play=free land=l1 camp=0
func run() -> void:
	var h := G.hero; var n := 0; G.main.calm = 9999.0; G.world.set_hour(10.0)
	for a in OS.get_cmdline_user_args(): if a.begins_with("camp="): n = int(a.trim_prefix("camp="))
	var c: Vector3 = G.main.places.camps[n].pos; var k := 0; var q := PhysicsRayQueryParameters3D.new(); q.collision_mask = 1
	for i in 24:
		# walk in from outside until something tall is met
		var a := i * TAU / 24.0; var d := Vector3(sin(a), 0, cos(a)); var o := c + d * 12.0; q.from = o + Vector3(0, 1.45, 0); q.to = c + Vector3(0, 1.45, 0); var r: Dictionary = h.get_world_3d().direct_space_state.intersect_ray(q)
		if r.is_empty() or r.position.distance_to(c) < 5.5: continue
		var p: Vector3 = r.position + d * 0.7; p.y = G.world.height(p.x, p.z); h.teleport(p, atan2(-d.x, -d.z)); G.rig.snap_to(p, atan2(-d.x, -d.z)); await wait(0.5)
		k += 1; G.rig.yaw = atan2(-d.x, -d.z); await wait(0.8); print("   %d  dist %.2f of %.2f" % [k, G.rig._dist, G.rig.dist]); await shot("b%02d" % k)
		if k >= 8: break
