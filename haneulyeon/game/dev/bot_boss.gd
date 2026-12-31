extends "res://dev/bot.gd"
# mode=pics: force every phase once and take pictures.  mode=still: a hero who only stands there.  mode=lazy: one who never dodges.  default: a full fight without pictures
func run() -> void:
	var pics := "mode=pics" in OS.get_cmdline_user_args()
	var h := G.hero; var a: Array = G.world.marks.spot.altar; var c := Vector3(a[0], a[1], a[2]); var lvl := 9; var won := [false]
	h.set_team(Roster.ORDER); G.st.lvl = lvl; h.revive_all(); h.teleport(c + Vector3(0, 0.1, 10), 0.0); G.rig.snap_to(h.global_position, 0.0); G.main.calm = 0.0
	await wait(0.4); print(st())
	if pics: await shot("b0")
	var b: Imugi = Foe.spawn("imugi", 4, lvl, c, 0.0); b.done = func(): won[0] = true
	await wait(2.2)
	if pics:
		await shot("b1"); await wait(3.4); await shot("b2"); b.phase = Imugi.ROAM; b.t = 0.0
		for q in [[Imugi.ROAM, 1.4], [Imugi.REAR, 0.7], [Imugi.LUNGE, 0.3], [Imugi.TIRED, 2.0], [Imugi.BREATH, 2.0], [Imugi.RAINY, 1.8], [Imugi.SLAM, 0.45], [Imugi.TIRED, 1.6]]:
			if q[0] == Imugi.SLAM: b.pos = h.global_position + Vector3(3, 12, 3); b.goal = h.global_position + Vector3(2, 0, -5)
			if q[0] == Imugi.LUNGE: b.goal = h.global_position
			b._go2(q[0]); var t0 := 0.0; h.hp[h.cur] = h.max_hp()
			while t0 < q[1]: look_to(b.pos - h.global_position, get_process_delta_time()); await frame(); t0 += get_process_delta_time()
			await shot("b_%s%d" % [["come", "roam", "rear", "lunge", "breath", "rainy", "climb", "slam", "tired"][q[0]], int(q[1] * 10)])
		b.hp = 1.0; b._beaten(); await wait(1.6)
	if "mode=still" in OS.get_cmdline_user_args():
		var lost := {}; h.hurt_by.connect(func(d): lost[b.phase] = lost.get(b.phase, []) + [int(d)]); var s0 := 0.0; var at0 := {}
		while s0 < 90.0:
			s0 += get_process_delta_time(); at0[b.phase] = at0.get(b.phase, 0.0) + get_process_delta_time()
			if h.state != Hero.DEAD and h.hp[h.cur] < h.max_hp() * 0.4: print("%5.1f  low hp, healed" % s0); h.hp[h.cur] = h.max_hp()
			await frame()
		print("hits by phase ", lost, "\ntime by phase ", at0); check("a hero who stands still gets hurt", lost.size() > 1, "max hp %d" % h.max_hp()); return
	var lazy := "mode=lazy" in OS.get_cmdline_user_args()
	var t := 0.0; var dodge := 0.0; var bt := 0.0; var tr := 0.0; var downs := 0; var sw := 6.0; var phases := {}; var low := 1.0
	while t < 230.0 and not won[0]:
		var dt := get_process_delta_time(); t += dt; dodge -= dt; bt -= dt; tr += dt; sw -= dt; low = minf(low, h.hp[h.cur] / h.max_hp())
		if h.state == Hero.DEAD: downs += 1; await wait(2.2)
		if tr > 12.0: tr = 0.0; print("%4.0f %s %s hp%.0f%% boss %.0f/%.0f ph%d st%d y%.1f" % [t, h.cur, st(), 100.0 * h.hp[h.cur] / h.max_hp(), b.hp, b.hp_max, b.phase, b.stage, b.pos.y - c.y])
		phases[b.phase] = phases.get(b.phase, 0.0) + dt
		var e := h.target; var tgt: Vector3 = e.global_position if e else Vector3(b.pos.x, c.y, b.pos.z); var d := tgt - h.global_position; d.y = 0; var L := d.length(); look_to(b.pos - h.global_position, dt)
		var danger: bool = (b.phase == Imugi.LUNGE and b.t < 0.3) or (b.phase == Imugi.SLAM) or (b.phase == Imugi.CLIMBUP and b.t > 1.2) or (b.phase == Imugi.BREATH and b.t > 1.1 and b._aim.distance_to(h.global_position) < 9.0 and fmod(b.t, 0.8) < 0.1)
		var ranged := h.cur in ["seolha", "mujin"]; var far := 9.0 if ranged else 2.4
		mv = toward(d) if L > far else Vector2.ZERO
		if danger and dodge < 0.0 and not lazy: dodge = 0.7; mv = toward(Vector3(-d.z, 0, d.x)); tap("dash")
		elif sw < 0.0:
			sw = 7.0; h._swap = 0.0; var o := h.team.filter(func(n): return n != h.cur and h.hp[n] > 0.0)
			if o.size(): h.swap(o.pick_random())
		if dodge > 0.35: pass
		elif h.hp[h.cur] < 0.35 * h.max_hp() and G.st.food > 0: tap("food")
		elif h.cd[h.cur] <= 0.0 and L < 5.0 and h.state == Hero.GROUND: tap("skill")
		elif h.energy[h.cur] >= h.info().cost and h.bcd[h.cur] <= 0.0 and L < 7.0 and h.state == Hero.GROUND: tap("burst")
		elif L < far + 1.5 and bt <= 0.0: bt = 0.22; tap("atk")
		await frame()
	if not pics: check("boss falls", won[0], "%.0fs, %d companions down, lowest hp %.0f%%, phases %s" % [t, downs, low * 100, str(phases)])
	mv = Vector2.ZERO; btn = {}
	if pics: await wait(2.0); await shot("b8"); b.gift(); await wait(2.2); await shot("b9"); b.ascend(); await wait(5.0); await shot("b10", Vector3(0, 1.5, 6.0), 75.0)
