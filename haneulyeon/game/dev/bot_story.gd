extends "res://dev/bot.gd"
# plays the tale: from=<line>:<step>[,<line>:<step>] sets the save before the start, sec=<limit>, stop=<line>:<step>
var _seen := {}
var stop := []
var lim := 60.0
var every := 3                   # a picture after so many lines
var tracks := []                 # side quests to do one after another
var wide := 0.0                  # a picture after so many seconds of a scene without words
var _wt := 0.0
func prepare() -> void:
	## test state: from=main:7,south:2  party=hani,mujin  lvl=4  lit=centre,south  flags=regions,ember3
	for a in OS.get_cmdline_user_args():
		if a.begins_with("from="): for q in a.trim_prefix("from=").split(","): G.st.quest.side[q.get_slice(":", 0)] = int(q.get_slice(":", 1))
		if a.begins_with("party="): G.st.party = Array(a.trim_prefix("party=").split(",")); G.st.joined = {l1 = G.st.party.filter(func(n): return n != "hani")}
		if a.begins_with("lvl="): G.st.lvl = int(a.trim_prefix("lvl="))
		if a.begins_with("lit="): G.st.lit = Array(a.trim_prefix("lit=").split(","))
		if a.begins_with("flags="): for q in a.trim_prefix("flags=").split(","): G.st.flags[q] = true
func run() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("sec="): lim = float(a.trim_prefix("sec="))
		if a.begins_with("stop="): stop = Array(a.trim_prefix("stop=").split(":"))
		if a.begins_with("every="): every = int(a.trim_prefix("every="))
		if a.begins_with("track="): tracks = Array(a.trim_prefix("track=").split(","))
		if a.begins_with("wide="): wide = float(a.trim_prefix("wide="))
	G.main.talk.auto = true; var h := G.hero; var t := 0.0; var n := 0; var last := ""; var tr := 0.0; var pics := 0; var held := 0.0
	while t < lim:
		var dt := get_process_delta_time(); t += dt; tr += dt
		var q := G.quest
		if tracks.size():
			if q.line(tracks[0]).done: print("done ", tracks[0]); tracks.pop_front()
			if tracks.is_empty(): break
			if q.line(tracks[0]).on: q.track = tracks[0]
		var cur := q.current(); var k := "%s:%d %s" % [cur.id, cur.i, cur.goal] if cur else "-"
		if k != last: print("%5.0f  %s  at %s  | %s lvl%d party%d" % [t, k, str(cur.at.round()) if cur and cur.at != Vector3.INF else "-", st(), G.st.lvl, h.team.size()]); last = k; tr = 0.0
		elif tr > 25.0:
			for j in h.get_slide_collision_count(): var sc := h.get_slide_collision(j); print("      hits ", sc.get_collider().name if sc.get_collider() else "?", " of ", sc.get_collider().get_parent().name if sc.get_collider() else "?", " n ", sc.get_normal(), " at ", sc.get_position(), " depth ", sc.get_depth(), "  pos ", h.global_position, " vel ", h.velocity, " t ", h._t, " wind ", Wind.at(h.global_position), " floor ", h.is_on_floor())
			print("      near ", G.foes.filter(func(f): return f.global_position.distance_to(h.global_position) < 30.0).map(func(f): return "%s %d/%d state %d %s %.1f m%s%s" % [f.kind, f.hp, f.hp_max, f.state, f.global_position.round(), f.global_position.distance_to(h.global_position), " hidden" if f.hidden else "", "" if f.alive() else " dead"]), " mv ", mv, " btn ", btn, " cd %.2f dg %.2f swap %.1f" % [_cd, _dg, h._swap])
			tr = 0.0; print("%5.0f  ... %s busy=%s paused=%s talk=%s foes=%d calm=%.1f  %s" % [t, st(), q.story._busy, G.paused, G.main.talk.open, G.foes.size(), G.main.calm, " ".join(q.story.foes.filter(func(f): return is_instance_valid(f) and f.alive()).map(func(f): return "%s %d/%d state %d %s%s" % [f.kind, f.hp, f.hp_max, f.state, f.global_position.round(), (" hidden" if f.hidden else "") + " t%.1f far%.1f sees%s" % [f.t, f._far, f._sees(h, f._far)]]))])
		if stop.size() and q.line(stop[0]) and q.line(stop[0]).i >= int(stop[1]): break
		if G.main.talk.open and G.main.talk.nm.text != "" and G.main.talk._a > 0.95:
			var key: String = G.main.talk._full
			if not _seen.has(key):
				_seen[key] = 1; print("       %s: %s" % [G.main.talk.nm.text, key.replace("\n", " ")])
				if out != "" and pics < 30 and _seen.size() % every == (1 if every > 1 else 0): pics += 1; await shot("t%02d" % pics)
		if wide > 0.0 and G.paused and G.main.talk._a < 0.05 and G.rig._fk < 0.06:
			_wt += dt
			if _wt > wide and pics < 30: _wt = 0.0; pics += 1; await shot("w%02d" % pics)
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
	for f: Foe in G.foes:
		if f is Imugi and f.alive(): _serpent(f, dt); return
	if e and h.state == Hero.SWIM and cur and cur.at != Vector3.INF:        # nobody fights in the water: out first
		var o := cur.at - h.global_position; o.y = 0; look_to(o, dt); mv = toward(o); btn["jump"] = fmod(clock, 0.6) < 0.1; return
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
	if tracks.size() and not G.quest.line(tracks[0]).on:
		var n: Npc = Npc.by[tracks[0]]; cur = QuestLine.new("x", "x", func(): pass); cur.at = n.global_position; cur.goal = "meet"
	if cur == null or cur.at == Vector3.INF: mv = Vector2.ZERO; return
	var d := cur.at - h.global_position; d.y = 0
	if "석등" in cur.goal and d.length() < 2.2:
		if h.cur != "danhwi": h.swap("danhwi")
		look_to(d, dt); mv = toward(d, 0.5); btn["atk"] = fmod(clock, 0.3) < 0.1; return
	if "바람기둥" in cur.goal and d.length() < 14.0 or h.state == Hero.GLIDE and cur.id == "main" and cur.i in [10, 11]:
		_ascend(cur, d, dt); return
	if "연을 찾자" in cur.goal and cur.at.y - h.global_position.y > 2.0 and d.length() < 14.0: h.teleport(cur.at + Vector3(0, 0.3, 0), 0.0); return
	if h.item and (d.length() < 4.5 or h.item is Pick) and _cd <= 0.0: _cd = 0.6; btn["act"] = true; mv = Vector2.ZERO; return
	if d.length() > 14.0:                      # long roads: skip ahead, walking is tested elsewhere
		var p := cur.at - d.normalized() * 9.0; p.y = Props.top(p.x, p.z, cur.at.y + 7.0)
		if G.world.height(p.x, p.z) > -900.0 or cur.at.y > 100.0: h.teleport(p, atan2(-d.x, -d.z)); G.rig.snap_to(p, h.face)
		return
	look_to(d, dt); mv = toward(d, 1.0) if d.length() > 0.9 else Vector2.ZERO
	if h.state == Hero.CLIMB and mv == Vector2.ZERO: btn["dash"] = fmod(clock, 1.0) < 0.1          # hanging on the very thing it came for
	if h.is_on_wall() and h.state == Hero.GROUND and _cd <= 0.0: _cd = 0.8; btn["jump"] = true

func _ascend(cur: QuestLine, d: Vector3, dt: float) -> void:
	## jump into the column, open the kite, ride to the top, then steer to the island above
	var h := G.hero; var a: Array = G.world.marks.spot.altar; var top := Vector3(a[0], a[1], a[2])
	match h.state:
		Hero.GROUND:
			look_to(d, dt); mv = toward(d) if d.length() > 0.8 else Vector2.ZERO
			if d.length() < 1.6: btn["jump"] = fmod(clock, 0.5) < 0.1
		Hero.AIR: btn["jump"] = fmod(clock, 0.4) < 0.1; mv = Vector2.ZERO
		Hero.GLIDE:
			var to := top - h.global_position if h.global_position.y > top.y + 5.0 else d if "바람기둥" in cur.goal else top - h.global_position
			look_to(to, dt); to.y = 0; mv = toward(to) if to.length() > 1.0 else Vector2.ZERO
			if fmod(clock, 2.0) < dt: print("       glide ", st(), " wind ", Wind.at(h.global_position))

var _sw := 6.0
var _tr := 0.0
func _serpent(b: Imugi, dt: float) -> void:
	var h := G.hero; _sw -= dt; _tr += dt; var c := b.c; var e := h.target; var tgt: Vector3 = e.global_position if e else Vector3(b.pos.x, c.y, b.pos.z); var d := tgt - h.global_position; d.y = 0; var L := d.length(); look_to(b.pos - h.global_position, dt)
	if _tr > 15.0: _tr = 0.0; print("       boss %.0f/%.0f stage %d  %s hp %.0f%%" % [b.hp, b.hp_max, b.stage, h.cur, 100.0 * h.hp[h.cur] / h.max_hp()])
	var danger: bool = (b.phase == Imugi.LUNGE and b.t < 0.3) or (b.phase == Imugi.SLAM) or (b.phase == Imugi.CLIMBUP and b.t > 1.2) or (b.phase == Imugi.BREATH and b.t > 1.1 and b._aim.distance_to(h.global_position) < 9.0 and fmod(b.t, 0.8) < 0.1)
	var far := 9.0 if h.cur in ["seolha", "mujin"] else 2.4; mv = toward(d) if L > far else Vector2.ZERO
	if danger and _dg <= 0.0: _dg = 0.7; mv = toward(Vector3(-d.z, 0, d.x)); btn["dash"] = true; return
	if _sw < 0.0:
		_sw = 7.0; var o := h.team.filter(func(n): return n != h.cur and h.hp[n] > 0.0)
		if o.size(): h.swap(o.pick_random())
	if _dg > 0.35 or _cd > 0.0: return
	_cd = 0.2
	if h.hp[h.cur] < 0.35 * h.max_hp() and G.st.food > 0: btn["food"] = true
	elif h.energy[h.cur] >= h.info().cost and h.bcd[h.cur] <= 0.0 and L < 7.0: btn["burst"] = true
	elif h.cd[h.cur] <= 0.0 and L < 5.0: btn["skill"] = true
	elif L < far + 1.5: btn["atk"] = true
