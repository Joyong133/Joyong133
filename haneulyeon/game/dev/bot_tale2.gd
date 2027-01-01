extends "res://dev/bot_story.gd"
# plays the tale of the second land: land=l2 from=main:4 stop=main:7 …   the shrines, pearls and companions of the steps before are given
const NEED := {sea = 6, wood = 12, field = 15, pillar = 19, fire = 22}
func prepare() -> void:
	super(); var i := int(G.st.quest.side.get("main", 0)); var s := G.st
	if s.party.size() < 2: s.party = ["hani"] + Crew.FIRST
	if i >= 2: Crew.meet("yeoul")
	for k: String in NEED: if i >= NEED[k] and not k in s.lit: s.lit.append(k)
	if i >= 5 and s.pearls.size() < 3: s.pearls = [0, 1, 2]
	for a in OS.get_cmdline_user_args(): if a.begins_with("pearls="): s.pearls = range(int(a.trim_prefix("pearls=")))
	s.food = 12

func run() -> void:
	## at="x,+h,z,tx,+th,tz[,hour[,fov]];…": pictures of the land as the story has left it (from=main:99 …) instead of playing on
	var l := ""
	for a in OS.get_cmdline_user_args(): if a.begins_with("at="): l = a.trim_prefix("at=")
	if l == "": await super(); return
	G.hud.visible = false; var i := 0; var g := func(x: float, z: float) -> float: var y := G.world.height(x, z); return y if y > -900.0 else 20.0
	for q in l.split(";"):
		var a := q.split_floats(","); G.world.set_hour(a[6] if a.size() > 6 else 10.0); var p := Vector3(a[0], g.call(a[0], a[2]), a[2]); var e := p + Vector3(0, a[1], 0); var t := Vector3(a[3], g.call(a[3], a[5]) + a[4], a[5])
		G.hero.teleport(p + (p - t).normalized() * Vector3(3, 0, 3), 0.0); G.rig.snap_to(p, 0.0); await wait(1.4); G.rig.free = true; G.rig.cam.global_position = e; G.rig.cam.look_at(t); await shot("p%d" % i, Vector3.INF, a[7] if a.size() > 7 else 62.0); G.rig.free = false; i += 1
	check("seen", true)

func _hop(p: Vector3, to: Vector3) -> void: var d := to - p; G.hero.teleport(p, atan2(-d.x, -d.z)); G.rig.snap_to(p, G.hero.face)
func lead_with(n: String) -> void:
	var h := G.hero
	if h.cur != n and n in h.team: h._swap = 0.0; h.hp[n] = maxf(h.hp[n], 100.0); h.swap(n)

func _act(dt: float, cur: QuestLine) -> void:
	var h := G.hero; var pl: Places = G.main.places
	for f: Foe in G.foes:
		if f is Harubang and not f.rest and f.phase != Harubang.CALM: _grandfather(f, dt); return
	if h.state == Hero.BUSY: mv = Vector2.ZERO; for k in btn: btn[k] = false
	if h.state == Hero.BUSY: return
	var hot := G.foes.any(func(f): return f.alive() and not f.hidden and f.state != Foe.IDLE and f.global_position.distance_to(h.global_position) < 26.0)
	if cur and cur.id == "seokdol" and cur.i == 1: lead_with("yeoul")
	if hot and h.state != Hero.SWIM: super(dt, cur); return
	if cur == null or cur.at == Vector3.INF: super(dt, cur); return
	for k in btn: btn[k] = false
	_cd -= dt; var d := cur.at - h.global_position; d.y = 0
	if "진주를 건지자" in cur.goal:                       # swim the first time, later put the hero into the water near the float
		lead_with("yeoul"); btn.act = h.item is Dive and fmod(clock, 0.5) < 0.1
		if h.state == Hero.SWIM: look_to(d, dt); mv = toward(d) if d.length() > 1.4 else Vector2.ZERO
		elif d.length() > 46.0 or G.st.pearls.size() > 0: _hop(cur.at + Vector3(3.0, -1.26, 0.3), cur.at)
		else: look_to(d, dt); mv = toward(d)
		return
	if "테우를 타고" in cur.goal and d.length() > 16.0:
		var r: Raft = pl.raft; btn.act = h.item == r and fmod(clock, 0.5) < 0.1; mv = Vector2.ZERO
		if h.item != r and _cd <= 0.0: _cd = 1.0; _hop(r.shore(0), r.ends[0])
		return
	if "용암을 식혀" in cur.goal and d.length() < 16.0:
		lead_with("yeoul"); var to := Vector3(64.0, 0, -24.6) - h.global_position; to.y = 0; look_to(Vector3(1, 0, 0), dt, 8.0)
		if h.state == Hero.ATTACK: btn.skill = true; mv = Vector2(0, 1)          # held: she swims on
		elif h.global_position.x < 59.5: mv = toward(Vector3(60.0, 0, -24.6) - h.global_position)
		elif h.state == Hero.GROUND and h.cd.yeoul <= 0.0: mv = Vector2(0, 1); h.face = -PI * 0.5; btn.skill = true
		else: mv = Vector2(0, 1)
		if fmod(clock, 0.5) < dt: print("       lava ", st(), " cd ", snappedf(h.cd.yeoul, 0.1), " crusts ", pl.lava.crusts.size())
		return
	if "큰 증기 기둥" in cur.goal: _over_crest(dt); return
	if cur.id == "mongdol" and "찾자" in cur.goal: var c := QuestLine.new("x", "x", func(): pass); c.at = Npc.by.mongdol.global_position; c.goal = "find"; super(dt, c); return
	super(dt, cur)

func _over_crest(dt: float) -> void:
	## from the shrine on the ledge with the column of steam over the rim into the crater
	var h := G.hero; var g: Vector3 = G.main.places.gate.global_position; var a: Array = G.world.marks.spot.crater; var c := Vector3(a[0], a[1], a[2]); var d := g - h.global_position; d.y = 0
	if d.length() > 30.0 and h.state == Hero.GROUND and h.global_position.distance_to(c) > 40.0: _hop(g + Vector3(-5, 0.3, 2), g); return
	match h.state:
		Hero.GROUND: look_to(d, dt); mv = toward(d) if d.length() > 0.8 else Vector2.ZERO; btn.jump = d.length() < 1.6 and fmod(clock, 0.5) < 0.1
		Hero.AIR: btn.jump = fmod(clock, 0.4) < 0.1; mv = Vector2.ZERO
		Hero.GLIDE:
			var up := h.global_position.y > 112.0 or Vector2(d.x, d.z).length() > 14.0; var to := c - h.global_position if up else d; to.y = 0; look_to(to, dt); mv = toward(to) if to.length() > 1.0 else Vector2.ZERO
			if fmod(clock, 1.5) < dt: print("       glide ", st())

var _bt := 0.0
var _rep := 0.0
var _sink := 0
var _was := -1
func _grandfather(b: Harubang, dt: float) -> void:
	if "weak=1" in OS.get_cmdline_user_args() and b.phase == Harubang.WAIT: b.hp = minf(b.hp, b.hp_max * 0.03)
	var h := G.hero; _dg -= dt; _cd -= dt; _sw -= dt; _bt -= dt; _rep += dt; var c := b.c
	for k in btn: btn[k] = false
	if b.phase != _was: _was = b.phase; if _was == Harubang.DOWN: _sink += 1
	if _rep > 20.0: _rep = 0.0; print("       boss %.0f/%.0f phase %d stage %d  %s hp %.0f%% sank %d" % [b.hp, b.hp_max, b.phase, b.stage, h.cur, 100.0 * h.hp[h.cur] / h.max_hp(), _sink])
	if h.global_position.distance_to(c) > 40.0: print("       foes: ", foes_left()); _hop(c + Vector3(0, 0.3, 4), c); return
	var e: Foe = null; var bd := 1e9
	for f: Foe in G.foes:
		if f is Harubang.Part and f.what == "head" and b.phase != Harubang.DOWN: continue
		if f.alive() and not f.hidden and f.global_position.distance_to(h.global_position) < bd: bd = f.global_position.distance_to(h.global_position); e = f
	var tgt: Vector3 = e.global_position if e and bd < 15.0 else c + Vector3(0, 0, -3); var d := tgt - h.global_position; d.y = 0; var L := d.length() - (e.radius if e else 0.0); look_to((b.o - h.global_position) if e == null else d, dt)
	var danger: bool = b.phase == Harubang.PALM and b._did == 1 and b.wor(b.goal).distance_to(h.global_position) < 4.2 or b.phase == Harubang.CLAP and b._did == 1 and b.t > 0.8
	var jump: bool = b.phase == Harubang.SWEEP and b._did == 2 and b.wor(b.hands[b.who].palm()).distance_to(h.global_position) < 6.0
	for s in b.waves: if absf(Vector2(h.global_position.x - b.o.x, h.global_position.z - b.o.z).length() - s.r) < 2.6: jump = true
	for k in b.kids: if is_instance_valid(k) and k.fuse > 0.3 and k.global_position.distance_to(h.global_position) < 4.0: danger = true
	mv = toward(d) if L > 1.6 else Vector2.ZERO
	if b.phase == Harubang.BREATH and b.t > 1.4 and b.t < 4.2: mv = toward(Vector3(-d.z, 0, d.x), 1.0)
	if jump and h.state in [Hero.GROUND, Hero.ATTACK] and randf() < 0.5: btn.jump = true
	elif danger and _dg < 0.0 and randf() < 0.3: _dg = 0.9; mv = toward(h.global_position - b.wor(b.goal) if b.phase == Harubang.PALM else Vector3(-d.z, 0, d.x)); btn.dash = true
	elif _sw < 0.0:
		_sw = 7.0; h._swap = 0.0; var q := h.team.filter(func(n): return n != h.cur and h.hp[n] > 0.0)
		if q.size(): h.swap(q.pick_random())
	if _dg > 0.35 or _bt > 0.0: return
	_bt = 0.2
	if h.hp[h.cur] < 0.35 * h.max_hp() and G.st.food > 0: btn.food = true
	elif h.cd[h.cur] <= 0.0 and L < 3.5 and h.state == Hero.GROUND: btn.skill = true
	elif h.energy[h.cur] >= h.info().cost and h.bcd[h.cur] <= 0.0 and L < 4.0 and h.state == Hero.GROUND: btn.burst = true
	elif L < 2.6: btn.atk = true

func foes_left() -> String: return " ".join(G.foes.map(func(f): return "%s(%s ph%s rest%s %s)" % [f.kind, f.state, f.phase if f is Harubang else "-", f.rest if f is Harubang else "-", f.global_position.round()]))
