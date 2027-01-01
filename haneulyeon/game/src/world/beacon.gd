class_name Beacon extends Item
## 봉화: one of five fires on five hills. Each is seen from the next; when all burn, the mountain opens its roads.
static var all_: Array[Beacon] = []
var i := 0
var lit := false
var flame: Flame
var halo: MultiMeshInstance3D
var top := Vector3.ZERO                # where the fire burns
var warm := []
var _spark: Node3D
var _way: Array = []                   # [from, to, seconds so far, seconds in all]

static func flag(k: int) -> String: return "l3_beacon%d" % k
static func count() -> int: return range(5).filter(func(k: int) -> bool: return G.flag(flag(k))).size()

func setup(k: int, m: Array) -> void:
	i = k; var a := deg_to_rad(m[3]); top = Vector3(m[0], m[1], m[2]); position = top + Vector3(sin(a) * 1.15, -2.35, cos(a) * 1.15); reach = 2.7; tall = 1.5; mark = "fire"; label = "봉화 올리기"; tint = Color("ffb45a"); all_.append(self)
	flame = Flame.new(4.4, Color("ff8a34"), false); add_child(flame); flame.position = top - position + Vector3(0, 1.1, 0); flame.visibility_range_end = 230.0
	halo = Fx.soft(17.0, Color("ff9a44"), 0.45, 520.0); add_child(halo); halo.position = flame.position + Vector3(0, 0.6, 0); halo.visible = false; halo.visibility_range_end = 520.0; warm = [position, 7.5]
	if G.flag(flag(i)): _burn(true)
func _exit_tree() -> void: super(); all_.erase(self)

func ready_for(_h: Hero) -> bool: return on and not lit
func shown() -> bool: return on and not lit

func _burn(quiet := false) -> void:
	lit = true; flame.want = 1.0; halo.visible = true; if quiet: flame.k = 1.0; flame._put()
	if Frost.on: Frost.on.fires.append(warm); Frost.on.puffs.strength("beacon%d" % i, 0.75)

func use(h: Hero) -> void:
	on = false; h._state(Hero.BUSY); h.model.play("cast_in", 0.15); var d := top - h.global_position; h.face = atan2(-d.x, -d.z); Sfx.play("charge", top, -2.0); await get_tree().create_timer(0.75).timeout
	_burn(); G.st.flags[flag(i)] = true; var n := count(); Sfx.play("ignite", top, 2.0); Sfx.play("fire", top, 2.0, 0.8); Fx.blast(top + Vector3(0, 0.4, 0), Color("ffa04a"), 2.6, 1); Fx.motes(top, Color("ffb45a"), 1, 2.2, 0.13, 3.4, -2.2); Fx.light(top + Vector3(0, 1.0, 0), Color("ff9a3c"), 22.0, 1.4); G.rig.shake = 0.18; G.rumble("both", 0.5, 0.25); h.model.play("cheer", 0.25)
	await get_tree().create_timer(0.9).timeout
	if h.state == Hero.BUSY: h._state(Hero.GROUND)
	on = true; G.hud.toast("봉화가 올랐다", "%d / 5" % n, "fire", 3.0); G.main.gain_exp(60); G.note.emit("beacon", i); G.save()

func send(to: Vector3, sec := 6.0) -> void:
	## a spark flies ahead to the hill that is to answer
	if _spark: _spark.queue_free()
	_spark = Node3D.new(); G.main.places.add_child(_spark); _spark.global_position = top + Vector3(0, 2.0, 0); var g := Fx.glow(3.0, Color("ffd08a"), 1.2); _spark.add_child(g); _way = [_spark.global_position, to + Vector3(0, 2.0, 0), 0.0, sec]; Sfx.play("whoosh", top, 0.0, 0.8)

func _process(dt: float) -> void:
	if halo.visible: halo.scale = Vector3.ONE * (8.5 + 0.5 * sin(G.world.clock * 7.0 + i) + 0.35 * sin(G.world.clock * 11.3 + i * 2.0))
	if _way.is_empty() or G.paused: return
	_way[2] += dt; var k: float = _way[2] / _way[3]
	if k >= 1.0: Fx.blast(_spark.global_position, Color("ffd08a"), 1.6, 1); _spark.queue_free(); _spark = null; _way = []; return
	var p: Vector3 = (_way[0] as Vector3).lerp(_way[1], k); p.y += sin(k * PI) * (_way[0] as Vector3).distance_to(_way[1]) * 0.16; _spark.global_position = p
	if fmod(_way[2], 0.07) < dt: Fx.motes(p, Color("ffb45a"), 0, 1.3, 0.13, 0.5, 0.3)
