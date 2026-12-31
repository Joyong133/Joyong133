class_name QuestLine extends RefCounted
## One thread of the story: a number that says how far it has come, plus what to do now and where.
var id := ""
var ko := ""
var i := 0
var goal := ""
var at := Vector3.INF
var on := false                  # shown in the log
var done := false
var side := false
var who: Callable                # the coroutine that tells it
func _init(k: String, name_: String, f: Callable, extra := false) -> void:
	id = k; ko = name_; who = f; side = extra; i = int(G.st.quest.side.get(k, 0)); done = i >= 99; on = i > 0 and not done
func to(text: String, p := Vector3.INF) -> void:
	goal = text; at = p; on = true; G.quest.changed()
func next() -> void:
	i += 1; G.st.quest.side[id] = i; G.save()
func end() -> void:
	i = 99; done = true; on = false; at = Vector3.INF; G.st.quest.side[id] = 99; G.quest.finished(self); G.save()
