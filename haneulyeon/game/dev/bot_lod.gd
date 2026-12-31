extends "res://dev/bot.gd"
# the same view with coarser and coarser detail thresholds, at the pixel density of the headset: run with 840x880
func run() -> void:
	var h := G.hero; h.set_team(Roster.ORDER); h.revive_all(); G.main.calm = 999.0; G.hud.visible = false
	h.teleport(at(-50, 44), 2.2); G.rig.snap_to(h.global_position, 2.2); await wait(1.0); G.rig.cam.keep_aspect = Camera3D.KEEP_WIDTH; G.rig.cam.fov = 59.8
	print("arm ", G.rig._dist); h.face = 2.2 + 2.6; h._pose()
	for k in Roster.ORDER:
		h._swap = 0.0; h.swap(k, true); h.model.play("idle", 0.0); await wait(0.5); h.face = 2.2 + 2.6; h._pose()
		for t in [2.0, 5.0]: get_viewport().mesh_lod_threshold = t; await shot("%s_lod%d" % [k, int(t)])
