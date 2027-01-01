extends Land
## 2장: 영등섬, an island that holds a sea of its own, with a mountain of fire.

func _init() -> void:
	n = 2; ko = "영등섬"; sub = "불과 물결의 섬"; about = "가운데에 바다를 품은 화산섬. 바람이 끊긴 뒤로 불머리오름이 밤낮으로 불을 뿜는다."
	layers = [16.0, 17.0, 22.0]; beach = Vector2(23, 17.35); strata = Vector2(0.85, 0.21); middle = Vector2(-100, 44); lvl = 12; gate = 1
	flowers = [["ffe23a", "e8a81e"], ["ffd21e", "d98a1e"], ["ffffff", "ffd34a"], ["ffeb70", "e8a81e"]]; bloom = 2.6; stalk = 1.35
	shrines = {sea = ["해녀바위", "물의 솟대", 4], wood = ["동백숲", "나무의 솟대", 0], field = ["유채벌", "흙의 솟대", 2], pillar = ["주상절리", "쇠의 솟대", 3], fire = ["불머리오름", "불의 솟대", 1]}
	rank = ["sea", "wood", "field", "pillar", "fire"]
