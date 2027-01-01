extends "res://dev/bot.gd"
# the first screen: -- bot=bot_title play=title [pics=title,title_lands,title_sure,title_opts,begin,wake]
func run() -> void:
	var pics := "title,title_lands,title_sure,title_opts,begin,wake"
	for a in OS.get_cmdline_user_args(): if a.begins_with("pics="): pics = a.trim_prefix("pics=")
	var t := G.main.title; await wait(2.0); draws = 4
	for q: Array in [["title", "main"], ["title_opts", "opts"], ["title_lands", "lands"], ["title_sure", "sure"]]:
		t.show_page(q[1]); await wait(0.5)
		if q[0] in pics.split(","): await _pic(q[0])
	check("title is up", t.on, "")
	t.bot_point = Vector2(985, 758); await wait(0.2); t.bot_press = true; await wait(0.15); t.bot_press = false; var s := 0.0
	while not G.main.playing and s < 20.0: await frame(); s += get_process_delta_time()
	check("pressing the button starts a game", G.main.playing, "%.1f" % s); await wait(3.0)
	if "begin" in pics: await _pic("begin")
	await wait(12.0)
	if "wake" in pics: await _pic("wake")
func _pic(n: String) -> void:
	if out == "": return
	RenderingServer.render_loop_enabled = true; get_viewport().disable_3d = true
	for i in 3: await frame()
	get_viewport().disable_3d = false; await frame()
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, n]); print("shot ", n, "  at ", Time.get_ticks_msec() / 1000.0, " s"); RenderingServer.render_loop_enabled = false
