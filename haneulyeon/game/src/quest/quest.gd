class_name Quest extends Node
## Runs the threads of the story, decides what the compass shows and who has something to say.

signal met(n: Npc)
var lines: Array[QuestLine] = []
var track := ""
var story: Story
var waiting := {}                # villager key -> callable for whoever wants to be spoken to by the story

func start() -> void:
	story = load(G.land.story).new(); story.q = self; add_child(story)
	for l: Array in story.list(): lines.append(QuestLine.new(l[0], l[1], l[2], l.size() > 3 and l[3]))
	track = G.st.quest.get("track", "main")
	if line("main").done: story.settled()
	for l in lines:
		if not l.done: l.who.call(l)

func line(k: String) -> QuestLine:
	for l in lines:
		if l.id == k: return l
	return null

func current() -> QuestLine:
	var l := line(track)
	if l and l.on and not l.done and l.at != Vector3.INF: return l
	if l and l.on and not l.done and l.goal != "" and l.id != "main": return l
	for k in lines:
		if k.on and not k.done and not k.side and k.at != Vector3.INF and (l == null or l.id == "main" or l.done): return k
	if l and l.on and not l.done: return l
	for k in lines:
		if k.on and not k.done: return k
	return null

func follow(k: String) -> void: track = k; G.st.quest.track = k; changed(); Sfx.ui("next")
func changed() -> void:
	if G.hud: G.hud._q_t = 0.0; G.hud._q_txt = ""
func finished(l: QuestLine) -> void:
	if track == l.id: track = "main"; G.st.quest.track = "main"
	Sfx.jingle("quest"); G.hud.toast(l.ko, "이야기 완료" if not l.side else "부탁 완료", "check"); changed(); G.note.emit("quest", l.id)

func goal_pos() -> Vector3:
	for r: Race in G.main.places.races:
		if r.run: return r.goal()
	var l := current(); var p := l.at if l else Vector3.INF; var h := G.hero.global_position; var near := 1e9; var who := p
	for f in story.foes: if is_instance_valid(f) and f.alive() and f.global_position.distance_to(h) < near: near = f.global_position.distance_to(h); who = f.global_position
	return who if near > 11.0 and near < 60.0 else p          # one of them is still somewhere about
func tracker() -> Dictionary:
	var l := current(); return {} if l == null else {name = l.ko, goal = l.goal}
func bar(k: String) -> String: return story.bar(k)

func meet(n: Npc, h: Hero) -> void:
	## the hero pressed the button next to somebody
	if waiting.has(n.key): var f: Callable = waiting[n.key]; waiting.erase(n.key); Sfx.ui("next"); f.call(); return
	story.chat(n, h)
