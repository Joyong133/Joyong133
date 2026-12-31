extends "res://dev/bot.gd"
# time every part of a frame needs on the processor (nothing is drawn): -- bot=bot_cost
func t_(n: String, f: Callable, k := 60) -> float:
	var a := Time.get_ticks_usec()
	for i in k: f.call()
	var u := float(Time.get_ticks_usec() - a) / k; print("   %-26s %6.0f us" % [n, u]); return u
func place(name_: String, p: Vector3, foes := 0) -> void:
	var h := G.hero; h.teleport(at(p.x, p.z), 0.0); G.rig.snap_to(h.global_position, 0.0); await wait(1.5)
	for i in foes: var a := i * TAU / foes; Foe.spawn(["goblin", "goblin", "boar", "shade", "goblin"][i % 5], i % 5, 3, at(p.x + cos(a) * 5.0, p.z + sin(a) * 5.0), a)
	if foes > 0: G.main.calm = 0.0; await wait(1.0)
	var s := 0.0; var ph := 0.0; var n := 240; var w := Time.get_ticks_usec()
	for i in n:
		if foes > 0: btn["atk"] = i % 12 < 4; mv = Vector2(0, 0.3)
		await frame(); s += Performance.get_monitor(Performance.TIME_PROCESS); ph += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)
	btn["atk"] = false; mv = Vector2.ZERO
	print("== %s   process %.2f ms  physics %.2f ms  wall %.2f ms per frame   foes %d  nodes %d" % [name_, s / n * 1000.0, ph / n * 1000.0, float(Time.get_ticks_usec() - w) / n / 1000.0, G.foes.size(), Performance.get_monitor(Performance.OBJECT_NODE_COUNT)])
	var hd := G.rig.head(); var fw := G.rig.fwd()
	t_("hero.tick", func(): h.tick(0.0)); t_("rig.follow", func(): G.rig.follow(h, 0.0)); t_("places.tick", func(): G.main.places.tick(0.0)); t_("world.tick", func(): G.world.tick(0.0, hd, fw, h.global_position)); t_("hud.tick", func(): G.hud.tick(0.0)); t_("wheel.tick", func(): G.main.wheel.tick(0.0)); t_("menu.tick", func(): G.main.menu.tick(0.0))
	t_("trees.refresh", func(): G.world.trees.refresh(hd, fw), 10); t_("grass.follow", func(): G.world.grass.follow(hd), 10)
	var base := await span("everything", 200)
	G.main.set_process(false); var a1 := await span("without scripts", 200); G.main.set_process(true)
	var pl := []; for q: AnimationPlayer in G.main.find_children("*", "AnimationPlayer", true, false): if q.is_playing(): pl.append(q); q.active = false
	var a2 := await span("without animations", 200); for q in pl: q.active = true
	PhysicsServer3D.set_active(false); var a3 := await span("without physics", 200); PhysicsServer3D.set_active(true)
	print("   -> scripts %.2f  animations %.2f  physics %.2f ms" % [base - a1, base - a2, base - a3])
	var by := {}
	for c in G.main.places.get_children(): var k: String = c.get_script().get_global_name() if c.get_script() else c.get_class(); by[k] = by.get(k, 0) + 1
	print("   places holds ", by)
	if not G.foes.is_empty(): t_("one foe.tick", func(): for f in G.foes: f.tick(0.0)); print("      (all %d foes)" % G.foes.size())
	var aps := G.main.find_children("*", "AnimationPlayer", true, false); var live := 0
	for q: AnimationPlayer in aps: if q.is_playing() and q.active: live += 1
	t_("hero animation", func(): h.model.ap.advance(0.0)); print("      animation players %d, playing %d" % [aps.size(), live])
	for f in G.foes.duplicate(): f.queue_free()
	G.foes.clear(); G.main.calm = 9999.0; await wait(0.3)
func span(n: String, k: int) -> float:
	await frame(); var a := Time.get_ticks_usec()
	for i in k: await frame()
	var u := float(Time.get_ticks_usec() - a) / k / 1000.0; print("   %-26s %6.2f ms per frame" % [n, u]); return u
func run() -> void:
	G.main.calm = 9999.0
	await place("plaza", Vector3(2, 0, 8)); await place("ginkgo", Vector3(-56, 0, 46)); await place("maple", Vector3(0, 0, 196)); await place("fight with five", Vector3(-118, 0, 84), 5)
	check("measured", true)
