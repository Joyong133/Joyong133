extends "res://dev/bot.gd"
# inside a real or simulated OpenXR session: what is tracked, which session state, does recentring work
func run() -> void:
	RenderingServer.render_loop_enabled = true; var x := XRServer.find_interface("OpenXR") as OpenXRInterface; var r := G.rig
	for s in ["session_begun", "session_focussed", "session_visible", "session_synchronized", "session_stopping", "pose_recentered"]: x.connect(s, func(): print("   signal ", s))
	print("space ", x.xr_play_area_mode, "  rates ", x.get_available_display_refresh_rates(), "  rate ", x.display_refresh_rate, "  target ", x.get_render_target_size(), "  foveation ", x.foveation_level, " ", x.foveation_dynamic, " supported ", x.is_foveation_supported())
	for i in 4:
		await wait(0.4); var hd := XRServer.get_tracker("head") as XRPositionalTracker; print("head ", r.cam.position, " tracked ", hd.get_pose("default").has_tracking_data if hd and hd.has_pose("default") else null, "   fps ", G.main.headset.fps, " away ", G.main.headset.away)
		for c: XRController3D in [r.left, r.right]: var t := XRServer.get_tracker(c.tracker) as XRPositionalTracker; print("   ", c.tracker, " active ", c.get_is_active(), " data ", c.get_has_tracking_data(), " pos ", c.position, "  profile ", t.profile if t else "-", "  poses aim=", t.has_pose("aim") if t else false, "  trigger ", c.get_float("trigger"), " grip ", c.get_float("grip"), " stick ", c.get_vector2("primary"))
	check("the head is tracked", r.cam.position.length() > 0.05, r.cam.position); check("both hands are tracked", r.left.get_has_tracking_data() and r.right.get_has_tracking_data())
	r.rumble("both", 0.5, 0.1); var h0 := r.head(); r.recenter(1.0); await wait(0.2); check("recentred", absf(wrapf(r.view_yaw() - 1.0, -PI, PI)) < 0.2, [r.view_yaw(), h0, r.head()])
	G.main.menu.toggle(true, 0); await wait(0.4); print("menu at ", G.main.menu.global_position, "  beam ", G.main.menu.beam.visible); G.main.menu.toggle(false); await wait(0.3); mv = Vector2(0, 1); await wait(1.0); mv = Vector2.ZERO; print(st())
