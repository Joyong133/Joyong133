extends SceneTree
# writes openxr_action_map.tres: only what the game uses, so that no runtime turns a whole controller down because of one path it does not know
# godot --headless --path . --script res://dev/make_actions.gd
const H := ["/user/hand/left", "/user/hand/right"]
func _init() -> void:
	var m := OpenXRActionMap.new(); var s := OpenXRActionSet.new(); s.resource_name = "godot"; s.localized_name = "Haneulyeon"; s.priority = 0; var a := {}
	for q in [["primary", "Move and turn", OpenXRAction.OPENXR_ACTION_VECTOR2], ["primary_click", "Stick press", OpenXRAction.OPENXR_ACTION_BOOL], ["trigger", "Trigger", OpenXRAction.OPENXR_ACTION_FLOAT], ["grip", "Grip", OpenXRAction.OPENXR_ACTION_FLOAT],
			["ax_button", "A or X", OpenXRAction.OPENXR_ACTION_BOOL], ["by_button", "B or Y", OpenXRAction.OPENXR_ACTION_BOOL], ["menu_button", "Menu", OpenXRAction.OPENXR_ACTION_BOOL], ["aim_pose", "Pointing pose", OpenXRAction.OPENXR_ACTION_POSE], ["haptic", "Vibration", 4]]:
		var x := OpenXRAction.new(); x.resource_name = q[0]; x.localized_name = q[1]; x.action_type = q[2]; x.toplevel_paths = PackedStringArray(H); s.add_action(x); a[q[0]] = x
	m.action_sets = [s]; var l := []
	var stick := [["primary", "/input/thumbstick", 0], ["primary_click", "/input/thumbstick/click", 0], ["trigger", "/input/trigger/value", 0], ["grip", "/input/squeeze/value", 0], ["aim_pose", "/input/aim/pose", 0], ["haptic", "/output/haptic", 0]]
	l.append(prof("/interaction_profiles/khr/simple_controller", a, [["trigger", "/input/select/click", 0], ["menu_button", "/input/menu/click", 0], ["aim_pose", "/input/aim/pose", 0], ["haptic", "/output/haptic", 0]]))
	l.append(prof("/interaction_profiles/oculus/touch_controller", a, stick + [["menu_button", "/input/menu/click", 1], ["ax_button", "/input/x/click", 1], ["by_button", "/input/y/click", 1], ["ax_button", "/input/a/click", 2], ["by_button", "/input/b/click", 2]]))
	l.append(prof("/interaction_profiles/valve/index_controller", a, stick + [["ax_button", "/input/a/click", 0], ["by_button", "/input/b/click", 0]]))
	m.interaction_profiles = l
	print("saved ", ResourceSaver.save(m, "res://openxr_action_map.tres")); quit()
func prof(path: String, a: Dictionary, rows: Array) -> OpenXRInteractionProfile:
	var p := OpenXRInteractionProfile.new(); p.interaction_profile_path = path; var b := []
	for q in rows:
		for i in 2:
			if q[2] != 0 and q[2] != i + 1: continue
			var x := OpenXRIPBinding.new(); x.action = a[q[0]]; x.binding_path = H[i] + String(q[1]); b.append(x)
	p.bindings = b; return p
