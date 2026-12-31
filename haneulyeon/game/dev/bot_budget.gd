extends "res://dev/bot.gd"
# what a frame costs, by group, at a few places.  run tiny: 320x180.  fight=1 adds a band of monsters
func run() -> void:
	var h := G.hero; h.set_team(Roster.ORDER); h.revive_all(); G.main.calm = 999.0; var fight := "fight=1" in OS.get_cmdline_user_args(); var q := 1
	for a in OS.get_cmdline_user_args(): if a.begins_with("quality="): G.opt.quality = int(a.trim_prefix("quality=")); G.main.apply()
	var only := PackedStringArray()
	for a in OS.get_cmdline_user_args(): if a.begins_with("at="): only = a.trim_prefix("at=").split(",")
	# detail levels as the headset would pick them: 1680 pixels across, 98 degrees
	var vp := get_viewport(); vp.mesh_lod_threshold = float(ProjectSettings.get_setting("rendering/mesh_lod/lod_change/threshold_pixels")) * vp.get_visible_rect().size.x / 1680.0 * (2.0 * tan(deg_to_rad(49.0))) / G.rig.cam.get_camera_projection().get_lod_multiplier()
	for a in OS.get_cmdline_user_args(): if a.begins_with("thr="): vp.mesh_lod_threshold *= float(a.trim_prefix("thr=")) / float(ProjectSettings.get_setting("rendering/mesh_lod/lod_change/threshold_pixels"))
	print("lod threshold ", vp.mesh_lod_threshold)
	for p: Array in [["plaza", Vector2(4, 20), 0.0], ["plaza s", Vector2(2, -6), PI], ["ginkgo", Vector2(-50, 40), -0.9], ["camp 0", Vector2(-108, 80), 2.2], ["maple", Vector2(0, 205), 0.4], ["lake", Vector2(26, -170), 0.0], ["bamboo", Vector2(150, -10), -1.57], ["reeds", Vector2(-190, 20), 1.57]]:
		if only.size() and not String(p[0]).replace(" ", "") in only: continue
		h.teleport(at(p[1].x, p[1].y), p[2]); G.rig.snap_to(h.global_position, p[2]); await wait(0.3); var foes := []
		if fight:
			for k in ["goblin", "goblin", "mask", "brute"]: var f := Foe.spawn(k, foes.size() % 5, 5, h.global_position + h.fwd() * (5.0 + foes.size()) + Vector3(foes.size() * 2.0 - 3.0, 0, 0), 0.0); foes.append(f)
			await wait(0.4)
		G.world.trees.refresh(G.rig.cam.global_position, -G.rig.cam.global_basis.z); G.world.grass.follow(G.rig.cam.global_position)
		var g := {grass = [G.world.grass], trees = [G.world.trees], hero = [h], npcs = G.main.places.npcs, foes = G.foes, hud = [G.hud], sky = [G.world.sky], places = [G.main.places]}
		var st: Array = []
		for c in G.world.get_children(): if c.name.begins_with("static") or c.name.begins_with("Static"): st.append(c)
		var o := await _cost(); var line_ := "%-8s total %3d draws %4dk |" % [p[0], o[0], o[1]]
		for k: String in g:
			var l: Array = g[k].filter(func(n): return is_instance_valid(n) and n.visible)
			for n in l: n.visible = false
			var c := await _cost(); line_ += " %s %d/%dk" % [k, o[0] - c[0], o[1] - c[1]]
			for n in l: n.visible = true
		var f_ := []; var c_ := []; var d_ := []
		for c in st:
			for m in c.get_children(): (f_ if m.name.begins_with("f_") else (c_ if m.name.begins_with("c") else d_)).append(m)
		for q2: Array in [["far", f_], ["blocks", c_], ["dyn+water", d_]]:
			for n in q2[1]: n.visible = false
			var c := await _cost(); line_ += " (%s %d/%dk)" % [q2[0], o[0] - c[0], o[1] - c[1]]
			for n in q2[1]: n.visible = true
		var rest := []
		for c in G.world.get_children(): if c is Node3D and c != G.world.grass and c != G.world.trees and c != G.world.sky and c.visible: rest.append(c)
		for c: Node3D in rest:
			c.visible = false; var u := await _cost(); c.visible = true
			if o[0] - u[0] > 0: line_ += " [%s %d/%dk]" % [c.name, o[0] - u[0], o[1] - u[1]]
		print(line_)
		for f in foes: f.remove() if f.has_method("remove") else f.queue_free()
		G.foes.clear(); await wait(0.1)
func _cost() -> Array:
	get_tree().paused = true; RenderingServer.render_loop_enabled = true; await get_tree().process_frame; await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false; get_tree().paused = false
	return [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000]
