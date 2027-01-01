extends "res://dev/bot.gd"
# presses every button of every page with the pointer, as a laser or a mouse would
var menu: Menu
func buttons(n: Node, l: Array = []) -> Array:
	for c in n.get_children():
		if c is Button and c.is_visible_in_tree() and not c.disabled: l.append(c)
		buttons(c, l)
	return l
func click(b: Button) -> bool:
	var got := [false]; b.pressed.connect(func(): got[0] = true, CONNECT_ONE_SHOT); menu.bot_point = b.get_global_rect().get_center(); await wait(0.07); menu.bot_press = true; await wait(0.07); menu.bot_press = false; await wait(0.07); return got[0]
func find(t: String) -> Button:
	for b: Button in buttons(menu.root): if b.text.contains(t): return b
	return null
func run() -> void:
	var h := G.hero; menu = G.main.menu; h.set_team(Roster.ORDER); G.main.calm = 9999.0; G.st.party = Roster.ORDER.duplicate(); G.st.food = 3; G.st.coin = 100
	for k in G.main.places.sotdae: G.st.lit.append(k); G.main.places.sotdae[k].lit = true
	h.teleport(at(4, 20), 0.0); G.rig.snap_to(h.global_position, 0.0); await wait(0.5); var total := 0; var dead := []
	for tab in 5:
		var i := 0
		while true:
			await sheet(tab); var l := buttons(menu.root); if i >= l.size(): break
			var b: Button = l[i]; var t := b.text if b.text != "" else String(b.name); i += 1
			if t.contains("처음 화면"): continue
			var r := b.get_global_rect(); if not Rect2(Vector2.ZERO, menu.px).encloses(r) and not b.get_parent().get_parent() is ScrollContainer: dead.append("%d/%s leaves the page %s" % [tab, t, r])
			total += 1; var was := G.opt.duplicate()
			if not await click(b): dead.append("%d/%s at %s" % [tab, t, r.get_center()])
			await wait(0.1); if tab == 4: for k in was: G.opt[k] = was[k]
	check("every button answers", dead.is_empty(), "%d pressed\n     %s" % [total, "\n     ".join(dead)]); G.main.apply()
	# from shrine to shrine by map
	for k: String in ["south", "north", "west", "east", "centre"]:
		await sheet(0); var p: Vector3 = G.main.places.sotdae[k].global_position; var go_: Button = null
		for b: Button in buttons(menu.root): if b.get_meta("shrine", "") == k: go_ = b
		if go_: await click(go_)
		await wait(2.6); check("map leads to " + k, h.global_position.distance_to(p) < 8.0 and not G.paused and not menu.on, "%.1f m" % h.global_position.distance_to(p))
	# the model of the land: first press chooses a shrine, the second goes there
	await sheet(0); var iz := menu.room.isle; var pin_ := Vector3.ZERO
	for q: Array in iz.pins: if q[2] == "north": pin_ = q[0].global_position
	check("the pointer finds a pin", iz.under(G.rig.head(), (pin_ - G.rig.head()).normalized()) == "north", iz.under(G.rig.head(), (pin_ - G.rig.head()).normalized())); menu.pick("north"); await wait(0.2); check("a pin chooses", menu.on and menu.pick_ == "north", menu.pick_); menu.pick("north"); await wait(2.6); check("and then travels", not menu.on and h.global_position.distance_to(G.main.places.sotdae.north.global_position) < 8.0, "%.1f" % h.global_position.distance_to(G.main.places.sotdae.north.global_position))
	var hid := []; for c in G.main.get_children(): if c is Node3D and not c.visible: hid.append(c.get_class() + ":" + String(c.name))
	print("   hidden in play: ", hid)
	for q in [["1인칭", "view", "first"], ["3인칭", "view", "third"]]:
		await sheet(4); await click(find(q[0])); check(q[0], G.opt[q[1]] == q[2], G.opt.view)
	menu.toggle(false); await wait(0.6); check("menu closes", not G.paused and not menu.on, "")
func sheet(tab: int) -> void:
	## the page, open and still
	var t := 0.0
	while t < 6.0:
		if menu.on and not menu.busy: break
		if not menu.on and not menu.busy and not G.paused: menu.toggle(true, tab)
		await frame(); t += get_process_delta_time()
	if menu.tab != tab: menu.show_tab(tab)
	await wait(0.12)
