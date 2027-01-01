class_name Places extends Node3D
## Puts everything that can be found, opened, fought or talked to on the island, and drives it.
var sotdae := {}
var chests: Array[Chest] = []
var camps: Array[Camp] = []
var picks: Array[Pick] = []
var lamps: Array[Lamp] = []
var npcs: Array[Npc] = []
var races: Array[Race] = []
var winds: Array[Wind] = []
var gate: Wind                  # the column that leads to the last place of the land
var lava: Lava
var dives: Array[Dive] = []
var raft: Raft
var life: Wildlife
var plume: Plume
var frost: Frost

func build() -> void:
	var w := G.world; var m := w.marks; var L := G.land
	for k: String in m.sotdae: var s := Sotdae.new(); add_child(s); var p: Array = m.sotdae[k]; s.setup(k, Vector3(p[0], p[1], p[2])); sotdae[k] = s
	for i in m.wind.size():
		var p: Array = m.wind[i]; var q := Wind.new(); add_child(q); q.setup(Vector3(p[0], p[1], p[2]), L.lift[i][0], L.lift[i][1], L.lift[i][2]); winds.append(q)
		if L.steam: q.steam()
	if L.gate >= 0: gate = winds[L.gate]; gate.show_on(G.st.lit.size() >= L.shrines.size())
	for i in m.camp.size(): var p: Array = m.camp[i]; var c := Camp.new(); add_child(c); c.setup(i, Vector3(p[0], p[1], p[2]), L.camps[i][0], L.camps[i][1]); camps.append(c)
	for i in L.wild.size(): var q: Array = L.wild[i]; var c := Camp.new(); add_child(c); c.wild = true; c.setup(20 + i, Vector3(q[0], Props.top(q[0], q[1], w.height(q[0], q[1]) + 8.0), q[1]), q[2], q[3]); camps.append(c)
	var near := L.guard
	for i in m.chest.size():
		var p: Array = m.chest[i]; var c := Chest.new(); add_child(c); var y := Props.top(p[0], p[2], p[1] + 2.5); c.setup(i, 2 if i in L.rich else (1 if near.has(i) or i in L.fine else 0), Vector3(p[0], y, p[2]), deg_to_rad(p[3] + 180.0)); chests.append(c)
		if near.has(i): c.camp = camps[near[i]]; camps[near[i]].chest = c
	_seeds(); _food()
	for a: Array in m.get("fire", []): var f := Flame.new(a[3], Color("ff923c"), true); add_child(f); f.position = Vector3(a[0], a[1], a[2]); f.visibility_range_end = 90.0
	for q in L.races: var r := Race.new(); add_child(r); r.setup(q); races.append(r)
	if m.has("lava"): lava = Lava.new(); add_child(lava); lava.build(m.lava)
	for i in m.get("dive", []).size(): var p: Array = m.dive[i]; var q := Dive.new(); add_child(q); q.setup(i, Vector3(p[0], p[1], p[2])); dives.append(q)
	if m.spot.has("raft") and G.world.moving.has("raft"): raft = Raft.new(); add_child(raft); raft.setup(m.spot.raft, L.ferry)
	if L.gulls.size() or L.dolphins: life = Wildlife.new(); add_child(life); life.build(L.gulls, L.dolphins)
	if L.cold: frost = Frost.new(); add_child(frost); frost.build()
	if L.plume.size(): plume = Plume.new(); add_child(plume); plume.setup(L.plume[0], L.plume[1], L.plume[2])
	var n: Dictionary = m.npc
	for k: String in L.folk: person(k, Vector3(n[k][0], n[k][1], n[k][2]), deg_to_rad(n[k][3] + 180.0))
	L.dress(self)

func person(k: String, p: Vector3, y: float, gear := true) -> Npc:
	if Npc.by.has(k): var o: Npc = Npc.by[k]; o.go(p, y); return o
	var q := Npc.new(); add_child(q); q.setup(k, p, y, gear); q._ground(); npcs.append(q); return q

func dismiss(k: String) -> void:
	if Npc.by.has(k): var o: Npc = Npc.by[k]; npcs.erase(o); Npc.by.erase(k); o.queue_free()

func _seeds() -> void:
	var l: Array[Vector3] = []; var w := G.world; var s: Dictionary = w.marks.spot; var L := G.land
	for i in L.islets: var p: Array = s["islet%d" % i]; l.append(Vector3(p[0] + 3.0, Props.top(p[0] + 3.0, p[2] + 2.0) + 1.2, p[2] + 2.0)); l.append(Vector3(p[0] - 5.0, Props.top(p[0] - 5.0, p[2] - 3.5) + 3.0, p[2] - 3.5))
	for h in L.houses: l.append(Vector3(h[0], Props.top(h[0], h[1]) + 1.1, h[1]))
	for i in winds.size():
		if i != L.gate: l.append(winds[i].position + Vector3(0, L.lift[i][0] - 4.0, 0))
	for q: Vector3 in L.high_seeds(): l.append(q)
	for q: Array in L.low_seeds(): l.append(Vector3(q[0], w.height(q[0], q[1]) + q[2], q[1]))
	for i in mini(l.size(), L.seeds):
		if i in G.st.seeds or float(i) in G.st.seeds: continue
		var q := Seed.new(); add_child(q); q.setup(i, l[i])

func _food() -> void:
	for a: Array in G.land.picks:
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
	for w in winds: w.tick(dt)
	if lava: lava.tick(dt)
	for p in dives: p.tick(dt)
	if raft: raft.tick(dt)
	if life: life.tick(dt)
	if frost: frost.tick(dt)
	var e := G.hero.global_position
	for p in picks: p.visible = p.global_position.distance_squared_to(e) < 2100.0
	for c in chests: c.visible = c.global_position.distance_squared_to(e) < 3900.0
