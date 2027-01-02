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
var seen := 0.0                      # heading of the eyes at the last frame, world space
var _orbit := 0.0                    # how far the arm has swung after the viewer's own turning (headset)
var _sw := 0.0
var _swinging := false
var _stand: Array = []               # [eyes, target] while a scene holds the viewer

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

func head_yaw() -> float:
	## heading of the head inside the rig
	var f := -cam.basis.z
	if Vector2(f.x, f.z).length() < 0.3: f = cam.basis.y * (1.0 if f.y < 0.0 else -1.0)
	return atan2(-f.x, -f.z)

func view_yaw() -> float: return yaw + head_yaw()

func cover(k: float, c := Color(0.02, 0.03, 0.06)) -> void:
	## black (or white) veil over everything, 0..1
	_fk = k; _fade.visible = k > 0.004; _fade.material_override.set_shader_parameter("col", Color(c, k))

func fade(k: float, sec := 0.3, c := Color(0.02, 0.03, 0.06)) -> void:
	## a later call takes over; whoever waits for the earlier one goes on all the same
	if _ft: _ft.kill()
	if sec <= 0.0: cover(k, c); return
	var t := create_tween(); _ft = t; t.set_ignore_time_scale(true); t.tween_method(func(x): cover(x, c), _fk, k, sec)
	while t.is_valid() and t.is_running(): await get_tree().process_frame

func stand(p: Vector3, to: Vector3) -> void:
	## put the viewer's eyes at p, looking towards a point; in the headset only the heading follows
	free = true; _stand = [p, to]; var d := to - p; var y := atan2(-d.x, -d.z)
	if G.vr: _base = cam.position; yaw = y - head_yaw(); basis = Basis(Vector3.UP, yaw); position = p - basis * cam.position
	else: yaw = y; basis = Basis(Vector3.UP, yaw); cam.position = _base; cam.rotation = Vector3(atan2(d.y, Vector2(d.x, d.z).length()), 0, 0); position = p - basis * _base
	_vig.visible = false; G.world.trees.stage = [p, to]; G.world.trees.refresh(p, to - p)          # nothing grows between the viewer and the faces

func release(y := INF) -> void:
	free = false; G.world.trees.stage = []; var h := G.hero
	_stand = []; _orbit = head_yaw(); _swinging = false
	if y != INF: yaw = y - _orbit
	_p = h.global_position; _place(_p, 0.0, true); _last = position; G.ctl.look = Vector2.ZERO

func hold() -> Array:
	## the viewer leaves the world for a page; returns what resume needs
	var s := [yaw, cam.transform]; free = true; _vig.visible = false
	if not G.vr: var e := head(); stand(e, e + flat())
	_stand = []; return s

func resume(s: Array) -> void:
	free = false; _stand = []
	if not G.vr: yaw = s[0]; cam.transform = s[1]
	_p = G.hero.global_position; _place(_p, 0.0, true); _last = position; G.ctl.look = Vector2.ZERO

func recenter(y := INF) -> void:
	## the way the viewer sits and looks right now becomes the resting pose; y keeps a world heading
	if not G.vr: return
	_base = cam.position; _orbit = head_yaw(); _swinging = false
	if free and not _stand.is_empty(): stand(_stand[0], _stand[1]); return
	if y != INF: yaw = y - _orbit
	if G.hero and not free: _place(G.hero.global_position, 0.0, true); _last = position

func rumble(hand: String, amp: float, sec: float) -> void:
	if not G.vr: return
	if hand != "right": left.trigger_haptic_pulse("haptic", 0.0, amp, sec, 0.0)
	if hand != "left": right.trigger_haptic_pulse("haptic", 0.0, amp, sec, 0.0)

func snap_to(p: Vector3, y: float) -> void:
	_orbit = head_yaw(); _swinging = false; yaw = y - _orbit; _p = p; _dist = dist; _place(p, 0.0, true); _last = position

func turn_input(dt: float) -> void:
	var c := G.ctl
	if G.paused: c.look = Vector2.ZERO; return          # the stick scrolls the page of the menu
	if G.vr or G.bot:
		if G.opt.turn == "smooth": yaw -= c.turn * dt * 2.1
		elif absf(c.turn) > 0.7 and not _snap: _snap = true; yaw -= signf(c.turn) * deg_to_rad(30.0)
		elif absf(c.turn) < 0.35: _snap = false
	yaw -= c.look.x * 0.0032; pitch = clampf(pitch - c.look.y * 0.0028, -1.35, 0.95)
	c.look = Vector2.ZERO

func follow(hero: Hero, dt: float) -> void:
	turn_input(dt); _swing(dt, hero.velocity.length() > 1.0); seen = view_yaw()
	if G.vr:                                      # a viewer who has walked off is let through, slowly pulled along otherwise
		var o := cam.position - _base; o.y = 0.0
		if o.length() > 0.7: _base += o.normalized() * (o.length() - 0.7)
	dist = G.opt.dist * (1.5 if hero.state == Hero.GLIDE else 1.3 if hero.state == Hero.SLED else 1.0)
	var t := hero.global_position
	var k := 30.0 if first else 14.0 if hero.state in [Hero.GLIDE, Hero.DASH, Hero.SLED] else 9.0
	_p.x = t.x; _p.z = t.z                       # sideways the rig is locked to the hero: no swimming horizon
	_p.y = G.damp(_p.y, t.y, k if absf(_p.y - t.y) < 1.2 else 22.0, dt)
	_place(_p, dt, false)
	var gh := 0.0 if first else snappedf(clampf((1.75 - _dist) / 0.9, 0.0, 0.72), 0.06)
	if gh != _ghost or hero.model.get_meta("ghost", 0.0) != gh: _ghost = gh; hero.model.set_meta("ghost", gh); hero.model.param("ghost", gh)
	var v := (position - _last).length() / maxf(dt, 0.001); _last = position
	var want := 0.0
	if G.opt.vignette and G.vr:                   # high above the ground little rushes by, so less has to be hidden
		want = (clampf((v - 1.5) / 5.0, 0.0, 0.8) if first else clampf((v - 3.2) / 7.0, 0.0, 0.72)) * lerpf(1.0, 0.45, smoothstep(5.0, 22.0, t.y - G.world.height(t.x, t.z)))
	if absf(G.ctl.turn) > 0.3 and G.opt.turn == "smooth" and G.vr: want = maxf(want, 0.5)
	_vk = G.damp(_vk, want, 6.0, dt); _vig.visible = _vk > 0.02
	if _vig.visible: _vig.material_override.set_shader_parameter("k", _vk)

func _swing(dt: float, moving: bool) -> void:
	## someone on a swivel chair turns the whole body: the arm follows, so that the hero is in front again
	var d := wrapf(head_yaw() - _orbit, -PI, PI); var a := absf(d)
	_sw = _sw + dt if a > (0.42 if moving else 0.95) else 0.0
	if _sw > (0.15 if moving else 0.6): _swinging = true
	if not _swinging: return
	_orbit = wrapf(_orbit + signf(d) * minf(a, clampf(a * 2.4, 0.2, 1.4) * dt), -PI, PI)
	if a < 0.05: _swinging = false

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
	var arm: Vector3; var ab := Basis(Vector3.UP, yaw + _orbit)
	if G.vr or G.bot: arm = ab * Vector3(0, 0.62 + G.opt.height, dist)
	else: arm = b * (Basis(Vector3.RIGHT, pitch) * Vector3(0, 0.10, dist)) + Vector3(0, 0.12, 0)
	var L := arm.length(); var want := L
	_rayq.from = from; _rayq.to = from + arm * ((L + 0.35) / L)
	var h := get_world_3d().direct_space_state.intersect_ray(_rayq) if is_inside_tree() else {}
	if not h.is_empty():
		var thin := true                         # posts and stems are left alone: free lines on both sides
		for s: float in [-0.42, 0.42]:
			_rayq.from = from + ab.x * s; _rayq.to = from + ab.x * s + arm * ((L + 0.35) / L); thin = thin and get_world_3d().direct_space_state.intersect_ray(_rayq).is_empty()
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
