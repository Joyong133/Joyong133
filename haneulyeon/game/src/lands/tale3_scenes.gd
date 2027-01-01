extends Story
## The scenes of the third tale, laid out by hand. What happens between them is told in tale3.gd.

func Y(k: String) -> float: return deg_to_rad(G.world.marks.npc[k][3] + 180.0)
func spot(k: String) -> Vector3: var a: Array = G.world.marks.spot[k]; return Vector3(a[0], a[1], a[2])
func snow(k: float, sharp := 1.0, now := false) -> void: if Frost.on: Frost.on.weather(k, now, sharp)
func down(p: Vector3, up := 1.5) -> Vector3: return Vector3(p.x, Props.top(p.x, p.z, p.y + up), p.z)          # what one stands on there
func yaw_to(a: Vector3, b: Vector3) -> float: return atan2(a.x - b.x, a.z - b.z)

func weather_to(k: float, secs: float, north := -1.0) -> void:
	## the sky changes while the game stands still
	var f := Frost.on; var a := f.storm; var b: float = G.world.aurora; var t := 0.0; if north < 0.0: north = b
	while t < secs:
		await frame(); t += get_process_delta_time(); var x := smoothstep(0.0, 1.0, t / secs); f.storm = lerpf(a, k, x); G.world.storm = f.storm; G.world.aurora = lerpf(b, north, x); G.world.set_hour(G.world.hour)
	f.force = k

# ------------------------------------------------------------------ stage
func see(e: Vector3, to: Vector3, low := 0.16) -> void:
	## the viewer stands there and looks that way
	var tk: Talk = G.main.talk; tk.eye = e; tk.mid = to; G.rig.stand(e, to - Vector3(0, low, 0)); tk._place(); _step_out(e, to); _open_up(e)
func _step_out(e: Vector3, to: Vector3) -> void:
	## nobody stands hidden behind somebody else: companions further back take half a step to the side
	var tk: Talk = G.main.talk; var v := Vector2(to.x - e.x, to.z - e.z).angle(); var seen: Array[Vector2] = []; var l: Array = tk.cast.values().filter(func(m): return is_instance_valid(m) and m is CharModel)
	l.sort_custom(func(a, b): return a.global_position.distance_squared_to(e) < b.global_position.distance_squared_to(e))
	for m: CharModel in l:
		var d := Vector2(m.global_position.x - e.x, m.global_position.z - e.z); var r := maxf(d.length(), 0.3); var t := wrapf(d.angle() - v, -PI, PI); var w := 0.27 / r
		if absf(t) > 0.95 or m.global_position.y > e.y + 2.0: continue
		if m in tk._extra and not m.has_meta("sit"):
			var s := 1.0 if t >= 0.0 else -1.0; var n := t
			for k in 3:
				for q in seen:
					if absf(n - q.x) < w + q.y: n = q.x + (signf(n - q.x) if absf(n - q.x) > 0.02 else s) * (w + q.y) * 1.02
			if absf(n - t) > 0.01 and absf(n - t) * r < 0.95:
				var p := Talk.firm(e + Vector3(cos(v + n), 0, sin(v + n)) * r + Vector3(0, m.global_position.y - e.y, 0), 1.5)
				if absf(p.y - m.global_position.y) < 0.6: m.global_position = p; tk._ground(m); t = n
		seen.append(Vector2(t, w))
func _open_up(e: Vector3) -> void:
	## as on a stage: whoever would be seen from the side turns a little towards the viewer
	var c: Dictionary = G.main.talk.cast; var h := G.hero
	for n: String in c:
		var m = c[n]; if not is_instance_valid(m) or not m is CharModel or m.has_meta("sit"): continue
		var q: Npc = Npc.by[n] if Npc.by.has(n) and Npc.by[n].m == m else null; var y: float = h.face if n == h.cur else (q.want if q else m.rotation.y); var d: Vector3 = e - m.global_position; var a := wrapf(atan2(-d.x, -d.z) - y, -PI, PI)
		if absf(a) < 1.0 or absf(a) > 1.8 or Vector2(d.x, d.z).length() > 6.0: continue
		y += signf(a) * minf(absf(a) - 1.0, 0.62)
		if n == h.cur: h.face = y; h._pose()
		elif q: q.want = y; q.face = y; m.rotation.y = y
		else: m.rotation.y = y
func cut(e: Vector3, to: Vector3, s := 0.25) -> void:
	G.main.talk._want = 0.0; await G.rig.fade(1.0, s); see(e, to); await G.rig.fade(0.0, s)

func put(n: String, p: Vector3, to: Vector3, clip := "") -> CharModel:
	## somebody of the cast takes another place
	var tk: Talk = G.main.talk; var m: CharModel = tk.cast.get(n); if m == null: return null
	p = Talk.firm(p, 1.5); var r := yaw_to(p, to); var h := G.hero
	if n == h.cur: h.global_position = p; h.face = r; h._pose(); h.safe_pos = p; h._shadow()
	elif Npc.by.has(n) and Npc.by[n].m == m: Npc.by[n].go(p, r); Npc.by[n].held = true
	else: m.global_position = p; m.rotation.y = r; tk._ground(m)
	if clip != "": m.play(clip, 0.0)
	return m

func bring(n: String, p: Vector3, to: Vector3, clip := "idle") -> CharModel:
	## a villager comes on stage; where he lives is set right when the tale goes on
	p = Talk.firm(p, 1.5); var q: Npc = G.main.places.person(n, p, yaw_to(p, to)); q.held = true; q.m.visible = true; q.m.process_mode = Node.PROCESS_MODE_INHERIT; q.m.lod(0); q.m.play(clip, 0.0); G.main.talk.cast[n] = q.m; G.main.talk._crowd(); return q.m

func sit(n: String, clip := "sit_ground") -> void:
	var m: CharModel = G.main.talk.cast.get(n)
	if m: m.set_meta("sit", clip); m.play(clip, 0.0, 1.0, randf() * 2.0)
func stand_up() -> void: for m in G.main.talk.cast.values(): if is_instance_valid(m) and m is CharModel and m.has_meta("sit"): m.remove_meta("sit")

func ring(l: Dictionary, c: Vector3, to: Vector3) -> void:
	## the companions where the viewer needs them; whoever is not with us leaves a gap
	for n: String in l:
		if G.main.talk.cast.has(n): put(n, c + Vector3(l[n].x, 0, l[n].y), to).visible = true

func party(hp: Vector3, r: Vector3, back: Vector3, look_at_: Vector3, skip := []) -> void:
	## the companions around the hero
	var tk: Talk = G.main.talk; var i := 0
	for n: String in G.st.party:
		if n == "hani" or n in skip: continue
		tk.add(n, hp + r * [-1.15, 1.25, -2.25, 2.35, -3.3, 3.4][mini(i, 5)] + back * [0.35, 0.45, 0.95, 1.0, 0.5, 0.6][mini(i, 5)], look_at_); i += 1

func leave() -> void:
	## everybody off the stage, under the closed curtain
	var tk: Talk = G.main.talk; stand_up()
	for n in tk._extra: n.queue_free()
	tk._extra.clear(); tk.cast.clear(); tk.mouths.clear()

func begin(music := "", sec_ := 0.3) -> void:
	## the curtain falls and the stage is ours
	while _busy: await frame()
	_busy = true; var h := G.hero; var tk: Talk = G.main.talk
	while not h.alive(): await sec(0.1)
	G.paused = true; G.ctl.clear(); await G.rig.fade(1.0, sec_); tk.open = true; h.velocity = Vector3.ZERO; h.kite.visible = false; h.at_ease()
	if h.state != Hero.GROUND: h._state(Hero.GROUND)
	if h.cur != "hani": h.hp.hani = maxf(h.hp.hani, 1.0); h.swap("hani", true)
	Gear.draw(h.model, false); h._armed = 0.0; h.model.play("idle", 0.0); tk.cast = {hani = h.model}; if music != "": Sfx.music(music, 0.8)
func finish(p := Vector3.INF, yaw := 0.0) -> void:
	## the curtain falls again, play goes on
	var tk: Talk = G.main.talk; tk._want = 0.0; await G.rig.fade(1.0, 0.3); stand_up(); await tk.close(false)
	if p != Vector3.INF: G.hero.teleport(p, yaw); G.rig.snap_to(p, yaw)
	_busy = false; await G.rig.fade(0.0, 0.35)

# ------------------------------------------------------------------ 1막  여름 없는 산
func _arrive() -> void:
	_busy = true; G.paused = true; G.rig.cover(1.0); snow(0.55, 0.0, true); await sec(0.3)
	for t: String in ["하늘바다 북쪽 끝, 여름에도 봉우리에 흰 모자를 쓴 산이 있다.", "산사람들은 그 산의 주인을 산군이라 불렀다.\n범이 산을 지키면, 산은 사람을 지킨다고 했다.", "그런데 올해는, 여름이 오지 않았다."]: await G.main.caption(t, 3.8)
	var tk: Talk = G.main.talk; await pier(10.0)
	await say([
		["maru", "흰나루다! 콜록, 아니, 에취! 한여름에 돛대에 고드름이 열렸어!", "sorrow"], ["eunbyeol", "달에는 이런 거 안 내려! 떡가루 같아! 먹어 봐도 돼?", "joy"], ["danhwi", "먹지 마.", ""], ["yeoul", "…이거, 아무 맛도 안 나.", "sorrow"], ["danhwi", "…먹지 말라니까.", "angry"],
		["seolha", "눈은 원래 소리를 덮어. 그런데 이 눈은… 소리를 숨기고 있어.", ""], ["mujin", "석 달을 내렸다더니, 길이고 이정표고 죄다 묻혔구려.", "sorrow"],
		["maru", "아, 그리고 하나만! 눈보라 속에서 누가 이름을 부르거든… 대답하지 말래. 나루지기가 그 말만 하고 문을 닫더라고.", "sorrow"], ["hani", "이름을… 부른다고요?", "surprised"]])
	var s: Array = G.world.marks.spawn; var p := at(s[0], s[2]); await G.rig.fade(1.0, 0.5); await tk.close(false); G.hero.teleport(p, deg_to_rad(s[3] + 180.0)); G.rig.snap_to(p, G.hero.face); _busy = false; await G.rig.fade(0.0, 0.5); G.hud.toast("3장  흰뫼", "1막  여름 없는 산", "", 4.5)

const EDGE := Vector2(86.8, 268.4)                # one more step and there is only sky
const VOID := Vector2(81.5, 279.5)
func _edge(lamp: Node3D) -> void:
	## a shot out of the storm, and no ground where the light was
	while _busy: await frame()
	var p := lamp.global_position; Sfx.play("gun_big", G.hero.global_position, 2.0); Fx.blast(p, Color("fff6e0"), 2.2); Fx.light(p, Color("ffe0a0"), 14.0, 0.4); G.rig.shake = 0.35; G.rumble("both", 0.8, 0.2)
	for i in 3: Fx.motes(p, Color(0.95, 0.97, 1.0), 3, 1.6, 0.55, 2.4, 0.5, "motes", false)
	lamp.queue_free(); G.hero.velocity = Vector3.ZERO; G.paused = true; await sec(0.45); await begin("still", 0.2)
	var tk: Talk = G.main.talk; var f := Vector3(VOID.x - EDGE.x, 0, VOID.y - EDGE.y).normalized(); var s := Vector3(-f.z, 0, f.x); var o := at(EDGE.x, EDGE.y) + f * 0.2; var j := o - f * 4.0 - s * 0.9; snow(0.72, 0.0, true)
	tk.alias = {hojin = "낯선 사냥꾼"}; put("hani", o, o + f); var m := bring("hojin", j, o + f * 4.0, "rifle_idle"); Gear.draw(m, true); m.set_meta("sit", "rifle_idle"); tk.cast.hani.express("surprised", 0.9)
	see(o + f * 1.9 - s * 0.9 + Vector3(0, 1.50, 0), o - f * 1.6 + s * 0.05 + Vector3(0, 1.38, 0)); await G.rig.fade(0.0, 0.35)
	await say([["hojin", "거기 서.", "angry"], ["hojin", "발밑을 봐.", ""]]); tk._want = 0.0; await G.rig.fade(1.0, 0.25); snow(0.22, 0.0, true); G.rig.stand(o - f * 0.35 + s * 0.95 + Vector3(0, 1.72, 0), o + f * 3.2 + s * 0.5 - Vector3(0, 0.4, 0)); Sfx.play("whoosh", o + f * 3.0, 0.0, 0.7); await G.rig.fade(0.0, 0.3)
	for i in 3: Fx.motes(o + f * (2.0 + 0.2 * i) + s * (i - 0.5) * 0.5, Color(0.95, 0.97, 1.0, 0.9), 3, 1.8, 0.35, 0.8, 2.2, "motes", false)
	await sec(2.4); snow(0.72, 0.0, true); await cut(o + f * 1.9 - s * 0.9 + Vector3(0, 1.50, 0), o - f * 1.6 + s * 0.05 + Vector3(0, 1.38, 0)); await say([["hani", "길이… 없어요?!", "surprised"], ["hojin", "한 발만 더 갔으면 하늘이다. …누구 목소리였지?", ""]])
	await G.rig.fade(1.0, 0.25); m.remove_meta("sit"); Gear.draw(m, false); var k := o - f * 3.1; put("hani", k, k - f); put("hojin", k - f * 1.65, k, "idle_arms"); var i := 0
	for n: String in ["seolha", "eunbyeol", "danhwi", "mujin"]: if has(n): tk.add(n, k + f * [0.55, 0.75, 1.5, 1.7][i] + s * [-0.95, 0.65, -0.35, 1.5][i], k - f * 1.65); i += 1
	see(k - f * 0.5 + s * 2.55 + Vector3(0, 1.50, 0), k - f * 0.55 + Vector3(0, 1.30, 0)); await G.rig.fade(0.0, 0.25)
	await say([["hani", "할아버지요. …돌아가신 할아버지.", "sorrow"], ["hojin", "제일 듣고 싶은 목소리로 부르거든. 그놈은 제 목소리가 없어서, 남의 걸 훔쳐 쓴다.", ""], ["seolha", "그놈이라니? 사람이야?", ""], ["hojin", "이름을 부르지 마라. 부르면 온다.", "angry"],
		["hojin", "따라와. 내 발자국만 밟고, 누가 불러도 대답하지 말고.", ""], ["eunbyeol", "저 아저씨 무섭다…", "sorrow"], ["hojin", "들린다.", ""]])
	await finish(k, yaw_to(k, k - f)); snow(0.72, 0.25); Sfx.music("", 1.5)

func _opens() -> void:
	## the clouds tear, and there lies the valley
	await begin("", 0.4); var tk: Talk = G.main.talk; G.hero.model.visible = false; G.world.set_hour(17.3); snow(0.0, 0.0, true); G.rig.stand(Vector3(66.0, 62.0, 152.0), Vector3(-110.0, 40.0, 60.0)); Sfx.music("hearth", 1.2); await G.rig.fade(0.0, 0.9); await sec(4.6)
	await G.rig.fade(1.0, 0.4); G.hero.model.visible = true; tk.open = false; _busy = false; snow(-1.0)

# ------------------------------------------------------------------ 3막  호랑이 장갑
class Pale extends Node3D:
	## the white one, far away: it only stands there
	var rig: JangsanRig
	var k := 1.0
	var want := 0.0
	func _ready() -> void: rig = JangsanRig.new(); add_child(rig); rig.build(); rig.scale = Vector3.ONE * 1.5; rig.anger = 0.3; rig.fade(1.0)
	func _process(dt: float) -> void: k = move_toward(k, want, dt * 0.7); rig.tick(0.0, dt); rig.fade(k); rig.gaze = G.rig.head()

const DAON := Vector2(48.4, 35.6)                 # beside the stone tiger on the islet
func _tiger_child() -> void:
	## 다온 on her island, and who called her there
	while _busy: await frame()
	_busy = true; var tk: Talk = G.main.talk; var n: Npc = Npc.by["daon"]; await tk.stage(n, ["hojin", "eunbyeol", "seolha"].filter(func(x): return has(x)), true, "hani")
	await say([["daon", "어흥! …어? 호진 아저씨!", "joy", "cheer"], ["hojin", "다친 데는.", ""], ["daon", "없어! 내가 어흥 하니까 늑대가 못 올라왔어!", "joy"], ["eunbyeol", "우와, 진짜 호랑이인 줄 알았어!", "joy"], ["hani", "다온아, 왜 혼자 여기까지 왔어?", "sorrow"], ["daon", "엄마가 불렀어. 얼음 건너로 오라고. 근데… 가까이 가면 자꾸 멀어져.", "sorrow"]])
	Sfx.music("still", 1.0); tk._want = 0.0; await sec(0.5); await say([["누군가의 목소리", "다온아— 엄마 춥다— 이리 온—"], ["daon", "엄마…!", "surprised"], ["hojin", "듣지 마.", "angry"]])
	var o := n.global_position; var far := at(99.0, 21.0); var d := (far - o); d.y = 0; d = d.normalized(); var s := Vector3(-d.z, 0, d.x); var g := Pale.new(); tk._want = 0.0; await G.rig.fade(1.0, 0.3); G.main.places.add_child(g); g.global_position = far; g.rig.rotation.y = yaw_to(far, o); var f0 := Frost.on.storm; snow(0.46, 0.0, true); var e := tk.eye; var m := tk.mid
	see(far - d * 15.0 + s * 2.2 + Vector3(0, 2.6, 0), far + Vector3(0, 1.3, 0)); await G.rig.fade(0.0, 0.5); Sfx.play("lure", far, 0.0); await sec(1.5); await say([["seolha", "저기… 하얀 게 서 있어. 사람이 아니야.", "surprised"], ["hojin", "장산범.", "angry"]])
	tk._want = 0.0; g.want = 1.0; await sec(1.7); await G.rig.fade(1.0, 0.25); g.queue_free(); snow(f0, 1.0, true); snow(-1.0); see(e, m); await G.rig.fade(0.0, 0.3); Sfx.music("", 1.0)
	await say([["daon", "…우리 엄마는 나 부를 때 '이리 온' 안 해. '야, 강아지!' 그래.", "sorrow"], ["hojin", "똑똑하군. 네가 이겼다.", "smile"], ["daon", "아저씨, 엄마 데리러 갈 거지? 이거 가져가. 내가 뜬 장갑이야. 못생겨서 나밖에 못 만들어.", ""],
		["daon", "까동이가 물어다 준 편지에, 엄마는 이제 목소리는 안 믿는댔어. 이거 보여 줘야 돼!", "angry"], ["hani", "꼭 전해 줄게. 약속.", "smile"], ["daon", "썰매도 빌려줄게! 아저씨 집 뒤 언덕에서 타면 진짜 빨라!", "joy", "cheer"]])
	tk.dark = func(): G.main.places.person("daon", at(DAON.x, DAON.y), yaw_to(at(DAON.x, DAON.y), at(38, 42)))
	await tk.close(); _busy = false; G.st.flags.l3_mitten = true; G.hud.feed("mend", "코 빠진 장갑", Color("ffd0a0"))

# ------------------------------------------------------------------ 5막  범마루산성
func _gate() -> void:
	## she has heard too many voices at this door
	await begin("still"); var tk: Talk = G.main.talk; var g: Array = G.world.marks.spot.gate; var c := Vector3(g[0], g[1], g[2]); var a := deg_to_rad(g[3]); var f := Vector3(sin(a), 0, cos(a)); var s := Vector3(f.z, 0, -f.x); var o := at(-140.9, -89.3); snow(0.42, 0.0, true)
	var top := c + f * 2.05 + s * 1.0; top.y = Props.top(top.x, top.z, c.y + 6.3); put("hani", o, top); const BY := {hojin = Vector2(-142.1, -90.4), danhwi = Vector2(-143.4, -89.5), seolha = Vector2(-142.9, -91.7), eunbyeol = Vector2(-144.3, -91.0), mujin = Vector2(-145.4, -90.0), yeoul = Vector2(-145.3, -92.1)}
	for n: String in BY: if has(n): tk.add(n, at(BY[n].x, BY[n].y), top)
	var b := bring("soebi", top, o); var sb: Npc = Npc.by["soebi"]; sb.global_position = top; sb.m.set_shadow(top + Vector3(0, 0.02, 0), Vector3.UP, 0.4); b.set_meta("sit", "idle_arms"); b.play("idle_arms", 0.0); see(top + f * 3.7 + s * 1.1 + Vector3(0, 0.30, 0), top + s * 0.1 + Vector3(0, 1.02, 0)); await G.rig.fade(0.0, 0.4)
	await say([["soebi", "거기 멈춰라! 한 발만 더 오면 쏜다!", "angry"], ["hani", "저희는 너와골에서 왔어요! 수상한 사람이 아니에요!", "surprised"], ["soebi", "다들 그렇게 말하지. 어제는 우리 딸 목소리로 문을 두드리더라. 목소리로는 이 문 안 열어.", "angry"], ["hojin", "쇠비. 나다.", ""], ["soebi", "호진이 목소리도 사흘 전에 왔다 갔어. 더 비슷했고.", "angry"]])
	await cut(at(-139.0, -90.5) + Vector3(0, 1.52, 0), at(-141.6, -89.9) + Vector3(0, 1.38, 0)); await say([["hojin", "…", "sorrow"], ["danhwi", "더 비슷했다는데.", "fun"]])
	tk._want = 0.0; var ml := Props.make("mitten"); var hand := (tk.cast.hani as CharModel).attach("RightHand"); hand.add_child(ml); ml.scale = Vector3.ONE * 1.25; ml.position = Vector3(0, 0.05, -0.03); await say([["hani", "잠깐만요! 목소리가 아니라, 이걸 봐 주세요.", "surprised", "greet"]])
	tk._want = 0.0; await G.rig.fade(1.0, 0.25); see(top + f * 1.85 + s * 0.5 + Vector3(0, 1.46, 0), top + Vector3(0, 1.38, 0)); await G.rig.fade(0.0, 0.25); await say([["soebi", "…그 코 빠진 장갑.", "surprised"], ["soebi", "이렇게 코를 빠뜨리는 애는, 세상에 하나뿐이지.", "sorrow"], ["hani", "다온이가 전해 달래요. 엄마 목소리한테 안 속았다고요.", "smile"], ["soebi", "…그 강아지가.", "sorrow"]])
	tk._want = 0.0; await G.rig.fade(1.0, 0.3); ml.queue_free(); b.remove_meta("sit"); var q := c + f * 3.5; put("soebi", q, o, "idle"); var hq := o + (q - o).normalized() * 0.2; see(at(-139.0, -87.9) + Vector3(0, 1.5, 0), (q + hq) * 0.5 + Vector3(0, 1.34, 0)); await G.rig.fade(0.0, 0.3)
	await say([["soebi", "들어와! 빨리! 놈들이 너희 뒤를 밟았어!", "angry"], ["hojin", "문을 닫을 틈은 없겠군. 안에서 막는다.", ""]]); await finish(c - f * 9.0, a + PI)

func _by_the_fire() -> void:
	## night in the fortress. She has carried it for ten years
	await begin("", 0.5); var tk: Talk = G.main.talk; G.world.aurora = 0.0; G.world.set_hour(21.4); snow(0.0, 0.0, true); var c := Vector3(-135.0, 66.0, -116.5); var at_ := func(x: float, z: float) -> Vector3: return c + Vector3(x, 0, z)
	put("hani", at_.call(1.55, 1.25), c); sit("hani"); bring("soebi", at_.call(-1.75, 0.35), c); sit("soebi"); var l := {hojin = Vector2(-1.25, -1.25), mujin = Vector2(2.25, -1.55), seolha = Vector2(2.95, 0.55), danhwi = Vector2(-2.75, -1.55), eunbyeol = Vector2(0.30, 1.80), yeoul = Vector2(-1.65, 2.05)}
	for n: String in l: if has(n): tk.add(n, at_.call(l[n].x, l[n].y), c); if n != "danhwi": sit(n)
	var bed: Node3D = null
	if has("eunbyeol"): sit("eunbyeol", "sleep"); var z: CharModel = tk.cast.eunbyeol; bed = Props.make("quilt"); G.main.places.add_child(bed); bed.global_transform = Transform3D(Basis(Vector3.UP, z.rotation.y), z.global_position)
	see(at_.call(2.35, 3.35) + Vector3(0, 1.16, 0), at_.call(-0.7, -0.7) + Vector3(0, 0.95, 0)); Sfx.music("lullaby", 1.0); await G.rig.fade(0.0, 1.0); await sec(1.6)
	await say([["soebi", "석 달 만에 조용한 밤이군. …다온이는 밥 잘 먹디?", "smile"], ["hani", "두 그릇씩 먹는대요.", "smile"], ["soebi", "내 딸이네.", "joy"], ["soebi", "호진아. 내가 너한테 말 못 한 게 있다. 십 년 전에, 네 아버지를 제일 먼저 찾은 게 나야.", "sorrow"], ["hojin", "…알아. 범한테 당했다고 했지.", ""],
		["soebi", "그렇게 말한 건 내가 아니라 마을이야. 나는 본 걸 말했다가 미쳤다는 소리를 들을까 봐, 입을 닫았고.", "sorrow"], ["hojin", "뭘 봤는데.", "angry"]])
	await cut(at_.call(0.35, -2.35) + Vector3(0, 1.0, 0), at_.call(-1.6, -0.35) + Vector3(0, 0.86, 0)); await say([["soebi", "범이 네 아버지 곁에 엎드려 있었어. 눈이 이만큼 쌓이도록 꼼짝도 않고. …울고 있더라. 소리도 안 내고.", "sorrow"], ["hojin", "범은 안 울어.", "angry"], ["soebi", "나도 그렇게 믿고 싶었다. 그편이 덜 미안하니까.", "sorrow"],
		["mujin", "꿩이 놓인 것도 십 년째라 하셨지.", ""], ["hojin", "그만해.", "angry"], ["hojin", "…내일 봉화를 올린다. 그놈한테 직접 물어볼 거야.", ""], ["soebi", "봉화 다섯이 다 이어지면 산길이 열려. 산사람들이 서로 살아 있다고 알리던 불이다. 하나가 꺼지면 다음이 이어 주고.", ""], ["seolha", "혼자서는 켤 수 없는 불이구나.", "smile"]])
	tk._want = 0.0; await G.rig.fade(1.0, 0.8); G.world.set_hour(6.4); if bed: bed.queue_free()
	await finish(at_.call(1.6, 2.4), PI); snow(-1.0); Sfx.music("", 1.0)

# ------------------------------------------------------------------ 6막  봉화가 이어지는 밤
func _sky() -> void:
	## five fires call each other over the mountain, and the clouds let go
	await begin("still", 0.5); var tk: Talk = G.main.talk; var h := G.hero; h.model.visible = false; G.world.set_hour(20.5); snow(0.9, 0.0, true); var b4 := spot("beacon4"); G.rig.stand(b4 + Vector3(-16.0, 7.0, 26.0), b4 + Vector3(4.0, 3.0, 0.0)); await G.rig.fade(0.0, 0.6); await sec(1.0)
	G.st.flags.l3_clear = true; Sfx.play("blizz", b4, -4.0, 0.8); weather_to(0.0, 4.5, 1.0); await sec(2.2); Sfx.music("ascend", 1.5); await sec(2.8)
	await G.rig.fade(1.0, 0.4); G.rig.stand(Vector3(-8.0, 84.0, 232.0), Vector3(40.0, 92.0, -120.0)); await G.rig.fade(0.0, 0.6); await sec(4.6)
	await G.rig.fade(1.0, 0.4); var s := S("fire"); var o := down(s + Vector3(-9.6, 4.0, 2.4)); h.model.visible = true; var d := Vector3(-0.35, 0, 1.0).normalized(); var r := Vector3(d.z, 0, -d.x); put("hani", o, o + d); party(o, r, -d, o + d * 4.0); var e := o + d * 3.9 + r * 0.9 + Vector3(0, 1.45, 0); see(e, o + Vector3(0, 1.75, 0)); await G.rig.fade(0.0, 0.5)
	await say([["mujin", "다섯 불이 서로를 부르는구려. …이건 훔칠 수 없는 목소리요.", "smile"], ["eunbyeol", "하늘에 비단이 걸렸어!", "joy", "cheer"], ["seolha", "북녘빛이야. 하늘이 맑아야 보이는 거.", "smile"], ["hani", "들었어요? 산이… 한숨을 쉬었어요.", "surprised"]])
	tk._want = 0.0; Sfx.play("whoosh", o + Vector3(0, 3, 0)); await G.rig.fade(1.0, 0.25); bring("kkadong", o + d * 0.9 - r * 1.75, o); see(o + d * 2.9 + r * 1.9 + Vector3(0, 1.5, 0), o + d * 0.7 - r * 0.25 + Vector3(0, 1.28, 0)); await G.rig.fade(0.0, 0.25)
	await say([["kkadong", "깍! 깍깍!", "surprised"], ["eunbyeol", "까동이가 급하대! 푸른틈 얼음 속에 사람들이 자고 있대! 아직 숨을 쉰대!", "surprised"], ["danhwi", "산꼭대기가 코앞인데. 범은 바로 저 위에 있어, 호진.", ""], ["hojin", "…사람이 먼저다.", ""], ["hojin", "범은 십 년을 기다렸어. 하루 더 기다리게 하지.", ""]])
	G.main.places.person("kkadong", P("kkadong"), Y("kkadong")); await finish(o, yaw_to(o, Vector3(-4, 0, -134))); snow(-1.0)

# ------------------------------------------------------------------ 7막  목소리를 훔치는 것
func _den() -> void:
	## it sits among the sleepers and hums with a mother's voice
	await begin("still", 0.4); var tk: Talk = G.main.talk; var c := spot("den"); var o := c + Vector3(0.2, 0, 4.4); for i in 5: Frozen.put(i, G.main.places)
	put("hani", o, c); if has("hojin"): tk.add("hojin", o + Vector3(1.05, 0, -0.55), c)
	var k := 0
	for n: String in G.st.party: if n not in ["hani", "hojin"]: tk.add(n, o + [Vector3(-2.3, 0, -0.6), Vector3(2.25, 0, -0.1), Vector3(-3.15, 0, -0.1), Vector3(3.1, 0, 0.5), Vector3(-3.9, 0, 0.3), Vector3(3.9, 0, 0.9)][mini(k, 5)], c); k += 1
	var g := Pale.new(); G.main.places.add_child(g); g.global_position = down(c + Vector3(-0.6, 0, -2.6)); g.rig.scale = Vector3.ONE * 1.42; g.rig.rotation.y = 0.55; g.k = 0.0; g.rig.pose = "sit"; g.set_process(false); for i in 20: g.rig.tick(0.0, 0.05)
	g.rig.fade(0.0); var t := [true]; _keep(g, t); var e := o + Vector3(-0.58, 1.66, 1.25); see(e, c + Vector3(-0.5, 1.30, -2.0)); await G.rig.fade(0.0, 0.7)
	await say([["누군가의 목소리", "자장… 자장… 우리 아기…"], ["eunbyeol", "얼음 속에… 사람들이 있어. 다들 자고 있어.", "sorrow"], ["누군가의 목소리", "쉿. 다들 겨우 잠들었는데."]])
	g.rig.rotation.y = PI; g.rig.pose = ""; g.rig.anger = 0.8; Sfx.play("lure", c, 2.0); await say([["아버지 목소리", "호진아. 춥다. 총 내려놓고 이리 온."], ["hani", "호진 님, 듣지 마세요!", "surprised"], ["아버지 목소리", "많이 컸구나. 아비 좀 안아 다오."]])
	var hj: CharModel = tk.cast.get("hojin"); var hp := o + Vector3(1.05, 0, -0.55); if hj: Gear.draw(hj, true); hj.set_meta("sit", "rifle_idle"); hj.play("rifle_idle", 0.0)
	await cut(hp + Vector3(-1.25, 1.52, -2.3), hp + Vector3(-0.05, 1.42, 0.0)); await say([["hojin", "우리 아버지는…", "sorrow"], ["hojin", "춥다는 말을 한 적이 없다.", "angry"]]); tk._want = 0.0
	if hj: hj.play("rifle_fire", 0.05, 1.0, 0.0, true); var q := hp + Vector3(0, 1.38, -0.95); Arts.flash(q, Vector3(-0.1, -0.02, -1).normalized(), true)
	Sfx.play("gun_big", hp, 3.0); G.rig.shake = 0.4; G.rumble("both", 1.0, 0.25); await sec(0.16); await G.rig.fade(1.0, 0.12, Color(1, 1, 1)); t[0] = false; g.queue_free(); stand_up(); await tk.close(false); G.hero.teleport(o, 0.0); G.rig.snap_to(o, 0.0); _busy = false; G.rig.fade(0.0, 0.5, Color(1, 1, 1))

func _keep(g: Pale, t: Array) -> void:
	while t[0]:
		await frame()
		if is_instance_valid(g): g.rig.tick(0.0, get_process_delta_time())
		else: return

func _voices() -> void:
	## every voice goes home; then the ice gives back the sleepers
	await begin("still", 0.6); var tk: Talk = G.main.talk; var c := spot("den"); var o := c + Vector3(0.0, 0, 3.0); put("hani", o, c + Vector3(-0.3, 0, -6)); if has("hojin"): tk.add("hojin", o + Vector3(1.25, 0, 0.25), c + Vector3(0, 0, -6))
	party(o + Vector3(0, 0, 0.4), Vector3.RIGHT, Vector3.BACK, c + Vector3(0, 0, -6), ["hojin"]); see(o + Vector3(-1.5, 1.6, -2.7), o + Vector3(0.35, 1.45, 0.2)); await G.rig.fade(0.0, 0.8); var go := [true]; _lights(c, go); await sec(0.8)
	await say([["할아버지 목소리", "하늬야, 바람 좋다. 연 띄우자꾸나."], ["hani", "…네, 할아버지.", "smile"], ["아버지 목소리", "형님… 들리시오? 우리 호진이… 부탁하오. 겁이 많은 아이요."], ["hojin", "형님…? 누구한테 하는 말이야.", "surprised"]]); go[0] = false; tk._want = 0.0
	await G.rig.fade(1.0, 0.4); Sfx.music("lullaby", 1.0); for i in 5: Frozen.put(i, G.main.places)
	var p1 := spot("ice1"); var d1 := c - p1; d1.y = 0; d1 = d1.normalized(); var s1 := Vector3(-d1.z, 0, d1.x); G.rig.stand(p1 + d1 * 2.6 + s1 * 0.75 + Vector3(0, 1.55, 0), p1 + Vector3(0, 1.25, 0)); await G.rig.fade(0.0, 0.5); await sec(1.9); _thaw(1); await sec(2.6)
	await G.rig.fade(1.0, 0.35); G.rig.stand(c + Vector3(0.6, 2.2, 3.4), c + Vector3(-0.4, 1.0, -7.0)); await G.rig.fade(0.0, 0.35); await sec(0.4)
	for i: int in [3, 2, 0, 4]: _thaw(i); await sec(0.55)
	G.st.flags.l3_awake = true; await sec(1.6); await G.rig.fade(1.0, 0.5); for i in Frozen.all.keys(): Frozen.all[i].queue_free()
	var k := o; var mid := k + Vector3(0, 0, -2.2); const ROUND := {hani = Vector2(-0.95, -0.55), hojin = Vector2(1.35, -0.60), eunbyeol = Vector2(0.18, -0.45), danhwi = Vector2(-2.15, -0.15), mujin = Vector2(-0.35, 0.45), seolha = Vector2(2.35, 0.10), yeoul = Vector2(0.85, 0.50)}
	for n: String in ROUND: if tk.cast.has(n): put(n, k + Vector3(ROUND[n].x, 0, ROUND[n].y), mid, "idle_arms" if n in ["hojin", "danhwi"] else "idle")
	bring("kkadong", k + Vector3(-2.15, 0, -1.55), mid); bring("makdong", k + Vector3(-0.62, 0, -1.75), k + Vector3(0.9, 0, -3.6)); sit("makdong"); bring("solne", k + Vector3(0.62, 0, -1.85), k + Vector3(-0.7, 0, -3.6)); sit("solne"); tk.alias = {makdong = "깨어난 심마니"}; see(k + Vector3(0.30, 1.08, -4.55), k + Vector3(0.05, 1.12, -0.6)); await G.rig.fade(0.0, 0.4)
	await say([["makdong", "으… 어르신? 저희가 얼마나 잤습니까?", "sorrow"], ["eunbyeol", "살아 있어! 다 살아 있어!", "joy", "cheer"], ["danhwi", "다들 불 앞으로. 천천히 녹여.", ""], ["kkadong", "깍. …까악.", "", "greet"], ["eunbyeol", "옛날이야기를 해 주겠대. 사냥꾼 하나가 눈밭에서 범을 만났는데, 무서워서 그만 '형님!' 하고 불렀대.", "fun"],
		["mujin", "호랑이 형님… 나도 그림으로 그린 적이 있소. 범이 제가 정말 사람의 형인 줄 알고, 평생 어머니께 고기를 갖다 드렸다는.", ""], ["eunbyeol", "'근데 그 범은 바보가 아니라서, 거짓말인 줄 알았대. 알면서도 좋았대.' …래.", "smile"], ["hojin", "…거짓말.", "angry"], ["kkadong", "깍깍.", ""], ["eunbyeol", "'그럼 솔바위에 가 봐, 느림보야.'", "fun"]])
	tk._want = 0.0; await G.rig.fade(1.0, 0.3); stand_up(); tk.cast.erase("makdong"); tk.cast.erase("solne"); _diggers(); G.main.places.person("kkadong", P("kkadong"), Y("kkadong")); await finish(o, 0.0); Sfx.music("", 1.5)

func _thaw(i: int) -> void:
	## one of the sleepers comes back
	var p := spot("ice%d" % i); Sfx.play("ice_break", p, 0.0, 0.9 + 0.06 * i); Fx.blast(p + Vector3(0, 1.1, 0), Color("9fd8ff"), 2.2, 4); Fx.light(p + Vector3(0, 1.6, 0), Color("ffe6b0"), 7.0, 1.2); G.rig.shake = 0.12; Frozen.ice(i, false)
	for k in 2: Fx.motes(p + Vector3(0, 0.5 + 0.9 * k, 0), Color(0.90, 0.96, 1.0, 0.9), 3, 2.0, 0.42, 1.2, -0.6, "up", false)
	if Frozen.all.has(i): Frozen.all[i].wake()
const HOME := {makdong = Vector2(-6.0, 181.2), solne = Vector2(-4.9, 184.6)}
func _diggers() -> void:
	## the two who were awake first live with the old man of the ginseng
	var fire := at(-3.5, 181.9); for n: String in HOME: var p := at(HOME[n].x, HOME[n].y); G.main.places.person(n, p, yaw_to(p, fire)).held = false

func _lights(c: Vector3, go: Array) -> void:
	## the stolen voices rise like embers that do not burn
	while go[0]:
		Fx.motes(c + Vector3(randf_range(-5, 5), 0.6, randf_range(-6, 2)), Color("ffc860"), 5, 2.8, 0.12, 1.4, -1.7); Fx.motes(c + Vector3(randf_range(-6, 6), 1.0, randf_range(-7, 2)), Color("ffdf9a"), 0, 2.6, 0.05, 1.8, -1.4); await sec(0.30)

func _grave() -> void:
	## somebody lay here every night for ten years
	await begin("still", 0.5); var tk: Talk = G.main.talk; G.world.set_hour(17.9); for q in Item.all: if q is Clue: q.spark.visible = false
	var g := spot("grave"); var a := deg_to_rad(float(G.world.marks.spot.grave[3])); var f := Vector3(sin(a), 0, cos(a)); var s := Vector3(f.z, 0, -f.x); var o := g + f * 3.5; put("hani", o - s * 0.9, g); if has("hojin"): tk.add("hojin", o + s * 0.35 - f * 0.35, g)
	var i := 0
	for n: String in ["seolha", "mujin", "eunbyeol", "danhwi"]: if has(n): tk.add(n, o + s * [-2.1, 1.75, -1.35, 2.65][i] + f * [0.15, 0.35, 1.1, 1.0][i], g); i += 1
	G.rig.stand(g + f * 1.45 + s * 0.6 + Vector3(0, 1.50, 0), g - f * 1.95 + s * 0.65 + Vector3(0, 0.78, 0)); var hid := tk.cast.values(); for m: CharModel in hid: m.visible = false
	await G.rig.fade(0.0, 0.9); await sec(2.6); await G.rig.fade(1.0, 0.35); for m: CharModel in hid: m.visible = true
	see(g + f * 1.05 + s * 1.5 + Vector3(0, 1.52, 0), o + Vector3(0, 1.32, 0)); await G.rig.fade(0.0, 0.4)
	await say([["hojin", "꿩이다. …오늘 잡은 거야.", "surprised"], ["seolha", "여기 눈이 움푹해. 커다란 게 오래 누워 있던 자리야. …아주 오래.", "sorrow"], ["hani", "매일 밤 여기 누워서, 무덤에 눈이 쌓이지 않게 막아 준 거예요.", "sorrow"], ["hojin", "이 발톱… 아버지 유품이라 차고 다녔어. 범한테서 빼앗은 거라고.", ""],
		["mujin", "뽑힌 발톱이 아니오. 끝에 은을 입혀 끈을 달았구려. 이건… 선물이오.", ""], ["eunbyeol", "보름달마다 꿩. '밥은 먹고 다니냐' 였네.", "smile"]])
	var hp := o + s * 0.35 - f * 0.35; await cut(hp - f * 1.9 - s * 1.0 + Vector3(0, 1.50, 0), hp + Vector3(0, 1.40, 0)); await say([["danhwi", "석 달 전에 바람이 끊겼을 때, 산이 통째로 얼 뻔했어. 그런데 마을은 멀쩡했지.", ""], ["hani", "추위를… 혼자 다 마신 거예요. 마을이 얼지 않게. 호진 님이 얼지 않게.", "sorrow"], ["hojin", "…십 년을 쫓아다녔다. 총을 들고.", "sorrow"]])
	tk._want = 0.0; await sec(0.9); await say([["hojin", "큰아버지를 데리러 간다.", "angry"]]); await finish(o, yaw_to(o, spot("court"))); Sfx.music("", 1.5)

# ------------------------------------------------------------------ 8막  산군
func court() -> Vector3: return spot("court")
func braziers(b: Sangun) -> void:
	var c := court(); for i in 4: var a := PI * 0.25 + i * PI / 2.0; b.hearths.append(Hearth.put(down(c + Vector3(cos(a), 0, sin(a)) * 11.5)))
func put_out(b: Sangun) -> void:
	if is_instance_valid(b): for f in b.hearths: if is_instance_valid(f): f.queue_free()
	if is_instance_valid(b): b.hearths.clear()

func _before_boss() -> void:
	## he comes out of the mountain, and does not know anybody
	await begin("still", 0.5); var tk: Talk = G.main.talk; var h := G.hero; var c := court(); G.world.set_hour(20.6); G.world.aurora = 1.0; snow(0.28, 0.0, true); h.model.visible = false; G.rig.stand(c + Vector3(-15.0, 3.0, 21.0), c + Vector3(3.0, 8.0, -14.0)); await G.rig.fade(0.0, 0.8); await sec(2.6)
	await G.rig.fade(1.0, 0.4); h.model.visible = true; var hp := c + Vector3(0, 0, 8.4); var hj := c + Vector3(0.3, 0, 5.3); put("hani", hp, c); if has("hojin"): tk.add("hojin", hj, c)
	party(hp, Vector3.RIGHT, Vector3.BACK, c, ["hojin"]); see(hj + Vector3(1.45, 1.6, -2.1), hj + Vector3(-0.3, 1.38, 0.5)); await G.rig.fade(0.0, 0.4); await say([["hojin", "…큰아버지.", "sorrow"]]); tk._want = 0.0; Sfx.play("growl", c + Vector3(0, 2, -12), 2.0, 0.6); G.rig.shake = 0.25; await sec(0.9); await G.rig.fade(1.0, 0.35)
	var b: Sangun = Foe.spawn("sangun", 3, maxi(24, G.st.lvl), c - Vector3(0, 0, 4.5), PI); b.hold = true; G.main.scene_foe = b; tk.mouths["산군"] = func(s: float): b.rig.voice = s
	see(hj + Vector3(1.5, 1.85, 2.3), c + Vector3(-0.2, 2.3, -3.6)); Sfx.music("boss3", 0.8); await G.rig.fade(0.0, 0.3); while b.phase == Sangun.COME: await frame()
	b._go2(Sangun.DOWN); b._long = 999.0; b.rig.limp = 0.0
	await say([["산군", "…오지… 마라… 춥다… 다… 얼어…"], ["hojin", "알아. 그래서 왔어.", ""], ["산군", "이 추위는… 내 것이다… 아무에게도… 안 준다…!"]])
	tk._want = 0.0; await G.rig.fade(1.0, 0.25); put("hojin", hp + Vector3(1.15, 0, -0.45), c); see(hp + Vector3(0.75, 1.5, -3.5), hp + Vector3(0.3, 1.36, -0.2)); await G.rig.fade(0.0, 0.25); await say([["hani", "내려놓는 법을 잊은 거예요. 얼음을 깨고, 저 추위를 나눠 받아요!", "angry"], ["hojin", "…겨누는 건 얼음이다. 형제가 아니라.", "angry"]])
	tk._want = 0.0; await G.rig.fade(1.0, 0.25); G.main.scene_foe = null; b.hold = false; b.rig.limp = 0.0; b._go2(Sangun.PROWL); G.main.boss = b; braziers(b); await tk.close(false); h.teleport(hp, 0.0); G.rig.snap_to(hp, 0.0); _busy = false; await G.rig.fade(0.0, 0.3)

func _boss() -> void:
	var c := court()
	while true:
		G.hero.revive_all(); Sfx.music("boss3"); var b: Sangun = G.main.boss if is_instance_valid(G.main.boss) and G.main.boss is Sangun else null; var won := [false]
		if b == null: b = Foe.spawn("sangun", 3, maxi(24, G.st.lvl), c - Vector3(0, 0, 4.5), PI); braziers(b); G.world.set_hour(20.6); G.world.aurora = 1.0
		snow(0.28); G.main.boss = b; b.done = func(): won[0] = true
		G.hud.boss_show(b, "산군 · 흰뫼의 주인"); G.hud.hint([["atk", "몸을 덮은 얼음부터 깨뜨리세요. 불 기운이 가장 잘 듣습니다."], ["act", "눈보라 속으로 사라지면 불 붙은 화로 곁에 서세요. 덮치다가 불에 걸려 넘어집니다."], ["jump", "땅을 타고 번지는 얼음 물결은 뛰어넘으세요."]], "", 32.0)
		var lost := false
		while not won[0]:
			if G.hero.global_position.distance_to(c) > 52.0: lost = true; break
			await sec(0.1)
		if not lost: return
		put_out(b); b.remove(); G.main.boss = null; G.hud.boss.visible = false; snow(-1.0); Sfx.music(""); await reach(c, 24.0, 12.0)

func cold_to(who: Array, b: Sangun) -> void:
	## he lets go of a fifth of it, and they take it
	b.share(); Sfx.play("freeze", b.mid(), 0.0, 0.8)
	for n: String in who:
		var m: CharModel = G.main.talk.cast.get(n)
		if m: var p := m.global_position; Fx.crown(p, Sangun.ICY, 0.85, 1.0, 1.2); Fx.motes(p + Vector3(0, 1.2, 0), Color("d8f0ff"), 5, 1.6, 0.10, 1.2, 0.2); m.play("shake", 0.2, 1.0, -1.0, true); m.express("sorrow", 0.7); Frost.on.puff(m)

func _ending() -> void:
	var tk: Talk = G.main.talk; var h := G.hero; var c := court(); var pl: Places = G.main.places
	while not h.alive(): await sec(0.2)
	Sfx.music("still", 2.0); await sec(2.4); await begin("", 0.5); var b: Sangun = G.main.boss as Sangun
	if b == null or not is_instance_valid(b): b = Foe.spawn("sangun", 3, 24, c, PI); G.main.boss = b; b.mail = 30.0; b._heavy()
	put_out(b); b.done = Callable(); b.global_position = c; b._face(PI); G.main.scene_foe = b; G.hud.boss.visible = false; G.world.set_hour(4.9); snow(0.55, 0.0, true); tk.mouths["산군"] = func(s: float): b.rig.voice = s
	var hj := c + Vector3(0.5, 0, 4.5); var o := c + Vector3(-1.5, 0, 6.0); put("hani", o, c); if has("hojin"): tk.add("hojin", hj, c)
	for n: String in G.st.party: if n != "hani" and n != "hojin": tk.add(n, o, c)
	ring({danhwi = Vector2(-2.9, 5.4), mujin = Vector2(-4.0, 6.6), eunbyeol = Vector2(-2.6, 7.6), seolha = Vector2(-5.0, 5.4), yeoul = Vector2(-4.4, 8.0)}, c, c); see(hj + Vector3(2.3, 1.7, 1.6), c + Vector3(-0.1, 2.0, 2.2)); await G.rig.fade(0.0, 0.5)
	await say([["산군", "…물러서라… 터진다…"], ["hojin", "안 물러서. 십 년이면 충분히 물러섰어.", "angry"]]); tk._want = 0.0
	var m: CharModel = tk.cast.get("hojin"); if m: put("hojin", c + Vector3(0.15, 0, 2.3), c, "push")
	cold_to(["hojin"], b); if m: m.play("push", 0.2)
	await sec(1.0); await say([["hojin", "…이걸 혼자 다 마셨어? 석 달을?", "sorrow"]])
	tk._want = 0.0; await G.rig.fade(1.0, 0.25); put("hani", c + Vector3(-1.0, 0, 5.1), c); ring({danhwi = Vector2(1.55, 5.2), eunbyeol = Vector2(-2.2, 4.5), mujin = Vector2(2.7, 5.0), seolha = Vector2(0.35, 6.0), yeoul = Vector2(-3.1, 5.3)}, c, c); see(c + Vector3(4.1, 2.0, 1.6), c + Vector3(-0.4, 1.45, 4.8)); await G.rig.fade(0.0, 0.25); await say([["hani", "저희도 있어요! 나눠 주세요!", "angry"], ["danhwi", "불이라면 남아도니까.", "fun"], ["eunbyeol", "달은 원래 추워! 이쯤은 아무것도 아니야!", "joy"], ["yeoul", "숨 참는 건 내 전문이지. …으, 차가워!", "fun"]]); tk._want = 0.0; cold_to(G.st.party.filter(func(x): return x != "hojin"), b); await sec(1.4)
	await G.rig.fade(1.0, 0.3); bring("gudeul", c + Vector3(-1.1, 0, 7.9), c); bring("daon", c + Vector3(-2.0, 0, 7.3), c); var fire := Props.make("hwaro"); pl.add_child(fire); fire.global_position = down(c + Vector3(-1.2, 0, 6.9)); fire.scale = Vector3.ONE * 1.3; var fl := Flame.new(0.7, Color("ff9a3c"), true); fire.add_child(fl); fl.position.y = 0.34
	bring("soebi", c + Vector3(2.4, 0, 7.9), c); bring("mani", c + Vector3(3.9, 0, 7.5), c); bring("mukeon", c + Vector3(1.1, 0, 8.3), c, "pray"); for n: String in ["eunbyeol", "danhwi", "mujin", "seolha", "yeoul"]: if tk.cast.has(n): var q: CharModel = tk.cast[n]; q.visible = false; q.set_shadow(q.global_position, Vector3.UP, 0.0)
	put("hani", c + Vector3(0.2, 0, 5.2), c); see(c + Vector3(-3.9, 1.6, 4.3), c + Vector3(-0.4, 1.2, 7.6)); await G.rig.fade(0.0, 0.3)
	await say([["gudeul", "비켜라, 비켜! 불 들어간다! 봉화를 보고 온 마을이 다 올라왔지!", "angry"], ["daon", "산군 할아버지! 내 장갑도 껴! 한 짝은 따뜻해!", "joy"]]); tk._want = 0.0; cold_to(["gudeul", "daon"], b); await sec(1.3)
	await cut(c + Vector3(5.4, 1.6, 4.9), c + Vector3(2.7, 1.35, 7.7)); await say([["soebi", "십 년 전에 못 한 말이 있어서 왔다. …미안하다, 산군.", "sorrow"], ["mani", "이 늙은이 몫도 남겨 두시게. 산에서 얻어먹은 밥이 몇 그릇인데.", "smile"]]); tk._want = 0.0; cold_to(["soebi", "mani"], b); await sec(1.3)
	tk._want = 0.0; await G.rig.fade(1.0, 0.25); put("mukeon", c + Vector3(1.10, 0, 1.78), c + Vector3(0.62, 0, 1.2)); tk.cast.mukeon.set_meta("sit", "mend"); tk.cast.mukeon.play("mend", 0.0, 0.35, 2.6); see(c + Vector3(3.2, 1.05, 1.1), c + Vector3(0.7, 0.78, 1.75)); await G.rig.fade(0.0, 0.25); await sec(1.3); await say([["mukeon", "(합장을 풀고, 언 발등에 가만히 손을 얹는다.)", ""]]); tk._want = 0.0; await sec(0.5); await say([["mukeon", "…따뜻하구나.", "smile"]]); tk._want = 0.0; cold_to(["mukeon"], b); Sfx.music("ascend", 1.5); await sec(1.2)
	# one breath out, all together
	await G.rig.fade(1.0, 0.35); for n: String in tk.cast: var q: CharModel = tk.cast[n]; q.visible = true; q.remove_meta("sit") if q.has_meta("sit") else null; q.play("levitate" if n in G.st.party else "idle", 0.0, 0.7)
	fire.queue_free(); G.rig.stand(c + Vector3(-7.2, 2.5, 11.2), c + Vector3(0.6, 2.3, 2.3)); await G.rig.fade(0.0, 0.4); var w := Wind.new(); pl.add_child(w); w.setup(c - Vector3(0, 1, 0), 90.0, 0.0, 15.0); w.on = false; weather_to(0.0, 4.0); Sfx.play("steam", c, 2.0, 0.8)
	for k in 7:
		for n: String in tk.cast: var q: CharModel = tk.cast[n]; if (k + n.length()) % 2 == 0: Fx.motes(q.global_position + Vector3(0, 1.5 * q.scale.y, 0), Color(1.0, 0.98, 0.94, 0.9), 3, 2.2, 0.30, 0.9, -1.3, "up", false)
		Fx.ring(c + Vector3(0, 0.2 + 0.3 * k, 0), Color("fff0c8"), 10.0 + 3.0 * k, 1.5); G.world.set_hour(4.9 + 0.26 * k); G.rig.shake = 0.12; await sec(0.5)
	Sfx.play("tiger", c, 2.0, 0.9); await G.rig.fade(1.0, 1.0, Color(1, 1, 1)); w.queue_free(); await _elder(tk, b); await _feast(tk); await _farewell(tk)

func _elder(tk: Talk, b: Sangun) -> void:
	## the first sun in three months, and somebody who remembers a name
	var c := court(); G.world.set_hour(6.9); snow(0.0, 0.0, true); b.still("lie"); b.global_position = c; b._face(PI); for k in ["gudeul", "daon", "soebi", "mani", "mukeon"]: tk.cast.erase(k); G.main.places.person(k, P(k), Y(k))
	_flowers(true); var hj := c + Vector3(0.9, 0, 4.7); var o := c + Vector3(-1.1, 0, 5.3); var mid := c + Vector3(0, 0, 2); put("hani", o, mid, "idle"); put("hojin", hj, mid, "idle"); ring({danhwi = Vector2(-2.5, 5.7), mujin = Vector2(-3.7, 5.0), eunbyeol = Vector2(-3.4, 6.7), seolha = Vector2(-4.6, 6.1), yeoul = Vector2(-4.9, 7.2)}, c, mid)
	G.rig.stand(c + Vector3(7.0, 2.0, 8.8), c + Vector3(-0.9, 1.7, 1.6)); Sfx.music("lullaby", 1.0); await G.rig.fade(0.0, 1.8, Color(1, 1, 1)); await sec(3.4)
	await cut(hj + Vector3(2.2, 1.65, 1.5), c + Vector3(0.1, 1.55, 2.6), 0.4); b.rig.gaze = hj + Vector3(0, 1.4, 0)
	await say([["산군", "…호진이냐."], ["hojin", "…네.", "sorrow"], ["산군", "많이 컸구나."]]); tk._want = 0.0; await sec(0.7); await say([["산군", "밥은… 먹고 다니느냐."]])
	await cut(c + Vector3(-0.45, 1.52, 3.25), hj + Vector3(0.05, 1.46, 0)); await say([["hojin", "…꿩, 맛있었어.", "smile"]]); tk._want = 0.0; await sec(1.2)
	tk._want = 0.0; await G.rig.fade(1.0, 0.25); ring({seolha = Vector2(-2.5, 4.9), mujin = Vector2(2.25, 5.8), eunbyeol = Vector2(0.0, 6.5), danhwi = Vector2(1.25, 6.2), yeoul = Vector2(-1.9, 6.3)}, c, mid); see(c + Vector3(4.3, 1.8, 2.2), c + Vector3(-0.5, 1.4, 4.7)); await G.rig.fade(0.0, 0.25); await say([["hani", "산군 어르신. 바람을 자른 사람을 보셨나요?", ""], ["산군", "가위를 든 아이가 다녀갔다… 추위를 나눠 달라 하더구나. 무엇을 그리 식히려 하느냐 물었더니, 대답 대신 바람을 잘랐다."],
		["seolha", "저기, 돌기둥 사이. …은실이야. 그리고 발자국이 전부 녹아 있어. 가장자리는 타 버렸고.", "surprised"], ["danhwi", "이 추위에? 대체 얼마나 뜨거운 걸 안고 다니는 거야.", "surprised"], ["산군", "옛날에… 해가 둘이었다. 하나를 쏘아 떨어뜨린 아이의 이름이… 소별."], ["mujin", "소별왕…! 이승을 다스린다는 그 젊은 왕 말이오?", "surprised"], ["hani", "떨어진 해는… 어디로 갔을까요.", "sorrow"]])
	tk._want = 0.0; await G.rig.fade(1.0, 0.8); leave()

var _bloom: MultiMeshInstance3D
func _flowers(yes: bool) -> void:
	## 복수초: the flower that melts the snow around itself
	if not yes or is_instance_valid(_bloom): return
	var l: Array[Vector3] = []; var r := RandomNumberGenerator.new(); r.seed = 33
	for q: Array in [[court(), 23.0, 110], [spot("grave"), 7.0, 50], [Vector3(-116, 31, 92), 30.0, 70], [spot("den"), 9.0, 24], [Vector3(-133, 66, -116), 20.0, 40], [Vector3(128, 27, 208), 10.0, 16]]:
		var n := 0
		for k in 900:
			if n >= q[2]: break
			var a := r.randf() * TAU; var d: float = q[1] * sqrt(r.randf()); var x: float = q[0].x + cos(a) * d; var z: float = q[0].z + sin(a) * d; var y := G.world.height(x, z)
			if y < -900.0 or absf(y - q[0].y) > 3.0 or G.world.normal(x, z).y < 0.86 or Frost.on.bare(x, z) > 0.4 or Props.top(x, z, y + 3.0) > y + 0.08: continue
			l.append(Vector3(x, y, z)); n += 1
	_bloom = MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; var p := Props.make("adonis"); mm.mesh = p.mesh; mm.instance_count = l.size()
	for k in l.size(): mm.set_instance_transform(k, Transform3D(Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3.ONE * r.randf_range(0.85, 1.45)), l[k]))
	_bloom.multimesh = mm; _bloom.material_override = p.material_override; _bloom.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; G.main.places.add_child(_bloom); p.queue_free()

func _feast(tk: Talk) -> void:
	## he comes down to the village, the first time in ten years
	await G.main.curtain("그날 밤, 너와골", "", 2.6); var b: Sangun = G.main.boss; var pl: Places = G.main.places; var h := G.hero; G.world.set_hour(20.5); G.world.aurora = 1.0; var c := Vector3(-115.6, 31.0, 91.6); var on := func(x: float, z: float, up := 0.0) -> Vector3: var p := c + Vector3(x, 0, z); p.y = Props.top(p.x, p.z, c.y + 1.2) + up; return p
	b.global_position = on.call(4.6, -2.6); b._face(deg_to_rad(62.0)); b.still("sit"); b.rig.gaze = on.call(0.0, 1.0, 1.0); tk.cast = {hani = h.model}; put("hani", on.call(-1.5, 2.2), c); tk.mouths["산군"] = func(s: float): b.rig.voice = s
	bring("soebi", on.call(-2.9, 0.4), on.call(-2.0, 1.2)); bring("daon", on.call(-2.3, 1.35), on.call(-2.9, 0.4)); bring("gudeul", on.call(-3.5, 1.9), c); bring("mani", on.call(-4.2, 0.9), c); bring("mukeon", on.call(-2.7, 3.4), c); bring("makdong", on.call(-5.5, 0.6), c); bring("solne", on.call(-5.0, -0.5), c)
	for q: Array in [["hojin", 1.5, 1.9], ["eunbyeol", 2.3, -0.1], ["danhwi", 0.2, 3.3], ["seolha", 1.2, 3.2], ["mujin", -0.9, 3.5], ["yeoul", 2.5, 2.6]]: if has(q[0]): tk.add(q[0], on.call(q[1], q[2]), on.call(4.6, -2.6) if q[0] in ["hojin", "eunbyeol"] else c)
	G.rig.stand(on.call(8.2, 10.4, 3.0), on.call(5.0, -8.0, 4.0)); Sfx.music("hearth", 1.0); await G.rig.fade(0.0, 1.0); await sec(3.8); await cut(on.call(-0.9, -1.1, 1.58), on.call(-3.0, 1.0, 1.15), 0.4)
	await say([["soebi", "야, 강아지.", "joy"], ["daon", "진짜 엄마다! 진짜 엄마 목소리다!", "joy", "cheer"], ["soebi", "그래. 세상에서 제일 못 뜬 장갑 받고 왔다.", "smile"], ["gudeul", "자, 자! 울 사람은 먹고 울어라! 산나물밥에 빙어튀김이 산더미다!", "joy"], ["mani", "잠에서 깬 심마니들이 셋이서 열 그릇을 비웠다네. 허허!", "joy"], ["mukeon", "(합장하고, 아주 조금 웃는다.)", "smile", "pray"]])
	tk._want = 0.0; await G.rig.fade(1.0, 0.35); b.still("lie"); put("hojin", on.call(0.75, -4.6), on.call(2.3, -3.8)); b.rig.gaze = on.call(0.75, -4.6, 1.5); if has("eunbyeol"): put("eunbyeol", on.call(4.0, -1.3), on.call(3.3, 0.2)); sit("eunbyeol")
	var bowl := Props.make("bowl"); pl.add_child(bowl); bowl.global_position = on.call(1.55, -4.2); bowl.scale = Vector3.ONE * 2.4; see(on.call(0.9, 0.95, 1.55), on.call(3.0, -3.3, 1.3)); await G.rig.fade(0.0, 0.35)
	await say([["hojin", "큰아버지 몫이야. …밥은 먹고 다녀야지.", "smile"], ["산군", "…꿩은, 없느냐."], ["hojin", "이제부터는 내가 잡아. 문 앞에 놓고 갈 테니까, 놀라지나 마.", "fun"], ["eunbyeol", "있잖아, 호랑이 배는 떡보다 푹신해! 나 오늘 여기서 잘래!", "joy"], ["산군", "…가벼운 것이 올라왔구나. 달 냄새가 난다."]])
	tk._want = 0.0; await sec(0.8); await G.rig.fade(1.0, 0.8); bowl.queue_free(); leave(); for k in ["gudeul", "daon", "soebi", "mani", "mukeon"]: pl.person(k, P(k), Y(k))
	_diggers(); G.main.scene_foe = null; b.remove(); G.main.boss = null

func _farewell(tk: Talk) -> void:
	Sfx.music("still", 1.0); await G.main.curtain("다음 날 아침, 흰나루", "", 2.6); await pier(8.6)
	await say([["maru", "이야, 돛대의 고드름이 죄다 녹았네! 물이 뚝뚝, 봄 처마 같아!", "joy"], ["hojin", "다음 보름 전에는 돌아온다. 꿩 갚을 차례거든.", ""], ["eunbyeol", "방금 웃었지? 웃었어!", "joy"], ["hojin", "안 웃었다.", ""], ["danhwi", "…웃었네.", "fun"],
		["maru", "그건 그렇고, 서쪽 소식이야. 새벌에서는 모래가 밤마다 노래를 부른대. 별 하나가 석 달째 꼼짝을 안 한다나.", "sorrow"], ["seolha", "움직이지 않는 별이라면… 길잡이별은 아닌데.", "surprised"], ["mujin", "새벌이라면 황금으로 덮였다던 옛 왕국이 아니오. 무덤뿐인 줄 알았더니.", ""], ["hani", "거기서도 누가 기다리고 있을 거예요. 가요, 모두!", "joy", "cheer"]])
	await G.rig.fade(1.0, 0.8)
