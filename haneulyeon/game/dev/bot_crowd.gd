extends "res://dev/bot_budget.gd"
# what a scene with ten people costs, and how it looks with coarser detail.   play=free land=l2 [bias=0.18] [quick=1: only the picture]
func run() -> void:
	var h := G.hero; G.main.calm = 9999.0; G.st.joined = {l1 = ["danhwi", "mujin", "eunbyeol", "seolha"], l2 = ["yeoul"]}; G.st.party = ["hani", "danhwi", "mujin", "eunbyeol", "seolha", "yeoul"]; h.set_team(["hani", "danhwi", "mujin", "eunbyeol", "yeoul"]); G.world.set_hour(20.4)
	var bias := 0.0
	for a in OS.get_cmdline_user_args(): if a.begins_with("bias="): bias = float(a.trim_prefix("bias="))
	var pl: Places = G.main.places; var tk: Talk = G.main.talk; var o := Vector3(-96.5, 17.4, 47.5); pl.person("mongdol", o, 0.0)
	var on := func(x: float, z: float) -> Vector3: var p := o + Vector3(x, 0, z); p.y = Props.top(p.x, p.z, o.y + 0.5); return p
	var e: Vector3 = on.call(0.0, 3.6) + Vector3(0, 1.58, 0); var l := {hani = [on.call(0.55, 0.45), on.call(-0.9, 1.3)], yeoul = [on.call(-0.35, 0.05), on.call(-0.9, 1.5)], deogi = [on.call(-1.22, 0.62), on.call(0.6, 1.4)], seokdol = [on.call(-2.30, -0.15), on.call(0.4, 1.5)], eunbyeol = [on.call(1.45, 0.95), on.call(-0.6, 1.3)], danhwi = [on.call(2.45, 0.35), on.call(-0.4, 1.4)], seolha = [on.call(2.20, -0.95), on.call(-0.4, 1.2)], mujin = [on.call(-3.0, 0.75), on.call(0.5, 1.5)]}
	await tk.arrange(l, e, on.call(-0.1, 0.2) + Vector3(0, 1.34, 0), false); await wait(0.6)
	if bias > 0.0:
		for n: String in tk.cast:
			if tk.cast[n] is CharModel: for m: MeshInstance3D in tk.cast[n].find_children("*", "MeshInstance3D", true, false): m.lod_bias = bias
	if "quick=1" in OS.get_cmdline_user_args(): await wait(0.2); await shot("crowd%d" % int(bias * 100)); return
	await wait(0.2); var t := await _cost(); print("all ", t); var who := []
	for n: String in tk.cast: if tk.cast[n] is Node3D: who.append(tk.cast[n])
	for m in who: m.visible = false
	var c := await _cost(); print("people ", t[0] - c[0], " draws ", t[1] - c[1], "k"); for m in who: m.visible = true
	for m in who: if m is CharModel: m.lod(1)
	c = await _cost(); print("their shadows ", t[0] - c[0], " draws ", t[1] - c[1], "k"); for m in who: if m is CharModel: m.lod(2)
	c = await _cost(); print("shadows and outlines ", t[0] - c[0], " draws ", t[1] - c[1], "k"); for m in who: if m is CharModel: m.lod(0)
	await shot("crowd%d" % int(bias * 100))
