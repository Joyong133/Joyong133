extends Node3D
## Boot, frame order and everything that touches several systems at once.

var world: World
var hero: Hero
var rig: Rig
var calm := 0.0                 # seconds during which monsters ignore the hero
var dark := false
var _slow_t := 0.0
var bot: Node

func _ready() -> void:
	G.main = self; get_tree().set_auto_accept_quit(true)
	var a := OS.get_cmdline_user_args(); G.load_save(true)
	var x := XRServer.find_interface("OpenXR")
	if x and x.is_initialized():
		G.vr = true; get_viewport().use_xr = true; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	world = World.new(); G.world = world; add_child(world); world.build()
	rig = Rig.new(); G.rig = rig; add_child(rig)
	hero = Hero.new(); G.hero = hero; add_child(hero); hero.set_team(G.st.party)
	var s: Array = world.marks.spawn; hero.teleport(Vector3(s[0], world.height(s[0], s[2]), s[2]), deg_to_rad(s[3] + 180.0)); rig.snap_to(hero.global_position, hero.face)
	world.trees.refresh(rig.head(), rig.fwd())
	for q in a:
		if q.begins_with("bot="): bot = load("res://dev/%s.gd" % q.trim_prefix("bot=")).new(); G.bot = true; add_child(bot)
	if not G.vr and not G.bot: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: G.ctl.look += e.relative

func _process(dt0: float) -> void:
	var dt := minf(dt0, 0.05)
	if _slow_t > 0.0:
		_slow_t -= dt0 / maxf(Engine.time_scale, 0.05)
		if _slow_t <= 0.0: Engine.time_scale = 1.0
	if G.bot: bot.drive(dt)
	elif G.vr: G.ctl.poll_xr(rig.left, rig.right)
	else: G.ctl.poll_desktop()
	G.ctl.flush()
	calm = maxf(calm - dt, 0.0); Foe.busy = maxf(Foe.busy - dt, 0.0)
	if not G.paused:
		hero.tick(dt); Shot.tick_all(dt); Zone.tick_all(dt); Rock.tick_all(dt)
		for f: Foe in G.foes.duplicate():
			if is_instance_valid(f): f.tick(dt)
	if not rig.free: rig.follow(hero, dt)
	world.tick(dt if not G.paused else 0.0, rig.head(), rig.fwd(), hero.global_position)

func slow(k: float, sec: float) -> void:
	Engine.time_scale = k; _slow_t = sec

func reward(f: Foe) -> void:
	G.st.foes_down += 1; G.st.coin += f.info.get("coin", 0); hero.gain(9.0); gain_exp(f.info.get("exp", 5))

func gain_exp(x: int) -> void:
	G.st.exp += x
	while G.st.exp >= Roster.need(G.st.lvl):
		G.st.exp -= Roster.need(G.st.lvl); G.st.lvl += 1; hero.heal(9999.0, true); G.note.emit("level", G.st.lvl); Sfx.jingle("levelup"); Fx.swap(hero.global_position, Color("ffe08a"))

func defeated() -> void:
	calm = 6.0; await get_tree().create_timer(1.0).timeout
	hero.revive_all(); hero.teleport(hero.safe_pos, hero.face)
