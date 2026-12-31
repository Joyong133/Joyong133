extends "res://dev/bot.gd"
# the headset side without a headset: a pretended head turns, leans, walks off and is recentred
func off() -> float:
	## how many degrees beside the middle of the view the hero stands
	var d := G.hero.global_position - G.rig.head(); return rad_to_deg(wrapf(atan2(-d.x, -d.z) - G.rig.view_yaw(), -PI, PI))
func run() -> void:
	var h := G.hero; var r := G.rig; var c := r.cam; G.main.calm = 9999.0; G.vr = true; h.teleport(at(2, 22), 0.0); c.position = Vector3(0.1, 1.25, 0.05); c.rotation = Vector3(-0.1, 0.35, 0); r.recenter(0.0); await wait(0.3)
	check("recentred: hero in the middle", absf(off()) < 3.0, "%.1f deg, eyes %.2f m above the feet" % [off(), r.head().y - h.global_position.y])
	check("a seated viewer sees from the usual height", absf(r.head().y - h.global_position.y - 2.27) < 0.3, r.head().y - h.global_position.y)
	c.rotation.y += 0.3; await wait(2.0); check("a glance does not move the arm", absf(off()) > 12.0, off())
	c.rotation.y += 1.1; await wait(0.3); var a := off(); await wait(3.0); check("standing, the arm follows a turned body", absf(off()) < 6.0 and absf(a) > 50.0, "%.0f -> %.0f" % [a, off()])
	c.rotation.y -= 0.6; mv = Vector2(0, 1); await wait(0.1); a = off(); await wait(2.5); check("moving, it follows sooner", absf(off()) < 6.0 and absf(a) > 25.0, "%.0f -> %.0f" % [a, off()])
	var f := r.flat(); var v := h.velocity; v.y = 0; check("forward is where the eyes look", v.normalized().dot(f) > 0.95, v.normalized().dot(f)); mv = Vector2.ZERO; await wait(0.5)
	c.position += c.basis * Vector3(1.6, 0, 0); c.position.y = 1.25; await wait(0.5); var o := c.position - r._base; o.y = 0; check("walking off is let through, then pulled along", o.length() < 0.72 and o.length() > 0.5, o.length())
	r.stand(Vector3(0, 24, 30), Vector3(2, 21.5, 8)); await wait(0.2); var d := Vector3(2, 0, 8) - Vector3(0, 0, 30); check("a scene faces the stage", rad_to_deg(absf(wrapf(r.view_yaw() - atan2(-d.x, -d.z), -PI, PI))) < 1.0 and r.head().distance_to(Vector3(0, 24, 30)) < 0.05, r.head())
	c.rotation.y += 0.8; await wait(0.3); r.release(1.0); await wait(0.3); check("back from the scene the hero is in front", absf(off()) < 4.0 and absf(wrapf(r.view_yaw() - 1.0, -PI, PI)) < 0.05, "%.1f" % off())
	r.stand(Vector3(0, 24, 30), Vector3(2, 21.5, 8)); c.rotation.y -= 0.9; c.position += Vector3(0.3, 0.2, 0.1); r.recenter(); check("recentring inside a scene keeps the stage", rad_to_deg(absf(wrapf(r.view_yaw() - atan2(-d.x, -d.z), -PI, PI))) < 1.0 and r.head().distance_to(Vector3(0, 24, 30)) < 0.05, r.head()); r.release(0.0)
	G.opt.view = "first"; G.main.apply(); await wait(0.6); check("first person: eyes in the hero's head", Vector2(r.head().x - h.global_position.x, r.head().z - h.global_position.z).length() < 0.45 and absf(r.head().y - h.global_position.y - 1.5) < 0.3, r.head() - h.global_position)
	c.rotation.y += 1.2; await wait(1.0); check("first person: the body faces the view", absf(wrapf(h.face - r.view_yaw(), -PI, PI)) < 0.15, h.face); G.opt.view = "third"; G.main.apply(); await wait(0.3)
	# scenery gives way when frames run late
	var s := Headset.new(); s.name = "J"; s.set_process(false); G.main.add_child(s); G.main.headset = s; s.xr = null; var log_ := []
	for q in [[60, 0.02], [20, 0.0], [120, 0.25], [300, 0.0], [400, 0.30], [900, 0.0]]:
		for i in int(q[0] * 72): s._hold = maxf(s._hold - 1.0 / 72, 0.0); s.judge(1.0 / 36.0 if randf() < q[1] else 1.0 / 72.0)
		log_.append(s.ease)
	check("detail falls under load and comes back", log_[0] == 0 and log_[1] == 0 and log_[2] >= 2 and log_[3] == 0 and log_[4] >= 2 and log_[5] == 0, log_); print("   trees ", G.world.trees.quality, "  grass ", G.world.grass.density, "  lod ", get_viewport().mesh_lod_threshold)
	G.main.headset = null; s.queue_free(); G.vr = false
