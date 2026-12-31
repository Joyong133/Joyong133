extends "res://dev/bot.gd"
# flies every kite race with a plain autopilot: straight at the next ring, nothing clever
func run() -> void:
	var h := G.hero; G.main.calm = 9999.0; G.st.flags.race_open = true
	for r: Race in G.main.places.races:
		var ok_ := false
		for tries in 2:
			h.teleport(r.start + Vector3(0.6, 0.3, 0.6), 0.0); G.rig.snap_to(h.global_position, 0.0); await wait(0.6); check("%s can start" % r.d.id, r.ready_for(h) or tries > 0, st()); var coin: int = G.st.coin; r.use(h); await wait(0.1); var t := 0.0; var low := 1e9
			while r.run and t < 60.0:
				var g := r.goal(); var d := g - h.global_position; look_to(d, get_process_delta_time(), 5.0); mv = toward(d); btn["jump"] = false
				if h.state == Hero.GROUND and t > 0.2: btn["jump"] = fmod(t, 0.4) < 0.08
				elif h.state == Hero.AIR and h.velocity.y < 1.0: btn["jump"] = fmod(t, 0.2) < 0.08
				if h.state == Hero.GLIDE and Vector2(d.x, d.z).length() < 6.0: low = minf(low, h.chest().y - g.y)
				await frame(); t += get_process_delta_time()
			btn["jump"] = false; mv = Vector2.ZERO; ok_ = G.st.coin > coin; print("   ", r.d.id, " rings ", r.i, "/", r.rings.size(), " time %.1f of %.0f  lowest against ring %.1f" % [t, r.d.sec, low]); await wait(1.0)
			if ok_: break
		check("race " + String(r.d.id), ok_, st())
