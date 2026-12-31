class_name Rig extends XROrigin3D
## The viewer. Follows the hero from behind in third person (or sits in the hero's eyes in first person). Same rig for headset and desktop.

var cam: XRCamera3D
var left: XRController3D
var right: XRController3D
var yaw := 0.0                       # view heading of the rig, world space
var pitch := -0.16                   # desktop only
var dist := 3.6
var _dist := 3.6
var _p := Vector3.ZERO               # smoothed anchor
var _snap := false
var _base := Vector3(0, 1.6, 0)      # head position in the rig when it was last recentred
var _vig: MeshInstance3D
var _vk := 0.0
var _last := Vector3.ZERO
var shake := 0.0
var free := false                    # cut scenes and menus place the rig themselves
var first := false
var _rayq := PhysicsRayQueryParameters3D.new()
var _fade: MeshInstance3D
var _fk := 0.0
var _ft: Tween
var _ghost := 0.0

func _ready() -> void:
	cam = XRCamera3D.new(); cam.near = 0.06; cam.far = 3000.0; cam.fov = 68.0; add_child(cam); cam.current = true
	left = XRController3D.new(); left.tracker = "left_hand"; left.pose = "aim"; add_child(left)
	right = XRController3D.new(); right.tracker = "right_hand"; right.pose = "aim"; add_child(right)
	if not G.vr: cam.position = Vector3(0, 1.6, 0)
	_rayq.collision_mask = 1; _rayq.hit_from_inside = false
	_vig = MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(2, 2); _vig.mesh = q; _vig.extra_cull_margin = 16000
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/vignette.gdshader"); m.render_priority = 120; _vig.material_override = m; _vig.visible = false; cam.add_child(_vig)
	_fade = MeshInstance3D.new(); _fade.mesh = q; _fade.extra_cull_margin = 16000; var fm := ShaderMaterial.new(); fm.shader = load("res://shaders/ui_fade.gdshader"); fm.render_priority = 118; _fade.material_override = fm; _fade.visible = false; cam.add_child(_fade)

func head() -> Vector3: return cam.global_position
func fwd() -> Vector3: return -cam.global_basis.z

func flat() -> Vector3:
	var f := -cam.global_basis.z; f.y = 0
	return f.normalized() if f.length() > 0.05 else Vector3(-sin(yaw), 0, -cos(yaw))

func cover(k: float, c := Color(0.02, 0.03, 0.06)) -> void:
	## black (or white) veil over everything, 0..1
	_fk = k; _fade.visible = k > 0.004; _fade.material_override.set_shader_parameter("col", Color(c, k))

func fade(k: float, sec := 0.3, c := Color(0.02, 0.03, 0.06)) -> void:
	if _ft: _ft.kill()
	if sec <= 0.0: cover(k, c); return
	_ft = create_tween(); _ft.set_ignore_time_scale(true); _ft.tween_method(func(x): cover(x, c), _fk, k, sec); await _ft.finished

func stand(p: Vector3, to: Vector3) -> void:
	## put the viewer's eyes at p, looking towards a point; in the headset only the heading follows
	free = true; var d := to - p; var y := atan2(-d.x, -d.z)
	if G.vr:
		var f := -cam.basis.z; yaw = y - (atan2(-f.x, -f.z) if Vector2(f.x, f.z).length() > 0.2 else 0.0); basis = Basis(Vector3.UP, yaw); position = p - basis * cam.position
	else: yaw = y; basis = Basis(Vector3.UP, yaw); cam.position = _base; cam.rotation = Vector3(atan2(d.y, Vector2(d.x, d.z).length()), 0, 0); position = p - basis * _base
	_vig.visible = false

func release(y := INF) -> void:
	free = false; var h := G.hero
	if y != INF: yaw = y
	_p = h.global_position; _place(_p, 0.0, true); _last = position; G.ctl.look = Vector2.ZERO

func recenter() -> void:
	if G.vr:
		_base = cam.position
		yaw -= 0.0

func rumble(hand: String, amp: float, sec: float) -> void:
	if not G.vr: return
	if hand != "right": left.trigger_haptic_pulse("haptic", 0.0, amp, sec, 0.0)
	if hand != "left": right.trigger_haptic_pulse("haptic", 0.0, amp, sec, 0.0)

func snap_to(p: Vector3, y: float) -> void:
	yaw = y; _p = p; _dist = dist; _place(p, 0.0, true); _last = position

func turn_input(dt: float) -> void:
	var c := G.ctl
	if G.vr or G.bot:
		if G.opt.turn == "smooth": yaw -= c.turn * dt * 2.1
		elif absf(c.turn) > 0.7 and not _snap: _snap = true; yaw -= signf(c.turn) * deg_to_rad(30.0)
		elif absf(c.turn) < 0.35: _snap = false
	yaw -= c.look.x * 0.0032; pitch = clampf(pitch - c.look.y * 0.0028, -1.35, 0.95)
	c.look = Vector2.ZERO

func follow(hero: Hero, dt: float) -> void:
	turn_input(dt)
	dist = G.opt.dist * (1.5 if hero.state == Hero.GLIDE else 1.0)
	if first: _place(hero.global_position, dt, false); return
	var t := hero.global_position
	var k := 14.0 if hero.state in [Hero.GLIDE, Hero.DASH] else 9.0
	_p.x = t.x; _p.z = t.z                       # sideways the rig is locked to the hero: no swimming horizon
	_p.y = G.damp(_p.y, t.y, k if absf(_p.y - t.y) < 1.2 else 22.0, dt)
	_place(_p, dt, false)
	var gh := snappedf(clampf((1.75 - _dist) / 0.9, 0.0, 0.72), 0.06)
	if gh != _ghost or hero.model.get_meta("ghost", 0.0) != gh: _ghost = gh; hero.model.set_meta("ghost", gh); hero.model.param("ghost", gh)
	var v := (position - _last).length() / maxf(dt, 0.001); _last = position
	var want := 0.0
	if G.opt.vignette and G.vr: want = clampf((v - 3.2) / 7.0, 0.0, 0.75)
	if absf(G.ctl.turn) > 0.3 and G.opt.turn == "smooth" and G.vr: want = maxf(want, 0.5)
	_vk = G.damp(_vk, want, 6.0, dt); _vig.visible = _vk > 0.02
	if _vig.visible: _vig.material_override.set_shader_parameter("k", _vk)

func _at(p: Vector3) -> PhysicsPointQueryParameters3D:
	var q := PhysicsPointQueryParameters3D.new(); q.position = p; q.collision_mask = 1; return q

func _place(p: Vector3, dt: float, now: bool) -> void:
	var b := Basis(Vector3.UP, yaw)
	basis = b
	if first:
		position = p + Vector3(0, 1.52 + G.opt.height, 0) - b * Vector3(_base.x, _base.y, _base.z)
		if not G.vr: cam.rotation = Vector3(pitch, 0, 0); cam.position = _base
		return
	# camera arm: from the hero's shoulders to the wished head position, shortened by walls
	var from := p + Vector3(0, 1.45, 0)
	var arm: Vector3
	if G.vr or G.bot: arm = b * Vector3(0, 0.62 + G.opt.height, dist)
	else: arm = b * (Basis(Vector3.RIGHT, pitch) * Vector3(0, 0.10, dist)) + Vector3(0, 0.12, 0)
	var L := arm.length(); var want := L
	_rayq.from = from; _rayq.to = from + arm * ((L + 0.35) / L)
	var h := get_world_3d().direct_space_state.intersect_ray(_rayq) if is_inside_tree() else {}
	if not h.is_empty():
		var thin := true                         # posts and stems are left alone: free lines on both sides
		for s: float in [-0.42, 0.42]:
			_rayq.from = from + b.x * s; _rayq.to = from + b.x * s + arm * ((L + 0.35) / L); thin = thin and get_world_3d().direct_space_state.intersect_ray(_rayq).is_empty()
		if thin: _rayq.from = from; thin = get_world_3d().direct_space_state.intersect_point(_at(from + arm)).is_empty()
		if not thin: want = maxf(from.distance_to(h.position) - 0.35, 0.7)
	_dist = want if now else G.damp(_dist, want, 16.0 if want < _dist else 3.0, dt)
	var e := from + arm * (_dist / L)
	if G.world:
		var g := G.world.height(e.x, e.z) + 0.45
		if e.y < g: e.y = g
	if shake > 0.0 and not G.vr:
		shake = maxf(shake - dt, 0.0); e += Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5) * shake * 0.35
	position = e - b * _base
	if not (G.vr or G.bot): cam.position = _base; cam.rotation = Vector3(pitch, 0, 0)
