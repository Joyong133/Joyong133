class_name Bus extends Node3D
## Coach interior: baked cabin, 28 seats, glazing, sun shadow map, displays.
const FLOOR := 1.32
const PIL := [4.15, 2.62, 1.09, -0.44, -1.97, -3.50, -5.03]
var seats := []; var seat_no := 12; var cab: ShaderMaterial; var seat_mat: ShaderMaterial; var glass_mat: ShaderMaterial; var rain_mat: ShaderMaterial; var seat_nodes := []; var sunvp: SubViewport; var suncam: Camera3D; var sun_last := Vector3.ZERO; var sun_wait := 0; var lamp := 0.3; var lamp_set := 0.3; var decals: Node3D; var shell: MeshInstance3D
static func b2g(x: float, y: float, z: float) -> Vector3: return Vector3(x, z + FLOOR, -y) # blender cabin -> bus space
func eye(no := -1) -> Vector3: var s: Array = seats[(no if no > 0 else seat_no) - 1]; return b2g(s[0], s[1] + 0.045, 1.165)
func _ready() -> void:
	for k in 8:
		var y := 3.15 - 0.985 * k; seats += [[-0.870, y, 1], [-0.300, y, 0], [0.845, y, 1]]
	seats += [[-0.870, -4.62, 1], [-0.300, -4.62, 0], [0.275, -4.62, 0], [0.850, -4.62, 0]]
	var ca = load("res://tex/cabin_alb.png"); var cn = load("res://tex/cabin_nrm.png"); cab = ShaderMaterial.new(); cab.render_priority = -20; cab.shader = load("res://shaders/cabin.gdshader"); cab.set_shader_parameter("c_alb", ca); cab.set_shader_parameter("c_nrm", cn); seat_mat = cab.duplicate(); cab.set_shader_parameter("lm", load("res://tex/lm_shell.png")); seat_mat.set_shader_parameter("lm", load("res://tex/lm_seats.png"))
	shell = add_mesh(load("res://models/shell.res"), cab); labels(); glazing(); build_seats(); sun_map()
func labels() -> void: # printed notices and the fire extinguisher
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/decal.gdshader"); m.render_priority = 10; m.set_shader_parameter("tex", load("res://tex/decals.png")); m.set_shader_parameter("lm", load("res://tex/lm_shell.png")); m.set_shader_parameter("lm2", load("res://tex/lm_seats.png")); add_mesh(load("res://models/decals.res"), m)
	var e := ShaderMaterial.new(); e.shader = load("res://shaders/plain_in.gdshader"); e.render_priority = -20; e.set_shader_parameter("tint", Vector3(0.42, 0.018, 0.014)); e.set_shader_parameter("rough", 0.3); add_mesh(load("res://models/ext.res"), e)
func add_mesh(m: Mesh, mat: Material, par: Node = self) -> MeshInstance3D: var i := MeshInstance3D.new(); i.mesh = m; i.material_override = mat; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; par.add_child(i); return i
func merge(list: Array) -> ArrayMesh: # [[mesh, offset, index]]
	var p := PackedVector3Array(); var n := PackedVector3Array(); var t := PackedFloat32Array(); var u := PackedVector2Array(); var w := PackedVector2Array(); var c := PackedColorArray(); var ix := PackedInt32Array()
	for q in list:
		var a: Array = (q[0] as ArrayMesh).surface_get_arrays(0); var b := p.size(); p.append_array(Transform3D(Basis(), q[1]) * (a[Mesh.ARRAY_VERTEX] as PackedVector3Array)); n.append_array(a[Mesh.ARRAY_NORMAL]); t.append_array(a[Mesh.ARRAY_TANGENT]); u.append_array(a[Mesh.ARRAY_TEX_UV]); c.append_array(a[Mesh.ARRAY_COLOR])
		# lightmap atlas: 6 x 5 cells, blender v axis is flipped
		var i: int = q[2]; var x := i % 6; var y := i / 6; w.append_array(Transform2D(Vector2(0.985 / 6.0, 0), Vector2(0, 0.985 / 5.0), Vector2((x + 0.0075) / 6.0, 1.0 - (y + 0.0075 + 0.985) / 5.0)) * (a[Mesh.ARRAY_TEX_UV2] as PackedVector2Array))
		var ii: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var o := ix.size(); ix.resize(o + ii.size())
		for k in ii.size(): ix[o + k] = ii[k] + b
	var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = p; A[Mesh.ARRAY_NORMAL] = n; A[Mesh.ARRAY_TANGENT] = t; A[Mesh.ARRAY_TEX_UV] = u; A[Mesh.ARRAY_TEX_UV2] = w; A[Mesh.ARRAY_COLOR] = c; A[Mesh.ARRAY_INDEX] = ix; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A); return m
func build_seats() -> void:
	for q in seat_nodes: q.queue_free()
	seat_nodes.clear(); var e: Array = seats[seat_no - 1]; var L := [[], [], []]
	for i in seats.size():
		var s: Array = seats[i]; var d := Vector2(s[0] - e[0], s[1] - e[1]); var l := 0 if (absf(d.y) < 0.2 or (d.y > 0 and d.y < 1.2)) else (1 if d.length() < 3.2 else 2); if d.y < -0.2: l = maxi(l, 1)
		L[l].append([load("res://models/seat_%s%d.res" % ["lr" if s[2] else "r", l]), Vector3(s[0], 0, -s[1]), i])
	for l in 3: if L[l].size(): seat_nodes.append(add_mesh(merge(L[l]), seat_mat))
func quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, u0 := Vector2.ZERO, u1 := Vector2.ONE) -> void:
	var P := [a, b, c, a, c, d]; var U := [u0, Vector2(u1.x, u0.y), u1, u0, u1, Vector2(u0.x, u1.y)]
	for i in 6:
		st.set_normal(n); st.set_uv(U[i]); st.add_vertex(P[i])
func glazing() -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in [-1.0, 1.0]:
		for i in 6:
			var y0: float = PIL[i + 1]; var y1: float = PIL[i]; quad(st, b2g(k * 1.228, y1 - 0.05, 0.665), b2g(k * 1.228, y0 + 0.05, 0.665), b2g(k * 1.228, y0 + 0.05, 1.52), b2g(k * 1.228, y1 - 0.05, 1.52), Vector3(-k, 0, 0), Vector2(-y1, 0), Vector2(-y0, 0.855))
	quad(st, b2g(-1.228, 5.40, 0.13), b2g(-1.228, 4.20, 0.13), b2g(-1.228, 4.20, 1.515), b2g(-1.228, 5.40, 1.515), Vector3(1, 0, 0), Vector2(-5.4, 0), Vector2(-4.2, 1.4)); quad(st, b2g(1.222, 5.34, -0.06), b2g(1.222, 4.24, -0.06), b2g(1.222, 4.24, 1.45), b2g(1.222, 5.34, 1.45), Vector3(-1, 0, 0), Vector2(-5.4, 0), Vector2(-4.2, 1.5))
	var sm := st.commit(); st.clear(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var ws := func(x: float) -> float: return 5.62 - 0.26 * (x / 1.2) ** 2
	for i in 12:
		var a := lerpf(-1.17, 1.17, i / 12.0); var b := lerpf(-1.17, 1.17, (i + 1) / 12.0); quad(st, b2g(a, ws.call(a), -0.17), b2g(b, ws.call(b), -0.17), b2g(b, ws.call(b) - 0.09, 1.72), b2g(a, ws.call(a) - 0.09, 1.72), Vector3(-0.43 * a / 1.44, -0.05, 1).normalized(), Vector2(a, 0), Vector2(b, 1.9))
	quad(st, b2g(1.02, -5.23, 0.98), b2g(-1.02, -5.23, 0.98), b2g(-1.02, -5.23, 1.55), b2g(1.02, -5.23, 1.55), Vector3(0, 0, -1), Vector2(0, 0), Vector2(2, 0.6)); var fm := st.commit(); glass_mat = ShaderMaterial.new(); glass_mat.shader = load("res://shaders/window.gdshader"); glass_mat.render_priority = 20; add_mesh(sm, glass_mat); add_mesh(fm, glass_mat)
	rain_mat = ShaderMaterial.new(); rain_mat.shader = load("res://shaders/rain.gdshader"); rain_mat.render_priority = 19; var r1 := add_mesh(sm, rain_mat); var r2 := add_mesh(fm, rain_mat.duplicate()); (r2.material_override as ShaderMaterial).set_shader_parameter("front", 1.0); r1.name = "rainS"; r2.name = "rainF"; r1.visible = false; r2.visible = false
func sun_map() -> void:
	sunvp = SubViewport.new(); sunvp.size = Vector2i(1024, 1024); sunvp.own_world_3d = true; sunvp.world_3d = World3D.new(); sunvp.render_target_update_mode = SubViewport.UPDATE_DISABLED; sunvp.msaa_3d = Viewport.MSAA_DISABLED; add_child(sunvp); suncam = Camera3D.new(); suncam.projection = Camera3D.PROJECTION_ORTHOGONAL; suncam.near = 0.1; suncam.far = 40.0; sunvp.add_child(suncam); suncam.current = true; var we := WorldEnvironment.new(); var en := Environment.new(); en.background_mode = Environment.BG_COLOR; en.background_color = Color.WHITE; we.environment = en; sunvp.add_child(we)
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/sundepth.gdshader"); add_mesh(load("res://models/shell.res"), m, sunvp); add_mesh(load("res://models/hull.res"), m, sunvp); var L := []
	for i in seats.size():
		var s: Array = seats[i]; L.append([load("res://models/seat_%s%d.res" % ["lr" if s[2] else "r", 1 if absi(i + 1 - seat_no) < 4 else 2]), Vector3(s[0], 0, -s[1]), i])
	add_mesh(merge(L), m, sunvp); RenderingServer.global_shader_parameter_set("cab_sunmap", sunvp.get_texture()); RenderingServer.global_shader_parameter_set("cab_env", load("res://tex/cabin_env.png"))
func update_sun(d: Vector3, on: bool) -> void: # d: towards the sun, bus space
	sun_wait += 1; if not on or d.angle_to(sun_last) < 0.004 or sun_wait < 4: return
	sun_wait = 0; sun_last = d; var up := Vector3.FORWARD if absf(d.z) < 0.9 else Vector3.UP; var t := Transform3D(Basis(), Vector3(0, 2.3, -0.2)); var z := d; var x := up.cross(z).normalized(); var y := z.cross(x); var b := Basis(x, y, z); var e := Vector3(1.27, 1.2, 5.8); var hx := e.x * absf(x.x) + e.y * absf(x.y) + e.z * absf(x.z); var hy := e.x * absf(y.x) + e.y * absf(y.y) + e.z * absf(y.z); suncam.transform = Transform3D(b, t.origin + d * 20.0); suncam.size = maxf(hx, hy) * 2.04
	# non-square fit: scale through a custom matrix in the caster shader
	var S := Vector3(1.0 / (hx * 1.02), 1.0 / (hy * 1.02), 1.0 / 40.0); var c := suncam.transform.affine_inverse(); var M := Projection(Vector4(0.5 * S.x, 0, 0, 0), Vector4(0, 0.5 * S.y, 0, 0), Vector4(0, 0, -S.z, 0), Vector4(0.5, 0.5, 0, 1)) * Projection(c); RenderingServer.global_shader_parameter_set("cab_sunm", M); sunvp.render_target_update_mode = SubViewport.UPDATE_ONCE
# ---- lighting ------------------------------------------------------------------------------------------------
var hz := [0.0, 0.0, 0.0]; var vis := Vector2.ONE; var tick := 0; var tun := 0.0; var adapt := 1.0; var lamp_auto := true; var lamp_user := -1.0
func gs(n: String, x) -> void: RenderingServer.global_shader_parameter_set(n, x)
func light(env: Env, W, p: PackedFloat64Array, at: PackedFloat32Array, s: float, speed: float, dt: float, state: int, snap := false) -> void:
	var hd: float = p[3]; var E := p[0]; var N := p[1]; var H := p[2] + 2.3; var k := 1.0 if snap else 1.0 - exp(-dt * 4.0); tick += 1; var fl := int(at[6]); var tn := (fl & 4) != 0
	if snap or tick % 3 == 0:
		for j in (range(3) if snap else [(tick / 3) % 3]):
			var a: float = hd + [-PI / 2, PI / 2, 0.0][j]; hz[j] = lerpf(hz[j], W.horizon(E, N, H, sin(a), cos(a)), 1.0 if snap else 0.5)
	if snap or tick % 4 == 0:
		var g := env.sun_geo; var f := Vector2(sin(hd), cos(hd)) * 4.0; var o := Vector2(cos(hd), -sin(hd)) * 1.5 * signf(g.x * cos(hd) + (-g.z) * -sin(hd)); vis = vis.lerp(Vector2(W.sun_vis(E + f.x + o.x, N + f.y + o.y, H, g.x, -g.z, g.y), W.sun_vis(E - f.x + o.x, N - f.y + o.y, H, g.x, -g.z, g.y)), 1.0 if snap else 0.6)
	tun = lerpf(tun, 1.0 if tn else 0.0, 1.0 if snap else 1.0 - exp(-dt * 5.0)); var out := 1.0 - tun; var c := []
	for j in 3:
		var a: float = hd + [-PI / 2, PI / 2, 0.0][j]; var d := Vector3(sin(a), 0, -cos(a)); var sf := clampf(d.dot(Vector3(env.sun_geo.x, 0, env.sun_geo.z).normalized()) * 0.5 + 0.5, 0.0, 1.0); var hc := env.fa.lerp(env.fs, sf * sf * sf); var sky := hc * 0.55 + env.amb * 0.5; var bl := clampf(atan(hz[j]) / 1.05, 0.0, 1.0); var veg := (env.amb * 0.10 + env.sun_i * 0.045 * (1.0 - sf)); c.append(((sky * (1.0 - bl) + veg * bl) * 0.60 + env.gnd * 0.40) * Vector3(0.80, 0.86, 0.83) * out)
	gs("cab_l", c[0]); gs("cab_r", c[1]); gs("cab_f", c[2]); var on := env.sun_el > 0.3 and env.sun_i.x > 0.02 and not tn; var fk := 4.0 * vis.x * (1.0 - vis.x) if speed > 3.0 else 0.0; gs("cab_sun", Vector4(vis.x * out, vis.y * out, clampf(fk, 0.0, 0.9), fposmod(s, 4096.0)))
	# passing lamps: tunnel every 10 m on both sides, street lamps every 44 m on the kerb side
	if tun > 0.02: gs("cab_sweep", Vector4(fposmod(s, 10.0), 10.0, 0.75 * tun, 0.75 * tun)); gs("cab_sweepc", Vector3(1.0, 0.90, 0.74) * 0.42)
	elif env.night > 0.05 and at[7] < 9.0: var lit := 1.0 if (int(at[0]) >= 4 or at[7] >= 1.0) else 0.0; gs("cab_sweep", Vector4(fposmod(s, 44.0), 44.0, 0.22 * lit, 0.8 * lit)); gs("cab_sweepc", Vector3(1.0, 0.80, 0.52) * 0.10 * env.night)
	else: gs("cab_sweep", Vector4.ZERO)
	if lamp_user >= 0.0: lamp_set = lamp_user
	elif state != Trip.DRIVE and state != Trip.SIGNAL: lamp_set = 0.42 if env.night > 0.4 else 0.25
	else: lamp_set = lerpf(0.0, 0.045, env.night)
	lamp = lerpf(lamp, lamp_set, 1.0 if snap else 1.0 - exp(-dt * 1.4)); gs("cab_lamp", Vector3(1.0, 0.93, 0.82) * lamp); gs("cab_gain", lerpf(5.6, 3.0, maxf(env.night, tun * 0.4)))
	adapt = lerpf(adapt, 1.0 + 0.55 * (1.0 if tn and env.night < 0.5 else 0.0), 1.0 if snap else 1.0 - exp(-dt * (0.9 if tn else 1.8))); env.adapt = adapt
	var sd := (global_basis * (W as Node3D).global_basis * env.sun_geo).normalized(); update_sun(sd, on)
var run := 0.0
func wipe(env: Env, speed: float, dt: float) -> void:
	var on := env.weather == Env.W.RAIN and tun < 0.95; $rainS.visible = on; $rainF.visible = on
	if not on: return
	run = fposmod(run + dt * (0.15 + speed * 0.055), 1024.0)
	for q in [$rainS, $rainF]: q.material_override.set_shader_parameter("run", run); q.material_override.set_shader_parameter("speed", speed)
