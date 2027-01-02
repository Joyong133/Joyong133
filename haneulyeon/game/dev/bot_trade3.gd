extends "res://dev/bot_shop.gd"
# the trades of the third land after its tale: shop, anvil, oven, offerings, the lord of the mountain in the sun.   play=new land=l3
func prepare() -> void:
	for k in ["main", "mani", "gudeul", "daon", "soebi"]: G.st.quest.side[k] = 99
	G.st.lvl = 24; G.st.coin = 2000; G.st.food = 0; G.st.forge = 8; G.st.seeds = range(12)
	for k in ["l3_ended", "l3_clear", "l3_awake", "l3_fried", "l3_gloves"]: G.st.flags[k] = true
	G.st.party = ["hani", "danhwi", "mujin", "eunbyeol", "seolha", "yeoul", "hojin"]
func run() -> void:
	var h := G.hero; G.main.calm = 9999.0; await wait(1.0)
	var c: int = G.st.coin; check("shop", await visit("bobusang", [0, 3]) and G.st.food == 5 and G.st.coin == c - 40, "food %d coins %d" % [G.st.food, G.st.coin])
	c = G.st.coin; var f: int = G.st.forge; check("anvil", await visit("soebi", [0]) and int(G.st.forge) == f + 1 and G.st.coin == c - 60 - 50 * f, "forge %s coins %d" % [G.st.forge, G.st.coin])
	c = G.st.coin; var e: int = G.st.food; check("fried fish", await visit("gudeul", [0]) and G.st.food == e + 3 and G.st.coin == c - 20, "food %d coins %d" % [G.st.food, G.st.coin])
	var s0 := h.stam_max; check("offering: breath", await visit("mukeon", [0]) and h.stam_max > s0 + 10.0, "stamina %.0f -> %.0f" % [s0, h.stam_max])
	var m0 := h.max_hp(); check("offering: body", await visit("mukeon", [1]) and h.max_hp() > m0 * 1.05, "health %.0f -> %.0f" % [m0, h.max_hp()])
	for k in ["maru", "daon", "mani", "kkadong", "dongja", "makdong", "solne", "hojin"]: if Npc.by.has(k): check("a word with " + k, await visit(k, [] if k == "maru" else [1]), "")
	print("people ", Npc.by.keys())
	var w: Item = null; for i in Item.all: if i.get_script() and i.label.contains("산군"): w = i
	check("the lord of the mountain lies in the sun", w != null, w.label if w else "nobody")
	if w:
		h.teleport(w.global_position + Vector3(0, 0.3, 2.4), 0.0); await wait(0.6); var ready_ := w.ready_for(h); w.use(h); var n := 0; var t := 0.0
		while t < 30.0:
			await wait(0.4); t += 0.4
			if G.main.talk.open: n += 1
			elif n > 0: break
			tap("act")
		check("he talks", ready_ and n > 1 and not G.paused, "%.0f s" % t)
