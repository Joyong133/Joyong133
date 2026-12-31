extends "res://dev/bot.gd"
# the first screen: -- bot=bot_title play=title
func run() -> void:
	await wait(3.0); var c := G.rig.cam; draws = 4
	await _pic("title"); G.main.title._sure = true; G.main.title._build(); await wait(0.4); await _pic("title_sure"); check("title is up", G.main.title.on, "")
	G.main.title.bot_point = Vector2(450, 180); await wait(0.2); G.main.title.bot_press = true; await wait(0.15); G.main.title.bot_press = false; var t := 0.0
	while not G.main.playing and t < 20.0: await frame(); t += get_process_delta_time()
	check("pressing the button starts a game", G.main.playing, "%.1f" % t); await wait(3.0); await _pic("begin"); await wait(12.0); await _pic("wake")
func _pic(n: String) -> void:
	if out == "": return
	RenderingServer.render_loop_enabled = true; get_viewport().disable_3d = true
	for i in 3: await frame()
	get_viewport().disable_3d = false; await frame()
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, n]); print("shot ", n, "  at ", Time.get_ticks_msec() / 1000.0, " s"); RenderingServer.render_loop_enabled = false
