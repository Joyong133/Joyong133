extends "res://dev/bot.gd"
# looks at every piece of the interface: args  only=hud,wheel,menu,talk  tabs=0,1,2,3,4  who=danhwi,mujin   (play=new shows a log with something in it)
func prepare() -> void:
	for q in ["main:13", "south:2", "west:1", "north:99", "east:3", "sori:99", "beodeul:99", "beomsoe:1", "hunjang:99"]: G.st.quest.side[q.get_slice(":", 0)] = int(q.get_slice(":", 1))
	for f in ["regions", "east_open", "race_open"]: G.st.flags[f] = true
	G.st.party = Roster.ORDER.duplicate(); G.st.lvl = 8; G.st.chests = range(12); G.st.seeds = range(23)
func run() -> void:
	var h := G.hero; var only := "hud,wheel,menu,talk"; var tabs := "0,1,2,3,4"; var whos := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("only="): only = a.trim_prefix("only=")
		if a.begins_with("tabs="): tabs = a.trim_prefix("tabs=")
		if a.begins_with("who="): whos = a.trim_prefix("who=")
	G.st.food = 7; G.st.coin = 340; G.st.lvl = 5; G.st.lit = ["centre", "south"]; h.set_team(Roster.ORDER); h.revive_all(); h.energy.hani = 60.0; h.energy.mujin = 30.0; h.hp.danhwi = 200.0; h.energy.eunbyeol = 70.0
	for k in ["centre", "south"]: G.main.places.sotdae[k].lit = true; G.main.places.sotdae[k].beam.visible = true
	G.main.calm = 999.0
	if "hud" in only:
		h.teleport(at(4, 20), 0.0); G.rig.snap_to(h.global_position, 0.0); await wait(1.0); G.hud.feed("coin", "엽전 60냥", Color("ffd257")); G.hud.feed("food", "약과 2개", Color("ffdf9e")); G.hud.toast("흙의 기운이 돌아왔다", "은행나무 언덕  ·  솟대 1 / 5", "earth", 6.0); G.hud.hint([["jump", "벼랑 끝에서 뛰어내린 뒤, 공중에서 한 번 더 누르면 연이 펴집니다."], [["skill", "burst"], "기술로 기운을 묻힌 적을 다른 기운으로 치면 반응이 일어납니다."]], "", 20.0); h.stam = 60.0; h.hp.hani = 420.0; h.cd.hani = 3.4; await wait(0.9); h.stam = 60.0; await shot("hud"); await wait(5.0)
		h.teleport(Vector3(-10.5 + 1.2, 20, -13 + 1.6), PI); G.rig.snap_to(h.global_position, 0.3); await wait(0.8); await shot("prompt")
	if "wheel" in only:
		h.teleport(at(4, 20), 0.0); G.rig.snap_to(h.global_position, 0.0); await wait(0.6); btn["wheel"] = true; await wait(0.05); mv = Vector2(0.95, -0.4); await wait(0.10); await shot("wheel"); btn["wheel"] = false; mv = Vector2.ZERO; await wait(0.8); check("wheel swaps", h.cur != "hani", h.cur)
	if "menu" in only:
		h.teleport(at(4, 20), 0.0); G.rig.snap_to(h.global_position, 0.0); await wait(0.4); draws = 4; G.st.party = Roster.ORDER.duplicate()
		for i in tabs.split(",", false):
			G.main.menu.pick_ = "south"; G.main.menu.toggle(true, int(i)); await wait(0.6); await shot("menu" + i); G.main.menu.toggle(false); await wait(0.5); check("menu closes", not G.paused and not G.main.room_up(), "")
		for n in whos.split(",", false): G.main.menu.who = n; G.main.menu.toggle(true, 2); await wait(0.7); await shot("menu_" + n); G.main.menu.toggle(false); await wait(0.5)
