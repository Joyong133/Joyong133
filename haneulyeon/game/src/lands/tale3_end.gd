extends "res://src/lands/tale3_scenes.gd"
## The last act of the whole story: three threads of wind, a young king, and the sun he shot down.

const THREADS := [["하늘연섬", Vector3(-235.0, 10.0, 360.0), Color("a9f3bb")], ["영등섬", Vector3(70.0, 4.0, 430.0), Color("86e6ff")], ["흰뫼", Vector3(-12.0, 84.0, -50.0), Color("dbe6ff")]]
var _sun: LittleSun
var _lines: Array[WindThread] = []

func _hold(m: CharModel, k := 1.0) -> void:
	## he carries it before his chest
	var b := m.global_basis.orthonormalized(); _sun.global_position = m.global_position + b * Vector3(0, 1.12 + 0.012 * sin(G.world.clock * 1.6), -0.37) * m.scale.y; var r := Reach.of(m); r.at = _sun.global_position - Vector3(0, 0.02, 0); r.apart = _sun.size + 0.02; r.under = 0.62; r.want = k

func _walk(m: CharModel, to: Vector3, sec_: float) -> void:
	## on foot across the court, the snow turns to steam under every step
	var n: Npc = Npc.by.get("sobyeol"); var a := m.global_position; var y := yaw_to(a, to); var t := 0.0; var step := 0.0; m.play("walk", 0.25, 0.8)
	while t < sec_:
		await frame(); var dt := get_process_delta_time(); t += dt; step -= dt; var p := a.lerp(to, minf(t / sec_, 1.0)); n.go(down(p, 1.2), y); n.held = true; _hold(m)
		if step < 0.0: step = 0.42; Fx.motes(n.global_position + Vector3(0, 0.1, 0), Color(0.96, 0.98, 1.0, 0.8), 3, 1.7, 0.42, 0.8, -1.1, "up", false); Fx.motes(n.global_position + Vector3(0, 0.1, 0), Color("ff8a3a"), 0, 0.9, 0.05, 0.5, -1.2); Sfx.play("steam", n.global_position, -12.0, 1.3)
	m.play("idle", 0.35)

# ------------------------------------------------------------------ the night after the feast
func _eve() -> void:
	await G.main.curtain("모두 잠든 새벽", "", 2.6); _busy = false; await begin("still", 0.0); var tk: Talk = G.main.talk; var c := Vector3(-115.6, 31.0, 91.6); G.world.set_hour(4.2); G.world.aurora = 1.0; snow(0.0, 0.0, true)
	var on := func(x: float, z: float, up := 0.0) -> Vector3: var p := c + Vector3(x, 0, z); p.y = Props.top(p.x, p.z, c.y + 1.2) + up; return p
	var hp: Vector3 = on.call(-0.55, 2.25); put("hani", hp, c)
	for q: Array in [["seolha", 0.55, 2.55], ["mujin", 1.55, 2.15], ["hojin", 2.25, 1.15], ["yeoul", -1.65, 1.95], ["danhwi", -2.45, 1.05], ["eunbyeol", 1.25, 1.2]]: if has(q[0]): tk.add(q[0], on.call(q[1], q[2]), c if q[0] != "danhwi" else hp)
	if has("eunbyeol"): sit("eunbyeol")
	var g := Fx.glow(0.55, Color("e8f0ff"), 1.0); G.main.places.add_child(g); var k: Vector3 = hp + Vector3(0.0, 1.22, -0.36); g.global_position = k; var r := Reach.of(tk.cast.hani); r.at = k; r.apart = 0.15; r.under = 0.7; r.want = 1.0
	for i in 3: var w := WindThread.new(); G.main.places.add_child(w); w.k = 1.0; w.set_up(k, k + [Vector3(-0.72, 0.36, -0.1), Vector3(0.10, 0.52, -0.55), Vector3(0.70, 0.62, 0.05)][i], THREADS[i][2], 0.006, 2.2, -0.05); _lines.append(w)
	see(on.call(-0.2, -2.15, 1.62), on.call(-0.1, 2.3, 1.25)); await G.rig.fade(0.0, 0.8); await sec(1.0)
	await say([["hani", "…어? 은실이, 저절로 움직여요.", "surprised"], ["seolha", "세 가닥이 서로를 당기고 있어. 하늘연섬, 영등섬, 그리고 흰뫼. 잘린 자리끼리, 다시 만나고 싶은 거야.", ""],
		["mujin", "끊어진 줄을 잇는 데에 연지기만 한 이가 또 있겠소. 하늬 낭자의 바람매듭이라면 될 것이오.", "smile"], ["hojin", "세 섬의 바람이 한꺼번에 닿는 데라면, 한 군데뿐이다. 흰마루.", ""],
		["yeoul", "또 올라가?! 방금 내려왔는데!", "surprised"], ["danhwi", "가위 든 사람도 느꼈을 거야. 이번에는 숨지 않고 나오겠지.", ""], ["eunbyeol", "(눈을 감은 채) 으응… 떡… 다섯 개만 더…", "smile"],
		["hani", "가요. 이번에는 꼭 물어볼 거예요. 왜 울면서 바람을 잘랐는지.", "smile"]])
	tk._want = 0.0; await G.rig.fade(1.0, 0.4); g.queue_free(); _cut_all(); r.want = 0.0; r._k = 0.0; var p := at(-112, 97); await finish(p, yaw_to(p, at(-60, 20))); G.hud.toast("끝막  샛별", "은실 세 가닥을 들고 흰마루로", "", 4.5)

func _cut_all() -> void:
	for w in _lines: if is_instance_valid(w): w.queue_free()
	_lines.clear()

# ------------------------------------------------------------------ before the morning, on the white summit
var _c := Vector3.ZERO           # the middle of the court
var _b: Sangun
var _m: CharModel                # the young king
var _gawi: MeshInstance3D
var _knot: MeshInstance3D
const WEST := Vector3(-0.691, 0, 0.722)            # where the star will stand

func _dawn() -> void:
	await begin("still", 0.6); await G.main.curtain("그 새벽, 흰마루", "", 2.6); _set_dawn(); await _three_winds(); await _meet_him(); await _share(); await _rise(); await _home(); _clear_dawn()

func _set_dawn() -> void:
	## under the curtain: everybody is there, some of them out of sight
	var tk: Talk = G.main.talk; var pl: Places = G.main.places; var w := G.world; var c := court(); _c = c; w.set_hour(4.5); w.aurora = 1.0; snow(0.0, 0.0, true); w.morning_star(0.0)
	var old: Array = G.foes.filter(func(f): return f is Sangun); _b = old[0] if old.size() else Foe.spawn("sangun", 3, 24, c, PI); _b.set_meta("lair", _b.global_position); _b.hold = true; G.main.scene_foe = _b; _tiger(c + Vector3(4.0, 0, -3.4), c + Vector3(0, 0, 4))
	tk.mouths["산군"] = func(s: float): _b.rig.voice = s
	var near := {seolha = Vector2(1.75, 2.1), mujin = Vector2(2.75, 1.35), hojin = Vector2(1.95, 0.35), eunbyeol = Vector2(-1.15, 1.35), danhwi = Vector2(-2.05, 1.95), yeoul = Vector2(-0.95, 0.15)}; var o := c + Vector3(0.2, 0, 2.6); var south := o + Vector3(-1.0, 0, 20.0); put("hani", o, south)
	for n: String in near: if has(n): tk.add(n, c + Vector3(near[n].x, 0, near[n].y), south)
	for n: String in ["sobyeol", "yeongdeung"]: var p := pl.person(n, down(c + Vector3(-12.0, 0, 15.0)), 0.0); p.held = true; p.visible = false
	_m = Npc.by.sobyeol.m; _m.set_meta("cold", true); _gawi = _m.hold("gawi", false, Transform3D(Basis(Vector3.RIGHT, PI).scaled(Vector3.ONE * 1.3), Vector3(0, -0.02, 0))); _gawi.visible = false
	_sun = LittleSun.new(); pl.add_child(_sun); _sun.visible = false; _knot = Fx.glow(0.30, Color("eaf2ff"), 1.0); pl.add_child(_knot); _tie(o + Vector3(-0.02, 1.34, 0.42)); Reach.of(G.hero.model).want = 0.0

func _tiger(p: Vector3, to: Vector3) -> void: _b.global_position = down(p); _b._face(yaw_to(p, to)); _b.still("sit"); _b.rest = true; _b.rig.gaze = to + Vector3(0, 1.4, 0)
func _tie(p: Vector3) -> void:
	## the place between her hands where the threads meet
	_knot.global_position = p; var r := Reach.of(G.hero.model); r.at = p; r.apart = 0.15; r.under = 0.55
	for t in _lines: t.hand(p)
func _clear_dawn() -> void:
	G.rig.cover(1.0); _knot.queue_free(); _cut_all(); _sun.queue_free(); _sun = null; for m: CharModel in G.main.talk.cast.values(): if is_instance_valid(m) and m.has_meta("reach"): m.get_meta("reach").want = 0.0; m.get_meta("reach")._k = 0.0
	leave(); G.main.places.dismiss("sobyeol"); G.main.places.dismiss("yeongdeung"); G.main.scene_foe = null; _b.hold = false; _b.global_position = _b.get_meta("lair"); _b._face(PI); _b.still("lie"); _b.rest = true; _m = null

func _three_winds() -> void:
	## one thread from every island
	var tk: Talk = G.main.talk; var pl: Places = G.main.places; var c := _c; var o: Vector3 = tk.cast.hani.global_position; var knot := _knot.global_position; var r := Reach.of(G.hero.model)
	G.rig.stand(c + Vector3(3.3, 2.9, -9.9), c + Vector3(0.9, 1.9, 9.0)); await G.rig.fade(0.0, 1.0); await sec(2.8); await cut(o + Vector3(1.25, 1.55, 2.15), o + Vector3(0.25, 1.36, 0.0), 0.35)
	await say([["hani", "하나는 하늘연섬. 하나는 영등섬. 그리고 하나는, 여기 흰뫼.", ""], ["산군", "…멀리서 따뜻한 바람 냄새가 난다. 셋 다, 너를 찾고 있구나."], ["hani", "끊어진 연줄은 버리는 게 아니라 잇는 거라고, 할매가 그러셨어요. …이을게요!", "smile"]])
	tk._want = 0.0; await G.rig.fade(1.0, 0.3); G.rig.stand(o + Vector3(1.5, 2.15, -3.4), o + Vector3(-2.0, 2.7, 12.0)); r.want = 1.0; r._k = 0.8; Sfx.music("ascend", 1.0); await G.rig.fade(0.0, 0.3)
	for i in 3:
		var t := WindThread.new(); pl.add_child(t); t.speed = 0.55; t.set_up(knot, knot + THREADS[i][1], THREADS[i][2], 0.006, 1.0, 5.0 if i < 2 else 0.0); _lines.append(t); Sfx.play("whoosh", o, 0.0, 0.8 + 0.12 * i); await sec(1.7)
		Fx.ring(knot, THREADS[i][2], 2.2 + i, 1.1); Fx.light(knot, THREADS[i][2], 8.0, 0.8); Fx.leaves(o + Vector3(0, 1.0, 0), [Color("f2b04a"), Color("ff9ab8"), Color("eef4ff")][i], 2.6, 2); Sfx.play("glint", o, 0.0, 1.0 + 0.12 * i); _knot.scale *= 1.16
	await sec(1.0); Sfx.music("boss_voice", 0.6); await say([["???", "…잇지 마라."]])

func _meet_him() -> void:
	## the one with the scissors, and what he has in his arms
	var tk: Talk = G.main.talk; var c := _c; var o := c + Vector3(0.2, 0, 2.6); var s := c + Vector3(-3.0, 0, 5.5); var f := (o - s).normalized(); var q := Vector3(-f.z, 0, f.x); tk._want = 0.0; await G.rig.fade(1.0, 0.25)
	var up := func(y: float) -> Vector3: return Vector3(0, y, 0)
	tk.alias = {sobyeol = "???"}; bring("sobyeol", s - f * 6.2, o, "walk"); _sun.visible = true; _sun.look = o + up.call(1.5); _hold(_m); Reach.of(_m)._k = 1.0; put("hani", o, s); _tie(o - f * 0.42 + up.call(1.34))
	for a: Array in [["yeoul", 0.75, -1.15], ["danhwi", 1.55, -2.15], ["eunbyeol", 1.05, 1.15], ["seolha", 1.75, 1.95], ["mujin", 2.15, -0.75], ["hojin", 1.95, 0.55]]: if tk.cast.has(a[0]): put(a[0], o + f * a[1] + q * a[2], s)
	see(o + f * 0.78 + q * 0.52 + up.call(1.66), s + up.call(1.32)); await G.rig.fade(0.0, 0.3); await _walk(_m, s, 4.2)
	await say([["sobyeol", "…그 매듭을 풀어라. 바람이 이어지면, 이 아이가 다시 운다.", "sorrow"], ["mujin", "흰 용포에, 불에 그을린 소매… 소별왕…!", "surprised"]]); tk.alias = {}
	await cut(s + f * 1.42 + q * 0.42 + up.call(1.02), s + up.call(1.34)); _sun.look = G.rig.head(); await say([["eunbyeol", "저 아이… 해야. 하늘에 있는 해랑 똑같이 생겼어!", "surprised"], ["sobyeol", "데인다. 물러서라. …착하지, 울지 마라. 금방 재워 주마.", "sorrow"]])
	# she who brings the wind
	tk._want = 0.0; var gp := (o + s) * 0.5 - q * 1.25; var mid := (o + s) * 0.5; await cut(mid + q * 2.75 + up.call(1.60), mid + up.call(1.30)); _sun.look = G.rig.head()
	for i in 4: Fx.leaves(gp + up.call(1.0), Color("ff9ab8"), 2.6, 2); Fx.motes(gp + up.call(0.4), Color(0.90, 1.0, 0.97), 5, 1.8, 0.05, 2.0, -2.2); Sfx.play("whoosh", gp, 0.0, 1.1); await sec(0.22)
	Fx.light(gp + up.call(1.4), Color("e8fff6"), 12.0, 1.2); await G.rig.fade(1.0, 0.25, Color(1, 1, 1)); bring("yeongdeung", gp, mid + q); await G.rig.fade(0.0, 0.5, Color(1, 1, 1)); Sfx.music("cradle", 1.2)
	await say([["yeongdeung", "세 바람이 다 이어졌구나. 약속대로, 그 아이 이야기를 해 주마.", "smile"], ["sobyeol", "…할망. 그만두십시오.", "sorrow"], ["yeongdeung", "옛날 옛적에 하늘에 해가 둘이라, 사람도 들도 타들어 갔단다. 어린 왕이 활을 들고, 하나를 쏘아 떨어뜨렸지.", ""]])
	await cut(s + f * 1.40 - q * 0.40 + up.call(1.04), s + up.call(1.36)); _sun.look = G.rig.head()
	await say([["sobyeol", "모두가 만세를 불렀다. 나도 웃었지. …그런데 떨어진 자리에 가 보니, 울고 있더군. 아직 따뜻했고, 혼자였다.", "sorrow"], ["sobyeol", "그날부터 내가 안고 다녔다. 바람이 닿으면 불이 자란다. 석 달 전에는 온 하늘을 태울 뻔했지. …그래서 잘랐다. 세 섬의 바람을.", ""]])
	put("yeongdeung", gp - f * 1.3 - q * 0.3, mid + q); await cut(s + f * 1.55 + q * 0.95 + up.call(1.62), o + f * 0.3 - q * 0.45 + up.call(1.32)); await say([["yeoul", "그 바람이 끊겨서 섬이 셋이나 가라앉을 뻔했어! 알고 있었어?!", "angry"]])
	await cut(s + f * 1.40 + q * 0.42 + up.call(1.04), s + up.call(1.36)); _sun.look = G.rig.head(); await say([["sobyeol", "알고 있었다. …한 아이와 세 섬. 나는, 끝내 고르지 못했다.", "sorrow"], ["yeongdeung", "그 긴 세월을, 왜 한 번도 말하지 않았느냐.", "sorrow"], ["sobyeol", "왕은… 혼자 드는 것이니까.", ""]])
	tk._want = 0.0; await sec(0.5); await G.rig.fade(1.0, 0.25); _tiger(o + f * 9.4 - q * 1.5, s); put("hojin", o + f * 4.5 + q * 0.95, s, "idle_arms"); see(o + f * 2.5 + q * 0.3 + up.call(1.62), o + f * 7.0 - q * 0.45 + up.call(1.95)); await G.rig.fade(0.0, 0.25); await say([["산군", "…나도 그리 여겼다. 그래서, 얼어붙었지."], ["hojin", "혼자 들면 얼거나 타거나, 둘 중 하나더라.", ""]])
	await cut(s - f * 0.95 + q * 0.62 + up.call(1.74), o + up.call(1.30)); await say([["hani", "손이… 다 데셨잖아요. 여기까지 혼자, 얼마나 뜨거우셨어요.", "sorrow"], ["hani", "저희, 어제는 추위를 나눠 마셨어요. 그랬더니 견딜 만했어요. …볕은 나누면, 따뜻하지 않을까요?", "smile"]])
	await cut(s + f * 1.40 - q * 0.40 + up.call(1.04), s + up.call(1.36)); _sun.look = G.rig.head(); await say([["sobyeol", "…바보 같은 소리. 너희까지 데인다.", "surprised"]])
	tk._want = 0.0; await G.rig.fade(1.0, 0.25); put("danhwi", o + f * 0.35 - q * 1.95, s); see(s + f * 1.5 + q * 0.35 + up.call(1.60), o + f * 0.6 - q * 0.35 + up.call(1.30)); await G.rig.fade(0.0, 0.25); await say([["danhwi", "불 다루는 건 내 일이야. 이리 줘 봐.", "smile"], ["yeoul", "…물질도 혼자는 안 해. 둘이 들어가서, 둘이 나오는 거야.", "smile"], ["eunbyeol", "아기는 배고프면 울어! 떡 먹을래?", "joy"]])

const RING := ["eunbyeol", "seolha", "hojin", "hani", "sobyeol", "yeongdeung", "danhwi", "mujin", "yeoul"]
func _dir(deg: float) -> Vector3: var a := deg_to_rad(deg); return Vector3(sin(a), 0, cos(a))
func _ring_up(o: Vector3) -> Vector3:
	var tk: Talk = G.main.talk; var top := down(o) + Vector3(0, 1.26, 0); var l := RING.filter(func(n): return tk.cast.has(n))
	for i in l.size():
		var n: String = l[i]; put(n, o + _dir(84.0 + 276.0 * i / (l.size() - 1)) * (1.14 if n != "eunbyeol" else 1.02), o, "idle"); var r := Reach.of(tk.cast[n]); r.at = top; r.apart = 0.27; r.under = 0.15; r.want = 1.0 if n == "sobyeol" else 0.0; r._k = r.want
	_tiger(o + _dir(196.0) * 4.9, o); _b.rig.gaze = top; _knot.visible = false; for t in _lines: t.want = 0.0
	_sun.global_position = top; _sun.look = o + _dir(42.0) * 2.6 + Vector3(0, 1.7, 0); return top

func _share() -> void:
	## many hands around one small sun; the circle is open on the viewer's side
	var tk: Talk = G.main.talk; tk._want = 0.0; await G.rig.fade(1.0, 0.35); var o := _c + Vector3(-1.6, 0, 4.4); var top := _ring_up(o); var l := RING.filter(func(n): return tk.cast.has(n)); see(o + _dir(42.0) * 2.50 + Vector3(0, 1.64, 0), top + Vector3(0, 0.16, 0)); await G.rig.fade(0.0, 0.35); await sec(0.5)
	var k := 0
	for n: String in l: if n != "sobyeol": Reach.of(tk.cast[n]).want = 1.0; Sfx.play("glint", o, -8.0, 0.9 + 0.07 * k); k += 1; await sec(0.24)
	_sun.calm = 0.18; await sec(0.5); await say([["hani", "하나, 둘…!", "smile"], ["산군", "마침, 추위가 조금 남았다. …식혀 주마."]]); tk._want = 0.0; var bm := _b.global_position + _b.fwd() * 1.5 + Vector3(0, 3.1, 0)
	for i in 7: Fx.motes(bm.lerp(top, 0.15 + i * 0.12), Color(0.86, 0.95, 1.0, 0.55), 3, 1.3, 0.16, 0.4, 0.1, "up", false); await sec(0.10)
	Sfx.play("steam", o, -4.0); _sun.calm = 0.34; await sec(0.6)
	# three winds carry three voices
	for t in _lines: t.want = 1.0; t.speed = 1.4; t.hand(top)
	for q: Array in [[0, "이무기", "하늬. …좋은 바람이 되었구나.", 0.50], [1, "큰하르방", "이 늙은 돌도, 한 손 보태마.", 0.64], [1, "mongdol", "나도! 나도 할래! 호오, 호오!", 0.76], [0, "halmae", "옳지. 여럿이 들면, 해님도 솜털이제.", 1.0]]:
		_lines[q[0]].send(); Sfx.play("whoosh", o, -6.0, 1.2); Fx.motes(top, THREADS[q[0]][2], 5, 1.6, 0.04, 0.9, -0.6); _sun.calm = q[3]; await say([[q[1], q[2], "smile"]])
	tk._want = 0.0; _lines[2].send(); Sfx.jingle("light"); Fx.ring(top, Color("ffe6b0"), 4.0, 1.2); var t := 0.0
	while t < 1.6: await frame(); t += get_process_delta_time(); _sun.mood = smoothstep(0.1, 1.4, t)
	await sec(0.4)

func _embrace(o: Vector3, g: Vector3) -> void:
	## he holds it again, this time at ease; the others make a half circle behind him
	var tk: Talk = G.main.talk; var s := Vector3(g.z, 0, -g.x); var p := o - g * 0.5; put("sobyeol", p, p + g * 4.0, "idle"); _hold(_m); Reach.of(_m)._k = 1.0
	for a: Array in [["yeongdeung", -0.95, 0.20, 4.0], ["hani", 0.95, 0.45, 2.0], ["hojin", 1.65, 1.10, 2.0], ["eunbyeol", 0.42, 1.25, 3.0], ["danhwi", -1.75, 1.15, 3.0], ["mujin", -0.62, 1.55, 3.0], ["yeoul", 2.35, 1.75, 2.0], ["seolha", -2.45, 1.95, 3.0]]:
		if tk.cast.has(a[0]): put(a[0], p + s * a[1] - g * a[2], p + g * a[3], "idle"); var r := Reach.of(tk.cast[a[0]]); r.want = 0.0; r._k = 0.0
	_tiger(p - g * 5.4 + s * 1.2, p); _b.rig.gaze = _sun.global_position; see(p + g * 1.66 + s * 0.46 + Vector3(0, 1.33, 0), p + s * 0.10 + Vector3(0, 1.40, 0)); _sun.look = G.rig.head()

func _rise() -> void:
	## it gets a name and a place in the sky
	var tk: Talk = G.main.talk; var o := _c + Vector3(-1.6, 0, 4.4); var top := down(o) + Vector3(0, 1.26, 0); var g := _dir(42.0); Sfx.music("lullaby", 1.5); for w in _lines: w.want = 0.0
	await cut(top + g * 1.02 - Vector3(0, 0.02, 0), top + Vector3(0, 0.04, 0), 0.3); _sun.look = G.rig.head(); await sec(0.9); await say([["eunbyeol", "…웃었다! 방금 웃었지?", "joy"], ["hojin", "…웃었네.", "smile"]])
	tk._want = 0.0; await G.rig.fade(1.0, 0.25); _embrace(o, g); await G.rig.fade(0.0, 0.3)
	await say([["sobyeol", "…따뜻하구나. 뜨거운 것이 아니라. …너는, 이런 아이였구나.", "smile"], ["yeongdeung", "이제 이름을 주려무나. 이름도 없이 떨어진 아이 아니냐.", "smile"], ["sobyeol", "…해가 아니어도 좋다. 별이 되어라. 새벽마다 해보다 먼저 떠서, 모두의 길을 밝혀라.", "sorrow"], ["sobyeol", "…샛별아.", "smile"]])
	# side by side, all eyes on the sky in the west
	tk._want = 0.0; await G.rig.fade(1.0, 0.4); var w := Vector3(WEST.z, 0, -WEST.x); var row := o + WEST * 0.6; var i := 0; var l := ["mujin", "seolha", "yeoul", "hani", "sobyeol", "hojin", "danhwi", "eunbyeol", "yeongdeung"].filter(func(n): return tk.cast.has(n))
	for n: String in l: var r := Reach.of(tk.cast[n]); r.want = 0.0; r._k = 0.0; var p := row + w * (i - (l.size() - 1) * 0.5) * 0.86 + WEST * (0.18 * (i % 2) - 0.10 * absf(i - 4.0)); put(n, p, p + WEST * 20.0, "idle"); i += 1
	_tiger(row + w * 5.6 - WEST * 0.6, row + w * 5.6 + WEST * 20.0); var mid: Vector3 = tk.cast.sobyeol.global_position; var from := mid + WEST * 0.42 + Vector3(0, 1.30, 0); _sun.global_position = from; var rm := Reach.of(_m); rm.at = from; rm.apart = 0.20; rm.under = 0.75; rm.want = 1.0; rm._k = 1.0; _sun.look = from + WEST * 9.0
	var e := row - WEST * 4.9 + w * 0.5 + Vector3(0, 2.15, 0); var star := World.STAR.normalized(); G.rig.stand(e, e + WEST * 20.0 + Vector3(0, 3.4, 0)); Sfx.music("ascend", 1.2); await G.rig.fade(0.0, 0.5); await sec(0.9); rm.want = 0.0
	var t := 0.0; var far := e + star * 620.0; var puff := 0.0; _sun.steams = false; Sfx.play("whoosh", o, 0.0, 0.7)
	while t < 9.0:
		await frame(); var dt := get_process_delta_time(); t += dt; puff -= dt; var x := clampf(t / 8.4, 0.0, 1.0); var y := pow(x, 3.4)
		_sun.global_position = from.lerp(far, y) + Vector3(0, 2.7 * sin(minf(x * 2.0, 1.0) * PI * 0.5) * (1.0 - y), 0); _sun.star = smoothstep(0.45, 0.86, x); _sun.size = 0.155 * (1.0 + 1.5 * smoothstep(0.0, 0.34, x) + y * 46.0) * (1.0 - smoothstep(0.90, 1.0, x)); _sun.glow = 1.0 + 4.0 * smoothstep(0.0, 0.4, x); _sun.look = e; G.world.morning_star(smoothstep(0.82, 1.0, x))
		for n: String in tk.cast: var m: CharModel = tk.cast[n]; if m.look: m.look.on = true; m.look.target = _sun.global_position if x < 0.7 else m.global_position + star * 60.0 + Vector3(0, 1.4, 0)
		_b.rig.gaze = _sun.global_position if x < 0.7 else _b.global_position + star * 60.0
		if puff < 0.0 and x < 0.62: puff = 0.12; Fx.motes(_sun.global_position, Color("ffdf9c"), 5, 1.6, 0.03, 0.5, 0.3); Fx.leaves(_sun.global_position, Color("ffe0ec"), 1.2)
	_sun.visible = false; Sfx.jingle("pearl"); t = 0.0
	while t < 1.6: await frame(); t += get_process_delta_time(); G.world.morning_star(1.0 + 2.2 * smoothstep(0.0, 0.25, t) * (1.0 - smoothstep(0.35, 1.6, t)))
	t = 0.0
	while t < 7.0: await frame(); t += get_process_delta_time(); var x := smoothstep(0.0, 1.0, t / 7.0); G.world.aurora = 1.0 - x; G.world.set_hour(lerpf(4.5, 6.3, x))
	await sec(0.8)

func _home() -> void:
	## somebody who has not eaten for a very long time
	var tk: Talk = G.main.talk; tk._want = 0.0; await G.rig.fade(1.0, 0.4); _cut_all(); var s := _c + Vector3(-2.2, 0, 4.6); var d := Vector3(0.94, 0, -0.34).normalized(); var q := Vector3(-d.z, 0, d.x); var hj := s + d * 1.75; put("sobyeol", s, hj, "idle"); put("hojin", hj, s, "idle_arms"); put("hani", s + d * 1.70 - q * 1.15, s, "idle"); put("yeongdeung", s - d * 0.55 - q * 1.45, hj, "idle")
	for n: Array in [["danhwi", 3.05, -0.55], ["mujin", 3.5, -1.5], ["eunbyeol", 2.45, -2.05], ["seolha", 3.3, -2.45], ["yeoul", 1.15, -2.45]]: if tk.cast.has(n[0]): put(n[0], s + d * n[1] + q * n[2], s, "idle")
	_tiger(_c + Vector3(3.6, 0, -2.6), s); see(s + d * 0.72 + q * 2.25 + Vector3(0, 1.56, 0), s + d * 0.85 - q * 0.35 + Vector3(0, 1.34, 0)); await G.rig.fade(0.0, 0.5); await sec(0.7)
	await say([["hojin", "…밥은, 먹고 다녔냐?", ""]]); tk._want = 0.0; await sec(0.9); await say([["sobyeol", "……아니.", "sorrow"], ["hojin", "내려가자. 구들할멈 밥상 앞에서는, 왕이라도 두 그릇은 먹어야 일어난다.", "smile"], ["산군", "…꿩도, 있다."]])
	# the scissors, before the star
	tk._want = 0.0; await G.rig.fade(1.0, 0.25); var w := Vector3(WEST.z, 0, -WEST.x); var h := s + w * 1.18; put("sobyeol", s, h, "idle"); put("hani", h, s, "idle"); put("hojin", s + WEST * 2.3 - w * 1.0, s, "idle_arms"); put("yeongdeung", s + WEST * 2.6 + w * 2.1, h, "idle"); var p := s + w * 0.56 + Vector3(0, 1.20, 0)
	for n: Array in [["danhwi", -4.2, -1.2], ["mujin", -4.6, 0.2], ["eunbyeol", -4.0, 1.2], ["seolha", -4.7, 2.0], ["yeoul", -4.1, 2.9]]: if tk.cast.has(n[0]): put(n[0], s + WEST * n[1] + w * n[2], s, "idle")
	for a: Array in [[_m, 2, 0.05], [G.hero.model, 3, 0.10]]: var r := Reach.of(a[0]); r.hands = a[1]; r.at = p; r.apart = a[2]; r.under = 0.95; r.want = 1.0; r._k = 1.0
	_gawi.visible = true; G.world.set_hour(5.6); see(p - WEST * 1.32 + Vector3(0, 0.24, 0), p + Vector3(0, 0.16, 0)); await G.rig.fade(0.0, 0.25)
	await say([["sobyeol", "이것은 네가 가져가라. …두 번 다시, 바람을 자르지 못하게.", "sorrow"], ["hani", "그럼 연줄 다듬을 때 쓸게요. 가위는 원래, 무언가를 만들 때 쓰는 거니까요.", "smile"]])
	tk._want = 0.0; await sec(0.2); await G.rig.fade(1.0, 0.3); for m: CharModel in [_m, G.hero.model]: var r := Reach.of(m); r.want = 0.0; r._k = 0.0; r.hands = 3
	_gawi.visible = false; G.world.set_hour(6.5); var y: Vector3 = tk.cast.yeongdeung.global_position; put("yeongdeung", y, y - WEST * 3.0, "idle"); see(y - WEST * 2.1 - w * 0.55 + Vector3(0, 1.58, 0), y - w * 0.35 + Vector3(0, 1.42, 0)); await G.rig.fade(0.0, 0.3)
	await say([["yeongdeung", "바람은 숨에서 태어나고, 해는 품에서 식는구나. …자, 이제 봄이다.", "joy"]]); tk._want = 0.0
	for i in 5: for a in 4: Fx.leaves(y + Vector3(cos(a * 1.6 + i) * 2.6, 1.6, sin(a * 1.6 + i) * 2.6), Color("ffb3c8"), 2.8, 2); await sec(0.22)
	await G.rig.fade(1.0, 1.2, Color(1, 1, 1))

# ------------------------------------------------------------------ the kites of three islands
func _farewell() -> void:
	var tk: Talk = G.main.talk; tk.open = true; G.paused = true; Sfx.music("still", 1.0); await G.main.curtain("며칠 뒤, 흰나루", "", 2.6); await pier(8.6)
	await say([["maru", "이야, 돛대의 고드름이 죄다 녹았네! 물이 뚝뚝, 봄 처마 같아!", "joy"], ["hojin", "다음 보름 전에는 돌아온다. 꿩 갚을 차례거든.", ""], ["eunbyeol", "방금 웃었지? 웃었어!", "joy"], ["hojin", "안 웃었다.", ""], ["danhwi", "…웃었네.", "fun"],
		["seolha", "들어 봐. 세 섬의 바람이 한 줄로 이어졌어. 이런 소리는… 처음이야.", "smile"], ["mujin", "이 하늘을 그리면, 제목은 역시 '하늘연'이겠구려.", "fun"], ["maru", "자, 연지기님! 이제 어디로든 갈 수 있어. 어디로 모실까?", "joy"], ["hani", "그 전에, 연부터 띄워요! 세 섬 어디에서든 다 보이게!", "joy", "cheer"]])
	tk._want = 0.0; await G.rig.fade(1.0, 0.8); leave(); tk.open = true; await _last_picture(tk)

func _last_picture(tk: Talk) -> void:
	## the gate of the white court, everybody side by side, below them the island and above it the kites of three winds
	var o := down(court() + Vector3(-0.3, 0, 22.7)); var far := o + Vector3(1.5, 0, 90.0); var old: Array = G.foes.filter(func(f): return f is Sangun); snow(0.0, 0.0, true); G.world.aurora = 0.0; G.world.morning_star(1.0)
	tk.cast = {hani = G.hero.model}; put("hani", o + Vector3(0.1, 0, 0.1), far, "idle"); bring("sobyeol", o + Vector3(1.02, 0, 0.0), far).set_meta("cold", true)
	for q: Array in [["eunbyeol", 2.75, 0.25, "happy"], ["hojin", 1.95, -0.2, "idle_arms"], ["danhwi", -0.85, -0.1, "idle_arms"], ["yeoul", -1.75, 0.2, "wave"], ["seolha", -2.65, 0.0, "idle_b"], ["mujin", -3.55, -0.15, "idle"]]: if has(q[0]): tk.add(q[0], o + Vector3(q[1], 0, q[2]), far).play(q[3], 0.0, 1.0, randf())
	if old.size(): _b = old[0]; _b.set_meta("lair", _b.global_position); G.main.scene_foe = _b; _tiger(o + Vector3(4.7, 0, -0.3), far)
	var k := Kites.new(); G.main.add_child(k); _gaze(tk, k); await G.main.credits(k, o + Vector3(0.0, 3.75, -6.6), o + Vector3(1.2, 3.1, 60.0)); k.queue_free(); leave(); G.main.scene_foe = null
	if old.size(): _b.global_position = _b.get_meta("lair"); _b._face(PI); _b.still("lie"); _b.rest = true

func _gaze(tk: Talk, k: Kites) -> void:
	## everybody follows a kite of their own, and sometimes looks for another one
	var i := 0
	while is_instance_valid(k) and not tk.cast.is_empty():
		i = 0
		for m in tk.cast.values():
			if is_instance_valid(m) and m is CharModel and m.look: m.look.on = true; m.look.target = k.place(i * 2 + int(G.world.clock * 0.13 + i * 0.37))
			i += 1
		if is_instance_valid(_b): _b.rig.gaze = k.place(1 + int(G.world.clock * 0.09))
		await frame()
