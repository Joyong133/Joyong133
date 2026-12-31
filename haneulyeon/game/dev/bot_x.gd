extends "res://dev/bot.gd"
func run() -> void:
	var h := G.hero
	print("before ", st(), " buf=", h._buf)
	btn["atk"] = true
	for i in 6: await frame(); print(i, " raw=", G.ctl._raw.get("atk"), " down=", G.ctl.down, " buf=", h._buf, " ", st())
	btn["atk"] = false; await wait(0.2); print(st())
