extends Node
## Autoload "G": shared references, settings and the save file.

signal note(kind: String, data: Variant)       # things the quest log listens to: kill, light, chest, seed, talk, arrive ...

const SAVE := "user://haneulyeon.json"
const WOOD := 0
const FIRE := 1
const EARTH := 2
const METAL := 3
const WATER := 4
const ELEM := [
	{id = "wood", ko = "목", name = "나무", col = Color("4fd6a0"), deep = Color("168a68")},
	{id = "fire", ko = "화", name = "불", col = Color("ff7a45"), deep = Color("d8361e")},
	{id = "earth", ko = "토", name = "흙", col = Color("ffd257"), deep = Color("c98a1c")},
	{id = "metal", ko = "금", name = "쇠", col = Color("ccd4ff"), deep = Color("9fb0d6")},
	{id = "water", ko = "수", name = "물", col = Color("62a8ff"), deep = Color("2247a8")}]
const PHYS := -1

var land: Land                  # where the hero is
var world: World
var hero: Hero
var rig: Rig
var hud: Hud
var main: Game
var quest: Quest
var ctl := Ctl.new()
var foes: Array = []
var vr := false
var paused := false
var bot := false                # automated playthrough drives the controls
var st := {}                    # everything that is saved
var opt := {turn = "snap", vignette = true, dist = 3.6, quality = 1, music = 0.7, sfx = 0.9, view = "third", height = 0.0, fps = false}

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	reset()

func reset() -> void:
	st = {flags = {}, quest = {main = 0, side = {}, track = "main"}, chests = [], seeds = [], lit = [], party = ["hani"], lvl = 1, exp = 0, coin = 0, food = 3, pos = [], hour = 8.5, time = 0.0, foes_down = 0, races = {}, land = "l1", lands = {}, joined = {}, front = {}, pearls = []}

const LOCAL := {chests = [], seeds = [], lit = [], pearls = [], pos = [], quest = {main = 0, side = {}, track = "main"}}       # what every land keeps for itself

func enter(k: String) -> void:
	## the state of the land the hero leaves is put aside, that of the other one taken out
	if st.land != k:
		var a := {}
		for q: String in LOCAL: a[q] = st[q]
		var b: Dictionary = st.lands.get(k, {}); st.lands[st.land] = a; st.lands.erase(k); st.land = k
		for q: String in LOCAL: st[q] = b[q] if b.has(q) else LOCAL[q].duplicate(true)
	if land == null or land.id != k: land = Land.make(k)

func state(k: String) -> Dictionary: return st if st.land == k else st.lands.get(k, {})
func finished(k: String) -> bool: return int(state(k).get("quest", {}).get("side", {}).get("main", 0)) >= 99
func all_seeds() -> int:
	var n: int = st.seeds.size()
	for k: String in st.lands: n += st.lands[k].seeds.size()
	return n

func flag(k: String) -> bool:
	return st.flags.get(k, false)

func set_flag(k: String, v := true) -> void:
	st.flags[k] = v; note.emit("flag", k)

func has_save() -> bool:
	return not _read().is_empty()

func _read() -> Dictionary:
	## the last good file: the one before it serves when the newest was cut off half way
	for f in [SAVE, SAVE + ".old"]:
		if not FileAccess.file_exists(f): continue
		var j := JSON.new()
		if j.parse(FileAccess.get_file_as_string(f)) == OK and j.data is Dictionary and j.data.has("st") and j.data.has("opt"): return j.data
	return {}

func saved_game() -> bool:
	## the file may hold nothing but settings
	return _read().get("st", {}).get("begun", false)

func saved_land() -> String:
	var k: String = _read().get("st", {}).get("land", "l1"); return k if Land.known(k) else "l1"

func save() -> void:
	if hero and st.get("begun", false):
		var p: Vector3 = hero.safe_pos; st.pos = [p.x, p.y, p.z]
	if world and hero: st.hour = world.hour
	var f := FileAccess.open(SAVE + ".new", FileAccess.WRITE)
	if f == null: return
	f.store_string(JSON.stringify({st = st, opt = opt})); f.close()
	if FileAccess.file_exists(SAVE): DirAccess.rename_absolute(SAVE, SAVE + ".old")
	DirAccess.rename_absolute(SAVE + ".new", SAVE)

func load_save(only_opt := false) -> bool:
	var d := _read()
	if d.is_empty(): return false
	for k in d.opt: opt[k] = d.opt[k]
	if only_opt: return true
	reset()
	for k in d.st: st[k] = d.st[k]
	for k in ["forge", "offer", "breath", "vigor"]: st[k] = int(st.get(k, 0))
	for d2: Dictionary in [st] + st.lands.values():
		for k in ["seeds", "chests"]: d2[k] = Array(d2.get(k, [])).map(func(x): return int(x))
	st.pearls = Array(st.get("pearls", [])).map(func(x): return int(x))
	st.lvl = int(st.lvl); st.exp = int(st.exp); st.coin = int(st.coin); st.food = int(st.food); st.quest.main = int(st.quest.main)
	return true

func rumble(hand: String, amp: float, sec: float) -> void:
	if rig: rig.rumble(hand, amp, sec)

static func damp(a: float, b: float, k: float, dt: float) -> float:
	return lerpf(a, b, 1.0 - exp(-k * dt))
