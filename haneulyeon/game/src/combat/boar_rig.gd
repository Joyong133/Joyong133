class_name BoarRig extends Node3D
## Procedural gait for the four-legged boar: diagonal trot, gallop, pawing before a charge.
var sk: Skeleton3D
var mat: ShaderMaterial
var ph := 0.0
var paw := 0.0
var id := {}
var tm := 0.0

func build() -> void:
	var r: Node3D = load("res://assets/chars/boar.glb").instantiate(); add_child(r); sk = r.find_children("*", "Skeleton3D", true, false)[0]
	var mi: MeshInstance3D = r.find_children("*", "MeshInstance3D", true, false)[0]; mat = CharModel.mat_for(load("res://assets/chars/boar_body.png")); mi.material_override = mat; mi.extra_cull_margin = 1.0
	for i in sk.get_bone_count(): id[sk.get_bone_name(i)] = i

func param(k: String, v: Variant) -> void: mat.set_shader_parameter(k, v); mat.next_pass.set_shader_parameter(k, v)
func fade(x: float) -> void: param("dissolve", x); mat.next_pass.next_pass.set_shader_parameter("strength", 0.5 * (1.0 - x))
func shadow(p: Vector3, n: Vector3, k: float) -> void:
	var m: ShaderMaterial = mat.next_pass.next_pass; m.set_shader_parameter("ground_p", p); m.set_shader_parameter("ground_n", n); m.set_shader_parameter("strength", k)

func _r(b: String, x: float, y := 0.0, z := 0.0) -> void:
	var i: int = id[b]; sk.set_bone_pose_rotation(i, sk.get_bone_rest(i).basis.get_rotation_quaternion() * Quaternion.from_euler(Vector3(x, y, z)))

func tick(sp: float, dt: float) -> void:
	tm += dt; var run := clampf((sp - 4.0) / 4.0, 0.0, 1.0); var amp := clampf(sp / 3.0, 0.0, 1.0) * lerpf(0.42, 0.75, run)
	ph += dt * lerpf(6.0 + sp * 1.1, 17.0, run) * (1.0 if sp > 0.15 else 0.0)
	for l: Array in [["LeftFront", 0.0, 0.0], ["RightFront", PI, 0.5], ["LeftBack", PI, 2.7], ["RightBack", 0.0, 3.2]]:
		var a: float = ph + lerpf(l[1], l[2], run); var s := sin(a) * amp; var k := maxf(cos(a), 0.0) * amp
		if paw > 0.0 and l[0] == "RightFront": s = sin(tm * 11.0) * 0.55; k = maxf(cos(tm * 11.0), 0.0) * 0.9
		var back: bool = String(l[0]).ends_with("Back"); _r(l[0] + "Up", s); _r(l[0] + "Low", k * (1.1 if back else -1.2))
	_r("Chest", sin(ph * (1.0 if run > 0.5 else 2.0)) * 0.05 * amp * 2.0 - paw * 0.10); _r("Head", -sin(ph * 2.0) * 0.05 * amp - paw * 0.32 - run * 0.18 + sin(tm * 1.3) * 0.05 * (1.0 - amp), sin(tm * 0.7) * 0.2 * (1.0 - amp) * (1.0 - paw)); _r("Tail", 0.2, sin(tm * 6.0) * 0.4)
	var hp: int = id["Hips"]; sk.set_bone_pose_position(hp, sk.get_bone_rest(hp).origin + Vector3(0, absf(sin(ph)) * 0.05 * amp - paw * 0.03, 0))
