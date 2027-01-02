extends Land
## 1장: 하늘연섬, the island of the five elements.

func _init() -> void:
	n = 1; strata = Vector2(0.34, 0.14); ledge = 0.9; crisp = 1.9; story = "res://src/lands/tale1.gd"; ko = "하늘연섬"; sub = "다섯 기운의 섬"; about = "바람이 멎고 솟대의 불이 꺼진 섬. 연지기 하늬가 다섯 기운을 되살리러 길을 나선다."
	shrines = {centre = ["은행나무 언덕", "흙의 솟대", 2], south = ["단풍골", "불의 솟대", 1], north = ["달못", "물의 솟대", 4], west = ["은억새 언덕", "쇠의 솟대", 3], east = ["청대숲", "나무의 솟대", 0]}
	rank = ["centre", "south", "north", "west", "east"]
	camps = [[[["goblin", 4], ["goblin", 3], ["goblin", 4]], 1], [[["goblin", 1], ["goblin", 0], ["mask", 1]], 3], [[["boar", 3], ["boar", 3], ["boar", 2]], 3], [[["mask", 1], ["mask", 1], ["goblin", 1]], 2],
		[[["mask", 1], ["goblin", 2], ["goblin", 1]], 2], [[["general", 2], ["goblin", 3]], 5], [[["brute", 0], ["goblin", 0], ["mask", 3]], 5]]
	wild = [[-150, 34, [["boar", 3], ["boar", 3]], 2], [58, -62, [["goblin", 0], ["goblin", 4]], 2], [22, 92, [["boar", 2], ["boar", 1]], 2], [104, -116, [["mask", 0], ["mask", 3]], 3], [178, 44, [["goblin", 0], ["goblin", 0], ["mask", 0]], 4],
		[160, -150, [["general", 3], ["mask", 4]], 6], [150, 190, [["goblin", 1], ["goblin", 2], ["goblin", 3]], 3], [-96, 40, [["goblin", 2]], 1], [70, 160, [["mask", 1], ["goblin", 1]], 3], [-200, 100, [["boar", 3], ["goblin", 3]], 4], [-60, -160, [["mask", 4], ["goblin", 4], ["goblin", 4]], 4]]
	guard = {4: 0, 5: 1, 6: 2, 9: 3, 16: 4, 17: 5, 18: 6}; rich = [8, 25, 29, 26, 3]; fine = [2, 7, 13, 21, 22, 23, 27]
	lift = [[44, 9, 3.4], [44, 9, 3.4], [58, 9, 3.4], [164, 15, 5.0], [98, 9, 3.4], [60, 9, 3.4], [72, 9, 3.4], [48, 9, 3.4], [56, 9, 3.4], [78, 9, 3.4]]; gate = 3
	houses = [[-17, -22], [21, -23], [37, -13], [18, 41], [-14, 42], [-37, 24], [-37, -10], [8, 190], [49.5, -28], [-53, 61], [-34, -196], [92, -222], [184, 62], [-231, 6]]
	picks = [[[[-6, 30], [25, 26], [-27, 12], [44, 12], [-48, 40], [-88, 30], [76, 12], [-4, 74], [-30, 92], [34, -52], [6, -84], [-14, 208], [28, 206], [-118, 24], [100, 40], [-180, 24]], "basket", "감 담기"],
		[[[-60, -124], [-40, -150], [50, -110], [96, -170], [-88, -96], [130, -160], [-110, -108], [16, -130], [150, 20], [176, 10], [170, 70], [196, 30], [-26, 226], [40, 236], [-80, 214], [-6, -58]], "songi", "송이 캐기"]]
	folk = ["halmae", "hunjang", "beodeul", "beomsoe", "sori", "bobusang", "maru"]
	labels = [["연마을", 2, -44], ["은행나무 언덕", -66, 34], ["하늘나루", -98, 92], ["달못", 26, -166], ["마고봉", -118, -204], ["청대숲", 200, 44], ["단풍골", -40, 252], ["은억새 언덕", -214, 62], ["연 언덕", 152, 222], ["옛 절터", 166, -128]]
	races = [
		{id = "hill", ko = "은행나무 언덕 길", from = [-48.5, 38.0], way = [[-30, 24], [-8, 12], [14, 2], [34, -8]], sec = 26.0, drop = 1.0, lift = 9.0, coin = 60},
		{id = "north", ko = "마고봉 내리바람", from = [-131.0, -170.0], way = [[-112, -146], [-84, -134], [-52, -140], [-22, -158], [8, -180]], sec = 55.0, drop = 1.0, lift = 5.0, coin = 120},
		{id = "west", ko = "은억새 물결", from = [-214.0, 24.0], way = [[-190, 40], [-164, 40], [-140, 24], [-118, 6], [-94, 2]], sec = 38.0, drop = 1.0, lift = 9.0, coin = 90}]
	turns = {wheel = [Vector3.RIGHT, 0.55]}

func high_seeds() -> Array:
	var w := G.world
	return [Vector3(-118, w.height(-118, -166) + 1.6, -166), Vector3(-71, w.height(-71, 45) + 24.0, 45), Vector3(-2, 13.0, 141), Vector3(25.5, 27.0, -169), Vector3(160, Props.top(160, -174) + 1.3, -174), Vector3(58, Props.top(58, 1) + 1.4, 1), Vector3(49.5, Props.top(49.5, -136.5) + 1.4, -136.5)]
func low_seeds() -> Array: return [[-150, 150, 3.0], [230, 40, 1.6], [-240, -60, 1.6], [92, 240, 1.6], [-90, 176, 6.0], [206, -110, 1.6], [130, -60, 8.0], [-40, -30, 7.0], [40, 40, 7.0], [120, 20, 9.0]]

func music(p: Vector3) -> String:
	var d := Vector2(p.x, p.z)
	if d.distance_to(Vector2(2, 8)) < 58.0: return "village"
	if p.z > 150.0: return "south"
	if d.distance_to(Vector2(26, -196)) < 105.0: return "north"
	if p.x < -140.0: return "west"
	if p.x > 112.0 and absf(p.z) < 110.0: return "east"
	return "field"
func air(p: Vector3) -> Dictionary: return {bamboo = 0.55 if music(p) == "east" else 0.0}
func air_of(p: Vector3, night_: bool, _hour: float) -> Array:
	var k := music(p)
	if p.y > 88.0: return ["snow", 0.8]
	if night_: return ["flies", {north = 0.75, east = 0.6, field = 0.4}.get(k, 0.2)]
	if Vector2(p.x + 66.0, p.z - 50.0).length() < 42.0: return ["ginkgo", 0.55]
	return {south = ["maple", 0.6], west = ["fluff", 0.7], east = ["green", 0.45], north = ["petals", 0.5], village = ["petals", 0.22]}.get(k, ["petals", 0.3])
