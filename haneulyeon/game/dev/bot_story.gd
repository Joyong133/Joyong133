extends "res://dev/bot.gd"
# plays the tale: from=<line>:<step>[,<line>:<step>] sets the save before the start, sec=<limit>, stop=<line>:<step>
var _seen := {}
var stop := []
var lim := 60.0
func prepare() -> void:
	## test state: from=main:7,south:2  party=hani,mujin  lvl=4  lit=centre,south  flags=regions,ember3
	for a in OS.get_cmdline_user_args():
		if a.begins_with("from="): for q in a.trim_prefix("from=").split(","): G.st.quest.side[q.get_slice(":", 0)] = int(q.get_slice(":", 1))
		if a.begins_with("party="): G.st.party = Array(a.trim_prefix("party=").split(","))
		if a.begins_with("lvl="): G.st.lvl = int(a.trim_prefix("lvl="))
		if a.begins_with("lit="): G.st.lit = Array(a.trim_prefix("lit=").split(","))
		if a.begins_with("flags="): for q in a.trim_prefix("flags=").split(","): G.st.flags[q] = true
func run() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("sec="): lim = float(a.trim_prefix("sec="))
		if a.begins_with("stop="): stop = Array(a.trim_prefix("stop=").split(":"))
	G.main.talk.auto = true; var h := G.hero; var t := 0.0; var n := 0; var last := ""; var tr := 0.0; var pics := 0; var held := 0.0
	while t < lim:
		var dt := get_process_delta_time(); t += dt; tr += dt
		var q := G.quest; var cur := q.current(); var k := "%s:%d %s" % [cur.id, cur.i, cur.goal] if cur else "-"
		if k != last: print("%5.0f  %s  at %s  | %s lvl%d party%d" % [t, k, str(cur.at.round()) if cur and cur.at != Vector3.INF else "-", st(), G.st.lvl, h.team.size()]); last = k; tr = 0.0
		elif tr > 25.0: tr = 0.0; print("%5.0f  ... %s busy=%s paused=%s talk=%s foes=%d" % [t, st(), q.story._busy, G.paused, G.main.talk.open, G.foes.size()])
		if stop.size() and q.line(stop[0]) and q.line(stop[0]).i >= int(stop[1]): break
		if G.main.talk.open and G.main.talk.nm.text != "" and G.main.talk._a > 0.95:
			var key: String = G.main.talk._full
			if not _seen.has(key):
				_seen[key] = 1; print("       %s: %s" % [G.main.talk.nm.text, key.replace("\n", " ")])
				if out != "" and pics < 14 and _seen.size() % 3 == 1: pics += 1; await shot("t%02d" % pics)
		if G.paused or G.main.talk.open or not h.alive(): mv = Vector2.ZERO; btn.clear(); await frame(); continue
		_act(dt, cur); await frame()
	var l := []
	for x in G.quest.lines: l.append("%s=%d" % [x.id, x.i])
	check("story", stop.is_empty() or G.quest.line(stop[0]).i >= int(stop[1]), " ".join(l) + "  party " + str(G.st.party) + " lvl %d coin %d" % [G.st.lvl, G.st.coin])
var _cd := 0.0
var _dg := 0.0
func _act(dt: float, cur: QuestLine) -> void:
	var h := G.hero; _cd -= dt; _dg -= dt
	for k in btn: btn[k] = false
	var e: Foe = null; var bd := 26.0
	for f: Foe in G.foes:
		if f.alive() and not f.hidden and f.state != Foe.IDLE and f.global_position.distance_to(h.global_position) < bd: bd = f.global_position.distance_to(h.global_position); e = f
	if e:
		var d := e.global_position - h.global_position; look_to(d if e.kind != "shade" else d.rotated(Vector3.UP, 0.9), dt); var danger := false
		for f: Foe in G.foes: danger = danger or (f.state in [Foe.WIND, Foe.BLOW, Foe.CHARGE] and f.global_position.distance_to(h.global_position) < 4.5 and f.t > 0.1)
		var far: float = 9.0 if h.cur in ["seolha", "mujin"] else 2.0
		mv = toward(d) if bd > far else Vector2.ZERO
		if danger and _dg <= 0.0: _dg = 0.9; mv = toward(Vector3(-d.z, 0, d.x)); btn["dash"] = true
		elif _cd <= 0.0 and bd < far + 1.5:
			_cd = 0.18
			if h.energy[h.cur] >= h.info().cost and h.bcd[h.cur] <= 0.0: btn["burst"] = true
			elif h.cd[h.cur] <= 0.0: btn["skill"] = true
			else: btn["atk"] = true
		if h.team.size() > 1 and fmod(clock, 7.0) < dt: h.swap(h.team[(h.team.find(h.cur) + 1) % h.team.size()])
		if h.hp[h.cur] < h.max_hp() * 0.35: btn["food"] = true
		return
	if cur == null or cur.at == Vector3.INF: mv = Vector2.ZERO; return
	var d := cur.at - h.global_position; d.y = 0
	if h.item and (d.length() < 4.5 or h.item is Pick) and _cd <= 0.0: _cd = 0.6; btn["act"] = true; mv = Vector2.ZERO; return
	if d.length() > 14.0:                      # long roads: skip ahead, walking is tested elsewhere
		var p := cur.at - d.normalized() * 9.0; p.y = Props.top(p.x, p.z, cur.at.y + 7.0)
		if G.world.height(p.x, p.z) > -900.0 or cur.at.y > 100.0: h.teleport(p, atan2(-d.x, -d.z)); G.rig.snap_to(p, h.face)
		return
	look_to(d, dt); mv = toward(d, 1.0) if d.length() > 0.9 else Vector2.ZERO
	if h.is_on_wall() and h.state == Hero.GROUND and _cd <= 0.0: _cd = 0.8; btn["jump"] = true
