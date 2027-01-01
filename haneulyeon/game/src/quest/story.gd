class_name Story extends Node
## What every tale of a land is told with: waiting, meeting, talking, fighting, trading. The tales themselves are in src/lands/tale1.gd …

var q: Quest
var _busy := false               # one scene at a time

func list() -> Array: return []                    # [id, name, coroutine, a favour rather than the main tale]
func bar(_k: String) -> String: return ""           # why a shrine cannot be lit yet
func settled() -> void: pass                        # the land after its tale, each time it is entered
func small() -> Dictionary: return {}               # villager -> [what they say, what they say after the tale]
func trade() -> Dictionary: return {}               # villager -> coroutine that sells or makes something

# ------------------------------------------------------------------ tools
func P(k: String) -> Vector3: var a: Array = G.world.marks.npc[k]; return Vector3(a[0], a[1], a[2])
func S(k: String) -> Vector3: var a: Array = G.world.marks.sotdae[k]; return Vector3(a[0], a[1], a[2])
func at(x: float, z: float) -> Vector3: return Vector3(x, G.world.height(x, z), z)
func has(n: String) -> bool: return n in G.st.party
signal _never                    # a tale whose world is gone waits for this and ends with it
func sec(t: float) -> void:
	if not is_inside_tree(): await _never
	await get_tree().create_timer(t).timeout
func frame() -> void:
	if not is_inside_tree(): await _never
	await get_tree().process_frame

func reach(p: Vector3, r: float, dy := 8.0) -> void:
	while true:
		var d := G.hero.global_position - p
		if not G.paused and Vector2(d.x, d.z).length() < r and absf(d.y) < dy: return
		await sec(0.12)

func calm() -> void:
	## wait until nothing else is going on
	while G.paused or _busy or not G.hero.alive() or G.hero.state in [Hero.BUSY, Hero.HURT, Hero.CLIMB, Hero.GLIDE, Hero.AIR, Hero.SWIM, Hero.MANTLE]: await sec(0.1)

func meet(k: String) -> Npc:
	## until the player speaks to somebody
	var box := [false]; var n: Npc = Npc.by.get(k)
	if n: n.mark = "quest"; n.tint = Color("ffd257")
	q.waiting[k] = func(): box[0] = true
	while not box[0]: await frame()
	if n: n.mark = "npc"; n.tint = Color("ffe6a8")
	return n

func here(words: Array) -> Array:
	## what somebody would say who has not come along stays unsaid
	return words.filter(func(w: Array) -> bool: var n: String = w[0]; return not Roster.WHO.has(n) or n == "hani" or has(n) or Npc.by.has(n) or G.main.talk.cast.has(n))
func say(words: Array) -> void: await G.main.talk.say(here(words))

func scene(k: String, words: Array, others := []) -> void:
	## a whole conversation with one person
	while _busy: await frame()
	_busy = true; words = here(words); var n: Npc = Npc.by[k]; var l := others.duplicate()
	for w: Array in words: if w[0] != k and w[0] != "hani" and not w[0] in l: l.append(w[0])
	l = l.filter(func(x): var c: String = x.trim_prefix("+"); return Npc.by.has(c) or (Roster.WHO.has(c) and c in G.st.party))
	await G.main.talk.stage(n, l, true, "hani"); await G.main.talk.say(words); await G.main.talk.close(); _busy = false

func lit(k: String) -> void:
	while not k in G.st.lit: await sec(0.15)

func join(n: String) -> void:
	if n in G.st.party: Crew.meet(n); G.hero.set_team(Crew.row()); return
	Crew.meet(n); G.main.places.dismiss(n); G.hero.set_team(Crew.row()); var i: Dictionary = Roster.WHO[n]; Sfx.jingle("join"); G.hud.toast("%s 합류" % i.ko, "%s  ·  %s의 기운" % [i.title, G.ELEM[i.el].name], G.ELEM[i.el].id, 4.0); G.save()

func band_up(band: Array, p: Vector3, r := 3.0, lvl := 0) -> Array:
	var L := maxi(lvl, G.st.lvl); var l := []
	for i in band.size(): var a := i * TAU / band.size() + 0.4; var o := p + Vector3(cos(a), 0, sin(a)) * (r if band.size() > 1 else 0.0); o.y = Props.top(o.x, o.z, p.y + 5.0); l.append(Foe.spawn(band[i][0], band[i][1], L, o, a)); Fx.swap(o, G.ELEM[band[i][1]].col)
	for f: Foe in l: f.brood = l
	return l

func pier(hour: float, tune := "journey") -> void:
	## on the landing stage: first the ship, then the faces. The ferryman stands there, the travellers around him
	var tk: Talk = G.main.talk; G.world.set_hour(hour); var g: Array = G.world.marks.spot.harbour; var y: float = g[1]; var turn := Transform3D(Basis(Vector3.UP, deg_to_rad(g[3])), Vector3(G.world.marks.spot.ship[0], y, G.world.marks.spot.ship[2]))
	var on := func(x: float, z: float, up := 0.0) -> Vector3: return turn * Vector3(x, up, z - 7.1)          # z = 0 where the pier ends
	var e: Vector3 = on.call(-0.05, 4.45, 1.58); var mp: Vector3 = on.call(-1.15, 2.0); var hp: Vector3 = on.call(-0.15, 1.75); var l := {maru = [mp, hp.lerp(e, 0.45)], hani = [hp, mp.lerp(e, 0.45)]}; var spots := {eunbyeol = Vector2(0.60, 2.15), seolha = Vector2(1.16, 1.35), mujin = Vector2(0.30, 0.80), danhwi = Vector2(-0.62, 0.72), yeoul = Vector2(-1.03, 0.90), hojin = Vector2(0.84, 0.42)}
	for n: String in spots: if has(n): var p: Vector3 = on.call(spots[n].x, spots[n].y); l[n] = [p, mp.lerp(e, 0.4 if n != "eunbyeol" else 0.9)]
	await tk.arrange(l, e, on.call(-0.05, 1.7, 1.34), false); G.rig.stand(on.call(0.4, -8.6, 2.5), on.call(-0.6, 7.0, 4.2)); Sfx.music(tune, 1.0); await G.rig.fade(0.0, 0.8); await sec(4.2)      # the ship first, then the faces
	await G.rig.fade(1.0, 0.4); G.rig.stand(e, on.call(-0.05, 1.7, 1.18)); tk._place(); await G.rig.fade(0.0, 0.4)

func lead(n: Npc, way: Array, l: QuestLine = null, speed := 3.4) -> void:
	## a little one hops ahead and waits when the hero stays behind; who runs ahead finds him hurrying after
	n.held = true
	for q: Vector2 in way:
		var to := Vector3(q.x, 0, q.y)
		while true:
			var p := n.global_position; var d := to - p; d.y = 0; var far := G.hero.global_position.distance_to(p)
			if d.length() < 0.5 or far > 120.0: break
			if l: l.at = p
			var dt := get_process_delta_time()
			var e := G.hero.global_position - p; var behind := far > 13.0 and Vector2(e.x, e.z).dot(Vector2(d.x, d.z)) < 0.0
			if G.paused or behind:
				if n.m.puppet: n.m.puppet.hopping = 0.0
				if behind:
					n.want = atan2(-e.x, -e.z)
					if n.m.cur != "greet" or n.m.time() > 2.4: n.m.play("greet", 0.2, 1.0, -1.0, true)
			else:
				var s := speed * (1.45 if far < 4.0 else (1.7 if far > 13.0 else 1.0)); p += d.normalized() * minf(s * dt, d.length()); p.y = Props.top(p.x, p.z, p.y + 1.6); n.hop_to(p, atan2(-d.x, -d.z)); n.m.play("idle", 0.2); n.m.set_shadow(p + Vector3(0, 0.02, 0), G.world.normal(p.x, p.z), 0.5)
				if n.m.puppet: n.m.puppet.hopping = s
			await frame()
	if n.m.puppet: n.m.puppet.hopping = 0.0
	n.held = false; n.go(n.global_position, n.face)

func guide(n: Npc, way: Array, l: QuestLine = null, words := [], speed := 4.3) -> void:
	## somebody who knows the country goes ahead: waits when one falls behind, leaves tracks in the snow, says a few words on the way [after so many metres, text]
	n.held = true; var gone := 0.0; var said := 0; var step := 0.0; var side := 1.0; var run := "rifle_run" if n.key == "hojin" else "run"; var stand := "rifle_idle" if n.key == "hojin" else n.idle; var first := 0; var b := 1e9
	if n.key == "hojin": Gear.draw(n.m, true)
	for i in way.size(): var d: float = (way[i] as Vector2).distance_to(Vector2(n.global_position.x, n.global_position.z)); if d < b: b = d; first = i
	for i in range(first, way.size()):
		var to := Vector3(way[i].x, 0, way[i].y); var wait := false
		while is_instance_valid(n):
			var p := n.global_position; var d := to - p; d.y = 0; var e := G.hero.global_position - p; e.y = 0; var far := e.length()
			if d.length() < 0.5: break
			if l: l.at = p
			wait = far > (7.0 if wait else 12.0) and e.dot(d) < far * d.length() * 0.3
			if G.paused or wait:
				if wait: n.want = atan2(-e.x, -e.z); if n.m.cur != "greet" or n.m.time() > 2.4: n.m.play("greet" if far > 16.0 else stand, 0.25)
				await frame(); continue
			var dt := get_process_delta_time(); var s := speed * (1.25 if far < 3.4 else (1.7 if far > 12.0 else 1.0)); var m := minf(s * dt, d.length()); p += d.normalized() * m; p.y = lerpf(p.y, Props.top(p.x, p.z, p.y + 1.3), 1.0 - exp(-16.0 * dt)); n.position = p; n.want = atan2(-d.x, -d.z); n.m.play(run, 0.2, s / 4.3); n.m.set_shadow(p + Vector3(0, 0.02, 0), G.world.normal(p.x, p.z), 0.5); gone += m; step += m
			if step > 0.82:
				step = 0.0; side = -side; Sfx.play("step", p, -7.0)
				if Frost.on: Frost.on.mark(p + Vector3(cos(n.face), 0, -sin(n.face)) * 0.10 * side, n.face, 0, side, Vector2(0.16, 0.34))
			if said < words.size() and gone > float(words[said][0]) and not Murmur.live.has(n): Murmur.over(n, words[said][1]); said += 1
			await frame()
	if is_instance_valid(n): n.held = false; n.go(n.global_position, n.face); n.m.play(stand, 0.3)

var _aid := false                # somebody helps in the fight that is on
func cover(n: Npc, every := 2.6, k := 0.55) -> void:
	## the hunter shoots along from where he stands until the fight is over
	_aid = true; n.held = true; var t := 1.2; Gear.draw(n.m, true); n.m.play("rifle_idle", 0.2)
	while _aid and is_instance_valid(n):
		await frame()
		if G.paused: continue
		t -= get_process_delta_time(); var b: Foe = null; var bd := 34.0
		for f in foes: if is_instance_valid(f) and f.alive() and f.global_position.distance_to(n.global_position) < bd: bd = f.global_position.distance_to(n.global_position); b = f
		if b == null: continue
		var d := b.global_position - n.global_position; n.want = atan2(-d.x, -d.z)
		if t > 0.0: if n.m.cur == "rifle_fire" and n.m.time() > 1.1: n.m.play("rifle_idle", 0.2)
		else:
			t = every * randf_range(0.8, 1.2); n.m.play("rifle_fire", 0.06, 1.0, 0.0, true); var o := n.global_position + Vector3(0, 1.38, 0) + Vector3(-sin(n.face), 0, -cos(n.face)) * 0.95; var v := (b.mid() - o).normalized(); Arts.flash(o, v, false, true); Shot.fire(o, v * 52.0, {look = "ball", power = k, el = G.METAL, by = G.hero, life = 0.8, radius = 0.45})
	if is_instance_valid(n): n.held = false; Gear.draw(n.m, false); n.m.play(n.idle, 0.3)

var foes := []                   # who is left of the fight that is on: the compass finds them
func _fetch(f: Foe, p: Vector3, r: float) -> void:
	## somebody rolled or was thrown down the mountain: he comes back to the place of the fight
	var a := randf() * TAU; var o := p + Vector3(cos(a), 0, sin(a)) * r; o.y = Props.top(o.x, o.z, p.y + 5.0); Fx.swap(f.global_position, G.ELEM[f.el].col if f.el >= 0 else Color.WHITE); f.global_position = o + Vector3(0, 0.2, 0); f.home = o; f.velocity = Vector3.ZERO
	if f is Boulder: f.run = Vector3.ZERO; f.sent = 0.0
	f._go(Foe.CHASE); Fx.swap(o, G.ELEM[f.el].col if f.el >= 0 else Color.WHITE)

func fight(band: Array, p: Vector3, r := 3.0, lvl := 0, there := []) -> void:
	## a fight of the story: comes back if the hero walks away
	var l := there
	while true:
		if l.is_empty(): l = band_up(band, p, r, lvl)
		foes = l
		while l.any(func(f): return is_instance_valid(f) and f.alive()):
			if G.hero.global_position.distance_to(p) > 90.0: break
			for f in l:
				if is_instance_valid(f) and f.alive() and not G.paused: var d: Vector3 = f.global_position - p; if d.y < -8.0 or Vector2(d.x, d.z).length() > 37.0: _fetch(f, p, r)
			await sec(0.15)
		foes = []
		if l.any(func(f): return is_instance_valid(f) and f.alive()):
			for f in l:
				if is_instance_valid(f): f.remove()
			l.clear(); await reach(p, 45.0, 60.0)
		else: return

func _aside(who: String, words: Array) -> void:
	## companions talk among themselves where they stand
	while _busy: await frame()
	_busy = true; words = here(words); var h := G.hero; var tk: Talk = G.main.talk; G.paused = true; if h.cur != "hani": h.swap("hani", true)
	await G.rig.fade(1.0, 0.2); var o := h.global_position; var n := Npc.new(); G.main.places.add_child(n); n.setup(who, o + Vector3(0, 0, -1.5), 0.0); n.on = false
	for i in 8:
		var a := i * TAU / 8.0; var p := o + Vector3(sin(a), 0, cos(a)) * 1.6; p.y = Props.top(p.x, p.z, o.y + 1.4)
		if absf(p.y - o.y) < 0.35: n.global_position = p; break
	n._ground(); var l := []
	for k: String in G.st.party: if k != who and k != "hani" and words.any(func(x): return x[0] == k): l.append(k)
	await tk.stage(n, l, false); await G.rig.fade(0.0, 0.35); await tk.say(words); await tk.close(); n.queue_free(); _busy = false

func chat(n: Npc, _h: Hero) -> void:
	if _busy: return
	_busy = true; var tk: Talk = G.main.talk; await tk.stage(n)
	var t := trade()
	if n.key == "maru": await _ferry()
	elif t.has(n.key): await t[n.key].call()
	else: var l: Array = small().get(n.key, [["…"], ["…"]])[1 if G.finished(G.land.id) else 0]; await tk.line(n.key, l.pick_random(), "smile")
	await tk.close(); _busy = false
	if _to != "": var k := _to; _to = ""; G.main.sail(k)

var _to := ""                    # where the ferryman takes us after the talk
func _ferry() -> void:
	## 하늘배: from land to land
	var tk: Talk = G.main.talk; var l := Land.ALL.filter(func(k): return k != G.land.id and Crew.may(k))
	if l.is_empty(): await tk.line("maru", ["돛은 말짱한데 바람이 영 힘이 없어. 섬의 바람이 돌아오면 그때 다시 오라고!", "이 배로 말할 것 같으면, 바람만 있으면 하늘 끝까지라도 가지. 바람만 있으면 말이야."].pick_random(), "sorrow"); return
	var i: int = await tk.ask("maru", ["돛을 올릴까? 어디든 말만 하라고!", "바람이 딱 좋은 날이야. 어디로 모실까?"].pick_random(), l.map(func(k): var q := Land.make(k); return "%d장  %s" % [q.n, q.ko]) + ["아직 안 떠날래요"])
	if i < l.size(): await tk.line("maru", "좋았어, 돛을 올려라! 꽉 잡으라고!", "joy", "cheer"); _to = l[i]
	else: await tk.line("maru", "그래, 천천히 둘러보고 와. 배는 어디 안 가니까.", "smile")

func pay(c: int) -> bool:
	if G.st.coin < c: Sfx.ui("no"); return false
	G.st.coin -= c; Sfx.play("coin"); return true

func _shop() -> void:
	var tk: Talk = G.main.talk; await tk.line("bobusang", "어서 옵쇼! 섬에서 섬으로, 없는 것 빼고 다 있습지요.", "joy", "greet")
	while true:
		var i: int = await tk.ask("bobusang", "무엇을 드릴깝쇼?  (가진 엽전 %d냥)" % G.st.coin, ["약과 5개  ·  40냥", "별씨 냄새 맡는 부적  ·  120냥", "매운 고추떡 (공격력 한참 상승)  ·  60냥", "다음에 올게요"])
		match i:
			0:
				if pay(40): G.st.food += 5; await tk.line("bobusang", "아이고, 감사합니다요! 식기 전에 드십쇼.", "joy")
				else: await tk.line("bobusang", "저런, 엽전이 모자라십니다요.", "sorrow")
			1:
				if G.st.flags.get("charm", false): await tk.line("bobusang", "부적은 이미 가지고 계시지 않습니까요. 지도를 열어 보십쇼.", "")
				elif pay(120): G.st.flags.charm = true; await tk.line("bobusang", "이 부적을 지니시면 별씨가 지도에 반짝일 겁니다요. 신통하지요?", "joy")
				else: await tk.line("bobusang", "부적은 제법 나갑지요. 엽전을 더 모아 오십쇼.", "sorrow")
			2:
				if pay(60): G.hero.buffs.power = [300.0, 0.25]; await tk.line("bobusang", "크으, 화끈하지요! 다섯 해… 아니, 한참은 힘이 펄펄 나실 겁니다요.", "joy")
				else: await tk.line("bobusang", "고추값이 올라서 말입지요. 헤헤.", "sorrow")
			_: await tk.line("bobusang", "살펴 가십쇼! 바람이 좋은 날입니다요.", "smile"); return

const SMITH := {
	beomsoe = ["망치질은 박자야, 박자! 땅, 땅, 따앙!", "이 이상은 하늘의 대장장이가 와도 못 벼려! 내 평생의 역작이다!", "무기를 더 벼려 볼 테냐?", "땅! 땅! 따앙! …어떠냐, 바람도 베겠지?", "쇠는 외상이 안 돼! 엽전부터 벌어 와."],
	soebi = ["화차 심지부터 갈아야 해. 무기는 그다음!", "더는 못 벼려. 이 이상이면 바람이 먼저 베여서 운다.", "산성 쇠맛 좀 볼래?", "치이익! …봐, 서리꽃이 피었지? 이 산 쇠는 이렇게 울어.", "외상은 안 돼. 산성 살림도 빠듯하거든."],
	seokdol = ["돌은 말이 없어. 그래서 내가 대신 떠들지! 하하!", "여기서 더 갈면 날이 아니라 바람이 돼 버려! 내 숫돌이 낼 수 있는 끝이다!", "현무암 숫돌로 날을 세워 줄까?", "스윽, 스으윽… 자, 봐라! 물결이 비치지?", "숫돌도 밥은 먹어야지! 엽전부터 들고 와라."]}
const TOPS := {soebi = 12}            # how far somebody can take a blade; everybody else knows eight steps
func _smith(w := "beomsoe", first := 1) -> void:
	## sharper weapons for coins, the same steps whoever does it
	var tk: Talk = G.main.talk; var f: int = G.st.get("forge", 0); var t: Array = SMITH[w]
	if f < first: await tk.line(w, t[0], "joy"); return
	if f >= TOPS.get(w, 8): await tk.line(w, t[1], "joy"); return
	var c := 60 + 50 * f
	var i: int = await tk.ask(w, "%s 지금은 %d단이다.  (가진 엽전 %d냥)" % [t[2], f, G.st.coin], ["%d단으로 벼리기  ·  %d냥" % [f + 1, c], "나중에 할게요"])
	if i == 0:
		if pay(c): G.st.forge = f + 1; Sfx.play("forge"); await tk.line(w, t[3], "joy", "cheer"); G.hud.feed("forge", "무기 %d단" % (f + 1), Color("cfe0ff"))
		else: await tk.line(w, t[4], "")

const STARS := {
	hunjang = ["별씨가 다섯 개 모이면 다시 오거라.  (지금 %d개)", "별씨 다섯 개의 빛을 어디에 쓰겠느냐?", "별빛이 네 안에 뿌리내렸느니라. 정진하거라."],
	mukeon = ["(눈 위에 별 다섯 개를 그려 보인다.)  지금 %d개", "(두 손을 모으고 눈으로 묻는다. 별씨 다섯 개의 빛을 어디에 담겠느냐고.)", "(별빛이 스미는 것을 지켜보다가, 깊이 합장한다.)"],
	yeonhwa = ["별씨 다섯이 모이면 바람신께 올려 드릴게요.  (지금 %d개)", "별씨 다섯 개의 빛을 어디에 담을까요?", "별빛이 몸에 스몄습니다. 바람이 늘 함께하기를."]}
func _star(w := "hunjang") -> void:
	## five fallen stars make the breath longer or the body stronger
	var tk: Talk = G.main.talk; var used: int = G.st.get("offer", 0); var n: int = G.all_seeds() - used * 5; var t: Array = STARS[w]
	if w == "hunjang" and not q.line("hunjang").done: await tk.line("hunjang", "나무는 불을 낳고, 불은 흙을 낳고… 외웠느냐?", ""); return
	if n < 5:
		var l: Array = small().get(w, [[], []])[1 if G.finished(G.land.id) else 0]; await tk.line(w, t[0] % n if l.is_empty() or randf() < 0.4 else l.pick_random(), "smile"); return
	var i: int = await tk.ask(w, t[1], ["숨을 길게  ·  기력 +12", "몸을 튼튼히  ·  체력 +6%", "더 모아서 올게요"])
	if i < 2:
		G.st.offer = used + 1
		if i == 0: G.st.breath = G.st.get("breath", 0) + 1; G.hero.stam_max = Hero.breath(); G.hero.stam = G.hero.stam_max
		else: G.st.vigor = G.st.get("vigor", 0) + 1; G.hero.heal(9999.0, true)
		Fx.motes(G.hero.chest(), Color("ffe08a"), 5, 1.6, 0.14, 1.6, -0.6); Sfx.jingle("levelup"); G.save(); await tk.line(w, t[2], "smile")

const OVEN := {
	beodeul = ["bake", "불 앞에 서 있으면 하루가 금방 가. 하늬도 끼니 거르지 마!", "또 왔구나! 갓 구운 거 있는데, 가져갈래?", "약과 3개  ·  20냥", "단골이니까 싸게 준 거야. 비밀!", "어머, 주머니가 비었네. 조심히 다니고 또 와!"],
	gudeul = ["l3_fried", "", "빙어튀김 막 건졌다! 더 싸 주랴?", "빙어튀김 3개  ·  20냥", "호호 불어 먹어라. 입천장 다 덴다!", "엽전은 다음에 가져와도 돼. …농담이다, 다음에 오너라."],
	samchun = ["l2_gyul_done", "", "귤정과 막 쪘져! 몇 개 싸 주카?", "귤정과 3개  ·  20냥", "껍질도 버리지 말앙 차로 마시라이!", "엽전이 없으면 웃음으로 받주. 농담이라! 다음에 오라."]}
func _baker(w := "beodeul") -> void:
	var tk: Talk = G.main.talk; var t: Array = OVEN[w]
	if not G.st.flags.get(t[0], false): var l: Array = small().get(w, [[], []])[1 if G.finished(G.land.id) else 0]; await tk.line(w, t[1] if t[1] != "" else l.pick_random(), "smile"); return
	var i: int = await tk.ask(w, "%s  (가진 엽전 %d냥)" % [t[2], G.st.coin], [t[3], "구경만 할게요"])
	if i == 0:
		if pay(20): G.st.food += 3; await tk.line(w, t[4], "joy")
		else: await tk.line(w, t[5], "")
