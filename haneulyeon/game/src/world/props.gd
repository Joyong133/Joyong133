class_name Props
## Run-time scenery pieces: chests, rings, lanterns, seeds.
static var _m := {}
static func mesh(n: String) -> Mesh:
	if _m.is_empty():
		var r: Node3D = load("res://assets/world/props.scn").instantiate()
		for m: MeshInstance3D in r.get_children(): _m[String(m.name)] = m.mesh
		r.free()
	return _m[n]
static func make(n: String) -> MeshInstance3D:
	var i := MeshInstance3D.new(); i.mesh = mesh(n); i.material_override = G.world.mat_world; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return i
static func top(x: float, z: float, from := 260.0) -> float:
	## highest solid surface under a point
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, from, z), Vector3(x, -30, z), 1); var h := G.world.get_world_3d().direct_space_state.intersect_ray(q)
	return h.position.y if not h.is_empty() else G.world.height(x, z)
