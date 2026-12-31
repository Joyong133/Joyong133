extends "res://dev/bot.gd"
# what both eyes see:  -- bot=bot_eyes stereo=1 out=<dir> [only=plain,fight,talk,menu,wheel,glide,first,night,turn]
var only := []
func run() -> void:
	for a in OS.get_cmdline_user_args(): if a.begins_with("only="): only = Array(a.trim_prefix("only=").split(","))
	G.main.calm = 9999.0; var h := G.hero; h.set_team(Roster.ORDER); print("views ", XRServer.primary_interface.get_view_count(), "  size ", XRServer.primary_interface.get_render_target_size(), "  head ", G.rig.cam.position); await wait(0.5)
	if w("plain"): await shot("plain")
	if w("turn"):
		# the viewer turns the body: 70 degrees to the left on a swivel chair, then runs on
		G.rig.cam.rotation.y = 1.2; await wait(0.2); print("   hero sits %.0f degrees off before" % off()); await wait(3.0); print("   and %.0f after standing" % off()); await shot("turned"); G.rig.cam.rotation.y = 1.75; mv = Vector2(0, 1); await wait(3.0); mv = Vector2.ZERO; print("   and %.0f after running with another 30 degrees" % off()); check("the arm follows the body", absf(off()) < 12.0, off()); G.rig.cam.rotation.y = 0.0; await wait(3.0)
	if w("fight"):
		h.teleport(at(-20, 80), 0.0); G.rig.snap_to(h.global_position, 0.0); await wait(0.6)
		for i in 4: Foe.spawn(["goblin", "goblin", "mask", "general"][i], i, 3, at(-24 + i * 2.6, 75.5 - (i % 2)), PI)
		G.main.calm = 0.0; await wait(1.6); btn["atk"] = true; await wait(0.12); btn["atk"] = false; await wait(0.22); await shot("fight"); h.energy[h.cur] = 100.0; btn["burst"] = true; await wait(0.1); btn["burst"] = false; await wait(1.1); await shot("burst"); G.main.calm = 9999.0
		for f in G.foes.duplicate(): f.queue_free()
		G.foes.clear(); await wait(2.0)
	if w("wheel"): btn["wheel"] = true; await wait(0.1); mv = Vector2(0.9, 0.4); await wait(0.1); await shot("wheel"); btn["wheel"] = false; mv = Vector2.ZERO; await wait(0.3)
	if w("menu"): draws = 4; G.main.menu.toggle(true, 0); await wait(0.6); await shot("menu"); G.main.menu.toggle(true, 4); G.main.menu.show_tab(4); await wait(0.6); await shot("options"); G.main.menu.toggle(false); await wait(0.4); draws = 1
	if w("glide"): h.teleport(Vector3(-96, 124, -140), 0.0); G.rig.snap_to(h.global_position, PI); await wait(0.1); h.global_position.y += 3.0; h._state(Hero.AIR); h.velocity.y = -4.0; await wait(0.1); await tap("jump"); mv = Vector2(0, 1); await wait(2.5); await shot("glide"); mv = Vector2.ZERO
	if w("first"):
		h.teleport(at(-10, 10), 0.0); G.rig.snap_to(h.global_position, -PI / 2); G.opt.view = "first"; G.main.apply(); await wait(1.0)
		for i in 3: btn["atk"] = true; await wait(0.08); btn["atk"] = false; await wait([0.06, 0.16, 0.26][i]); await shot("first%d" % i); await wait(0.45)
		mv = Vector2(0, 1); await wait(1.0); await shot("first3"); mv = Vector2.ZERO; G.opt.view = "third"; G.main.apply()
	if w("night"): h.teleport(at(-8, 4), 0.0); G.rig.snap_to(h.global_position, -PI / 2); G.world.set_hour(22.0); await wait(1.0); await shot("night")
func w(n: String) -> bool: return only.is_empty() or n in only
func off() -> float:
	var d := G.hero.global_position - G.rig.head(); return rad_to_deg(wrapf(atan2(-d.x, -d.z) - G.rig.view_yaw(), -PI, PI))
func shot(n: String, _side := Vector3.INF, _fov := 0.0) -> void:
	G.world.trees.refresh(G.rig.head(), G.rig.fwd()); G.world.grass.follow(G.rig.head()); get_tree().paused = true; RenderingServer.render_loop_enabled = true
	for i in 2 + draws: await RenderingServer.frame_post_draw
	OS.execute("import", ["-window", "root", "-crop", "%dx%d+%d+%d" % [get_window().size.x, get_window().size.y, get_window().position.x, get_window().position.y], "+repage", "%s/%s.png" % [out, n]]); print("%5.1fs shot %s   draws %d" % [Time.get_ticks_msec() / 1000.0, n, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)]); RenderingServer.render_loop_enabled = false; get_tree().paused = false
