class_name BeastRig extends Node3D
## A creature without motion files: its bones are moved by rule. Every angle eases towards what the moment asks for.
var sk: Skeleton3D
var mi: MeshInstance3D
var mat: ShaderMaterial
var id := {}
var tm := randf() * 20.0
var now := {}                # bone -> angles at present
var off := {}                # bone -> shift at present
var act := ""                # the move that is being made
var wind := 0.0              # 0..1 while it is prepared
var hit := -1.0              # seconds since the blow began, below zero before it
var guard := 0.0             # shield before the face
var limp := 0.0              # beaten down
var heat := 1.0              # how brightly cracks and eyes burn
var _heat := 1.0

func build() -> void: pass
func tick(_sp: float, _dt: float) -> void: pass
func die(t: float) -> void: rotation.z = minf(t * 3.2, 1.45)

func load_model(n: String) -> void:
	var r: Node3D = load("res://assets/chars/%s.glb" % n).instantiate(); add_child(r); sk = r.find_children("*", "Skeleton3D", true, false)[0]
	mi = r.find_children("*", "MeshInstance3D", true, false)[0]; mat = CharModel.mat_for(load("res://assets/chars/%s_body.png" % n)); mi.material_override = mat; mi.extra_cull_margin = 1.0; mi.lod_bias = 0.35; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for i in sk.get_bone_count(): id[sk.get_bone_name(i)] = i

func param(k: String, v: Variant) -> void: mat.set_shader_parameter(k, v); mat.next_pass.set_shader_parameter(k, v)
func fade(x: float) -> void: param("dissolve", x); mat.next_pass.next_pass.set_shader_parameter("strength", 0.5 * (1.0 - x))
func shadow(p: Vector3, n: Vector3, k: float) -> void:
	var m: ShaderMaterial = mat.next_pass.next_pass; m.set_shader_parameter("ground_p", p); m.set_shader_parameter("ground_n", n); m.set_shader_parameter("strength", k)

func to(b: String, v: Vector3, k := 1.0) -> void:
	var q: Vector3 = now.get(b, Vector3.ZERO); q = q.lerp(v, k); now[b] = q; sk.set_bone_pose_rotation(id[b], Quaternion.from_euler(q))

func shift(b: String, v: Vector3, k := 1.0) -> void:
	var q: Vector3 = off.get(b, Vector3.ZERO); q = q.lerp(v, k); off[b] = q; var i: int = id[b]; sk.set_bone_pose_position(i, sk.get_bone_rest(i).origin + q)

func size(b: String, v: Vector3) -> void: sk.set_bone_pose_scale(id[b], v.max(Vector3.ONE * 0.001))

func glow(dt: float) -> void:
	_heat = lerpf(_heat, heat, 1.0 - exp(-5.0 * dt)); param("heat", _heat)

static func ease_to(rate: float, dt: float) -> float: return 1.0 - exp(-rate * dt)
