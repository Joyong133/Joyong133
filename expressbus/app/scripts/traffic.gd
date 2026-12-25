class_name Traffic extends Node3D
## Draws the vehicles simulated by KWorld.traffic(): 6 body types x 2 LODs + lamps.  Child of KWorld.
var mm := []; var lights: MultiMesh; var near := PackedFloat32Array(); var density := 1.0; var car_mat: Material; var meshes := []
static func load_meshes() -> Array: # sedan suv van porter truck coach, then _l
	var r: Node = load("res://models/vehicles.glb").instantiate(); var o := []
	for n in ["sedan", "suv", "van", "porter", "truck", "coach", "sedan_l", "suv_l", "van_l", "porter_l", "truck_l", "coach_l"]:
		var q := r.find_child(n, true, false) as MeshInstance3D; o.append(q.mesh if q else null)
	r.free(); return o
func setup(m: Material, glow: Material) -> void:
	car_mat = m; meshes = load_meshes()
	for k in 12:
		var x := MultiMesh.new(); x.transform_format = MultiMesh.TRANSFORM_3D; x.use_colors = true; x.mesh = meshes[k]; x.instance_count = 32; x.visible_instance_count = 0; mm.append(x); var i := MultiMeshInstance3D.new(); i.multimesh = x; i.material_override = m; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.custom_aabb = AABB(Vector3(-9e4, -5e3, -9e4), Vector3(1.8e5, 1e4, 1.8e5)); add_child(i)
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q in [[-0.72, 0.72, -2.38, Color(1.0, 0.95, 0.85, 1.1), 1.05], [0.72, 0.72, -2.38, Color(1.0, 0.95, 0.85, 1.1), 1.05], [-0.74, 0.86, 2.42, Color(1.0, 0.03, 0.015, 0.55), 0.5], [0.74, 0.86, 2.42, Color(1.0, 0.03, 0.015, 0.55), 0.5]]:
		for u in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
			st.set_uv(u); st.set_uv2(Vector2(q[4], 0)); st.set_color(q[3]); st.add_vertex(Vector3(q[0], q[1], q[2]))
	lights = MultiMesh.new(); lights.transform_format = MultiMesh.TRANSFORM_3D; lights.use_colors = true; lights.mesh = st.commit(); lights.instance_count = 72; lights.visible_instance_count = 0; var li := MultiMeshInstance3D.new(); li.multimesh = lights; li.material_override = glow; li.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; li.custom_aabb = AABB(Vector3(-9e4, -5e3, -9e4), Vector3(1.8e5, 1e4, 1.8e5)); add_child(li)
func step(W, trip: Trip, dt: float, night: float) -> void:
	var h := trip.hour(); var d := density * (0.45 + 0.55 * smoothstep(5.0, 8.0, h) * (1.0 - 0.75 * smoothstep(20.0, 24.0, h))); var r: Dictionary = W.traffic(dt, trip.s, trip.v, trip.lat, trip.lat_ahead, trip.stop_s, d); if r.is_empty(): return
	for k in 12:
		var c: int = r.n[k]
		if c > 0: mm[k].buffer = r.b[k]
		mm[k].visible_instance_count = c
	if night > 0.05 and r.nl > 0: lights.buffer = r.l; lights.visible_instance_count = r.nl
	else: lights.visible_instance_count = 0
	near = r.near
