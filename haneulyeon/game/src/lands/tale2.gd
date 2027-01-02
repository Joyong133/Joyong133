extends Story
## 2장 영등섬: the sea boils, the mountain cannot breathe, and somebody has sat down on its mouth.

func list() -> Array:
	return [["main", "끓는 바다", main],
		["samchun", "걸어 다니는 도롱이", samchun, true], ["seokdol", "식은 불씨 셋", seokdol, true], ["deogi", "상군의 진주", deogi, true], ["mongdol", "몽돌이의 숨바꼭질", mongdol, true]]

func bar(k: String) -> String:
	## why a shrine cannot be lit yet
	var i := q.line("main").i
	match k:
		"sea": return "" if i >= 5 else "바다가 내준 진주 셋이 있어야 길이 열린다"
		"wood": return "" if i >= 11 else "그슨새가 숲을 차지하고 있다"
		"field": return "" if i >= 14 else "하르방 셋이 모두 산을 바라봐야 한다"
		"pillar": return "" if i >= 18 else "돌장군이 바위 위를 지키고 있다"
		"fire": return "" if i >= 21 else "불돌이 솟대를 에워싸고 있다"
	return ""

func trade() -> Dictionary: return {bobusang = _shop, seokdol = _smith.bind("seokdol", 2), deogi = _pearls, samchun = _baker.bind("samchun"), yeonhwa = _star.bind("yeonhwa")}
func small() -> Dictionary: return SMALL

func Y(k: String) -> float: return deg_to_rad(G.world.marks.npc[k][3] + 180.0)
func C() -> Vector3: var a: Array = G.world.marks.spot.crater; return Vector3(a[0], a[1], a[2])
const YARD := Vector3(-93.0, 17.4, 36.5)          # where the stone child waits in the village
const EDGE := Vector2(-117.0, 126.0)              # the corner of the canola field

func _people(i: int) -> void:
	## who is where, so that a saved game finds everybody in the right place
	var pl: Places = G.main.places
	if i <= 1 and not has("yeoul"): pl.person("yeoul", P("yeoul"), Y("yeoul"))
	if i <= 6: pl.person("halmang", P("halmang"), Y("halmang"))
	pl.person("yeonhwa", P("yeonhwa"), Y("yeonhwa"))
	if i in [10, 11]: pl.person("mongdol", P("mongdol"), Y("mongdol"))
	elif i == 12: pl.person("mongdol", at(EDGE.x, EDGE.y), deg_to_rad(40.0))
	elif i in [13, 14]: pl.person("mongdol", at(-126.2, 134.8), deg_to_rad(40.0))
	elif i >= 15 and i <= 21 or i >= 26: pl.person("mongdol", YARD, deg_to_rad(65.0))
	elif i in [22, 23]: pl.person("mongdol", at(-45.5, -107.5), deg_to_rad(-70.0))
	if i >= 24 and i < 26: G.land.crater(1)          # the fire has sunk, the floor is free

# ------------------------------------------------------------------ 1막 - 7막
func main(l: QuestLine) -> void:
	var pl: Places = G.main.places; const CRABS := [["crab", 4], ["crab", 4], ["crab", 3]]; _people(l.i)
	if l.i == 0:
		l.ko = "1막  끓는 바다"; l.to("영등섬에 닿는다"); await _arrive(); l.next()
	if l.i == 1:
		var c := at(-57, 61); l.ko = "1막  끓는 바다"; l.to("유채밭을 지나 물마을 바닷가로 가자", c); await reach(c, 62.0, 60.0); var crabs := band_up(CRABS, at(-53, 63), 2.6); G.main.calm = 600.0
		await reach(c, 15.0, 12.0); await calm(); await scene("yeoul", [
			["yeoul", "이 껍데기들이! 마을 쪽으로는 한 발짝도 못 가!", "angry"], ["hani", "저기요! 괜찮으세요?", "surprised"],
			["yeoul", "괜찮아 보여? 그러면 거들든가! 앞은 바위보다 단단하니까 집게를 휘두르고 난 다음을 노려!", "angry"]])
		join("yeoul"); l.next(); G.main.calm = 0.0; l.to("바닷가로 올라온 갑옷게를 물리치자", at(-53, 63))
		G.hud.hint([["atk", "갑옷게는 앞에서 온 공격을 막습니다. 집게를 휘두른 뒤나 등 뒤가 빈틈입니다."], ["wheel", "여울의 물숨은 모래 밑을 헤엄쳐 적의 뒤로 나옵니다."]], "", 34.0); await fight(CRABS, at(-53, 63), 2.6, 0, crabs); G.hud.hint_done(); await sec(1.2); l.next()
	if l.i == 2:          # the game was saved in the middle of the fight
		join("yeoul"); l.ko = "1막  끓는 바다"; l.to("바닷가로 올라온 갑옷게를 물리치자", at(-53, 63)); await reach(at(-53, 63), 30.0, 20.0); await fight(CRABS, at(-53, 63), 2.6); await sec(1.2); l.next()
	if l.i == 3:
		l.ko = "1막  끓는 바다"; l.to("상군 할망과 이야기하자", P("deogi")); await meet("deogi"); await scene("deogi", [
			["deogi", "아이고, 여울아! 다친 디 어시냐? …이 손님들은 또 누게고?", "surprised"], ["yeoul", "몰라. 근데 칼은 좀 쓰더라. 갑옷게를 홀랑홀랑 뒤집던데?", "fun"],
			["hani", "하늘연섬에서 온 연지기 하늬예요. 여기도… 바람이 끊겼나요?", "sorrow"], ["deogi", "끊겼주. 영등할망이 안 오신 지 석 달이라. 할망 바람이 바당을 식혀 주는디, 바람이 없으니 바당이 솥단지가 돼 부렀어.", "sorrow"],
			["mujin", "바당이라 함은 바다를 이르는 말이구려. 그럼 저 게들도 뜨거운 물을 못 견디고 올라온 것이오?", "surprised"], ["deogi", "게메. 저것들도 살젠 허는 거주. 미워할 것도 못 돼.", "sorrow"],
			["yeoul", "할망, 해녀바위 솟대 말이야. 거기 불이 꺼지고부터 이렇게 됐잖아.", ""], ["hani", "솟대라면 저희가 살릴 수 있어요! 하늘연섬에서도 그렇게 바람을 되찾았거든요.", "joy"],
			["deogi", "연지기 손이면 불은 붙주. 헌디 바당 솟대는 빈손으로 가면 안 돼. 바당이 내준 진주 셋을 올려사 길이 열려.", ""], ["yeoul", "물질할 때가 왔네! 숨 참는 법은 내가 가르쳐 줄게. 따라와, 뭍것들!", "joy", "cheer"]], ["yeoul", "mujin"]); l.next()
	if l.i == 4:
		l.ko = "2막  숨비소리"; await _three_pearls(l); l.next()
	if l.i == 5:
		l.ko = "2막  숨비소리"; l.to("테우를 타고 해녀바위로 건너가 솟대에 불을 밝히자", S("sea")); G.hud.hint([["act", "물마을 바닷가에 묶인 테우를 타면 해녀바위까지 데려다줍니다."]], "act", 20.0); await lit("sea"); await sec(4.0); await calm(); await _aside("yeoul", [
			["yeoul", "…식었다. 발끝이 안 뜨거워. 바다가 다시 숨을 쉬어!", "surprised"], ["hani", "다행이에요! 그런데… 산은 그대로예요. 불이 더 높아진 것 같지 않아요?", "sorrow"], ["danhwi", "바다로 빠지던 열이 갈 데를 잃은 거야. 솥뚜껑을 누르고 불만 때는 꼴이지.", "angry"],
			["yeoul", "동백숲에 심방 연화 언니가 있어. 영등할망을 모시는 사람이니까 뭔가 알 거야.", ""], ["mujin", "심방이라면, 이 섬에서 무당을 이르는 말이겠구려.", "fun"], ["eunbyeol", "어? 저기 바닷가에 할머니 한 분이 앉아 계셔. 엄청 지쳐 보여.", "sorrow"]]); l.next()
	if l.i == 6:
		l.ko = "2막  숨비소리"; l.to("바닷가에 앉은 낯선 할망에게 가 보자", P("halmang")); await meet("halmang"); G.main.talk.dark = func(): pl.dismiss("halmang")
		await scene("halmang", [
			["halmang", "젊은이들. 미안하지만 먹을 것이 있거든 조금 나눠 주겠나. 며칠을 걷기만 했더니 다리가 풀리는구나.", "sorrow"], ["yeoul", "처음 보는 할망인데? 이 섬 사람이라면 내가 다 아는데.", "surprised"],
			["hani", "여기요, 약과예요. 급하게 드시면 목메니까 천천히요.", "smile"], ["halmang", "달구나. …다들 제 집에 불이 붙은 판이라, 나를 보고도 못 보고 지나가더구나. 탓하는 게 아니란다.", "smile"],
			["hani", "할머니는 어디로 가시는 길이세요?", ""], ["halmang", "잃어버린 것을 찾고 있단다. 아주 가볍고, 아주 긴 것인데… 누가 싹둑 잘라 가 버렸지 뭐냐.", "sorrow"],
			["eunbyeol", "긴 거? 국수?", "surprised"], ["halmang", "호호, 국수보다는 조금 길지. 고맙다, 얘들아. 바람은 주는 손을 기억하는 법이란다.", "joy"]], ["yeoul", "eunbyeol"])
		G.st.food = maxi(G.st.food - 1, 0); G.hud.feed("food", "할망께 약과 하나를 드렸다", Color("ffdf9e")); await sec(0.6); await _aside("yeoul", [["yeoul", "…어? 방금까지 여기 앉아 계셨는데.", "surprised"], ["eunbyeol", "발자국도 없어! 모래밭인데!", "surprised"], ["hani", "잃어버린 것, 꼭 찾으셨으면 좋겠다…", "sorrow"]]); l.next()
	if l.i == 7:
		l.ko = "3막  동백숲의 이슬"; l.to("동백숲의 영등당에서 심방을 만나자", P("yeonhwa")); await meet("yeonhwa"); await scene("yeonhwa", [
			["yeonhwa", "걸음을 늦추세요. 꽃을 밟으면 숲이 놀랍니다.", ""], ["yeoul", "연화 언니! 살아 있었네. 마을에 안 내려와서 다들 걱정했잖아.", "joy"], ["yeonhwa", "내려갈 수가 없었어. 바람이 끊긴 날 동백이 한꺼번에 떨어졌고… 꽃이 진 자리마다 그슨새가 일어섰거든.", "sorrow"],
			["hani", "그슨새가 뭐예요?", "surprised"], ["yeonhwa", "버려진 도롱이에 깃드는 귀신이에요. 아이 우는 소리로 사람을 홀려 숲속으로 데려가지요.", ""], ["yeonhwa", "제상에 떨어진 동백 다섯 송이를 올리면 물러갈 텐데, 제가 자리를 비우면 당집의 금줄이 끊어집니다.", "sorrow"],
			["eunbyeol", "꽃 줍기? 내가 제일 많이 주울 거야!", "joy", "cheer"], ["hani", "다섯 송이죠? 금방 다녀올게요.", "smile"]], ["yeoul", "eunbyeol"]); l.next()
	if l.i == 8: l.ko = "3막  동백숲의 이슬"; await _gather(l, "fallen", 5, "l2_dongbaek", "떨어진 동백꽃을 모으자"); l.next()
	if l.i == 9:
		var c := at(-189, -97); l.ko = "3막  동백숲의 이슬"; l.to("영등당 제상에 동백꽃을 올리자", P("yeonhwa")); await meet("yeonhwa"); await scene("yeonhwa", [
			["yeonhwa", "곱네요. 동백은 두 번 핀답니다. 나무에서 한 번, 땅에서 한 번.", "smile"], ["아이 목소리", "흐앙… 저리 가! 난 맛없어! 난 돌이란 말이야!"], ["yeoul", "그슨새가 또 아이 흉내를 내네. 속지 마.", "angry"],
			["hani", "아니에요, 이번엔 진짜예요! 도롱이 속에 누가 있어요!", "surprised"], ["yeonhwa", "옵니다. 등을 보이지 마세요!", "angry"]], ["yeoul"])
		G.main.calm = 0.0; l.to("영등당을 에워싼 그슨새를 쫓아내자", c); G.hud.hint([["atk", "그슨새가 몸을 낮추면 젖은 짚을 뿌립니다. 불 기운에 약하게 타오릅니다."], ["dash", "빙글 돌며 덮칠 때는 옆으로 피하세요."]], "", 28.0)
		await fight([["straw", 0], ["straw", 0], ["straw", 0]], c, 4.0); await fight([["straw", 0], ["straw", 4], ["straw", 0], ["straw", 4]], c, 5.0); G.hud.hint_done(); await sec(1.4); pl.person("mongdol", P("mongdol"), Y("mongdol")); l.next()
	if l.i == 10:
		l.ko = "3막  동백숲의 이슬"; l.to("도롱이 속에서 나온 아이를 달래 주자", P("mongdol")); await meet("mongdol"); await scene("mongdol", [
			["mongdol", "…갔어? 진짜로 다 갔어?", "sorrow"], ["eunbyeol", "꺄! 돌이 말을 해! 너무 귀여워!", "joy", "clap"], ["mongdol", "그냥 돌 아니야! 몽돌이야! 산을 지키는 큰하르방 손주라고!", "angry"],
			["yeonhwa", "큰하르방이라면 섬의 돌하르방 가운데 으뜸이신 분. 손주가 있었군요.", "surprised"], ["mongdol", "하르방이 바람 끊긴 날 산에 올라갔어. 금방 다녀온다고 했는데… 백 밤이나 잤는데도 안 와.", "sorrow"],
			["hani", "백 밤을… 혼자 기다린 거야?", "sorrow"], ["mongdol", "나 안 울었어! 돌은 안 울어! 이건… 이슬이야.", "sorrow"], ["yeoul", "그래, 이슬 맞네. 이리 와. 누나가 닦아 줄게.", "smile"],
			["mongdol", "유채밭에 하르방 친구들이 있어. 산이랑 이야기할 줄 아는데, 다들 잠들어서 대답을 안 해. 같이 깨워 줄래?", ""], ["hani", "물론이지! 이 숲 솟대만 살려 놓고 바로 가자.", "joy"]], ["yeoul", "eunbyeol"]); l.next()
	if l.i == 11:
		l.ko = "3막  동백숲의 이슬"; l.to("동백숲 솟대에 불을 밝히자", S("wood")); await lit("wood"); await sec(4.0); await calm(); pl.person("mongdol", at(EDGE.x, EDGE.y), deg_to_rad(40.0)); l.next()
	if l.i == 12:
		var c := at(-134, 138); l.ko = "4막  눈 감은 하르방"; l.to("유채벌에서 몽돌이를 만나자", at(EDGE.x, EDGE.y)); await meet("mongdol"); await scene("mongdol", [
			["mongdol", "누나! 저기 봐! 멧돼지들이 하르방한테 박치기하고 있어! 하지 마! 아프단 말이야!", "angry"], ["danhwi", "돌이 아플 리가… 아니다. 됐어. 내가 쫓아 줄게.", "fun"]], ["danhwi"])
		G.main.calm = 0.0; l.to("하르방을 들이받는 멧돼지를 쫓아내자", c); await fight([["boar", 2], ["boar", 3], ["boar", 2]], c, 4.5); await sec(1.2); l.next()
	if l.i == 13: l.ko = "4막  눈 감은 하르방"; await _turn_them(l); l.next()
	_awake(l.i >= 14)
	if l.i == 14:
		l.ko = "4막  눈 감은 하르방"; l.to("유채벌 솟대에 불을 밝히자", S("field")); await lit("field"); await sec(4.0); await calm(); pl.person("mongdol", YARD, deg_to_rad(65.0)); l.next()
	if l.i == 15:
		l.ko = "5막  기둥 바위의 은실"; l.to("돌챙이 석돌에게 산으로 가는 길을 묻자", P("seokdol")); await meet("seokdol"); await scene("seokdol", [
			["seokdol", "큰하르방이 산에 앉았다고? 어쩐지! 며칠 전부터 정을 대면 돌이 먼저 떨더라니!", "surprised"], ["mongdol", "석돌 아저씨! 산에는 어떻게 올라가?", ""],
			["seokdol", "분화구까지 오르는 바람길은 솟대 다섯이 다 살아야 열려. 남은 건 둘. 기둥 바위 솟대, 그리고 산 중턱 솟대!", ""], ["seokdol", "헌데 동쪽 길이 끊겼어. 내가 삼 년 걸려 놓은 다리를 용암이 날름 집어삼켰다고! 삼 년을!", "angry"],
			["yeoul", "용암도 식으면 돌이잖아. 물 기운을 끼얹으면 잠깐은 건널 수 있을 거야.", ""], ["seolha", "화살 하나에 한 걸음. 충분해.", "smile"],
			["seokdol", "금방 다시 녹으니까 올라섰으면 뒤도 보지 말고 뛰어! 다리 값은… 무사히 돌아오면 외상으로 해 주지!", "joy"]], ["mongdol", "yeoul", "seolha"]); l.next()
	if l.i == 16:
		var c := at(58, -25); l.ko = "5막  기둥 바위의 은실"; l.to("끊어진 다리에서 용암을 식혀 건너자", c)
		while G.hero.global_position.distance_to(c) > 12.0 and not _east(): await sec(0.2)
		if not _east(): G.hud.hint([["skill", "여울의 물숨은 누르고 있으면 더 멀리 헤엄칩니다. 지나간 자리의 용암은 잠깐 돌로 굳습니다."], ["atk", "설하의 화살처럼 물 기운이 닿은 곳도 굳습니다. 발판은 금방 부서지니 서두르세요."]], "", 40.0)
		while not _east(): await sec(0.2)
		G.hud.hint_done(); await calm(); l.next()
	if l.i == 17:
		var c := S("pillar") + Vector3(-5.5, 0, 2.0); l.ko = "5막  기둥 바위의 은실"; l.to("주상절리 꼭대기로 오르자", S("pillar")); await reach(S("pillar"), 19.0, 6.0); G.main.calm = 0.0; l.to("솟대를 차지한 돌장군을 깨우자", c); await fight([["general", 3], ["crab", 3], ["crab", 3]], c, 3.4); await sec(1.4); l.next()
	if l.i == 18: l.ko = "5막  기둥 바위의 은실"; l.to("주상절리 솟대에 불을 밝히자", S("pillar")); await lit("pillar"); await sec(4.0); await calm(); l.next()
	if l.i == 19: l.ko = "5막  기둥 바위의 은실"; await _thread(); l.next()
	if l.i == 20:
		var c := at(-43, -107); l.ko = "6막  숨 막힌 산"; l.to("용암골 위, 산 중턱의 솟대로 오르자", S("fire")); G.hud.hint([["jump", "용암골 어귀의 증기 기둥을 타면 산 중턱까지 단숨에 오릅니다."], ["menu", "지도에서 불 밝힌 솟대로 바로 갈 수 있습니다."]], "", 24.0)
		await reach(S("fire"), 22.0, 9.0); G.main.calm = 0.0; l.to("솟대를 에워싼 불돌을 식히자", c); G.hud.hint([["skill", "불돌은 물 기운으로 식히면 터지지 않습니다. 세게 치면 친 쪽으로 굴러갑니다."]], "skill", 24.0); await fight([["buldol", 1], ["mask", 1], ["buldol", 1], ["mask", 1], ["buldol", 1]], c, 4.6); G.hud.hint_done(); await sec(1.4); l.next()
	if l.i == 21: l.ko = "6막  숨 막힌 산"; l.to("불머리오름 솟대에 마지막 불을 밝히자", S("fire")); await lit("fire"); await sec(4.2); await calm(); pl.person("mongdol", at(-45.5, -107.5), deg_to_rad(-70.0)); l.next()
	if l.i == 22:
		l.ko = "6막  숨 막힌 산"; l.to("솟대까지 따라온 몽돌이와 이야기하자", at(-45.5, -107.5)); await meet("mongdol"); await scene("mongdol", [
			["mongdol", "하르방 소리가 들려. …끙끙 앓고 있어.", "sorrow"], ["yeoul", "넌 여기서 기다려. 위는 너무 뜨거워.", ""], ["mongdol", "싫어! 난 돌이라 안 타! 백 밤이나 기다렸으니까 이제 안 기다릴 거야!", "angry"],
			["danhwi", "…데려가자. 기다리는 쪽이 더 뜨거울 때도 있어.", ""], ["hani", "대신 내 손 꼭 잡아. 약속이야.", "smile"], ["mongdol", "응, 약속! …근데 누나 손 되게 말랑하다.", "fun"]], ["yeoul", "danhwi"]); l.next()
	if l.i == 23:
		pl.gate.show_on(true); l.ko = "7막  불 먹은 하르방"; l.to("솟대 옆에 솟은 큰 증기 기둥을 타고 분화구로 넘어가자", pl.gate.global_position); G.hud.toast("분화구로 가는 길이 열렸다", "솟대 옆에 큰 증기 기둥이 솟았다", "wind", 5.0)
		await reach(C() + Vector3(0, 20, 0), 35.0, 34.0); await _before_boss(); l.next()
	if l.i == 24:
		pl.gate.show_on(true); l.ko = "7막  불 먹은 하르방"; l.to("큰하르방이 삼킨 불을 끄자", C())
		if G.hero.global_position.distance_to(C()) > 30.0: await reach(C(), 27.0, 12.0)
		await _boss(); l.next()
	if l.i == 25: l.to("큰하르방과 이야기하자"); await _ending(); l.next()
	if l.i >= 26: l.ko = "끝  바람은 숨에서 태어난다"; G.st.flags.l2_ended = true; pl.gate.show_on(true); _after(); l.end()

func _east() -> bool:
	## over the stream of fire, by whatever way
	var p := G.hero.global_position; return p.x > 72.0 and p.x < 230.0 and p.z < 76.0 and G.hero.state != Hero.SWIM

# ------------------------------------------------------------------ 1막
func _arrive() -> void:
	_busy = true; G.paused = true; G.rig.cover(1.0); await sec(0.3)
	for t: String in ["남쪽 바다 끝에, 바다를 품은 섬이 있다.", "해마다 꽃샘바람이 불 무렵이면 영등할망이 찾아와 물결을 빗고,\n해녀들은 그 바람을 타고 물에 들었다.", "그런데 올해는, 할망이 오지 않았다."]: await G.main.caption(t, 3.8)
	var tk: Talk = G.main.talk; await pier(10.2); var c := C() + Vector3(0, 40, 0); var e := tk.eye + Vector3(0.0, 1.1, 0.0)
	await G.rig.fade(1.0, 0.3); G.rig.stand(e, c); await G.rig.fade(0.0, 0.5); G.rig.shake = 0.3; Sfx.play("quake"); await sec(3.4); await G.rig.fade(1.0, 0.3); G.rig.stand(tk.eye, tk.mid - Vector3(0, 0.16, 0)); tk._place(); await G.rig.fade(0.0, 0.3)
	await tk.say([
		["maru", "영등섬이다! 원래는 귤꽃 냄새가 먼저 마중 나오는 섬인데… 콜록! 이건 유황 냄새잖아.", "sorrow"], ["danhwi", "저 산이군. 타는 게 아니야. …토하고 있어.", ""], ["eunbyeol", "바다도 이상해! 뽀글뽀글 끓어! 떡도 삶겠다!", "surprised"],
		["seolha", "물고기들이 바위틈에서 나오질 않아. 숨이 막힌 거야.", "sorrow"], ["hani", "바람이 없어요. 여기도… 끊긴 거예요.", "sorrow"], ["mujin", "먼저 마을부터 찾읍시다. 유채밭 너머로 지붕 낮은 마을이 보이는구려.", ""],
		["maru", "난 배를 지키고 있을게. 이 열기에 돛이 익어 버리기 전에 부탁해, 연지기!", "fun", "greet"]])
	var s: Array = G.world.marks.spawn; var p := at(s[0], s[2]); await G.rig.fade(1.0, 0.5); await tk.close(false); G.hero.teleport(p, deg_to_rad(s[3] + 180.0)); G.rig.snap_to(p, G.hero.face); _busy = false; await G.rig.fade(0.0, 0.5); G.hud.toast("2장  영등섬", "1막  끓는 바다", "", 4.5)

func _three_pearls(l: QuestLine) -> void:
	G.hud.hint([["act", "바다에 뜬 주황빛 테왁까지 헤엄쳐 가면 물질할 수 있습니다."], ["wheel", "여울은 헤엄이 빠르고 물에서 지치지 않습니다."]], "", 36.0)
	while G.st.pearls.size() < 3:
		var g := "테왁이 뜬 자리에서 진주를 건지자  (%d / 3)" % G.st.pearls.size(); var b: Dive = null; var e := G.hero.global_position
		for d: Dive in G.main.places.dives: if not d.id in G.st.pearls and (b == null or d.global_position.distance_to(e) < b.global_position.distance_to(e)): b = d
		if b and (l.goal != g or l.at.distance_to(b.global_position) > 1.0): l.to(g, b.global_position)
		await sec(0.4)
	G.hud.hint_done(); await sec(1.5)
	while G.hero.state == Hero.BUSY or G.paused: await sec(0.1)
	l.to("뭍으로 올라가 숨을 돌리자", at(-47, 58)); await calm(); await _aside("yeoul", [
		["hani", "푸하! 여울 님, 방금 그 소리는 뭐예요? 휘파람 같기도 하고, 새소리 같기도 하고.", "surprised"], ["yeoul", "숨비소리. 물속에서 참았던 숨을 한꺼번에 내쉬는 소리야. 호오이, 하고.", "smile"],
		["yeoul", "할망이 그랬어. 저 소리가 들리면 다들 살아 있는 거라고. 그래서 해녀들은 숨소리로 서로를 세.", ""], ["seolha", "…좋은 소리야. 돌아왔다고 알리는 소리.", "smile"],
		["yeoul", "진주도 셋 모였으니 바위로 가자. 바닷가에 테우가 있어. 뗏목이라고 얕보지 마, 나보다 나이가 많으니까.", "fun"]])

func _gather(l: QuestLine, what: String, n: int, flag: String, text: String) -> void:
	## so many of a kind, wherever they grow
	var c := [int(G.st.flags.get(flag, 0))]; var f := func(k: String, d: Variant): if k == "pick" and d is String and d == what: c[0] += 1
	G.note.connect(f)
	while c[0] < n:
		G.st.flags[flag] = c[0]; var g := "%s  (%d / %d)" % [text, c[0], n]; var b: Pick = null; var e := G.hero.global_position
		for p: Pick in G.main.places.picks: if p.what == what and p.again <= 0.0 and (b == null or p.global_position.distance_to(e) < b.global_position.distance_to(e)): b = p
		if b and (l.goal != g or l.at.distance_to(b.global_position) > 1.0): l.to(g, b.global_position)
		await sec(0.4)
	G.note.disconnect(f); G.st.flags[flag] = n; await sec(0.6)

# ------------------------------------------------------------------ 4막
var _hb: Array[Turner] = []
func _grandfathers(off: Array) -> void:
	if _hb.size(): return
	for i in 3: var t := Turner.new(); G.main.places.add_child(t); t.setup(G.world.moving["hb%d" % i], C(), off[i]); _hb.append(t)
	_hb[1].mate = _hb[2]; _hb[1].label = "손잡은 하르방 돌리기"

func _awake(yes: bool) -> void:
	if yes: _grandfathers([0, 0, 0]); for t in _hb: t.on = false

func _turn_them(l: QuestLine) -> void:
	var pl: Places = G.main.places; var n: Npc = Npc.by["mongdol"]; var o := at(-126.2, 134.8)
	if n.global_position.distance_to(o) > 2.0:
		l.to("몽돌이를 따라가자", o); await calm(); await lead(n, [Vector2(-121.5, 130.5), Vector2(-126.2, 134.8)], l); n = pl.person("mongdol", o, deg_to_rad(40.0))
	l.to("몽돌이와 이야기하자", o); await meet("mongdol"); await scene("mongdol", [
		["mongdol", "이것 봐. 다들 딴 데를 보고 있어. 원래는 셋이서 하르방이 있는 산을 바라봤는데.", "sorrow"], ["mujin", "바라볼 곳을 잃으니 눈도 감은 게로군. 산 쪽으로 돌려 세우면 되겠소.", ""],
		["mongdol", "조심해! 손잡은 하르방은 옆 친구랑 같이 돌아가니까!", ""]], ["mujin"])
	_grandfathers([3, 2, 4]); G.hud.hint([["act", "하르방 셋이 모두 불머리오름을 바라보게 돌리세요. 바로 보면 눈에 빛이 돌아옵니다."]], "act", 40.0)
	while true:
		var w: Turner = null; var c := 0; var e := G.hero.global_position
		for t in _hb:
			if t.right(): c += 1
		for t in [_hb[0], _hb[1], _hb[2]]:
			if not t.right() and (w == null or (w != _hb[1] and t.position.distance_to(e) < w.position.distance_to(e))): w = t
		if c == 3 and not _hb.any(func(t): return t._busy): break
		var g := "하르방이 모두 산을 바라보게 하자  (%d / 3)" % c
		if w and (l.goal != g or l.at != w.position): l.to(g, w.position)
		await sec(0.2)
	G.hud.hint_done(); _awake(true); var s := S("field"); Sfx.jingle("light"); G.rig.shake = 0.3
	for t in _hb: Fx.ring(t.position + Vector3(0, 0.1, 0), Color("aef2ff"), 4.0, 1.0); Fx.motes(t.position + Vector3(0, 2.3, 0), Color("aef2ff"), 5, 1.4, 0.14, 2.4, -0.4)
	Fx.ring(s + Vector3(0, 0.1, 0), G.ELEM[2].col, 11.0, 1.4); await sec(2.2); await calm(); _busy = true; var tk: Talk = G.main.talk; var g0 := _hb[0].position; var d := C() - g0; d.y = 0; d = d.normalized(); var s_ := Vector3(-d.z, 0, d.x)
	await tk.arrange({hani = [g0 + d * 1.90 - s_ * 0.45, g0], mongdol = [g0 + d * 1.55 + s_ * 0.80, g0 + s_ * 0.5], yeoul = [g0 + d * 1.60 - s_ * 1.60, g0], mujin = [g0 + d * 2.60 - s_ * 1.90, g0]}, g0 + d * 3.7 + s_ * 2.3 + Vector3(0, 1.62, 0), g0 + d * 0.7 - s_ * 0.3 + Vector3(0, 1.55, 0))
	tk.mouths["하르방들"] = func(x: float): for k in _hb: k.speak(x)
	await tk.say([
		["하르방들", "…눈이 돌아오는구나. 산이 보인다."], ["mongdol", "하르방! 우리 하르방은? 산에서 뭐 해? 왜 안 와?", "surprised"], ["하르방들", "큰하르방은 불의 입을 막고 앉았다. 바람이 끊긴 산은 숨을 못 쉰다. 숨을 못 쉬는 산은… 터진다."],
		["하르방들", "그 불을 제 몸으로 삼키며 백 밤을 버텼다. 이제는 제 이름도 잊었을 게다."], ["hani", "산 아래 사람들이 다치지 않게… 혼자 막고 있었던 거예요.", "sorrow"], ["mongdol", "…바보 하르방. 나한테 말이라도 하고 가지.", "sorrow"],
		["yeoul", "데리러 가자, 몽돌아. 백 밤이면 충분히 기다렸어.", ""]])
	await tk.close(); _busy = false

# ------------------------------------------------------------------ 5막
func _thread() -> void:
	## what hangs between the pillars, and who left it there
	var p := S("pillar") + Vector3(0, 2.0, 0); var g := Fx.glow(1.1, Color("e8f0ff"), 1.0); G.main.places.add_child(g); g.global_position = p + Vector3(-4.2, 0.0, 3.4); await _aside("seolha", [
		["seolha", "기둥 사이에 뭔가 걸려 있어. …은실이야. 하늘나루에서 본 것과 같아.", "surprised"], ["mujin", "끝이 반듯하오. 하늘연섬의 바람을 벤 바로 그 가위라는 말이구려.", ""], ["yeoul", "바람을 잘랐다고? 누가? 뭐 하러 그런 짓을 해!", "angry"]])
	g.queue_free(); G.paused = true; Sfx.music("still", 0.6); Sfx.play("glint"); await sec(0.9); G.paused = false; await _aside("eunbyeol", [
		["???", "…잇지 마라."], ["hani", "누구세요?!", "surprised"], ["???", "바람이 이어지면 아침이 다시 운다. …섬 몇 개쯤, 싼값이지."], ["eunbyeol", "저기 바위 끝에 하얀 사람이… 어? 없어졌어. 방금까지 진짜 있었는데!", "surprised"],
		["danhwi", "발자국이 남았어. …돌이 새까맣게 탔잖아.", "surprised"], ["hani", "아침이 운다는 게 무슨 말일까요…", "sorrow"], ["yeoul", "지금은 산이 먼저야. 가자. 큰하르방이 더는 못 버텨.", "angry"]]); Sfx.music("", 1.0)

# ------------------------------------------------------------------ 7막
func _party(hp: Vector3, r: Vector3, back: Vector3, look_at_: Vector3) -> void:
	## the companions around the hero
	var tk: Talk = G.main.talk; var i := 0
	for n: String in G.st.party:
		if n == "hani": continue
		tk.add(n, hp + r * [-1.15, 1.25, -2.25, 2.35, -3.3][mini(i, 4)] + back * [0.35, 0.45, 0.95, 1.0, 0.5][mini(i, 4)], look_at_); i += 1

func _leave() -> void:
	## everybody off the stage, under the closed curtain
	var tk: Talk = G.main.talk
	for n in tk._extra: n.queue_free()
	tk._extra.clear(); tk.cast.clear(); tk.mouths.clear()

func _before_boss() -> void:
	_busy = true; var tk: Talk = G.main.talk; var h := G.hero; var c := C(); var pl: Places = G.main.places
	while not h.alive(): await sec(0.1)
	G.paused = true; await G.rig.fade(1.0, 0.3); tk.open = true; h.model.visible = false; h.kite.visible = false; G.world.set_hour(18.1); G.rig.stand(Vector3(c.x + 3.0, 103.5, c.z + 41.0), c + Vector3(0, 4.0, -8.0)); Sfx.music("still", 1.0); await G.rig.fade(0.0, 0.5)
	var m: Node3D = G.world.moving.magma; var y := m.position.y; var tw := create_tween(); tw.tween_property(m, "position:y", y - 5.2, 4.4).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT); Sfx.play("quake"); Sfx.play("lava", c); G.rumble("both", 0.6, 1.2)
	for i in 20: G.rig.shake = 0.22; Fx.motes(c + Vector3(randf_range(-18, 18), 3.5 - 0.2 * i, randf_range(-18, 18)), Color("ff8a3c"), 0, 1.2, 0.2, 4.0, -1.5); await sec(0.22)
	await G.rig.fade(1.0, 0.4); G.land.crater(1); m.position.y = y; h.model.visible = true
	if h.cur != "hani": h.swap("hani", true)
	var hp := c + Vector3(0, 0, 2.6); h.teleport(hp, 0.0); h.model.play("idle", 0.0); h._shadow(); tk.cast = {hani = h.model}; var b: Harubang = Foe.spawn("harubang", 1, maxi(14, G.st.lvl), c, 0.0); b.hold = true; G.main.scene_foe = b; _party(hp, Vector3.RIGHT, Vector3.BACK, b.o)
	var kid := pl.person("mongdol", hp + Vector3(0.72, 0, -0.95), 0.0); kid.held = true; kid.want = 0.0; kid.face = 0.0; kid.m.play("idle"); tk.cast.mongdol = kid.m; tk.mouths["큰하르방"] = func(s: float): b.say = s
	tk.eye = hp + Vector3(1.5, 2.15, 4.3); tk.mid = b.o + Vector3(0, 7.5, 0); G.rig.stand(tk.eye, tk.mid); tk._place(); await G.rig.fade(0.0, 0.3); Sfx.music("boss2", 0.8)
	while b.phase == Harubang.COME: await frame()
	await tk.say([
		["mujin", "저것이 큰하르방… 온몸이 숯불이 되었구려.", "surprised"], ["mongdol", "하르방! 나야, 몽돌이! 데리러 왔어!", "joy"], ["큰하르방", "…뜨겁다… 오지 마라… 오면… 탄다…"], ["mongdol", "하르방… 나 몰라?", "sorrow"],
		["큰하르방", "이 불은… 못 내보낸다… 아래에… 아이들이… 잔다…!"]])
	await G.rig.fade(1.0, 0.25); tk.eye = hp + Vector3(1.1, 1.55, -3.1); tk.mid = hp + Vector3(-0.1, 1.32, 0.2); G.rig.stand(tk.eye, tk.mid - Vector3(0, 0.16, 0)); tk._place(); await G.rig.fade(0.0, 0.25)
	await tk.say([
		["hani", "잊어버린 게 아니에요. 다 잊고도, 그거 하나만 붙들고 있는 거예요.", "sorrow"], ["yeoul", "혼자 다 삼키려니까 그렇지! 바보같이!", "angry"], ["danhwi", "그럼 나눠 들면 돼. 저 불, 내려놓게 만들자!", "angry"]])
	await G.rig.fade(1.0, 0.25); pl.dismiss("mongdol"); G.main.scene_foe = null; b.hold = false; b.say = 0.0; b._go2(Harubang.WAIT); G.main.boss = b; await tk.close(false); G.rig.snap_to(h.global_position, 0.0); _busy = false; await G.rig.fade(0.0, 0.3)

func _boss() -> void:
	var c := C()
	while true:
		G.land.crater(1); G.hero.revive_all(); Sfx.music("boss2"); var b: Harubang = G.main.boss if is_instance_valid(G.main.boss) else Foe.spawn("harubang", 1, maxi(14, G.st.lvl), c, 0.0); var won := [false]; G.main.boss = b; b.done = func(): won[0] = true          # he has risen already when the talk was just over
		G.hud.boss_show(b, "불 먹은 큰하르방"); G.hud.hint([["atk", "바닥을 내리친 손이 멈춰 있을 때 손등을 치세요. 물 기운이 잘 듣습니다."], ["jump", "바닥을 쓸거나 불고리가 번져 오면 뛰어넘으세요."], ["dash", "지쳐서 턱을 괴면 얼굴이 빈틈입니다."]], "", 30.0)
		var lost := false
		while not won[0]:
			if G.hero.global_position.distance_to(c) > 62.0: lost = true; break
			await sec(0.1)
		if not lost: return
		b.remove(); G.main.boss = null; G.hud.boss.visible = false; Sfx.music(""); await reach(c, 27.0, 12.0)

func _ending() -> void:
	_busy = true; var tk: Talk = G.main.talk; var h := G.hero; var c := C(); var pl: Places = G.main.places; G.land.crater(1)
	while not h.alive(): await sec(0.2)
	Sfx.music("still", 2.5); await sec(2.6); G.paused = true; await G.rig.fade(1.0, 0.5); tk.open = true; G.world.set_hour(18.6); var b: Harubang = G.main.boss as Harubang
	if b == null or not is_instance_valid(b): b = Foe.spawn("harubang", 1, 14, c, 0.0)
	b.near = 1.0; b.lap = c + Vector3(1.9, 1.15, -5.4); b.still(); G.main.scene_foe = b
	if h.cur != "hani": h.swap("hani", true)
	var hp := c + Vector3(-0.2, 0, -3.1); h.teleport(hp, 0.0); h.model.play("idle", 0.0); h._shadow(); tk.cast = {hani = h.model}; _party(hp + Vector3(-0.3, 0, 0.3), Vector3.RIGHT, Vector3.BACK, b.o + Vector3(0, 4, 0)); tk.mouths["큰하르방"] = func(s: float): b.say = s
	var kid := pl.person("mongdol", b.seat(), PI); kid.held = true; kid.perch = 0.0; kid.hop_to(b.seat(), PI); tk.cast.mongdol = kid.m; tk.eye = c + Vector3(4.6, 1.75, -1.2); tk.mid = c + Vector3(0.1, 2.0, -5.0); G.rig.stand(tk.eye, tk.mid); tk._place(); await G.rig.fade(0.0, 0.8)
	await tk.say([
		["큰하르방", "…시원하구나. 누가… 내 이마를 짚었느냐."], ["mongdol", "나! 하르방, 나 몽돌이!", "joy"], ["큰하르방", "몽돌아. …금방 간다고 했는데, 늦었구나."], ["mongdol", "백 밤이나 늦었어! 바보 하르방! 바보!", "sorrow"],
		["큰하르방", "허허. 혼나도 싸다. 헌데 아직 일어날 수가 없구나. 내가 비키면 산이 막힌 숨을 터뜨린다. …바람이 와야 해."], ["hani", "영등할망의 바람이요? 하지만 할망은 석 달째 안 오셨다고…", "sorrow"], ["낯선 목소리", "여기 있단다."]])
	await G.rig.fade(1.0, 0.3); var gm := pl.person("halmang", c + Vector3(-1.5, 0, 0.9), 0.0); gm.held = true; var to := hp - gm.global_position; gm.want = atan2(-to.x, -to.z); gm.face = gm.want; tk.cast.halmang = gm.m; h.face = atan2(to.x, to.z); h.model.rotation.y = h.face
	for n: String in tk.cast:
		if n in G.st.party and n != "hani": var a: CharModel = tk.cast[n]; var f := gm.global_position - a.global_position; a.rotation.y = atan2(-f.x, -f.z)
	tk.eye = c + Vector3(1.9, 1.62, 1.1); tk.mid = c + Vector3(-1.0, 1.38, -1.3); G.rig.stand(tk.eye, tk.mid - Vector3(0, 0.1, 0)); tk._place(); await G.rig.fade(0.0, 0.4)
	await tk.say([
		["yeoul", "바닷가의 그 할망?! 여기까지 어떻게 올라왔어!", "surprised"], ["halmang", "얻어먹은 값은 해야지. …그런데 보다시피 빈손이란다. 내 바람은 누가 잘라 갔거든.", "smile"], ["mujin", "그럼 그대가… 영등할망이시란 말이오?", "surprised"],
		["halmang", "치맛자락에 바람이 없으면, 나도 그저 떠도는 늙은이지.", "sorrow"], ["yeoul", "…저 때문이에요? 바람 끊기기 전날 밤, 제가 빌었어요. 바람을 타고 이 섬을 떠나고 싶다고. 다들 두고, 나만…", "sorrow"],
		["halmang", "얘야. 바람은 떠나려는 아이를 벌하지 않아. 바람은 원래, 떠나는 아이들의 것이란다.", "smile"]])
	tk._want = 0.0
	for i in 5: Sfx.play("sumbi", h.global_position + Vector3(randf_range(-9, 9), -2, 14), -3.0, [1.0, 1.12, 0.92, 1.2, 1.05][i]); await sec(0.55)
	await tk.say([["seolha", "…들려? 아래에서.", "surprised"], ["yeoul", "숨비소리야. 한 사람이 아니야. 할망도, 삼춘들도… 마을 사람 전부가 불고 있어!", "surprised"], ["멀리서 덕이 할망", "바람이 없으면— 우리가 불민 되주—! 호오이—!"], ["hani", "숨도 바람이에요! 우리도 같이 불어요, 모두!", "joy", "cheer"]])
	tk._want = 0.0; Sfx.music("ascend", 1.0); Sfx.play("charge", c)
	for n: String in tk.cast:
		if n in G.st.party: var a: CharModel = tk.cast[n]; a.play("burst" if n == "hani" else "levitate", 0.3, 0.7); var k: Color = G.ELEM[Roster.WHO[n].el].col; Fx.swap(a.global_position, k); Fx.motes(a.global_position + Vector3(0, 1.4, 0), k, 5, 2.4, 0.14, 2.0, -1.4); await sec(0.3)
	var w := Wind.new(); pl.add_child(w); w.setup(c - Vector3(0, 1, 0), 120.0, 0.0, 13.0); w.on = false
	for i in 8: var a := i * TAU / 8.0; Fx.motes(c + Vector3(cos(a) * 9.0, 0.6, sin(a) * 9.0), Color(0.92, 1.0, 0.98), 5, 2.6, 0.18, 7.0, -4.5); Fx.leaves(c + Vector3(cos(a) * 5.0, 1.0, sin(a) * 5.0), Color("ff9ab8"), 2.4); Sfx.play("whoosh", c); await sec(0.16)
	Fx.blast(gm.global_position + Vector3(0, 1, 0), Color("e8fff6"), 3.4); Fx.light(gm.global_position + Vector3(0, 1.5, 0), Color("e8fff6"), 16.0, 2.0); var gp := gm.global_position; var gy := gm.face; await G.rig.fade(1.0, 0.35, Color(1, 1, 1)); pl.dismiss("halmang"); tk.cast.erase("halmang"); var gd := pl.person("yeongdeung", gp, gy); gd.held = true; gd.m.play("levitate", 0.0, 0.5); tk.cast.yeongdeung = gd.m; await G.rig.fade(0.0, 0.7, Color(1, 1, 1))
	await tk.say([["yeongdeung", "그래, 잊고 있었구나. 바람은 하늘에서 내려오는 것이 아니라… 너희 숨에서 태어난다는 걸.", "joy"]])
	tk._want = 0.0; Sfx.jingle("pearl"); gd.m.play("burst", 0.3, 0.8); G.rig.shake = 0.5; pl.plume.want = 0.0
	for i in 6: Fx.ring(c + Vector3(0, 0.3 + i * 0.5, 0), Color("d8fff2"), 24.0, 1.6); Fx.motes(c + Vector3(0, 1.0, -6.0), Color(0.95, 1.0, 1.0), 3, 2.2, 0.5, 12.0, -6.0, "up", false); Sfx.play("steam", c); await sec(0.34)
	await G.rig.fade(1.0, 1.4, Color(1, 1, 1)); await _mirror(tk, b, kid, gd, w); await _feast(tk); await _farewell(tk)
	_people(26); _after(); G.st.flags.l2_ended = true; await tk.close(false); G.paused = true; Sfx.music("", 1.2); await G.main.curtain("2장  영등섬", "끝  ·  바람은 숨에서 태어난다", 5.0); _busy = false; G.paused = false; h.teleport(at(-97, 52), PI * 0.1); G.rig.release(h.face); await G.rig.fade(0.0, 1.2)
	G.hud.toast("영등섬에 바람이 돌아왔다", "부탁을 들어주거나, 마루의 배로 다른 섬에 갈 수 있다", "sail", 6.0)

func _mirror(tk: Talk, b: Harubang, kid: Npc, gd: Npc, w: Wind) -> void:
	## morning: the fire has become a lake that holds the sky
	var c := C(); var h := G.hero; w.queue_free(); G.land.crater(2); G.main.places.plume.hide(); G.world.set_hour(7.6); var hp := c + Vector3(-0.2, 0, -3.1); h.teleport(hp, 0.0); h.model.play("idle", 0.0)
	for n: String in tk.cast:
		var a: CharModel = tk.cast[n]
		if n in G.st.party: a.play("idle_arms" if n == "danhwi" else "idle", 0.0); if n != "hani": var f := b.o - a.global_position; a.rotation.y = atan2(-f.x, -f.z)
	gd.go(c + Vector3(-3.4, 0, -4.6), -PI * 0.42); gd.held = true; gd.m.play("idle", 0.0); tk.eye = c + Vector3(4.6, 1.75, -0.6); tk.mid = c + Vector3(-0.3, 2.2, -5.4); G.rig.stand(c + Vector3(12.0, 4.5, 13.0), c + Vector3(-1.0, 4.2, -10.0)); Sfx.music("cradle", 1.0); await G.rig.fade(0.0, 1.8, Color(1, 1, 1)); await sec(3.6)
	await G.rig.fade(1.0, 0.4); G.rig.stand(tk.eye, tk.mid); tk._place(); await G.rig.fade(0.0, 0.4)
	await tk.say([
		["큰하르방", "…하늘이 보이는구나. 얼마 만이냐."], ["mongdol", "하르방, 이제 집에 가자!", "joy", "cheer"], ["큰하르방", "내 집은 여기다. 이 못에 비친 하늘이 참 곱구나. 대신 매일 놀러 오너라."], ["mongdol", "매일 올 거야! 하루에 백 번 올 거야!", "joy"],
		["hani", "하르방 어르신. 바람을 자른 사람을 보셨어요?", ""], ["큰하르방", "보았지. 흰옷을 입은 젊은 왕이었다. 손에 은가위를 들고 있더구나. 그런데 말이다…"], ["큰하르방", "울고 있었단다. 제 손이 베인 것처럼."],
		["yeongdeung", "…그 아이가, 아직도 그러고 있구나.", "sorrow"], ["hani", "아는 분이세요?", "surprised"], ["yeongdeung", "지금은 가거라. 북쪽 바람이 떨고 있어. 세 바람이 다시 하나로 이어지거든, 그때 그 아이 이야기를 해 주마.", ""]])
	await G.rig.fade(1.0, 0.6); G.main.scene_foe = null; b.remove(); G.main.boss = null; _leave(); G.main.places.dismiss("yeongdeung"); G.main.places.dismiss("mongdol")

func _feast(tk: Talk) -> void:
	## the same evening in the village
	G.world.set_hour(20.4); var pl: Places = G.main.places; Sfx.music("port", 1.0); var o := Vector3(-96.5, 17.4, 47.5); pl.person("mongdol", o, 0.0)
	var on := func(x: float, z: float) -> Vector3: var p := o + Vector3(x, 0, z); p.y = Props.top(p.x, p.z, o.y + 0.5); return p
	var e: Vector3 = on.call(0.0, 3.6) + Vector3(0, 1.58, 0); var l := {hani = [on.call(0.55, 0.45), on.call(-0.9, 1.3)], yeoul = [on.call(-0.35, 0.05), on.call(-0.9, 1.5)], deogi = [on.call(-1.22, 0.62), on.call(0.6, 1.4)], seokdol = [on.call(-2.30, -0.15), on.call(0.4, 1.6)], samchun = [on.call(1.55, -0.10), on.call(-0.6, 1.5)], mongdol = [on.call(0.30, -0.95), on.call(0.0, 2.5)], yeonhwa = [on.call(-1.25, -1.05), on.call(0.2, 2.0)],
		eunbyeol = [on.call(1.45, 0.95), on.call(-0.6, 1.3)], danhwi = [on.call(2.45, 0.35), on.call(-0.4, 1.4)], seolha = [on.call(2.20, -0.95), on.call(-0.4, 1.2)], mujin = [on.call(-3.0, 0.75), on.call(0.5, 1.5)]}
	for n: String in l.keys(): if Roster.WHO.has(n) and not has(n): l.erase(n)
	await tk.arrange(l, e, on.call(-0.1, 0.2) + Vector3(0, 1.34, 0), false); G.rig.stand(o + Vector3(13.0, 3.4, 15.0), o + Vector3(-3, 4.6, -4)); await G.rig.fade(0.0, 1.0); await sec(3.2); await G.rig.fade(1.0, 0.4); G.rig.stand(tk.eye, tk.mid - Vector3(0, 0.16, 0)); tk._place(); await G.rig.fade(0.0, 0.4)
	await tk.say([
		["deogi", "다들 폭삭 속았수다! …뭍 말로는 '정말 애 많이 썼다'는 뜻이주.", "joy", "clap"], ["eunbyeol", "속았다는 줄 알고 깜짝 놀랐어!", "fun"], ["seokdol", "자, 잔치다! 다리도 다시 놓을 거야! 이번엔 이 년이면 된다!", "joy"], ["samchun", "귤도 실어 가라게! 배가 가라앉을 만큼 담아 줄 거난!", "joy"],
		["deogi", "여울아. 짐은 쌌느냐.", "smile"], ["yeoul", "…할망. 나 안 가도 돼. 여기 바당도 아직 손이 많이 가고…", "sorrow"], ["deogi", "바당은 어디 안 간다. 물때는 너 없이도 와. 가서 딴 바당도 보고, 숨비소리로 잘 있다고나 전하라.", "smile"],
		["yeoul", "…응. 다녀올게, 할망. 꼭 다녀올게.", "sorrow"], ["mongdol", "누나, 이거. 내가 제일 아끼는 조약돌이야. 백 밤 자기 전에 와야 돼!", "sorrow"], ["yeoul", "열 밤마다 소식 보낼게. 하늬가 연지기잖아.", "joy"], ["hani", "맡겨 주세요!", "joy", "cheer"]])
	await G.rig.fade(1.0, 0.7); await tk.close(false); G.rig.cover(1.0); G.paused = true; tk.open = true

func _farewell(tk: Talk) -> void:
	Sfx.music("still", 1.0); await G.main.curtain("다음 날 아침, 영등나루", "", 2.6); await pier(8.6)
	await tk.say([
		["maru", "이야, 돛이 빵빵해졌네! 바람 냄새에 귤꽃이 섞였어!", "joy"], ["maru", "그런데 소식 들었어? 북쪽 흰뫼에는 눈이 온대. 한여름인데, 석 달째 그치질 않는다나.", "sorrow"], ["mujin", "바람이 끊기니 여긴 불이 막히고, 그곳엔 추위가 막힌 모양이구려.", ""],
		["yeoul", "눈? 진짜 눈? 나 한 번도 못 봤어! 먹어도 돼?", "surprised"], ["danhwi", "먹지 마.", ""], ["hani", "거기에도 누군가 혼자 버티고 있을 거예요. 이번엔 백 밤이 되기 전에 가요.", "angry"], ["maru", "좋아! 다들 옷 단단히 챙겨. 떠날 준비가 되면 말만 하라고!", "joy", "cheer"]])
	await G.rig.fade(1.0, 0.8)

func settled() -> void: _people(26); _after(); _awake(true)

func _after() -> void:
	## the old man sits by his lake, the child comes to see him every day
	var c := C(); G.land.crater(2)
	if G.foes.any(func(f): return f is Harubang): return
	var b: Harubang = Foe.spawn("harubang", 1, 14, c, 0.0); b.near = 0.35; b.lap = c + Vector3(3.2, 1.0, -6.6); b.still(); b.rest = true
	var s := StaticBody3D.new(); var cs := CollisionShape3D.new(); var cy := CylinderShape3D.new(); cy.radius = 4.6; cy.height = 12.0; cs.shape = cy; s.add_child(cs); G.main.places.add_child(s); s.global_position = b.o + Vector3(0, 4.0, 0)

# ------------------------------------------------------------------ 섬사람들의 부탁
func samchun(l: QuestLine) -> void:
	while l.i == 0 and q.line("main").i < 6: await sec(1.0)
	if l.i == 0: Npc.by["samchun"].mark = "side"; await meet("samchun"); await scene("samchun", [["samchun", "하이고, 마침 잘 왔다게! 귤이 다 익었는디, 밭에 도롱이가 혼자 돌아다녀서 딸 수가 있어야주!", "sorrow"], ["hani", "도롱이가… 혼자요? 혹시 그슨새 아니에요?", "surprised"],
		["samchun", "작년에 잃어버린 내 도롱이라! 주인도 몰라보고 덤비는 게 더 괘씸해!", "angry"], ["yeoul", "삼춘, 그러게 비 오는 날 밭에 벗어 두지 말랬잖아.", "fun"], ["hani", "하하, 저희가 타일러 볼게요.", "joy"]]); l.next()
	if l.i == 1: var c := at(-138, -14); l.to("귤밭을 돌아다니는 도롱이를 혼내 주자", c); await reach(c, 26.0, 14.0); G.main.calm = 0.0; await fight([["straw", 0], ["straw", 2], ["straw", 0]], c, 4.0); await sec(1.0); l.next()
	if l.i == 2: await _gather(l, "tangerine", 5, "l2_gyul", "잘 익은 귤을 따자"); l.next()
	if l.i == 3: l.to("삼춘에게 귤을 가져다주자", P("samchun")); await meet("samchun"); await scene("samchun", [["samchun", "아이고, 밭이 조용허다! 귤도 이만큼이나! 손이 야무지네이.", "joy", "clap"], ["samchun", "자, 귤정과 쪄 놨져. 새콤헌 게 힘이 불끈 날 거라. 떨어지면 언제든 오라!", "smile"], ["eunbyeol", "하나 더! 아니, 두 개 더!", "joy"]]); G.st.food += 12; G.st.flags.l2_gyul_done = true; G.hud.feed("food", "귤정과 12개", Color("ffdf9e")); G.main.gain_exp(160); l.end()

func seokdol(l: QuestLine) -> void:
	while l.i == 0 and q.line("main").i < 16: await sec(1.0)
	if l.i == 0: Npc.by["seokdol"].mark = "side"; await meet("seokdol"); await scene("seokdol", [["seokdol", "어이, 연지기! 화로 불이 영 시원찮아서 숫돌이 안 먹어. 불돌 속에 든 불씨 셋이면 딱인데!", ""], ["hani", "불돌이라면… 쫓아와서 펑 터지는 그거요?", "surprised"],
		["seokdol", "그래, 그거! 터지면 불씨도 날아가니까 먼저 물로 식히고, 그다음에 쾅! 알겠지? 물, 그다음 쾅!", "joy"], ["yeoul", "식히는 건 나한테 맡겨.", "smile"]]); l.next()
	if l.i == 1:
		var c := at(36, -24); var n := [int(G.st.flags.get("l2_ember", 0))]; var f := func(k: String, _d: Variant): if k == "ember": n[0] += 1; G.hud.feed("fire", "식은 불씨  %d / 3" % mini(n[0], 3), Color("ffb070")); Sfx.play("pick")
		G.note.connect(f); var l_ := []
		while n[0] < 3:
			G.st.flags.l2_ember = n[0]; var g := "불돌을 물로 식힌 뒤 깨뜨리자  (%d / 3)" % n[0]
			if l.goal != g: l.to(g, c)
			if G.hero.global_position.distance_to(c) < 30.0 and not G.paused and not l_.any(func(x): return is_instance_valid(x) and x.alive()): G.main.calm = 0.0; l_ = band_up([["buldol", 1], ["buldol", 1], ["buldol", 1]], c, 5.0); await sec(2.5)
			await sec(0.4)
		G.note.disconnect(f); for x in l_: if is_instance_valid(x) and x.alive(): x.remove()
		await sec(1.0); l.next()
	if l.i == 2: l.to("석돌에게 식은 불씨를 가져가자", P("seokdol")); await meet("seokdol"); await scene("seokdol", [["seokdol", "이야, 얌전히 식었네! 이 정도면 화로가 삼 년은 가겠어!", "joy"], ["seokdol", "자, 너희 무기 이리 내. 현무암 숫돌로 물결무늬가 비칠 때까지 갈아 주지!", "joy"], ["hani", "와… 날에서 파도 소리가 나는 것 같아요.", "surprised"], ["seokdol", "더 갈고 싶으면 엽전만 들고 와! 하하하!", "joy"]]); G.st.forge = clampi(G.st.get("forge", 0) + 1, 2, 8); G.hud.toast("무기를 벼렸다", "모든 동료의 공격력이 올랐다", "forge"); G.main.gain_exp(160); l.end()

const PEARLS := [[5, "sumbi", "숨비 부적", "헤엄쳐도 기력이 줄지 않는다"], [10, "shellcord", "조개 갑옷끈", "받는 피해가 줄어든다"], [16, "dragonpearl", "용궁 진주", "터뜨리기 기운이 더 빨리 찬다"]]
func deogi(l: QuestLine) -> void:
	while l.i == 0 and (q.line("main").i < 6 or G.st.pearls.size() < 5): await sec(1.0)
	if l.i == 0: l.to("모은 진주를 상군 할망께 보여 드리자", P("deogi")); Npc.by["deogi"].mark = "side"; await meet("deogi"); await scene("deogi", [["deogi", "아이고, 진주가 이만큼이나! 숨이 길어졌구나이.", "surprised"], ["deogi", "진주는 바당이 준 말이라. 이 할망이 그 말을 엮어 주크라. 다섯이면 부적, 열이면 갑옷끈. 열여섯을 다 모으면… 그건 그때 보여 주주.", "smile"], ["yeoul", "할망이 진주 엮어 주는 거, 나도 상군 시험 붙고 처음 봤어.", "joy"]]); l.next(); l.end()

func _pearls() -> void:
	var tk: Talk = G.main.talk; var n: int = G.st.pearls.size()
	if not q.line("deogi").done: await tk.line("deogi", SMALL.deogi[1 if G.finished(G.land.id) else 0].pick_random(), "smile"); return
	for p: Array in PEARLS:
		if G.flag(p[1]): continue
		if n < p[0]: await tk.line("deogi", "진주가 %d개 모이면 다시 오라. 욕심내지 말고, 숨 남겨서 올라오는 거 잊지 말고이.  (지금 %d개)" % [p[0], n], "smile"); return
		await tk.line("deogi", "진주 %d개라… 자, 손 내밀어 보라. 할망이 엮은 거주." % p[0], "joy"); G.st.flags[p[1]] = true; Sfx.jingle("pearl"); G.hud.toast(p[2], p[3], "water", 4.0); Fx.motes(G.hero.chest(), Color("fff4e0"), 5, 1.4, 0.13, 1.5, -0.4); G.save()
	await tk.line("deogi", "바당이 너한테 헐 말은 다 했져. 이제 니가 상군이라, 상군!", "joy", "clap")

const HIDE := [["가장 큰 나무 뒤", Vector2(-116.6, 50.4), 0.0], ["해녀들이 불을 쬐는 돌담 안", Vector2(-62.8, 70.6), 0.0], ["하르방 옆의 하르방", Vector2(-141.6, 139.6), 0.0], ["배가 떠나는 곳", Vector2(-172.6, 187.6), 0.0], ["하늘이 담긴 못, 커다란 손바닥 위", Vector2(0, 0), 0.0]]
func mongdol(l: QuestLine) -> void:
	while l.i == 0 and not q.line("main").done: await sec(1.0)
	var pl: Places = G.main.places
	if l.i == 0: Npc.by["mongdol"].mark = "side"; await meet("mongdol"); await scene("mongdol", [["mongdol", "누나 누나! 숨바꼭질하자! 나 숨는 거 진짜 잘해!", "joy", "cheer"], ["hani", "좋아! 어디까지 숨을 건데?", "fun"], ["mongdol", "섬 전부! 근데 누가 가까이 오면 웃음이 나서… 큭큭 소리가 날지도 몰라.", "fun"],
		["yeoul", "백까지 세 줄게. 하나, 둘, …아흔아홉, 백!", "fun"], ["mongdol", "반칙이야아아!", "surprised"]]); l.next()
	while l.i >= 1 and l.i <= HIDE.size():
		var s: Array = HIDE[l.i - 1]; var v: Vector2 = s[1]; var p := Vector3(v.x, 0, v.y); var b: Harubang = null
		if v == Vector2.ZERO:
			for f: Foe in G.foes: if f is Harubang: b = f
			p = b.seat() if b else C()
		else: p.y = Props.top(v.x, v.y, G.world.height(v.x, v.y) + 1.4)
		pl.dismiss("mongdol"); var n := pl.person("mongdol", p, randf() * TAU); n.mark = ""; n.stone.visible = b == null; if b: n.hop_to(p, PI)
		var a := randf() * TAU; l.to("몽돌이를 찾자: %s  (%d / %d)" % [s[0], l.i - 1, HIDE.size()], p + Vector3(cos(a), 0, sin(a)) * (9.0 if b == null else 3.0)); var box := [false]; var t := 0.0; q.waiting["mongdol"] = func(): box[0] = true
		while not box[0]:
			await frame(); t -= get_process_delta_time()
			if t < 0.0 and not G.paused and G.hero.global_position.distance_to(p) < 24.0: t = randf_range(2.6, 4.5); for i in 3: get_tree().create_timer(i * 0.13).timeout.connect(func(): Sfx.play("voice", p + Vector3(0, 0.6, 0), -2.0, 1.9 + 0.1 * i)); n.m.play("clap", 0.2)
		var w: String = ["어떻게 알았어? 나무랑 똑같이 서 있었는데!", "불 쬐는 척하고 있었는데… 돌은 안 추우니까 들켰나?", "하르방 흉내 완벽했지? …안 완벽했어?", "배에 몰래 타려고 한 거 아니야! 진짜 아니야!", "여기가 제일 좋은 자리야. 하르방 손은 따뜻하거든."][l.i - 1]
		await scene("mongdol", [["mongdol", w, ["surprised", "fun", "surprised", "angry", "smile"][l.i - 1]], ["hani", ["큭큭 소리가 나던데?", "웃음소리가 돌담을 넘어왔어.", "하르방은 방글방글 안 웃거든.", "그럼 구경만 한 걸로 해 줄게.", "찾았다! 이걸로 전부야."][l.i - 1], "joy"]]); G.st.coin += 30; G.hud.feed("coin", "엽전 30냥", Color("ffd257")); l.next()
	pl.person("mongdol", YARD, deg_to_rad(65.0)); G.st.breath = G.st.get("breath", 0) + 1; G.hero.stam_max = Hero.breath(); G.st.flags.l2_pebble = true; G.hud.toast("몽돌이의 조약돌", "쥐고 있으면 숨이 길어진다  ·  기력 +12", "earth", 4.5); G.main.gain_exp(200); l.end()

# ------------------------------------------------------------------ 평소의 말
const SMALL := {
	deogi = [["혼저 옵서. 물 한 잔 들이키고 갑서.", "숨 욕심내면 안 된다. 물숨은 바당이 가져가는 숨이라.", "여울이가 겉은 저래도 속은 전복처럼 보드라와."], ["바당이 푸르다이. 오늘 물질은 다섯 번도 들겠져.", "숨비소리 들려시냐? 아이들이 다 돌아왔다는 소리라.", "바람 좋다! 우리가 분 바람이라 더 좋다!"]],
	seokdol = [["돌은 말이 없어. 그래서 내가 대신 떠들지! 하하!", "하르방 코는 만지지 마라. 닳는다.", "화로 불이 약해… 산은 저렇게 펄펄 끓는데 말이야."], ["다리? 내일부터! …모레부터!", "큰하르방 얼굴을 새로 새기고 있어. 이번엔 웃는 얼굴로!"]],
	samchun = [["귤은 꼭지 쪽이 말랑해야 달다게.", "연기가 내려앉으면 귤꽃이 안 펴. 걱정이라.", "도롱이가 밤마다 밭을 걷는다니까? 참말이라!"], ["올해 귤은 바람 맛이 나! 진짜라, 먹어 봐!", "삼춘이라고 부르면 돼. 이 섬에선 다 삼춘이라."]],
	yeonhwa = [["바람이 없으면 기도도 멀리 가지 못합니다.", "동백은 떨어진 뒤에도 사흘을 붉게 있지요."], ["할망께서 다녀가셨어요. 당집 문이 저절로 열렸답니다.", "그슨새도 이제는 그냥 도롱이예요. 잘 말려 걸어 두었지요."]],
	mongdol = [["하르방 냄새가 나. …산 쪽에서.", "나 돌이라서 물에 못 떠. 비밀이야.", "누나, 나 안 무거워? 진짜?"], ["오늘 하르방한테 열 번 갔다 왔어! 아직 아흔 번 남았어!", "못에 비친 구름 만져 봤어! 차가워!", "누나, 나 키 컸어! 손톱만큼!"]],
	halmang = [["바람 한 올 못 봤느냐. 은빛이 나는 것인데.", "다리가 아플 때는 앉으면 된단다. 세상은 기다려 주지."], ["…"]],
	yeoul = [["볼일 없으면 바닷가에서 물러나. 게들이 또 올라온다."], ["볼일 없으면 바닷가에서 물러나."]]}
