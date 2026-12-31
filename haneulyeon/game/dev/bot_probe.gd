extends "res://dev/bot.gd"
# where walls push the camera in: walks a grid through the village and reports the shortest arms
func run() -> void:
	var h := G.hero; G.main.calm = 999.0; await wait(0.3); var bad_ := {}; var n := 0
	for z in range(-40, 60, 4): for x in range(-44, 46, 4):
		var p := at(x, z); if G.world.normal(x, z).y < 0.8: continue
		var q := PhysicsRayQueryParameters3D.create(p + Vector3(0, 6, 0), p - Vector3(0, 1, 0), 1); var r := G.world.get_world_3d().direct_space_state.intersect_ray(q)
		if r.is_empty() or absf(r.position.y - p.y) > 0.4: continue
		for i in 8:
			n += 1; G.rig.snap_to(p, i * TAU / 8.0)
			if G.rig._dist < 1.6:
				var o := G.rig.basis * Vector3(0, 0.1, 1); var rq := PhysicsRayQueryParameters3D.create(p + Vector3(0, 1.45, 0), p + Vector3(0, 1.45, 0) + G.rig.basis * Vector3(0, 0.62, 3.6), 1); var hh := G.world.get_world_3d().direct_space_state.intersect_ray(rq)
				var k := String(hh.collider.name) if not hh.is_empty() else "?"; bad_[k] = bad_.get(k, 0) + 1
				if x == 4 and z == 20: print("at 4,20 dir ", i, " ", k, " ", hh.position)
	print("tried ", n, " short ", bad_)
