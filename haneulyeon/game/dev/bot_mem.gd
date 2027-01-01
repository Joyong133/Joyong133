extends "res://dev/bot.gd"
# how much memory the island takes while travelling around it.  -- bot=bot_mem play=free
const TOUR2 := [["village", -93, 47], ["beach", -52, 60], ["canola", -130, 120], ["wood", -186, -96], ["pillars", 178, 28], ["far side", 60, -200], ["village again", -93, 47]]
const TOUR := [["village", 6, 24], ["bamboo", 150, 20], ["kiln", 10, 170], ["reeds", -160, 20], ["lake", 20, -170], ["peak", -60, -90], ["village again", 6, 24]]
func rss() -> float:
	var f := FileAccess.open("/proc/self/status", FileAccess.READ)          # its size reads as 0, so line by line
	while f and not f.eof_reached():
		var l := f.get_line()
		if l.begins_with("VmRSS"): return l.replace("VmRSS:", "").replace("kB", "").strip_edges().to_float() / 1024.0
	return 0.0

func say(n: String) -> void:
	print("%-14s code %4d MB (peak %d)  textures %4d MB  meshes %4d MB  process %5d MB  nodes %d  orphans %d" % [n, Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0, Performance.get_monitor(Performance.MEMORY_STATIC_MAX) / 1048576.0, Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1048576.0, rss(), Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)])
func run() -> void:
	var h := G.hero; var was := 0.0; G.main.calm = 9999.0; h.set_team(Roster.ORDER.duplicate()); await wait(0.5); say("start")
	var tour: Array = TOUR2 if G.st.land == "l2" else TOUR
	for q: Array in tour:
		h.teleport(at(q[1], q[2]), 0.0); G.rig.snap_to(h.global_position, 0.0)
		await wait(1.0); RenderingServer.render_loop_enabled = true; await frame(); await frame(); RenderingServer.render_loop_enabled = false; say(q[0])
		if q == tour[0]: was = Performance.get_monitor(Performance.MEMORY_STATIC)
	var grown := (Performance.get_monitor(Performance.MEMORY_STATIC) - was) / 1048576.0
	for k: String in Roster.ORDER: h._swap = 0.0; h.swap(k, true); await wait(0.4)
	say("team swapped"); G.main.menu.toggle(true, 0); await wait(0.4)
	for i in 5: G.main.menu.show_tab(i); await wait(0.3)
	G.main.menu.toggle(false); await wait(0.3); say("menu seen"); check("a round trip leaves nothing behind", grown < 5.0 and Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) < 5, "%.1f MB" % grown)
