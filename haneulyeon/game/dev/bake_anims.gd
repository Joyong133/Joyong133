extends SceneTree
# dev only: godot --headless --path game --script res://dev/bake_anims.gd -- <anims.bin>
# builds one AnimationLibrary; tracks address "Skeleton3D:<bone>"
func _init():
	var f := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.READ)
	var n := f.get_32()
	var h: Dictionary = JSON.parse_string(f.get_buffer(n).get_string_from_utf8())
	var data := f.get_buffer(f.get_length() - 4 - n).to_float32_array()
	var bones: Array = h.bones
	var lib := AnimationLibrary.new()
	var st := 3 + 4 * bones.size()
	for c in h.clips:
		var a := Animation.new()
		var fr := int(c.frames); var off := int(c.offset)
		a.length = float(c.length)
		a.loop_mode = Animation.LOOP_LINEAR if int(c.loop) == 1 else Animation.LOOP_NONE
		var tp := a.add_track(Animation.TYPE_POSITION_3D); a.track_set_path(tp, "Skeleton3D:Hips")
		for i in fr:
			var o := off + i * st
			a.position_track_insert_key(tp, a.length * i / (fr - 1), Vector3(data[o], data[o + 1], data[o + 2]))
		for b in bones.size():
			var t := a.add_track(Animation.TYPE_ROTATION_3D); a.track_set_path(t, "Skeleton3D:" + String(bones[b]))
			var still := true
			var q0 := Quaternion(data[off + 3 + b * 4], data[off + 4 + b * 4], data[off + 5 + b * 4], data[off + 6 + b * 4])
			for i in fr:
				var o := off + i * st + 3 + b * 4
				var q := Quaternion(data[o], data[o + 1], data[o + 2], data[o + 3])
				if q.angle_to(q0) > 0.004: still = false
			for i in (1 if still else fr):
				var o := off + i * st + 3 + b * 4
				a.rotation_track_insert_key(t, a.length * i / (fr - 1), Quaternion(data[o], data[o + 1], data[o + 2], data[o + 3]).normalized())
		a.optimize(0.004, 0.004, 3)
		lib.add_animation(c.name, a)
	var err := ResourceSaver.save(lib, "res://assets/anim/human.res", ResourceSaver.FLAG_COMPRESS)
	print("saved ", err, " clips ", lib.get_animation_list().size(), " bytes ", FileAccess.get_file_as_bytes("res://assets/anim/human.res").size())
	quit()
