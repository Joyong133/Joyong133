class_name Trip extends RefCounted
## Timetable: maps elapsed time to position.  Total running time equals the published timetable, including the 15 min rest stop.
enum { BOARD, DRIVE, REST, SIGNAL, ARRIVED }
const BOARDING := 75.0
var W; var meta: Dictionary; var id: String; var t := -BOARDING; var start_h := 9.0; var total := 0.0; var state := BOARD; var s := 0.0; var v := 0.0; var lat := 0.0; var lat_ahead := 0.0; var dlat := 0.0; var length := 0.0; var stop_left := 0.0; var stop_s := -1.0
var _lat: PackedFloat32Array; var _stops := []
func setup(world, route: String) -> bool:
	W = world; id = route; meta = JSON.parse_string(FileAccess.get_file_as_string("res://data/%s.json" % route)); var tl := PackedInt32Array(); for q in meta.tolls: tl.append(int(q))
	if not W.load_route(route, {"busan": 0, "gangneung": 1, "gwangju": 2, "daegu": 3}[route], tl): return false
	var pi := PackedInt32Array([0]); var pk := PackedInt32Array([0]); var acc := 0.0; _stops.clear()
	for q in meta.stops:
		var ss: float = q.i * meta.ds; var ta: float = W.drive_time(ss) + acc; _stops.append({"s": ss, "t0": ta, "t1": ta + q.dur, "kind": REST if q.kind == "rest" else SIGNAL}); acc += q.dur
		if q.kind == "rest": pi.append(int(q.i)); pk.append(1)
	pi.append(int(meta.n) - 1); pk.append(2); W.set_pads(pi, pk); _lat = W.lane_plan(); length = W.route_length(); total = W.drive_time(1e9) + acc; t = -BOARDING; return true
func lat_at(q: float) -> float: var u := clampf(q / 4.0, 0.0, _lat.size() - 1.001); var i := int(u); return lerpf(_lat[i], _lat[i + 1], u - i)
func s_of(tt: float) -> float: # position at trip time
	var acc := 0.0
	for q in _stops:
		if tt < q.t0: break
		if tt < q.t1: return q.s
		acc += q.t1 - q.t0
	return W.s_at(maxf(tt, 0.0) - acc)
func t_of(ss: float) -> float: # first time at which a position is reached
	var acc := 0.0
	for q in _stops: if ss > q.s + 0.01: acc += q.t1 - q.t0
	return W.drive_time(ss) + acc
func update(dt: float) -> void:
	t = minf(t + dt, total + 36000.0); state = DRIVE; stop_left = 0.0; stop_s = -1.0
	if t < 0.0: state = BOARD; s = 0.0; v = 0.0; stop_left = -t
	elif t >= total: state = ARRIVED; s = length; v = 0.0
	else:
		s = s_of(t); v = (s_of(t + 0.05) - s_of(t - 0.05)) / 0.1
		for q in _stops:
			if t >= q.t0 and t < q.t1: state = q.kind; stop_left = q.t1 - t; v = 0.0
			if q.kind == SIGNAL and t < q.t1 and q.s - s < 400.0 and q.s >= s - 1.0: stop_s = q.s + 7.5
	lat = lat_at(s); var a := maxf(4.0, v * 0.5); dlat = (lat_at(s + a) - lat_at(s - a)) / (2.0 * a); lat_ahead = lat_at(s + maxf(8.0, v * 4.0))
func hour() -> float: return fposmod(start_h + t / 3600.0, 24.0)
func rest_t() -> Array:
	for q in _stops: if q.kind == REST: return [q.t0, q.t1]
	return [0.0, 0.0]
func next_event(kinds := ["ic", "jc", "rest"]) -> Dictionary:
	for e in meta.events: if e.i * 4.0 > s and e.type in kinds: return e
	return {}
func last_event() -> Dictionary:
	var r := {}
	for e in meta.events: if e.i * 4.0 <= s and e.type != "rest": r = e
	return r
func tunnel() -> Dictionary:
	for q in meta.tunnels: if q.a * 4.0 <= s and q.b * 4.0 >= s: return q
	return {}
