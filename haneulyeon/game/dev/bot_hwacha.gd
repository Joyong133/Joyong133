extends "res://dev/bot.gd"
# what one volley of a fire cart does to the beasts of the snow.   play=free land=l3
func run() -> void:
	G.st.lvl = 22; G.main.calm = 60.0; var h := G.hero; h.revive_all(); var c := at(34, 48); print("atk ", h.atk())
	for band: Array in [["wolf", "wolf", "wolf", "wolf"], ["snowball", "snowball", "snowball", "snowball"], ["jangseung", "jangseung"], ["alpha", "wolf", "wolf"]]:
		var w := Hwacha.put(c, PI); h.teleport(c + Vector3(0, 0, 2.0), 0.0); var l := []
		for i in band.size(): var f := Foe.spawn(band[i], 3 if band[i] != "snowball" else 4, 22, at(34 + (i - band.size() * 0.5) * 2.0, 37.0 - i), 0.0); f.info = f.info.duplicate(); f.info.spd = 0.01; l.append(f)
		await wait(0.5); w.use(h); await wait(3.6); print(band, "  ", " ".join(l.map(func(f): return "%.0f%%" % (100.0 * (f.hp if is_instance_valid(f) and f.alive() else 0.0) / (f.hp_max if is_instance_valid(f) else 1.0)))), "  hp_max ", l[0].hp_max if is_instance_valid(l[0]) else 0)
		for f in l: if is_instance_valid(f): f.remove()
		w.queue_free(); await wait(0.5)
	check("volley", true)
