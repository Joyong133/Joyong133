extends Node3D
## Seat-back tablet (menu, trip map, settings), front television, and pointer input from hands, controllers or mouse.
const SZ := Vector2i(1280, 800); const PHY := Vector2(0.304, 0.190)
const NAMES := {"busan": "부산", "gangneung": "강릉", "gwangju": "광주", "daegu": "대구"}; const TIMES := {"busan": 259, "gangneung": 167, "gwangju": 221, "daegu": 227}; const KM := {"busan": 380.7, "gangneung": 228.1, "gwangju": 290.7, "daegu": 282.5}; const REST := {"busan": "낙동강의성휴게소", "gangneung": "횡성휴게소", "gwangju": "정안알밤휴게소", "daegu": "선산휴게소"}
const WEATHER := ["맑음", "구름 조금", "흐림", "비", "눈", "안개"]; const SEASON := ["오늘", "봄", "여름", "가을", "겨울"]; const SDOY := [0, 105, 200, 297, 20]; const QUAL := ["성능", "균형", "선명"]; const TRAF := ["한산", "보통", "혼잡"]
var main; var vp: SubViewport; var root: Control; var tab: Node3D; var scr: MeshInstance3D; var smat: ShaderMaterial; var tv: SubViewport; var page := "home"; var sel := "busan"; var opt := {"h": -1, "season": 0, "w": 0, "seat": 12, "q": 1, "tr": 1}; var F := {}; var lab := {}; var mapc: Control; var maps: Dictionary; var tick := 0.0; var off := false; var dot: Panel; var beam: MeshInstance3D; var down := false; var last_pt := Vector2(-1, -1); var ctr := []; var hands := []; var tvl := {}
func _ready() -> void:
	for k in ["Regular", "Bold", "ExtraBold"]: F[k] = load("res://fonts/NanumGothic-%s.ttf" % k)
	maps = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps.json")); opt.seat = main.bus.seat_no; opt.q = main.quality; opt.w = int(main.cfg.get_value("s", "weather", 0)); opt.tr = int(main.cfg.get_value("s", "traffic", 1)); apply_traffic()
	vp = SubViewport.new(); vp.size = SZ; vp.disable_3d = true; vp.gui_embed_subwindows = true; vp.render_target_update_mode = SubViewport.UPDATE_ONCE; add_child(vp); tab = Node3D.new(); add_child(tab); var body := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(PHY.x + 0.022, PHY.y + 0.022, 0.009); body.mesh = bm; body.position.z = -0.0055; body.material_override = plain(Vector3(0.012, 0.012, 0.013), 0.35); tab.add_child(body); var arm := MeshInstance3D.new(); var am := BoxMesh.new(); am.size = Vector3(0.07, 0.05, 0.05); arm.mesh = am; arm.position.z = -0.034; arm.material_override = body.material_override; tab.add_child(arm)
	scr = MeshInstance3D.new(); var q := QuadMesh.new(); q.size = PHY; scr.mesh = q; smat = ShaderMaterial.new(); smat.shader = load("res://shaders/screen.gdshader"); smat.set_shader_parameter("tex", vp.get_texture()); scr.material_override = smat; tab.add_child(scr); for m in tab.get_children(): m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	beam = MeshInstance3D.new(); var cy := BoxMesh.new(); cy.size = Vector3(0.0022, 0.0022, 1.0); beam.mesh = cy; beam.material_override = plain(Vector3(0.75, 0.88, 1.0), 0.5, 1.0); beam.visible = false; add_child(beam); make_tv(); place(); show_page("home")
	for h in ["left", "right"]: var c := XRController3D.new(); c.tracker = "%s_hand" % h; c.pose = "aim"; main.rig.add_child(c); ctr.append(c); c.button_pressed.connect(func(b): on_button(b)); if main.xr and main.xr.is_initialized(): make_hand(h)
func plain(t: Vector3, r := 0.5, e := 0.0) -> ShaderMaterial: var m := ShaderMaterial.new(); m.shader = load("res://shaders/plain_in.gdshader"); m.render_priority = -20; m.set_shader_parameter("tint", t); m.set_shader_parameter("rough", r); m.set_shader_parameter("emis", e); return m
func place() -> void: var e: Vector3 = main.bus.eye(); tab.position = e + Vector3(0, -0.245, -0.465); tab.rotation = Vector3(deg_to_rad(-20), 0, 0)
# ---- widgets -------------------------------------------------------------------------------------------------
func sb(c: Color, r := 18, b := Color.TRANSPARENT, bw := 0) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = c; s.set_corner_radius_all(r); s.border_color = b; s.set_border_width_all(bw); s.set_content_margin_all(14); s.anti_aliasing = true; return s
func lbl(par: Control, txt: String, x: float, y: float, w: float, size: int, col := Color.WHITE, al := 0, f := "Bold") -> Label: var l := Label.new(); l.text = txt; l.position = Vector2(x, y); l.size = Vector2(w, size * 1.5); l.horizontal_alignment = al; l.add_theme_font_override("font", F[f]); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col); l.mouse_filter = Control.MOUSE_FILTER_IGNORE; l.clip_text = true; par.add_child(l); return l
func btn(par: Control, txt: String, r: Rect2, cb: Callable, size := 32, c := Color(0.13, 0.17, 0.23), fc := Color.WHITE) -> Button:
	var b := Button.new(); b.text = txt; b.position = r.position; b.size = r.size; b.focus_mode = Control.FOCUS_NONE; b.add_theme_font_override("font", F.Bold); b.add_theme_font_size_override("font_size", size)
	for k in ["font_color", "font_hover_color", "font_pressed_color"]: b.add_theme_color_override(k, fc)
	b.add_theme_stylebox_override("normal", sb(c)); b.add_theme_stylebox_override("hover", sb(c.lightened(0.10), 18, Color(0.45, 0.68, 1.0), 3)); b.add_theme_stylebox_override("pressed", sb(c.darkened(0.25), 18, Color(0.45, 0.68, 1.0), 3)); b.pressed.connect(func(): press_cb(cb)); par.add_child(b); return b
func press_cb(cb: Callable) -> void:
	if main.audio: main.audio.click()
	cb.call(); dirty()
func panel(par: Control, r: Rect2, c := Color(0.085, 0.11, 0.15), rad := 22) -> Panel: var p := Panel.new(); p.position = r.position; p.size = r.size; p.add_theme_stylebox_override("panel", sb(c, rad)); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; par.add_child(p); return p
func dirty() -> void: vp.render_target_update_mode = SubViewport.UPDATE_ONCE
static func hm(sec: float) -> String: var m := int(ceilf(maxf(sec, 0.0) / 60.0)); return ("%d시간 %02d분" % [m / 60, m % 60]) if m >= 60 else "%d분" % m
static func clock(h: float) -> String: h = fposmod(h, 24.0); var m := int(h * 60.0 + 0.05); return "%02d:%02d" % [(m / 60) % 24, m % 60]
func show_page(p: String) -> void:
	page = p; if root: root.queue_free()
	lab.clear(); root = Control.new(); root.size = SZ; vp.add_child(root); var bg := ColorRect.new(); bg.color = Color(0.040, 0.055, 0.080); bg.size = SZ; bg.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(bg); lab.clock = lbl(root, "", 1080, 22, 170, 34, Color(0.75, 0.80, 0.88), 2); call("page_" + p); dot = Panel.new(); dot.size = Vector2(22, 22); dot.add_theme_stylebox_override("panel", sb(Color(0.5, 0.75, 1.0, 0.85), 11)); dot.mouse_filter = Control.MOUSE_FILTER_IGNORE; dot.visible = false; root.add_child(dot); dirty(); refresh(true)
func page_home() -> void:
	lbl(root, "고속버스", 40, 18, 400, 46, Color.WHITE, 0, "ExtraBold"); lbl(root, "서울 출발 · 실제 시간표 그대로 달립니다", 240, 32, 700, 26, Color(0.62, 0.70, 0.80)); var i := 0
	for k in ["busan", "gangneung", "gwangju", "daegu"]:
		var r := Rect2(40 + (i % 2) * 610, 100 + (i / 2) * 250, 590, 234); var b := btn(root, "", r, func(): sel = k; show_page("setup")); b.add_theme_stylebox_override("normal", sb([Color(0.09, 0.20, 0.36), Color(0.07, 0.27, 0.28), Color(0.27, 0.16, 0.10), Color(0.23, 0.11, 0.18)][i], 24)); lbl(b, "서울 → " + NAMES[k], 28, 20, 540, 54, Color.WHITE, 0, "ExtraBold"); lbl(b, "%d시간 %02d분" % [TIMES[k] / 60, TIMES[k] % 60], 28, 98, 300, 38, Color(1.0, 0.86, 0.50), 0, "ExtraBold"); lbl(b, "%.1f km" % KM[k], 330, 104, 230, 30, Color(0.85, 0.90, 0.96), 2); lbl(b, "%s 15분 휴식 · 우등 28석" % REST[k], 28, 168, 540, 25, Color(0.72, 0.78, 0.86)); i += 1
	if main.cfg.has_section("r"): var c = main.cfg; var id: String = c.get_value("r", "route", "busan"); btn(root, "이어서 타기   서울 → %s   (남은 시간 %s)" % [NAMES[id], hm(TIMES[id] * 60.0 - float(c.get_value("r", "t", 0.0)))], Rect2(40, 618, 1200, 92), func(): resume(), 34, Color(0.10, 0.42, 0.30))
	else: lbl(root, "가려는 노선을 선택하세요. 컨트롤러나 손가락으로 화면을 누르면 됩니다.", 40, 640, 1200, 28, Color(0.62, 0.70, 0.80), 1)
	lbl(root, "실시간 운행이므로 Quest를 충전기에 연결하고 타는 것을 권합니다. 도중에 종료해도 위치가 저장됩니다.", 40, 722, 1200, 24, Color(0.52, 0.60, 0.70), 1, "Regular")
	lbl(root, "지도 데이터 © OpenStreetMap contributors · Overture Maps Foundation (ODbL)   |   지형·위성 Copernicus · ESA WorldCover", 40, 764, 1200, 17, Color(0.42, 0.49, 0.58), 1, "Regular")
func resume() -> void: var c = main.cfg; main.fade_then(func(): main.begin(c.get_value("r", "route"), c.get_value("r", "h"), c.get_value("r", "doy"), c.get_value("r", "w"), maxf(-60.0, c.get_value("r", "t") - 5.0)); show_page("trip"))
func seat_name(n: int) -> String: return "%d번 · %s" % [n, "맨 뒷줄" if n > 24 else ["창가 (왼쪽)", "통로 (왼쪽)", "1인석 창가"][(n - 1) % 3]]
func rows() -> Array: return [["출발 시각", ("지금 (%s)" % clock(main.now_h())) if opt.h < 0 else clock(opt.h), func(d): opt.h = (-1 if opt.h + d * 0.5 > 23.5 or opt.h + d * 0.5 < 0.0 else opt.h + d * 0.5) if opt.h >= 0 else (6.0 if d > 0 else 22.0)], ["계절", SEASON[opt.season], func(d): opt.season = posmod(opt.season + d, 5)], ["날씨", WEATHER[opt.w], func(d): opt.w = posmod(opt.w + d, 6)], ["좌석", seat_name(opt.seat), func(d): opt.seat = posmod(opt.seat - 1 + d, 28) + 1; main.set_seat(opt.seat)], ["교통량", TRAF[opt.tr], func(d): opt.tr = clampi(opt.tr + d, 0, 2); apply_traffic()], ["화질", QUAL[opt.q], func(d): opt.q = clampi(opt.q + d, 0, 2); main.set_quality(opt.q)]]
func apply_traffic() -> void: main.traffic.density = [0.45, 1.0, 1.6][opt.tr]; main.cfg.set_value("s", "traffic", opt.tr)
func option_rows(y0: float, idx: Array) -> void:
	var R := rows(); var y := y0
	for i in idx:
		var p := panel(root, Rect2(40, y, 760, 88)); lbl(p, R[i][0], 26, 20, 200, 32, Color(0.68, 0.75, 0.84)); var v := lbl(p, R[i][1], 300, 20, 360, 32, Color.WHITE, 1); var f: Callable = R[i][2]; for d in [-1, 1]: btn(p, "◀" if d < 0 else "▶", Rect2(226 if d < 0 else 672, 8, 76, 72), func(): f.call(d); v.text = rows()[i][1], 28, Color(0.16, 0.21, 0.28))
		y += 98
func page_setup() -> void:
	btn(root, "←", Rect2(36, 18, 86, 68), func(): show_page("home"), 36); lbl(root, "서울 → " + NAMES[sel], 150, 20, 600, 48, Color.WHITE, 0, "ExtraBold"); option_rows(108, [0, 1, 2, 3, 4, 5]); var p := panel(root, Rect2(830, 108, 410, 460)); mapc = MapView.new(); mapc.ui = self; mapc.position = Vector2(12, 12); mapc.size = Vector2(386, 436); p.add_child(mapc); lbl(root, "%d시간 %02d분 · %.1f km" % [TIMES[sel] / 60, TIMES[sel] % 60, KM[sel]], 830, 584, 410, 30, Color(1.0, 0.86, 0.50), 1); btn(root, "탑승하기", Rect2(830, 640, 410, 120), start, 48, Color(0.12, 0.40, 0.82))
func start() -> void: main.fade_then(func(): main.begin(sel, main.now_h() if opt.h < 0 else opt.h, main.now_doy() if opt.season == 0 else SDOY[opt.season], opt.w); show_page("trip"))
func page_trip() -> void:
	var id: String = main.trip.id; sel = id; lbl(root, "서울 → " + NAMES[id], 40, 16, 500, 46, Color.WHITE, 0, "ExtraBold"); lab.wx = lbl(root, "", 560, 26, 480, 28, Color(0.62, 0.70, 0.80), 2); var p := panel(root, Rect2(40, 92, 430, 500)); mapc = MapView.new(); mapc.ui = self; mapc.position = Vector2(12, 12); mapc.size = Vector2(406, 476); p.add_child(mapc)
	p = panel(root, Rect2(490, 92, 750, 210)); lbl(p, "남은 시간", 28, 18, 300, 26, Color(0.62, 0.70, 0.80)); lab.left = lbl(p, "", 28, 48, 470, 62, Color.WHITE, 0, "ExtraBold"); lbl(p, "도착 예정", 500, 18, 220, 26, Color(0.62, 0.70, 0.80), 2); lab.eta = lbl(p, "", 460, 50, 262, 56, Color(1.0, 0.86, 0.50), 2, "ExtraBold"); lab.bar = ProgressBar.new(); lab.bar.show_percentage = false; lab.bar.add_theme_font_size_override("font_size", 2); lab.bar.position = Vector2(28, 138); lab.bar.size = Vector2(694, 14); lab.bar.max_value = 1.0; lab.bar.step = 0.0001; lab.bar.add_theme_stylebox_override("background", sb(Color(0.17, 0.21, 0.27), 7)); lab.bar.add_theme_stylebox_override("fill", sb(Color(0.30, 0.62, 1.0), 7)); p.add_child(lab.bar); lab.km = lbl(p, "", 28, 165, 694, 24, Color(0.72, 0.78, 0.86))
	p = panel(root, Rect2(490, 318, 750, 274)); lab.where = lbl(p, "", 28, 18, 694, 38, Color.WHITE, 0, "ExtraBold"); lab.next = lbl(p, "", 28, 78, 694, 30, Color(0.80, 0.86, 0.93)); lab.rest = lbl(p, "", 28, 126, 694, 28, Color(0.62, 0.86, 0.72)); lab.spd = lbl(p, "", 28, 176, 340, 62, Color.WHITE, 0, "ExtraBold"); lab.sun = lbl(p, "", 330, 206, 392, 26, Color(0.62, 0.70, 0.80), 2)
	var B := [["일시정지", func(): main.paused = not main.paused; lab.b0.text = "계속" if main.paused else "일시정지"], ["10분 앞으로", func(): main.fade_then(func(): main.jump(600.0))], ["실내등", func(): cycle_lamp()], ["설정", func(): show_page("options")], ["화면 끄기", func(): off = true; smat.set_shader_parameter("level", 0.0)], ["종료", func(): show_page("quit")]]
	for i in B.size(): lab["b%d" % i] = btn(root, B[i][0], Rect2(40 + i * 201, 620, 191, 108), B[i][1], 28)
	lbl(root, "화면을 껐을 때는 태블릿을 한 번 누르면 다시 켜집니다", 40, 746, 1200, 22, Color(0.45, 0.52, 0.62), 1, "Regular")
func cycle_lamp() -> void: var b: Bus = main.bus; b.lamp_user = {-1.0: 0.0, 0.0: 0.06, 0.06: 0.35, 0.35: -1.0}.get(b.lamp_user, -1.0); lab.b2.text = {-1.0: "실내등", 0.0: "실내등 끔", 0.06: "실내등 약", 0.35: "실내등 강"}.get(b.lamp_user, "실내등")
func page_options() -> void:
	btn(root, "←", Rect2(36, 18, 86, 68), func(): main.env.weather = opt.w; show_page("trip"), 36); lbl(root, "설정", 150, 20, 600, 48, Color.WHITE, 0, "ExtraBold"); opt.w = main.env.weather; option_rows(108, [2, 3, 4, 5]); var y := 500.0; var A = main.audio
	for q in [["안내방송", "voice"], ["효과음", "sfx"]]:
		var p := panel(root, Rect2(40, y, 760, 88)); lbl(p, q[0], 26, 20, 200, 32, Color(0.68, 0.75, 0.84)); var v := lbl(p, "", 300, 20, 360, 32, Color.WHITE, 1); show_vol(v, q[1])
		for d in [-1, 1]: btn(p, "–" if d < 0 else "+", Rect2(226 if d < 0 else 672, 8, 76, 72), func(): step_vol(v, q[1], d), 34, Color(0.16, 0.21, 0.28))
		y += 98
	var s := panel(root, Rect2(830, 108, 410, 200)); lbl(s, "차체 흔들림", 24, 18, 360, 30, Color(0.68, 0.75, 0.84)); var sv := btn(s, "켜짐" if main.shake > 0.5 else "꺼짐", Rect2(24, 80, 362, 92), func(): pass, 34); sv.pressed.connect(func(): main.shake = 0.0 if main.shake > 0.5 else 1.0; sv.text = "켜짐" if main.shake > 0.5 else "꺼짐"); btn(root, "좌석 위치 다시 맞추기", Rect2(830, 330, 410, 100), func(): main.sitting = false, 30)
	var cr := panel(root, Rect2(830, 450, 410, 236)); lbl(cr, "데이터와 라이선스\n© OpenStreetMap contributors (ODbL)\nOverture Maps Foundation (ODbL)\n지형: Copernicus DEM GLO-30 © DLR, Airbus\n토지: ESA WorldCover (CC BY 4.0)\n위성: Copernicus Sentinel-2 가공\n재질·하늘: Poly Haven, ambientCG (CC0)\n음성: Supertonic TTS · 글꼴: 나눔고딕 (OFL)\n엔진: Godot Engine (MIT)", 20, 14, 380, 16, Color(0.66, 0.73, 0.82), 0, "Regular")
func show_vol(v: Label, k: String) -> void: v.text = "%d%%" % int(round((main.audio.vol[k] if main.audio else 1.0) * 100))
func step_vol(v: Label, k: String, d: int) -> void:
	if main.audio: main.audio.set_vol(k, clampf(main.audio.vol[k] + d * 0.1, 0.0, 1.5))
	show_vol(v, k)
func page_quit() -> void: lbl(root, "운행을 종료할까요?", 40, 200, 1200, 52, Color.WHITE, 1, "ExtraBold"); lbl(root, "지금 위치가 저장되어 나중에 이어서 탈 수 있습니다", 40, 290, 1200, 30, Color(0.62, 0.70, 0.80), 1); btn(root, "계속 타기", Rect2(240, 420, 380, 120), func(): show_page("trip"), 38, Color(0.12, 0.40, 0.82)); btn(root, "메뉴로", Rect2(660, 420, 380, 120), func(): main.save_trip(); main.fade_then(func(): main.menu_scene(); show_page("home")), 38)
func page_arrived() -> void: lbl(root, "%s에 도착했습니다" % NAMES[main.trip.id], 40, 180, 1200, 60, Color.WHITE, 1, "ExtraBold"); lbl(root, "%s · %.1f km · %s" % [main.trip.meta.terminal, main.trip.length / 1000.0, hm(main.trip.total)], 40, 280, 1200, 32, Color(1.0, 0.86, 0.50), 1); btn(root, "다른 노선 타기", Rect2(440, 430, 400, 120), func(): main.fade_then(func(): main.menu_scene(); show_page("home")), 40, Color(0.12, 0.40, 0.82))
func refresh(force := false) -> void:
	var t: Trip = main.trip; if t == null: return
	lab.clock.text = clock(t.hour() if main.riding else main.now_h())
	if page == "trip":
		if t.state == Trip.ARRIVED: show_page("arrived"); return
		var left := t.total - t.t; lab.left.text = hm(left); lab.eta.text = clock(t.start_h + t.total / 3600.0); lab.bar.value = clampf(t.s / t.length, 0.0, 1.0); lab.km.text = "%.1f km 주행 · %.1f km 남음" % [t.s / 1000.0, (t.length - t.s) / 1000.0]; var tn := t.tunnel(); var le := t.last_event(); var nx := t.next_event(["ic", "jc"]); lab.wx.text = "%s · %s" % [WEATHER[main.env.weather], temp()]
		lab.where.text = {Trip.BOARD: "%s 승차 중" % t.meta.origin, Trip.REST: "%s 정차 중" % t.meta.rest, Trip.SIGNAL: "신호 대기 중"}.get(t.state, (tn.name if tn.name != "" else "터널") + " 통과 중" if tn else ("%s 지남" % le.name if le else "서울 시내")); lab.next.text = "다음  %s   %.1f km" % [nx.name, (nx.i * 4.0 - t.s) / 1000.0] if nx else "곧 %s에 도착합니다" % t.meta.terminal
		var r := t.rest_t(); lab.rest.text = "출발까지 %s" % hm(t.stop_left) if t.state in [Trip.BOARD, Trip.REST] else ("%s까지 %s" % [t.meta.rest, hm(r[0] - t.t)] if t.t < r[0] else "휴식 완료 · %s까지 직행" % t.meta.terminal); lab.spd.text = "%d km/h" % int(round(t.v * 3.6)); var se: float = main.env.sun_el; lab.sun.text = "밤" if se < -6.0 else ("해 뜰/질 무렵" if se < 6.0 else "낮"); mapc.queue_redraw()
	dirty(); tv_refresh()
func temp() -> String: var e = main.env; var base: float = -3.0 + 28.0 * maxf(0.0, sin((e.doy - 105) / 365.0 * TAU) * 0.5 + 0.5); return "%d°C" % int(round(base + 4.0 * sin((main.trip.hour() - 9.0) / 24.0 * TAU) - (3.0 if e.weather > 1 else 0.0)))
# ---- television above the driver -----------------------------------------------------------------------------
func make_tv() -> void:
	tv = SubViewport.new(); tv.size = Vector2i(640, 253); tv.disable_3d = true; tv.render_target_update_mode = SubViewport.UPDATE_ONCE; add_child(tv); var bg := ColorRect.new(); bg.color = Color(0.02, 0.07, 0.18); bg.size = tv.size; tv.add_child(bg); tvl.top = lbl(tv_root(), "", 24, 14, 420, 50, Color.WHITE, 0, "ExtraBold"); tvl.clock = lbl(tv_root(), "", 440, 16, 180, 48, Color(1.0, 0.85, 0.45), 2, "ExtraBold"); tvl.mid = lbl(tv_root(), "", 24, 98, 592, 44, Color(0.85, 0.93, 1.0), 0, "ExtraBold"); tvl.bot = lbl(tv_root(), "", 24, 176, 592, 36, Color(0.60, 0.78, 0.95), 0, "Bold")
	var m := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(0.885, 0.350); m.mesh = q; m.position = Vector3(0, 1.752 + 1.32, -4.2535); var sm := ShaderMaterial.new(); sm.shader = smat.shader; sm.set_shader_parameter("tex", tv.get_texture()); m.material_override = sm; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m)
var _tvr: Control
func tv_root() -> Control:
	if _tvr == null: _tvr = Control.new(); tv.add_child(_tvr)
	return _tvr
func tv_refresh() -> void:
	var t: Trip = main.trip; if t == null: return
	tvl.top.text = "%s행 우등" % t.meta.dest; tvl.clock.text = clock(t.hour() if main.riding else main.now_h()); var nx := t.next_event(["ic", "jc"]); var ph := int(Time.get_ticks_msec() / 6000) % 3
	match t.state:
		Trip.BOARD: tvl.mid.text = "안전벨트를 매어 주세요"; tvl.bot.text = "잠시 후 출발합니다"
		Trip.REST: tvl.mid.text = t.meta.rest; tvl.bot.text = "휴식 시간 %s 남음" % hm(t.stop_left)
		Trip.ARRIVED: tvl.mid.text = t.meta.terminal; tvl.bot.text = "두고 내리는 물건이 없는지 확인하세요"
		_: tvl.mid.text = ["도착 예정 %s" % clock(t.start_h + t.total / 3600.0), "다음 %s" % (nx.name if nx else t.meta.terminal), "현재 속도 %d km/h" % int(round(t.v * 3.6))][ph]; tvl.bot.text = ["목적지까지 %.0f km" % ((t.length - t.s) / 1000.0), "전 좌석 안전벨트 착용", "%s · 바깥 기온 %s" % [WEATHER[main.env.weather], temp()]][ph]
	tv.render_target_update_mode = SubViewport.UPDATE_ONCE
class MapView extends Control:
	var ui
	func _draw() -> void:
		var P: Array = ui.maps[ui.sel].p; var lo := Vector2(1e9, 1e9); var hi := -lo; var v := PackedVector2Array()
		for i in range(0, P.size(), 2): var q := Vector2(P[i], -P[i + 1]); lo = lo.min(q); hi = hi.max(q); v.append(q)
		var k := minf((size.x - 90) / maxf(hi.x - lo.x, 1.0), (size.y - 90) / maxf(hi.y - lo.y, 1.0)); var o := size * 0.5 - (lo + hi) * 0.5 * k
		for i in v.size(): v[i] = v[i] * k + o
		draw_polyline(v, Color(0.22, 0.29, 0.38), 10.0, true); var t = ui.main.trip; var pr: float = t.s / t.length if ui.page == "trip" else 0.0; var n := int(pr * (v.size() - 1)); var c := v[n].lerp(v[mini(n + 1, v.size() - 1)], pr * (v.size() - 1) - n); if n > 0: var w := v.slice(0, n + 1); w.append(c); draw_polyline(w, Color(0.30, 0.62, 1.0), 10.0, true)
		for q in ui.maps[ui.sel].c: var x := Vector2(q[1], -q[2]) * k + o; draw_circle(x, 6.0, Color(0.75, 0.82, 0.90)); draw_string(ui.F.Bold, x + Vector2(12, 8), q[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color(0.80, 0.86, 0.93))
		for q in [[v[0], "서울"], [v[v.size() - 1], ui.NAMES[ui.sel]]]: draw_circle(q[0], 11.0, Color.WHITE); draw_circle(q[0], 6.0, Color(0.10, 0.30, 0.65)); var left: bool = q[0].x > size.x * 0.7; draw_string(ui.F.ExtraBold, q[0] + Vector2(-70 if left else 18, -12), q[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color.WHITE)
		if ui.page == "trip": draw_circle(c, 15.0, Color(1.0, 0.80, 0.25)); draw_circle(c, 9.0, Color(0.16, 0.12, 0.02))
# ---- input ---------------------------------------------------------------------------------------------------
func on_button(b: String) -> void: if b == "by_button" or b == "menu_button": off = not off; smat.set_shader_parameter("level", 0.0 if off else 1.0)
func make_hand(h: String) -> void:
	if not ClassDB.class_exists("OpenXRFbHandTrackingMesh"): return
	var m = ClassDB.instantiate("OpenXRFbHandTrackingMesh"); m.set("hand", 0 if h == "left" else 1); var sk := plain(Vector3(0.56, 0.33, 0.23), 0.55); sk.set_shader_parameter("skin", 1.0); m.set("material", sk); var mod := XRHandModifier3D.new(); mod.hand_tracker = "/user/hand_tracker/%s" % h; m.add_child(mod); main.rig.add_child(m); hands.append(m)
func to_px(p: Vector3) -> Vector2: return Vector2((p.x / PHY.x + 0.5) * SZ.x, (0.5 - p.y / PHY.y) * SZ.y)
func ray(o: Vector3, d: Vector3) -> Array: # -> [hit, pixel, distance]
	var inv := scr.global_transform.affine_inverse(); var a := inv * o; var b := inv.basis * d; if absf(b.z) < 1e-4 or a.z < 0.0: return [false]
	var t := -a.z / b.z; if t < 0.0 or t > 3.0: return [false]
	var h := a + b * t; if absf(h.x) > PHY.x * 0.5 or absf(h.y) > PHY.y * 0.5: return [false]
	return [true, to_px(h), t, o + d * t]
func _process(dt: float) -> void:
	if not is_inside_tree() or main.trip == null: return
	tick += dt; if tick > 1.0: tick = 0.0; refresh()
	var hit := Vector2(-1, -1); var press := false; beam.visible = false; var xr_on: bool = main.xr != null and main.xr.is_initialized()
	if xr_on:
		for i in 2:
			var trk := XRServer.get_tracker("/user/hand_tracker/%s" % ["left", "right"][i]) as XRHandTracker; var o: Vector3; var d: Vector3; var pinch := false; var hand := trk != null and trk.has_tracking_data and trk.hand_tracking_source != XRHandTracker.HAND_TRACKING_SOURCE_CONTROLLER
			if i < hands.size(): hands[i].visible = hand
			if hand:
				var g: Transform3D = main.rig.global_transform; var tip := g * trk.get_hand_joint_transform(XRHandTracker.HAND_JOINT_INDEX_FINGER_TIP).origin; var kn := g * trk.get_hand_joint_transform(XRHandTracker.HAND_JOINT_INDEX_FINGER_PHALANX_PROXIMAL).origin; var th := g * trk.get_hand_joint_transform(XRHandTracker.HAND_JOINT_THUMB_TIP).origin; var l := scr.global_transform.affine_inverse() * tip
				if absf(l.x) < PHY.x * 0.5 and absf(l.y) < PHY.y * 0.5 and l.z > -0.04 and l.z < 0.09: hit = to_px(l); press = l.z < (0.016 if down else 0.007); break
				o = kn; d = (kn - (main.cam.global_position + Vector3(0.0, -0.18, 0.0) + main.cam.global_basis.x * (0.16 if i else -0.16))).normalized(); pinch = tip.distance_to(th) < (0.026 if down else 0.017)
			elif ctr[i].get_is_active(): o = ctr[i].global_position; d = -ctr[i].global_basis.z; pinch = ctr[i].get_float("trigger") > (0.35 if down else 0.6); var l2 := scr.global_transform.affine_inverse() * o; if absf(l2.x) < PHY.x * 0.5 and absf(l2.y) < PHY.y * 0.5 and absf(l2.z) < 0.03: hit = to_px(l2); press = l2.z < 0.012; break
			else: continue
			var r := ray(o, d)
			if r[0]: hit = r[1]; press = pinch; beam.visible = true; beam.global_position = (o + r[3]) * 0.5; beam.look_at(r[3], Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT); beam.scale = Vector3(1, 1, maxf(r[2] - 0.03, 0.01)); break
	else:
		var mp := get_viewport().get_mouse_position(); var r := ray(main.cam.project_ray_origin(mp), main.cam.project_ray_normal(mp)); if r[0]: hit = r[1]; press = Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
	if off:
		if press and not down: off = false; smat.set_shader_parameter("level", 1.0)
		down = press; return
	if hit.x < 0.0:
		if down: feed(last_pt, false); down = false
		if dot and dot.visible: dot.visible = false; dirty()
		return
	if hit.distance_to(last_pt) > 1.5: var e := InputEventMouseMotion.new(); e.position = hit; e.global_position = hit; vp.push_input(e, true); last_pt = hit; dot.visible = xr_on; dot.position = hit - dot.size * 0.5; dirty()
	if press != down: down = press; feed(hit, press)
func feed(p: Vector2, on: bool) -> void: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = on; e.position = p; e.global_position = p; vp.push_input(e, true); dirty()
