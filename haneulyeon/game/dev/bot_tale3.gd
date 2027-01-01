extends "res://dev/bot_tale2.gd"
# plays the tale of the third land: land=l3 from=main:4 stop=main:7 …   what the steps before have changed is given.   weak=1: the two great ones have little left
const LIT := {spring = 8, lake = 13, birch = 18, fort = 21, fire = 24}
func prepare() -> void:
	var given := {}; for a in OS.get_cmdline_user_args(): if a.begins_with("from="): for q in a.trim_prefix("from=").split(","): given[q.get_slice(":", 0)] = int(q.get_slice(":", 1))
	var s := G.st; var own_party := false; for a in OS.get_cmdline_user_args(): own_party = own_party or a.begins_with("party=")
	for k in given: s.quest.side[k] = given[k]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("party="): s.party = Array(a.trim_prefix("party=").split(",")); s.joined = {l1 = s.party.filter(func(n): return n != "hani")}
		if a.begins_with("lvl="): s.lvl = int(a.trim_prefix("lvl="))
		if a.begins_with("flags="): for q in a.trim_prefix("flags=").split(","): s.flags[q] = true
	var i := int(s.quest.side.get("main", 0))
	if not own_party:
		if s.party.size() < 2: s.party = ["hani"] + Crew.FIRST
		if i >= 5: Crew.meet("hojin")
	for k: String in LIT: if i >= LIT[k] and not k in s.lit: s.lit.append(k)
	if i >= 6: for k in 3: s.flags["l3_plug%d" % k] = true
	if i >= 23: for k in 5: s.flags["l3_beacon%d" % k] = true
	if i >= 24: s.flags.l3_clear = true
	if i >= 27: s.flags.l3_awake = true
	if i >= 30: s.flags.l3_ended = true
	s.food = 12; s.lvl = maxi(s.lvl, 22)

func _near(d: Vector3) -> bool: return d.length() < 14.0
func _walk(p: Vector3, dt: float, tol := 0.9, run := false) -> void:
	var h := G.hero; var d := p - h.global_position; d.y = 0; look_to(d, dt); mv = toward(d) if d.length() > tol else Vector2.ZERO; btn.dash = run and d.length() > 6.0
	if h.is_on_wall() and h.state == Hero.GROUND and _cd <= 0.0: _cd = 0.8; btn.jump = true

const BENDS := [Vector2(-106, -52), Vector2(-104.5, -62), Vector2(-109, -70), Vector2(-118, -75.5), Vector2(-128, -78.5), Vector2(-138, -80.5), Vector2(-147, -82), Vector2(-153, -85.5), Vector2(-152.5, -91), Vector2(-146, -93.6), Vector2(-139, -93)]
const ICY := [Vector2(-4, -134), Vector2(2, -124), Vector2(12, -110), Vector2(18, -94), Vector2(19, -78), Vector2(14, -62), Vector2(6, -46), Vector2(2, -31), Vector2(4, -16)]
var _step := 0
var _lit := 0.0
func _act(dt: float, cur: QuestLine) -> void:
	var h := G.hero; var hot := false
	for f: Foe in G.foes:
		if f is Jangsan and f.alive(): _pale(f, dt); return
		if f is Sangun and not f.rest and f.phase not in [Sangun.HEAVE, Sangun.CALM]: _tiger(f, dt); return
		hot = hot or (f.alive() and not f.hidden and f.state != Foe.IDLE and f.global_position.distance_to(h.global_position) < 26.0)
	if h.state == Hero.BUSY and not (h.item is IceHole): mv = Vector2.ZERO; for k in btn: btn[k] = false
	if h.state == Hero.BUSY and cur and not "빙어를 낚자" in cur.goal: for w in Item.all: if w is IceHole and w.now != IceHole.FREE: mv = Vector2(0, 1); return                # up from the ice: whoever walks puts the rod away
	if cur == null or (cur.goal == "" and not hot): super(dt, cur); return
	_cd -= dt; _lit -= dt; var g := cur.goal; var d := cur.at - h.global_position if cur.at != Vector3.INF else Vector3.ZERO; d.y = 0
	if "종소리를" in g:
		if hot: super(dt, cur); return
		for k in btn: btn[k] = false
		_bells(dt, cur); return
	if "눈보라 속에서" in g: mv = Vector2.ZERO; return
	if "낯익은" in g or "발자국을 따라가자" in g and cur.i == 2: for k in btn: btn[k] = false
	if "낯익은" in g or "발자국을 따라가자" in g and cur.i == 2: _walk(cur.at, dt, 1.6, d.length() > 9.0); return
	if "벼랑길을" in g and not hot:
		for k in btn: btn[k] = false
		if _step == 0 and h.global_position.distance_to(at(-106, -52)) > 8.0: _hop(at(-106, -46), at(-106, -52)); return
		if h.item is Hearth and _cd <= 0.0: _cd = 1.0; btn.act = true; return
		if _step < BENDS.size(): var v: Vector2 = BENDS[_step]; if Vector2(h.global_position.x, h.global_position.z).distance_to(v) < 2.6: _step += 1
		_walk(at(BENDS[mini(_step, BENDS.size() - 1)].x, BENDS[mini(_step, BENDS.size() - 1)].y), dt, 1.0)
		if fmod(clock, 8.0) < dt: print("       climb %d  %s warm %.0f storm %.2f" % [_step, st(), Frost.on.of(h.cur), Frost.on.felt])
		return
	if "연썰매로" in g:
		for k in btn: btn[k] = false
		if _step < ICY.size() and _step < 9:
			if _step == 0 and h.global_position.distance_to(at(-4, -134)) > 15.0: _hop(at(-4, -136), at(2, -122)); return
			var v: Vector2 = ICY[_step]; var o := at(v.x, v.y); if Vector2(h.global_position.x, h.global_position.z).distance_to(v) < 5.0: _step += 1
			_walk(o, dt, 1.0); btn.dash = h.state != Hero.SLED
			if fmod(clock, 2.0) < dt: print("       ice %d  %s" % [_step, st()])
			return
		super(dt, cur); return
	if "얼음" in g and "막힌 물길" in g or "막힌 물길을" in g:
		if hot: super(dt, cur); return
		for k in btn: btn[k] = false
		if d.length() > 14.0: super(dt, cur); return
		lead_with("danhwi"); look_to(d, dt); mv = toward(d, 0.6) if d.length() > 2.0 else Vector2.ZERO; btn.atk = d.length() < 2.6 and fmod(clock, 0.3) < 0.1; return
	if "몰려드는" in g:
		for w in Item.all: if w is Hwacha and w.ready_for(h) and hot and _lit <= 0.0:                  # once in a while: behind the cart, seen from the gate
			var e: Foe = null; for f: Foe in G.foes: if f.alive() and not f.hidden and f.global_position.distance_to(w.global_position) < 24.0 and f.global_position.distance_to(w.global_position) > 7.0: e = f
			if e: _lit = 7.0; var b: Vector3 = w.global_position + (w.global_position - e.global_position).normalized() * Vector3(1.9, 0, 1.9); b.y = w.global_position.y; var n0 := _alive(); _hop(b, w.global_position); w.use(h); await get_tree().create_timer(2.6).timeout; print("       fire cart: %d -> %d standing" % [n0, _alive()]); return
		super(dt, cur); return
	if "빙어를 낚자" in g:
		for k in btn: btn[k] = false
		var o: IceHole = null; for w in Item.all: if w is IceHole and w.now != IceHole.FREE: o = w
		mv = Vector2.ZERO
		if o: btn.act = o.now == IceHole.BITE and fmod(clock, 0.2) < 0.1; return
		if d.length() > 14.0 or hot: super(dt, cur); return
		if h.item is IceHole: btn.act = fmod(clock, 0.5) < 0.1; return
		_walk(cur.at, dt, 1.0); return
	if "동자삼을 붙잡자" in g:
		for k in btn: btn[k] = false
		if d.length() > 30.0: _hop(down_(cur.at + Vector3(8, 0, 0)), cur.at); return
		_walk(cur.at, dt, 0.5); btn.dash = h.state == Hero.GROUND and fmod(clock, 3.0) < 1.5; btn.act = h.item is Npc and h.item.key == "dongja" and fmod(clock, 0.2) < 0.1; return
	if "눈썰매 길을" in g: _downhill(dt); return
	if "불화살로" in g: _gunner(dt); return
	if "봉화를" in g and not hot and d.length() > 14.0:                                      # down the road in front of its hearth, not straight up the rocks
		for b: Beacon in Beacon.all_:
			if b.global_position.distance_to(cur.at) < 3.0: _hop(down_(b.global_position + Vector3(sin(b.rotation.y), 0, cos(b.rotation.y)) * 5.0), cur.at); return
	super(dt, cur)
func _alive() -> int: return G.foes.filter(func(f): return f.alive()).size()
func down_(p: Vector3) -> Vector3: p.y = Props.top(p.x, p.z, p.y + 2.0); return p

func _bells(dt: float, _cur: QuestLine) -> void:
	## the bot knows where it rings; it walks round whoever calls
	var h := G.hero; var k := int(G.st.flags.get("l3_bell", 0)); var n: Array = G.quest.story.NODES; if k > 2: mv = Vector2.ZERO; return
	var v: Vector2 = n[k]; var p := at(v.x, v.y); var d := p - h.global_position; d.y = 0; var w := d.normalized()
	if "fooled=1" in OS.get_cmdline_user_args() and Phantom.all_.size(): w = (Phantom.all_[0].global_position - h.global_position).normalized()
	else:
		for f: Phantom in Phantom.all_: var o := h.global_position - f.global_position; o.y = 0; if o.length() < 7.5: w += o.normalized() * (7.5 - o.length()) * 0.6
	look_to(w, dt); mv = toward(w); btn.dash = false
	if h.is_on_wall() and h.state == Hero.GROUND and _cd <= 0.0: _cd = 0.8; btn.jump = true
	if fmod(clock, 5.0) < dt: print("       wood %d  %.0f m  %s  faces %d" % [k, d.length(), st(), Phantom.all_.size()])

func _downhill(dt: float) -> void:
	var h := G.hero; for k in btn: btn[k] = false
	for r: Race in G.main.places.races:
		if r.d.id != "l3_hill": continue
		if not r.run:
			if h.global_position.distance_to(r.global_position) > 3.0: _hop(r.start + (r.start - r.rings[0]).normalized() * Vector3(1.2, 0, 1.2), r.rings[0]); return
			btn.act = h.item == r and fmod(clock, 0.5) < 0.1; mv = Vector2.ZERO; return
		var d := r.goal() - h.global_position; d.y = 0; look_to(d, dt, 6.0); mv = toward(d); btn.dash = h.state != Hero.SLED
		if fmod(clock, 2.0) < dt: print("       sled ring %d/%d %.0f m  %s  left %.1f" % [r.i, r.rings.size(), d.length(), st(), r.t])

func _gunner(dt: float) -> void:
	## stands behind a cart and waits until it is ready; a few blows in between
	var h := G.hero; for k in btn: btn[k] = false
	_dg -= dt; var e: Foe = null; var bd := 1e9
	for f: Foe in G.foes: if f.alive() and not f.hidden and f.global_position.distance_to(h.global_position) < bd: bd = f.global_position.distance_to(h.global_position); e = f
	mv = Vector2.ZERO
	if e == null: return
	for w in Item.all:
		if w is Hwacha and w.ready_for(h) and _lit <= 0.0 and e.global_position.distance_to(w.global_position) < 26.0 and e.global_position.distance_to(w.global_position) > 5.0:
			_lit = 1.0; var b: Vector3 = w.global_position + (w.global_position - e.global_position).normalized() * Vector3(1.9, 0, 1.9); b.y = w.global_position.y; _hop(b, w.global_position); w.use(h); return
	var d := e.global_position - h.global_position; d.y = 0; look_to(d, dt); mv = toward(d) if bd > 2.0 else Vector2.ZERO
	if bd < 3.4 and _cd <= 0.0: _cd = 0.2; btn[("skill" if h.cd[h.cur] <= 0.0 else "atk")] = true
	if h.hp[h.cur] < h.max_hp() * 0.35: btn.food = true

var _hurt := 0
func _tell(b: Foe, ph: int, stage: int, dt: float) -> void:
	_rep += dt
	if _rep > 15.0: _rep = 0.0; print("       boss %.0f/%.0f phase %d stage %d  %s hp %.0f%% food %d" % [b.hp, b.hp_max, ph, stage, G.hero.cur, 100.0 * G.hero.hp[G.hero.cur] / G.hero.max_hp(), G.st.food])
func _blows(d: Vector3, L: float, r: float, dt: float) -> void:
	## run up, strike, use what is ready, change who stands in front
	var h := G.hero; _dg -= dt; _bt -= dt; _sw -= dt; look_to(d, dt, 9.0); var far: float = 9.0 if h.cur in ["seolha", "mujin", "hojin"] else r
	mv = toward(d) if L > far else Vector2.ZERO
	if _sw < 0.0: _sw = 8.0; h._swap = 0.0; var q := h.team.filter(func(n): return n != h.cur and h.hp[n] > 0.0); if q.size(): h.swap(q.pick_random())
	if _dg > 0.35 or _bt > 0.0: return
	_bt = 0.2
	if h.hp[h.cur] < 0.35 * h.max_hp() and G.st.food > 0: btn.food = true
	elif h.cd[h.cur] <= 0.0 and L < 5.0: btn.skill = true
	elif h.energy[h.cur] >= h.info().cost and h.bcd[h.cur] <= 0.0 and L < 6.0: btn.burst = true
	elif L < far + 1.5: btn.atk = true

func _pale(b: Jangsan, dt: float) -> void:
	var h := G.hero; _tell(b, b.phase, b.stage, dt); for k in btn: btn[k] = false
	if "weak=1" in OS.get_cmdline_user_args() and b.hp > b.hp_max * (b.flee_at + 0.08) and b.phase == Jangsan.PROWL: b.hp = b.hp_max * (b.flee_at + 0.08)
	if h.global_position.distance_to(b.c) > 40.0: _hop(down_(b.c + Vector3(0, 0.3, 5)), b.c); return
	var t := b.global_position
	if b.phase == Jangsan.LURE and b.figures.size() and b._did == 2: for f in b.figures: if f.real: t = f.global_position
	var d := t - h.global_position; d.y = 0; _blows(d, d.length(), 2.2, dt)
	if b.phase in [Jangsan.POUNCE, Jangsan.WHIRL, Jangsan.SPEARS, Jangsan.WAIL] and b.t > 0.5 and _dg <= 0.0 and randf() < 0.15: _dg = 0.9; mv = toward(Vector3(-d.z, 0, d.x)); btn.dash = true

func _tiger(b: Sangun, dt: float) -> void:
	var h := G.hero; _tell(b, b.phase, b.stage, dt); for k in btn: btn[k] = false
	if "weak=1" in OS.get_cmdline_user_args() and b.phase == Sangun.PROWL: b.stage = 1; b.mail = 0.0; b.hp = minf(b.hp, b.hp_max * (b.end_at + 0.06))
	if h.global_position.distance_to(b.c) > 36.0: _hop(down_(b.c + Vector3(0, 0.3, 9)), b.c); return
	var d := b.global_position - h.global_position; d.y = 0; var L := d.length(); _blows(d, L - 1.5, 2.2, dt)
	if b.waves.any(func(s: Sangun.Surge) -> bool: return absf(Vector2(h.global_position.x - s.c.x, h.global_position.z - s.c.z).length() - s.r) < 2.2): btn.jump = true
	elif b.phase in [Sangun.POUNCE, Sangun.BREATH, Sangun.CLAWS] and b.t > 0.5 and _dg <= 0.0 and randf() < 0.12: _dg = 0.9; mv = toward(Vector3(-d.z, 0, d.x)); btn.dash = true
	for w in b.hearths: if not w.lit and w.wait <= 0.0 and h.global_position.distance_to(w.global_position) < 2.6 and _cd <= 0.0: _cd = 2.0; w.use(h)
