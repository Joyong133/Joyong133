class_name Headset extends Node
## What only the headset needs: session state, refresh rate, recentring, and scenery that gives way before the frame rate does.

var xr: OpenXRInterface
var rate := 72.0
var away := false                # taken off, or the system menu is open
var ease := 0                    # 0 everything .. 3 least, on top of the chosen scenery
var fps := 72.0
var _n := 0
var _late := 0
var _bad := 0
var _good := 0.0                 # seconds without a late frame
var _wait := 8.0                 # seconds before judging again
var _hold := 0.0                 # seconds before detail may come back
var _back := false               # it came back a moment ago
var _was := 0
var _sec := 0.0
var _cnt := 0

static func find() -> OpenXRInterface:
	var x := XRServer.find_interface("OpenXR") as OpenXRInterface
	return x if x and x.is_initialized() else null

static func stand_in(v: Viewport) -> bool:
	## tests without a headset: both eyes side by side in the window
	var m := XRServer.find_interface("Native mobile") as MobileVRInterface
	if m == null or not m.initialize(): return false
	m.eye_height = 1.6; m.oversample = 1.0; m.k1 = 0.0; m.k2 = 0.0; m.display_width = 14.5; m.display_to_lens = 4.0; XRServer.primary_interface = m; v.use_xr = true; return true

static func usual() -> int:
	## scenery to begin with: light on the older headsets
	var m := OS.get_model_name().to_lower()
	return 0 if m.contains("quest 2") or m.contains("quest pro") or m == "quest" else 1

func start(x: OpenXRInterface) -> void:
	xr = x; process_mode = Node.PROCESS_MODE_ALWAYS; process_priority = 100
	get_viewport().use_xr = true; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	xr.session_begun.connect(_tune); xr.session_focussed.connect(_away.bind(false)); xr.session_visible.connect(_away.bind(true)); xr.session_synchronized.connect(_away.bind(true)); xr.session_stopping.connect(_away.bind(true)); xr.pose_recentered.connect(_recentred)
	_tune()

func _tune() -> void:
	var l := xr.get_available_display_refresh_rates()
	if not l.is_empty() and l.has(72.0): xr.display_refresh_rate = 72.0
	rate = xr.display_refresh_rate if xr.display_refresh_rate > 1.0 else 72.0; Engine.physics_ticks_per_second = roundi(rate)
	xr.set_cpu_level(OpenXRInterface.PERF_SETTINGS_LEVEL_SUSTAINED_HIGH); xr.set_gpu_level(OpenXRInterface.PERF_SETTINGS_LEVEL_SUSTAINED_HIGH)

func _away(yes: bool) -> void:
	if yes == away: return
	away = yes; get_tree().paused = yes; AudioServer.set_bus_mute(0, yes); _wait = 4.0
	if yes and G.main.playing: G.save()

func _notification(k: int) -> void:
	if k == NOTIFICATION_APPLICATION_PAUSED and G.main and G.main.playing: G.save()

func _recentred() -> void:
	var y := G.rig.seen; await get_tree().process_frame; await get_tree().process_frame; G.rig.recenter(y); G.main.arrange()

func tracked() -> void:
	## wait for the head, so that the first view sits at the right height
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < 9000:
		var k := XRServer.get_tracker("head") as XRPositionalTracker; var p := k.get_pose("default") if k else null
		if p and p.has_tracking_data and p.tracking_confidence != XRPose.XR_TRACKING_CONFIDENCE_NONE: break
		await get_tree().process_frame
	await get_tree().process_frame; await get_tree().process_frame; G.rig.recenter()

func _process(_dt: float) -> void:
	var now := Time.get_ticks_usec(); var t := (now - _was) / 1e6; _was = now
	_sec += t; _cnt += 1
	if _sec > 0.5: fps = _cnt / _sec; _sec = 0.0; _cnt = 0
	if away or not G.main.playing or G.paused or t > 0.5: _wait = maxf(_wait, 2.0); _n = 0; _late = 0; return
	_hold = maxf(_hold - t, 0.0)
	if _wait > 0.0: _wait -= t; return
	judge(t)

func judge(t: float) -> void:
	## two poor stretches in a row take scenery away; a long smooth stretch brings some of it back
	_n += 1; _late += int(t > 1.45 / rate)
	if _n < rate * 2.5: return
	var k := float(_late) / _n; _n = 0; _late = 0
	if k > 0.10:
		_bad += 1; _good = 0.0
		if _bad >= 2 and ease < 3: _hold = 600.0 if _back and _hold > 0.0 else maxf(_hold, 60.0); _back = false; _give(ease + 1)      # too much after all: leave it for ten minutes
	else:
		_bad = 0; _good = _good + 2.5 if k < 0.012 else 0.0
		if ease > 0 and _good > 45.0 and _hold <= 0.0: _hold = 40.0; _back = true; _give(ease - 1)

func _give(k: int) -> void:
	ease = k; _bad = 0; _good = 0.0; _wait = 3.0; G.main.apply()
	if xr: xr.foveation_level = 3 if ease > 0 else 2
