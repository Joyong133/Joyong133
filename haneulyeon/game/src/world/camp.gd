class_name Camp extends Node
## A den of monsters: wakes when the hero comes near, sleeps when they leave, comes back after a day.
var id := 0
var pos := Vector3.ZERO
var band: Array = []             # [kind, element] ...
var lvl := 1
var foes: Array = []
var cleared := false
var chest: Chest
var awake := false
var wild := false                # a loose band on the road: no fanfare
var hush := false                # kept asleep by the story
var again := 0.0                 # game seconds until it fills up again
func setup(i: int, p: Vector3, b: Array, level: int) -> void: id = i; pos = p; band = b; lvl = level; cleared = G.st.flags.get(flag(i), false)
func tick(dt: float) -> void:
	var d := G.hero.global_position.distance_to(pos)
	if cleared:
		again += dt
		if again > 900.0 and d > 120.0: cleared = false; again = 0.0
		return
	if not awake and not hush and d < 62.0 and G.main.calm < 60.0: _wake()
	elif awake and d > 95.0: sleep()
func _wake() -> void:
	awake = true; var n := band.size(); var L := maxi(lvl, G.st.lvl - 1)
	for i in n:
		var a := i * TAU / n + id; var r := 2.6 + 1.5 * (i % 2); var p := pos + Vector3(cos(a) * r, 0, sin(a) * r); p.y = Props.top(p.x, p.z, pos.y + 6.0); var f := Foe.spawn(band[i][0], band[i][1], L, p, a + PI); f.camp = self; f.brood = foes; foes.append(f)
	if chest and not chest.opened: chest.seal(true)
func sleep() -> void:
	awake = false
	for f in foes:
		if is_instance_valid(f): f.remove()
	foes.clear()
func alarm() -> void:
	for f in foes:
		if is_instance_valid(f): f.alarm()
func fallen(f: Foe) -> void:
	foes.erase(f)
	if foes.is_empty() and not cleared:
		cleared = true; awake = false; again = 0.0; G.note.emit("camp", id)
		if wild: G.hud.feed("check", "길이 조용해졌다", Color("bff0c0")); return
		G.st.flags[flag(id)] = true; Sfx.jingle("clear"); G.hud.toast("소굴을 정리했다", "", "camp"); G.main.gain_exp(25 + 8 * lvl)
		if chest: chest.seal(false)
static func flag(i: int) -> String: return ("" if G.land.n == 1 else G.land.id) + "camp%d" % i
