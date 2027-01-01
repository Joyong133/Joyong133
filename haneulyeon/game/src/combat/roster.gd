class_name Roster
## The companions: numbers, move lists and texts.
## A move: a = clip, s = clip speed, hit = [[clip time, power, kind, size, extra], ...], end = clip time from which the next input is taken, stop = clip time where it ends,
## go = [clip time from, to, metres per second], fx = slash arcs [clip time, tilt degrees, yaw sweep, size]

const WHO := {
	hani = {ko = "하늬", title = "청대숲의 바람칼", about = "청대숲에서 자란 연지기. 바람이 멎은 뒤로 연줄만 감고 있던 손에, 할아버지의 환도를 쥐었다. 겁은 나도 물러서지는 않는다.",
		blow = "바람칼 다섯 결", blow_d = "바람을 실어 다섯 번 이어 벤다. 길게 모았다 놓으면 바람처럼 꿰뚫고 나간다.", el = 0, weapon = "hwando", hp = 760.0, atk = 25.0, scale = 1.0, cost = 60.0,
		skill = "바람매듭", skill_d = "바람을 타고 앞으로 베어 나가며 적을 한곳으로 끌어모읍니다.", cd = 6.0,
		burst = "청룡의 숨", burst_d = "푸른 용의 숨결로 네 번 베고, 적을 휘감는 회오리를 남깁니다.", bcd = 16.0,
		combo = [
			{a = "sword1", s = 1.0, hit = [[0.18, 0.62, "arc", 2.5, 75]], end = 0.33, stop = 0.42, go = [0.03, 0.20, 5.0], fx = [[0.12, 18, 1, 1.0]]},
			{a = "sword2", s = 1.05, hit = [[0.22, 0.66, "arc", 2.5, 75]], end = 0.40, stop = 0.54, go = [0.05, 0.24, 5.0], fx = [[0.15, -20, -1, 1.0]]},
			{a = "sword3", s = 1.55, hit = [[0.62, 0.82, "arc", 2.7, 95]], end = 0.92, stop = 1.35, go = [0.35, 0.62, 6.0], fx = [[0.52, 4, 1, 1.15]]},
			{a = "slash1", s = 1.7, hit = [[0.34, 0.5, "arc", 2.6, 90], [0.92, 0.6, "arc", 2.7, 90]], end = 1.25, stop = 1.7, go = [0.20, 0.95, 4.0], fx = [[0.25, 30, -1, 1.05], [0.82, -26, 1, 1.05]]},
			{a = "sword4", s = 1.25, hit = [[0.47, 1.35, "arc", 3.1, 110, "push"]], end = 1.0, stop = 1.6, go = [0.22, 0.48, 7.0], fx = [[0.36, 72, 1, 1.35]]}],
		charge = {a = "cross", s = 1.15, hit = [[0.47, 1.9, "line", 5.5, 1.5, "push"]], end = 0.95, stop = 1.4, go = [0.22, 0.52, 13.0], fx = [[0.38, 0, 1, 1.6]]}},
	danhwi = {ko = "단휘", title = "단풍골의 불지기", about = "삼백 년 된 가마의 불을 지키는 장인. 말수는 적고 밥은 많이 먹는다. 불 앞에서만은 누구보다 다정하다.",
		blow = "월도 다섯 불길", blow_d = "긴 월도로 넓게 휩쓴다. 길게 모았다 놓으면 불길을 끌며 멀리 찌른다.", el = 1, weapon = "woldo", hp = 860.0, atk = 28.0, scale = 1.0, cost = 70.0,
		skill = "불길 돌개", skill_d = "월도를 크게 돌려 주위를 불길로 휩쓸고 몸에 불의 기운을 두릅니다.", cd = 8.0,
		burst = "가마불 터뜨리기", burst_d = "하늘로 솟았다가 내려찍어 천 도의 가마불을 터뜨립니다.", bcd = 18.0,
		combo = [
			{a = "two1", s = 1.35, hit = [[0.47, 0.85, "arc", 3.2, 85]], end = 0.80, stop = 1.2, go = [0.2, 0.5, 5.0], fx = [[0.36, 24, 1, 1.4]]},
			{a = "staff2", s = 1.0, hit = [[0.34, 0.8, "arc", 3.2, 100]], end = 0.58, stop = 0.79, go = [0.1, 0.36, 5.0], fx = [[0.24, -12, -1, 1.4]]},
			{a = "spear1", s = 1.25, hit = [[0.30, 0.95, "line", 4.0, 1.0]], end = 0.70, stop = 1.1, go = [0.14, 0.34, 9.0], fx = [[0.22, 0, 0, 1.4]]},
			{a = "staff1", s = 1.75, hit = [[0.63, 0.7, "ring", 3.2], [0.95, 0.75, "ring", 3.3]], end = 1.45, stop = 2.0, go = [0.4, 1.0, 3.0], fx = [[0.5, 3, 1, 1.5], [0.82, -4, 1, 1.5]]},
			{a = "two2", s = 1.45, hit = [[0.70, 1.55, "arc", 3.5, 100, "down"]], end = 1.15, stop = 1.7, go = [0.4, 0.72, 6.0], fx = [[0.58, 80, 1, 1.7]]}],
		charge = {a = "spear1", s = 1.0, hit = [[0.30, 2.1, "line", 7.0, 1.4, "push"]], end = 0.8, stop = 1.2, go = [0.12, 0.40, 16.0], fx = [[0.22, 0, 0, 1.8]]}},
	seolha = {ko = "설하", title = "달못의 활지기", about = "달못을 지키는 활지기 집안의 마지막 딸. 차갑다는 말을 자주 듣지만, 못에 비친 달에게는 날마다 인사를 한다.",
		blow = "물화살 세 대", blow_d = "멀리서 물화살을 잇달아 쏜다. 길게 모았다 놓으면 모든 것을 꿰뚫는다.", el = 4, weapon = "gakgung", hp = 690.0, atk = 27.0, scale = 1.05, cost = 60.0,
		skill = "달못 물결", skill_d = "발밑에 달못의 물을 불러 적을 적시고 곁에 있는 동료를 천천히 치유합니다.", cd = 12.0,
		burst = "은하수 화살비", burst_d = "은하수에서 끌어온 물화살을 넓은 자리에 쏟아붓습니다.", bcd = 18.0,
		combo = [
			{a = "bow_rel", s = 1.9, hit = [[0.10, 0.62, "shot", 34.0, 0]], end = 0.62, stop = 1.0, go = [0, 0, 0], fx = [], from = 0.0},
			{a = "bow_rel", s = 2.0, hit = [[0.10, 0.62, "shot", 34.0, 0]], end = 0.62, stop = 1.0, go = [0, 0, 0], fx = []},
			{a = "bow_rel", s = 1.7, hit = [[0.10, 0.5, "shot", 34.0, -5], [0.12, 0.5, "shot", 34.0, 5]], end = 0.70, stop = 1.0, go = [0, 0, 0], fx = []}],
		charge = {a = "bow_rel", s = 1.2, hit = [[0.04, 2.3, "pierce", 48.0, 0]], end = 0.6, stop = 1.0, go = [0, 0, 0], fx = []}},
	eunbyeol = {ko = "은별", title = "달에서 온 떡메지기", about = "떡을 찧다 달에서 떨어진 옥토끼. 이곳의 모든 것이 신기하고, 배가 고프면 떡메가 두 배로 무거워진다.",
		blow = "떡메 네 방", blow_d = "묵직하게 내리치고 퍼 올린다. 길게 모았다 놓으면 땅이 울린다.", el = 3, weapon = "mallet", hp = 940.0, atk = 27.0, scale = 0.90, cost = 70.0,
		skill = "달떡 방아", skill_d = "떡메를 내리쳐 달빛 방패를 두르고 둘레의 적을 튕겨 냅니다.", cd = 9.0,
		burst = "보름달 내려찍기", burst_d = "보름달만큼 커진 떡메로 온 땅을 울립니다.", bcd = 18.0,
		combo = [
			{a = "two1", s = 1.25, hit = [[0.47, 1.0, "arc", 2.7, 85]], end = 0.85, stop = 1.25, go = [0.2, 0.5, 5.0], fx = [[0.36, 20, 1, 1.15]]},
			{a = "golf", s = 2.3, hit = [[1.38, 1.15, "arc", 2.8, 95, "up"]], end = 2.0, stop = 2.6, go = [0.9, 1.4, 5.0], fx = [[1.22, -62, -1, 1.25]], from = 0.55},
			{a = "two2", s = 1.35, hit = [[0.70, 1.2, "arc", 2.8, 90]], end = 1.1, stop = 1.6, go = [0.4, 0.72, 5.0], fx = [[0.58, 66, 1, 1.25]]},
			{a = "pound", s = 1.35, hit = [[0.93, 1.9, "ring", 3.4, 0, "down"]], end = 1.45, stop = 2.1, go = [0.5, 0.9, 4.0], fx = [[0.82, 85, 1, 1.3]], from = 0.30}],
		charge = {a = "pound", s = 1.2, hit = [[0.93, 2.6, "ring", 4.4, 0, "down"]], end = 1.5, stop = 2.1, go = [0.5, 0.9, 6.0], fx = [[0.82, 85, 1, 1.6]], from = 0.30}},
	mujin = {ko = "무진", title = "산천을 그리는 붓", about = "산과 물을 그리러 떠도는 화공. 그린 것이 종이 밖으로 걸어 나오는 바람에 늘 쫓기듯 산다. 농담 뒤에 깊은 산이 있다.",
		blow = "먹물 네 획", blow_d = "붓을 그을 때마다 먹물결이 날아간다. 길게 모았다 놓으면 굵은 한 획이 뻗는다.", el = 2, weapon = "brush", hp = 900.0, atk = 26.0, scale = 1.0, cost = 65.0,
		skill = "산수화 병풍", skill_d = "붓을 그어 바위 봉우리를 세웁니다. 봉우리는 때때로 땅을 울리고 방패를 채워 줍니다.", cd = 11.0,
		burst = "일필휘지", burst_d = "한 획으로 커다란 산을 그려 적을 짓누르고 돌로 굳힙니다.", bcd = 18.0,
		combo = [
			{a = "slash1", s = 1.7, hit = [[0.34, 0.6, "wave", 13.0, 0]], end = 0.70, stop = 0.95, go = [0.1, 0.3, 2.0], fx = [[0.25, 28, -1, 1.2]]},
			{a = "staff2", s = 1.0, hit = [[0.34, 0.6, "wave", 13.0, 0]], end = 0.58, stop = 0.79, go = [0.1, 0.3, 2.0], fx = [[0.24, -14, 1, 1.2]]},
			{a = "two1", s = 1.3, hit = [[0.47, 0.75, "wave", 14.0, -9], [0.50, 0.75, "wave", 14.0, 9]], end = 0.85, stop = 1.2, go = [0.2, 0.5, 2.0], fx = [[0.36, 8, 1, 1.35]]},
			{a = "two2", s = 1.35, hit = [[0.70, 1.5, "ring", 3.6, 0, "down"]], end = 1.15, stop = 1.6, go = [0.4, 0.7, 4.0], fx = [[0.58, 78, 1, 1.5]]}],
		charge = {a = "two2", s = 1.2, hit = [[0.70, 2.2, "wave", 20.0, 0, "push"]], end = 1.15, stop = 1.6, go = [0.4, 0.7, 4.0], fx = [[0.58, 78, 1, 1.8]]}},
	yeoul = {ko = "여울", title = "물마을의 막내 해녀", about = "열 길 물속에서 전복과 눈을 맞추는 물마을의 막내 해녀. 웃음소리가 뱃고동만 하고, 숨은 고래만큼 길다. 바다가 저를 키웠으니 바다 편이란다.",
		blow = "작살 다섯 물결", blow_d = "작살로 빠르게 찌르고 휘감아 퍼 올린다. 길게 모았다 놓으면 작살을 던져 꿰뚫고, 줄을 당겨 다시 꿰뚫는다.", el = 4, weapon = "jaksal", hp = 880.0, atk = 27.0, scale = 1.0, cost = 65.0,
		skill = "물숨", skill_d = "땅속을 물처럼 헤엄쳐 나아가다 물기둥과 함께 솟구칩니다. 길게 누르면 더 멀리 갑니다.", cd = 7.0,
		burst = "큰너울", burst_d = "집채만 한 너울을 일으켜 앞의 모든 것을 쓸고 가다 부서뜨립니다.", bcd = 17.0,
		combo = [
			{a = "spear1", s = 1.75, hit = [[0.31, 0.72, "line", 3.9, 1.0]], end = 0.56, stop = 0.95, go = [0.14, 0.34, 7.0], fx = [[0.22, 0, 0, 1.35]], from = 0.08},
			{a = "stab", s = 1.7, hit = [[0.36, 0.72, "line", 3.9, 1.0]], end = 0.62, stop = 1.05, go = [0.12, 0.40, 6.0], fx = [[0.25, 0, 0, 1.35]], from = 0.10},
			{a = "staff2", s = 1.05, hit = [[0.34, 0.78, "arc", 3.3, 110]], end = 0.58, stop = 0.79, go = [0.1, 0.36, 5.0], fx = [[0.24, -12, -1, 1.4]]},
			{a = "staff1", s = 1.85, hit = [[0.63, 0.62, "ring", 3.2], [0.95, 0.68, "ring", 3.3]], end = 1.40, stop = 2.0, go = [0.4, 1.0, 3.5], fx = [[0.5, 4, 1, 1.5], [0.82, -5, 1, 1.5]]},
			{a = "golf", s = 2.2, hit = [[1.38, 1.55, "tide", 3.3, 115, "up"]], end = 1.95, stop = 2.6, go = [0.9, 1.42, 7.0], fx = [[1.24, -66, -1, 1.7]], from = 0.72}],
		charge = {a = "hurl", s = 1.35, hit = [[0.58, 1.9, "hurl", 30.0, 0, "push"]], end = 0.95, stop = 1.3, go = [0.30, 0.55, 4.0], fx = [], from = 0.16, flip = true}},
	hojin = {ko = "호진", title = "흰뫼의 범사냥꾼", about = "대대로 범을 쫓아온 사냥꾼 집안의 마지막 포수. 말수가 적고 농담은 더 적은데, 가끔 하는 그 농담이 제일 서늘하다. 총을 겨눌 때보다 내릴 때 더 오래 생각한다.",
		blow = "화승총 세 발", blow_d = "멀리서 화승총을 쏘고, 가까운 적은 개머리판으로 친다. 길게 모았다 놓으면 한 줄로 선 모두를 꿰뚫는다.", el = 3, weapon = "chong", hp = 790.0, atk = 28.0, scale = 1.0, cost = 65.0,
		skill = "범 발톱", skill_d = "뒤로 물러서며 은 탄환 세 발로 범 발톱 자국을 냅니다. 자국이 난 적은 모두에게 급소를 드러냅니다.", cd = 8.0,
		burst = "범울음", burst_d = "총구에서 흰 범이 뛰쳐나와 적을 덮치고, 산이 울리도록 포효합니다.", bcd = 18.0,
		combo = [
			{a = "rifle_fire", s = 1.45, hit = [[0.05, 0.74, "gun", 64.0, 0]], end = 0.58, stop = 1.05, go = [0.0, 0.10, -1.8], fx = [], near = {a = "two1", s = 1.5, hit = [[0.47, 0.95, "arc", 2.6, 90]], end = 0.82, stop = 1.2, go = [0.2, 0.5, 6.0], fx = [[0.36, 22, 1, 1.2]], flip = true}},
			{a = "rifle_fire", s = 1.55, hit = [[0.05, 0.74, "gun", 64.0, 0]], end = 0.58, stop = 1.05, go = [0.0, 0.10, -1.8], fx = [], near = {a = "staff2", s = 1.05, hit = [[0.34, 0.95, "arc", 2.7, 100]], end = 0.58, stop = 0.79, go = [0.1, 0.36, 5.0], fx = [[0.24, -14, -1, 1.25]], flip = true}},
			{a = "rifle_fire", s = 1.15, hit = [[0.05, 0.62, "gun", 64.0, -2.5], [0.17, 0.72, "gun", 64.0, 2.5, "push"]], end = 0.80, stop = 1.15, go = [0.05, 0.22, -4.0], fx = [], near = {a = "two2", s = 1.45, hit = [[0.70, 1.45, "arc", 2.9, 100, "push"]], end = 1.12, stop = 1.65, go = [0.4, 0.72, 5.0], fx = [[0.58, 74, 1, 1.35]], flip = true}}],
		charge = {a = "rifle_fire", s = 0.90, hit = [[0.05, 2.35, "cannon", 84.0, 0, "push"]], end = 0.72, stop = 1.15, go = [0.05, 0.24, -5.5], fx = []}}}
const ORDER := ["hani", "danhwi", "mujin", "eunbyeol", "seolha"]        # the wheel: wood, fire, earth, metal, water
const LATER := ["yeoul", "hojin"]         # who joins in the later lands

static func all() -> Array:
	## everybody there is, the two of an element side by side
	var l := ORDER + LATER; l.sort_custom(func(a, b): return WHO[a].el < WHO[b].el or (WHO[a].el == WHO[b].el and ORDER.has(a) and not ORDER.has(b))); return l

static func hp(n: String, lvl: int) -> float: return WHO[n].hp * (1.0 + 0.17 * (lvl - 1))
static func atk(n: String, lvl: int) -> float: return WHO[n].atk * (1.0 + 0.16 * (lvl - 1))
static func need(lvl: int) -> int: return 60 + 45 * (lvl - 1) + 12 * (lvl - 1) * (lvl - 1)
