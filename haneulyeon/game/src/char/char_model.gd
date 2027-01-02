class_name CharModel
extends Node3D
## Visual side of every humanoid: mesh, toon materials, animation, springs, face, head look, weapon in hand.

const DIR := "res://assets/chars/"
static var _json := {}
static var _lib: AnimationLibrary
static var _props := {}

var nm := ""
var skel: Skeleton3D
var ap: AnimationPlayer
var mats: Array[ShaderMaterial] = []
var shadow_mats: Array[ShaderMaterial] = []
var face: MeshInstance3D
var springs: SpringBoneSimulator3D
var look: HeadLook
var cur := ""
var hand_r: BoneAttachment3D
var hand_l: BoneAttachment3D
var back: BoneAttachment3D
var held := {}
var hip := 1.0
var eyes := 1.42                 # height of the eyes, for those who look at this one
var puppet: Puppet               # moved by rule instead of motion files
var _expr := {}
var _expr_t := {}
var _blink := 2.0
var _talk := 0.0
var _vis_t := 0.0
var _flash := 0.0
var _lod := 0
const DETAIL := 0.28
var _chain: Array = []          # [material, outline, shadow] of every part, for the detail levels

static func shader(n: String) -> Shader:
	return load("res://shaders/%s.gdshader" % n)

static func mat_for(tex: Texture2D, is_face := false, shadow := true) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = shader("char_face" if is_face else "char_toon"); m.set_shader_parameter("albedo_tex", tex)
	var o := ShaderMaterial.new(); o.shader = shader("char_outline"); o.set_shader_parameter("albedo_tex", tex)
	m.next_pass = o
	if shadow:
		var s := ShaderMaterial.new(); s.shader = shader("char_shadow"); o.next_pass = s
	return m

static func make(n: String, use_springs := true, shadow := true) -> CharModel:
	var c := CharModel.new(); c.nm = n; c.name = n.capitalize()
	var root: Node3D = load(DIR + n + ".glb").instantiate()
	c.add_child(root)
	c.skel = root.find_children("*", "Skeleton3D", true, false)[0]
	c.hip = c.skel.get_bone_global_rest(c.skel.find_bone("Hips")).origin.y
	c.skel.motion_scale = c.hip
	for mi: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var key := String(mi.name).to_lower()
		var is_face := key == "face"
		var tp := DIR + "%s_%s.png" % [n, key]
		if not ResourceLoader.exists(tp): tp = DIR + "%s_body.png" % n
		var m := mat_for(load(tp), is_face, shadow and not is_face)
		if key == "hair": m.set_shader_parameter("shine", Color(Color(String(info(n).get("shine", "#ffffff"))), 0.8))
		mi.material_override = m
		mi.extra_cull_margin = 0.3; mi.lod_bias = DETAIL       # half the triangles at the usual distance behind the hero, everything in a close-up. (A viewer inside the box gets everything, so the box must not be wide)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		c.mats.append(m); c._chain.append([m, m.next_pass, m.next_pass.next_pass])
		if m.next_pass.next_pass: c.shadow_mats.append(m.next_pass.next_pass)
		if is_face: c.face = mi
	c.ap = AnimationPlayer.new(); c.ap.name = "AP"; c.skel.get_parent().add_child(c.ap)
	c.ap.root_node = NodePath("..")
	c.ap.playback_default_blend_time = 0.15
	if _lib == null: _lib = load("res://assets/anim/human.res")
	if c.skel.find_bone("LeftUpperArm") >= 0: c.ap.add_animation_library("", _lib)
	if info(n).get("puppet", false): c.puppet = Bird.new() if info(n).get("bird", false) else Puppet.new(); c.skel.add_child(c.puppet); c.look = c.puppet; c.eyes = 0.56
	elif use_springs: c._make_springs()
	return c

static func info(n: String) -> Dictionary:
	if not _json.has(n):
		var p := DIR + n + ".json"
		_json[n] = JSON.parse_string(FileAccess.get_file_as_string(p)) if FileAccess.file_exists(p) else {}
	return _json[n]

func _make_springs() -> void:
	var list: Array = info(nm).get("springs", [])
	if list.is_empty(): return
	look = HeadLook.new(); skel.add_child(look)
	var s := SpringBoneSimulator3D.new(); s.name = "Springs"
	springs = s
	skel.add_child(s)
	var cols := {}; var wide: float = 0.62 if list.any(func(q): return String(q.name).begins_with("chima")) else 1.0      # a full-length skirt hangs clear of the legs
	for d in [["LeftUpperLeg", 0.115, 0.56, Vector3(0, -0.17, 0), "legs"], ["RightUpperLeg", 0.115, 0.56, Vector3(0, -0.17, 0), "legs"],
			["LeftLowerLeg", 0.078, 0.42, Vector3(0, -0.2, 0), "legs"], ["RightLowerLeg", 0.078, 0.42, Vector3(0, -0.2, 0), "legs"],
			["UpperChest", 0.095, 0.24, Vector3(0, 0.0, 0.012), "back"], ["Spine", 0.09, 0.22, Vector3(0, 0.02, 0.01), "back"], ["Hips", 0.105, 0.24, Vector3(0, -0.03, 0.015), "back"]]:
		if skel.find_bone(d[0]) < 0: continue
		var cc := SpringBoneCollisionCapsule3D.new()
		cc.name = "Col" + d[0]
		s.add_child(cc)
		cc.bone_name = d[0]; cc.radius = d[1] * (wide if d[4] == "legs" else 1.0); cc.height = d[2]; cc.position_offset = d[3]
		cols[d[0]] = [cc, d[4]]
	s.setting_count = list.size()
	for i in list.size():
		var q: Dictionary = list[i]
		s.set_root_bone_name(i, q.root); s.set_end_bone_name(i, q.end)
		s.set_extend_end_bone(i, true); s.set_end_bone_direction(i, SkeletonModifier3D.BONE_DIRECTION_FROM_PARENT); s.set_end_bone_length(i, 0.05)
		var hair := false
		for pre in ["pony", "hb", "side", "hime", "bob", "braid", "ear"]: hair = hair or String(q.name).begins_with(pre)
		s.set_stiffness(i, float(q.stiffness) * (2.2 if hair else 1.15)); s.set_drag(i, float(q.drag)); s.set_gravity(i, float(q.gravity) * (0.45 if hair else 1.0)); s.set_radius(i, float(q.get("radius", 0.012)))
		s.set_enable_all_child_collisions(i, false)
		var want: String = q.get("collide", "")
		var use := []
		for k in cols:
			if cols[k][1] == want: use.append(cols[k][0])
		s.set_collision_count(i, use.size())
		for k in use.size(): s.set_collision_path(i, k, s.get_path_to(use[k]))

func has(anim: String) -> bool:
	return puppet != null or ap.has_animation(anim)

func looped(anim: String) -> bool:
	return puppet.looped(anim) if puppet else (ap.has_animation(anim) and ap.get_animation(anim).loop_mode != Animation.LOOP_NONE)

func play(anim: String, blend := 0.15, speed := 1.0, from := -1.0, restart := false) -> void:
	if puppet: puppet.start(anim, speed, restart); cur = anim; return
	if cur == anim and not restart:
		ap.speed_scale = speed; return
	if not ap.has_animation(anim): return
	cur = anim
	if restart and ap.current_animation == anim: ap.stop(true)
	ap.play(anim, blend, 1.0)
	ap.speed_scale = speed
	if blend <= 0.0: _settle = 2
	if from >= 0.0: ap.seek(from, false)

func length(anim: String) -> float:
	if puppet: return Puppet.LEN.get(anim, 2.0)
	return ap.get_animation(anim).length if ap.has_animation(anim) else 0.5

func time() -> float:
	if puppet: return puppet.t
	return ap.current_animation_position if ap.is_playing() else length(cur)

func set_shadow(p: Vector3, n: Vector3, k := 0.5) -> void:
	for m in shadow_mats:
		m.set_shader_parameter("ground_p", p); m.set_shader_parameter("ground_n", n); m.set_shader_parameter("strength", k)

func param(k: String, v: Variant) -> void:
	for q: Array in _chain:
		if not q[0] in mats: continue
		q[0].set_shader_parameter(k, v)
		if q[1]: q[1].set_shader_parameter(k, v)

func clear_near(d: float) -> void:
	## body, clothes and weapon vanish within this distance of the eyes
	for q: Array in _chain:
		q[0].set_shader_parameter("near_cut", d)
		if q[1]: q[1].set_shader_parameter("near_cut", d)
	var g: Dictionary = get_meta("gear", {})
	for k in ["string", "arrow"]:
		if g.has(k): var m: ShaderMaterial = g[k].material_override; m.set_shader_parameter("near_cut", d); m.next_pass.set_shader_parameter("near_cut", d)

func flash(c := Color.WHITE, k := 0.85) -> void:
	_flash = k; param("flash_col", Color(c, k))

func dissolve(x: float) -> void:
	param("dissolve", x)
	for m in shadow_mats: m.set_shader_parameter("strength", 0.5 * (1.0 - x))

func express(e: String, w := 1.0, only := true) -> void:
	if puppet: puppet.mood = e if w > 0.0 else ""; return
	if only:
		for k in _expr_t: _expr_t[k] = 0.0
	if e != "": _expr_t[e] = w

func talk(sec: float) -> void:
	_talk = sec
	if puppet: puppet.voice = sec

var _was := Transform3D(Basis.IDENTITY, Vector3.INF)
var _settle := 0                 # frames for which cloth and hair start again from rest
func _process(dt: float) -> void:
	if springs:
		var g := global_transform
		if g.origin.distance_squared_to(_was.origin) > 2.0 or g.basis.z.dot(_was.basis.z) < 0.3 * g.basis.z.length_squared(): _settle = 2
		_was = g
		if _settle > 0: _settle -= 1; springs.reset()
	if _flash > 0.0:
		_flash = maxf(_flash - dt * 6.0, 0.0)
		param("flash_col", Color(1, 1, 1, _flash))
	if face == null or not visible: return
	_blink -= dt
	var b := 0.0
	if _blink < 0.0:
		b = clampf(1.0 - absf(_blink + 0.08) / 0.08, 0.0, 1.0)
		if _blink < -0.16: _blink = randf_range(1.6, 5.0)
	_shape("blink", b * (1.0 - _expr.get("eyejoy", 0.0) - 0.6 * _expr.get("joy", 0.0)))
	for k in _expr_t:
		_expr[k] = lerpf(_expr.get(k, 0.0), _expr_t[k], 1.0 - exp(-dt * 10.0)); _shape(k, _expr[k])
	if _talk > 0.0:
		_talk -= dt; _vis_t -= dt
		if _vis_t <= 0.0:
			_vis_t = randf_range(0.07, 0.14)
			for k in ["a", "i", "u", "e", "o"]: _expr_t[k] = 0.0
			if _talk > 0.0: _expr_t[["a", "i", "u", "e", "o", "a"].pick_random()] = randf_range(0.25, 0.7)

func _shape(k: String, w: float) -> void:
	var i := face.find_blend_shape_by_name(k)
	if i >= 0: face.set_blend_shape_value(i, clampf(w, 0.0, 1.0))

func track(w: MeshInstance3D) -> void:
	## a worn or held piece follows the model's shadow plane and detail level
	var m: ShaderMaterial = w.material_override; _chain.append([m, m.next_pass, m.next_pass.next_pass]); shadow_mats.append(m.next_pass.next_pass)

func detail(k: float) -> void:
	## 1 as in play; less for scenes with many people, where everybody stays a little simpler
	for m: MeshInstance3D in find_children("*", "MeshInstance3D", true, false): m.lod_bias = DETAIL * k

func lod(k: int) -> void:
	## 0 everything, 1 without the projected shadow, 2 without outline
	if k == _lod: return
	_lod = k
	for q: Array in _chain:
		if q[1]: q[1].next_pass = q[2] if k < 1 else null
		q[0].next_pass = q[1] if k < 2 else null

func attach(bone: String) -> BoneAttachment3D:
	var a := BoneAttachment3D.new(); a.bone_name = bone; skel.add_child(a); return a

static func weapon(n: String) -> MeshInstance3D:
	## a prop from weapons.glb, or one with its own file (club, talmask, antlers, pearl)
	var own := ResourceLoader.exists(DIR + n + ".glb"); var tex := DIR + (n if own else "weapons") + ".png"
	if not _props.has(n):
		var root: Node3D = load(DIR + (n if own else "weapons") + ".glb").instantiate()
		for x: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false): _props[String(x.name)] = x.mesh
		root.free()
	var m := MeshInstance3D.new(); m.mesh = _props[n]; m.name = n
	m.material_override = mat_for(load(tex), false, true)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.lod_bias = DETAIL
	return m

# grip frames: weapon +Y along the thumb side, edge (-Z) along the knuckles
const GRIP_R := Transform3D(Vector3(0, 1, 0), Vector3(0, 0, -1), Vector3(-1, 0, 0), Vector3(0.082, -0.030, -0.004))
const GRIP_L := Transform3D(Vector3(0, -1, 0), Vector3(0, 0, -1), Vector3(1, 0, 0), Vector3(-0.082, -0.030, -0.004))

func hold(n: String, left := false, xf := Transform3D.IDENTITY) -> MeshInstance3D:
	var w := weapon(n)
	if left:
		if hand_l == null: hand_l = attach("LeftHand")
		hand_l.add_child(w); w.transform = GRIP_L * xf
	else:
		if hand_r == null: hand_r = attach("RightHand")
		hand_r.add_child(w); w.transform = GRIP_R * xf
	held[n] = w; track(w)
	return w
