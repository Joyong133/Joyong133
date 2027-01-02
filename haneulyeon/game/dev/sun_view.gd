extends Node3D
# dev only: -- out.png   the little sun in three moods, the king who holds it, and hands that reach for it
func _ready():
	RenderingServer.render_loop_enabled = false   # only the saved frames are drawn; run with --fixed-fps 30
	var out := OS.get_cmdline_user_args()[0]; var env := WorldEnvironment.new(); var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.10, 0.14, 0.26); env.environment = e; add_child(env)
	var cam := Camera3D.new(); add_child(cam); cam.current = true; cam.near = 0.02; cam.fov = 40
	RenderingServer.global_shader_parameter_set("g_night", 0.7); RenderingServer.global_shader_parameter_set("g_shade_col", Color(0.42, 0.48, 0.72)); RenderingServer.global_shader_parameter_set("g_sun_col", Color(0.5, 0.56, 0.8))
	var suns := []
	for i in 4: var s := LittleSun.new(); s.steams = false; add_child(s); s.position = Vector3(-2.1 + i * 0.95 + 20.0, 1.3, 0); s.heat = [1.0, 0.55, 0.0, 0.0][i]; s.calm = 1.0 - s.heat; s.mood = [0.0, 0.3, 1.0, 1.0][i]; s.star = [0.0, 0.0, 0.0, 0.9][i]; s.look = Vector3(20.0 - 0.7, 1.3, -3.4); suns.append(s)
	var k := CharModel.make("sobyeol"); add_child(k); k.play("idle", 0.0); var h := LittleSun.new(); h.steams = false; add_child(h); h.position = Vector3(0, 1.17, -0.36); h.look = Vector3(-1.2, 1.5, -3.0); var r := Reach.of(k); r.at = h.position; r.apart = 0.18; r.under = 0.7; r._k = 1.0
	var ring := ["hani", "hojin", "yeoul", "danhwi"]; var mid := Vector3(-8, 1.22, 0); var g := LittleSun.new(); g.steams = false; add_child(g); g.position = mid; g.heat = 0.5; g.calm = 0.5; g.mood = 0.6; g.look = Vector3(-8, 1.5, -4)
	for i in ring.size():
		var a := deg_to_rad(-20.0 + i * 74.0); var c := CharModel.make(ring[i]); add_child(c); c.position = Vector3(-8 + sin(a) * 0.86, 0, cos(a) * 0.86); c.rotation.y = atan2(c.position.x + 8.0, c.position.z); c.play("idle", 0.0, 1.0, i * 0.4); var q := Reach.of(c); q.at = mid; q.apart = 0.30; q._k = 1.0
	var views := [[Vector3(19.3, 1.35, -3.0), Vector3(19.35, 1.3, 0)], [Vector3(-1.0, 1.45, -2.3), Vector3(0, 1.15, 0)], [Vector3(0.9, 1.5, -1.5), Vector3(0, 1.2, -0.1)], [Vector3(-9.6, 2.0, -2.6), Vector3(-8, 1.1, 0)]]; var n := 0; var imgs := []
	for v in views:
		cam.position = v[0]; cam.look_at(v[1])
		for i in 20: RenderingServer.global_shader_parameter_set("g_time", 3.0 + (n * 20 + i) / 30.0); await get_tree().process_frame
		RenderingServer.global_shader_parameter_set("g_fx_light", Vector4(0, 1.17, -0.36, -7.0) if n in [1, 2] else Vector4(mid.x, mid.y, mid.z, -7.0)); RenderingServer.global_shader_parameter_set("g_fx_col", Color("ffb054"))
		RenderingServer.render_loop_enabled = true; await get_tree().process_frame; await RenderingServer.frame_post_draw; imgs.append(get_viewport().get_texture().get_image()); RenderingServer.render_loop_enabled = false; n += 1
	var w: int = imgs[0].get_width(); var hh: int = imgs[0].get_height(); var o := Image.create(w * 2, hh * 2, false, imgs[0].get_format())
	for i in 4: o.blit_rect(imgs[i], Rect2i(0, 0, w, hh), Vector2i((i % 2) * w, (i / 2) * hh))
	o.save_png(out); get_tree().quit()
