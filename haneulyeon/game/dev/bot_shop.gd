extends "res://dev/bot.gd"
# buys, forges and trains in the village.  -- bot=bot_shop play=new
func prepare() -> void:
	for q in ["main:13", "south:99", "west:99", "north:99", "east:99", "sori:99", "beodeul:99", "beomsoe:99", "hunjang:99"]: G.st.quest.side[q.get_slice(":", 0)] = int(q.get_slice(":", 1))
	G.st.party = Roster.ORDER.duplicate(); G.st.lvl = 10; G.st.lit = ["centre", "south", "north", "west", "east"]; G.st.coin = 1000; G.st.food = 0; G.st.forge = 1; G.st.seeds = range(12)
	for f in ["regions", "east_open", "ended", "bake", "race_open"]: G.st.flags[f] = true
func visit(k: String, picks: Array) -> bool:
	## talks to a villager, answering questions with the given choices
	var t := 0.0; var tk: Talk = G.main.talk; var h := G.hero; var n: Npc = Npc.by[k]; var p := n.global_position; h.teleport(p + Vector3(sin(n.face + PI), 0, cos(n.face + PI)) * 1.6, 0.0); await wait(0.4)
	if h.item == null or h.item != n: print("   prompt near %s is %s" % [k, h.item.label if h.item else "none"])
	G.quest.story.chat(n, h); await wait(0.6); var said := 0.0
	while tk.open and t < 60.0:
		t += get_process_delta_time(); said += get_process_delta_time()
		if tk._want > 0.0 and tk.box.visible and said > 0.35:
			said = 0.0
			if tk._rows.size(): tk._pick = picks.pop_front() if picks.size() else tk._rows.size() - 1; print("   %s: %s" % [k, tk._rows[tk._pick]])
			tk._go.emit()
		await frame()
	await wait(0.6); return not tk.open and not G.paused and h.state == Hero.GROUND
func run() -> void:
	var h := G.hero; G.main.calm = 9999.0; await wait(1.0)
	var c: int = G.st.coin; var ok1 := await visit("bobusang", [0, 1, 1, 2, 3]); check("shop", ok1 and G.st.food == 5 and G.st.flags.get("charm", false) and h.buffs.has("power") and G.st.coin == c - 220, "food %d, coins %d" % [G.st.food, G.st.coin])
	c = G.st.coin; var a0 := h.atk() if not h.buffs.has("power") else h.atk() / 1.25; var ok2 := await visit("beomsoe", [0]); h.buffs.erase("power"); check("smith", ok2 and int(G.st.forge) == 2 and G.st.coin == c - 110 and h.atk() > a0 * 1.03, "forge %s, coins %d, atk %.1f -> %.1f" % [G.st.forge, G.st.coin, a0, h.atk()])
	var s0 := h.stam_max; var ok3 := await visit("hunjang", [0]); check("training: breath", ok3 and h.stam_max > s0 + 10.0 and int(G.st.offer) == 1, "stamina %.0f -> %.0f" % [s0, h.stam_max])
	var m0 := h.max_hp(); var ok4 := await visit("hunjang", [1]); check("training: health", ok4 and h.max_hp() > m0 * 1.05 and int(G.st.offer) == 2, "health %.0f -> %.0f" % [m0, h.max_hp()])
	var ok5 := await visit("hunjang", [0]); check("training: not enough stars", ok5 and int(G.st.offer) == 2, G.st.seeds.size())
	c = G.st.coin; var ok6 := await visit("beodeul", [0]); check("bakery", ok6 and G.st.food == 8 and G.st.coin == c - 20, "food %d coins %d" % [G.st.food, G.st.coin])
	G.st.coin = 5; var ok7 := await visit("bobusang", [0, 3]); check("no money, no goods", ok7 and G.st.food == 8 and G.st.coin == 5, "food %d coins %d" % [G.st.food, G.st.coin])
	for k in ["halmae", "sori"]: var good := await visit(k, []); check("a word with " + k, good, "")
	for k in ["mujin", "danhwi", "seolha", "eunbyeol"]: if Npc.by.has(k): var good := await visit(k, []); check("a word with " + k, good, "")
	print("villagers ", Npc.by.keys())
