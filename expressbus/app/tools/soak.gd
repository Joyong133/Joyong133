extends Node
## dev: res://main.tscn -- shots=x soak=<speed> soakt=<seconds> [route=..]   drives fast and prints memory so that leaks show up
var M; var k := 0.0; var sp := 20.0; var lim := 60.0; var nx := 0.0; var fr := 0
func _ready() -> void: M = get_parent(); sp = float(M.dev.soak); lim = float(M.dev.get("soakt", "60")); M.begin(M.dev.get("route", "busan"), 13.0, 290, 0, 600.0, true)
func rss() -> int:
	var f := FileAccess.open("/proc/self/statm", FileAccess.READ); return int(f.get_line().split(" ")[1]) * 4096 / 1048576 if f else 0
func _process(dt: float) -> void:
	k += dt; fr += 1; M.step(minf(dt, 0.5) * sp, minf(dt, 0.5))
	if k >= nx: nx += lim / 12.0; print("t %5.1f s  pos %6.1f km  rss %d MB  static %d MB  video %d MB  nodes %d  objects %d  orphans %d  frames %d  pend %d" % [k, M.trip.s / 1000.0, rss(), OS.get_static_memory_usage() / 1048576, int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576), int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), int(Performance.get_monitor(Performance.OBJECT_COUNT)), int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)), fr, M.pend])
	if k > lim: get_tree().quit()
