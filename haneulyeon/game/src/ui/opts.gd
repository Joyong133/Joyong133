class_name Opts
## The settings, used by the menu and by the title: one row per setting, the answers side by side.

const ROWS := [
	["시점", "view", [["3인칭", "third"], ["1인칭", "first"]]],
	["카메라 거리", "dist", [["가깝게", 2.7], ["보통", 3.6], ["멀게", 4.6]]],
	["고개 돌리기", "turn", [["끊어서", "snap"], ["부드럽게", "smooth"]]],
	["멀미 줄이기", "vignette", [["켜기", true], ["끄기", false]]],
	["눈높이", "height", [["낮게", -0.25], ["보통", 0.0], ["높게", 0.3]]],
	["풍경", "quality", [["가볍게", 0], ["보통", 1], ["풍성하게", 2]]],
	["음악", "music", [["끄기", 0.0], ["작게", 0.35], ["보통", 0.7], ["크게", 1.0]]],
	["효과음", "sfx", [["끄기", 0.0], ["작게", 0.45], ["보통", 0.9], ["크게", 1.0]]],
	["초당 화면 수", "fps", [["숨기기", false], ["보이기", true]]]]
const H := 72.0

static func same(a: Variant, b: Variant) -> bool:
	if typeof(a) in [TYPE_INT, TYPE_FLOAT] and typeof(b) in [TYPE_INT, TYPE_FLOAT]: return is_equal_approx(float(a), float(b))
	return typeof(a) == typeof(b) and a == b

static func fill(p: Control, x: float, y: float, w: float, again: Callable) -> float:
	## builds the rows into p; again is called after a change.  returns where the rows end
	for r: Array in ROWS:
		Board.put(p, Board.lab(r[0], 32, Ui.CREAM), x + 6, y + 11); var bw := 820.0; var bx := x + w - bw; var n: int = r[2].size()
		var bed := Panel.new(); bed.mouse_filter = Control.MOUSE_FILTER_IGNORE; bed.add_theme_stylebox_override("panel", Board.style(Color(0, 0, 0, 0.34), 40, Color(Ui.GOLD, 0.26), 1, 0)); Board.put(p, bed, bx, y, bw, H - 14)
		for i in n:
			var q: Array = r[2][i]; var on := same(G.opt[r[1]], q[1]); var b := Board.btn(q[0], 28, func(): G.opt[r[1]] = q[1]; G.main.apply(); again.call(), on)
			if not on: b.add_theme_stylebox_override("normal", Board.style(Color(0, 0, 0, 0), 40, Color(0, 0, 0, 0), 0)); b.add_theme_stylebox_override("hover", Board.style(Color(Ui.GOLD, 0.16), 40, Color(Ui.GOLD, 0.5), 2)); b.add_theme_color_override("font_color", Ui.MIST)
			var each := (bw - 8.0) / n; Board.put(p, b, bx + 4 + i * each, y + 4, each, H - 22)
		y += H
	return y
