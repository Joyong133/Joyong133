extends "res://dev/bot_pad.gd"
# questions in conversations, answered with pretended Quest controllers: X to talk, left stick to choose, A to confirm.  -- bot=bot_pad_shop play=new
func prepare() -> void:
	for q in ["main:13", "south:99", "west:99", "north:99", "east:99", "sori:99", "beodeul:99", "beomsoe:99", "hunjang:99"]: G.st.quest.side[q.get_slice(":", 0)] = int(q.get_slice(":", 1))
	G.st.party = Roster.ORDER.duplicate(); G.st.lvl = 10; G.st.lit = ["centre", "south", "north", "west", "east"]; G.st.coin = 1000; G.st.food = 0; G.st.forge = 1; G.st.seeds = range(12)
	for f in ["regions", "east_open", "ended", "bake", "race_open"]: G.st.flags[f] = true

func visit(k: String, picks: Array) -> bool:
	var h := G.hero; var tk := G.main.talk; var n: Npc = Npc.by[k]; h.teleport(n.global_position + Vector3(sin(n.face + PI), 0, cos(n.face + PI)) * 1.6, 0.0); await wait(0.4)
	if h.item != n: print("   prompt near %s is %s" % [k, h.item.label if h.item else "none"]); return false
	await press(L, "ax_button", 0.1); await until(func(): return tk.open and tk.box.visible, 4.0); var i := 0
	while tk.open and i < 60:
		i += 1
		if not tk._rows.is_empty():
			await until(func(): return tk.opts.visible, 8.0); var want: int = picks.pop_front() if picks.size() else tk._rows.size() - 1; var g := 0
			while tk._pick != want and g < 8: await press(L, "primary", 0.08, Vector2(0.1, -0.95 if want > tk._pick else 0.95)); g += 1
			print("   %s: %s  (%d steps)" % [k, tk._rows[tk._pick], g]); await press(R, "ax_button", 0.08)
		else: await press(R, "trigger", 0.08, 1.0)
		await wait(0.15)
	return await until(func(): return not tk.open and not G.paused, 3.0)

func run() -> void:
	var h := G.hero; G.main.calm = 9999.0; await wait(0.6)
	var c: int = G.st.coin; var good := await visit("bobusang", [0, 1, 3]); check("two things from the pedlar", good and G.st.food == 5 and G.st.flags.get("charm", false) and G.st.coin == c - 160, "food %d, coins %d" % [G.st.food, G.st.coin])
	c = G.st.coin; good = await visit("beomsoe", [0]); check("a sharper weapon from the smith", good and int(G.st.forge) == 2 and G.st.coin < c, "forge %s, coins %d" % [G.st.forge, G.st.coin])
	c = G.st.coin; good = await visit("beodeul", [1]); check("only looking at the bakery", good and G.st.coin == c and G.st.food == 5, G.st.coin); good = await visit("beodeul", [0]); check("three cakes", good and G.st.food == 8 and G.st.coin == c - 20, "food %d, coins %d" % [G.st.food, G.st.coin])
	h.hp[h.cur] = 100.0; var f: int = G.st.food; await press(L, "by_button", 0.1); await wait(0.5); await click(G.main.menu, "가방"); await wait(0.3); await click(G.main.menu, "약과 먹기"); await wait(0.3); check("a cake from the bag", G.st.food == f - 1 and h.hp[h.cur] > 100.0, [G.st.food, h.hp[h.cur]]); await press(L, "by_button", 0.1); await wait(0.4)
	XRServer.remove_tracker(L); XRServer.remove_tracker(R)
