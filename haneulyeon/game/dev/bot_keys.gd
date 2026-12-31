extends "res://dev/bot.gd"
# the first minutes with a real keyboard and mouse: xdotool presses them, the window system delivers them.
#   -- bot=bot_keys play=title      start with an empty user folder (XDG_DATA_HOME=<dir>) inside xvfb-run, without --fixed-fps
func _ready() -> void:
	G.bot = false; G.vr = false; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; await super()

func x(a: Array) -> void: OS.execute("xdotool", a)
func key(k: String, sec := 0.12) -> void: x(["keydown", k]); await wait(sec); x(["keyup", k]); await wait(0.08)
func click(sec := 0.12, b := "1") -> void: x(["mousedown", b]); await wait(sec); x(["mouseup", b]); await wait(0.08)
func until(f: Callable, sec: float) -> bool:
	var t := 0.0
	while t < sec and not f.call(): await frame(); t += get_process_delta_time()
	return f.call()

func at_button(b: Board, text: String) -> bool:
	## put the real mouse over a button of a board
	for c: Button in b.root.find_children("*", "Button", true, false):
		if c.is_queued_for_deletion() or not c.is_visible_in_tree() or not (c.text.begins_with(text) or c.find_children("*", "Label", true, false).any(func(l): return l.text == text)): continue
		var p := c.get_global_rect().get_center(); var to := b.global_transform * Vector3((p.x / b.px.x - 0.5) * b.wide, (0.5 - p.y / b.px.y) * b.wide * b.px.y / b.px.x, 0.0)
		var s := G.rig.cam.unproject_position(to) + Vector2(get_window().position); x(["mousemove", str(roundi(s.x)), str(roundi(s.y))]); await wait(0.25); return true
	print("   no button called ", text); return false

func converse() -> Array:
	var tk := G.main.talk; var n := 0; var said := {}
	while tk.open and n < 90:
		said[tk._full] = true
		if n % 3 == 1: await click(0.1)
		else: await key(["f", "", "space"][n % 3], 0.1)
		await wait(0.1); n += 1
	await until(func(): return not G.paused, 4.0); return [n, said.size()]

func run() -> void:
	var m := G.main; x(["mousemove", str(get_window().position.x + 5), str(get_window().position.y + 5)]); await wait(1.0); check("nothing is saved yet", not G.has_save()); check("window has the keyboard", get_window().has_focus())
	await click(0.1); await wait(0.2)                  # without a window manager the first click only moves the focus
	await at_button(m.title, "새로 시작"); await click(0.15); check("a click starts a new tale", await until(func(): return m.playing, 40.0)); check("the mouse is caught", Input.mouse_mode == Input.MOUSE_MODE_CAPTURED)
	check("the first scene opens", await until(func(): return m.talk.open and m.talk.box.visible, 40.0))
	var c := await converse(); check("F, click and space lead through the conversation", not m.talk.open and not G.paused and c[1] >= 11, "%d presses, %d lines" % c); check("the tale goes on", await until(func(): return G.quest.line("main").i == 1, 3.0), G.quest.line("main").i)
	var h := G.hero; await wait(0.6); var p := h.global_position; x(["keydown", "w"]); await wait(1.4); var d := h.global_position - p; d.y = 0; check("W walks", d.length() > 3.0 and d.normalized().dot(G.rig.flat()) > 0.8, d); x(["keydown", "Control_L"]); await wait(0.8); check("Ctrl slows down", h.velocity.length() < 3.0 and h.velocity.length() > 0.5, h.velocity.length()); x(["keyup", "Control_L"]); await wait(0.4)
	await key("space", 0.1); check("space jumps", h.state == Hero.AIR, st()); x(["keyup", "w"]); await until(func(): return h.state == Hero.GROUND, 3.0); await wait(0.4)
	x(["keydown", "Shift_L"]); await wait(0.15); check("shift dodges", h.state == Hero.DASH, st()); x(["keyup", "Shift_L"]); await wait(0.9)
	var y := G.rig.yaw; var pi_ := G.rig.pitch; for i in 6: x(["mousemove_relative", "--", "30", "10"]); await wait(0.05)
	check("the mouse turns the view", absf(wrapf(G.rig.yaw - y, -PI, PI)) > 0.2 and G.rig.pitch < pi_ - 0.05, [wrapf(G.rig.yaw - y, -PI, PI), G.rig.pitch - pi_])
	x(["mousedown", "1"]); await wait(0.15); check("click strikes", h.state == Hero.ATTACK, st()); x(["mouseup", "1"]); await wait(1.4)
	await key("e"); check("E: skill", h.cd[h.cur] > 0.0, h.cd[h.cur]); await wait(2.0); h.energy[h.cur] = 999.0; await key("q"); check("Q: burst", h.bcd[h.cur] > 0.0, h.bcd[h.cur]); await wait(3.0)
	var team: Array = h.team.duplicate(); h.set_team(["hani", "danhwi"]); x(["keydown", "Tab"]); await until(func(): return m.wheel.open, 1.0); check("Tab opens the wheel", m.wheel.open)
	for i in 40: await frame()
	var a0 := Roster.ORDER.find("danhwi") * TAU / 5.0
	for i in 8: x(["mousemove_relative", "--", str(roundi(sin(a0) * 30)), str(roundi(-cos(a0) * 30))]); await frame(); await frame()
	x(["keyup", "Tab"]); await wait(0.3); check("mouse and release change the hero", not m.wheel.open and h.cur == "danhwi", h.cur); h._swap = 0.0; await key("1"); check("1 brings the first one back", h.cur == Roster.ORDER[0], h.cur); h._swap = 0.0; h.swap("hani", true); h.set_team(team); await wait(0.4)
	await key("v"); await wait(0.3); check("V: through the hero's eyes", G.opt.view == "first" and G.rig.first, G.opt.view); await key("v"); await wait(0.3); check("and back", G.opt.view == "third", G.opt.view)
	await key("Escape"); await wait(0.5); check("Esc opens the menu", m.menu.on and G.paused); check("the mouse is free", Input.mouse_mode == Input.MOUSE_MODE_VISIBLE); await at_button(m.menu, "설정"); await click(); await wait(0.3); await at_button(m.menu, "1인칭"); await click(); check("a click changes a setting", G.opt.view == "first", G.opt.view); await at_button(m.menu, "3인칭"); await click(); check("and back again", G.opt.view == "third", G.opt.view)
	await at_button(m.menu, "모험"); await click(); await key("Escape"); await wait(0.5); check("Esc closes it", not m.menu.on and not G.paused and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED)
	await key("m"); await wait(0.5); check("M opens the map", m.menu.on, m.menu.tab); await key("m"); await wait(0.5)
	if m.menu.on: await key("Escape"); await wait(0.5)
	var s: Node3D = m.places.sotdae.centre; var w := h.global_position - s.global_position; w.y = 0; var a := s.global_position + w.normalized() * 2.4; h.teleport(at(a.x, a.z), atan2(w.x, w.z)); check("something to touch", await until(func(): return h.item != null, 3.0), h.item.label if h.item else "")
	await key("f"); check("F lights the shrine", await until(func(): return m.talk.open and m.talk.box.visible, 14.0)); c = await converse(); check("and the tale goes on", await until(func(): return G.quest.line("main").i == 2, 5.0), "%d presses, %d lines" % c)
	m.calm = 0.0; Foe.spawn("goblin", 2, 1, h.global_position + h.fwd() * 4.0, h.face + PI); await wait(0.5); await key("r"); check("R locks on", h.locked, h.target); check("saved", G.has_save())
