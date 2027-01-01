class_name Talk extends Node3D
## Conversations: the viewer stands beside the speakers, a panel under their faces carries the words.

const W := 1.62                  # the band; the words keep clear of its melting ends
const H := W * 340.0 / 1440.0
const TW := 1.18
const BACK: Array[float] = [0.72, 1.56, 1.75, 3.38]        # where companions stand behind the hero
const ASIDE: Array[float] = [0.55, 1.25, 0.50, 1.40]
const OPEN := 0.36                                          # how far both speakers turn towards the viewer
const BESIDE := [Vector2(0.88, 0.44), Vector2(0.30, 1.05), Vector2(1.34, 1.16), Vector2(0.62, 1.76)]        # where more villagers stand: behind the one who speaks (along, away from the viewer)
const LEAN := 0.32                                          # the viewer stands a little on the hero's side: the other face shows better
const MOOD := {"": ["talk", "talk_b"], "fun": ["talk_b", "talk"], "joy": ["talk_b", "clap", "talk"], "angry": ["taunt"], "sorrow": ["listen", "confused"], "surprised": ["no", "talk_b"]}
const CALM := ["idle", "idle_arms", "idle_b", "talk", "talk_b", "clap", "taunt", "listen", "confused", "no", "greet"]
var open := false
var cast := {}                   # name -> CharModel or Npc on stage
var box: Node3D
var panel: MeshInstance3D
var nm: Label3D
var gem_: MeshInstance3D
var line_: MeshInstance3D
var tx: Label3D
var more: MeshInstance3D
var opts: Node3D
var eye := Vector3.ZERO
var mid := Vector3.ZERO
var _full := ""
var _n := 0.0
var _a := 0.0
var _want := 0.0
var _clk := 0.0
var _blip := 0.0
var _pitch := 1.0
var _pick := 0
var _rows: Array = []
var _stick := false
var _extra: Array[Node] = []     # actors brought in for this scene only
var _back := ""                  # who was leading before the scene
var _mover: CharModel            # who is gesturing, which clip, how much longer
var _move := ""
var _hold := 0.0
const VOICES := {"아이 목소리": 1.62, "하르방들": 0.50, "큰하르방": 0.42, "???": 0.72, "낯선 목소리": 0.90, "멀리서 덕이 할망": 0.84,
	"할아버지 목소리": 0.70, "누군가의 목소리": 1.00, "아버지 목소리": 0.62, "장산범": 0.56, "산군": 0.36, "깨어난 심마니": 0.86, "산사람들": 0.94}        # speakers who are not on stage
var dark := Callable()           # done while the curtain is down at the end of a scene
var mouths := {}                 # speakers without a body on stage: what moves while they talk
var alias := {}                  # who has not told a name yet -> what he is called until then
var _still := false              # the line is a gesture, not speech
var _breath := 0.5
var _homes := {}                 # villagers who came over for the scene, and where they live
var auto := false                # tests: skip through
signal _go

func _ready() -> void:
	box = Node3D.new(); add_child(box); box.visible = false
	panel = Ui.quad(W, H, Ui.mat("ui_lacquer", {art = load(Ui.DIR + "ribbon.png"), ends = 0.16, body = 0.93}, 70)); box.add_child(panel)
	gem_ = Ui.icon("quest", 0.040, Ui.GOLD, Color(0, 0, 0, 0), Color(0, 0, 0, 0), 76); box.add_child(gem_); gem_.position = Vector3(-TW * 0.5 + 0.014, 0.112, 0.002)
	nm = Ui.text("", 0.058, Ui.GOLD, "title", HORIZONTAL_ALIGNMENT_LEFT, 76); box.add_child(nm); nm.position = Vector3(-TW * 0.5 + 0.048, 0.114, 0.002)
	line_ = Ui.quad(1.0, 0.012, Ui.mat("ui_line", {}, 74)); box.add_child(line_)
	tx = Ui.text("", 0.044, Ui.CREAM, "body", HORIZONTAL_ALIGNMENT_LEFT, 76); tx.vertical_alignment = VERTICAL_ALIGNMENT_TOP; box.add_child(tx); tx.position = Vector3(-TW * 0.5, 0.066, 0.002)
	more = Ui.icon("quest", 0.030, Ui.GOLD, Color(0, 0, 0, 0), Color(0, 0, 0, 0), 76); box.add_child(more)
	opts = Node3D.new(); box.add_child(opts)

# ------------------------------------------------------------------ stage
func stage(who: Npc, others: Array = [], fade := true, lead := "") -> void:
	## opens a scene around one villager: hero in front, companions beside, viewer to the side of them
	open = true; G.paused = true; G.ctl.clear()
	if fade: await G.rig.fade(1.0, 0.22)
	var h := G.hero; var o := who.global_position; h.velocity = Vector3.ZERO; h.kite.visible = false; h.at_ease()
	if h.state != Hero.GROUND: h._state(Hero.GROUND)
	_back = ""
	if lead != "" and h.cur != lead: _back = h.cur; h.hp[lead] = maxf(h.hp[lead], 1.0); h.swap(lead, true)       # who speaks for the party
	var best := _spot(o, h.global_position); var hp: Vector3 = best[0]; eye = best[1]; var to := o - hp; to.y = 0
	var along := to.normalized(); var side := eye - (o + hp) * 0.5; side.y = 0; side = (side - along * side.dot(along)).normalized(); var fh := along + side * OPEN; var fv := along - side * OPEN
	h.global_position = hp; h.face = atan2(-fh.x, -fh.z); h._pose(); h.safe_pos = hp; Gear.draw(h.model, false); h._armed = 0.0; h._shadow()
	who.held = true; who.want = atan2(fv.x, fv.z); who.face = who.want; who.m.rotation.y = who.face; who.m.play("idle", 0.0); who.m.process_mode = Node.PROCESS_MODE_INHERIT; who.m.visible = true; who.m.lod(0)
	cast = {who.key: who.m, h.cur: h.model}; h.model.play("idle", 0.0)
	mid = (o + hp) * 0.5 + Vector3(0, 1.32, 0)
	# companions stand behind the hero, turned to the speaker
	var i := 0; var j := 0
	for n_: String in others:
		var n := n_.trim_prefix("+")                     # "+": stands with the villager, not with the travellers
		if n == h.cur or cast.has(n): continue
		if Npc.by.has(n) and not n in h.team and (n != n_ or not Roster.WHO.has(n)):
			var b := o
			for k in BESIDE.size():
				var v: Vector2 = BESIDE[(j + k) % BESIDE.size()]; b = o + along * v.x - side * v.y; b.y = _floor(b, o.y + 1.2)
				if absf(b.y - o.y) < 0.5 and not cast.values().any(func(m: CharModel): return m.global_position.distance_to(b) < 0.5): break
			var w := hp - b; var lean := (along * -1.0).lerp(side, 0.16).normalized(); w = (Vector3(w.x, 0, w.z).normalized() + lean).normalized(); j += 1; _over(n, b, atan2(-w.x, -w.z)); continue
		var p := hp; var firm := false
		for q: Vector2 in [Vector2(1, 1), Vector2(1, 0.45), Vector2(1.2, -0.45), Vector2(1.5, 0.3), Vector2(1.9, -0.3), Vector2(2.3, 0.2), Vector2(2.8, 0.0)]:      # on a pier or a ledge they close ranks
			p = hp - along * BACK[mini(i, 3)] * q.x - side * ASIDE[mini(i, 3)] * q.y; p.y = _floor(p, hp.y + 1.2); firm = absf(p.y - hp.y) < 0.6
			for m: CharModel in cast.values(): if m.global_position.distance_to(p) < 0.5: firm = false
			if firm: break
		if not firm: p.y = hp.y
		var f := o - p; var r := atan2(-f.x, -f.z); i += 1
		if Npc.by.has(n) and not n in h.team:            # not travelling with us yet: the villager comes over
			_over(n, p, r)
		else: var a := _actor(n); a.global_position = p; a.rotation.y = r; _ground(a)
	if cast.size() > 2: mid -= along * (0.30 if cast.size() == 3 else (0.62 if cast.size() < 6 else 0.76))
	G.rig.stand(eye, mid - Vector3(0, 0.16, 0)); _place(); _look(who.key); _crowd()
	if fade: await G.rig.fade(0.0, 0.25)

func arrange(spots: Dictionary, e: Vector3, m: Vector3, fade := true) -> void:
	## a scene laid out by hand: name -> [place, what they face], the eyes of the viewer and what they rest on
	open = true; G.paused = true; G.ctl.clear()
	if fade: await G.rig.fade(1.0, 0.22)
	var h := G.hero; h.velocity = Vector3.ZERO; h.kite.visible = false; h.at_ease(); cast = {}; _back = ""
	if h.state != Hero.GROUND: h._state(Hero.GROUND)
	if h.cur != "hani" and spots.has("hani"): _back = h.cur; h.hp.hani = maxf(h.hp.hani, 1.0); h.swap("hani", true)
	for n: String in spots:
		var p: Vector3 = firm(spots[n][0]); var f: Vector3 = spots[n][1] - p; var r := atan2(-f.x, -f.z)
		if n == h.cur: h.global_position = p; h.face = r; h._pose(); h.safe_pos = p; Gear.draw(h.model, false); h._armed = 0.0; h._shadow(); h.model.play("idle", 0.0); cast[n] = h.model
		elif Npc.by.has(n) and not n in h.team: _over(n, p, r)
		else: var a := _actor(n); a.global_position = p; a.rotation.y = r; _ground(a)
	eye = e; mid = m; G.rig.stand(eye, mid - Vector3(0, 0.16, 0)); _place(); _look(""); _crowd()
	if fade: await G.rig.fade(0.0, 0.25)

func _crowd() -> void:
	## the more people, the simpler everybody: unseen from where the viewer stands, a fifth of the whole picture for the headset
	var k := clampf(4.0 / maxf(cast.size(), 1.0), 0.42, 1.0)
	for m in cast.values(): if m is CharModel: m.detail(k)

func _over(n: String, p: Vector3, r: float) -> void:
	## a villager comes over and goes home after the scene
	var g: Npc = Npc.by[n]
	if not _homes.has(n): _homes[n] = [g.position, g.base]
	g.go(p, r); g.held = true; g.m.visible = true; g.m.process_mode = Node.PROCESS_MODE_INHERIT; g.m.lod(0); g.m.play("idle", 0.0); cast[n] = g.m

func _actor(n: String) -> CharModel:
	var a := CharModel.make(n); G.main.add_child(a); a.scale = Vector3.ONE * Roster.WHO[n].scale; Gear.dress(a, n); a.play("idle" if n != "danhwi" else "idle_arms", 0.0, 1.0, randf()); cast[n] = a; _extra.append(a); return a

func add(n: String, p: Vector3, look_at_: Vector3) -> CharModel:
	## an extra companion at a place of our choosing
	var a := _actor(n); p = firm(p); a.global_position = p; var f := look_at_ - p; a.rotation.y = atan2(-f.x, -f.z); _ground(a); _crowd(); return a

static func firm(p: Vector3, up := 1.2) -> Vector3:
	## a place to stand near p: not on top of a stump, a post or a boulder. y = what one stands on there
	var y0 := _floor(p, p.y + up); var free_ := func(q: Vector3, y: float) -> bool:
		var n := 0
		for i in 6: var a := i * TAU / 6.0 + 0.3; n += 1 if absf(Props.top(q.x + cos(a) * 0.62, q.z + sin(a) * 0.62, y + 0.5) - y) < 0.34 else 0
		return n >= 3
	if free_.call(p, y0): return Vector3(p.x, y0, p.z)
	for r: float in [0.45, 0.75, 1.05, 1.4]:
		for i in 8:
			var a := i * TAU / 8.0; var q := p + Vector3(cos(a) * r, 0, sin(a) * r); var y := _floor(q, p.y + up)
			if y < y0 + 0.2 and absf(y - p.y) < 1.6 and free_.call(q, y): return Vector3(q.x, y, q.z)
	return Vector3(p.x, y0, p.z)
static func _floor(p: Vector3, y: float) -> float:
	## what one stands on, not what lies under a gap between two planks
	return maxf(Props.top(p.x, p.z, y), maxf(Props.top(p.x + 0.11, p.z + 0.07, y), Props.top(p.x - 0.07, p.z + 0.11, y)))

func _ground(a: CharModel) -> void: a.set_shadow(a.global_position + Vector3(0, 0.02, 0), G.world.normal(a.global_position.x, a.global_position.z), 0.5 if G.world.lit(a.global_position.x, a.global_position.z) else 0.2)

func _spot(o: Vector3, was: Vector3) -> Array:
	## where the hero and the viewer can stand with a clear view: tries directions around the speaker
	var sp := G.main.get_world_3d().direct_space_state; var best := [o + Vector3(0, 0, 1.6), o + Vector3(2.4, 1.45, 0.8)]; var bs := -1e9; var sun := Vector3(-0.5, 0, 0.51).normalized()
	var a0 := atan2(was.x - o.x, was.z - o.z); var poles := []
	for s: Node3D in G.main.places.sotdae.values(): if s.global_position.distance_squared_to(o) < 60.0: poles.append(Vector2(s.global_position.x, s.global_position.z))          # nobody talks through the pole of a shrine
	for i in 16:
		var a := a0 + (i / 2 + (i % 2)) * (1.0 if i % 2 else -1.0) * TAU / 16.0; var d := Vector3(sin(a), 0, cos(a)); var hp := o + d * 1.55; hp.y = Props.top(hp.x, hp.z, o.y + 1.4)
		var s := -absf(wrapf(a - a0, -PI, PI)) * 0.5 - absf(hp.y - o.y) * 4.0
		if absf(hp.y - o.y) > 0.55: continue
		for k: float in [-1.0, 1.0]:
			for w: float in [2.35, 1.9]:
				var side := Vector3(d.z, 0, -d.x) * k; var e := (o + hp) * 0.5 + side * w + d * LEAN; var gy := Props.top(e.x, e.z, o.y + 1.5); var s2 := s - (2.35 - w) * 1.2 + side.dot(sun) * 0.9
				if gy > o.y + 0.7: s2 -= 5.0
				for c: Vector2 in poles: for q: Vector3 in [o, hp, (o + hp) * 0.5, hp + d * 0.9]: if Geometry2D.get_closest_point_to_segment(c, Vector2(e.x, e.z), Vector2(q.x, q.z)).distance_to(c) < 0.30: s2 -= 1.6
				e.y = maxf(minf(o.y, hp.y) + 1.46, gy + 0.9)
				for q: Vector3 in [o + Vector3(0, 1.4, 0), hp + Vector3(0, 1.4, 0), o + Vector3(0, 0.7, 0), (o + hp) * 0.5 + Vector3(0, 1.3, 0)]:
					if not sp.intersect_ray(PhysicsRayQueryParameters3D.create(e, q, 1)).is_empty(): s2 -= 4.0
				if s2 > bs: bs = s2; best = [hp, e]
	return best

func _place() -> void:
	var e := G.rig.head(); var d := mid - e; d.y = 0; d = d.normalized(); var b := Basis.looking_at(d, Vector3.UP); box.global_transform = Transform3D(b * Basis(Vector3.RIGHT, deg_to_rad(-19.0)), e + b * Vector3(0, -0.53, -1.44)) if G.vr else Transform3D(b.scaled(Vector3.ONE * 1.12), e + b * Vector3(0, -0.62, -1.44))

func close(fade := true) -> void:
	## back to play
	if not open: return
	_want = 0.0
	if fade: await G.rig.fade(1.0, 0.22)
	box.visible = false; _a = 0.0
	if dark.is_valid(): dark.call(); dark = Callable()
	for n in _extra: n.queue_free()
	_extra.clear(); _mover = null
	for n: String in cast:
		if Npc.by.has(n): var q: Npc = Npc.by[n]; q.held = false; q._t = 3.0; q.m.express(""); q.m.play(q.idle, 0.3)
	for n: String in _homes:
		if Npc.by.has(n): Npc.by[n].go(_homes[n][0], _homes[n][1])
	_homes.clear(); mouths.clear(); alias.clear()
	for m in cast.values(): if is_instance_valid(m) and m is CharModel: m.detail(1.0)
	cast.clear(); var h := G.hero
	if _back != "" and _back in h.team: h.swap(_back, true)
	_back = ""; h.model.express(""); if h.model.look: h.model.look.on = false
	h.model.play("idle", 0.0); open = false; G.paused = false; G.ctl.clear(); G.rig.release(h.face); G.main.calm = maxf(G.main.calm, 1.0)
	if fade: await G.rig.fade(0.0, 0.25)

# ------------------------------------------------------------------ words
func say(l: Array) -> void:
	## each line: [speaker, text, expression, clip]
	for q: Array in l: await line(q[0], q[1], q[2] if q.size() > 2 else "", q[3] if q.size() > 3 else "")

func line(who: String, t: String, mood := "", clip := "") -> void:
	_still = t.begins_with("("); var m: CharModel = cast.get(who); if mouths.has(who): mouths[who].call(t.length() * 0.042 + 0.2)
	nm.text = alias.get(who, Npc.WHO[who].ko if Npc.WHO.has(who) else who); nm.modulate = Color(G.ELEM[Roster.WHO[who].el].col).lerp(Color.WHITE, 0.35) if Roster.WHO.has(who) else Ui.GOLD
	var lx := nm.position.x + Ui.width(nm.text, 0.058, "title") + 0.03; line_.scale.x = TW * 0.5 - lx; line_.position = Vector3((lx + TW * 0.5) * 0.5, 0.110, 0.002); gem_.material_override.set_shader_parameter("tint", nm.modulate); _full = Ui.wrap(t, TW, 0.044); tx.text = ""; _n = 0.0; _pitch = Npc.WHO[who].voice if Npc.WHO.has(who) else VOICES.get(who, 0.6); _want = 1.0; box.visible = true; more.visible = false; opts.visible = false; _place()
	if m:
		var sec := t.length() * 0.042 + 0.2; m.express(mood, 0.8); if not _still: m.talk(sec)          # in brackets: what somebody does instead of speaking
		if m != _mover: _rest()
		var g := clip
		if g == "" and m.cur in CALM and t.length() > 9 and not m.has_meta("sit"): g = _gesture(t, mood)
		if g != "": _mover = m; _move = g; m.play(g, 0.3, 1.0, -1.0, clip != "" or m.cur != g); _hold = maxf(sec + 0.9, 2.0) if m.looped(g) else m.length(g) - 0.35
		elif m.has_meta("sit"): m.play(m.get_meta("sit"), 0.3)
		elif m.cur not in CALM and m.cur != "sit_talk": m.play("idle", 0.3)
	_look(who); G.ctl.clear(); await _go

func _gesture(t: String, mood: String) -> String:
	## what the hands do while somebody speaks
	for k in ["안녕", "어서 오", "반갑", "또 오", "잘 가", "고마"]: if k in t: return "greet"
	if t.ends_with("?") and mood in ["", "fun"]: return ["confused", "talk", "talk_b"][absi(t.hash()) % 3]
	var l: Array = MOOD.get(mood, MOOD[""]); return l[absi(t.hash()) % l.size()]

func _rest() -> void:
	## the hands come down again
	if is_instance_valid(_mover) and _mover.cur == _move: _mover.play(_mover.get_meta("sit", "idle_arms" if _mover.nm == "danhwi" else "idle"), 0.45)
	_mover = null

func ask(who: String, t: String, choices: Array) -> int:
	## a question with answers; returns the index
	_rows = choices; _pick = 0; line(who, t); _build(); await _go
	var r := _pick; _rows = []; opts.visible = false; return r

func _build() -> void:
	for c in opts.get_children(): c.queue_free()
	var y := H * 0.5 + 0.03 + 0.098 * _rows.size(); var w := 0.56
	for t: String in _rows: w = maxf(w, Ui.width(t, 0.042) + 0.17)
	for i in _rows.size():
		var p := Ui.panel(w, 0.084, 2, 72); opts.add_child(p); p.position = Vector3(TW * 0.5 - w * 0.5, y - i * 0.098, 0.01); p.set_meta("i", i)
		var g := Ui.icon("quest", 0.034, Ui.GOLD, Color(0, 0, 0, 0), Color(0, 0, 0, 0), 77); opts.add_child(g); g.position = p.position + Vector3(-w * 0.5 + 0.052, 0, 0.002); g.set_meta("g", i)
		var l := Ui.text(_rows[i], 0.042, Ui.CREAM, "ui", HORIZONTAL_ALIGNMENT_LEFT, 77); opts.add_child(l); l.position = p.position + Vector3(-w * 0.5 + 0.088, 0, 0.002); l.set_meta("l", i)
	_mark()

func _mark() -> void:
	for c in opts.get_children():
		if c.has_meta("i"): Ui.light(c, c.get_meta("i") == _pick)
		elif c.has_meta("g"): c.material_override.set_shader_parameter("tint", Color("c8803a") if c.get_meta("g") == _pick else Ui.GOLD); c.material_override.set_shader_parameter("shadow", 0.0)
		elif c.has_meta("l"): var on: bool = c.get_meta("l") == _pick; c.modulate = Ui.INK if on else Ui.CREAM; c.outline_size = 0 if on else 12

func _look(who: String) -> void:
	## everyone turns their eyes to the speaker, the speaker to whoever listens
	var sp: CharModel = cast.get(who)
	for n: String in cast:
		var m: CharModel = cast[n]
		if not is_instance_valid(m) or m.look == null: continue
		var t: CharModel = sp
		if m == sp or sp == null: t = G.hero.model if m != G.hero.model else null
		if t == null:
			for k: String in cast:
				if k != who: t = cast[k]; break
		m.look.on = t != null and t != m
		if t: m.look.target = (t.global_position + Vector3(0, t.eyes * t.scale.x, 0)).lerp(G.rig.head(), 0.30)      # faces stay half open to the viewer

var _hushed := false
func tick(dt: float) -> void:
	if open != _hushed: _hushed = open; for r in G.main.places.races: r.visible = not open and (r.shown() or r.run)          # no rings in the picture
	## runs on real time while the game is paused
	if _mover:
		_hold -= dt
		if _hold <= 0.0: _rest()
	if open and Frost.on and cast.size():
		_breath -= dt
		if _breath <= 0.0: _breath = 2.9 / cast.size() * randf_range(0.7, 1.3); var w: CharModel = cast.values().pick_random(); if is_instance_valid(w) and w.visible and w.puppet == null and not w.has_meta("cold") and not Frost.on.near_fire(w.global_position): Frost.on.puff(w)
	_clk += dt; _a = move_toward(_a, _want, dt * 5.0); box.visible = _a > 0.01
	if not box.visible: return
	Ui.set_alpha(box, _a)
	if _full != "":
		var was := int(_n); _n = minf(_n + dt * 34.0, _full.length()); _blip -= dt
		if int(_n) > was: tx.text = _full.substr(0, int(_n))
		if int(_n) > was and _blip <= 0.0 and not _still and _full[int(_n) - 1] not in [" ", ".", ",", "\n", "…", "?", "!"]: _blip = 0.075; Sfx.voice(_pitch)
	var full := _n >= _full.length(); more.visible = full and _rows.is_empty(); more.position = Vector3(TW * 0.5 - 0.01, -0.118 + 0.008 * sin(_clk * 5.0), 0.003); opts.visible = full and not _rows.is_empty()
	var c := G.ctl
	if opts.visible:
		var v := c.move.y
		if absf(v) > 0.6 and not _stick: _stick = true; _pick = posmod(_pick - int(signf(v)), _rows.size()); _mark(); Sfx.ui("move")
		elif absf(v) < 0.3: _stick = false
		for i in _rows.size():
			if c.hit("p%d" % i): _pick = i; _mark(); _done(); return
	if auto and full: _done(); return
	for k in ["act", "atk", "jump"]:
		if c.hit(k):
			if not full: _n = _full.length(); tx.text = _full; break
			_done(); break

func _done() -> void: Sfx.ui("next"); G.ctl.clear(); _go.emit()
