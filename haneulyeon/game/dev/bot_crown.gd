extends "res://dev/bot.gd"
# one picture per kind of tree with the camera under or inside its crown: the leaves must give way
func run() -> void:
	G.main.calm = 9999.0; var h := G.hero; var T: Trees = G.world.trees; var seen := {}
	for i in T.pos.size():
		if T._crown[T.kind[i]] == null: continue
		var n: String = T.names[T.kind[i]].rsplit("_", true, 1)[0]; var p := T.pos[i]
		if seen.has(n) or T.scl[i] < 0.95 or absf(G.world.height(p.x + 2.4, p.z + 2.4) - p.y) > 0.7 or G.world.water(p.x, p.z) > -90.0: continue
		seen[n] = p
	seen["giant"] = Vector3(T.giant[0], T.giant[1], T.giant[2])
	for n: String in seen:
		var p: Vector3 = seen[n]; var d := Vector3(-0.8, 0, -0.6); var s := Vector3(0.6, 0, -0.8); var q := p + d * 1.6 + s * 0.9
		if n == "giant": q = p + d * 5.0 + s * 2.0
		h.teleport(at(q.x, q.z), atan2(-d.x, -d.z)); G.rig.snap_to(h.global_position, h.face); await wait(0.7)
		var on := T._slots.filter(func(a): return a[0] != -1).size(); print(n, " ", p, " open ", on); await shot("c_" + n)
