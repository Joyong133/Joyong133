extends "res://dev/bot.gd"
# pictures of every companion in play: who=hani,mujin   run, strike, skill, burst
const AT := {
	hani = [Vector3(2, 0, 30), Vector3(2, 0, 0), 9.5], mujin = [Vector3(-52, 0, 70), Vector3(-60, 0, 52), 8.5], danhwi = [Vector3(-6, 0, 205), Vector3(-20, 0, 180), 16.6],
	seolha = [Vector3(22, 0, -186), Vector3(26, 0, -205), 18.0], eunbyeol = [Vector3(-206, 0, 20), Vector3(-226, 0, 14), 17.2]}
func run() -> void:
	var who := "hani,mujin,danhwi,seolha,eunbyeol"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("who="): who = a.trim_prefix("who=")
	G.main.calm = 9999.0; var h := G.hero
	for k in who.split(","):
		var a: Array = AT[k]; h.set_team(["hani", k] if k != "hani" else ["hani"]); h._swap = 0.0; h.swap(k, true); h.energy[k] = 999.0
		var p: Vector3 = a[0]; p.y = G.world.height(p.x, p.z) + 0.3; var d: Vector3 = a[1] - a[0]; h.teleport(p, atan2(-d.x, -d.z)); G.world.set_hour(a[2]); G.rig.yaw = atan2(-d.x, -d.z); await wait(1.2)
		await shot(k + "_0")
		mv = Vector2(0, 1); await wait(0.9); await shot(k + "_1"); await wait(0.22); await shot(k + "_2"); G.rig.yaw += 0.9; await wait(0.35); await shot(k + "_3"); mv = Vector2.ZERO; await wait(0.4)
		await tap("atk"); await wait(0.22); await shot(k + "_4"); await wait(0.5); await tap("skill"); await wait(0.4); await shot(k + "_5"); await wait(1.4); await tap("burst"); await wait(0.9); await shot(k + "_6"); await wait(2.4)
