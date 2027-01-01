extends "res://dev/bot.gd"
# play, save, back to the title, continue; then a damaged file.   -- bot=bot_save play=title
static var phase := 0
static var was := {}
const KEYS := ["lvl", "exp", "coin", "food", "lit", "party", "seeds", "chests", "flags", "quest", "hour", "breath"]
func press(text: String, tmax := 20.0) -> void:
	var t: Title = G.main.title; var p := Vector2(-1, -1)
	for b in t.root.find_children("", "Button", true, false): if b.text == text and not b.is_queued_for_deletion(): p = b.get_global_rect().get_center()
	t.bot_point = p; await wait(0.2); t.bot_press = true; await wait(0.15); t.bot_press = false; var s := 0.0
	while not G.main.playing and s < tmax: await frame(); s += get_process_delta_time()
func words(n: Node) -> Array:
	var l := []; for b in n.find_children("", "Button", true, false): if not b.is_queued_for_deletion(): l.append(b.text)
	return l
func snap() -> Dictionary:
	var d := {}; for k: String in KEYS: d[k] = JSON.stringify(G.st.get(k))
	d.hour = str(G.world.hour); d.pos = G.hero.safe_pos; d.cur = G.hero.cur; d.opt = JSON.stringify(G.opt); return d
func run() -> void:
	await wait(1.5); G.main.calm = 9999.0
	if phase == 0:
		for f in [G.SAVE, G.SAVE + ".old"]: if FileAccess.file_exists(f): DirAccess.remove_absolute(f)
		G.main.title.show_page("main"); await wait(0.2); check("without a save there is no 이어하기", not "이어하기" in words(G.main.title.root), words(G.main.title.root)); await press("새로 시작"); check("new game", G.main.playing); G.main.talk.auto = true
		var t := 0.0
		while (G.paused or G.main.talk.open or G.quest.story._busy) and t < 60.0: await frame(); t += get_process_delta_time()
		await wait(1.0); G.st.party = ["hani", "mujin", "seolha"]; G.st.joined = {l1 = ["mujin", "seolha"]}; G.hero.set_team(Crew.row()); G.st.lvl = 7; G.st.exp = 33; G.st.coin = 123; G.st.food = 5; G.st.lit = ["centre", "north"]; G.st.seeds = [3, 8, 21]; G.st.chests = [2, 4]; G.set_flag("regions"); G.st.breath = 2; G.opt.music = 0.35; G.opt.dist = 4.6; G.opt.turn = "smooth"
		G.hero.teleport(at(-96, 12), 1.0); await wait(1.5); G.world.set_hour(20.4); await wait(0.5); was = snap(); phase = 1; print("   ", was); G.main.to_title(); await wait(30.0); return
	if phase == 1:
		check("back on the title", G.main.title.on and not G.main.playing); check("이어하기 is offered", "이어하기" in words(G.main.title.root), words(G.main.title.root)); await press("이어하기"); check("continued", G.main.playing); await wait(1.5); var now := snap()
		for k: String in KEYS:
			if k == "hour": check("same hour", absf(float(now[k]) - float(was[k])) < 0.3, "%s %s" % [was[k], now[k]])
			else: check("same " + k, _same(now[k], was[k]), "" if _same(now[k], was[k]) else "%s  now %s" % [was[k], now[k]])
		check("same place", now.pos.distance_to(was.pos) < 1.0, now.pos); check("same settings", _same(now.opt, was.opt), now.opt); check("team in the field", G.hero.team.size() == 3, G.hero.team); check("the main line goes on", G.quest.line("main").i == G.st.quest.main or G.st.quest.side.get("main", 0) == G.quest.line("main").i, G.quest.line("main").i)
		G.save(); G.save(); var f := FileAccess.open(G.SAVE, FileAccess.WRITE); f.store_string("{\"st\": {\"lvl\": 7, \"co"); f.close(); check("a file cut off half way: the older one serves", G.saved_game() and int(G._read().st.lvl) == 7, G._read().get("st", {}).get("lvl"))
		for q in [G.SAVE, G.SAVE + ".old"]: DirAccess.remove_absolute(q)
		check("no file at all is no error", not G.has_save() and not G.saved_game())
func _same(a: String, b: String) -> bool: return norm(JSON.parse_string(a)) == norm(JSON.parse_string(b))
func norm(v: Variant) -> String: return JSON.stringify(v, "", true)
