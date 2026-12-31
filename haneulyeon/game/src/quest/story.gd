class_name Story extends Node
## 하늘연: the tale itself, chapter by chapter, and what the villagers ask for.

var q: Quest
var _busy := false               # one scene at a time

func list() -> Array:
	return [["main", "멈춘 바람", main], ["south", "꺼진 가마", south], ["north", "달못의 사수", north], ["west", "달토끼의 방아", west], ["east", "푸른 숲의 노래", east],
		["sori", "잃어버린 연", sori, true], ["beodeul", "약과 굽는 날", beodeul, true], ["beomsoe", "돌장군의 심장쇠", beomsoe, true], ["hunjang", "하늘에서 떨어진 별씨", hunjang, true]]

# ------------------------------------------------------------------ tools
func P(k: String) -> Vector3: var a: Array = G.world.marks.npc[k]; return Vector3(a[0], a[1], a[2])
func S(k: String) -> Vector3: var a: Array = G.world.marks.sotdae[k]; return Vector3(a[0], a[1], a[2])
func at(x: float, z: float) -> Vector3: return Vector3(x, G.world.height(x, z), z)
func has(n: String) -> bool: return n in G.hero.team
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
	l = l.filter(func(x): return Roster.WHO.has(x) and (x in G.hero.team or Npc.by.has(x)))
	await G.main.talk.stage(n, l, true, "hani"); await G.main.talk.say(words); await G.main.talk.close(); _busy = false

func lit(k: String) -> void:
	while not k in G.st.lit: await sec(0.15)

func join(n: String) -> void:
	if n in G.st.party: G.hero.set_team(G.st.party); return
	G.st.party.append(n); G.main.places.dismiss(n); G.hero.set_team(G.st.party); var i: Dictionary = Roster.WHO[n]; Sfx.jingle("join"); G.hud.toast("%s 합류" % i.ko, "%s  ·  %s의 기운" % [i.title, G.ELEM[i.el].name], G.ELEM[i.el].id, 4.0); G.save()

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

func bar(k: String) -> String:
	## why a shrine cannot be lit yet
	match k:
		"south": return "" if q.line("south").i >= 4 else "가마의 불부터 되살려야 한다"
		"north": return "" if q.line("north").i >= 3 else "어둠이 물가를 덮고 있다"
		"west": return "" if q.line("west").i >= 4 else "돌장군이 길을 막고 있다"
		"east": return "" if q.line("east").i >= 3 else "숲이 아직 입을 다물고 있다"
	return ""

# ------------------------------------------------------------------ 1장, 2장, 7장, 8장
func main(l: QuestLine) -> void:
	var pl: Places = G.main.places; var thieves := []; const GOB := [["goblin", 4], ["goblin", 2], ["goblin", 1]]
	if l.i <= 1 and not has("mujin"): pl.person("mujin", P("mujin"), deg_to_rad(125.0 + 180.0))
	if l.i == 0:
		l.ko = "1장  멈춘 바람"; l.to("은행나무 아래에서 눈을 뜬다"); await _wake(); l.next()
	if l.i == 1:
		l.ko = "1장  멈춘 바람"; l.to("솟대에 불을 밝히자", S("centre")); G.hud.hint([["move", "걷기와 달리기. 방향은 바라보는 쪽을 따라갑니다."], ["act", "가까이 다가가면 솟대에 불을 밝힙니다."]], "act", 30.0)
		await lit("centre"); await sec(2.6); await calm()
		await scene("mujin", [
			["mujin", "…바람이오. 약하지만 분명히 바람이 돌아왔소!", "surprised"],
			["hani", "연줄이 떨리는 게 느껴져요. 이 정도면 날 수 있어요!", "joy", "cheer"],
			["mujin", "솟대는 섬에 다섯. 가운데 하나가 살아났으니, 나머지 넷은 아직 잠들어 있다는 뜻이겠지요.", ""],
			["hani", "은행나무 할매라면 뭔가 아실 거예요. 섬에서 제일 오래 사신 분이거든요.", "fun"],
			["mujin", "그럼 먼저 가시오. 저 벼랑 끝에서 뛰어 연을 펴면 마을까지 금방이오. 나는 걸어서 뒤따르겠소.", ""],
			["hani", "네! 할매 댁 앞마당에서 봬요, 선비님!", "joy"]])
		l.next()
	if l.i == 2:
		l.ko = "1장  멈춘 바람"; var c := at(2, 8); l.to("연을 타고 마을 마당으로 내려가자", c)
		G.hud.hint([["jump", "벼랑 끝에서 뛰어내린 뒤, 공중에서 한 번 더 누르면 연이 펴집니다."], ["move", "연을 탄 채 방향을 바꿉니다. 노란 기력이 다하면 천천히 가라앉습니다."]], "", 26.0)
		await reach(c, 60.0, 90.0); G.main.calm = 600.0; thieves = band_up(GOB, at(2, 3), 3.0, 1)
		await reach(c, 24.0, 16.0); G.hud.hint_done(); await calm()
		await scene("sori", [["sori", "언니! 하늬 언니! 도깨비들이 마당에서 떡을 다 훔쳐 먹고 있어!", "sorrow"], ["hani", "도깨비가 대낮에 마을까지? 소리야, 뒤로 물러서 있어.", "angry"], ["sori", "응! 언니, 다 혼내 줘!", "angry"]])
		l.next()
	if l.i == 3:
		l.ko = "1장  멈춘 바람"; l.to("마당의 도깨비 셋을 물리치자", at(2, 4)); G.main.calm = 0.0
		G.hud.hint([["atk", "이어서 누르면 연속 베기. 길게 누르면 모아 베기."], ["dash", "적이 번쩍일 때 몸을 피하면 잠깐 시간이 느려집니다."], ["skill", "하늬의 바람매듭. 적을 한데 끌어모읍니다."]], "", 34.0)
		await fight(GOB, at(2, 3), 3.0, 1, thieves); G.hud.hint_done(); await sec(1.2); l.next()
	if l.i == 4:
		l.ko = "1장  멈춘 바람"; l.to("은행나무 할매와 이야기하자", P("halmae")); pl.person("mujin", Vector3(-7.6, 20, -14.6), PI)
		await meet("halmae"); await scene("halmae", [
			["halmae", "아이고, 하늬야. 다친 데는 없고? 어데 보자, 어데.", "sorrow"],
			["hani", "저는 멀쩡해요, 할매. 그런데 바람이 끊겼어요. 솟대 불도 다 꺼졌고요.", "sorrow"],
			["halmae", "…결국 그날이 왔구마는.", ""],
			["halmae", "잘 들어라. 이 섬은 말이다, 저절로 떠 있는 게 아이다. 나무, 불, 흙, 쇠, 물. 다섯 기운이 솟대마다 깃들어서 섬을 받치고 있는 기라.", ""],
			["hani", "그럼 불이 다 꺼지면…", "sorrow"],
			["halmae", "구름 밑으로 가라앉제. 벌써 나루터가 한 뼘이나 내려앉았다 안 카나.", ""],
			["mujin", "그래서 물색이 달라졌던 것이군. 그림을 그리다가 이상하다 여겼소.", "surprised"],
			["halmae", "솟대 불은 아무나 못 붙인다. 바람을 타는 손, 연지기 손이라야 한다. 가운데 불을 살린 게 하늬 니 아이가.", "smile"],
			["hani", "제가… 다섯 솟대를 전부요?", "surprised"],
			["halmae", "혼자는 못 한다. 솟대마다 지키는 아들이 있데이. 가마터의 불지기, 달못의 활지기, 은억새 언덕의 떡메지기. 만나서 힘을 보태 달라 캐라.", ""],
			["mujin", "나도 가겠소. 산천을 그리는 붓이 산천의 마지막을 그리게 둘 수는 없지 않소.", "fun"],
			["hani", "선비님… 고맙습니다. 그럼 가요. 바람이 완전히 멎기 전에!", "joy"]], ["mujin"])
		join("mujin"); l.next()
	if l.i == 5:
		l.ko = "2장  다섯 솟대"; l.to("훈장 어른께 기운 쓰는 법을 배우자", P("hunjang")); await meet("hunjang"); await scene("hunjang", [
			["hunjang", "어험. 솟대를 살리러 간다지? 그 전에 기운의 이치부터 알아야 하느니라.", ""],
			["hunjang", "나무는 불을 낳고, 불은 흙을, 흙은 쇠를, 쇠는 물을, 물은 다시 나무를 낳으니, 이를 상생이라 한다.", "", "talk"],
			["hunjang", "상생으로 이으면 몸을 돕는 일이 생기고, 서로 누르는 상극으로 부딪치면 적이 크게 다치느니라.", ""],
			["hani", "그러니까… 제 나무 기운 다음에 선비님의 흙 기운을 부딪치면요?", "surprised"],
			["hunjang", "나무뿌리가 흙을 가르지. '뿌리가름'이라 하여, 발이 묶이고 껍질이 갈라지느니라.", "smile"],
			["mujin", "기운을 바꾸는 때는 원반을 보며 정하면 되오. 바깥 둘레가 상생, 안쪽 별이 상극이오.", ""],
			["hunjang", "마침 서쪽 들머리에 도깨비 소굴이 있으니, 가서 익혀 보거라.", ""]])
		l.next()
	if l.i == 6:
		var c: Camp = pl.camps[0]; c.cleared = false; l.ko = "2장  다섯 솟대"; l.to("도깨비 소굴에서 기운을 부딪쳐 보자", c.pos); await reach(c.pos, 46.0, 30.0)
		G.hud.hint([["wheel", "누르고 있으면 오행 원반이 열립니다. 방향을 기울이고 놓으면 동료가 바뀝니다."], [["skill", "burst"], "기술로 기운을 묻힌 적을 다른 기운으로 치면 반응이 일어납니다."]], "", 40.0)
		while not c.cleared: await sec(0.2)
		G.hud.hint_done(); await sec(1.0); l.next()
	if l.i == 7:
		l.ko = "2장  다섯 솟대"; l.to("남쪽, 북쪽, 서쪽 솟대에 불을 밝히자"); await calm(); G.hud.toast("세 갈래 길", "단풍골 · 달못 · 은억새 언덕, 어디부터 가도 좋다", "map", 5.0)
		G.hud.hint([["menu", "지도와 모험 일지를 엽니다. 불 밝힌 솟대로는 지도에서 바로 갈 수 있습니다."]], "menu", 16.0)
		for k in ["south", "north", "west"]: q.line(k).on = true; q.changed()
		G.st.flags.regions = true
		while not (q.line("south").done and q.line("north").done and q.line("west").done): await sec(0.3); l.goal = "솟대에 불을 밝히자  (%d / 3)" % [int(q.line("south").done) + int(q.line("north").done) + int(q.line("west").done)]
		await calm(); l.next()
	if l.i == 8:
		l.ko = "2장  다섯 솟대"; l.to("할매께 돌아가자", P("halmae")); await meet("halmae"); await scene("halmae", [
			["halmae", "넷이나 살아났구마는! 나루터도 도로 올라왔다. 장하다, 장해.", "joy", "clap"],
			["hani", "이제 동쪽 하나 남았어요. 청대숲… 제가 자란 곳이에요.", "fun"],
			["halmae", "그 숲이 제일로 걱정이다. 바람이 멎고부터 숲이 노래를 안 한다. 대신 밤마다 우는 소리가 난다 카더라.", "sorrow"],
			["seolha", "나도 들었어. 못물이 떨릴 만큼 낮은 소리. 짐승은 아니야.", ""],
			["danhwi", "짐승이든 뭐든 가 보면 알겠지. 하늬, 네 고향이잖아. 앞장서.", ""],
			["hani", "응. 가자, 청대숲으로.", "angry"]], ["mujin", "danhwi", "seolha", "eunbyeol"])
		q.line("east").on = true; G.st.flags.east_open = true; l.next()
	if l.i == 9:
		l.ko = "2장  다섯 솟대"; l.to("청대숲의 솟대를 되살리자")
		while not q.line("east").done: await sec(0.3)
		await calm(); l.next()
	if l.i == 10:
		l.ko = "7장  하늘 제단"; pl.gate.show_on(true); l.to("달못 동쪽의 큰 바람기둥을 타고 하늘 제단으로 오르자", Vector3(92, 28, -236)); G.hud.toast("하늘 제단으로 가는 길이 열렸다", "달못 동쪽에 바람기둥이 솟았다", "wind", 5.0)
		var a := _altar(); await reach(a, 27.0, 14.0); await calm(); await _before_boss(a); l.next()
	if l.i == 11:
		pl.gate.show_on(true); l.ko = "7장  하늘 제단"; var a := _altar(); l.to("이무기를 진정시키자", a)
		if G.hero.global_position.distance_to(a) > 40.0: await reach(a, 25.0, 14.0)
		await _boss(a); l.next()
	if l.i == 12: await _ending(); l.next()
	if l.i >= 13: l.ko = "8장  천 년의 기다림"; G.st.flags.ended = true; pl.gate.show_on(true); _village(); l.end()

func _altar() -> Vector3: var a: Array = G.world.marks.spot.altar; return Vector3(a[0], a[1], a[2])

func _wake() -> void:
	## the first minutes: words over the clouds, then under the ginkgo
	_busy = true; G.paused = true; var h := G.hero; var n: Npc = Npc.by["mujin"]; G.rig.cover(1.0); await sec(0.3)
	for t: String in ["구름바다 위에, 다섯 기운으로 떠 있는 섬이 있다.", "천 년 동안 바람은 하루도 쉬지 않았고,\n사람들은 연을 타고 하늘을 건넜다.", "그 바람이, 오늘 아침에 멈췄다."]: await G.main.caption(t, 3.4)
	var tk: Talk = G.main.talk; tk.open = true; var p := at(-58.2, 47.6); n.go(p, 0.0); var hp := at(-59.9, 48.3); h.global_position = hp; h.face = atan2(-(p.x - hp.x), -(p.z - hp.z)); h._state(Hero.GROUND); h.model.play("sit_ground", 0.0); h._pose(); h._shadow(); h.safe_pos = hp
	n.held = true; n.want = atan2(-(hp.x - p.x), -(hp.z - p.z)); n.face = n.want; n.m.play("idle", 0.0); tk.cast = {mujin = n.m, hani = h.model}; h.model.express("sorrow", 0.5)
	var mid := (p + hp) * 0.5; var al := (p - hp).normalized(); var sd := Vector3(al.z, 0, -al.x); tk.eye = mid + sd * 2.35 + Vector3(0, 1.42, 0); tk.eye.y = maxf(tk.eye.y, G.world.height(tk.eye.x, tk.eye.z) + 1.2); tk.mid = mid + Vector3(0, 1.10, 0); G.rig.stand(tk.eye, tk.mid - Vector3(0, 0.1, 0)); tk._place(); Sfx.music("dawn")
	await G.rig.fade(0.0, 1.6); await sec(0.5)
	await tk.say([["mujin", "정신이 드시오? 하늘에서 연과 함께 떨어지는 걸 보고 달려왔소.", "surprised"], ["hani", "으… 여기가… 은행나무 언덕?", "sorrow"], ["hani", "아, 제 연! 제 연은요? 망가지면 안 되는데!", "surprised"], ["mujin", "여기 잘 모셔 두었소. 살대 하나 상하지 않았으니 안심하시오.", "smile"]])
	h.model.play("getup", 0.3, 1.2); await sec(1.3); h.model.play("idle", 0.35); h.model.express("fun", 0.6)
	await tk.say([
		["hani", "휴, 다행이다. 고맙습니다! 저는 하늬예요. 섬과 섬 사이로 소식을 나르는 연지기고요.", "joy"],
		["mujin", "무진이라 하오. 산천을 그리며 떠도는 선비지요. 그런데 어쩌다 떨어지셨소? 솜씨가 서툴러 보이진 않던데.", ""],
		["hani", "그게 이상해요. 잘 날고 있었는데… 바람이 뚝, 끊겼어요. 누가 가위로 자른 것처럼.", "sorrow"],
		["mujin", "바람만이 아니오. 저기 솟대를 보시오. 천 년을 타던 불이 오늘 아침에 꺼졌소.", ""],
		["hani", "솟대 불이… 꺼지기도 하나요?", "surprised"],
		["mujin", "옛글에 이르기를, 꺼진 솟대는 바람을 타는 손이 닿으면 다시 붙는다 했소. 연지기라면… 한번 해 보시겠소?", ""],
		["hani", "바람을 타는 손… 네, 해 볼게요!", "angry"]])
	await tk.close(); _busy = false; G.hud.toast("1장", "멈춘 바람", "", 4.0)

func _before_boss(a: Vector3) -> void:
	_busy = true; var tk: Talk = G.main.talk; G.paused = true; await G.rig.fade(1.0, 0.3); tk.open = true; G.world.set_hour(17.6); var h := G.hero; var d := (h.global_position - a); d.y = 0; d = d.normalized() if d.length() > 1.0 else Vector3(0, 0, 1); var hp := a + d * 9.0; h.teleport(hp, atan2(d.x, d.z)); h.model.play("idle", 0.0); h._shadow(); tk.cast = {h.cur: h.model}
	var r := Vector3(-d.z, 0, d.x); var i := 0
	for n in G.st.party:
		if n != h.cur: tk.add(n, hp + r * [-1.15, 1.15, -2.2, 2.2, 0.0][i] + d * [0.25, 0.25, 0.8, 0.8, 1.0][i], a); i += 1
	if h.cur != "hani": pass
	tk.eye = hp - d * 3.3 + r * 0.9 + Vector3(0, 1.45, 0); tk.mid = hp + Vector3(0, 1.32, 0); G.rig.stand(tk.eye, tk.mid - Vector3(0, 0.1, 0)); Sfx.music("still"); await G.rig.fade(0.0, 0.5)
	await tk.say([
		["mujin", "하늘 제단… 그림 속에서나 있는 줄 알았소.", "surprised"], ["eunbyeol", "달이 엄청 가깝다! 그런데… 무서운 냄새가 나.", "sorrow"], ["seolha", "발밑이 떨려. 구름 아래에 뭔가 커다란 게 있어.", ""],
		["이무기", "…또… 사람인가… 솟대를 잊고… 하늘을 잊은 자들이…"],
		["hani", "숲에서 울던 목소리예요. 저기요! 당신이 기운을 삼킨 거예요?", "surprised"],
		["이무기", "삼켰다…? 내가… 천 년을… 무엇을 위해…! 물러가라. 아니면… 구름 아래로 떨어져라!"],
		["danhwi", "말이 통할 상태가 아니네. 온다!", "angry"], ["hani", "저 소리는… 화난 게 아니라 아픈 거예요. 일단 진정시켜요, 모두 함께!", "angry"]])
	await tk.close(); _busy = false

func _boss(a: Vector3) -> void:
	while true:
		G.main.dark = false; G.hero.revive_all(); Sfx.music("boss"); var b: Imugi = Foe.spawn("imugi", 4, maxi(9, G.st.lvl), a, 0.0); var won := [false]; b.done = func(): won[0] = true
		G.hud.boss_show(b, "천 년을 기다린 이무기"); G.hud.hint([["dash", "입을 벌리고 몸을 세우면 달려듭니다. 번쩍일 때 옆으로 피하세요."], ["atk", "지쳐서 낮게 내려왔을 때가 기회입니다."]], "", 20.0)
		var lost := false
		while not won[0]:
			if G.hero.global_position.distance_to(a) > 60.0 or G.hero.global_position.y < a.y - 25.0: lost = true; break
			await sec(0.1)
		if not lost: G.main.boss = b; return
		b.remove(); G.hud.boss.visible = false; Sfx.music(""); await reach(a, 25.0, 14.0)

func _ending() -> void:
	_busy = true; var tk: Talk = G.main.talk; var a := _altar(); var h := G.hero
	while not h.alive(): await sec(0.2)
	Sfx.music("still", 2.5); await sec(2.4); G.paused = true; await G.rig.fade(1.0, 0.5); tk.open = true; var b: Imugi = G.main.boss
	if b == null or not is_instance_valid(b): b = Foe.spawn("imugi", 4, 9, a, 0.0); b.phase = Imugi.CALM
	b.pos = a + Vector3(0, 2.2, -3.2); b.vel = Vector3.ZERO; b.facing = Vector3(0, 0, 1); b.trail.clear(); if h.cur != "hani": h.swap("hani", true)
	var hp := a + Vector3(0, 0, 2.2); h.teleport(hp, 0.0); h.model.play("idle", 0.0); h._shadow(); tk.cast = {hani = h.model}; var i := 0
	for n in G.st.party:
		if n != "hani": tk.add(n, hp + Vector3([-1.02, -2.65, -1.04, -2.52][i], 0, [0.23, 0.63, 1.06, 1.61][i]), a + Vector3(0, 0, -3)); i += 1
	tk.eye = a + Vector3(4.9, 1.75, 3.4); tk.mid = a + Vector3(-0.4, 1.60, 0.3); G.rig.stand(tk.eye, tk.mid); G.main.scene_foe = b
	for k in 30: b.tick(0.03)
	await G.rig.fade(0.0, 0.8)
	await tk.say([
		["이무기", "…따뜻하군. 다섯 기운이 한자리에 모인 것이… 얼마 만인가."], ["hani", "정신이 드세요? 저희는 당신을 해치러 온 게 아니에요.", "sorrow"],
		["이무기", "안다. 이제야 앞이 보이는구나. …나는 천 년 전, 용이 되기를 기다리며 이 섬 아래 몸을 두었다."], ["이무기", "솟대의 불이 흐려질 때마다 내 등으로 섬을 받쳤지. 하루, 백 년, 천 년. 여의주는 오지 않았고, 사람들은 솟대를 잊었다."],
		["mujin", "그럼 섬이 이제껏 떠 있었던 것은… 솟대가 아니라 그대 덕이었단 말이오?", "surprised"], ["이무기", "마지막 불이 꺼지던 밤, 나도… 나를 잊었다. 울면 바람이 멎는 줄도 모르고 울었다."],
		["eunbyeol", "혼자서 천 년이나… 나였으면 백 년만 돼도 울었을 거야.", "sorrow"], ["hani", "잊어서 미안해요. 받쳐 준 것도 모르고, 바람은 그냥 부는 건 줄만 알았어요.", "sorrow"],
		["danhwi", "이제는 안 잊어. 가마 불도, 솟대 불도, 내 손으로 지킬 거야.", ""], ["seolha", "못가에서 매일 밤 볼게. 물에 비친 하늘에, 네가 지나가는지.", "smile"],
		["hani", "여의주… 다섯 기운이 모이면 될지도 몰라요. 모두, 손을 모아 주세요!", "surprised"]])
	tk._want = 0.0; h.model.play("cast_in", 0.2); Sfx.play("charge", hp)
	for n in tk.cast:
		var m: CharModel = tk.cast[n]; m.play("levitate" if n != "hani" else "burst", 0.3, 0.7); var c: Color = G.ELEM[Roster.WHO[n].el].col; Fx.swap(m.global_position, c); Fx.motes(m.global_position + Vector3(0, 1.4, 0), c, 5, 2.2, 0.14, 1.6, -1.0); await sec(0.35)
	Sfx.jingle("pearl"); Fx.blast(b.pos + b.facing * 1.6, Color("ffe9a8"), 3.0); Fx.light(b.pos, Color("ffe9a8"), 20.0, 3.0); b.gift(); await sec(3.0)
	await tk.say([["이무기", "이것은… 여의주. 하늘이 주는 것인 줄로만 알았더니. …사람의 손이 빚는 것이었구나."], ["이무기", "연지기야. 네 이름을 다오. 천 년이 지나도 바람에 실어 부르마."], ["hani", "하늬. 하늬예요. 서쪽에서 부는 바람이라는 뜻이에요.", "smile"], ["이무기", "하늬. …좋은 바람이 되겠다."]])
	tk._want = 0.0; Sfx.music("ascend", 1.0); G.rig.shake = 0.5; b.ascend(); await sec(1.2); await G.rig.fade(1.0, 0.4); G.rig.stand(a + Vector3(0, 1.7, 20.0), a + Vector3(0, 12.0, 0)); await G.rig.fade(0.0, 0.5)
	await sec(12.5); await G.rig.fade(1.0, 1.6, Color(1, 1, 1)); if is_instance_valid(b): b.remove()
	G.main.scene_foe = null; G.main.boss = null
	for n in tk._extra: n.queue_free()
	tk._extra.clear(); tk.cast.clear(); G.st.flags.ended = true; G.world.set_hour(8.2); _village(); Sfx.music("village"); var n: Npc = Npc.by["halmae"]; h.teleport(at(-9.6, -10.6), 0.0); G.rig.cover(1.0, Color(1, 1, 1)); tk.open = false; await tk.stage(n, ["mujin", "danhwi", "seolha", "eunbyeol"], false); G.rig.cover(1.0, Color(1, 1, 1)); await G.rig.fade(0.0, 1.8, Color(1, 1, 1))
	await tk.say([
		["halmae", "봐라, 하늬야. 바람이다. 내 어릴 적에 불던, 꼭 그 바람이다.", "joy", "clap"], ["hani", "할매, 이 바람에는 이름이 있어요. 천 년 동안 우리를 업어 준 용이에요.", "smile"], ["halmae", "그라모 잊지 말아야제. 올가을부터는 솟대에 떡 한 접시씩 올리자.", "smile"],
		["eunbyeol", "떡이라면 나한테 맡겨! 용이 먹을 만큼 크게 만들 거야!", "joy", "cheer"], ["mujin", "그 그림은 내가 그리지요. 제목은… '하늘연'이 좋겠소.", "fun"], ["hani", "좋아요. 그럼 저는, 다음 섬까지 소식을 전하러 가 볼게요!", "joy"]])
	await tk.close(false); _busy = false; G.paused = true; await G.main.credits(); G.paused = false; G.rig.release(); G.hud.toast("하늘연", "바람은 계속 분다. 섬을 마음껏 여행하자", "wind", 6.0)

func _village() -> void:
	## after the tale the village is busier
	G.main.places.gate.show_on(true)

# ------------------------------------------------------------------ 3장 남쪽
func south(l: QuestLine) -> void:
	var pl: Places = G.main.places; l.ko = "3장  꺼진 가마"
	while l.i == 0 and not G.st.flags.get("regions", false): await sec(0.5)
	if not has("danhwi"): pl.person("danhwi", P("danhwi"), deg_to_rad(157.0 + 180.0))
	if l.i == 0:
		l.to("단풍골 가마터로 가자", P("danhwi")); await meet("danhwi"); await scene("danhwi", [
			["danhwi", "돌아가. 불 꺼진 가마에 볼 것 없어.", ""], ["hani", "단풍골 가마는 천 년 동안 꺼진 적이 없다고 들었는데요.", "surprised"],
			["danhwi", "사흘 전까진 그랬지. 솟대 불이 약해지자마자 탈불 놈들이 불씨를 훔쳐 갔어. 불씨 없이는 아무리 장작을 넣어도 연기만 나.", "angry"], ["mujin", "불씨를 되찾으면 되는 일 아니오?", ""],
			["danhwi", "둘은 어디 있는지 알아. 동쪽 비탈 소굴에 하나, 서쪽 숲 소굴에 하나. 근데 내가 가마를 비우면 남은 재까지 식어 버려.", ""], ["hani", "그럼 저희가 다녀올게요! 대신 불이 살아나면, 솟대까지 같이 가 주세요.", "joy"],
			["danhwi", "…하. 처음 보는 사람한테 겁도 없이. 좋아. 가져오기만 하면 어디든 같이 가 주지.", "smile"]], ["mujin"]); l.next()
	if l.i == 1:
		for i in [3, 4]: if not G.st.flags.get("ember%d" % i, false): pl.camps[i].cleared = false
		while not (G.st.flags.get("ember3", false) and G.st.flags.get("ember4", false)):
			var n := int(G.st.flags.get("ember3", false)) + int(G.st.flags.get("ember4", false)); var best := 3 if not G.st.flags.get("ember3", false) and (G.st.flags.get("ember4", false) or G.hero.global_position.distance_to(pl.camps[3].pos) < G.hero.global_position.distance_to(pl.camps[4].pos)) else 4
			var g := "탈불에게서 불씨를 되찾자  (%d / 2)" % n
			if l.goal != g or l.at != pl.camps[best].pos: l.to(g, pl.camps[best].pos)
			for i in [3, 4]:
				if pl.camps[i].cleared and not G.st.flags.get("ember%d" % i, false): G.st.flags["ember%d" % i] = true; Fx.blast(pl.camps[i].pos + Vector3(0, 1, 0), Color("ff9a4a"), 2.0); Sfx.jingle("light"); G.hud.feed("fire", "가마 불씨를 되찾았다", Color("ff9a4a")); G.save()
			await sec(0.4)
		l.next()
	if l.i == 2:
		l.to("단휘에게 불씨를 가져가자", P("danhwi")); await meet("danhwi"); await scene("danhwi", [
			["danhwi", "진짜로 가져왔네. …손 안 데었어?", "surprised"], ["hani", "조금 뜨거웠지만 괜찮아요. 이 불씨, 꼭 살아 있는 것 같아요.", "smile"], ["danhwi", "살아 있지. 할아버지의 할아버지 때부터 한 번도 안 죽은 불이니까.", "smile"],
			["danhwi", "잠깐. 뒤에 뭔가 온다. 불씨 냄새를 맡고 대장 놈이 직접 행차하셨군.", "angry"], ["danhwi", "물러서지 마. 월도 휘두르는 거, 가까이서 구경시켜 줄 테니까!", "angry"]], ["mujin"]); join("danhwi"); l.next()
	if l.i == 3:
		l.to("가마터를 덮친 왕도깨비 무리를 물리치자", at(-6, 188)); G.main.calm = 0.0; G.hud.hint([["wheel", "단휘의 불은 하늬의 나무 기운과 만나면 들불로 번집니다."]], "wheel", 16.0); await fight([["brute", 1], ["mask", 1], ["mask", 3]], at(-6, 189), 3.5, 3); await sec(1.4); await calm()
		Fx.blast(Vector3(-17.5, G.world.height(-17.5, 181.5) + 0.8, 181.5), Color("ff9a4a"), 3.0); Fx.blast(Vector3(-16.5, G.world.height(-16.5, 192) + 0.8, 192), Color("ff9a4a"), 3.0); Sfx.jingle("light"); G.hud.toast("가마에 불이 돌아왔다", "단풍골 솟대로 가자", "fire"); l.next()
	kiln()
	if l.i == 4: l.to("단풍골 솟대에 불을 밝히자", S("south")); await lit("south"); await sec(4.0); await calm(); l.end()

func kiln() -> void:
	## the fire in the two kilns once it is back
	if G.main.places.has_meta("kiln"): return
	G.main.places.set_meta("kiln", true)
	for p: Array in [[-17.2, 181.4], [-16.4, 191.8]]: var f := Flame.new(1.5, Color("ff8a3c"), true); G.main.places.add_child(f); f.position = Vector3(p[0], G.world.height(p[0], p[1]) + 0.75, p[1])

# ------------------------------------------------------------------ 4장 북쪽
func north(l: QuestLine) -> void:
	var pl: Places = G.main.places; l.ko = "4장  달못의 사수"
	while l.i == 0 and not G.st.flags.get("regions", false): await sec(0.5)
	if not has("seolha"): pl.person("seolha", P("seolha"), PI)
	if l.i == 0:
		l.to("달못 한가운데 섬으로 가자", P("seolha")); await meet("seolha"); await scene("seolha", [
			["seolha", "거기까지. 물가에 그림자를 드리우지 마.", ""], ["hani", "앗, 죄송해요! 그런데… 왜요?", "surprised"], ["seolha", "솟대가 꺼지고 어둑시니가 깨어났어. 그림자를 먹고 자라는 것. 해가 지면 못 위로 올라와.", ""],
			["mujin", "옛이야기 속 어둑시니 말이오? 올려다보면 올려다볼수록 커진다는…", "surprised"], ["seolha", "맞아. 그러니까 싸울 때 똑바로 보지 마. 눈을 돌리면 작아져.", ""], ["hani", "안 보고 싸우라고요? 활도 안 보고 쏴요?", "surprised"],
			["seolha", "나는 물에 비친 모습을 보고 쏴. …너희는 곁눈질로 어떻게든 해 봐.", "smile"], ["seolha", "곧 해가 질 거야. 준비됐으면 내 뒤로 와.", ""]], ["mujin"]); l.next()
	if l.i == 1:
		var c := at(24.5, -200); l.to("밤이 되면 나타나는 어둑시니를 물리치자", c); await reach(c, 16.0); await calm(); G.paused = true; await G.rig.fade(1.0, 0.6); G.world.set_hour(20.6); G.main.dark = true; G.paused = false; Sfx.music("night"); await G.rig.fade(0.0, 1.0)
		G.main.calm = 0.0; join("seolha"); G.hud.hint([["look", "어둑시니는 쳐다보면 커지고, 눈을 돌리면 작아집니다. 옆으로 비껴 보며 싸우세요."], ["atk", "설하의 화살은 보지 않아도 가까운 적을 찾아갑니다."]], "", 34.0)
		await fight([["shade", 4], ["shade", 4]], c, 4.5, 3); await fight([["shade", 4], ["mask", 4], ["mask", 4]], c, 4.5, 3); G.hud.hint_done(); await sec(1.4); l.next()
	if l.i == 2:
		if not has("seolha"): join("seolha")
		await calm(); var t := G.world.hour; G.paused = true; await G.rig.fade(1.0, 0.5); G.world.set_hour(5.6 if t > 18.0 or t < 5.0 else t); G.main.dark = false; G.paused = false; await _aside("seolha", [
			["seolha", "…물이 맑아졌어. 별이 다시 비쳐.", "smile"], ["hani", "무서웠지만 해냈어요! 설하 님, 매일 밤 혼자 이걸 막고 있었던 거예요?", "surprised"], ["seolha", "활은 원래 혼자 쏘는 거니까. …그래도 등 뒤에 누가 있으니 손이 덜 시리네.", ""], ["seolha", "솟대를 밝히자. 그리고 나도 데려가. 못은 이제 스스로 빛날 테니까.", "smile"]]); l.next()
	if l.i == 3: l.to("달못 솟대에 불을 밝히자", S("north")); await lit("north"); await sec(4.0); await calm(); l.end()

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

# ------------------------------------------------------------------ 5장 서쪽
func west(l: QuestLine) -> void:
	var pl: Places = G.main.places; l.ko = "5장  달토끼의 방아"
	while l.i == 0 and not G.st.flags.get("regions", false): await sec(0.5)
	if not has("eunbyeol"): pl.person("eunbyeol", P("eunbyeol"), deg_to_rad(70.0 + 180.0))
	if l.i == 0:
		l.to("은억새 언덕의 떡방아로 가자", P("eunbyeol")); await meet("eunbyeol"); await scene("eunbyeol", [
			["eunbyeol", "없어, 없어, 없어! 내 달떡이 하나도 없어!", "sorrow"], ["hani", "토끼 귀… 혹시 달에서 떡을 찧는다는 달토끼예요?", "surprised"], ["eunbyeol", "맞아! 은별이야. 보름마다 여기 내려와서 솟대에 올릴 달떡을 찧거든. 그런데 멧돼지 녀석들이 보따리째 물고 갔어!", "angry"],
			["mujin", "솟대에 떡을 올린다… 할머니 말씀에도 없던 이야기로군.", "surprised"], ["eunbyeol", "옛날엔 다들 올렸는데, 언제부턴가 아무도 안 오더라. 그래서 나라도 올리는 거야.", ""], ["hani", "멧돼지가 어느 쪽으로 갔어요? 저희가 찾아올게요!", "angry"],
			["eunbyeol", "북쪽 바위 소굴! 조심해, 걔네 앞만 보고 달리니까 옆으로 폴짝 피하면 돼!", "joy"]], ["mujin"]); l.next()
	if l.i == 1:
		var c: Camp = pl.camps[2]; c.cleared = false; l.to("멧돼지에게서 달떡 보따리를 되찾자", c.pos); await reach(c.pos, 40.0, 30.0); G.hud.hint([["dash", "돌진해 오면 옆으로 피하세요. 바위에 부딪히면 잠시 비틀거립니다."]], "dash", 14.0)
		while not c.cleared: await sec(0.2)
		Sfx.jingle("clear"); G.hud.feed("food", "달떡 보따리를 되찾았다", Color("fff0c0")); await sec(1.0); l.next()
	if l.i == 2:
		l.to("은별에게 달떡을 돌려주자", P("eunbyeol")); await meet("eunbyeol"); await scene("eunbyeol", [
			["eunbyeol", "내 달떡! 한 개도 안 먹었네? 너희 진짜 착하다!", "joy", "cheer"], ["hani", "…하나쯤 먹어 보고 싶긴 했어요.", "fun"], ["eunbyeol", "헤헤, 그럼 하나씩! 남은 건 솟대에 올리러 가자. 그런데 문제가 하나 더 있어.", "smile"],
			["eunbyeol", "솟대를 지키던 돌장군이 이상해졌어. 기운이 끊겨서 나도 못 알아봐. 어제는 나한테 바위를 던졌다니까!", "sorrow"], ["mujin", "잠든 돌을 깨우는 셈이군. 살살 두드려서 될 일은 아니겠소.", ""], ["eunbyeol", "두드리는 거라면 내가 최고지! 떡메 맛 좀 보여 줄게!", "angry"]], ["mujin"]); join("eunbyeol"); l.next()
	if l.i == 3:
		var c := at(-216, 24); l.to("솟대 앞의 돌장군을 깨우자", c); await reach(c, 26.0, 20.0); await calm(); G.main.calm = 0.0; G.hud.hint([["atk", "돌장군의 껍질은 단단합니다. 은별의 떡메나 상극 반응으로 깨뜨리세요."], ["jump", "땅을 내리찍어 퍼지는 물결은 뛰어넘을 수 있습니다."]], "", 30.0)
		await fight([["general", 3]], c, 0.0, 4); G.hud.hint_done(); await sec(1.4); await calm(); await _aside("eunbyeol", [["eunbyeol", "돌장군 눈이 다시 파래졌어! 이제 알아보나 봐. 미안, 좀 세게 때렸지?", "joy"], ["hani", "한 번도 쉬지 않고 여길 지키고 있었던 거네요.", "smile"], ["eunbyeol", "응. 나도 이제 같이 다닐래. 솟대 다섯 개에 전부 떡을 올릴 거야!", "joy", "cheer"]]); l.next()
	if l.i == 4: l.to("은억새 언덕 솟대에 불을 밝히자", S("west")); await lit("west"); await sec(4.0); await calm(); l.end()

# ------------------------------------------------------------------ 6장 동쪽
func east(l: QuestLine) -> void:
	var pl: Places = G.main.places; l.ko = "6장  푸른 숲의 노래"; var seal: MeshInstance3D
	while l.i == 0 and not G.st.flags.get("east_open", false): await sec(0.5)
	if l.i < 2: seal = Fx.dome(5.0, Color("6fd8c0")); pl.add_child(seal); seal.position = S("east") + Vector3(0, 1.0, 0)
	if l.i == 0:
		var c := at(122, -7); l.to("청대숲 어귀로 가자", c); await reach(c, 12.0, 12.0); await calm(); await _aside("danhwi", [
			["hani", "여기가 청대숲이에요. 바람이 불면 대나무들이 다 같이 노래했는데… 조용하네요.", "sorrow"], ["danhwi", "석등이 다 꺼져 있네. 원래 이렇게 어두운 데야?", ""], ["hani", "아니요. 어릴 때 할머니가 그러셨어요. 석등 셋이 함께 타는 동안에는 숲이 길을 열어 준다고.", ""],
			["danhwi", "셋을 한꺼번에? 불이라면 내 일이지. 하나 붙이고 나면 식기 전에 다음 걸로 뛰어.", "smile"], ["hani", "네! 숲길을 따라가면 있을 거예요.", "angry"]]); l.next()
	if l.i == 1:
		var ps := [Vector2(158, -17.5), Vector2(172, 2), Vector2(189, -20)]
		for p in ps: var m := Lamp.new(); pl.add_child(m); m.setup(at(p.x, p.y)); m.limit = 34.0; pl.lamps.append(m)
		var ls: Array = pl.lamps.duplicate(); var ok := [false]
		for m: Lamp in ls: m.group = ls; m.done = func(): ok[0] = true
		G.hud.hint([["wheel", "단휘로 바꿔 석등을 때리면 불이 붙습니다."], ["dash", "셋이 함께 타야 합니다. 처음 불이 꺼지기 전에 모두 밝히세요."]], "", 30.0)
		while not ok[0]:
			var near: Lamp = null; var n := 0
			for m: Lamp in ls:
				if m.lit: n += 1
				elif near == null or m.global_position.distance_to(G.hero.global_position) < near.global_position.distance_to(G.hero.global_position): near = m
			if near: var g := "세 석등에 함께 불을 밝히자  (%d / 3)" % n; if l.goal != g or l.at != near.global_position: l.to(g, near.global_position)
			await sec(0.3)
		G.hud.hint_done(); Sfx.jingle("light"); G.hud.toast("숲이 길을 열었다", "", "wood"); var tw := create_tween(); tw.tween_property(seal, "scale", Vector3.ONE * 0.01, 1.2); tw.tween_callback(seal.queue_free); await sec(1.6); l.next()
	if l.i == 2:
		var c := at(198, -14); l.to("숲 안쪽으로 들어가자", c); await reach(c, 20.0, 16.0); await calm(); G.main.calm = 0.0; l.to("솟대를 둘러싼 요괴를 물리치자", c); await fight([["general", 0], ["goblin", 0], ["goblin", 3]], c, 4.0, 6); await sec(1.4); await calm(); await _aside("mujin", [
			["이무기", "…누가… 아직… 기억하느냐…"], ["hani", "지금… 들었어요? 숲이 우는 소리.", "surprised"], ["mujin", "숲이 아니오. 땅 밑도 아니고… 하늘에서 내려오는 소리요.", "surprised"], ["이무기", "천 년을… 기다렸다… 이제는… 받칠 힘이…"],
			["hani", "'받칠 힘'이라고 했어요. 무서운 목소리인데, 왜 이렇게 슬프게 들리죠?", "sorrow"], ["mujin", "솟대를 밝히면 알게 되겠지요. 다섯 번째 불이오. 하늬 낭자, 그대 손으로.", ""]]); l.next()
	if l.i == 3: l.to("청대숲 솟대에 마지막 불을 밝히자", S("east")); await lit("east"); await sec(4.2); await calm(); await _aside("seolha", [
			["seolha", "하늘을 봐. 달못 위로 바람기둥이 섰어.", "surprised"], ["hani", "저 끝에… 섬이 하나 더 있어요. 구름보다 높은 곳에.", "surprised"], ["seolha", "하늘 제단. 못 이야기에 나와. 용이 되지 못한 것이 하늘을 올려다보는 자리.", ""], ["hani", "울던 목소리가 저기 있는 거예요. 가요. 만나서 물어봐야겠어요.", "angry"]]); l.end()

# ------------------------------------------------------------------ 마을의 부탁
func sori(l: QuestLine) -> void:
	while l.i == 0 and not (q.line("main").i >= 5): await sec(1.0)
	if l.i == 0: Npc.by["sori"].mark = "side"; await meet("sori"); await scene("sori", [["sori", "언니, 언니! 바람이 멎을 때 내 연이 세 개나 날아가 버렸어…", "sorrow"], ["hani", "어디로 떨어졌는지 봤어?", ""], ["sori", "하나는 대장간 옆 정자 지붕, 하나는 물레방앗간 지붕, 하나는 은행나무 언덕 정자 지붕!", "", "talk"], ["hani", "기억력 좋은데? 언니가 찾아올게.", "joy"]]); l.next()
	if l.i == 1:
		var ps := [[36, 18.5], [49.5, -28], [-53, 61]]; var ks := []
		for i in 3:
			if G.st.flags.get("kite%d" % i, false): continue
			var k := Pick.new(); G.main.places.add_child(k); k.once = true; k.setup("kite", Vector3(ps[i][0], Props.top(ps[i][0], ps[i][1]) + 0.15, ps[i][1]), "연 줍기"); k.set_meta("i", i); k.mark = "kite"; k.tint = Color("ff9ac0"); ks.append(k)
		while ks.size():
			for k in ks.duplicate():
				if k.again > 0.0: G.st.flags["kite%d" % k.get_meta("i")] = true; ks.erase(k); k.queue_free(); G.hud.feed("kite", "소리의 연  %d / 3" % [3 - ks.size()], Color("ff9ac0")); G.save()
			var g := "소리의 연을 찾자  (%d / 3)" % [3 - ks.size()]
			if l.goal != g: l.to(g, ks[0].global_position if ks.size() else Vector3.INF)
			await sec(0.3)
		l.next()
	if l.i == 2: l.to("소리에게 연을 돌려주자", P("sori")); await meet("sori"); await scene("sori", [["sori", "와아! 세 개 다 찾았어! 언니가 최고야!", "joy", "cheer"], ["hani", "연지기잖아. 연 찾는 건 자신 있지.", "fun"], ["sori", "그럼 있지, 언니한테만 알려 줄게. 연 타는 사람들이 겨루던 고리 길이 있어! 언덕이랑, 마고봉이랑, 은억새밭!", ""], ["hani", "연 경주? 그건 못 참지!", "surprised"]]); G.st.flags.race_open = true; G.st.coin += 80; G.hud.feed("coin", "엽전 80냥", Color("ffd257")); G.hud.toast("연 경주가 열렸다", "지도에 표시된 고리에서 도전", "race"); l.end()

func beodeul(l: QuestLine) -> void:
	while l.i == 0 and not (q.line("main").i >= 5): await sec(1.0)
	if l.i == 0: Npc.by["beodeul"].mark = "side"; await meet("beodeul"); await scene("beodeul", [["beodeul", "하늬 왔구나! 약과를 구워야 하는데 재료가 똑 떨어졌지 뭐야. 도깨비가 무서워서 나갈 수가 있어야지.", "sorrow"], ["hani", "뭐가 필요한데요?", ""], ["beodeul", "잘 익은 감 세 광주리랑 송이 세 뿌리! 감은 마을 둘레에, 송이는 북쪽 솔숲에 많아. 구해 오면 갓 구운 걸로 챙겨 줄게.", "joy"]]); l.next()
	if l.i == 1:
		var n := [int(G.st.flags.get("gam", 0)), int(G.st.flags.get("songi", 0))]; var f := func(k: String, d: Variant):
			if k != "pick": return
			if d == "basket": n[0] += 1
			elif d == "songi": n[1] += 1
		G.note.connect(f)
		while n[0] < 3 or n[1] < 3:
			G.st.flags.gam = n[0]; G.st.flags.songi = n[1]; var g := "감 %d / 3   송이 %d / 3" % [mini(n[0], 3), mini(n[1], 3)]; var what := "basket" if n[0] < 3 else "songi"; var b: Pick = null; var e := G.hero.global_position
			for p in G.main.places.picks: if p.what == what and p.again <= 0.0 and (b == null or p.global_position.distance_to(e) < b.global_position.distance_to(e)): b = p
			if b and (l.goal != g or l.at.distance_to(b.global_position) > 1.0): l.to(g, b.global_position)
			await sec(0.5)
		G.note.disconnect(f); l.next()
	if l.i == 2: l.to("버들에게 재료를 가져다주자", P("beodeul")); await meet("beodeul"); await scene("beodeul", [["beodeul", "어머, 송이 향 좀 봐! 잠깐만, 금방 구워 줄게.", "joy", "clap"], ["beodeul", "자, 방금 구운 약과야. 다치면 꼭 먹어. 한 입이면 힘이 나니까!", "smile"], ["hani", "으음! 맛있다! 잘 먹을게요!", "joy"]]); G.st.food += 10; G.st.flags.bake = true; G.hud.feed("food", "갓 구운 약과 10개", Color("ffdf9e")); G.main.gain_exp(60); l.end()

func beomsoe(l: QuestLine) -> void:
	while l.i == 0 and not (q.line("main").i >= 7): await sec(1.0)
	if l.i == 0: Npc.by["beomsoe"].mark = "side"; await meet("beomsoe"); await scene("beomsoe", [["beomsoe", "어이, 하늬! 그 칼로 도깨비를 상대한다고? 하하하, 이가 다 빠졌잖아!", "joy"], ["hani", "이래 봬도 정든 칼이라고요.", "sorrow"], ["beomsoe", "버리라는 게 아니야. 제대로 된 쇠를 덧대면 평생 쓰지. 북서쪽 폐허 소굴에 돌장군이 하나 서 있는데, 그놈 가슴에 '심장쇠'가 박혀 있어.", ""], ["beomsoe", "그것만 가져오면 너희 무기를 전부 벼려 주마!", "joy"]]); l.next()
	if l.i == 1:
		var c: Camp = G.main.places.camps[5]; c.cleared = false; l.to("돌장군에게서 심장쇠를 얻자", c.pos)
		while not c.cleared: await sec(0.3)
		G.hud.feed("forge", "심장쇠를 얻었다", Color("cfe0ff")); Sfx.jingle("clear"); l.next()
	if l.i == 2: l.to("범쇠에게 심장쇠를 가져가자", P("beomsoe")); await meet("beomsoe"); await scene("beomsoe", [["beomsoe", "이야, 이 묵직함! 백 년에 한 번 볼까 말까 한 쇠로구나!", "joy"], ["beomsoe", "자, 받아라. 무기마다 심장쇠를 한 겹씩 입혔다. 더 벼리고 싶으면 엽전만 들고 와!", "smile"], ["hani", "가벼운데 날이 살아 있어요! 고맙습니다, 아저씨!", "joy"]]); G.st.forge = 1; G.hud.toast("무기를 벼렸다", "모든 동료의 공격력이 올랐다", "forge"); l.end()

func hunjang(l: QuestLine) -> void:
	while l.i == 0 and G.st.seeds.size() < 1: await sec(1.0)
	if l.i == 0: l.to("별씨를 훈장 어른께 보여 드리자", P("hunjang")); Npc.by["hunjang"].mark = "side"
	while l.i == 0 and q.line("main").i < 6: await sec(1.0)
	if l.i == 0: await meet("hunjang"); await scene("hunjang", [["hunjang", "오오, 그것은 별씨가 아니냐! 하늘에서 떨어진 별의 씨앗이니라.", "surprised"], ["hani", "반짝여서 주웠는데, 그렇게 귀한 거예요?", "surprised"], ["hunjang", "섬 곳곳에 예순 개가 흩어져 있다 하느니. 다섯 개를 모아 올 때마다 그 빛으로 네 숨을 길게 틔워 주마.", "smile"]]); l.next(); l.end()

# ------------------------------------------------------------------ 평소의 말
const SMALL := {
	halmae = [["서두르지 마라. 바람도 쉬었다 분다.", "밥은 묵고 댕기나? 말랐다, 말랐어.", "솟대 앞에서는 꼭 쉬었다 가거라. 기운이 찰 기다."], ["바람 냄새가 달다. 용이 지나가는 갑다.", "올해는 떡을 다섯 접시나 했다. 니도 하나 묵고 가라."]],
	sori = [["언니, 나도 크면 연지기 할래!", "도깨비가 나타나면 소리 지르면 되지? 나 소리니까!", "언니 연은 왜 안 떨어져? 비밀이야?"], ["어제 구름 속에서 용 꼬리 봤다! 진짜야!", "언니, 나 연 세 개 다 띄웠어!"]],
	seolha = [["…조용히. 못이 듣고 있어."], ["…조용히. 못이 듣고 있어."]], danhwi = [["볼일 없으면 비켜. 재가 식어."], ["볼일 없으면 비켜. 재가 식어."]], eunbyeol = [["떡! 떡! 내 떡!"], ["떡! 떡! 내 떡!"]], mujin = [["서두르지 않아도 좋소. 솟대는 바로 저기요."], ["서두르지 않아도 좋소."]]}

func chat(n: Npc, _h: Hero) -> void:
	if _busy: return
	_busy = true; var tk: Talk = G.main.talk; await tk.stage(n)
	match n.key:
		"bobusang": await _shop()
		"beomsoe": await _smith()
		"hunjang": await _star()
		"beodeul": await _baker()
		_: var l: Array = SMALL.get(n.key, [["…"], ["…"]])[1 if G.st.flags.get("ended", false) else 0]; await tk.line(n.key, l.pick_random(), "smile")
	await tk.close(); _busy = false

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
	var tk: Talk = G.main.talk; var used: int = G.st.get("offer", 0); var n: int = G.st.seeds.size() - used * 5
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
