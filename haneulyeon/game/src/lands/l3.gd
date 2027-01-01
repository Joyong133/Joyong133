extends Land
## 3장: 흰뫼, a white mountain where summer stayed away.

func _init() -> void:
	n = 3; story = "res://src/lands/tale3.gd"; ko = "흰뫼"; sub = "눈과 범의 산"; about = "한여름에도 눈이 그치지 않는 북쪽 산. 숲에서는 아는 목소리가 이름을 부르고, 산마루에는 범이 산다."
	lvl = 22; middle = Vector2(-116, 92); layers = [24.0, 17.0, 8.0]; glint = 1.0; cover = 1.0; crisp = 3.2; ledge = 1.0; strata = Vector2(0.42, 0.115); cold = true; ice = 21.0; view = [Vector2(-92, 105), 2.0, Vector3(-30, 74, -170), 7.0]
	shrines = {lake = ["거울못", "물의 솟대", 4], spring = ["더운골", "흙의 솟대", 2], birch = ["자작숲", "나무의 솟대", 0], fort = ["범마루산성", "쇠의 솟대", 3], fire = ["봉수마루", "불의 솟대", 1]}
	rank = ["lake", "spring", "birch", "fort", "fire"]
	camps = [[[["wolf", 4], ["wolf", 3], ["wolf", 4]], 22], [[["general", 3], ["jangseung", 3], ["mask", 4]], 25], [[["snowball", 4], ["snowball", 4], ["brute", 4]], 22], [[["boar", 4], ["boar", 4], ["brute", 4]], 24], [[["goblin", 4], ["goblin", 4], ["goblin", 0], ["boar", 4]], 22], [[["jangseung", 3], ["jangseung", 3], ["snowball", 4]], 24], [[["alpha", 4], ["wolf", 4]], 23]]
	wild = [[150, -10, [["wolf", 4], ["wolf", 3]], 23], [120, 70, [["snowball", 4], ["snowball", 4]], 22], [160, 100, [["boar", 4], ["boar", 0]], 22], [210, 60, [["goblin", 4], ["goblin", 4], ["goblin", 3]], 23], [30, 112, [["wolf", 4], ["wolf", 4]], 22], [-60, -20, [["snowball", 4], ["snowball", 4], ["wolf", 4]], 23], [-94, -12, [["jangseung", 3]], 23], [-180, 100, [["boar", 4], ["boar", 4]], 22],
		[-170, 60, [["goblin", 0], ["goblin", 4]], 22], [-130, 30, [["wolf", 4], ["wolf", 4]], 22], [-90, 200, [["goblin", 3], ["goblin", 4], ["brute", 4]], 23], [-120, 160, [["snowball", 4], ["snowball", 4], ["snowball", 4]], 22], [220, -70, [["alpha", 4], ["wolf", 4]], 24], [-240, 60, [["jangseung", 3], ["snowball", 4]], 24], [-200, -120, [["wolf", 3], ["wolf", 4], ["wolf", 3]], 24], [210, -40, [["mask", 3], ["mask", 4]], 24]]; guard = {16: 0, 17: 1, 18: 2, 19: 3, 20: 4, 21: 5, 22: 6}; rich = [10, 14, 24, 25, 26]; fine = [4, 6, 9, 13, 28]
	lift = [[42, 11, 3.6], [54, 12, 3.8], [44, 11, 3.6], [52, 12, 3.8], [44, 11, 3.6], [44, 11, 3.6], [40, 10, 3.4], [44, 11, 3.6], [42, 11, 3.6], [44, 11, 3.6]]
	houses = [[-137, 91.3], [-104, 113.4], [-142, 109.5], [203, -90], [206, 32], [-106, -66], [158, 58], [-98, 138], [-226, -30], [94, -62], [-7, 183]]
	picks = [[[[-123, 62], [-147, 86], [-92, 126], [-60, 150], [-30, 138], [14, 146], [52, 160], [86, 172], [-70, 72], [140, 90], [160, 76], [184, 40]], "fallen", "산열매 따기"]]
	folk = ["maru", "bobusang"]
	labels = [["너와골", -116, 132], ["흰나루", 134, 240], ["거울못", 30, 78], ["더운골", -214, -62], ["자작숲", 150, 32], ["범마루산성", -150, -152], ["봉수마루", 96, -184], ["흰마루", -14, -196], ["벼랑암자", 214, -122], ["솔바위", -104, -190], ["얼음폭포", 112, -40], ["푸른틈", -58, -50]]
	races = [
		{id = "l3_wind", ko = "흰마루 하늘길", from = [84.0, -152.0], way = [[70, -128], [62, -100], [58, -70], [54, -40], [50, -8]], sec = 36.0, drop = 1.15, lift = 9.0, coin = 160},
		{id = "l3_sled", ko = "얼음강 연썰매", from = [-4.0, -134.0], way = [[2, -124], [12, -110], [18, -94], [19, -78], [14, -62], [6, -46], [2.4, -32]], sec = 17.0, drop = 1.0, lift = 0.0, coin = 180, sled = true},
		{id = "l3_hill", ko = "다온이 눈썰매 길", from = [-52.0, 140.0], way = [[-60, 130], [-66, 118], [-70, 104], [-72, 90], [-68, 76]], sec = 16.0, drop = 1.0, lift = 0.0, coin = 140, sled = true}]
	kinds = ["goblin", "brute", "mask", "general", "boar", "wolf", "alpha", "jangseung", "snowball"]; shots = ["arrow", "rock", "fire", "wave", "ball", "ice", "snow"]

func high_seeds() -> Array:
	var l := []; var s: Dictionary = G.world.marks.spot
	for k: String in ["arch0", "arch1", "arch2", "arch3"]: l.append(Vector3(s[k][0], Props.top(s[k][0], s[k][2]) + 1.3, s[k][2]))
	for q: Array in [[-137, -93], [207.5, -110], [19.6, -163], [94, -67]]: l.append(Vector3(q[0], Props.top(q[0], q[1]) + 1.4, q[1]))
	return l
func low_seeds() -> Array: return [[-240, 72, 1.5], [232, -30, 1.5], [28, 180, 7.0], [-82, 204, 1.5], [-160, -190, 1.5], [70, -200, 1.5], [-58, 20, 1.5], [190, 110, 7.0], [-208, -122, 1.5], [110, 52, 1.5], [-22, 34, 1.5]]

func dress(pl: Places) -> void:
	## five hills that wait for a fire, six holes in the ice
	var s: Dictionary = G.world.marks.spot
	for i in 5: var b := Beacon.new(); pl.add_child(b); b.setup(i, s["beacon%d" % i]); b.on = false
	for i in 6: var q: Array = s["hole%d" % i]; var h := IceHole.new(); pl.add_child(h); h.setup(i, Vector3(q[0], q[1] + 0.02, q[2]))

const POOLS := [[-213, 46.0, -35, 8.0], [-203, 43.4, -20, 9.5], [-191, 40.8, -5, 10.5], [-177, 38.4, 9, 11.0]]        # warm water in steps: x, level, z, radius
func warmth() -> Array:
	var l := [[Vector3(-136.7, 32, 91.3), 9.0], [Vector3(-115.6, 31, 91.6), 5.5], [Vector3(-150.5, 66, -116.5), 7.0], [Vector3(-133, 66, -112), 6.0], [Vector3(201, 83, -94), 8.0]]
	for q: Array in POOLS: l.append([Vector3(q[0], q[1], q[2]), q[3] + 6.0])
	for k: String in G.world.marks.sotdae: var q: Array = G.world.marks.sotdae[k]; l.append([Vector3(q[0], q[1], q[2]), 5.0])
	return l
func smoke(p: Puffs) -> void:
	for i in POOLS.size(): var q: Array = POOLS[i]; p.add("pool%d" % i, Vector3(q[0], q[1] + 0.2, q[2]), 2.4, 6.5, q[3] * 0.72, 9, 7.0, Color(0.97, 0.99, 1.0), 0.46)
	for i in 5: var q: Array = G.world.marks.spot["beacon%d" % i]; p.add("beacon%d" % i, Vector3(q[0], q[1] + 1.2, q[2]), 1.7, 30.0, 0.3, 14, 9.0, Color(0.70, 0.72, 0.78), 0.75 if G.flag("l3_beacon%d" % i) else 0.0)
	p.add("forge", Vector3(-152.5, 70.5, -117.5), 0.7, 8.0, 0.1, 7, 6.0, Color(0.66, 0.68, 0.74), 0.7)

func storm(p: Vector3) -> float:
	## the weather of the mountain until the five signal fires have opened the clouds: the higher, the worse. Villages lie below it
	if G.finished(id) or G.flag("l3_clear"): return 0.0
	var k := smoothstep(44.0, 74.0, p.y); var d := Vector2(p.x, p.z)
	k *= smoothstep(20.0, 42.0, d.distance_to(Vector2(-132, -118))); k *= smoothstep(13.0, 26.0, d.distance_to(Vector2(206, -100))); k *= smoothstep(22.0, 40.0, d.distance_to(Vector2(-196, -26)))
	return k

func music(p: Vector3) -> String:
	var d := Vector2(p.x, p.z)
	if d.distance_to(Vector2(-116, 92)) < 44.0: return "hearth"
	if d.distance_to(Vector2(172, 30)) < 62.0: return "birch"
	if p.y > 70.0: return "summit"
	return "snowfield"
func night() -> String: return "snownight"
func battle() -> String: return "battle3"
func air(p: Vector3) -> Dictionary:
	var f := G.main.places.frost if G.main.places else null; var k := f.storm if f else 0.0
	return {howl = k, birds = 0.16 * (1.0 - k), wind = 0.0}
func air_of(p: Vector3, _night: bool, _hour: float) -> Array:
	var f := Frost.on; if f and f.storm > 0.30: return ["blizzard", clampf(f.storm * 1.1, 0.0, 1.0)]
	var d := Vector2(p.x, p.z).distance_to(Vector2(-194, -14))
	if d < 44.0: return ["maple", 0.35]
	return ["snow", 0.45]

# hour: sun, shade, ambient, fog, fog towards sun, sky low, sky top, cloud lit, cloud shade, night
const NORTH := [
	[0.0, "a2c8ee", "5272b2", "14283e", "20486e", "3f7f90", "1f5870", "0a1840", "86acd0", "2c4c7c", 1.0],
	[4.8, "a0b8e8", "5870b0", "182a44", "2f5480", "587a9c", "3a5c90", "10204a", "88a2cc", "34507f", 1.0],
	[6.2, "ffdbd0", "a6aad2", "343a58", "f0bcb8", "ffd4b0", "f4c2bc", "4c80c4", "ffdac4", "a89cc8", 0.25],
	[7.8, "fff0d8", "7c8ecc", "283656", "cce0f4", "ffeed2", "a8d6f4", "2f78cc", "fffaf2", "a8c0e8", 0.0],
	[12.0, "fffcf4", "8a9dd0", "26365a", "c2dcf4", "fff4e0", "98d0f6", "2468cc", "ffffff", "b0c8ee", 0.0],
	[16.2, "fff0d4", "7e8cc8", "2a3654", "d0dcee", "ffe6c0", "aed0ee", "2e70c8", "fff8ec", "aebee2", 0.0],
	[18.0, "ffd2c6", "a9a6ca", "3a365a", "f0b4b2", "ffc69a", "f2b8b0", "5a78c0", "ffcfb4", "a48cbc", 0.12],
	[19.4, "c6a2cc", "666cb2", "202446", "7c78a8", "b88ca8", "8484bc", "1f3470", "a89cca", "4c5490", 0.75],
	[20.8, "a2c8ee", "5272b2", "14283e", "20486e", "3f7f90", "1f5870", "0a1840", "86acd0", "2c4c7c", 1.0],
	[24.0, "a2c8ee", "5272b2", "14283e", "20486e", "3f7f90", "1f5870", "0a1840", "86acd0", "2c4c7c", 1.0]]
func light() -> Array: return NORTH
