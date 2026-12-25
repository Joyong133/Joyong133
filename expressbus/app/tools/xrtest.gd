extends Node
## dev: checks the headset path on a simulated runtime: session state, seat alignment, stereo projection, frame output
var M; var n := 0; var t0 := 0.0; var began := false
func _ready() -> void:
	M = get_parent(); M.begin("busan", 10.5, 290, 0, 1500.0, true); M.ui.show_page("trip")
func _process(dt: float) -> void:
	t0 += dt; n += 1
	if n < 14 or not M.ready_world or M.fade_v > 0.01:
		if n % 10 == 0: print("wait frame ", n, " pend ", M.pend, " fade ", M.fade_v)
		return
	set_process(false); var vp := get_viewport(); print("xr init ", M.xr and M.xr.is_initialized(), " use_xr ", vp.use_xr, " views ", M.xr.get_view_count(), " size ", M.xr.get_render_target_size(), " state ", M.xr.get_session_state(), " sitting ", M.sitting)
	print("head ", M.cam.global_position, " eye target ", M.bus.eye(), " forward ", -M.cam.global_basis.z, " trip t ", M.trip.t, " s ", M.trip.s, " paused ", M.paused); await RenderingServer.frame_post_draw
	var RI := RenderingServer; print("prims ", RI.get_rendering_info(RI.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " draws ", RI.get_rendering_info(RI.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)); print("XRREADY"); await get_tree().create_timer(12.0).timeout; get_tree().quit()
