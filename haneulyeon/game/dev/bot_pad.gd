extends "res://dev/bot.gd"
# the first minutes with pretended Quest controllers: every press goes the way of a real one, from the tracker to the game.
#   -- bot=bot_pad play=title      start with an empty user folder: XDG_DATA_HOME=<dir>
var L: XRControllerTracker
var R: XRControllerTracker

func _ready() -> void:
	G.bot = false; G.vr = true
	L = _hand("left_hand", XRPositionalTracker.TRACKER_HAND_LEFT, -0.2); R = _hand("right_hand", XRPositionalTracker.TRACKER_HAND_RIGHT, 0.2)
	G.rig.cam.position = Vector3(0.05, 1.25, 0.02); var s: Array = G.rig._stand
	if s.size(): G.rig.stand(s[0], s[1])
	else: G.rig.recenter(0.0)
	await super()

func _hand(n: String, side: int, x: float) -> XRControllerTracker:
	var t := XRControllerTracker.new(); t.name = n; t.hand = side; XRServer.add_tracker(t); t.set_pose("aim", Transform3D(Basis(), Vector3(x, 1.0, -0.3)), Vector3.ZERO, Vector3.ZERO, XRPose.XR_TRACKING_CONFIDENCE_HIGH); return t

func press(t: XRControllerTracker, k: String, sec := 0.1, v: Variant = true) -> void:
	t.set_input(k, v); await wait(sec); t.set_input(k, 0.0 if v is float else Vector2.ZERO if v is Vector2 else false); await wait(0.06)

func click(b: Board, text: String) -> bool:
	## point the beam at a button and pull the trigger
	for c: Button in b.root.find_children("*", "Button", true, false):
		if c.is_queued_for_deletion() or not c.is_visible_in_tree() or not (c.text.begins_with(text) or c.find_children("*", "Label", true, false).any(func(l): return l.text == text)): continue
		var p := c.get_global_rect().get_center(); var to := b.global_transform * Vector3((p.x / b.px.x - 0.5) * b.wide, (0.5 - p.y / b.px.y) * b.wide * b.px.y / b.px.x, 0.0)
		var o := G.rig.global_transform * Vector3(0.2, 1.0, -0.2); R.set_pose("aim", G.rig.global_transform.affine_inverse() * Transform3D(Basis.looking_at(to - o, Vector3.UP), o), Vector3.ZERO, Vector3.ZERO, XRPose.XR_TRACKING_CONFIDENCE_HIGH)
		await wait(0.2); await press(R, "trigger", 0.12, 1.0); return true
	print("   no button called ", text); return false

func before(b: Board) -> float:
	## how far a page is from its place, a little to the right of the eyes
	var d := b.global_position - G.rig.head(); d.y = 0; return (d - Basis(Vector3.UP, deg_to_rad(-Menu.SIDE)) * G.rig.flat() * 1.72).length()

func until(f: Callable, sec: float) -> bool:
	var t := 0.0
	while t < sec and not f.call(): await frame(); t += get_process_delta_time()
	return f.call()

func converse() -> Array:
	## read a conversation with X, trigger and A in turn -> [presses, different lines]
	var tk := G.main.talk; var n := 0; var keys := [[L, "ax_button", true], [R, "trigger", 1.0], [R, "ax_button", true]]; var said := {}
	while tk.open and n < 90: said[tk._full] = true; var q: Array = keys[n % 3]; await press(q[0], q[1], 0.08, q[2]); await wait(0.12); n += 1
	await until(func(): return not G.paused, 4.0); return [n, said.size()]

func run() -> void:
	var m := G.main; G.opt.turn = "snap"; m.title.place(2.0, 0.10); await wait(0.6); check("nothing is saved yet", not G.has_save())
	await click(m.title, "새로 시작"); check("beam and trigger start a new tale", await until(func(): return m.playing, 30.0))
	check("the first scene opens", await until(func(): return m.talk.open and m.talk.box.visible, 40.0))
	var c := await converse(); check("X, trigger and A lead through the conversation", not m.talk.open and not G.paused and c[1] >= 11, "%d presses, %d lines" % c)
	check("the tale goes on", await until(func(): return G.quest.line("main").i == 1, 3.0), G.quest.line("main").i)
	var h := G.hero; await wait(0.6); var p := h.global_position; L.set_input("primary", Vector2(0, 1)); await wait(1.4); var d := h.global_position - p; d.y = 0; check("left stick walks", d.length() > 3.0 and d.normalized().dot(G.rig.flat()) > 0.8, d)
	await press(R, "ax_button", 0.08); await wait(0.1); check("A jumps", h.state == Hero.AIR, st()); L.set_input("primary", Vector2.ZERO); await until(func(): return h.state == Hero.GROUND, 3.0); await wait(0.4)
	R.set_input("by_button", true); await wait(0.08); check("B dodges", h.state == Hero.DASH, st()); R.set_input("by_button", false); await wait(0.9)
	L.set_input("primary_click", true); await wait(0.08); check("so does the left stick click", h.state == Hero.DASH, st()); L.set_input("primary_click", false); await wait(0.9)
	var y := G.rig.view_yaw(); await press(R, "primary", 0.2, Vector2(1, 0)); check("right stick turns by a step", absf(wrapf(y - G.rig.view_yaw(), -PI, PI) - deg_to_rad(30.0)) < 0.03, rad_to_deg(y - G.rig.view_yaw()))
	G.opt.turn = "smooth"; y = G.rig.view_yaw(); await press(R, "primary", 0.3, Vector2(-1, 0)); check("or smoothly", wrapf(G.rig.view_yaw() - y, -PI, PI) > deg_to_rad(25.0), rad_to_deg(G.rig.view_yaw() - y)); G.opt.turn = "snap"
	R.set_input("trigger", 1.0); await wait(0.1); check("trigger strikes", h.state == Hero.ATTACK, st()); R.set_input("trigger", 0.0); await wait(1.4)
	await press(R, "grip", 0.1, 1.0); await wait(0.1); check("right grip: skill", h.cd[h.cur] > 0.0, h.cd[h.cur]); await wait(2.0); h.energy[h.cur] = 999.0; await press(L, "trigger", 0.1, 1.0); await wait(0.1); check("left trigger: burst", h.bcd[h.cur] > 0.0, h.bcd[h.cur]); await wait(3.0)
	var team: Array = h.team.duplicate(); h.set_team(["hani", "danhwi"]); L.set_input("grip", 1.0); await wait(0.04); check("left grip opens the wheel", m.wheel.open)
	for i in 40: await frame()
	var a0 := Roster.ORDER.find("danhwi") * TAU / 5.0; L.set_input("primary", Vector2(sin(a0), cos(a0)))
	for i in 12: await frame()
	L.set_input("grip", 0.0); L.set_input("primary", Vector2.ZERO); await wait(0.3); check("stick and release change the hero", not m.wheel.open and h.cur == "danhwi", h.cur); h._swap = 0.0; h.swap("hani", true); h.set_team(team); await wait(0.4)
	await press(L, "by_button", 0.1); await wait(0.5); check("Y opens the menu", m.menu.on and G.paused); await click(m.menu, "설정"); await wait(0.3); await click(m.menu, "1인칭"); check("the beam changes a setting", G.opt.view == "first", G.opt.view); await wait(0.5); check("the page stays before the eyes", before(m.menu) < 0.03, before(m.menu)); await click(m.menu, "3인칭"); check("and back", G.opt.view == "third", G.opt.view)
	await wait(0.5); await click(m.menu, "가깝게"); await wait(1.0); check("nearer camera, same page", before(m.menu) < 0.03 and G.opt.dist < 3.0, [before(m.menu), G.opt.dist]); await click(m.menu, "보통"); await wait(0.6)
	y = G.rig.view_yaw(); await press(R, "primary", 0.2, Vector2(0.8, 0.6)); check("scrolling does not turn the viewer", absf(wrapf(G.rig.view_yaw() - y, -PI, PI)) < 0.01, rad_to_deg(G.rig.view_yaw() - y)); await click(m.menu, "모험"); await wait(0.2); await press(L, "by_button", 0.1); await wait(0.5); check("Y closes it", not m.menu.on and not G.paused)
	await press(L, "menu_button", 0.1); await wait(0.5); check("so does the menu button", m.menu.on); await press(L, "menu_button", 0.1); await wait(0.5)
	var s: Node3D = m.places.sotdae.centre if "centre" in m.places.sotdae else m.places.sotdae.values()[0]
	var w := h.global_position - s.global_position; w.y = 0; var a := s.global_position + w.normalized() * 2.4; h.teleport(at(a.x, a.z), atan2(w.x, w.z)); await until(func(): return h.item != null, 3.0); check("something to touch", h.item != null, h.item.label if h.item else "")
	await press(L, "ax_button", 0.1); check("X lights the shrine", await until(func(): return m.talk.open and m.talk.box.visible, 14.0), G.st.sotdae if "sotdae" in G.st else ""); c = await converse(); check("and the tale goes on", await until(func(): return G.quest.line("main").i == 2, 5.0), "%d presses, %d lines" % c)
	check("saved", G.has_save()); m.calm = 0.0; Foe.spawn("goblin", 2, 1, h.global_position + h.fwd() * 4.0, h.face + PI); await wait(0.5); await press(R, "primary_click", 0.1); check("right stick click locks on", h.locked, h.target)
	XRServer.remove_tracker(L); XRServer.remove_tracker(R)
