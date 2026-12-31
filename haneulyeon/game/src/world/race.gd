class_name Race extends Item
## Kite race: rings hang in the air, pass them all before the time runs out.
const LIST := [
	{id = "hill", ko = "은행나무 언덕 길", from = [-48.5, 38.0], way = [[-30, 24], [-8, 12], [14, 2], [34, -8]], sec = 26.0, drop = 1.0, lift = 9.0, coin = 60},
	{id = "north", ko = "마고봉 내리바람", from = [-131.0, -170.0], way = [[-112, -146], [-84, -134], [-52, -140], [-22, -158], [8, -180]], sec = 40.0, drop = 1.0, lift = 5.0, coin = 120},
	{id = "west", ko = "은억새 물결", from = [-214.0, 24.0], way = [[-190, 40], [-164, 40], [-140, 24], [-118, 6], [-94, 2]], sec = 38.0, drop = 1.0, lift = 9.0, coin = 90}]
var d: Dictionary
var rings: Array[Vector3] = []
var hoops: Array[MeshInstance3D] = []
var run := false
var i := 0
var t := 0.0
var start := Vector3.ZERO
var flag_: MeshInstance3D
var _arrow: MeshInstance3D

func setup(q: Dictionary) -> void:
	d = q; mark = "race"; tint = Color("ff9ac0"); reach = 2.2; tall = 1.8; label = "연 경주: %s" % d.ko; start = Vector3(d.from[0], 0, d.from[1]); start.y = Props.top(start.x, start.z); position = start
	var b := Props.make("hoop"); b.scale = Vector3.ONE * 0.42; b.position.y = 1.15; add_child(b); flag_ = b
	var p := start + Vector3(0, 2.0 + float(d.lift) * 0.0, 0); var y := start.y + 1.2; var last := Vector2(start.x, start.z)
	for w: Array in d.way:
		var v := Vector2(w[0], w[1]); y -= v.distance_to(last) * 0.150 * d.drop; last = v; p = Vector3(v.x, maxf(y, G.world.height(v.x, v.y) + 3.2), v.y); rings.append(p)
	add_to_group("race")

func ready_for(_h: Hero) -> bool: return on and not run and G.st.flags.get("race_open", false)
func shown() -> bool: return G.st.flags.get("race_open", false) and not run

func use(h: Hero) -> void:
	run = true; i = 0; t = d.sec; h.stam = h.stam_max; h.face = _dir(start, rings[0]); G.main.calm = 60.0; Sfx.ui("count")
	for n in rings.size():
		var m := Props.make("hoop"); G.main.add_child(m); m.global_position = rings[n]; var a := start if n == 0 else rings[n - 1]; m.rotation.y = _dir(a, rings[n]); m.scale = Vector3.ONE * 1.25; hoops.append(m)
	_look(); G.hud.toast(d.ko, "고리 %d개를 %d초 안에!" % [rings.size(), int(d.sec)], "race", 2.2)

func _dir(a: Vector3, b: Vector3) -> float: return atan2(-(b.x - a.x), -(b.z - a.z))
func _look() -> void:
	for n in hoops.size(): hoops[n].visible = n >= i
func goal() -> Vector3: return rings[i] if run and i < rings.size() else Vector3.INF

func tick(dt: float) -> void:
	visible = shown() or run; flag_.rotation.y += dt * 0.8
	if not run: return
	t -= dt; G.hud.timer(t, "%d / %d" % [i, rings.size()]); var h := G.hero; var q := h.chest() - rings[i]; hoops[i].rotation.z += dt * 0.9
	if q.length() < 3.0:
		Fx.ring(rings[i], Color("ffb0d0"), 3.0); Fx.motes(rings[i], Color("ffe08a"), 5, 0.9, 0.12, 2.6, 0.0); Sfx.play("ring", h.global_position, 0.0, 1.0 + i * 0.08); G.rumble("both", 0.5, 0.1); hoops[i].visible = false; i += 1; h.stam = minf(h.stam + 25.0, h.stam_max)
		if i >= rings.size(): _finish(true); return
	if t <= 0.0 or (h.state == Hero.GROUND and i > 0 and h._t > 3.0): _finish(false)

func _finish(ok: bool) -> void:
	run = false; G.hud.timer(-1.0, ""); G.main.calm = 2.0
	for m in hoops: m.queue_free()
	hoops.clear()
	if ok:
		var used: float = d.sec - t; var best: float = G.st.races.get(d.id, 0.0); var first: bool = best <= 0.0; var pay: int = d.coin if first else 20
		if first or used < best: G.st.races[d.id] = used
		G.st.coin += pay; Sfx.jingle("clear"); G.hud.toast("결승!", "%.1f초%s" % [used, "  새 기록" if first or used < best else ""], "race"); G.hud.feed("coin", "엽전 %d냥" % pay, Color("ffd257")); G.note.emit("race", d.id); G.save()
	else: G.hud.toast("아쉽다", "출발 고리에서 다시 도전할 수 있다", "race", 2.4); Sfx.ui("no")
