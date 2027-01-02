extends "res://dev/bot_tale3.gd"
# pictures of places in the third land at some step of the tale.   play=new land=l3 from=main:31 see="px,+y,pz,tx,+y,tz[,hour[,fov]];…" [hud=1]
func run() -> void:
	await wait(1.5); G.main.calm = 9999.0; G.hud.visible = "hud=1" in OS.get_cmdline_user_args(); var i := 0
	for a in OS.get_cmdline_user_args():
		if not a.begins_with("see="): continue
		for w in a.trim_prefix("see=").split(";"):
			var q := w.split_floats(","); var p := at(q[0], q[2]); var to := at(q[3], q[5]); G.world.set_hour(q[6] if q.size() > 6 else 10.0); var d := (p - to) * Vector3(1, 0, 1); var hp := at(p.x + d.normalized().x * 3.0, p.z + d.normalized().z * 3.0)
			G.hero.teleport(hp, 0.0); G.rig.snap_to(hp, 0.0); await wait(1.0); G.rig.free = true; G.rig.cam.global_position = p + Vector3(0, q[1], 0); G.rig.cam.look_at(to + Vector3(0, q[4], 0)); await wait(0.4); await shot("v%02d" % i, Vector3.INF, q[7] if q.size() > 7 else 62.0); G.rig.free = false; i += 1
		if "near=1" in OS.get_cmdline_user_args():
			for n: GeometryInstance3D in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
				if n.is_visible_in_tree() and n.global_position.distance_to(at(-6, -163)) < 9.0: print("   ", n.get_path(), " ", n.global_position.snapped(Vector3.ONE * 0.1), " ", n.get_aabb().size.snapped(Vector3.ONE * 0.1))
	check("pictures", i > 0)
