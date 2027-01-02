extends "res://dev/bot_save.gd"
# in the middle of the second or third land: save, back to the title, go on.   play=title land=l2 [step=12]
const OF := {l2 = {lit = ["sea", "wood"], place = Vector2(-120, 100), who = "yeoul"}, l3 = {lit = ["lake", "spring", "birch"], place = Vector2(-112, 97), who = "hojin"}}
static var land := "l2"
func step() -> int:
	for a in OS.get_cmdline_user_args(): if a.begins_with("step="): return int(a.trim_prefix("step="))
	return 12
func prepare() -> void:
	if phase: return
	land = G.land.id; G.st.quest.side["main"] = step(); G.st.lvl = 13 if land == "l2" else 24; G.st.coin = 321; G.st.food = 4; G.st.lit = OF[land].lit.duplicate(); G.st.pearls = range(3); G.st.chests = [2, 5]; G.st.seeds = [1, 9]; Crew.meet(OF[land].who)
func people() -> String:
	var l := []; for k: String in Npc.by: var p: Vector3 = Npc.by[k].global_position; l.append("%s %d %d" % [k, p.x, p.z])
	l.sort(); return ", ".join(l)
func run() -> void:
	await wait(1.5); G.main.calm = 9999.0
	if phase == 0:
		for f in [G.SAVE, G.SAVE + ".old"]: if FileAccess.file_exists(f): DirAccess.remove_absolute(f)
		land = G.land.id; G.reset(); G.enter(land); G.st.begun = true; G.save(); G.main.title.show_page("main"); await wait(0.2); await press("이어하기"); await wait(1.0); G.main.calm = 9999.0
		G.hero.teleport(at(OF[land].place.x, OF[land].place.y), 1.0); await wait(1.5); G.hero.swap(OF[land].who, true); G.world.set_hour(18.2); await wait(0.5); G.save(); was = snap(); was.pearls = str(G.st.pearls); was.people = people(); phase = 1; G.main.to_title(); await wait(30.0); return
	check("back on the title", G.main.title.on and not G.main.playing); check("이어하기 is offered", "이어하기" in words(G.main.title.root), words(G.main.title.root)); await press("이어하기"); check("continued", G.main.playing); await wait(2.0); var now := snap()
	for k: String in KEYS:
		if k == "hour": check("same hour", absf(float(now[k]) - float(was[k])) < 0.3, "%s %s" % [was[k], now[k]])
		else: check("same " + k, _same(now[k], was[k]), "" if _same(now[k], was[k]) else "%s  now %s" % [was[k], now[k]])
	check("same land", G.st.land == land and G.land.id == land, G.st.land); check("same place", now.pos.distance_to(was.pos) < 1.0, now.pos); check("the newcomer in front", OF[land].who in G.hero.team, G.hero.team); check("same pearls", _same(str(G.st.pearls), was.pearls), G.st.pearls)
	check("everybody in the right place", people() == was.people, "\n     %s\n     %s" % [was.people, people()]); check("the main line goes on", G.quest.line("main").i == step(), "%d %s" % [G.quest.line("main").i, G.quest.line("main").goal])
