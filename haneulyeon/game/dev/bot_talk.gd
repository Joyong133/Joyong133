extends "res://dev/bot.gd"
# a close look at everybody in conversation: who=halmae,hunjang  hour=9
func run() -> void:
	var who := "halmae,hunjang,beodeul,beomsoe,sori,bobusang"; var hour := 9.0; var mood := "joy"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("who="): who = a.trim_prefix("who=")
		if a.begins_with("hour="): hour = float(a.trim_prefix("hour="))
		if a.begins_with("mood="): mood = a.trim_prefix("mood=")
	var tk: Talk = G.main.talk; G.main.calm = 9999.0
	for k in who.split(","):
		if not Npc.by.has(k): continue
		var n: Npc = Npc.by[k]; G.hero.teleport(n.global_position + Vector3(0, 0.2, 2.0), 0.0); G.world.set_hour(hour)
		tk.stage(n); await wait(1.4); tk.line(k, "바람이 좋은 날이구나.", mood); await wait(0.9); await shot("talk_" + k); tk._go.emit(); await wait(0.3); tk.close(); await wait(1.0)
