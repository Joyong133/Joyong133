extends "res://dev/bot.gd"
# the diver among the others: the page of the party, the wheel with her face, diving seen from behind and through her eyes.   play=free land=l2
func run() -> void:
	var h := G.hero; var menu: Menu = G.main.menu; G.main.calm = 9999.0; G.st.joined = ["danhwi", "mujin", "eunbyeol", "seolha", "yeoul"]; var l: Array = ["hani", "danhwi", "mujin", "eunbyeol", "yeoul"]; G.st.party = l.duplicate(); h.set_team(l); h.revive_all(); h._swap = 0.0; G.st.food = 3; G.st.coin = 300; G.st.pearls = ["0", "1", "2"]
	h.swap("yeoul", true); h.teleport(at(-93, 47), 0.3); G.rig.snap_to(h.global_position, 0.3); G.world.set_hour(9.5); await wait(0.8); await shot("walk")
	menu.who = "yeoul"; menu.toggle(true, 2); await wait(1.6); await shot("party"); menu.who = "hani"; menu.show_tab(2); await wait(1.2); await shot("party_h"); menu.show_tab(0); await wait(0.8); await shot("map"); menu.show_tab(3); await wait(0.6); await shot("bag"); menu.show_tab(1); await wait(0.6); await shot("quests"); menu.toggle(false); await wait(0.8)
	btn.wheel = true; await wait(0.5); await shot("wheel"); btn.wheel = false; await wait(0.4)
	var p := Vector3(14, 13.2, 62); h.teleport(p, 0.0); G.rig.snap_to(p, 0.0); await wait(1.2); await shot("swim", Vector3.INF, 70.0)
	btn.dash = true; await wait(0.9); await shot("dive_a", Vector3.INF, 70.0); await wait(0.8); await shot("dive_b", Vector3.INF, 70.0); btn.dash = false; await wait(0.4)
	G.opt.view = "first"; G.main.apply(); await wait(0.5); await shot("first", Vector3.INF, 80.0); btn.dash = true; await wait(1.2); await shot("first_dive", Vector3.INF, 80.0); btn.dash = false; G.opt.view = "third"; G.main.apply()
	G.save(); var s: Dictionary = G.st; check("saved with her in the party", "yeoul" in s.party and "yeoul" in s.joined, str(s.party))
