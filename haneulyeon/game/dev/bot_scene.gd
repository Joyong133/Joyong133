extends "res://dev/bot_story.gd"
# one scene of a tale laid out for a look.   -- bot=bot_scene play=new from=main:13,.. party=hani,.. scene=_harbour lines=0,3
func arg(k: String, d: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with(k + "="): return a.trim_prefix(k + "=")
	return d
func run() -> void:
	await wait(1.0)
	var tk: Talk = G.main.talk; tk.auto = false; var t: Story = G.quest.story; t._busy = true; tk.open = true
	t.call(arg("scene", "_harbour"), tk); var seen := {}; var n := 0; var want := Array(arg("lines", "0,3").split(",")); var left := 60.0 * 40
	for q in arg("early", "").split(",", false): await wait(float(q)); await shot("early" + q)
	while left > 0.0:
		await get_tree().process_frame; left -= 1
		if tk._full == "" or tk._a < 0.95 or tk._n < tk._full.length(): continue
		if not seen.has(tk._full):
			seen[tk._full] = 1
			if n == 0: for k in tk.cast: print(k, " ", tk.cast[k].global_position, " vis ", tk.cast[k].is_visible_in_tree())
			if str(n) in want: await shot("line%d" % n)
			n += 1
			if n > int(want[-1]): break
		tk._done()
