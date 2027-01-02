extends "res://dev/bot.gd"
# pictures of places in any land while the game runs: flames, lamps and people as the player meets them.   play=free land=l1 see="px,+y,pz,tx,+y,tz[,hour[,fov]];…" [hud=1]
func run() -> void:
	await wait(1.5); G.main.calm = 9999.0; G.hud.visible = "hud=1" in OS.get_cmdline_user_args(); var i := 0; var gr := func(x: float, z: float) -> Vector3: return Vector3(x, G.world.height(x, z), z)
	for a in OS.get_cmdline_user_args():
		if not a.begins_with("see="): continue
		for w in a.trim_prefix("see=").split(";"):
			var q := w.split_floats(","); var p: Vector3 = gr.call(q[0], q[2]); var to: Vector3 = gr.call(q[3], q[5]); G.world.set_hour(q[6] if q.size() > 6 else 10.0); var d := ((p - to) * Vector3(1, 0, 1)).normalized(); var hp: Vector3 = gr.call(p.x + d.x * 3.0, p.z + d.z * 3.0)
			G.hero.teleport(hp, 0.0); G.rig.snap_to(hp, 0.0); await wait(1.0); G.rig.free = true; G.rig.cam.global_position = p + Vector3(0, q[1], 0); G.rig.cam.look_at(to + Vector3(0, q[4], 0)); await wait(0.4); await shot("v%02d" % i, Vector3.INF, q[7] if q.size() > 7 else 62.0); G.rig.free = false; i += 1
	check("pictures", i > 0)
