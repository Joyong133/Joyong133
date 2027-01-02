class_name Land extends RefCounted
## What makes a land itself besides its scenery files: who lives and roams there, shrines, races, light, music, story. One script per land: l1.gd …

const ALL := ["l1", "l2", "l3"]
const OWN := {                   # people, creatures and music that only one land needs: in the others they stay in storage
	l1 = ["halmae", "hunjang", "beodeul", "beomsoe", "sori", "imugi", "eoduk", "village", "field", "south", "north", "west", "east", "battle", "boss"],
	l2 = ["deogi", "seokdol", "samchun", "halmang", "yeonhwa", "yeongdeung", "mongdol", "harubang", "crab", "straw", "buldol", "yeoul", "jaksal", "port", "waves", "camellia", "ember", "battle2", "boss2", "cradle"],
	l3 = ["gudeul", "daon", "soebi", "mukeon", "mani", "makdong", "solne", "kkadong", "wolf", "jangseung", "snowball", "jangsan", "sangun", "dongja", "baekho", "hojin", "chong", "sobyeol", "yeongdeung", "gawi", "hearth", "birch", "snowfield", "summit", "snownight", "battle3", "boss3", "boss_voice", "lullaby"]}
var id := "l1"                   # folder in assets/lands
var n := 1
var ko := ""
var sub := ""
var about := ""                  # for the chapter page
var lvl := 1                     # level of a hero who begins here without having seen the lands before
var view := [Vector2(-50, 33), 1.62, Vector3(-8, 26, 8), 6.35]      # place, eye above the ground, target, hour: the picture behind the title
var middle := Vector2(2, 8)      # a hero who travels to a shrine arrives on this side of it
var story := ""                  # script with the tale
var shrines := {}                # key -> [place, name, element]
var rank := []                   # the same keys in the order of the lists
var camps := []                  # per camp of the markers: [band, level]
var wild := []                   # loose bands along the ways: x, z, band, level
var guard := {}                  # chest number -> number of the camp that guards it
var rich := []                   # chest numbers with the best things inside
var fine := []
var lift := []                   # per wind column: height, radius, strength
var labels := []                 # names on the map: [name, x, z]
var gate := -1                   # the column that opens when every shrine is lit
var houses := []                 # star seeds on roofs
var islets := 10
var seeds := 60                  # how many star seeds there are
var picks := []                  # things to gather: [places, model, label]
var folk := []                   # villagers who are there from the start
var races := []
var layers := [16.0, 17.0, 8.0]  # detail of the ground: growth, bare soil, rock
var beach := Vector2(17, -1000)  # detail of the bare ground below a height: layer, height
var strata := Vector2(0, 0.2)    # layers on rock faces: strength, how many per metre
var crisp := 1.5                 # how clearly the growth layer shows close by
var ledge := 0.0                 # snow on the ledges of steep rock, walls of ice where the stone is blue
var flowers := [["ffffff", "ffd34a"], ["ffc23a", "d9762a"], ["c9a2ff", "fff0a0"], ["ff93b4", "fff0b0"]]       # four small flowers in the grass: petals, heart
var bloom := 1.0                 # how many of them
var stalk := 1.0                 # how high they stand
var glint := 0.0                 # snow and sand that sparkle
var cover := 0.0                 # snow on roofs, walls and stones
var cold := false                # a land of snow: Frost rules there
var ice := -1000.0               # level of the frozen lake
var turns := {}                  # moving scenery: name -> [axis, radians per second]
var steam := false               # the wind columns are the breath of a fire below
var ferry := ["", ""]            # what the raft's two landings are called
var gulls := []                  # flocks: [x, y, z, radius, how many]
var dolphins := 0
var plume := []                  # a pillar of fire and smoke: place, radius, height
var kinds := ["goblin", "brute", "mask", "general", "boar", "shade"]      # who roams here: drawn once while the land loads, so that no fight begins with a stutter
var shots := ["arrow", "rock", "fire", "wave"]

static func make(k: String) -> Land:
	var l: Land = load("res://src/lands/%s.gd" % k).new(); l.id = k; return l
func needs(f: String) -> int:
	## 0 a file for another land, 1 one for every land, 2 one that is wanted here and now
	var b := f.get_slice(".", 0).get_slice("_", 0)
	if b in OWN.get(id, []): return 2
	for n: String in G.st.party: if Roster.WHO.has(n) and (b == n or b == Roster.WHO[n].weapon) and n in Roster.LATER: return 2
	for k: String in OWN: if b in OWN[k]: return 0
	return 1
static func known(k: String) -> bool: return ResourceLoader.exists("res://src/lands/%s.gd" % k)
func path(f: String) -> String: return "res://assets/lands/%s/%s" % [id, f]
func high_seeds() -> Array: return []         # star seeds in special places: Vector3
func low_seeds() -> Array: return []          # [x, z, height above the ground]
func dress(_pl: Places) -> void: pass         # last touches when everything stands
func music(_p: Vector3) -> String: return "field"
func night() -> String: return "night"
func battle() -> String: return "battle"
func air(_p: Vector3) -> Dictionary: return {}      # extra sounds of the place: name -> strength
func storm(_p: Vector3) -> float: return 0.0        # how hard it snows there, 0..1
func warmth() -> Array: return []                   # fires and springs that are always warm: [place, radius]
func smoke(_p: Puffs) -> void: pass                 # more of it than over the chimneys
func bar(_k: String) -> String: return ""
func air_of(_p: Vector3, night_: bool, _hour: float) -> Array: return ["flies", 0.35] if night_ else ["petals", 0.25]         # what the wind carries: name in Air.LOOK, amount 0..1

# hour: sun, shade, ambient, fog, fog towards sun, sky low, sky top, cloud lit, cloud shade, night
const DAY := [
	[0.0, "8fa6e6", "5a65a8", "141a38", "2b3a70", "4a5c9c", "2c3f7c", "0b1233", "6f82c4", "303e78", 1.0],
	[4.6, "8fa0e0", "5c66a8", "161b3a", "35437a", "5d679f", "37488a", "0d1639", "7484c2", "333f78", 1.0],
	[6.0, "ffc9a0", "8c86b8", "3a3450", "e9b0a0", "ffc890", "f0b8a8", "4a74b8", "ffd9bd", "a48fb8", 0.25],
	[7.6, "fff0d2", "b8b2d6", "3a4054", "c6dcea", "ffe9c0", "9fd2ee", "2f72cc", "fffaf0", "a8b8de", 0.0],
	[12.0, "fffbf2", "c2bddb", "384052", "b8d6ed", "fff0d0", "8ccbf2", "2b6dd6", "fffffc", "a8bfeb", 0.0],
	[16.5, "fff3d8", "bdb4d4", "3c3e50", "c9d8e6", "ffe6b8", "a2cdea", "3270cc", "fff8ea", "acb8de", 0.0],
	[18.4, "ffbe85", "9a84b0", "42344c", "f2b08c", "ffc07a", "f7b58e", "5a72b4", "ffd2a8", "a884ac", 0.12],
	[19.6, "c49ac0", "6a68a6", "221f42", "7a6c9c", "b8809a", "7d78b4", "202c60", "a892c2", "4e4c84", 0.75],
	[21.0, "8fa6e6", "5a65a8", "141a38", "2b3a70", "4a5c9c", "2c3f7c", "0b1233", "6f82c4", "303e78", 1.0],
	[24.0, "8fa6e6", "5a65a8", "141a38", "2b3a70", "4a5c9c", "2c3f7c", "0b1233", "6f82c4", "303e78", 1.0]]
func light() -> Array: return DAY
