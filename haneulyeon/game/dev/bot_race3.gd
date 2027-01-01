extends "res://dev/bot.gd"
# the three races of the third land with a plain autopilot: kite and sled.   play=free land=l3 [only=l3_sled]
func run() -> void:
	var h := G.hero; G.main.calm = 9999.0; G.st.flags.l3_clear = true; G.st.flags.l3_ended = true; G.st.quest.side.main = 99; var only := ""
	for a in OS.get_cmdline_user_args(): if a.begins_with("only="): only = a.trim_prefix("only=")
	for r: Race in G.main.places.races:
		if only != "" and r.d.id != only: continue
		var ok_ := false; var sled: bool = r.d.get("sled", false)
		for tries in 2:
			h.teleport(r.start + Vector3(0.6, 0.3, 0.6), 0.0); G.rig.snap_to(h.global_position, 0.0); await wait(0.6); check("%s can start" % r.d.id, r.ready_for(h) or tries > 0, st()); var coin: int = G.st.coin; r.use(h); await wait(0.1); var t := 0.0; var s := ""
			while r.run and t < 90.0:
				var g := r.goal(); var d := g - h.global_position; look_to(d, get_process_delta_time(), 5.0); mv = toward(d); btn["jump"] = false; btn["dash"] = false
				if sled: btn["dash"] = h.state != Hero.SLED
				elif h.state == Hero.GROUND and t > 0.2: btn["jump"] = fmod(t, 0.4) < 0.08
				elif h.state == Hero.AIR and h.velocity.y < 1.0: btn["jump"] = fmod(t, 0.2) < 0.08
				if "trace=1" in OS.get_cmdline_user_args() and fmod(t, 0.33) < get_process_delta_time(): print("      %.1f  ring %d  (%.1f, %.1f, %.1f) v %.1f  to go %.1f  off %.2f" % [t, r.i, h.global_position.x, h.global_position.y, h.global_position.z, h.velocity.length(), Vector2(d.x, d.z).length(), h.chest().y - g.y])
				await frame(); t += get_process_delta_time(); if fmod(t, 2.0) < get_process_delta_time(): s += " %d:%.0f/%s" % [r.i, Vector2(d.x, d.z).length(), ["gr", "air", "gl", "cl", "sw", "da", "at", "hu", "de", "ma", "bu", "sl"][h.state]]
			for k in btn: btn[k] = false
			mv = Vector2.ZERO; ok_ = G.st.coin > coin; print("   ", r.d.id, " rings ", r.i, "/", r.rings.size(), " time %.1f of %.0f " % [t, r.d.sec], s); await wait(1.0)
			if ok_: break
		check("race " + String(r.d.id), ok_, st())
