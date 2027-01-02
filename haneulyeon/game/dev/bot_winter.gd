extends "res://dev/bot.gd"
# the beasts of the snow: what they look like at rest and in every blow, and whether the blows land.   play=free land=l3 only=wolf|alpha|post|snow
var o := Vector3.ZERO
func put(k: String, e: int, x: float, z: float, a := PI) -> Winter: var f: Winter = Foe.spawn(k, e, 22, at(o.x + x, o.z + z), a); return f

func life() -> float: return G.hero.hp[G.hero.cur]

func blow(f: Winter, i: int, n: String, times: Array, cam: Vector3, from := Vector3(0, 0, -3.0)) -> void:
	## one move, seen from the side at the given seconds after it began
	var h := G.hero; h.teleport(at(f.global_position.x + from.x, f.global_position.z - from.z), 0.0); h._inv = 0.0; h.revive_all(); f.st.clear(); f.hp = f.hp_max; f.face = PI; f._face(PI); await wait(0.25); var hp0 := life(); var w0 := Frost.on.of(h.cur); f._start(f.info.moves[i]); var t := 0.0
	for j in times.size():
		while t < times[j]: await get_tree().process_frame; t += get_process_delta_time()
		await shot("%s_%d" % [n, j], cam)
	while f.state in [Foe.WIND, Foe.BLOW, Foe.CHARGE] and t < 5.0: await get_tree().process_frame; t += get_process_delta_time()
	check(n + " lands on someone who stands still", life() < hp0 or n == "howl", "%.0f of %.0f, warmth %.0f to %.0f" % [hp0 - life(), h.max_hp(), w0, Frost.on.of(h.cur)])

func run() -> void:
	var h := G.hero; var only := "wolf"
	for a in OS.get_cmdline_user_args(): if a.begins_with("only="): only = a.trim_prefix("only=")
	G.main.calm = 9999.0; G.st.joined = ["danhwi", "mujin", "eunbyeol", "seolha", "yeoul", "hojin"]; var l: Array = ["hani", "danhwi", "mujin", "hojin", "seolha"]; G.st.party = l.duplicate(); h.set_team(l); h.revive_all(); h._swap = 0.0; G.world.set_hour(10.0)
	o = at(34, 40); h.teleport(at(o.x, o.z + 6.0), 0.0); G.rig.snap_to(h.global_position, 0.0); await wait(0.6); var cam := Vector3(4.6, 1.7, -0.6)
	match only:
		"wolf":
			var w: Array = [put("wolf", 4, -3.0, -4.0), put("wolf", 4, 0.0, -5.5), put("wolf", 4, 2.6, -4.2), put("wolf", 3, 5.0, -6.0)]; var po := ["sit", "lie", "sleep", ""]
			for i in 4: w[i].beast.pose = po[i]; w[i]._nap = 99.0
			await wait(1.2); await shot("rest"); for i in 3: w[i + 1].remove()
			await blow(w[0], 0, "pounce", [0.50, 0.74, 0.88, 0.99], cam, Vector3(0, 0, -4.5)); await blow(w[0], 1, "bite", [0.34, 0.50, 0.62], cam, Vector3(0, 0, -2.0))
			w[0].remove(); G.main.calm = 0.0; w = Camp.new().foes; w = [put("wolf", 4, -4.0, -9.0), put("wolf", 4, 0.0, -11.0), put("wolf", 4, 4.0, -9.0), put("wolf", 4, 2.0, -12.0)]; for f: Foe in w: f.brood = w
			h.teleport(at(o.x, o.z + 2.0), 0.0); G.rig.snap_to(h.global_position, 0.0); for f: Foe in w: f.alarm()          # as their camp does
			var seen := 0.0; var hurt := 0; var hp0 := life()
			for i in 6: await wait(1.5); await shot("hunt%d" % i); if life() < hp0: hurt += 1; hp0 = life()
			check("the pack hunts", hurt > 0, "%d hurts in 9 s, %.0f%% left" % [hurt, 100.0 * life() / h.max_hp()]); var far := 0.0
			for f: Foe in w: far = maxf(far, f.global_position.distance_to(h.global_position))
			check("it stays close", far < 14.0, ", ".join(w.map(func(f): return "state %d %.1f m home %.1f" % [f.state, f.global_position.distance_to(h.global_position), f.home.distance_to(h.global_position)])))
			for f: Foe in w: Hit.on(h, f, 400.0, -1)
			await wait(0.5); await shot("dead"); await wait(1.5); var left := w.filter(func(f): return is_instance_valid(f)).size(); check("gone", left == 0, left)          # a pack that lives near may have woken up meanwhile
		"alpha":
			var a := put("alpha", 4, 0, -4.0); var w := [a, put("wolf", 4, -3.0, -6.0), put("wolf", 4, 3.0, -6.0)]; for f: Foe in w: f.brood = w
			await wait(1.0); await shot("rest"); await blow(a, 3, "howl", [0.3, 0.8, 1.6], cam * 1.3, Vector3(0, 0, -6.0))
			await blow(a, 0, "pounce", [0.60, 0.95, 1.18], cam * 1.3, Vector3(0, 0, -6.0)); await blow(a, 2, "breath", [0.7, 1.1, 1.5, 1.9], cam * 1.3, Vector3(0, 0, -4.5)); await blow(a, 1, "bite", [0.42, 0.62], cam * 1.3, Vector3(0, 0, -2.6))
		"post":
			var a := put("jangseung", 4, 0, -4.0); await wait(0.8); await shot("rest"); h.teleport(at(a.global_position.x + 2.2, a.global_position.z + 2.6), 0.0); await wait(0.3); await shot("near", Vector3(-1.4, 1.6, 2.4))
			await blow(a, 0, "stomp", [0.55, 0.95, 1.26], cam * 1.3, Vector3(0, 0, -5.0)); await blow(a, 1, "fall", [0.6, 0.92, 1.05, 1.15, 1.6, 2.6], cam * 1.3, Vector3(0, 0, -2.4)); await blow(a, 2, "shards", [0.6, 0.82, 0.95], cam * 1.4, Vector3(0, 0, -6.5))
			h.swap("danhwi", true); h.teleport(at(a.global_position.x, a.global_position.z + 1.9), 0.0); a.hp_max *= 20.0; a.hp = a.hp_max; var i0 := a.ice; var hp0 := a.hp; Hit.on(h, a, 1.0, -1); var cold := hp0 - a.hp; await wait(0.1); for i in 3: Hit.on(h, a, 1.0, G.FIRE); await wait(0.12)
			await shot("broken", Vector3(3.4, 1.8, 2.4)); hp0 = a.hp; Hit.on(h, a, 1.0, -1); check("ice breaks under fire", a.ice <= 0.0 and a.st.has("stun"), a.ice); check("ice holds blows off", cold < (hp0 - a.hp) * 0.6, "%.0f then %.0f" % [cold, hp0 - a.hp]); await wait(1.0); await shot("limp", Vector3(3.4, 1.8, 2.4)); a._ice_t = 0.2; await wait(3.6); check("the ice comes back", a.ice > 0.0, a.ice)
			a.hp = 1.0; Hit.on(h, a, 1.0, -1); await wait(0.5); await shot("dead", Vector3(3.4, 1.8, 2.4)); await wait(1.5); check("gone", G.foes.is_empty(), G.foes.size())
		"snow":
			var a := put("snowball", 4, 0, -4.0); var b := put("snowball", 4, 2.0, -5.0); a.brood = [a]; await wait(1.0); await shot("rest"); h.teleport(at(a.global_position.x - 0.5, a.global_position.z + 1.8), 0.0); await wait(0.3); await shot("near", Vector3(-1.2, 1.5, 1.6)); b.remove()
			await blow(a, 0, "roll", [0.6, 0.9, 1.2], cam, Vector3(0, 0, -6.0)); await blow(a, 1, "toss", [0.5, 0.75, 1.0], cam, Vector3(0, 0, -5.0))
			h.teleport(at(a.global_position.x, a.global_position.z + 2.2), 0.0); Hit.on(h, a, 400.0, 1); await wait(0.35); await shot("split", Vector3(2.8, 1.6, 2.2)); check("breaks into two", a.brood.size() == 3, a.brood.size()); await wait(1.4); await shot("split2", Vector3(2.8, 1.6, 2.2))
			for f: Foe in G.foes.duplicate(): Hit.on(h, f, 400.0, 1)
			await wait(2.0); check("and the two to nothing", G.foes.is_empty(), G.foes.size())
