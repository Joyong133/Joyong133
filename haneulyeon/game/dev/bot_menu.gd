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
			if not menu.on: menu.toggle(true, tab); await wait(0.35)
			if menu.tab != tab: menu.show_tab(tab); await wait(0.1)
			var l := buttons(menu.root); if i >= l.size(): break
			var b: Button = l[i]; var t := b.text if b.text != "" else String(b.name); i += 1
			if t.contains("처음 화면"): continue
			var r := b.get_global_rect(); if not Rect2(Vector2.ZERO, menu.px).encloses(r): dead.append("%d/%s leaves the page %s" % [tab, t, r])
			total += 1; var was := G.opt.duplicate()
			if not await click(b): dead.append("%d/%s at %s" % [tab, t, r.get_center()])
			await wait(0.1); if tab == 4: for k in was: G.opt[k] = was[k]
	check("every button answers", dead.is_empty(), "%d pressed\n     %s" % [total, "\n     ".join(dead)]); G.main.apply()
	# from shrine to shrine by map
	for k: String in ["south", "north", "west", "east", "centre"]:
		if not menu.on: menu.toggle(true, 0); await wait(0.35)
		menu.show_tab(0); await wait(0.1); var p: Vector3 = G.main.places.sotdae[k].global_position; menu.bot_point = _on_map(p); await wait(0.1); menu.bot_press = true; await wait(0.08); menu.bot_press = false; await wait(0.2); var go_ := find("가기")
		if go_ == null: go_ = find("이동")
		if go_: await click(go_)
		await wait(2.4); check("map leads to " + k, h.global_position.distance_to(p) < 8.0 and not G.paused, "%.1f m, button %s" % [h.global_position.distance_to(p), go_.text if go_ and is_instance_valid(go_) else "-"])
	for q in [["1인칭", "view", "first"], ["3인칭", "view", "third"]]:
		if not menu.on: menu.toggle(true, 4); await wait(0.35)
		await click(find(q[0])); check(q[0], G.opt[q[1]] == q[2], G.opt.view)
	menu.toggle(false); await wait(0.4); check("menu closes", not G.paused and not menu.on, "")
func _on_map(p: Vector3) -> Vector2:
	for b: Button in buttons(menu.root):
		if b.has_meta("shrine") and G.main.places.sotdae[b.get_meta("shrine")].global_position == p: return b.get_global_rect().get_center()
	return Vector2(-1, -1)
