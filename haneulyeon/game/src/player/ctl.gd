class_name Ctl extends RefCounted
## One frame of player intent, filled from VR controllers, keyboard and mouse, or a test script.

var move := Vector2.ZERO          # x right, y forward
var turn := 0.0                   # right stick x
var look := Vector2.ZERO          # mouse
var held := {}
var down := {}                    # pressed this frame
var up := {}
var _raw := {}
var _was := {}

const KEYS := {jump = KEY_SPACE, dash = KEY_SHIFT, skill = KEY_E, burst = KEY_Q, act = KEY_F, menu = KEY_ESCAPE, wheel = KEY_TAB, lock = KEY_R, map = KEY_M, food = KEY_Z, view = KEY_V}

func set_raw(k: String, v: bool) -> void:
	_raw[k] = v

func flush() -> void:
	## turn raw button states into pressed / released edges
	down.clear(); up.clear()
	for k in _raw:
		var a: bool = _raw[k]; var b: bool = _was.get(k, false)
		if a and not b: down[k] = true
		if b and not a: up[k] = true
		held[k] = a; _was[k] = a

func hit(k: String) -> bool: return down.get(k, false)
func on(k: String) -> bool: return held.get(k, false)
func off(k: String) -> bool: return up.get(k, false)
func eat(k: String) -> void: down.erase(k)

func clear() -> void:
	move = Vector2.ZERO; turn = 0.0; look = Vector2.ZERO; down.clear(); up.clear(); held.clear()

func poll_desktop() -> void:
	var m := Vector2(float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)), float(Input.is_physical_key_pressed(KEY_W)) - float(Input.is_physical_key_pressed(KEY_S)))
	move = m.limit_length(1.0) * (0.42 if Input.is_physical_key_pressed(KEY_CTRL) else 1.0)
	for k in KEYS: set_raw(k, Input.is_physical_key_pressed(KEYS[k]))
	set_raw("atk", Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) or Input.is_physical_key_pressed(KEY_J))
	for i in 5: set_raw("p%d" % i, Input.is_physical_key_pressed(KEY_1 + i))

func poll_xr(l: XRController3D, r: XRController3D) -> void:
	var a := l.get_vector2("primary"); var b := r.get_vector2("primary")
	move = Vector2.ZERO if a.length() < 0.16 else a.limit_length(1.0)
	turn = b.x if absf(b.x) > 0.3 else 0.0
	set_raw("jump", r.is_button_pressed("ax_button")); set_raw("dash", r.is_button_pressed("by_button") or l.is_button_pressed("primary_click"))
	set_raw("atk", r.get_float("trigger") > 0.45); set_raw("skill", r.get_float("grip") > 0.55)
	set_raw("burst", l.get_float("trigger") > 0.6); set_raw("wheel", l.get_float("grip") > 0.55)
	set_raw("act", l.is_button_pressed("ax_button")); set_raw("menu", l.is_button_pressed("by_button") or l.is_button_pressed("menu_button"))
	set_raw("lock", r.is_button_pressed("primary_click"))
