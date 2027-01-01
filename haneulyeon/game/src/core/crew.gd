class_name Crew
## Who travels with 하늬: everybody met so far (G.st.party) and, for every element, the one who walks in front (G.st.front).

const FIRST := ["danhwi", "mujin", "eunbyeol", "seolha"]        # the companions of the first land

static func known(el: int) -> Array: return G.st.party.filter(func(n): return Roster.WHO[n].el == el)
static func front(el: int) -> String:
	var l := known(el); var c: String = G.st.front.get(str(el), "")
	return c if c in l else (l[0] if l.size() else Roster.ORDER[el])
static func row() -> Array:
	var l := []
	for el in 5: if known(el).size(): l.append(front(el))
	return l
static func choose(n: String) -> void:
	G.st.front[str(Roster.WHO[n].el)] = n
	if G.hero: G.hero.set_team(row())

static func meet(n: String) -> void:
	## somebody comes along from now on
	if not n in G.st.party: G.st.party.append(n)
	if not G.st.joined.has(G.land.id): G.st.joined[G.land.id] = []
	if not n in G.st.joined[G.land.id]: G.st.joined[G.land.id].append(n)
	G.st.front[str(Roster.WHO[n].el)] = n

static func may(k: String) -> bool:
	## lands the ship goes to: those already seen, and the one after a finished tale
	if not Land.known(k): return false
	var i := Land.ALL.find(k); return i == 0 or G.st.land == k or G.st.lands.has(k) or G.finished(Land.ALL[i - 1])

static func ready() -> void:
	## who is here when a land begins. The first land tells how its companions meet: until that is over nobody else is with 하늬 there
	var s := G.st; var k: String = G.land.id
	if s.joined.is_empty() and s.party.size() > 1: s.joined["l1"] = s.party.filter(func(n): return n != "hani")        # from the time when there was only one land
	var all: bool = k != "l1" or G.finished("l1"); var l := ["hani"]
	if all: l.append_array(FIRST)
	for a: String in s.joined:
		if a == k or (all and a != "l1"):
			for n in s.joined[a]: if not n in l: l.append(n)
	s.party = l
	if G.land.lvl > s.lvl: s.lvl = G.land.lvl; s.exp = 0; s.coin = maxi(s.coin, 150 * G.land.n); s.food = maxi(s.food, 5)          # someone who skipped lands is as strong as if they had not
	for q: String in ["forge", "breath", "vigor"]: s[q] = maxi(int(s.get(q, 0)), G.land.n - 1)
