extends Node
## dev: res://main.tscn -- shots=x uishots=<dir>   saves every tablet page and the front television as png
func _ready() -> void:
	var M = get_parent(); M.begin("busan", 10.5, 290, 0, -75.0, true); var U = M.ui
	for p in ["home", "setup", "trip", "options", "quit", "arrived"]:
		if p == "trip": M.trip.t = 5400.0; M.trip.update(0.0); M.save_trip()
		U.show_page(p); U.page = p; U.dirty(); await get_tree().process_frame; U.dirty(); await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw
		U.vp.get_texture().get_image().save_png(M.dev.uishots + "/ui_%s.png" % p)
	U.tv_refresh(); await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; U.tv.get_texture().get_image().save_png(M.dev.uishots + "/ui_tv.png"); get_tree().quit()
