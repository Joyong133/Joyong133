extends Node3D
## Sound mix: engine with gear shifts, tyre and wind noise, tunnels, rain, joints, passing cars, doors and announcements.
const GEAR := [6.5, 4.0, 2.55, 1.72, 1.24, 1.0]
var main; var p := {}; var vol := {"voice": 1.0, "sfx": 1.0}; var gear := 0; var rpm := 580.0; var shift := 0.0; var said := {}; var queue := []; var pass_ := []; var last_s := 0.0; var last_state := -1; var tun := 0.0; var blink := 0.0; var load_ := 0.0; var amb := 0.0
func _ready() -> void:
	for n in ["voice", "sfx"]: AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, n); vol[n] = float(main.cfg.get_value("s", "vol_" + n, 1.0)); AudioServer.set_bus_volume_db(AudioServer.bus_count - 1, linear_to_db(maxf(vol[n], 0.0001)))
	for n in ["engine_idle", "engine_run", "road", "wind", "hvac", "tunnel", "rain", "crowd"]: p[n] = mk(n, true)
	for n in ["thump", "thump2", "airbrake", "door", "chime", "click", "blink", "voice"]: p[n] = mk("thump" if n == "thump2" else n, false, "voice" if n in ["chime", "voice"] else "sfx")
	for i in 3: var a := AudioStreamPlayer3D.new(); var s: AudioStreamOggVorbis = load("res://audio/passby.ogg").duplicate(); s.loop = true; a.stream = s; a.bus = "sfx"; a.unit_size = 7.0; a.max_distance = 160.0; a.attenuation_filter_cutoff_hz = 9000.0; a.volume_db = -80.0; a.doppler_tracking = AudioStreamPlayer3D.DOPPLER_TRACKING_DISABLED; add_child(a); a.play(randf() * 4.0); pass_.append(a)
func mk(n: String, loop: bool, b := "sfx") -> AudioStreamPlayer:
	var a := AudioStreamPlayer.new(); a.bus = b
	if n != "voice": var s: AudioStreamOggVorbis = load("res://audio/%s.ogg" % n).duplicate(); s.loop = loop; a.stream = s
	add_child(a)
	if loop: a.volume_db = -80.0; a.play()
	return a
func set_vol(n: String, v: float) -> void: vol[n] = v; AudioServer.set_bus_volume_db(AudioServer.get_bus_index(n), linear_to_db(maxf(v, 0.0001))); main.cfg.set_value("s", "vol_" + n, v)
func click() -> void: p.click.volume_db = -14.0; p.click.play()
func lv(n: String, x: float) -> void: p[n].volume_db = linear_to_db(maxf(x, 0.00005))
func on_begin() -> void: # after a jump, announcements that already lie behind are skipped
	var t: Trip = main.trip; said.clear(); queue.clear(); p.voice.stop(); last_state = -1; last_s = t.s
	for q in cues(): if t.t > q[0] + 6.0: said[q[1]] = true
func cues() -> Array: # [trip time, id, file, chime]
	var t: Trip = main.trip; var id: String = t.id; var r := t.rest_t(); var hw := 4200.0; return [[-58.0, "depart", id + "_depart", true], [t.t_of(hw), "belt", "belt", true], [r[0] - 150.0, "rest", id + "_rest", true], [r[1] - 60.0, "go", "go", true], [t.total - 200.0, "arrive", id + "_arrive", true]]
func say(f: String, chime := true) -> void: queue.append([f, chime])
func _process(dt: float) -> void:
	var t: Trip = main.trip; if t == null: return
	var v := t.v; var inside := 1.0; var hold: bool = main.paused or not main.ready_world
	# gearbox: shift up near 1650 rpm, down near 950
	if v < 0.4: gear = 0
	var r: float = v * 60.0 / 3.02 * 3.05 * GEAR[gear]
	if shift > 0.0: shift -= dt
	elif r > 1650.0 and gear < 5: gear += 1; shift = 0.55
	elif r < 950.0 and gear > 0 and v > 1.0: gear -= 1; shift = 0.4
	r = maxf(580.0, v * 60.0 / 3.02 * 3.05 * GEAR[gear]); rpm = lerpf(rpm, r, 1.0 - exp(-dt * (5.0 if shift > 0.0 else 9.0))); var want := clampf(0.42 + main.a_long * 0.75 + v * 0.006, 0.12, 1.0) * (0.35 if shift > 0.0 else 1.0); load_ = lerpf(load_, want, 1.0 - exp(-dt * 5.0)); var on := 0.0 if hold else 1.0; amb = lerpf(amb, on, 1.0 - exp(-dt * 3.0))
	var run := smoothstep(620.0, 900.0, rpm); p.engine_run.pitch_scale = clampf(rpm / 1200.0, 0.4, 1.6); p.engine_idle.pitch_scale = clampf(rpm / 580.0, 0.9, 1.4); lv("engine_idle", 0.16 * (1.0 - run) * amb); lv("engine_run", (0.07 + 0.17 * load_) * run * amb)
	var k := v / 28.0; var at: PackedFloat32Array = main.W.attr(t.s); var fl := int(at[6]); tun = lerpf(tun, 1.0 if fl & 4 else 0.0, 1.0 - exp(-dt * 3.5)); lv("road", 0.30 * pow(k, 1.5) * (1.0 + 0.25 * tun) * (1.25 if at[7] > 1.0 else 1.0) * amb); p.road.pitch_scale = 0.8 + 0.25 * k; lv("wind", 0.12 * pow(k, 2.4) * (1.0 - 0.3 * tun) * amb); lv("hvac", 0.045 * amb); lv("tunnel", 0.30 * tun * pow(k, 1.2) * amb); var w: int = main.env.weather; lv("rain", (0.16 if w == Env.W.RAIN else 0.0) * (1.0 - tun) * (1.0 + 0.5 * k) * amb)
	var st := t.state; var door := st == Trip.BOARD and t.t < -14.0 or st == Trip.REST and t.stop_left < 880.0 and t.stop_left > 25.0 or st == Trip.ARRIVED; lv("crowd", (0.075 if door else (0.02 if v < 6.0 and st != Trip.SIGNAL and (t.s < 60.0 or t.s > t.length - 60.0) else 0.0)) * amb)
	if last_state >= 0 and door != (last_state == 1): p.door.volume_db = -7.0; p.door.play()
	last_state = 1 if door else 0
	if hold: return
	if main.last_brake and v < 0.15: p.airbrake.volume_db = -10.0; p.airbrake.play(); main.last_brake = false
	elif v > 3.0: main.last_brake = true
	# expansion joints: front axle, then rear axle 6 m later
	if v > 2.0 and t.s > last_s and t.s - last_s < 60.0:
		for ax in [[3.35, "thump"], [-2.75, "thump2"]]:
			var a := last_s + float(ax[0]); var b := t.s + float(ax[0]); var j := fposmod(24.0 - fposmod(a, 48.0), 48.0)
			if a + j <= b and int(main.W.attr(a)[6]) & 8: p[ax[1]].pitch_scale = randf_range(0.9, 1.1); p[ax[1]].volume_db = linear_to_db(0.10 + 0.20 * clampf(k, 0.0, 1.0)); p[ax[1]].play()
	last_s = t.s
	# indicator relay while changing lane
	if absf(t.lat_ahead - t.lat) > 1.6 and v > 4.0: blink -= dt
	else: blink = 0.02
	if blink < 0.0: blink = 0.36; p.blink.volume_db = -34.0; p.blink.pitch_scale = 1.0 if randf() < 0.5 else 0.86; p.blink.play()
	# nearest vehicles
	var nr: PackedFloat32Array = main.traffic.near; var x: Transform3D = main.W.global_transform
	for i in 3:
		if nr.size() < (i + 1) * 5: pass_[i].volume_db = -80.0; continue
		var g := x * Vector3(nr[i * 5], nr[i * 5 + 1] + 0.6, nr[i * 5 + 2]); pass_[i].position = g; var ty := nr[i * 5 + 3]; var rel := nr[i * 5 + 4]; pass_[i].pitch_scale = clampf((0.72 if ty >= 4.0 else 1.0) * (1.0 + clampf(-rel * signf(-g.z) * 0.0035, -0.16, 0.16)), 0.5, 1.4); pass_[i].volume_db = linear_to_db((0.42 if ty >= 4.0 else 0.24) * clampf((absf(rel) + v * 0.35) / 34.0, 0.02, 1.3) * amb)
	if main.riding:
		for q in cues(): if t.t >= q[0] and not said.has(q[1]): said[q[1]] = true; say(q[2], q[3])
	if queue.size() and not p.voice.playing and not p.chime.playing:
		if queue[0][1]: queue[0][1] = false; p.chime.volume_db = -11.0; p.chime.play()
		else: p.voice.stream = load("res://audio/v_%s.ogg" % queue[0][0]); p.voice.volume_db = -5.0; p.voice.play(); queue.pop_front()
