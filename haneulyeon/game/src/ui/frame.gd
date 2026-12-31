class_name PageFrame extends Control
## The page behind every menu: deep blue paper, double gold line, curled cloud corners.
var gold := Color(0.93, 0.79, 0.49)
var _t: GradientTexture2D
func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE; var g := Gradient.new(); g.colors = PackedColorArray([Color(0.16, 0.24, 0.42, 0.55), Color(0.05, 0.08, 0.16, 0.0)]); _t = GradientTexture2D.new(); _t.gradient = g; _t.width = 8; _t.height = 128; _t.fill_from = Vector2(0, 0); _t.fill_to = Vector2(0, 1)
func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size).grow(-8.0); draw_style_box(Board.style(Color(0.055, 0.080, 0.155, 0.965), 34, gold, 4), r)
	draw_texture_rect(_t, r.grow(-10.0), false)
	draw_style_box(Board.style(Color(0, 0, 0, 0), 24, Color(gold, 0.38), 2), r.grow(-13.0))
	for k in 4:
		var c := Vector2(r.position.x if k % 2 == 0 else r.end.x, r.position.y if k < 2 else r.end.y); draw_set_transform(c, 0.0, Vector2(1 if k % 2 == 0 else -1, 1 if k < 2 else -1)); _curl(); draw_set_transform(Vector2.ZERO)
func _curl() -> void:
	## one corner of cloud scrolls
	for q: Array in [[Vector2(46, 46), 20.0, 0.0], [Vector2(88, 34), 12.0, 0.6], [Vector2(34, 88), 12.0, -0.6]]:
		var p := PackedVector2Array(); var o: Vector2 = q[0]
		for i in 34: var u := i / 33.0; var a: float = q[2] + u * 8.4; p.append(o + Vector2(cos(a), sin(a)) * q[1] * (1.0 - u * 0.86))
		draw_polyline(p, Color(gold, 0.85), 3.0, true)
