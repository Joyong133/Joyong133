extends "res://dev/bot.gd"
# what is drawn before the curtain opens, and that nothing of it stays behind.   play=free land=l3
func run() -> void:
	G.main.calm = 9999.0; await wait(1.5); var old := {}; for q in _all(get_tree().root, []): old[q] = true
	var foes := G.foes.size(); RenderingServer.render_loop_enabled = true; G.main._warm()
	for i in 5: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "/warm%d.png" % i)
	RenderingServer.render_loop_enabled = false; await wait(0.5); var more := 0
	for q in _all(get_tree().root, []): if not old.has(q) and old.has(q.get_parent()) and q.get_parent() != Fx: more += 1; print("   new  ", q.get_path(), "  ", q.get_class())
	check("nothing stays", more < 4 and G.foes.size() == foes and not G.paused, "%d new nodes, %d foes before, %d after" % [more, foes, G.foes.size()])

func _all(n: Node, l: Array) -> Array:
	l.append(n)
	for c in n.get_children(): _all(c, l)
	return l
