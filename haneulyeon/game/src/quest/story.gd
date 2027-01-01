class_name Story extends Node
## What every tale of a land is told with: waiting, meeting, talking, fighting, trading. The tales themselves are in src/lands/tale1.gd …

var q: Quest
var _busy := false               # one scene at a time

func list() -> Array: return []                    # [id, name, coroutine, a favour rather than the main tale]
func bar(_k: String) -> String: return ""           # why a shrine cannot be lit yet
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

func scene(k: String, words: Array, others := []) -> void:
	## a whole conversation with one person
	while _busy: await frame()
	_busy = true; var n: Npc = Npc.by[k]; var l := others.duplicate()
	for w: Array in words: if w[0] != k and w[0] != "hani" and not w[0] in l: l.append(w[0])
	l = l.filter(func(x): return Roster.WHO.has(x) and (x in G.st.party or Npc.by.has(x)))
	await G.main.talk.stage(n, l, true, "hani"); await G.main.talk.say(words); await G.main.talk.close(); _busy = false

func lit(k: String) -> void:
	while not k in G.st.lit: await sec(0.15)

func join(n: String) -> void:
	if n in G.st.party: Crew.meet(n); G.hero.set_team(Crew.row()); return
	Crew.meet(n); G.main.places.dismiss(n); G.hero.set_team(Crew.row()); var i: Dictionary = Roster.WHO[n]; Sfx.jingle("join"); G.hud.toast("%s 합류" % i.ko, "%s  ·  %s의 기운" % [i.title, G.ELEM[i.el].name], G.ELEM[i.el].id, 4.0); G.save()

func band_up(band: Array, p: Vector3, r := 3.0, lvl := 0) -> Array:
	var L := maxi(lvl, G.st.lvl); var l := []
	for i in band.size(): var a := i * TAU / band.size() + 0.4; var o := p + Vector3(cos(a), 0, sin(a)) * (r if band.size() > 1 else 0.0); o.y = Props.top(o.x, o.z, p.y + 5.0); l.append(Foe.spawn(band[i][0], band[i][1], L, o, a)); Fx.swap(o, G.ELEM[band[i][1]].col)
	return l

func fight(band: Array, p: Vector3, r := 3.0, lvl := 0, there := []) -> void:
	## a fight of the story: comes back if the hero walks away
	var l := there
	while true:
		if l.is_empty(): l = band_up(band, p, r, lvl)
		while l.any(func(f): return is_instance_valid(f) and f.alive()):
			if G.hero.global_position.distance_to(p) > 90.0: break
			await sec(0.15)
		if l.any(func(f): return is_instance_valid(f) and f.alive()):
			for f in l:
				if is_instance_valid(f): f.remove()
			l.clear(); await reach(p, 45.0, 60.0)
		else: return

func _aside(who: String, words: Array) -> void:
	## companions talk among themselves where they stand
	while _busy: await frame()
	_busy = true; var h := G.hero; var tk: Talk = G.main.talk; G.paused = true; if h.cur != "hani": h.swap("hani", true)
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

func _smith() -> void:
	var tk: Talk = G.main.talk; var f: int = G.st.get("forge", 0)
	if f < 1: await tk.line("beomsoe", "망치질은 박자야, 박자! 땅, 땅, 따앙!", "joy"); return
	if f >= 8: await tk.line("beomsoe", "이 이상은 하늘의 대장장이가 와도 못 벼려! 내 평생의 역작이다!", "joy"); return
	var c := 60 + 50 * f
	var i: int = await tk.ask("beomsoe", "무기를 더 벼려 볼 테냐? 지금은 %d단이다.  (가진 엽전 %d냥)" % [f, G.st.coin], ["%d단으로 벼리기  ·  %d냥" % [f + 1, c], "나중에 할게요"])
	if i == 0:
		if pay(c): G.st.forge = f + 1; Sfx.play("forge"); await tk.line("beomsoe", "땅! 땅! 따앙! …어떠냐, 바람도 베겠지?", "joy", "cheer"); G.hud.feed("forge", "무기 %d단" % (f + 1), Color("cfe0ff"))
		else: await tk.line("beomsoe", "쇠는 외상이 안 돼! 엽전부터 벌어 와.", "")

func _star() -> void:
	var tk: Talk = G.main.talk; var used: int = G.st.get("offer", 0); var n: int = G.all_seeds() - used * 5
	if not q.line("hunjang").done: await tk.line("hunjang", "나무는 불을 낳고, 불은 흙을 낳고… 외웠느냐?", ""); return
	if n < 5: await tk.line("hunjang", "별씨가 다섯 개 모이면 다시 오거라.  (지금 %d개)" % n, "smile"); return
	var i: int = await tk.ask("hunjang", "별씨 다섯 개의 빛을 어디에 쓰겠느냐?", ["숨을 길게  ·  기력 +12", "몸을 튼튼히  ·  체력 +6%", "더 모아서 올게요"])
	if i < 2:
		G.st.offer = used + 1
		if i == 0: G.st.breath = G.st.get("breath", 0) + 1; G.hero.stam_max = Hero.breath(); G.hero.stam = G.hero.stam_max
		else: G.st.vigor = G.st.get("vigor", 0) + 1; G.hero.heal(9999.0, true)
		Fx.motes(G.hero.chest(), Color("ffe08a"), 5, 1.6, 0.14, 1.6, -0.6); Sfx.jingle("levelup"); G.save(); await tk.line("hunjang", "별빛이 네 안에 뿌리내렸느니라. 정진하거라.", "smile")

func _baker() -> void:
	var tk: Talk = G.main.talk
	if not G.st.flags.get("bake", false): await tk.line("beodeul", "불 앞에 서 있으면 하루가 금방 가. 하늬도 끼니 거르지 마!", "smile"); return
	var i: int = await tk.ask("beodeul", "또 왔구나! 갓 구운 거 있는데, 가져갈래?  (가진 엽전 %d냥)" % G.st.coin, ["약과 3개  ·  20냥", "구경만 할게요"])
	if i == 0:
		if pay(20): G.st.food += 3; await tk.line("beodeul", "단골이니까 싸게 준 거야. 비밀!", "joy")
		else: await tk.line("beodeul", "어머, 주머니가 비었네. 조심히 다니고 또 와!", "")
