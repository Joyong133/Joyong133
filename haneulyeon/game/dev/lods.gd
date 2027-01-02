extends SceneTree
# dev only: how far the import can thin out every person
func _init():
	for n in ["hani", "danhwi", "mujin", "eunbyeol", "seolha", "yeoul", "hojin", "sobyeol", "yeongdeung", "sangun", "gudeul", "daon", "soebi", "mukeon", "mani", "makdong", "solne", "maru"]:
		var r: Node = load("res://assets/chars/%s.glb" % n).instantiate(); var all := 0; var low := 0; var s := ""
		for m: MeshInstance3D in r.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				var q := RenderingServer.mesh_get_surface(m.mesh.get_rid(), i); var t: int = m.mesh.surface_get_array_index_len(i) / 3; var l: Array = q.get("lods", []); var w := 2 if m.mesh.surface_get_array_len(i) < 65536 else 4; all += t; var e := []
				for d in l: e.append("%.1f:%dk" % [d.edge_length * 1000.0, d.index_data.size() / w / 3 / 1000])
				low += (l[-1].index_data.size() / w / 3) if l.size() else t; s += "  %s %dk [%s]" % [m.name, t / 1000, ", ".join(e)]
		print("%-11s %dk -> %dk " % [n, all / 1000, low / 1000], s); r.free()
	quit()
