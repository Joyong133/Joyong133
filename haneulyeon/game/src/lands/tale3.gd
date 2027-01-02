extends "res://src/lands/tale3_end.gd"
## 3장 흰뫼: snow in midsummer, a voice that is not one, and a tiger who took all the cold upon himself.

func list() -> Array:
	return [["main", "여름 없는 산", main],
		["mani", "달아나는 산삼", mani, true], ["gudeul", "할멈의 빙어튀김", gudeul, true], ["daon", "다온이와 눈썰매", daon, true], ["soebi", "화차 길들이기", soebi, true]]

func bar(k: String) -> String:
	## why a shrine cannot be lit yet
	var i := q.line("main").i
	match k:
		"spring": return "" if i >= 7 else "더운물 길이 막혀 솟대까지 얼어붙었다"
		"lake": return "" if i >= 12 else "얼음 위에서 누군가 소리치고 있다"
		"birch": return "" if i >= 17 else "하얀 것이 숲을 차지하고 있다"
		"fort": return "" if i >= 20 else "산성의 문부터 열어야 한다"
		"fire": return "" if i >= 23 else "봉화 다섯이 모두 이어져야 불이 붙는다"
	return ""

func trade() -> Dictionary: return {bobusang = _shop, gudeul = _baker.bind("gudeul"), soebi = _smith.bind("soebi", 1), mukeon = _star.bind("mukeon")}
func small() -> Dictionary: return SMALL

# ------------------------------------------------------------------ who is where
const HALL := Vector2(-132.6, 93.4)                # the porch of the warm house
const FORK := Vector2(84.0, 160.0)
const SEAT := Vector2(-113.4, 93.9)                # a place by the village fire for somebody who never had one
const PLUGS := [Vector3(-208.0, 43.0, -27.5), Vector3(-197.0, 39.9, -12.5), Vector3(-184.0, 38.1, 2.0)]
var _carts: Array[Hwacha] = []
var _road: Array[Hearth] = []

func _people(i: int) -> void:
	## so that a saved game finds everybody in the right place
	var pl: Places = G.main.places
	for k in ["gudeul", "mukeon", "mani", "kkadong"]: pl.person(k, P(k), Y(k))
	if i <= 7 or i >= 13: pl.person("daon", P("daon"), Y("daon"))
	elif i >= 10: pl.person("daon", at(DAON.x, DAON.y), yaw_to(at(DAON.x, DAON.y), at(38, 42)))
	else: pl.dismiss("daon")
	if i >= 18: pl.person("soebi", P("soebi"), Y("soebi"))
	if i == 4 and not has("hojin"): pl.person("hojin", at(HALL.x, HALL.y), PI * 1.5)
	for k in 3: if i <= 5 and not G.flag("l3_plug%d" % k): _stop_up(k)
	for b in Beacon.all_: b.on = i == 22 or b.lit
	if i >= 19: _fort()
	if i >= 31: var k := at(SEAT.x, SEAT.y); var n := pl.person("sobyeol", k, yaw_to(k, at(-115.6, 91.6))); n.m.set_meta("cold", true)
	for k in 5:
		if G.flag("l3_awake"): Frozen.ice(k, false)
		else: Frozen.put(k, pl)
	if G.flag("l3_awake"): _diggers()

func _stop_up(k: int) -> void: Plug.put(PLUGS[k], 1.0, func(): _runs(k))
func _runs(k: int) -> void:
	## the warm water finds its way again
	G.st.flags["l3_plug%d" % k] = true; var n := range(3).filter(func(x: int) -> bool: return G.flag("l3_plug%d" % x)).size(); var p: Vector3 = PLUGS[k]
	Fx.crown(p, Color("bfe9ff"), 1.9, 2.4, 1.2); Fx.splash(p, 1.6); Sfx.play("splash", p, 2.0, 0.8); G.hud.feed("fire", "물길이 트였다  %d / 3" % n, Color("ffc890")); G.save()
func _fort() -> void:
	## the two carts of the fortress
	if _carts.is_empty(): _carts = [Hwacha.put(at(-131.0, -112.0), deg_to_rad(-20.0)), Hwacha.put(at(-139.5, -108.5), deg_to_rad(8.0))]
func _warm_road() -> void:
	## braziers on the way up, waiting for a spark
	if _road.is_empty(): for v: Vector2 in [Vector2(-104.9, -63.8), Vector2(-127.5, -78.4), Vector2(-150.8, -83.6)]: _road.append(Hearth.put(at(v.x, v.y)))

func wait(s: float) -> void:
	## seconds of play, not of scenes
	var t := 0.0
	while t < s:
		await frame()
		if not G.paused: t += get_process_delta_time()
func thinks(l: Dictionary, other: String) -> void: Murmur.hero(l.get(G.hero.cur, other))

# ------------------------------------------------------------------ 1막 - 8막
func main(l: QuestLine) -> void:
	var pl: Places = G.main.places; _people(l.i)
	if l.i == 0: l.ko = "1막  여름 없는 산"; l.to("흰뫼에 닿는다"); await _arrive(); l.next()
	if l.i == 1: l.ko = "1막  여름 없는 산"; await _false_trail(l); l.next()
	if l.i == 2: l.ko = "1막  여름 없는 산"; await _follow_him(l); l.next()
	if l.i == 3: l.ko = "1막  여름 없는 산"; await _wolves(l); l.next()
	if l.i == 4:
		l.ko = "2막  식은 구들"; l.to("너와골에서 가장 큰 집의 할멈을 찾아가자", P("gudeul")); await meet("gudeul"); await scene("gudeul", [
			["gudeul", "아이고, 볼이 다 얼었구나! 어서 들어오너라, 어서! 신발은 벗고, 눈은 털고, 이름은 나중에 대고!", "surprised"], ["eunbyeol", "따뜻하다… 바닥이 따뜻해! 나 여기 살래!", "joy"],
			["gudeul", "이것도 겨우 이 집 하나란다. 마을 구들이 석 달 사이에 죄다 식어서, 밤이면 온 마을이 이 방에 모여 자지.", "sorrow"], ["danhwi", "불을 이렇게 때는데 구들이 식어?", "surprised"],
			["gudeul", "이 산 구들은 나무로만 데우는 게 아니야. 더운골에서 내려오는 더운물이 마루 밑을 지나가거든. 그 물길이 막혔어.", ""], ["hojin", "산군 짓이다. 여름이 사라진 날, 범이 산꼭대기로 올라갔어. 그날부터 눈이 그치질 않아.", "angry"],
			["gudeul", "…호진아. 노한 범은 울지, 한숨을 쉬지는 않는다.", "sorrow"], ["hojin", "할멈.", ""], ["gudeul", "밤마다 산이 한숨을 쉬는구나. 나는 그 소리가 자꾸 아프게 들려.", "sorrow"],
			["hani", "바람이 끊긴 거예요. 저희가 솟대를 하나씩 살리면, 막힌 것도 풀릴지 몰라요.", ""], ["hojin", "더운골은 내 사냥길이야. 길만 알려 주지.", ""],
			["gudeul", "알려 주긴 뭘 알려 줘! 같이 가! 혼자 다니다 네 아비 꼴 나려고!", "angry"], ["hojin", "…짐은 각자 들어라.", ""]], ["+hojin", "eunbyeol", "danhwi"])
		join("hojin"); G.hud.hint([["atk", "호진의 화승총은 먼 곳의 적을 맞힙니다. 길게 눌렀다 떼면 한 줄로 선 적을 모두 꿰뚫습니다."], ["skill", "범 발톱이 자국을 낸 적은 모두에게 급소를 드러냅니다."]], "", 24.0); l.next()
	if l.i == 5: l.ko = "2막  식은 구들"; await _three_plugs(l); l.next()
	if l.i == 6:
		var c := at(-184.5, -38.5); l.ko = "2막  식은 구들"; l.to("더운물이 솟는 곳까지 올라가자", c); await reach(c, 17.0, 9.0); await calm(); G.main.calm = 0.0; l.to("솟대 둘레에 뭉친 눈덩이를 녹이자", c); G.hud.hint([["atk", "눈덩이는 구를수록 커집니다. 불 기운에 금세 녹아내립니다."], ["dash", "언장승은 쓰러지며 얼음을 세웁니다. 그림자가 드리우면 옆으로 비켜서세요."]], "", 28.0)
		await fight([["snowball", 4], ["snowball", 4], ["snowball", 4]], c, 4.0); await fight([["jangseung", 3], ["snowball", 4], ["snowball", 4]], c, 4.4); G.hud.hint_done(); await sec(1.4); l.next()
	if l.i == 7: l.ko = "2막  식은 구들"; l.to("더운골 솟대에 불을 밝히자", S("spring")); await lit("spring"); await sec(4.0); await calm(); await _prints(); l.next()
	if l.i == 8:
		l.ko = "3막  호랑이 장갑"; l.to("구들할멈에게 물길이 트였다고 알리자", P("gudeul")); pl.dismiss("daon"); await meet("gudeul"); await scene("gudeul", [
			["gudeul", "구들이 뜨끈하다! 석 달 만에 허리가 펴지는구나! …그런데 말이다, 너희 다온이 못 봤니?", "sorrow"], ["hojin", "다온이가 왜.", "surprised"], ["gudeul", "아침에 눈사람 만들러 나간다더니 아직이야. 어젯밤에 자꾸 그러더구나. '밖에서 엄마가 불러' 하고.", "sorrow"],
			["hani", "다온이 엄마는 어디 계신데요?", ""], ["gudeul", "쇠비라고, 저 위 범마루산성을 지키는 대장장이란다. 눈사태로 길이 끊겨서 석 달째 못 내려왔어.", "sorrow"], ["seolha", "그럼… 밖에서 부른 건, 엄마가 아니야.", "surprised"], ["hojin", "눈사람부터 본다. 발자국이 눈에 덮이기 전에.", "angry"]], ["hojin", "seolha"]); l.next()
	if l.i == 9: l.ko = "3막  호랑이 장갑"; await _search(l); l.next()
	if l.i == 10: l.ko = "3막  호랑이 장갑"; await _on_the_ice(l); l.next()
	if l.i == 11: l.ko = "3막  호랑이 장갑"; var z := at(DAON.x, DAON.y); l.to("다온이에게 가자", z); pl.person("daon", z, yaw_to(z, at(38, 42))); await reach(z, 9.0, 6.0); await calm(); await _tiger_child(); l.next()
	if l.i == 12:
		l.ko = "3막  호랑이 장갑"; l.to("거울못 솟대에 불을 밝히자", S("lake")); await lit("lake"); await sec(4.0); await calm(); G.main.talk.dark = func(): pl.person("daon", P("daon"), Y("daon"))
		await scene("daon", [
			["gudeul", "다온아아! 이 녀석아, 다온아!", "sorrow"], ["daon", "할머니…! 나 안 울었어. 어흥 했어.", "sorrow"], ["gudeul", "아이고, 손이 얼음장이네. 업혀라, 업혀. 방 뜨끈하게 데워 놨다.", "sorrow"], ["hojin", "할멈, 오늘은 문 걸고 재워. 누가 불러도 열지 말고.", ""], ["gudeul", "걱정 마라. 내 집 문은 목소리로는 안 열려. …너희도 조심하고.", "smile"],
			["hojin", "산성에 가려면 벼랑길을 타야 해. 거기서 그놈 목소리에 고개를 돌리면, 떨어진다.", ""], ["danhwi", "그럼 그놈부터 잡아야겠네.", "angry"], ["hojin", "어디 사는지를 알아야 쏘지. …아는 녀석이 하나 있긴 해. 말은 안 통하지만.", ""], ["eunbyeol", "말이 안 통하는데 친구야?", "surprised"], ["hojin", "말이 안 통하니까 친구지.", ""]], ["+gudeul", "hojin", "danhwi", "eunbyeol"]); l.next()
	if l.i == 13:
		l.ko = "4막  대답하지 마"; l.to("자작숲 어귀, 산신각의 까동을 찾아가자", P("kkadong")); await meet("kkadong"); await scene("kkadong", [
			["kkadong", "깍!", "", "greet"], ["hojin", "이 녀석이다. 산신각 심부름꾼. 산에서 일어난 일은 다 안다.", ""], ["kkadong", "깍깍! 깍, 까악.", "angry"], ["hani", "뭐라고 하는 거예요?", "surprised"], ["eunbyeol", "'늦었잖아, 이 느림보들아!' 래.", "fun"], ["danhwi", "…알아듣는 거야?", "surprised"], ["eunbyeol", "응! 달에서는 까치랑 이웃인걸!", "joy"],
			["kkadong", "깍. 까아악, 깍깍깍.", ""], ["eunbyeol", "'하얀 놈은 자작숲에 산다. 낮에는 나무인 척하고, 밤에는 너희인 척한다' 래.", ""], ["kkadong", "깍깍. 깍!", ""], ["eunbyeol", "'못 훔치는 소리가 딱 하나 있다' …그게 뭔데?", "surprised"], ["kkadong", "깍.", ""], ["eunbyeol", "'종소리'! 종은 부르는 게 아니라 그냥 울리니까!", "joy"],
			["mujin", "옳거니. 부르는 소리에는 욕심이 묻지만, 종소리에는 묻을 데가 없다는 말이구려.", "smile"], ["hojin", "벼랑 위 암자에 종이 있다. 말을 안 하는 스님도 하나 있고.", ""], ["kkadong", "까악.", ""], ["eunbyeol", "'올라가다 떨어지지 마라, 느림보들아' 래.", "fun"], ["hojin", "…그건 나도 알아들었다.", ""]], ["eunbyeol", "hojin", "danhwi", "mujin"]); l.next()
	if l.i == 14:
		l.ko = "4막  대답하지 마"; l.to("벼랑암자의 스님에게 종을 부탁하자", P("mukeon")); await meet("mukeon"); await scene("mukeon", [
			["mukeon", "(합장한다.)", "", "pray"], ["hani", "스님, 안녕하세요. 저희는…", "smile"], ["mukeon", "(손가락을 입술에 대고, 지팡이로 눈 위에 글을 쓴다.)", "", "write"], ["seolha", "'이름을 말하지 말 것. 듣는 귀가 있다.'", ""], ["mukeon", "(다시 글을 쓴다.)", "", "write"], ["mujin", "'말하지 않으면, 훔칠 것도 없다.' …허허, 내게는 가장 어려운 수행이오.", "fun"], ["danhwi", "그럴 줄 알았어.", "fun"],
			["hani", "자작숲에서 길을 잃지 않게, 종을 울려 주실 수 있나요?", ""], ["mukeon", "(고개를 끄덕이고, 종을 바라본다. 소매 끝이 떨리고 있다.)", "", "nod"], ["hojin", "…스님도 석 달 동안 저 소리를 혼자 들었겠군.", ""], ["mukeon", "(눈 위에 쓴다.)", "", "write"], ["seolha", "'혼자가 아니었다. 종이 있었으니.'", "smile"]], ["seolha", "mujin", "hojin", "danhwi"]); l.next()
	if l.i == 15: l.ko = "4막  대답하지 마"; await _bell_wood(l); l.next()
	if l.i == 16: l.ko = "4막  대답하지 마"; await _not_daon(l); l.next()
	if l.i == 17: l.ko = "4막  대답하지 마"; snow(-1.0); l.to("자작숲 솟대에 불을 밝히자", S("birch")); await lit("birch"); await sec(4.0); await calm(); l.next()
	if l.i == 18: l.ko = "5막  범마루산성"; await _climb(l); l.next()
	if l.i == 19: l.ko = "5막  범마루산성"; await _defend(l); l.next()
	if l.i == 20: l.ko = "5막  범마루산성"; l.to("산성 솟대에 불을 밝히자", S("fort")); await lit("fort"); await sec(4.0); await calm(); l.next()
	if l.i == 21:
		var f := at(-131.6, -114.2); l.ko = "5막  범마루산성"; pl.person("soebi", f, yaw_to(f, at(-128, -110))); l.to("모닥불 곁의 쇠비와 이야기하자", f); await meet("soebi"); await _by_the_fire(); pl.person("soebi", P("soebi"), Y("soebi")); l.next()
	if l.i == 22: l.ko = "6막  봉화가 이어지는 밤"; await _signal_fires(l); l.next()
	if l.i == 23: l.ko = "6막  봉화가 이어지는 밤"; l.to("봉수마루 솟대에 마지막 불을 밝히자", S("fire")); await lit("fire"); await sec(4.2); await calm(); await _sky(); l.next()
	if l.i == 24: l.ko = "7막  목소리를 훔치는 것"; await _down_the_ice(l); l.next()
	if l.i == 25:
		var c := spot("den"); l.ko = "7막  목소리를 훔치는 것"; l.to("푸른틈 안쪽, 자장가가 들리는 곳으로 가자", c); await reach(c, 10.0, 7.0); await calm(); await _den(); l.to("목소리를 돌려받자", c); await _white_one(c, 11.0, 0.0); await sec(3.2); l.next()
	if l.i == 26: l.ko = "7막  목소리를 훔치는 것"; l.to("얼음 속에서 잠든 사람들에게 가자", spot("den")); await reach(spot("den"), 12.0, 7.0); await calm(); await _voices(); G.main.gain_exp(300); l.next()
	if l.i == 27:
		var g := spot("grave"); l.ko = "8막  큰아버지"; l.to("솔바위의 무덤으로 올라가 보자", g); G.hud.hint([["jump", "범마루산성 뒤의 바람기둥을 타고 높이 오르면 솔바위까지 날아갈 수 있습니다."]], "", 22.0); var box := [false]; var c := Clue.put(down(g + Vector3(-0.42, 0, -1.47)), "무덤 앞에 놓인 것", func(): box[0] = true, "pheasant", 1.0, 1.28); c.tall = 0.8
		while not box[0]: await sec(0.1)
		G.hud.hint_done(); await sec(1.1); await calm(); await _grave(); c.queue_free(); l.next()
	if l.i == 28:
		var c := court(); l.ko = "8막  큰아버지"; l.to("흰마루 꼭대기의 산군에게 가자", c); await reach(c, 21.0, 9.0); await calm(); await _before_boss(); l.to("산군의 몸을 덮은 얼음을 깨자", c); await _boss(); l.next()
	if l.i == 29: l.ko = "8막  큰아버지"; l.to("산군 곁으로 가자"); await _ending(); await _eve(); l.next()
	if l.i == 30:
		var c := court(); l.ko = "끝막  샛별"; _people(30); _after(); l.to("은실 세 가닥을 들고 흰마루로 오르자", c); G.hud.hint([["quest", "봉수마루의 솟대로 순간이동하면 흰마루가 가깝습니다."]], "", 22.0); await reach(c, 15.0, 9.0); await calm(); await _dawn(); await _farewell(); await _over(); l.next()
	if l.i >= 31: l.ko = "끝  추위도 볕도, 나누면 견딜 만하다"; G.st.flags.l3_ended = true; _people(31); _after(); l.end()

func _over() -> void:
	var tk: Talk = G.main.talk; var h := G.hero; G.st.flags.l3_ended = true; _people(31); _after(); await tk.close(false); G.rig.cover(1.0); G.paused = true; Sfx.music("", 1.2); await G.main.curtain("하늘연  ·  세 섬의 바람", "끝  ·  추위도 볕도, 나누면 견딜 만하다", 6.0)
	_busy = false; G.paused = false; G.world.set_hour(9.0); h.teleport(at(-112, 97), yaw_to(at(-112, 97), at(-120, 90))); G.rig.release(h.face); await G.rig.fade(0.0, 1.2); G.hud.toast("세 섬에 바람이 이어졌다", "부탁을 들어주거나, 마루의 배로 어느 섬이든 갈 수 있다", "sail", 6.0)

# ------------------------------------------------------------------ 1막
class Wisp extends Node3D:
	## a warm lantern nobody carries
	var goal := Vector3.ZERO
	var _t := 0.0
	func _ready() -> void: var m := Props.make("lantern"); add_child(m); m.position.y = -0.25; var g := Fx.soft(4.6, Color("ffb04e"), 1.0); add_child(g); var k := Fx.soft(1.6, Color("ffdf9c"), 1.0); add_child(k)
	func _process(dt: float) -> void:
		if G.paused: return
		_t += dt; global_position = global_position.move_toward(goal + Vector3(0.18 * sin(_t * 1.3), 0.14 * sin(_t * 2.1), 0.18 * cos(_t * 0.9)), dt * 6.0); rotation.z = 0.10 * sin(_t * 1.7)
		if fmod(_t, 0.5) < dt: Fx.motes(global_position, Color("ffcf8a"), 0, 1.3, 0.045, 0.8, -0.3)

const TRAIL := [Vector2(115, 225), Vector2(109, 233), Vector2(103, 241.5), Vector2(97.5, 249.5), Vector2(92, 259), EDGE, VOID]
const LURES := ["하늬야…", "하늬야, 이리 온.", "연 띄우러 가야지. 바람 좋다.", "옳지, 그래. 잘 온다.", "조금만 더 오너라.", "여기다, 여기.", "다 왔다. 손 잡아라."]
func _hang(k: int) -> Vector3: var v: Vector2 = TRAIL[k]; return Vector3(v.x, (26.2 if k == 6 else G.world.height(v.x, v.y)) + 1.75, v.y)

func _false_trail(l: QuestLine) -> void:
	## somebody one misses calls out of the storm, and a light goes ahead
	var h := G.hero; snow(0.8, 0.25); G.main.calm = 600.0; l.to("눈보라 속에서 마을로 가는 길을 찾자", at(FORK.x, FORK.y)); await wait(6.0); var w := Wisp.new(); G.main.places.add_child(w); w.goal = _hang(0); w.global_position = w.goal; var k := 0; var said := 0.0; var heard := 0
	Murmur.call_(w.goal + Vector3(0, 0.9, 0), LURES[0], 0.70); await wait(2.6); l.to("낯익은 목소리가 들리는 쪽으로 가 보자", at(TRAIL[0].x, TRAIL[0].y))
	while true:
		await frame()
		if G.paused or _busy: continue
		var p := Vector2(h.global_position.x, h.global_position.z); said += get_process_delta_time()
		if k < 6 and p.distance_to(TRAIL[k]) < 7.5:
			k += 1; w.goal = _hang(k); said = 0.0; heard = k; Murmur.call_(w.goal + Vector3(0, 0.9, 0), LURES[k], 0.70)
			if k < 6: l.to("낯익은 목소리가 들리는 쪽으로 가 보자", at(TRAIL[k].x, TRAIL[k].y))
			if k == 2: _puzzled()
		elif said > 9.0: said = 0.0; Murmur.call_(w.global_position + Vector3(0, 0.9, 0), LURES[heard], 0.70)
		if k >= 5 and p.distance_to(EDGE) < 5.5: break
		if p.distance_to(FORK) < 26.0: await _astray(TRAIL[maxi(k - 1, 0)] + Vector2(3, -6), TRAIL[mini(k, 5)])
	await _edge(w)

func _puzzled() -> void:
	await wait(1.7); thinks({hani = "…할아버지?", danhwi = "하늬, 누구랑 얘기하는 거야?", mujin = "하늬 낭자, 누구 말씀이오? 나는 아무것도 안 들리오만.", eunbyeol = "하늬, 어디 가? 같이 가!", seolha = "…하늬. 누구의 목소리를 듣는 거야?", yeoul = "야, 하늬! 혼자 어디 가!"}, "…누구지?")
func _astray(p: Vector2, to: Vector2) -> void:
	## in this storm one always comes back to where one was
	const W := Color(0.90, 0.93, 1.0)
	_busy = true; G.paused = true; Sfx.play("blizz", G.hero.global_position, -2.0); await G.rig.fade(1.0, 0.5, W); var o := at(p.x, p.y); G.hero.teleport(o, yaw_to(o, at(to.x, to.y))); G.rig.snap_to(o, G.hero.face); await sec(0.3); G.paused = false; _busy = false; await G.rig.fade(0.0, 0.7, W)
	thinks({mujin = "허어, 아까 그 자리구려.", eunbyeol = "어? 여기 아까 왔던 데야!"}, "…여긴 아까 그 자리잖아.")

func _follow_him(l: QuestLine) -> void:
	## he goes ahead, and behind one's back they call
	const WAY := [Vector2(96, 252), Vector2(105, 238), Vector2(113, 226), Vector2(121, 212), Vector2(124, 199), Vector2(108, 181), Vector2(96, 172), Vector2(88, 165)]
	var p := G.hero.global_position; var b := 0
	for i in WAY.size(): if (WAY[i] as Vector2).distance_to(Vector2(p.x, p.z)) < (WAY[b] as Vector2).distance_to(Vector2(p.x, p.z)): b = i
	var d: Vector2 = (WAY[b] as Vector2) - Vector2(p.x, p.z); if d.length() < 1.0: d = Vector2(0, -1)
	var o := p + Vector3(d.x, 0, d.y).normalized() * 3.2; var n: Npc = G.main.places.person("hojin", at(o.x, o.z), yaw_to(p, o)); n.label = "낯선 사냥꾼"; snow(0.72, 0.25); G.main.calm = 600.0; l.to("낯선 사냥꾼의 발자국을 따라가자", n.global_position); var on := [true]; _behind_you(on)
	await guide(n, WAY, l, [[5, "바람을 왼쪽 뺨에 두고 걸어라."], [27, "…뒤에서 부르는 건 네 동료가 아니다."], [46, "네 동료라면, 이름 말고 욕을 했겠지."], [84, "다 왔다. …아니, 누가 먼저 왔군."]], 4.4); on[0] = false

func _behind_you(on: Array) -> void:
	var l := [["danhwi", "어이, 이쪽이야! 그쪽 아니라고!"], ["eunbyeol", "나 넘어졌어… 기다려 줘…"], ["mujin", "길이 틀렸소. 이리 돌아오시오."], ["seolha", "…왜 안 돌아봐?"]]; await wait(4.2); var side := 1.0
	for w: Array in l:
		if not on[0]: return
		var h := G.hero; side = -side; Murmur.call_(h.global_position - h.fwd() * 7.5 + h.fwd().cross(Vector3.UP) * 4.5 * side + Vector3(0, 2.3, 0), w[1], Npc.WHO[w[0]].voice); await wait(6.4)

func _wolves(l: QuestLine) -> void:
	var pl: Places = G.main.places; var c := at(FORK.x, FORK.y); var s := at(89.5, 166.0); var n: Npc = pl.person("hojin", s, yaw_to(s, c)); n.label = "낯선 사냥꾼"; snow(0.45, 0.25); l.to("갈림길을 막아선 늑대를 물리치자", c); await reach(c, 24.0, 12.0); await calm(); G.main.calm = 0.0
	G.hud.hint([["dash", "늑대는 등 뒤로 돌아가 한꺼번에 덮칩니다. 몸을 낮추면 옆으로 피하세요."]], "", 20.0); cover(n); await fight([["wolf", 4], ["wolf", 3], ["wolf", 4]], at(81.0, 157.0), 3.6); _aid = false; G.hud.hint_done(); await sec(1.5); await calm(); await _opens()
	while _busy: await frame()
	_busy = true; var tk: Talk = G.main.talk; n = pl.person("hojin", at(86.0, 162.0), 0.0); G.main.calm = 30.0; await tk.stage(n, ["mujin", "eunbyeol"].filter(func(x): return has(x)), true, "hani"); tk.alias = {hojin = "낯선 사냥꾼"}
	await say([["hojin", "총소리에 놈도 물러났군. 하늘이 열린다.", ""], ["hani", "와… 저기 불빛이 보여요!", "joy"], ["hojin", "너와골. 산사람들이 사는 데다. 제일 큰 집에 불 때는 할멈이 있어.", ""], ["mujin", "그대는 사냥꾼이시오? 총에 새긴 것이… 범의 발톱 자국이구려.", ""]]); tk.alias = {}
	await say([["hojin", "호진. 범을 쫓는다. 석 달째.", ""], ["hani", "범이요?", "surprised"], ["hojin", "이 산의 주인. 산군이라고들 부르지. …예전엔.", "sorrow"], ["hojin", "먼저 간다. 해 지기 전에 내려와라. 밤에는 그놈 목소리가 더 많아지니까.", ""]])
	tk.dark = func(): pl.person("hojin", at(HALL.x, HALL.y), PI * 1.5)
	await tk.close(); Npc.by["hojin"].label = Npc.WHO.hojin.ko; _busy = false

# ------------------------------------------------------------------ 2막
func _three_plugs(l: QuestLine) -> void:
	G.hud.hint([["wheel", "두꺼운 얼음은 불 기운으로 녹입니다. 단휘에게 앞을 맡겨 보세요."]], "", 30.0); var told := false
	while true:
		var n := 0; var b := -1; var e := G.hero.global_position
		for k in 3:
			if G.flag("l3_plug%d" % k): n += 1
			elif b < 0 or PLUGS[k].distance_to(e) < PLUGS[b].distance_to(e): b = k
		if b < 0: break
		if n == 1 and not told: told = true; _aloud(1.4, {hojin = "하나. 물소리가 돌아왔군.", danhwi = "물이 숨통이 트였네. 다음!", eunbyeol = "보글보글 소리 나! 국 끓는 소리!", yeoul = "따뜻한 물이라니. 해녀한테는 사치지."}, "물소리가 돌아왔어.")
		var g := "더운골의 막힌 물길을 불로 녹이자  (%d / 3)" % n
		if l.goal != g or l.at.distance_to(PLUGS[b]) > 1.0: l.to(g, PLUGS[b])
		await sec(0.3)
	G.hud.hint_done(); await sec(1.6)
func _aloud(s: float, l: Dictionary, other: String) -> void: await wait(s); thinks(l, other)

func _prints() -> void:
	## he was here three days ago
	var o := G.hero.global_position; var f := Frost.on
	if f: for i in 12: var a := 0.5 + i * 0.16; var p := o + Vector3(cos(a), 0, sin(a)) * (2.4 + 0.75 * i); f.mark(p, -a + 0.3, 2, 1.0 if i % 2 else -1.0, Vector2(0.62, 0.66))
	await _aside("hojin", [["eunbyeol", "김이 모락모락! 나 들어갈래! 풍덩!", "joy", "cheer"], ["hojin", "닭발 삶는 온도다.", ""], ["eunbyeol", "…안 들어갈래.", "sorrow"], ["seolha", "이 물이 마을 마루 밑까지 가는구나. 땅속에서 산이 숨을 쉬는 것 같아.", "smile"], ["mujin", "그런데 이 발자국은 무엇이오? 내 갓보다 크구려.", "surprised"], ["hojin", "산군이다. 사흘이 안 됐어.", "angry"],
		["hojin", "놈은 보름달이 뜨면 우리 집 앞까지 온다. 문 앞에 꿩을 놓고 가지. 다음은 너라는 뜻이다. 십 년째야.", ""], ["mujin", "십 년 동안… 꿩을?", "surprised"], ["hojin", "토끼일 때도 있어.", ""], ["mujin", "위협치고는 상이 푸짐하구려.", "fun"], ["seolha", "…그건, 위협이 아닐지도 몰라.", ""], ["hojin", "…마을로 돌아가자. 할멈이 기다린다.", "sorrow"]])

# ------------------------------------------------------------------ 3막
func _search(l: QuestLine) -> void:
	## a mitten, a track, a sledge
	const AT := [Vector2(-123.5, 103.5), Vector2(-76, 84), Vector2(-48, 47)]; const WHAT := ["눈 위에 떨어진 장갑", "썰매 자국", "버려진 썰매"]; const DO := ["눈사람 곁을 살펴보자", "썰매 자국을 따라가자", "호숫가에 버려진 썰매를 살펴보자"]
	for k in range(int(G.st.flags.get("l3_clue", 0)), 3):
		var p := down(at(AT[k].x, AT[k].y)); var box := [false]; var c := Clue.put(p, WHAT[k], func(): box[0] = true, ["mitten", "", "sledge"][k], [1.5, 1.0, 1.0][k], [0.7, 0.0, 2.2][k]); l.to(DO[k], p)
		if k == 1: _runners(p)
		while not box[0]: await sec(0.1)
		await sec(1.0); await calm(); await _aside("hojin", [
			[["hani", "장갑 한 짝… 코가 여기저기 빠져 있어요.", "sorrow"], ["hojin", "다온이 거다. 제 손으로 떴다고 온 동네에 자랑하던 거.", ""], ["seolha", "눈사람 옆에서 발자국이 끊겼어. …여기서부터는 썰매를 탔나 봐.", ""]],
			[["hojin", "썰매 자국. 한 줄에, 얕아. 혼자 탔군.", ""], ["danhwi", "호수 쪽이야. 엄마가 부른다고 혼자 얼음판까지 간 거야?", "angry"], ["hojin", "여섯 살이면, 엄마가 부르면 어디든 간다.", "sorrow"]],
			[["eunbyeol", "썰매만 있어! 다온이는?", "surprised"], ["hojin", "늑대 발자국이 위에 찍혔다. 오래 안 됐어.", "angry"], ["hani", "들었어요? 얼음 쪽에서 소리가 났어요!", "surprised"]]][k])
		G.st.flags.l3_clue = k + 1; G.save()
		if k < 2: c.queue_free()
func _runners(p: Vector3) -> void:
	## two thin lines down to the lake
	if Frost.on: for i in 22: var k := i / 21.0; var q := p + Vector3(28.0 * k, 0, -37.0 * k); Frost.on.mark(at(q.x, q.z), yaw_to(p, p + Vector3(28, 0, -37)), 1, 1.0, Vector2(0.5, 1.9))

func _on_the_ice(l: QuestLine) -> void:
	var c := at(38, 42); var z := at(DAON.x, DAON.y); var n: Npc = G.main.places.person("daon", z, yaw_to(z, c)); n.held = true; l.to("얼음 위에서 들리는 소리를 따라가자", c); var on := [true]; _roar(n, on); await reach(c, 30.0, 8.0); await calm(); G.main.calm = 0.0; l.to("다온이를 에워싼 늑대를 쫓아내자", c)
	G.hud.hint([["dash", "얼음 위에서는 발이 미끄러집니다. 먼저 방향을 잡고 달리세요."], ["atk", "우두머리가 길게 울면 무리가 사나워집니다. 울음을 세게 쳐서 끊으세요."]], "", 24.0); await fight([["alpha", 4], ["wolf", 4], ["wolf", 3]], c, 4.0); on[0] = false; G.hud.hint_done(); n.held = false; await sec(1.4)
func _roar(n: Npc, on: Array) -> void:
	const L := ["저리 가! 나 호랑이야! 어흥!", "어흥! 어흐응! 콜록!", "더 크게 할 수도 있어! 어흥!"]; var i := 0
	while on[0] and is_instance_valid(n):
		if G.hero.global_position.distance_to(n.global_position) < 75.0: Murmur.over(n, L[i % 3]); n.m.play("taunt", 0.2, 1.0, -1.0, true); i += 1
		await wait(5.5)

# ------------------------------------------------------------------ 4막
const NODES := [Vector2(165, 18), Vector2(147, 38), Vector2(158, 60), Vector2(172, 44)]
const FALSE := {hani = ["여기예요! 이쪽이에요!", "저예요, 하늬예요!"], danhwi = ["어이, 뭐 해! 이쪽이라니까!", "그쪽은 막혔어. 이리 와."], eunbyeol = ["여기야, 여기! 빨리 와!", "나 무서워… 이리 와 줘…"], mujin = ["이쪽이오! 길을 찾았소.", "어딜 가시오. 이리 오시오."], seolha = ["멈춰. 이리로 와.", "…나야. 믿어."], yeoul = ["야! 이쪽에 길 있어!", "빨리 와, 춥단 말이야!"], hojin = ["따라와.", "길은 여기다."]}
func _bell_wood(l: QuestLine) -> void:
	## everybody calls. Only the bell wants nothing
	var h := G.hero; var g := at(186, 30); l.to("자작숲으로 들어가자", g); await reach(g, 13.0, 9.0); await calm(); G.main.calm = 0.0; snow(0.64, 0.30); G.hud.toast("자작숲", "뎅— 하고 우는 소리만 믿을 것", "", 3.6)
	G.hud.hint([["quest", "뎅— 하고 종이 울리는 쪽, 금빛이 번지는 곳으로 가세요. 부르는 목소리를 따라가면 안 됩니다."]], "", 26.0)
	for k in range(int(G.st.flags.get("l3_bell", 0)), 3):
		var from: Vector2 = Vector2(h.global_position.x, h.global_position.z); var c := down(at(NODES[k].x, NODES[k].y)); l.to("종소리를 따라가자  (%d / 3)" % k); var t := 0.6; var again := [0.0]; var near := false
		while not near:
			await frame()
			if G.paused or _busy: continue
			var dt := get_process_delta_time(); t -= dt; again[0] -= dt; near = h.global_position.distance_to(c) < 5.0; var hot := foes.any(func(f): return is_instance_valid(f) and f.alive())
			if t <= 0.0: t = 3.3; _toll(c, k)
			if Phantom.all_.is_empty() and again[0] <= 0.0 and not hot: _call_wrong(from, NODES[k], func(): again[0] = 6.0; _ambush(h.global_position))
			if h.global_position.distance_to(c) > 70.0: Phantom.clear(); again[0] = 3.0; from = Vector2(h.global_position.x, h.global_position.z); l.to("종소리를 따라가자  (%d / 3)" % k, c)
			elif l.at != Vector3.INF and h.global_position.distance_to(c) < 40.0: l.to("종소리를 따라가자  (%d / 3)" % k)
		Phantom.clear(); G.st.flags.l3_bell = k + 1; _toll(c, k); Sfx.jingle("seed"); Fx.ring(c, Color("ffe2a0"), 9.0, 1.2); G.hud.feed("star", "종소리를 찾았다  %d / 3" % (k + 1), Color("ffe2a0")); G.save(); await wait(1.2)
	G.hud.hint_done()
func _toll(c: Vector3, k: int) -> void:
	## gold where the sound comes down
	Sfx.play("bell", c, 6.0, 1.0 + 0.02 * k); for i in 3: get_tree().create_timer(0.22 * i).timeout.connect(func(): Fx.ring(c + Vector3(0, 0.25, 0), Color("ffe2a0"), 5.0 + 2.5 * i, 1.5))
	Fx.shape(6, "beam", Transform3D(Basis(Vector3.RIGHT, PI * 0.5) * Basis.from_scale(Vector3(2.6, 2.6, 15.0)), c), Color("ffd890"), 2.0, 1.0, 1.0, 0.8); Fx.motes(c + Vector3(0, 1.0, 0), Color("ffe2a0"), 5, 2.4, 0.15, 2.2, -1.6)
func _call_wrong(from: Vector2, to: Vector2, caught: Callable) -> void:
	var d := (to - from).normalized(); var l: Array = G.st.party.filter(func(n): return n != G.hero.cur and FALSE.has(n)); l.shuffle(); var i := 0
	for a: float in [0.85, -1.0, 2.5]:
		if i >= l.size(): return
		var v := from + d.rotated(a + randf_range(-0.15, 0.15)) * randf_range(12.0, 14.5); var p := down(at(v.x, v.y)); i += 1
		if p.y > -900.0 and v.distance_to(to) > 8.0: Phantom.put(l[i - 1], p, FALSE[l[i - 1]], caught, 0.6 + 1.7 * i)
func _ambush(p: Vector3) -> void:
	## nobody there, but something waits
	for g in Phantom.all_.duplicate(): g.vanish()
	thinks({danhwi = "젠장, 속았어!", mujin = "허허, 내가 나에게 속을 뻔했구려.", eunbyeol = "가짜다! 가짜!", hojin = "…목소리만 믿은 벌이군."}, "가짜였어…!"); await wait(0.5); G.main.calm = 0.0; await fight([["snowball", 4], ["wolf", 4]] if randf() < 0.5 else [["snowball", 4], ["snowball", 3]], p, 4.5)

func _not_daon(l: QuestLine) -> void:
	## it asks for a name
	var pl: Places = G.main.places; var o := at(170, 47); var n: Npc = pl.person("daon", o, yaw_to(o, at(163, 54))); n.m.set_meta("cold", true); n.held = true; n.m.play("cry", 0.0); snow(0.62, 0.30); l.to("우는 소리가 나는 공터로 가 보자", o); G.main.calm = 600.0; await reach(o, 7.5, 6.0); await calm(); Sfx.music("still", 1.0)
	G.main.talk.dark = func(): n.m.remove_meta("cold"); n.held = false; pl.person("daon", P("daon"), Y("daon"))
	await scene("daon", [["daon", "언니… 나 무서워. 안아 줘.", "sorrow"], ["hani", "다온아? 마을에 있는 거 아니었어?", "surprised"], ["daon", "엄마가 불러서 왔어. 언니, 이름이 뭐였지? 말해 줄래?", "smile"], ["seolha", "대답하지 마. …물러서.", "angry"], ["hani", "네?", "surprised"], ["seolha", "저 애, 입김이 없어.", "angry"], ["daon", "…", ""], ["daon", "들켰네.", "smile"]], ["seolha", "hojin"])
	for i in 4: Fx.motes(o + Vector3(0, 0.3 + 0.5 * i, 0), Color(0.93, 0.96, 1.0, 0.9), 3, 1.6, 0.7, 2.0, -0.1, "motes", false)
	G.main.calm = 0.0; l.to("장산범을 쫓아내자", at(171, 46)); await _white_one(at(171, 46), 12.0, 0.6); Sfx.music("", 1.2); await sec(1.8); await calm(); await _aside("hojin", [
		["장산범", "호… 진… 아…"], ["hojin", "…!", "surprised"], ["danhwi", "누구 목소리야?", "surprised"], ["hojin", "…아버지.", "sorrow"], ["hojin", "십 년 전에 산에서 안 돌아왔다. 범을 쫓으러 갔다가.", "sorrow"], ["hani", "호진 님…", "sorrow"],
		["hojin", "저놈이 아버지 목소리를 갖고 있다는 건, 아버지를 만났다는 뜻이다. 산에 물어볼 게 하나 늘었군.", "angry"], ["hojin", "솟대를 켜. 산성으로 올라간다.", ""]])

func _white_one(c: Vector3, room: float, flee: float) -> void:
	## whoever runs away finds it waiting again
	while true:
		var h := G.hero; h.revive_all(); var d := c - h.global_position; d.y = 0; var b: Jangsan = Foe.spawn("jangsan", 3, maxi(22, G.st.lvl), down(c + d.limit_length(3.0)), yaw_to(c, h.global_position)); b.c = c; b.room = room; b.flee_at = flee; var over := [false]; b.done = func(): over[0] = true
		Sfx.music("boss_voice", 0.6); snow(0.5 if room > 11.5 else 0.2, 0.25); G.hud.boss_show(b, "장산범 · 목소리를 훔치는 것"); G.hud.hint([["quest", "모두가 너를 부르면 그림자를 보세요. 사람의 그림자가 아닌 쪽이 장산범입니다."], ["jump", "땅에서 솟는 얼음 창은 발밑이 하얗게 빛날 때 벗어나세요."]], "", 30.0); var lost := false
		while not over[0]:
			if h.global_position.distance_to(c) > 46.0: lost = true; break
			await sec(0.1)
		G.hud.hint_done()
		if not lost: return
		b.remove(); G.hud.boss.visible = false; Sfx.music(""); snow(-1.0); await reach(c, room + 5.0, 9.0)

# ------------------------------------------------------------------ 5막
func _climb(l: QuestLine) -> void:
	## up the bends in the storm, from fire to fire
	var g := spot("gate"); var a := deg_to_rad(float(G.world.marks.spot.gate[3])); var f := Vector3(sin(a), 0, cos(a)); var foot := at(-106, -52); _warm_road(); l.to("벼랑길을 올라 범마루산성으로 가자", foot)
	while G.hero.global_position.distance_to(foot) > 16.0 and not (G.hero.global_position.y > 41.0 and Vector2(G.hero.global_position.x + 130.0, G.hero.global_position.z + 90.0).length() < 42.0): await sec(0.2)
	snow(0.85, 0.9); G.main.calm = 0.0; l.to("벼랑길을 올라 범마루산성으로 가자", g + f * 6.0); G.hud.hint([["act", "길가의 화로에 불을 붙이면 언 몸을 녹일 수 있습니다. 불 기운의 공격으로도 붙습니다."], ["wheel", "앞에 선 사람만 추위를 탑니다. 번갈아 앞장서세요."]], "", 34.0); var sent := [false, false]
	while G.hero.global_position.distance_to(g + f * 6.0) > 8.0:
		var p := G.hero.global_position
		for i in 2:
			var s: Vector3 = [at(-138, -80.5), at(-152.5, -90)][i]
			if not sent[i] and not G.paused and p.distance_to(s) < 30.0 and p.y > [42.5, 53.0][i]: sent[i] = true; Sfx.play("quake", s, -4.0); G.rig.shake = 0.2; band_up([["snowball", 4], ["snowball", 4]], s, 1.6)
		await sec(0.2)
	G.hud.hint_done(); await calm(); await _gate(); snow(0.5, 0.25)

const WAVES := [[["wolf", 4], ["wolf", 3], ["wolf", 4], ["wolf", 3]], [["jangseung", 3], ["jangseung", 3], ["snowball", 4], ["snowball", 4]], [["alpha", 3], ["wolf", 4], ["wolf", 4], ["wolf", 3]]]
const ROAD_UP := [Vector2(-145.0, -92.5), Vector2(-147.6, -93.0), Vector2(-149.8, -91.6), Vector2(-152.3, -91.2), Vector2(-152.9, -88.4), Vector2(-153.0, -85.6)]
func _storm_in(band: Array, g: Vector3, f: Vector3, c: Vector3) -> Array:
	## up the cliff road, along the wall and in through the gate
	var l := []; var s := Vector3(f.z, 0, -f.x)
	for i in band.size():
		var v: Vector2 = ROAD_UP[i % ROAD_UP.size()]; var o := at(v.x, v.y); var k := (-0.8 if i % 2 else 0.8) * (0.5 if band[i][0] == "jangseung" else 1.0); var e := Foe.spawn(band[i][0], band[i][1], G.st.lvl, o, yaw_to(o, g)); Fx.swap(o, G.ELEM[band[i][1]].col)
		e.way = [g + f * 4.4 + s * k * 1.3, g + f * 2.9 + s * k, g - f * 4.4 + s * k]; e.home = c; e.alarm(); l.append(e)
	for e: Foe in l: e.brood = l
	_stragglers(l, c); return l
func _stragglers(l: Array, c: Vector3) -> void:
	await wait(17.0)
	for e in l:
		if is_instance_valid(e) and e.alive() and e.way.size(): e.way = []; _fetch(e, c, 2.6)

func _defend(l: QuestLine) -> void:
	var g := spot("gate"); var a := deg_to_rad(float(G.world.marks.spot.gate[3])); var f := Vector3(sin(a), 0, cos(a)); var c := down(g - f * 7.5); var o := at(-134.8, -114.6); var n: Npc = G.main.places.person("soebi", o, yaw_to(o, c)); n.held = true; n.m.play("idle_arms", 0.2); _fort(); snow(0.5, 0.25); l.to("산성 마당으로 들어가자", c); await reach(c, 24.0, 9.0); G.main.calm = 0.0
	G.hud.hint([["act", "화차 뒤에 서서 심지에 불을 붙이면 불화살이 한꺼번에 날아갑니다. 다시 재는 데 시간이 걸립니다."]], "act", 30.0)
	for k in range(int(G.st.flags.get("l3_wave", 0)), 3):
		l.to("산성으로 몰려드는 것들을 막아 내자  (%d / 3)" % (k + 1), c); Murmur.over(n, ["온다! 문 쪽이다! 화차에 불 붙여!", "다음이 온다! 이번엔 언장승까지 왔어!", "우두머리다! 여기만 버티면 돼!"][k]); Sfx.play("howl_big", g + f * 10.0, 2.0, 0.9 + 0.1 * k); await wait(1.8); await fight(WAVES[k], c, 2.6, 0, _storm_in(WAVES[k], g, f, c)); G.st.flags.l3_wave = k + 1; G.save(); await wait(1.6)
	G.hud.hint_done(); snow(-1.0); n.held = false; Murmur.over(n, "…갔다. 다 갔어! 하하, 살았다!"); n.m.play("cheer", 0.2); await wait(2.6)

# ------------------------------------------------------------------ 6막
const GUARDS := [[["snowball", 4], ["snowball", 4], ["snowball", 3]], [["wolf", 4], ["wolf", 3], ["wolf", 4]], [["jangseung", 3], ["jangseung", 0], ["snowball", 4]], [["alpha", 4], ["wolf", 4]], [["jangseung", 3], ["goblin", 1], ["goblin", 1], ["goblin", 1]]]
const ANSWER := [["gudeul", "너와골, 다들 무사하다아—!", Vector2(-116, 92)], ["maru", "흰나루도 살아 있다아! 에취!", Vector2(134, 214)], ["kkadong", "깍! 까아악!", Vector2(206, 32)], ["", "뎅—  뎅—", Vector2(206, -108)], ["soebi", "범마루산성, 이상 없다! 다온아, 엄마 여기 있다아—!", Vector2(-132, -118)]]
func _signal_fires(l: QuestLine) -> void:
	## hill after hill takes up the fire
	for b in Beacon.all_: b.on = true
	G.note.connect(_answered); G.hud.hint([["act", "봉수대의 아궁이에 불을 넣으면 다음 봉수대로 불씨가 날아갑니다."], ["menu", "지도에서 불 밝힌 솟대로 바로 갈 수 있습니다."]], "", 24.0); var out_ := {}
	while Beacon.count() < 5:
		var b: Beacon = null
		for x in Beacon.all_: if not x.lit and (b == null or x.i < b.i): b = x
		if b == null: await sec(0.3); continue
		var g := "봉화를 이어 올리자  (%d / 5)" % Beacon.count(); if l.goal != g: l.to(g, b.global_position)
		if not out_.has(b.i) and not G.paused and G.hero.global_position.distance_to(b.global_position) < 27.0 and absf(G.hero.global_position.y - b.global_position.y) < 14.0: out_[b.i] = true; G.main.calm = 0.0; band_up(GUARDS[b.i], down(b.global_position + Vector3(sin(b.i * 2.0), 0, cos(b.i * 2.0)) * 2.0, 3.0), 4.2)
		await sec(0.25)
	G.note.disconnect(_answered); await sec(4.0); await calm()
func _answered(k: String, d: Variant) -> void:
	if k != "beacon": return
	var i: int = d; var me: Beacon = null; var nx: Beacon = null
	for b in Beacon.all_:
		if b.i == i: me = b
		if not b.lit and (nx == null or b.i < nx.i): nx = b
	if me and nx: me.send(nx.top)
	elif me: me.send(S("fire") + Vector3(0, 5, 0))
	var w: Array = ANSWER[i]; await wait(2.2); var p := me.top if me else G.hero.global_position; var v := Vector2(w[2].x - p.x, w[2].y - p.z).normalized() * 13.0
	if w[0] == "": Sfx.play("bell", p, 2.0)
	Murmur.call_(p + Vector3(v.x, 3.0, v.y), w[1], Npc.WHO[w[0]].voice if w[0] != "" else 0.5)

# ------------------------------------------------------------------ 7막
func _down_the_ice(l: QuestLine) -> void:
	var a := at(-4, -134); var m := at(-40, -24); l.to("흰마루 아래, 얼음강이 시작되는 곳으로 가자", a)
	while G.hero.global_position.distance_to(a) > 13.0 and G.hero.global_position.distance_to(m) > 40.0: await sec(0.2)
	G.hud.hint([["dash", "눈과 얼음의 비탈을 달려 내려가면 연을 썰매처럼 탑니다."], ["jump", "점프하면 튀어 오르고, 공중에서 한 번 더 누르면 연이 펴집니다."]], "", 24.0); l.to("연썰매로 얼음강을 내려가 푸른틈으로 가자", m); await reach(m, 26.0, 14.0); G.main.calm = 0.0; l.to("푸른틈 어귀를 지키는 늑대를 물리치자", m); await fight([["wolf", 4], ["alpha", 3], ["wolf", 4]], m, 3.6); G.hud.hint_done(); await sec(1.3)

# ------------------------------------------------------------------ 이야기가 끝난 뒤의 산
class Elder extends Item:
	## the lord of the mountain, lying in the sun
	var b: Sangun
	var tale: Story
	const SAYS := ["…왔느냐. 밥은 먹었느냐.", "호진이는… 코를 곤다. 어릴 때부터 그랬지.", "눈이 그쳤으니, 늙은 뼈를 볕에 말려야겠다.", "토끼 아이가 오늘도 등에서 자고 갔다. …무겁지는 않더구나.", "아우의 무덤에 꽃이 폈다. 노란 꽃이더구나.", "추위가 오거든… 말하거라. 이제는 나눌 줄 안다."]
	func ready_for(_h: Hero) -> bool: return on and not tale._busy
	func use(h: Hero) -> void:
		tale._busy = true; var tk: Talk = G.main.talk; G.paused = true; await G.rig.fade(1.0, 0.22); tk.open = true; h.velocity = Vector3.ZERO; h.at_ease()
		if h.state != Hero.GROUND: h._state(Hero.GROUND)
		var o := b.global_position; var f := b.fwd(); var s := Vector3(-f.z, 0, f.x); var p := o + f * 5.3 + s * 0.9; p.y = Props.top(p.x, p.z, o.y + 1.5); h.global_position = p; h.face = atan2(-(o.x - p.x), -(o.z - p.z)); h._pose(); h.safe_pos = p; h._shadow(); Gear.draw(h.model, false); h.model.play("idle", 0.0); tk.cast = {h.cur: h.model}; tk.mouths["산군"] = func(x: float): b.rig.voice = x; b.rig.gaze = h.chest(); G.main.scene_foe = b
		tk.eye = o + f * 5.6 - s * 2.5 + Vector3(0, 1.7, 0); tk.mid = o + f * 3.0 + s * 0.35 + Vector3(0, 1.45, 0); G.rig.stand(tk.eye, tk.mid - Vector3(0, 0.15, 0)); tk._place(); await G.rig.fade(0.0, 0.25); await tk.line("산군", SAYS.pick_random())
		if h.cur == "hojin": await tk.line("hojin", ["…네, 큰아버지.", "꿩은 문 앞에 놨어. 놀라지나 마.", "코는 큰아버지가 더 골아."].pick_random(), "smile")
		h.revive_all(); Fx.heal(h); G.main.scene_foe = null; await tk.close(); b.rig.gaze = Vector3.INF; tale._busy = false

func settled() -> void: _people(31); _after()
func _after() -> void:
	## he lies in his court in the sun, and everybody may come near
	if G.foes.any(func(f): return f is Sangun): return
	var b: Sangun = Foe.spawn("sangun", 3, 24, court(), PI); b.still("lie"); b.rest = true; var s := StaticBody3D.new(); s.set_meta("no_climb", true); s.collision_layer = 1; s.collision_mask = 0; var cs := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = Vector3(2.9, 2.6, 6.4); cs.shape = x; cs.position = Vector3(0, 1.3, 0.3); s.add_child(cs); G.main.places.add_child(s); s.global_position = court()
	var e := Elder.new(); G.main.places.add_child(e); e.b = b; e.tale = self; e.global_position = down(court() + b.fwd() * 4.4); e.label = "산군에게 인사하기"; e.reach = 3.4; e.tall = 2.2; e.mark = "npc"; e.tint = Color("bfe6ff"); _flowers(true)

# ------------------------------------------------------------------ 산사람들의 부탁
class Root extends Node3D:
	## 동자삼: a ginseng that grew legs. It hops away from whoever comes near, and hums
	var n: Npc
	var c := Vector2.ZERO
	var r := 13.0
	var way := Vector3.FORWARD
	var puff := 0.0
	var _sing := 2.0
	var _turn := 0.0
	func _process(dt: float) -> void:
		if G.paused or not is_instance_valid(n): return
		var p := n.global_position; var e := p - G.hero.global_position; e.y = 0; var L := e.length(); _sing -= dt; _turn -= dt; puff = maxf(puff - dt, 0.0); var v := 0.0
		if L < 9.0:
			var w := e.normalized(); var o := Vector3(c.x - p.x, 0, c.y - p.z); w = (w + o.normalized() * smoothstep(0.55, 1.05, o.length() / r) * 1.7 + Vector3(-w.z, 0, w.x) * 0.55 * sin(G.world.clock * 1.9)).normalized(); way = way.slerp(w, 1.0 - exp(-7.0 * dt)).normalized(); v = lerpf(6.3, 3.6, clampf((L - 2.0) / 7.0, 0.0, 1.0)) * (0.28 if puff > 0.0 else 1.0)
		elif _turn < 0.0: _turn = randf_range(1.5, 3.4); way = Vector3(c.x - p.x + randf_range(-r, r), 0, c.y - p.z + randf_range(-r, r)).normalized()
		elif _turn > 1.2: v = 1.3
		if v > 0.0:
			p += way * v * dt; var y := Props.top(p.x, p.z, p.y + 1.4)
			if y > p.y - 1.6 and G.world.normal(p.x, p.z).y > 0.72: p.y = y; n.hop_to(p, atan2(-way.x, -way.z)); n.m.set_shadow(p + Vector3(0, 0.02, 0), G.world.normal(p.x, p.z), 0.5)
			else: way = Vector3(c.x - p.x, 0, c.y - p.z).normalized()
			if Frost.on and fmod(G.world.clock, 0.24) < dt: Frost.on.mark(p, n.face, 0, 1.0 if fmod(G.world.clock, 0.48) < 0.24 else -1.0, Vector2(0.11, 0.15))
		if n.m.puppet: n.m.puppet.hopping = v
		if _sing < 0.0 and L < 34.0: _sing = randf_range(4.0, 6.5); Murmur.over(n, ["흥얼흥얼~ 눈이 오네~", "나는야 천 년 묵은~ 흥흥~", "못 잡지롱~", "에취! …흥얼~"].pick_random())

const PLOTS := [Vector2(-6, 158), Vector2(38, 172), Vector2(-30, 138)]
func mani(l: QuestLine) -> void:
	while l.i == 0 and q.line("main").i < 5: await sec(1.0)
	var pl: Places = G.main.places
	if l.i == 0: Npc.by["mani"].mark = "side"; await meet("mani"); await scene("mani", [["mani", "쉿! …들리나? 저기 눈밭에서 누가 콧노래를 부르고 있어.", "surprised"], ["hani", "콧노래요?", "surprised"], ["mani", "천 년 묵은 산삼은 다리가 돋아 밤마다 마실을 다닌다네. 동자삼이라고 하지. 평생 딱 한 번 봤는데… 저러다 뿌리가 얼어 죽게 생겼어!", "sorrow"],
		["eunbyeol", "산삼이 걸어 다녀?! 귀여워!", "joy", "clap"], ["hojin", "어르신, 작년에는 산삼이랑 바둑을 뒀다며.", "fun"], ["mani", "두 점 깔고 졌지! 여하튼 좀 데려다주게. 살살, 잔뿌리 하나 안 다치게!", "angry"]], ["eunbyeol", "hojin"]); l.next()
	while l.i >= 1 and l.i <= 3:
		var v: Vector2 = PLOTS[l.i - 1]; var n := pl.person("dongja", down(at(v.x, v.y)), randf() * TAU); n.hop_to(n.global_position, 0.0); n.mark = ""; n.reach = 2.5; n.label = "덥석!"; var r := Root.new(); pl.add_child(r); r.n = n; r.c = v; var g := "콧노래를 부르는 동자삼을 붙잡자  (%d / 3)" % (l.i - 1); l.to(g, n.global_position); var box := [false]; q.waiting["dongja"] = func(): box[0] = true
		if l.i == 1: G.hud.hint([["act", "살금살금 다가가 붙잡으세요. 동자삼은 눈 더미 가까이에서 방향을 바꿀 때 느려집니다."], ["dash", "회피로 단숨에 따라붙을 수도 있습니다."]], "act", 24.0)
		while not box[0]: await frame(); l.at = n.global_position
		r.queue_free(); G.hero.model.play("pickup", 0.1, 1.4, -1.0, true); Sfx.play("pick", n.global_position); Fx.motes(n.global_position + Vector3(0, 0.5, 0), Color("fff0b0"), 5, 1.0, 0.1, 1.4, -0.4)
		if l.i < 3: Murmur.over(n, ["으악! …에취!", "또 너야?! 히히, 미끌!"][l.i - 1]); await wait(1.3); for i in 3: Fx.motes(n.global_position + Vector3(0, 0.3 * i, 0), Color(0.95, 0.97, 1.0, 0.9), 3, 1.2, 0.4, 1.4, 0.2, "motes", false)
		if l.i < 3: Sfx.play("dodge", n.global_position, 0.0, 1.5); pl.dismiss("dongja")
		l.next()
	if l.i == 4:
		pl.dismiss("dongja"); l.to("동자삼을 어인마니에게 데려가자", P("mani")); await meet("mani"); var o := P("mani"); var y := Y("mani"); pl.person("dongja", down(o + Vector3(-sin(y), 0, -cos(y)) * 1.2), y); await scene("mani", [
			["dongja", "…나 끓일 거야? 국? 아니면 술?", "sorrow"], ["mani", "…", ""], ["mani", "내 할아버지의 할아버지가 그러셨네. 산이 주는 것만 받고, 산이 아끼는 것은 돌려주라고.", "smile"], ["mani", "자네, 눈이 그칠 때까지만 우리 집 화분에서 지내게. 물은 미지근하게, 볕은 아침에만.", ""],
			["dongja", "진짜? 노래해도 돼?", "joy", "cheer"], ["mani", "코만 골지 말게.", "fun"], ["hojin", "…팔면 산 하나 값인데.", "surprised"], ["mani", "산 하나 값이니까 산에 두는 걸세.", "joy"], ["dongja", "이거 줄게. 간질간질해서 떨어진 잔뿌리야. 씹으면 힘세져!", "joy"]], ["+dongja", "hojin", "eunbyeol"])
		G.st.vigor = G.st.get("vigor", 0) + 1; G.hero.heal(9999.0, true); G.hud.toast("동자삼의 잔뿌리", "온몸이 후끈하다  ·  체력 +6%", "earth", 4.5); G.main.gain_exp(260); l.end()
	if q.line("mani").done: _pot()
func _pot() -> void:
	## it sings by the old man's door
	var o := P("mani"); var y := Y("mani"); var p := down(o + Vector3(cos(y), 0, -sin(y)) * 1.5); G.main.places.person("dongja", p, y)

const FISH := 6
func gudeul(l: QuestLine) -> void:
	while l.i == 0 and q.line("main").i < 9: await sec(1.0)
	if l.i == 0: Npc.by["gudeul"].mark = "side"; await meet("gudeul"); await scene("gudeul", [["gudeul", "석 달 내내 시래기만 먹였더니 애들 볼이 홀쭉해졌어. 거울못 얼음 밑에 빙어가 바글바글하다는데, 이 늙은이 무릎으로는 못 나가겠고.", "sorrow"], ["hani", "저희가 낚아 올게요!", "joy"], ["yeoul", "그냥 들어가서 잡으면 안 돼?", ""], ["gudeul", "얼어 죽는다, 이것아.", "angry"],
		["hojin", "얼음낚시는 먼저 움직이는 쪽이 지는 거다.", ""], ["danhwi", "…너 낚시할 때만 말이 많아지는구나.", "fun"]], ["yeoul", "hojin", "danhwi"]); G.st.flags.l3_fish0 = int(G.st.flags.get("l3_fish", 0)); l.next()
	while l.i == 1:
		var n: int = int(G.st.flags.get("l3_fish", 0)) - int(G.st.flags.get("l3_fish0", 0)); if n >= FISH: await wait(2.2); l.next(); break
		var g := "거울못의 얼음 구멍에서 빙어를 낚자  (%d / %d)" % [n, FISH]; var b: IceHole = null; var e := G.hero.global_position
		for i in Item.all: if i is IceHole and (b == null or i.global_position.distance_to(e) < b.global_position.distance_to(e)): b = i
		if b and (l.goal != g or l.at.distance_to(b.global_position) > 1.0): l.to(g, b.global_position)
		await sec(0.4)
	if l.i == 2: l.to("구들할멈에게 빙어를 가져가자", P("gudeul")); await meet("gudeul"); await scene("gudeul", [["gudeul", "아이고, 은빛이 반짝반짝하네! 다온아, 상 놔라!", "joy", "clap"], ["daon", "와아! 나 머리부터 먹을 거야!", "joy", "cheer"], ["eunbyeol", "나는 꼬리부터!", "joy"], ["gudeul", "반죽은 얇게, 기름은 세게, 입은 크게! 자, 뜨거울 때 먹어라. 떨어지면 언제든 오고.", "smile"], ["danhwi", "…뜨거운 건 내가 전문인데. 앗, 뜨거!", "surprised"]], ["+daon", "eunbyeol", "danhwi"] if Npc.by.has("daon") else ["eunbyeol", "danhwi"]); G.st.food += 15; G.st.flags.l3_fried = true; G.hud.feed("food", "빙어튀김 15개", Color("ffdf9e")); G.main.gain_exp(220); l.end()

func daon(l: QuestLine) -> void:
	while l.i == 0 and q.line("main").i < 17: await sec(1.0)
	if l.i == 0: Npc.by["daon"].mark = "side"; await meet("daon"); await scene("daon", [["daon", "언니! 내 썰매 길 알아? 마을 뒤 언덕에서 호수까지, 한 번도 안 넘어지고 가면 진짜 호랑이야!", "joy", "cheer"], ["hani", "진짜 호랑이가 되면 뭐가 좋은데?", "fun"], ["daon", "안 추워! 호랑이는 눈밭에서도 맨발이잖아!", "joy"], ["hojin", "…맞는 말이다.", "smile"], ["daon", "언니가 진짜 호랑이가 되면, 내가 상 줄게!", "joy"]], ["hojin"]); l.next()
	if l.i == 1:
		var s := at(-52, 140); l.to("마을 뒤 언덕에서 다온이의 눈썰매 길을 완주하자", s); G.hud.hint([["act", "출발 깃발에서 경주를 시작하면 연썰매에 올라탑니다. 몸을 기울여 고리를 지나세요."]], "", 20.0)
		while not G.st.races.has("l3_hill"): await sec(0.4)
		await sec(2.0); l.next()
	if l.i == 2: l.to("다온이에게 자랑하러 가자", P("daon")); await meet("daon"); await scene("daon", [["daon", "봤어! 다 봤어! 슈우웅 했어!", "joy", "cheer"], ["hani", "%d초 걸렸어! 다온이 기록은 몇 초야?" % int(G.st.races.get("l3_hill", 20.0)), "joy"], ["daon", "나는 백 초! 백이 제일 큰 수니까 내가 이겼어!", "joy"], ["hani", "우와, 그건 못 이기겠다.", "fun"], ["hojin", "나는 천 초다.", ""], ["daon", "아저씨 반칙!!", "angry"],
		["daon", "이건 진짜 호랑이한테 주는 상이야. 까동이 털이랑 엄마 털실로 떴어. 이번엔 코 세 개밖에 안 빠졌어!", "joy"]], ["hojin"]); G.st.flags.l3_gloves = true; G.hud.toast("호랑이 장갑", "모두가 추위를 절반만 탄다", "mend", 4.5); G.main.gain_exp(220); l.end()

func soebi(l: QuestLine) -> void:
	while l.i == 0 and q.line("main").i < 22: await sec(1.0)
	if l.i == 0: Npc.by["soebi"].mark = "side"; await meet("soebi"); await scene("soebi", [["soebi", "너희, 화차 쏘는 솜씨가 영 들쭉날쭉하더라. 불화살이 아깝잖아.", ""], ["danhwi", "맞기만 하면 됐지.", "fun"], ["soebi", "눈덩이 놈들이 해만 지면 성문 앞에 모인다. 저놈들로 연습해. 스무 마리, 셀 수 있지?", "fun"], ["eunbyeol", "하나, 둘, 셋, 많이!", "joy"], ["soebi", "…옆에서 세어 줄 사람 붙이고.", ""]], ["danhwi", "eunbyeol"]); l.next()
	while l.i == 1:
		var c := at(-135.0, -104.0); l.to("산성 마당에서 화차 연습을 시작하자", c); await reach(c, 13.0, 8.0); await calm(); var ok := await _practice(l, c)
		if ok: l.next()
		else: G.hud.toast("시간이 다 됐다", "마당 밖으로 나갔다 오면 다시 시작한다", "fire", 3.6); while G.hero.global_position.distance_to(c) < 20.0: await sec(0.3)
	if l.i == 2: l.to("쇠비에게 돌아가자", P("soebi")); await meet("soebi"); await scene("soebi", [["soebi", "하! 마지막 한 발은 나보다 나았다. 인정.", "joy", "clap"], ["soebi", "무기 이리 줘 봐. 산성 쇠는 눈 속에서 식혀야 제맛이거든. 치이익— 들려? 얼음이 우는 소리야.", "smile"], ["hani", "날에 서리꽃이 피었어요!", "surprised"], ["soebi", "더 벼리고 싶으면 언제든 와. 공짜는 아니지만.", "fun"]]); G.st.forge = clampi(G.st.get("forge", 0) + 1, 3, 12); G.hud.toast("무기를 벼렸다", "모든 동료의 공격력이 올랐다", "forge"); G.main.gain_exp(260); l.end()

func _practice(l: QuestLine, c: Vector3) -> bool:
	## twenty lumps of snow in a hundred seconds
	_fort(); G.main.calm = 0.0; var n := [0]; var t := 100.0; var out_ := []; var f := func(k: String, d: Variant): if k == "kill" and d is String and d == "snowball": n[0] += 1
	G.note.connect(f); G.hud.hint([["act", "화차 뒤에서 심지에 불을 붙이면 부채꼴로 스물여섯 발이 날아갑니다."]], "act", 14.0); var g := spot("gate"); var gone := false
	while n[0] < 20 and t > 0.0 and not gone:
		await frame()
		if G.paused: continue
		t -= get_process_delta_time(); G.hud.timer(t, "눈덩이 %d / 20" % mini(n[0], 20)); gone = G.hero.global_position.distance_to(c) > 45.0; out_ = out_.filter(func(x): return is_instance_valid(x) and x.alive())
		if l.goal != "눈덩이를 불화살로 쓸어버리자  (%d / 20)" % mini(n[0], 20): l.to("눈덩이를 불화살로 쓸어버리자  (%d / 20)" % mini(n[0], 20), c)
		if out_.size() < 4: var a := randf_range(-0.6, 0.6); var p := g.lerp(c, 0.35) + Vector3(cos(a), 0, sin(a)) * randf_range(-5.0, 5.0); out_.append_array(band_up([["snowball", 4], ["snowball", 4], ["snowball", 4]], down(p, 3.0), 2.6, 18))
	G.note.disconnect(f); G.hud.timer(-1.0, ""); for x in out_: if is_instance_valid(x) and x.alive(): x.remove()
	if n[0] >= 20: Sfx.jingle("clear"); await sec(1.0)
	return n[0] >= 20

# ------------------------------------------------------------------ 평소의 말
const SMALL := {
	gudeul = [["구들장은 사람 마음 같아서, 식는 건 하룻밤인데 데우는 건 사흘이야.", "누가 밖에서 부르거든 일단 밥부터 먹고 생각해라.", "밤마다 산이 한숨을 쉬어. 너도 들었니?"], ["산군님 방석을 하나 더 짜고 있단다. 이불 열 채가 들어가더구나!", "아랫목은 언제나 비워 둔다. 누가 올지 모르니까.", "어젯밤엔 산이 코를 골더라. 아주 시원하게!"]],
	daon = [["어흥! 무서웠지?", "눈사람 이름은 호돌이야. 코가 자꾸 없어져. 까동이가 먹어.", "엄마는 망치를 이렇게 들어! 이렇게!"], ["산군 할아버지 수염 잡아 봤다! 하나도 안 화냈어!", "엄마가 나 번쩍 들어 줬어! 구름까지!", "장갑 또 떴어! 이번엔 손가락이 여섯 개야!"]],
	soebi = [["문은 등으로 막는 게 아니야. 눈으로 막는 거지.", "그 장갑, 아직 품에 있어. 코가 여섯 군데 빠졌더라."], ["내일은 다온이한테 망치 쥐는 법을 가르칠 거야. 작은 걸로.", "불침번? 이제 범이 서 주잖아."]],
	mukeon = [["(합장한다.)", "(눈 위에 쓴다. '듣는 것도 말이다.')", "(종을 가리키고, 귀에 손을 댄다.)"], ["…바람이, 곱구나.", "(눈이 녹은 땅에 쓴다. '종이 웃었다.')", "…차 한 잔, 하겠는가."]],
	mani = [["심봤다! …아니, 도라지네.", "우리 애들 셋이 푸른틈 쪽으로 간 지 한 달이야. 산이 잘 데리고 있겠지…", "산삼은 말이야, 먼저 인사를 해야 나오는 법일세."], ["세 놈이 잠에서 깨더니 밥을 열 그릇씩 먹어! 살림 거덜 나겠어, 허허!", "눈 녹은 자리에서 산나물이 쑥쑥 올라온다네."]],
	makdong = [["…"], ["꿈에서 어머니가 자꾸 부르시더라고요. 깨 보니 진짜 어머니가 등짝을 때리고 계셨습니다.", "이제 산에서 누가 이름을 부르면 일단 노래부터 합니다. 노래는 못 훔치더라고요.", "한 달을 잤는데도 아침잠은 그대로네요."]],
	solne = [["…"], ["얼음 속이 무섭지만은 않았어요. 누가 밖에서 밤새 지켜보는 것 같았거든요. …커다랗고 노란 눈이요.", "열매 좀 드릴까요? 눈 녹은 자리마다 빨갛게 익었어요.", "막동이 코 고는 소리에 얼음이 먼저 깨질 줄 알았다니까요."]],
	dongja = [["흥얼흥얼~", "물은 미지근하게! 볕은 아침에만!"], ["흥얼흥얼~ 봄이 왔네~", "나 싹 났어! 여기, 머리 꼭대기!"]],
	kkadong = [["깍.", "깍깍. (모자를 고쳐 쓴다.)", "까악! (느림보라고 하는 것 같다.)"], ["깍깍깍! (기분이 좋아 보인다.)", "깍. (새 목도리를 자랑한다.)"]],
	hojin = [["…볼일 없으면 불 쬐어라."], ["…볼일 없으면 불 쬐어라."]],
	sobyeol = [["…"], ["구들할멈이 오늘도 밥을 세 그릇이나 주었다. …남기면 혼난다.", "새벽에 샛별을 보았느냐. 어제보다 조금 더 웃고 있더군.", "다온이 장갑을 떠 주었다. 손가락이 일곱 개다. …소중히 쓰겠다.", "왕이 할 일을 물었더니, 산군이 눈이나 쓸라고 하더군. 그래서 쓸고 있다."]]}
