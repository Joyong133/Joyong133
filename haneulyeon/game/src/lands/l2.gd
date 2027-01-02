extends Land
## 2장: 영등섬, a ring of black stone around its own sea, with a mountain of fire in the north.

func _init() -> void:
	n = 2; story = "res://src/lands/tale2.gd"; ko = "영등섬"; sub = "불과 물결의 섬"; about = "가운데에 바다를 품은 검은 돌의 섬. 바람이 끊긴 뒤로 불머리오름이 불을 뿜고, 해녀들은 물에 들지 못한다."
	lvl = 12; middle = Vector2(-100, 44); layers = [16.0, 17.0, 22.0]; beach = Vector2(23, 17.35); strata = Vector2(0.85, 0.21); ledge = 0.8; crisp = 1.9; view = [Vector2(-57, 76), 1.7, Vector3(8, 62, -150), 6.9]
	flowers = [["ffe23a", "e8a81e"], ["ffd21e", "d98a1e"], ["ffffff", "ffd34a"], ["ffeb70", "e8a81e"]]; bloom = 2.6; stalk = 1.35
	shrines = {sea = ["해녀바위", "물의 솟대", 4], wood = ["동백숲", "나무의 솟대", 0], field = ["유채벌", "흙의 솟대", 2], pillar = ["주상절리", "쇠의 솟대", 3], fire = ["불머리오름", "불의 솟대", 1]}
	rank = ["sea", "wood", "field", "pillar", "fire"]
	camps = [[[["straw", 0], ["straw", 0], ["crab", 4]], 8], [[["crab", 3], ["crab", 4], ["straw", 0]], 9], [[["general", 1], ["mask", 1], ["buldol", 1], ["buldol", 1]], 10], [[["buldol", 1], ["buldol", 1], ["buldol", 1], ["crab", 4]], 11],
		[[["straw", 0], ["straw", 0], ["straw", 0]], 10], [[["straw", 0], ["straw", 0], ["goblin", 2], ["goblin", 2]], 8], [[["boar", 2], ["boar", 2], ["crab", 3]], 9]]
	wild = [[-46, 12, [["crab", 4], ["crab", 4]], 7], [30, -18, [["crab", 3], ["buldol", 1]], 9], [-22, -32, [["straw", 0], ["straw", 0]], 8], [150, -24, [["crab", 4], ["straw", 0]], 9], [-146, -84, [["straw", 0], ["straw", 0]], 8], [-222, -76, [["straw", 0]], 8], [-98, 146, [["straw", 0], ["goblin", 4]], 7],
		[84, -60, [["buldol", 1], ["buldol", 1]], 10], [34, 196, [["boar", 3], ["boar", 3]], 8], [-60, 176, [["goblin", 3], ["goblin", 2], ["goblin", 1]], 7], [126, -180, [["straw", 0], ["mask", 1]], 10], [-196, 128, [["goblin", 0], ["goblin", 4]], 7], [-130, -190, [["straw", 0], ["crab", 3]], 10]]
	guard = {7: 0, 8: 1, 9: 2, 10: 3, 11: 4, 12: 5, 13: 6}; rich = [2, 6, 18, 20, 26]; fine = [0, 4, 5, 14, 17, 23, 28]
	lift = [[50, 11, 3.6], [42, 15, 5.0], [44, 12, 4.2], [38, 10, 3.6], [44, 9, 3.4], [36, 9, 3.4], [42, 10, 3.6], [36, 9, 3.4], [52, 11, 3.8], [62, 10, 3.6]]; gate = 1; steam = true
	houses = [[-103, 6], [-131, 23], [-136, 47], [-126, 71], [-82, 80], [-73, 19], [-149, -31], [60, 214], [215, -52], [196, 44], [-205, -110], [-62, 70]]
	picks = [[[[-128, -12], [-140, -8], [-146, -22], [-131, -30], [-120, -20], [-152, -8], [-142, -34], [-94, 30], [-117, 62], [-80, 62], [-88, 4], [-110, 94], [-150, 168], [56, 208]], "tangerine", "귤 담기"],
		[[[-178, -84], [-190, -80], [-199, -92], [-176, -104], [-187, -112], [-211, -97], [-168, -92], [-195, -124], [-214, -84], [-181, -70], [-166, -110], [-208, -122]], "fallen", "동백꽃 줍기"]]
	folk = ["deogi", "seokdol", "samchun", "bobusang", "maru"]
	labels = [["물마을", -100, 2], ["영등나루", -178, 214], ["유채벌", -150, 168], ["동백숲", -206, -78], ["용암골", -108, -84], ["불머리오름", 8, -206], ["해맞이봉", 206, -88], ["주상절리", 190, 8], ["안바다", 60, 110], ["큰폭포", 210, 172], ["너른목장", 60, 240], ["옛 성터", 158, -186]]
	races = [
		{id = "l2_sea", ko = "안바다 물마루", from = [170.0, 30.0], way = [[146, 46], [122, 58], [98, 62], [74, 61], [53, 65]], sec = 34.0, drop = 0.78, lift = 9.0, coin = 110},
		{id = "l2_fire", ko = "오름 내리막", from = [-42.0, -108.0], way = [[-64, -84], [-80, -58], [-88, -30], [-92, -2], [-98, 26]], sec = 40.0, drop = 1.0, lift = 9.0, coin = 130},
		{id = "l2_field", ko = "유채꽃 바람", from = [-206.0, 32.0], way = [[-186, 56], [-172, 84], [-154, 110], [-134, 132]], sec = 34.0, drop = 1.0, lift = 9.0, coin = 110}]
	ferry = ["물마을 바닷가", "해녀바위"]; dolphins = 3
	gulls = [[-44, 27, 48, 24, 7], [-182, 42, 204, 22, 6], [94, 50, 88, 24, 8], [60, 30, 66, 18, 4], [196, 46, 30, 22, 5]]
	plume = [Vector3(8, 78, -150), 23.0, 170.0]; kinds = ["goblin", "brute", "mask", "general", "boar", "crab", "straw", "buldol"]; shots = ["arrow", "rock", "fire", "wave", "bubble", "straw", "magma"]

func high_seeds() -> Array:
	var l := []; var s: Dictionary = G.world.marks.spot
	for k: String in ["arch0", "arch1", "arch2"]: l.append(Vector3(s[k][0], Props.top(s[k][0], s[k][2]) + 1.3, s[k][2]))
	for q: Array in [[-30.1, 33.9], [8, -189], [219, -42], [20, 92]]: l.append(Vector3(q[0], Props.top(q[0], q[1]) + 1.4, q[1]))
	return l
func low_seeds() -> Array: return [[-206, 27, 1.5], [-34, 204, 1.5], [116, -193, 1.5], [-128, -193, 1.5], [224, 57, 1.5], [-232, 108, 1.5], [150, -30, 7.0], [-60, 160, 7.0], [40, 232, 1.5], [-230, -100, 1.5], [96, 160, 6.0], [-100, 150, 8.0]]

func crater(k: int) -> void:
	## the mouth of the mountain: 0 full of fire, 1 sunk until only the hearth of the guardian burns, 2 a clear shallow lake
	var m := G.world.moving; var p := G.main.places
	for q: Array in [["magma", k == 0], ["pool", k < 2], ["veins", k < 2], ["lake", k == 2]]: if m.has(q[0]): m[q[0]].visible = q[1]
	if p and p.lava:
		p.lava.pools.clear(); var s: Array = G.world.marks.spot.pool; var c: Array = G.world.marks.spot.crater
		if k == 0: p.lava.pools.magma = [Vector3(c[0], c[1] + 3.2, c[2]), 31.0]
		if k < 2: p.lava.pools.pool = [Vector3(s[0], s[1], s[2]), s[3]]
		if k == 2: G.world.flood(Vector3(c[0], c[1] + 0.30, c[2]), 27.0)
	if p and p.plume: p.plume.want = 1.0 if k < 2 else 0.0

func dress(_pl: Places) -> void: crater(2 if G.finished(id) else 0)

func music(p: Vector3) -> String:
	var d := Vector2(p.x, p.z)
	if d.distance_to(Vector2(-100, 44)) < 62.0: return "port"
	if d.distance_to(Vector2(8, -150)) < 92.0 or (p.y > 55.0 and p.z < -60.0 and absf(p.x) < 110.0): return "ember"
	if d.distance_to(Vector2(-190, -98)) < 58.0: return "camellia"
	return "waves"
func night() -> String: return "night"
func battle() -> String: return "battle2"
func _sea(p: Vector3) -> float:
	## how near the surf is
	var best := 0.0
	for i in 8:
		var a := i * TAU / 8.0
		for r: float in [6.0, 20.0, 42.0]:
			var l := G.world.water(p.x + cos(a) * r, p.z + sin(a) * r)
			if absf(l - 14.0) < 0.5: best = maxf(best, {6.0: 0.9, 20.0: 0.55, 42.0: 0.22}[r] * clampf(1.0 - (p.y - 20.0) / 40.0, 0.2, 1.0))
	return best
func air(p: Vector3) -> Dictionary:
	var f := Vector3(p.x - 8.0, (p.y - 80.0) * 0.6, p.z + 150.0).length(); var hot := 0.0 if G.finished(id) else clampf(1.0 - (f - 30.0) / 95.0, 0.0, 1.0)
	return {surf = _sea(p), rumble = hot, birds = 0.5 * (1.0 - hot)}
func air_of(p: Vector3, night_: bool, _hour: float) -> Array:
	var d := Vector2(p.x, p.z)
	if not G.finished(id) and (d.distance_to(Vector2(8, -150)) < 88.0 or (G.main.places and G.main.places.lava and G.main.places.lava.near(p.x, p.z).size() and p.y > 16.0)): return ["ember", 0.55]
	if night_: return ["flies", 0.4]
	if d.distance_to(Vector2(-190, -98)) < 54.0: return ["petals", 0.5]
	if p.x > 10.0 and p.z > 150.0: return ["petals", 0.55]
	if d.distance_to(Vector2(194, 158)) < 60.0 or _sea(p) > 0.8: return ["spray", 0.45]
	return ["fluff", 0.22]

# hour: sun, shade, ambient, fog, fog towards sun, sky low, sky top, cloud lit, cloud shade, night
const SOUTH := [
	[0.0, "93b0ea", "566ba8", "13203c", "224474", "3f6a9c", "23508a", "08173a", "7294c8", "2a4880", 1.0],
	[4.6, "96a6e0", "5c6aa8", "16203c", "33507f", "5d719f", "345490", "0c1b40", "7a90c4", "33477f", 1.0],
	[5.9, "ffc294", "9486ba", "3c3450", "f0aea0", "ffcb8c", "f8bba4", "4684c0", "ffd8b8", "ac8eba", 0.25],
	[7.4, "fff0cc", "b4b6dc", "364256", "bce6e8", "fff0c0", "8edcee", "1f80d2", "fffaf0", "9ebfe4", 0.0],
	[12.0, "fffdf0", "bcc0e0", "344458", "a6e0ec", "fff4d0", "6ed2f2", "1470d6", "ffffff", "9cc4f0", 0.0],
	[16.5, "fff2d0", "bab4d6", "3a4052", "bfe2e4", "ffe8b4", "92d6ec", "2078ce", "fffaea", "a6c0e0", 0.0],
	[18.4, "ffb876", "9c82b0", "44344c", "f8ac80", "ffc272", "fdb088", "5078b6", "ffcf9e", "ac82aa", 0.12],
	[19.6, "c89cba", "6a6aa6", "221f42", "826c98", "c48496", "8a78ae", "1f3062", "ae92be", "504c82", 0.75],
	[21.0, "93b0ea", "566ba8", "13203c", "224474", "3f6a9c", "23508a", "08173a", "7294c8", "2a4880", 1.0],
	[24.0, "93b0ea", "566ba8", "13203c", "224474", "3f6a9c", "23508a", "08173a", "7294c8", "2a4880", 1.0]]
func light() -> Array: return SOUTH
