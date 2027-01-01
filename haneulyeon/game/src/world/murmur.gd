class_name Murmur extends Node3D
## Words on the road: letter by letter over whoever says them, always the same size for the eye, gone again without stopping the game.
## The ones that come out of the storm have nobody under them.

static var live := {}                 # speaker -> what hangs over him now
var who: Node3D
var high := 2.1
var ghost := false
var l: Label3D
var _full := ""
var _n := 0.0
var _t := 0.0
var _stay := 2.0
var _voice := 1.0
var _blip := 0.0
var _o := Vector3.ZERO
var _seed := randf() * 9.0

static func put(w: Node3D, t: String, h := 2.1, voice := 1.0, col := Color("fff3da")) -> Murmur:
	var n := Murmur.new(); n.who = w; n.high = h; n._voice = voice; G.main.add_child(n); n._set_up(t, col); n._follow()
	if live.has(w) and is_instance_valid(live[w]): live[w]._end()
	live[w] = n; return n

static func over(n: Npc, t: String) -> Murmur: return put(n, t, n.tall + 0.34, Npc.WHO[n.key].voice)
static func hero(t: String) -> Murmur: var h := G.hero; return put(h, t, 1.98 * float(h.info().scale), Npc.WHO[h.cur].voice, Color(G.ELEM[h.info().el].col).lerp(Color.WHITE, 0.72))

static func call_(p: Vector3, t: String, voice := 1.0) -> Murmur:
	## somebody calls from a place where nobody is
	var n := Murmur.new(); n._o = p; n.ghost = true; n._voice = voice; G.main.add_child(n); n._set_up(t, Color("cfe2ff")); n._follow(); return n

func _set_up(t: String, col: Color) -> void:
	_full = Ui.wrap(t, 2.15, 0.13); l = Ui.text("", 0.13, col, "title" if ghost else "ui", HORIZONTAL_ALIGNMENT_CENTER, 52); l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM; l.outline_modulate = Color(0.07, 0.10, 0.22, 0.92); l.outline_size = 20; add_child(l); _stay = 1.3 + _full.length() * 0.075

func _follow() -> void:
	if not ghost:
		if not is_instance_valid(who): queue_free(); return
		_o = who.global_position + Vector3(0, high, 0)
	var d := _o.distance_to(G.rig.head()); global_position = _o + (Vector3(0.05 * sin(_t * 2.1 + _seed), 0.05 * sin(_t * 1.6) + _t * 0.06, 0) if ghost else Vector3.ZERO); scale = Vector3.ONE * clampf(d * (0.21 if not ghost else 0.24), 0.55, 6.0)

func _process(dt: float) -> void:
	if G.paused: visible = false; return
	visible = true; _t += dt; _follow(); var was := int(_n); _n = minf(_n + dt * 26.0, _full.length()); _blip -= dt
	if int(_n) > was:
		l.text = _full.substr(0, int(_n))
		if _blip <= 0.0 and _full[int(_n) - 1] not in [" ", ".", ",", "\n", "…", "?", "!", "—"]: _blip = 0.085; Sfx.play("voice", _o, -5.0 if ghost else -3.0, _voice * randf_range(0.94, 1.08) * (0.94 if ghost else 1.0))
	if _n >= _full.length(): _stay -= dt
	var a := clampf(_t / 0.25, 0.0, 1.0) * clampf(_stay / 0.5, 0.0, 1.0); l.modulate.a = a * (0.72 + 0.2 * sin(_t * 5.0) if ghost else 1.0); l.outline_modulate.a = a * 0.9
	if _stay <= 0.0: _end()

func _end() -> void:
	if live.get(who) == self: live.erase(who)
	queue_free()
static func clear() -> void:
	for n in live.values(): if is_instance_valid(n): n.queue_free()
	live.clear()
