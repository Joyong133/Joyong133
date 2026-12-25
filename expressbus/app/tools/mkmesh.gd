extends SceneTree
## godot --headless --path app -s tools/mkmesh.gd -- <dir with .kmsh>   -> res://models/*.res
func _init() -> void:
	var src := OS.get_cmdline_user_args()[0]
	for f in DirAccess.get_files_at(src):
		if not f.ends_with(".kmsh"): continue
		var fa := FileAccess.open(src + "/" + f, FileAccess.READ); var nv := fa.get_32(); var ni := fa.get_32(); var st := fa.get_32(); fa.get_32(); var v := fa.get_buffer(nv * st * 4).to_float32_array(); var ix := fa.get_buffer(ni * 4).to_int32_array()
		var p := PackedVector3Array(); var n := PackedVector3Array(); var t := PackedFloat32Array(); var u := PackedVector2Array(); var w := PackedVector2Array(); var c := PackedColorArray(); p.resize(nv); n.resize(nv); t.resize(nv * 4); u.resize(nv); w.resize(nv); c.resize(nv)
		for i in nv:
			var o := i * st; p[i] = Vector3(v[o], v[o + 1], v[o + 2]); n[i] = Vector3(v[o + 3], v[o + 4], v[o + 5]); t[i * 4] = v[o + 6]; t[i * 4 + 1] = v[o + 7]; t[i * 4 + 2] = v[o + 8]; t[i * 4 + 3] = v[o + 9]; u[i] = Vector2(v[o + 10], v[o + 11]); w[i] = Vector2(v[o + 12], v[o + 13]); c[i] = Color(v[o + 14], v[o + 15], v[o + 16], v[o + 17])
		var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = p; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_TANGENT] = t; a[Mesh.ARRAY_TEX_UV] = u; a[Mesh.ARRAY_TEX_UV2] = w; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_INDEX] = ix; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); var e := ResourceSaver.save(m, "res://models/%s.res" % f.get_basename(), ResourceSaver.FLAG_COMPRESS); print(f, " ", nv, " ", ni / 3, " ", m.get_aabb(), " err ", e)
	quit()
