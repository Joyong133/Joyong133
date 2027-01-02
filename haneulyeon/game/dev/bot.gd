extends Node
# dev only: drives the game through the same input object a player uses.  -- bot=<script name> out=<dir> [only=<step>]
var mv := Vector2.ZERO
var btn := {}
var out := ""
var log_t := 0.0
var clock := 0.0
var frames := 0
var ok := 0
var bad := 0
var views := true
var draws := 1                   # frames to draw before a picture (pages inside pages need more)

func _init() -> void: G.opt.merge({view = "third", dist = 3.6, height = 0.0, quality = 1, vignette = true}, true)      # not what an earlier run left in the save file

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("out="): out = a.trim_prefix("out=")
	RenderingServer.render_loop_enabled = G.main.headset != null       # an OpenXR runtime waits for every frame it was promised
	G.opt.turn = "smooth"
	if G.main.headset == null: headset_detail()
	if "aa=0" in OS.get_cmdline_user_args(): get_viewport().msaa_3d = Viewport.MSAA_DISABLED          # a quicker look
	await wait(0.6)
	await run()
	print("RESULT ok=%d bad=%d  game seconds %.0f" % [ok, bad, clock]); get_tree().quit(0 if bad == 0 else 1)

func headset_detail(k := 1.0) -> void:
	## meshes as reduced as a Quest would show them (1680 pixels and 98 degrees across), whatever the window
	var vp := get_viewport(); var sz := vp.get_visible_rect().size
	vp.mesh_lod_threshold = float(ProjectSettings.get_setting("rendering/mesh_lod/lod_change/threshold_pixels")) * k * sz.x / 1680.0 * tan(deg_to_rad(49.0)) / (tan(deg_to_rad(G.rig.cam.fov * 0.5)) * sz.x / sz.y)

func run() -> void: pass

func drive(dt: float) -> void:
	clock += dt; frames += 1
	G.ctl.move = mv
	for k in btn: G.ctl.set_raw(k, btn[k])

func check(name_: String, cond: bool, extra: Variant = "") -> void:
	if cond: ok += 1
	else: bad += 1
	print(("ok   " if cond else "FAIL ") + name_ + "  " + str(extra))

func frame() -> void: await get_tree().process_frame

func wait(sec: float) -> void:
	var t := 0.0
	while t < sec: await get_tree().process_frame; t += get_process_delta_time()

func tap(k: String, sec := 0.08) -> void:
	btn[k] = true; await wait(sec); btn[k] = false; await frame()

func toward(d: Vector3, mag := 1.0) -> Vector2:
	d.y = 0; d = d.normalized(); var f := G.rig.flat(); var r := Vector3(-f.z, 0, f.x)
	return Vector2(d.dot(r), d.dot(f)) * mag

func look_to(d: Vector3, dt: float, k := 3.0) -> void:
	G.rig.yaw = lerp_angle(G.rig.yaw, atan2(-d.x, -d.z), 1.0 - exp(-k * dt))

func go(p: Vector3, tol := 0.8, tmax := 40.0, mag := 1.0, sprint := false, stop := true) -> bool:
	var t := 0.0; var last := G.hero.global_position; var stuck := 0.0
	while t < tmax:
		var d := p - G.hero.global_position; d.y = 0
		if d.length() < tol:
			if stop: mv = Vector2.ZERO; btn["dash"] = false
			return true
		var dt := get_process_delta_time(); look_to(d, dt); mv = toward(d, mag); btn["dash"] = sprint and t > 0.3
		await get_tree().process_frame; t += dt
		if G.hero.global_position.distance_to(last) > 0.5: last = G.hero.global_position; stuck = 0.0
		else: stuck += dt
		if stuck > 1.2 and stuck < 1.2 + dt * 1.5 and G.hero.state == Hero.GROUND: await tap("jump")
		if stuck > 5.0: break
	mv = Vector2.ZERO; btn["dash"] = false
	return false

func face_dir(d: Vector3) -> void:
	G.rig.yaw = atan2(-d.x, -d.z)

func shot(n: String, side := Vector3.INF, fov := 0.0) -> void:
	## picture from the player's view, or from an offset in the hero's own frame looking at the chest
	if out == "" or not views: return
	var c := G.rig.cam; var old := c.global_transform; var of := c.fov
	if side != Vector3.INF:
		var h := G.hero; var b := Basis(Vector3.UP, h.face); var p := h.global_position + b * side; p.y = maxf(p.y, G.world.height(p.x, p.z) + 0.3)
		G.rig.free = true; c.global_position = p; c.look_at(h.global_position + Vector3(0, 1.0, 0))
	if fov > 0.0: c.fov = fov
	G.world.trees.refresh(c.global_position, -c.global_basis.z); G.world.grass.follow(c.global_position)
	get_tree().paused = true; RenderingServer.render_loop_enabled = true
	get_viewport().disable_3d = draws > 1       # warm-up frames only need the small pages, not the island
	for i in draws - 1: await get_tree().process_frame
	get_viewport().disable_3d = false; await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, n])
	print("%5.1fs shot %s  draws %d  tris %dk" % [Time.get_ticks_msec() / 1000.0, n, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000])
	RenderingServer.render_loop_enabled = false; get_tree().paused = false
	c.fov = of
	if side != Vector3.INF: c.transform = Transform3D(Basis(), G.rig._base); G.rig.free = false
	else: c.global_transform = old

func at(x: float, z: float, y := 0.0) -> Vector3: return Vector3(x, G.world.height(x, z) if y == 0.0 else y, z)
func st() -> String:
	var h := G.hero; return "%s (%.1f, %.1f, %.1f) v=%.1f stam=%.0f anim=%s" % [Hero.NAMES[h.state], h.global_position.x, h.global_position.y, h.global_position.z, h.velocity.length(), h.stam, h.model.cur]
