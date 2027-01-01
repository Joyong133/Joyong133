extends Node
## Autoload "Sfx": positional sounds from a small pool, plus music and ambience with crossfades.
const DIR := "res://assets/audio/"
var _s := {}
var _pool: Array[AudioStreamPlayer3D] = []
var _flat: Array[AudioStreamPlayer] = []
var _i := 0
var _j := 0
var _last := {}
var _mus: Array[AudioStreamPlayer] = []
var _cur := 0
var track := ""
var _amb := {}
var _duck := 0.0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for b in ["Music", "Sfx", "Amb"]: AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, b); AudioServer.set_bus_send(AudioServer.bus_count - 1, "Master")
	for i in 16: var p := AudioStreamPlayer3D.new(); p.bus = "Sfx"; p.unit_size = 7.0; p.max_distance = 70.0; p.attenuation_filter_db = -12.0; p.panning_strength = 1.4; add_child(p); _pool.append(p)
	for i in 4: var p := AudioStreamPlayer.new(); p.bus = "Sfx"; add_child(p); _flat.append(p)
	for i in 2: var p := AudioStreamPlayer.new(); p.bus = "Music"; p.volume_db = -60.0; add_child(p); _mus.append(p)
	volumes()

func volumes() -> void:
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Music"), linear_to_db(maxf(G.opt.music, 0.001)) - 3.0); AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Sfx"), linear_to_db(maxf(G.opt.sfx, 0.001))); AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Amb"), linear_to_db(maxf(G.opt.sfx, 0.001)) - 4.0)

func stream(n: String) -> AudioStream:
	if not _s.has(n):
		var l := []
		for q: String in ["", "_1", "_2", "_3"]:
			var p := DIR + "sfx/" + n + q + ".ogg"
			if ResourceLoader.exists(p): l.append(load(p))
		_s[n] = l
	return null if _s[n].is_empty() else _s[n].pick_random()

func play(n: String, at := Vector3.INF, db := 0.0, pitch := 1.0) -> void:
	var now := Time.get_ticks_msec()
	if now - _last.get(n, -1000) < 45: return
	_last[n] = now
	var s := stream(n)
	if s == null: return
	if at == Vector3.INF:
		_j = (_j + 1) % _flat.size(); var f := _flat[_j]; f.stream = s; f.volume_db = db; f.pitch_scale = pitch; f.play(); return
	_i = (_i + 1) % _pool.size(); var p := _pool[_i]; p.stream = s; p.global_position = at; p.volume_db = db; p.pitch_scale = pitch * randf_range(0.95, 1.05); p.play()

func voice(pitch: float) -> void:
	## one babbled syllable
	var s := stream("voice")
	if s == null: return
	_j = (_j + 1) % _flat.size(); var f := _flat[_j]; f.stream = s; f.volume_db = -11.0; f.pitch_scale = pitch * randf_range(0.94, 1.08); f.play()

func ui(n: String) -> void: play("ui_" + n, Vector3.INF, -6.0)

func music(n: String, fade := 1.6) -> void:
	if n == track: return
	track = n; var o := _mus[_cur]; _cur = 1 - _cur; var p := _mus[_cur]
	var tw := create_tween(); tw.set_parallel(); tw.tween_property(o, "volume_db", -60.0, fade)
	var f := DIR + "music/" + n + ".ogg"
	if n != "" and ResourceLoader.exists(f): p.stream = load(f); p.stream.loop = true; p.volume_db = -30.0; p.play(); tw.tween_property(p, "volume_db", 0.0, fade * 0.7)

func jingle(n: String) -> void:
	play(n); var b := AudioServer.get_bus_index("Music"); var v := linear_to_db(maxf(G.opt.music, 0.001)) - 3.0
	var tw := create_tween(); tw.tween_method(func(x): AudioServer.set_bus_volume_db(b, x), v, v - 14.0, 0.2); tw.tween_interval(2.2); tw.tween_method(func(x): AudioServer.set_bus_volume_db(b, x), v - 14.0, v, 1.2)

func air(a: Dictionary) -> void:
	## all sounds of the surroundings at once; what is not named fades away (the surf of the last land)
	for k: String in a: amb(k, a[k])
	for k: String in _amb: if not a.has(k): amb(k, 0.0)

func amb(n: String, k: float) -> void:
	## looping ambience layer at strength 0..1
	if not _amb.has(n):
		var f := DIR + "amb/" + n + ".ogg"
		if not ResourceLoader.exists(f): return
		var p := AudioStreamPlayer.new(); p.bus = "Amb"; p.stream = load(f); p.stream.loop = true; p.volume_db = -60.0; add_child(p); p.play(randf() * 5.0); _amb[n] = p
	_amb[n].volume_db = lerpf(_amb[n].volume_db, linear_to_db(maxf(k, 0.001)), 0.06)
