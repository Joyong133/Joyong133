class_name Phantom extends Node3D
## Somebody one knows, standing in the driving snow and waving. Whoever goes there finds nobody, and hears something laugh.
static var all_: Array[Phantom] = []
var key := ""
var m: CharModel
var lines: Array = []
var near := 4.6
var caught := Callable()
var _t := 0.0
var _call := 1.0
var _gone := -1.0

static func put(n: String, p: Vector3, words: Array, f := Callable(), after := 1.0) -> Phantom:
	var g := Phantom.new(); g.key = n; g.lines = words; g.caught = f; g._call = after; G.main.places.add_child(g); g.global_position = p; g.m = CharModel.make(n, false); g.add_child(g.m); g.m.scale = Vector3.ONE * (float(Roster.WHO[n].scale) if Roster.WHO.has(n) else float(Npc.WHO[n].get("scale", 1.0)))
	g.m.lod(1); g.m.play("idle", 0.0, 1.0, randf()); g.m.param("dissolve", 1.0); all_.append(g); g._face(); return g
func _exit_tree() -> void: all_.erase(self)

func _face() -> void:
	var d := G.hero.global_position - global_position; m.rotation.y = atan2(-d.x, -d.z)

func _process(dt: float) -> void:
	if G.paused: return
	_t += dt; var d := G.hero.global_position.distance_to(global_position)
	if _gone >= 0.0:
		_gone += dt; m.param("dissolve", clampf(_gone / 0.55, 0.0, 1.0))
		if _gone > 0.6: queue_free()
		return
	_face(); m.param("dissolve", clampf(1.0 - _t / 0.8, 0.0, 1.0)); m.set_shadow(global_position + Vector3(0, 0.02, 0), G.world.normal(global_position.x, global_position.z), 0.3 * clampf(_t, 0.0, 1.0)); _call -= dt
	if _call <= 0.0 and lines.size() and d < 44.0: _call = randf_range(4.6, 6.4); Murmur.call_(global_position + Vector3(0, 2.25 * m.scale.x, 0), lines.pick_random(), Npc.WHO[key].voice); m.play("greet", 0.25, 1.0, -1.0, true)
	elif m.cur == "greet" and m.time() > m.length("greet") - 0.3: m.play("idle", 0.3)
	if d < near:
		vanish(); Sfx.play("lure", global_position, 2.0)
		if caught.is_valid(): caught.call()

func vanish() -> void:
	if _gone >= 0.0: return
	_gone = 0.0; var p := global_position; Sfx.play("vanish", p)
	for i in 3: Fx.motes(p + Vector3(0, 0.4 + 0.6 * i, 0), Color(0.93, 0.96, 1.0, 0.85), 3, 1.3, 0.55, 1.3, -0.1, "motes", false)
static func clear() -> void:
	for g in all_.duplicate(): g.vanish()
