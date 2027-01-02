extends "res://dev/bot.gd"
# the rules of the second land.   only=where,lava,dive,raft,wind,pics   at="x,z;x,z" for pics
func arg(k: String, d: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with(k + "="): return a.trim_prefix(k + "=")
	return d
func view(n: String, p: Vector3, to: Vector3, fov := 60.0) -> void:
	G.rig.free = true; G.rig.cam.global_position = p; G.rig.cam.look_at(to); await shot(n, Vector3.INF, fov); G.rig.free = false
func put(p: Vector3, yaw := 0.0) -> void: G.hero.teleport(p, yaw); G.rig.snap_to(p, yaw)
func rim(x: float, z: float) -> float:
	for r in range(1, 30): for i in 12: var a := i * TAU / 12.0; if G.world.height(x + cos(a) * r, z + sin(a) * r) < -900.0: return float(r)
	return 30.0
func run() -> void:
	var l := arg("only", "where,lava,dive,raft,wind").split(","); G.main.calm = 9999.0; var t := Roster.ORDER.duplicate(); t.erase("danhwi"); t.append("yeoul"); G.hero.set_team(t); G.st.lvl = 12; G.hero.revive_all(); await wait(0.5)
	for k in l: await call("do_" + k)

func do_where() -> void:
	var w := G.world; var pl: Places = G.main.places; var odd := 0
	for c in pl.chests:
		var p := c.global_position; var g := w.height(p.x, p.z); var n := w.normal(p.x, p.z).y; var wa := w.water(p.x, p.z); var bits := ""
		if p.y - g > 0.6 and G.hero.ray(p + Vector3(0, 0.3, 0), p - Vector3(0, 0.25, 0)).is_empty(): bits += " above ground %.1f" % (p.y - g)
		if n < 0.80 and p.y - g < 0.6: bits += " steep %.2f" % n
		if wa > p.y + 0.1: bits += " under water"
		if rim(p.x, p.z) < 4.0 and p.y - g < 0.6: bits += " at the rim"
		var q := G.hero.ray(p + Vector3(0, 0.5, 0), p + Vector3(0, 0.5, 0) + Vector3(sin(c.rotation.y), 0, cos(c.rotation.y)) * 1.3)
		if not q.is_empty(): bits += " front blocked"
		if bits != "": odd += 1; print("chest ", c.id, " ", p.snapped(Vector3.ONE * 0.1), bits)
	for s: Seed in Seed.all:
		var p := s.global_position; var q := PhysicsShapeQueryParameters3D.new(); var b := SphereShape3D.new(); b.radius = 0.25; q.shape = b; q.transform.origin = p; q.collision_mask = 1; var g := w.height(p.x, p.z)
		if get_viewport().world_3d.direct_space_state.intersect_shape(q).size() or p.y < g: odd += 1; print("seed ", s.id, " inside something ", p.snapped(Vector3.ONE * 0.1), " ground ", snappedf(g, 0.1))
	for c in pl.camps:
		var p := c.pos; if w.water(p.x, p.z) > p.y or w.normal(p.x, p.z).y < 0.75 or p.y < -900.0: odd += 1; print("camp ", p, " normal ", w.normal(p.x, p.z).y)
	for n in pl.npcs: var p := n.global_position; if absf(p.y - w.height(p.x, p.z)) > 0.5: print("person ", n.key, " ", p.snapped(Vector3.ONE * 0.1), " ground ", snappedf(w.height(p.x, p.z), 0.1))
	for p in pl.picks:
		var q := p.global_position; if absf(q.y - w.height(q.x, q.z)) > 0.5 or w.normal(q.x, q.z).y < 0.75: odd += 1; print("pick ", p.what, " ", q.snapped(Vector3.ONE * 0.1), " ground ", snappedf(w.height(q.x, q.z), 0.1))
	for r in pl.races: print("race ", r.d.id, " start ", r.start.snapped(Vector3.ONE * 0.1), " rings ", r.rings.map(func(v): return v.snapped(Vector3.ONE * 0.1)))
	for d in pl.dives: if w.water(d.position.x, d.position.z) < 0 or d.deep < 2.0: odd += 1; print("dive ", d.id, " ", d.position, " deep ", d.deep)
	check("everything stands well", odd == 0, "%d odd, %d chests %d seeds %d camps %d picks %d dives" % [odd, pl.chests.size(), Seed.all.size(), pl.camps.size(), pl.picks.size(), pl.dives.size()])

func do_lava() -> void:
	var h := G.hero; var la: Lava = G.main.places.lava; h._swap = 0.0; h.swap("yeoul", true); var m := Vector3(66.6, 0, -24.0); var q := la.near(m.x, m.z); print("stream ", q, " bank ", G.world.height(58, -24), " ", G.world.height(75, -22))
	var side := Vector3(-1, 0, 0); var p: Vector3 = q[0] + side * (q[2] + 4.0); p.y = Props.top(p.x, p.z, q[0].y + 8.0); put(p, -PI * 0.5); await wait(0.6); print("stands ", st()); var hp: float = h.hp[h.cur]; var hurt := 0
	if out != "": await view("lava0", p + Vector3(-4, 3.0, 5), q[0], 62.0)
	mv = Vector2(0, 1); face_dir(Vector3(1, 0, 0)); var t := 0.0; var far := 0.0
	while t < 3.2: await frame(); t += get_process_delta_time(); far = maxf(far, h.global_position.x - p.x); if h.hp[h.cur] < hp - 1.0: hurt += 1; hp = h.hp[h.cur]; print("  burnt at ", st(), " hp ", hp); mv = Vector2.ZERO
	mv = Vector2.ZERO; check("fire burns and throws back", hurt > 0 and h.state == Hero.GROUND and h.global_position.y > q[0].y + 0.5, "%d times, now %s" % [hurt, st()])
	await wait(1.0); put(p, -PI * 0.5); h.revive_all(); await wait(0.4); h.face = -PI * 0.5; h._pose(); G.rig.yaw = -PI * 0.5; h.cd[h.cur] = 0.0; mv = Vector2(0, 1); btn["skill"] = true; await wait(1.3); btn["skill"] = false; mv = Vector2.ZERO; print("dived to ", st()); await wait(1.2); check("water makes a crust and carries her over", la.crusts.size() > 0 and h.global_position.x > q[0].x + 2.5 and h.state == Hero.GROUND, "%d crusts, %s" % [la.crusts.size(), st()])
	if out != "": await view("lava1", p + Vector3(-3, 3.5, 5), q[0], 62.0)
	for k in 4: la.cool(q[0] + side * (1.5 - k), 3.0)
	await wait(0.8); print("crusts ", la.crusts.size()); hp = h.hp[h.cur]
	if la.crusts.size():
		var c: Lava.Crust = la.crusts[0]; put(Vector3(c.position.x, c.top + 0.1, c.position.z), 0.0); await wait(1.5); check("one can stand on it", h.state == Hero.GROUND and h.hp[h.cur] >= hp, st())
		if out != "": await view("lava2", h.global_position + Vector3(-4, 2.6, 5), h.chest(), 60.0)
		await wait(Lava.HOLD + 1.0); check("it crumbles", la.crusts.is_empty() and h.hp[h.cur] < hp, "%d left, hp %.0f of %.0f, %s" % [la.crusts.size(), h.hp[h.cur], hp, st()])
	h.revive_all()

func do_dive() -> void:
	var h := G.hero; var pl: Places = G.main.places; var d := pl.dives[0]; var n: int = G.st.pearls.size(); h._swap = 0.0; h.swap("yeoul", true); put(d.global_position + Vector3(1.2, -1.26, 0.6), 0.8); await wait(0.8); print(st(), " item ", h.item)
	if out != "": await view("dive0", d.global_position + Vector3(3.2, 1.6, 3.0), d.global_position, 60.0)
	await tap("act"); var k := 0
	for t_: float in ([0.5, 0.6, 0.7, 0.6, 0.6, 0.5] if out != "" else [3.5]):
		await wait(t_)
		if out != "": await view("dive%d" % (k + 1), d.global_position + Vector3(3.2, 0.9, 3.0), d.global_position + Vector3(0, -0.5, 0), 62.0)
		k += 1
	await wait(1.5); check("a pearl from the bed of the sea", G.st.pearls.size() == n + 1 and h.state == Hero.SWIM, "%d pearls, %s" % [G.st.pearls.size(), st()])
	var bad_ := []
	for q in pl.dives: put(q.global_position + Vector3(1.0, -1.26, 0.3), 0.0); await wait(0.5); if h.item != q: bad_.append([q.id, st(), q.deep])
	bad_ = bad_.filter(func(x): return x[0] != 0); check("every place can be dived", bad_.is_empty(), bad_)

func do_raft() -> void:
	var h := G.hero; var r: Raft = G.main.places.raft; for i in 2: print("shore ", i, " ", r.shore(i))
	for i in 2:
		put(r.shore(i), 0.0); await wait(0.6); check("raft in reach", h.item == r, h.item.label if h.item else "nothing"); await tap("act"); var t := 0.0; var k := 0
		while t < 24.0 and r.going: await frame(); t += get_process_delta_time(); if out != "" and i == 0 and t > 2.0 + k * 3.0 and k < 3: await view("raft%d" % k, h.global_position + Vector3(-4, 2.4, 6), h.chest(), 62.0); k += 1
		await wait(0.5); check("crossed the sea", h.state == Hero.GROUND and h.global_position.distance_to(r.shore(1 - i)) < 2.0, "%.1f s %s" % [t, st()])

func do_wind() -> void:
	var h := G.hero; var pl: Places = G.main.places; pl.gate.show_on(true); var i := 0
	for w: Wind in pl.winds:
		put(w.global_position + Vector3(0, 1.5, 0), 0.0); h._state(Hero.AIR); h.velocity.y = 4.0; await wait(0.1); await tap("jump"); var t := 0.0; var top := 0.0
		while t < 9.0: await frame(); t += get_process_delta_time(); top = maxf(top, h.global_position.y); h.stam = 100.0; h.global_position.x = lerpf(h.global_position.x, w.global_position.x, 0.3); h.global_position.z = lerpf(h.global_position.z, w.global_position.z, 0.3)
		check("wind %d carries" % i, top > w.global_position.y + w.h * 0.72, "from %.0f to %.0f of %.0f  %s" % [w.global_position.y, top, w.global_position.y + w.h, st()]); i += 1

func do_pics() -> void:
	G.hud.visible = false; var i := 0
	for q in arg("at", "-100,44").split(";"):
		var a := q.split_floats(","); G.world.set_hour(a[6] if a.size() > 6 else 10.0); var g := func(x: float, z: float) -> float: var y := G.world.height(x, z); return y if y > -900.0 else 20.0
		put(Vector3(a[0], g.call(a[0], a[2]), a[2])); await wait(1.2); await view("p%d" % i, Vector3(a[0], g.call(a[0], a[2]) + a[1], a[2]), Vector3(a[3], g.call(a[3], a[5]) + a[4], a[5]), a[7] if a.size() > 7 else 62.0); i += 1
