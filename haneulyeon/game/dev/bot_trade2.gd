extends "res://dev/bot_shop.gd"
# the trades of the second land after its tale: shop, grindstone, pearls, sweets, offerings.   play=new land=l2
func prepare() -> void:
	for k in ["main", "samchun", "seokdol", "deogi", "mongdol"]: G.st.quest.side[k] = 99
	G.st.lvl = 14; G.st.coin = 1000; G.st.food = 0; G.st.forge = 3; G.st.seeds = range(12); G.st.pearls = range(4)
	G.st.flags.l2_ended = true; G.st.flags.l2_gyul_done = true; G.st.party = ["hani", "danhwi", "mujin", "eunbyeol", "seolha", "yeoul"]
func run() -> void:
	var h := G.hero; G.main.calm = 9999.0; await wait(1.0)
	var c: int = G.st.coin; check("shop", await visit("bobusang", [0, 3]) and G.st.food == 5 and G.st.coin == c - 40, "food %d coins %d" % [G.st.food, G.st.coin])
	c = G.st.coin; var f: int = G.st.forge; check("grindstone", await visit("seokdol", [0]) and int(G.st.forge) == f + 1 and G.st.coin == c - 60 - 50 * f, "forge %s coins %d" % [G.st.forge, G.st.coin])
	check("four pearls are too few", await visit("deogi", []) and not G.flag("sumbi"), "")
	G.st.pearls = range(10); check("ten pearls: two charms", await visit("deogi", []) and G.flag("sumbi") and G.flag("shellcord") and not G.flag("dragonpearl"), "")
	G.st.pearls = range(16); check("all pearls: the third", await visit("deogi", []) and G.flag("dragonpearl"), "")
	c = G.st.coin; var e: int = G.st.food; check("sweets", await visit("samchun", [0]) and G.st.food == e + 3 and G.st.coin == c - 20, "food %d coins %d" % [G.st.food, G.st.coin])
	var s0 := h.stam_max; check("offering: breath", await visit("yeonhwa", [0]) and h.stam_max > s0 + 10.0, "stamina %.0f -> %.0f" % [s0, h.stam_max])
	var m0 := h.max_hp(); check("offering: body", await visit("yeonhwa", [1]) and h.max_hp() > m0 * 1.05, "health %.0f -> %.0f" % [m0, h.max_hp()])
	for k in ["maru", "halmang", "mongdol", "yeoul"]: if Npc.by.has(k): check("a word with " + k, await visit(k, [] if k == "maru" else [1]), "")
	print("people ", Npc.by.keys())
