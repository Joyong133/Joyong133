class_name Npc extends Item
## Someone who lives on the island. Idles, looks at the hero, talks.
const WHO := {
	halmae = {ko = "은행나무 할매", idle = "idle", alt = ["listen", "confused"], voice = 0.86},
	hunjang = {ko = "훈장 어른", idle = "idle_b", alt = ["write", "listen"], voice = 0.74},
	beodeul = {ko = "버들", idle = "idle", alt = ["interact", "clap"], voice = 1.22},
	beomsoe = {ko = "범쇠", idle = "hammer", alt = ["idle_arms"], voice = 0.66},
	sori = {ko = "소리", idle = "idle", alt = ["dance_a", "greet", "clap"], voice = 1.42},
	bobusang = {ko = "보부상 만복", idle = "idle_arms", alt = ["greet", "idle"], voice = 0.92},
	maru = {ko = "하늘배 사공 마루", idle = "idle_arms", alt = ["greet", "idle_b", "listen"], voice = 0.96},
	hani = {ko = "하늬", idle = "idle", alt = [], voice = 1.18},
	mujin = {ko = "무진", idle = "write", alt = ["idle_b"], voice = 0.80},
	danhwi = {ko = "단휘", idle = "idle_arms", alt = ["idle_b"], voice = 0.84},
	seolha = {ko = "설하", idle = "idle_arms", alt = ["idle"], voice = 1.02},
	eunbyeol = {ko = "은별", idle = "confused", alt = ["idle", "clap"], voice = 1.34},
	yeoul = {ko = "여울", idle = "idle_arms", alt = ["idle_b", "greet"], voice = 1.10},
	deogi = {ko = "상군 할망 덕이", idle = "idle_b", alt = ["listen", "confused", "greet"], voice = 0.84},
	seokdol = {ko = "돌챙이 석돌", idle = "hammer", alt = ["idle_arms"], voice = 0.70},
	samchun = {ko = "감귤밭 삼춘", idle = "idle", alt = ["interact", "greet"], voice = 0.98},
	yeonhwa = {ko = "심방 연화", idle = "listen", alt = ["idle", "idle_b"], voice = 1.06},
	halmang = {ko = "떠돌이 할망", idle = "idle_b", alt = ["listen", "idle"], voice = 0.90},
	yeongdeung = {ko = "영등할망", idle = "idle", alt = ["listen"], voice = 0.94},
	mongdol = {ko = "몽돌이", idle = "idle", alt = ["greet", "confused", "listen", "cheer"], voice = 1.62, perch = 0.50},
	hojin = {ko = "호진", idle = "idle_arms", alt = ["idle_b", "listen"], voice = 0.78},
	gudeul = {ko = "구들할멈", idle = "idle_b", alt = ["listen", "confused", "interact"], voice = 0.82},
	daon = {ko = "다온", idle = "idle", alt = ["greet", "dance_a", "clap", "listen"], voice = 1.56, scale = 0.80, tall = 1.55},
	soebi = {ko = "산성지기 쇠비", idle = "hammer", alt = ["idle_arms"], voice = 1.00},
	mukeon = {ko = "묵언스님", idle = "pray", alt = ["listen", "idle_b"], voice = 0.62},
	mani = {ko = "어인마니", idle = "idle_arms", alt = ["confused", "listen", "greet"], voice = 0.72},
	makdong = {ko = "심마니 막동", idle = "idle_arms", alt = ["greet", "idle_b", "scratch"], voice = 0.90},
	solne = {ko = "심마니 솔네", idle = "idle", alt = ["listen", "greet", "interact"], voice = 1.12},
	dongja = {ko = "동자삼", idle = "idle", alt = ["greet", "dance_a", "cheer", "confused"], voice = 1.95, perch = 0.55},
	sobyeol = {ko = "소별왕", idle = "idle", alt = ["listen", "idle_b"], voice = 0.76},
	kkadong = {ko = "까동", idle = "idle", alt = ["greet", "confused", "listen", "cheer"], voice = 1.86, perch = 0.62, scale = 0.78}}
static var by := {}
var key := ""
var m: CharModel
var base := 0.0
var face := 0.0
var want := 0.0
var idle := "idle"
var held := false                # a conversation or a scene moves this one
var perch := 0.0                 # the little ones stand on a stone so that one can look them in the face
var stone: Node3D
var _t := 0.0
var _far := 0.0

func setup(k: String, p: Vector3, y: float, gear := true) -> Npc:
	key = k; by[k] = self; name = k.capitalize(); position = p; base = y; face = y; want = y; reach = 2.6; tall = 1.95; label = WHO[k].ko; idle = WHO[k].idle; mark = "npc"; tint = Color("ffe6a8")
	m = CharModel.make(k); add_child(m)
	if Roster.WHO.has(k):
		m.scale = Vector3.ONE * Roster.WHO[k].scale
		if gear: Gear.dress(m, k)
	elif WHO[k].has("scale"): m.scale = Vector3.ONE * float(WHO[k].scale)
	if k == "sori": tall = 1.55
	tall = WHO[k].get("tall", tall); perch = WHO[k].get("perch", 0.0)
	if perch > 0.0: stone = Props.make("perch" if G.land.cover > 0.0 else "stump"); add_child(stone); stone.scale.y = perch / 0.50; m.position.y = perch; tall = perch + 1.05
	m.rotation.y = y; m.play(idle, 0.0, 1.0, randf() * 2.0); _t = randf_range(5.0, 12.0)
	return self

func _exit_tree() -> void:
	super()
	if by.get(key) == self: by.erase(key)

func ready_for(_h: Hero) -> bool: return on and visible and not held and G.quest != null
func shown() -> bool: return visible
func use(h: Hero) -> void: G.quest.meet(self, h)

func hop_to(p: Vector3, y: float) -> void:
	## on his own feet, without the stone under him
	position = p; want = y; base = y; stone.visible = false; m.position.y = 0.0

func go(p: Vector3, y: float) -> void:
	if stone: stone.visible = true; m.position.y = perch
	position = p; base = y; face = y; want = y; m.rotation.y = y; _ground()

func _ground() -> void:
	var o := global_position; var q := PhysicsRayQueryParameters3D.create(o + Vector3(0, 1.2, 0), o - Vector3(0, 3, 0), 1); var h := get_world_3d().direct_space_state.intersect_ray(q)
	if not h.is_empty(): global_position.y = h.position.y; m.set_shadow(h.position + h.normal * 0.02, h.normal, 0.5 if G.world.lit(o.x, o.z) else 0.18)

func tick(dt: float) -> void:
	_far = global_position.distance_to(G.rig.head()); var show_ := _far < 85.0; m.visible = show_; m.process_mode = Node.PROCESS_MODE_INHERIT if show_ and _far < 48.0 else Node.PROCESS_MODE_DISABLED
	if not show_: return
	m.lod(0 if _far < 11.0 else (1 if _far < 22.0 else 2))
	if m.springs: m.springs.active = _far < 14.0
	var h := G.hero; var d := h.global_position - global_position; var near := Vector2(d.x, d.z).length() < 4.2 and absf(d.y) < 2.5
	if not held:
		want = atan2(-d.x, -d.z) if near else base
		_t -= dt
		if near and idle in ["write", "hammer", "confused"] and m.cur == idle and _t < 60.0: m.play("idle", 0.35); _t = 99.0
		elif not near and _t > 60.0: m.play(idle, 0.4); _t = randf_range(6.0, 14.0)
		elif _t <= 0.0:
			var l: Array = WHO[key].alt
			if m.cur == idle and l.size(): var a: String = l.pick_random(); m.play(a, 0.35); _t = m.length(a) * (2.0 if m.looped(a) else 1.0) - 0.3
			else: m.play(idle, 0.4); _t = randf_range(7.0, 15.0)
	face = lerp_angle(face, want, 1.0 - exp(-5.0 * dt)); m.rotation.y = face
	if m.look: m.look.on = near or held; if not held: m.look.target = h.global_position + Vector3(0, 1.5, 0)
