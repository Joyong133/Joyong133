extends Node3D
# dev only: busts of the companions with a clear background -> assets/ui/faces.png.   -- <out.png> name,name.. px
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var names := a[1].split(","); var px := int(a[2]); var ims := []
	var vp := SubViewport.new(); vp.size = Vector2i(px * 2, px * 2); vp.transparent_bg = true; vp.own_world_3d = true; vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(vp); RenderingServer.render_loop_enabled = false     # needs --fixed-fps
	var env := WorldEnvironment.new(); var e := Environment.new(); e.background_mode = Environment.BG_CLEAR_COLOR; env.environment = e; vp.add_child(env)
	var cam := Camera3D.new(); vp.add_child(cam); cam.current = true; cam.fov = 20.0; cam.near = 0.05
	var pose := {hani = ["fun", 0.45, -0.42], danhwi = ["fun", 0.7, 0.40], mujin = ["fun", 0.4, -0.36], eunbyeol = ["joy", 0.8, 0.36], seolha = ["fun", 0.3, -0.45], yeoul = ["smile", 0.85, 0.30], hojin = ["fun", 0.45, -0.34]}
	var high := {eunbyeol = [0.075, 1.30], yeoul = [0.072, 1.30], hojin = [0.066, 1.30]}
	var big := a.size() > 3; var k := 0
	if big: cam.fov = float(a[3])                       # launcher icon: one big bust, several expressions to choose from
	for n in names:
		if big: pose[n] = [["fun", 0.55, -0.24], ["smile", 0.8, -0.30], ["fun", 0.9, 0.26], ["joy", 0.30, -0.26]][int(a[4]) if a.size() > 4 else k]; k += 1
		var m := CharModel.make(n, true, false); vp.add_child(m); m.play("idle", 0.0); var q: Array = pose.get(n, ["", 0.0, -0.4]); m.express(q[0], q[1]); m._blink = 99.0
		for i in 40: await get_tree().process_frame
		var hd := m.skel.global_transform * m.skel.get_bone_global_pose(m.skel.find_bone("Head")); var c := hd.origin + Vector3(0, high.get(n, [0.055, 1.16])[0], 0)
		var dir := Vector3(sin(q[2]), 0.05, -cos(q[2])); var f := -(m.global_basis.z); dir = dir.normalized()
		cam.position = c + dir * high.get(n, [0.055, 1.16])[1]; cam.look_at(c); m._blink = 99.0
		RenderingServer.render_loop_enabled = true; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		for i in 2: await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im := vp.get_texture().get_image(); im.convert(Image.FORMAT_RGBA8); im.resize(px, px, Image.INTERPOLATE_LANCZOS); RenderingServer.render_loop_enabled = false; ims.append(im); m.queue_free(); await get_tree().process_frame
	var o := Image.create(px * ims.size(), px, false, Image.FORMAT_RGBA8)
	for i in ims.size(): o.blit_rect(ims[i], Rect2i(0, 0, px, px), Vector2i(px * i, 0))
	o.save_png(a[0]); get_tree().quit()
