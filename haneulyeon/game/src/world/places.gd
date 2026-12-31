class_name Places extends Node3D
## Puts everything that can be found, opened, fought or talked to on the island, and drives it.
const SEEDS := 60
const CAMPS := [[[["goblin", 4], ["goblin", 3], ["goblin", 4]], 1], [[["goblin", 1], ["goblin", 0], ["mask", 1]], 3], [[["boar", 3], ["boar", 3], ["boar", 2]], 3], [[["mask", 1], ["mask", 1], ["goblin", 1]], 2],
	[[["mask", 1], ["goblin", 2], ["goblin", 1]], 2], [[["general", 2], ["goblin", 3]], 5], [[["brute", 0], ["goblin", 0], ["mask", 3]], 5]]
# loose bands along the ways: x, z, band, level
const WILD := [[-150, 34, [["boar", 3], ["boar", 3]], 2], [58, -62, [["goblin", 0], ["goblin", 4]], 2], [22, 92, [["boar", 2], ["boar", 1]], 2], [104, -116, [["mask", 0], ["mask", 3]], 3], [178, 44, [["goblin", 0], ["goblin", 0], ["mask", 0]], 4],
	[160, -150, [["general", 3], ["mask", 4]], 6], [150, 190, [["goblin", 1], ["goblin", 2], ["goblin", 3]], 3], [-96, 40, [["goblin", 2]], 1], [70, 160, [["mask", 1], ["goblin", 1]], 3], [-200, 100, [["boar", 3], ["goblin", 3]], 4], [-60, -160, [["mask", 4], ["goblin", 4], ["goblin", 4]], 4]]
const LIFT := {0: 44.0, 1: 44.0, 2: 58.0, 3: 150.0, 4: 98.0, 5: 60.0, 6: 72.0, 7: 48.0, 8: 56.0, 9: 78.0}
const HOUSES := [[-17, -22], [21, -23], [37, -13], [18, 41], [-14, 42], [-37, 24], [-37, -10], [8, 190], [49.5, -28], [-53, 61], [-34, -196], [92, -222], [184, 62], [-231, 6]]
const FRUIT := [[-6, 30], [25, 26], [-27, 12], [44, 12], [-48, 40], [-88, 30], [76, 12], [-4, 74], [-30, 92], [34, -52], [6, -84], [-14, 208], [28, 206], [-118, 24], [100, 40], [-180, 24]]
const FUNGI := [[-60, -124], [-40, -150], [60, -112], [96, -170], [-88, -96], [130, -160], [-110, -108], [16, -130], [150, 20], [176, 10], [170, 70], [196, 30], [-26, 226], [40, 236], [-80, 214], [-6, -58]]

var sotdae := {}
var chests: Array[Chest] = []
var camps: Array[Camp] = []
var picks: Array[Pick] = []
var lamps: Array[Lamp] = []
var npcs: Array[Npc] = []
var races: Array[Race] = []
var winds: Array[Wind] = []
var gate: Wind                  # the column that leads to the sky altar

func build() -> void:
	var w := G.world; var m := w.marks
	for k: String in m.sotdae: var s := Sotdae.new(); add_child(s); var p: Array = m.sotdae[k]; s.setup(k, Vector3(p[0], p[1], p[2])); sotdae[k] = s
	for i in m.wind.size():
		var p: Array = m.wind[i]; var q := Wind.new(); add_child(q); q.setup(Vector3(p[0], p[1], p[2]), LIFT[i], 15.0 if i == 3 else 9.0, 3.4 if i != 3 else 5.0); winds.append(q)
	gate = winds[3]; gate.show_on(G.st.lit.size() >= 5)
	for i in m.camp.size(): var p: Array = m.camp[i]; var c := Camp.new(); add_child(c); c.setup(i, Vector3(p[0], p[1], p[2]), CAMPS[i][0], CAMPS[i][1]); camps.append(c)
	for i in WILD.size(): var q: Array = WILD[i]; var c := Camp.new(); add_child(c); c.wild = true; c.setup(20 + i, Vector3(q[0], Props.top(q[0], q[1], w.height(q[0], q[1]) + 8.0), q[1]), q[2], q[3]); camps.append(c)
	var near := {4: 0, 5: 1, 6: 2, 9: 3, 16: 4, 17: 5, 18: 6}
	for i in m.chest.size():
		var p: Array = m.chest[i]; var c := Chest.new(); add_child(c); var y := Props.top(p[0], p[2], p[1] + 2.5); c.setup(i, 2 if i in [8, 25, 29, 26, 3] else (1 if near.has(i) or i in [2, 7, 13, 21, 22, 23, 27] else 0), Vector3(p[0], y, p[2]), deg_to_rad(p[3] + 180.0)); chests.append(c)
		if near.has(i): c.camp = camps[near[i]]; camps[near[i]].chest = c
	_seeds(); _food()
	for q in Race.LIST: var r := Race.new(); add_child(r); r.setup(q); races.append(r)
	var n: Dictionary = m.npc
	for k: String in ["halmae", "hunjang", "beodeul", "beomsoe", "sori", "bobusang"]: person(k, Vector3(n[k][0], n[k][1], n[k][2]), deg_to_rad(n[k][3] + 180.0))

func person(k: String, p: Vector3, y: float, gear := true) -> Npc:
	if Npc.by.has(k): var o: Npc = Npc.by[k]; o.go(p, y); return o
	var q := Npc.new(); add_child(q); q.setup(k, p, y, gear); q._ground(); npcs.append(q); return q

func dismiss(k: String) -> void:
	if Npc.by.has(k): var o: Npc = Npc.by[k]; npcs.erase(o); Npc.by.erase(k); o.queue_free()

func _seeds() -> void:
	var l: Array[Vector3] = []; var w := G.world; var s: Dictionary = w.marks.spot
	for i in 10: var p: Array = s["islet%d" % i]; l.append(Vector3(p[0] + 3.0, Props.top(p[0] + 3.0, p[2] + 2.0) + 1.2, p[2] + 2.0)); l.append(Vector3(p[0] - 5.0, Props.top(p[0] - 5.0, p[2] - 3.5) + 3.0, p[2] - 3.5))
	for h in HOUSES: l.append(Vector3(h[0], Props.top(h[0], h[1]) + 1.1, h[1]))
	for i in winds.size():
		if i != 3: l.append(winds[i].position + Vector3(0, LIFT[i] - 4.0, 0))
	l.append(Vector3(-118, w.height(-118, -166) + 1.6, -166)); l.append(Vector3(-71, w.height(-71, 45) + 24.0, 45)); l.append(Vector3(-2, 13.0, 141)); l.append(Vector3(25.5, 27.0, -169)); l.append(Vector3(160, Props.top(160, -174) + 1.3, -174)); l.append(Vector3(58, Props.top(58, 1) + 1.4, 1)); l.append(Vector3(49.5, Props.top(49.5, -136.5) + 1.4, -136.5))
	for q in [[-150, 150, 3.0], [230, 40, 1.6], [-240, -60, 1.6], [92, 240, 1.6], [-90, 176, 6.0], [206, -110, 1.6], [130, -60, 8.0], [-40, -30, 7.0], [40, 40, 7.0], [120, 20, 9.0]]: l.append(Vector3(q[0], w.height(q[0], q[1]) + q[2], q[1]))
	for i in mini(l.size(), SEEDS):
		if i in G.st.seeds or float(i) in G.st.seeds: continue
		var q := Seed.new(); add_child(q); q.setup(i, l[i])

func _food() -> void:
	for a: Array in [[FRUIT, "basket", "감 담기"], [FUNGI, "songi", "송이 캐기"]]:
		for q: Array in a[0]:
			var y := G.world.height(q[0], q[1])
			if y < -900.0: continue
			var k := Pick.new(); add_child(k); k.setup(a[1], Vector3(q[0], Props.top(q[0], q[1], y + 1.0), q[1]), a[2]); picks.append(k)

func tick(dt: float) -> void:
	G.hero.wind = Wind.at(G.hero.global_position)
	for s: Seed in Seed.all.duplicate(): s.tick(dt)
	for c in camps: c.tick(dt)
	for n in npcs: n.tick(dt)
	for l in lamps: l.tick(dt)
	for r in races: r.tick(dt)
	for p in picks: p.tick(dt)
	var e := G.hero.global_position
	for p in picks: p.visible = p.global_position.distance_squared_to(e) < 3600.0
	for c in chests: c.visible = c.global_position.distance_squared_to(e) < 10000.0
