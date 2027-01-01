extends "res://dev/bot.gd"
# a close look at everybody in conversation: who=halmae,hunjang  hour=9  ask=1 (with answers to choose from)
func run() -> void:
	var who := "halmae,hunjang,beodeul,beomsoe,sori,bobusang,maru"; var hour := 9.0; var mood := "joy"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("who="): who = a.trim_prefix("who=")
		if a.begins_with("hour="): hour = float(a.trim_prefix("hour="))
		if a.begins_with("mood="): mood = a.trim_prefix("mood=")
	var tk: Talk = G.main.talk; G.main.calm = 9999.0
	for k in who.split(","):
		if not Npc.by.has(k): continue
		var n: Npc = Npc.by[k]; G.hero.teleport(n.global_position + Vector3(0, 0.2, 2.0), 0.0); G.world.set_hour(hour)
		if "ask=1" in OS.get_cmdline_user_args():
			tk.stage(n); await wait(1.4); tk.ask(k, "다섯 섬을 잇는 하늘배일세. 바람만 맞으면 어디든 데려다주지. 어디로 갈 텐가?", ["불의 섬으로 가자", "이 섬에 더 머물겠다", "하늘배 이야기를 듣는다"]); await wait(3.4); await shot("ask_" + k); tk._done(); await wait(0.3); tk.close(); await wait(1.0); continue
		tk.stage(n); await wait(1.4); tk.line(k, "바람이 좋은 날이구나.", mood); await wait(0.9); await shot("talk_" + k); tk._go.emit(); await wait(0.3); tk.close(); await wait(1.0)
