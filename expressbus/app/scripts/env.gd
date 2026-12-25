class_name Env extends Node3D
## Sun, sky, weather, season -> shader globals.  Real solar position for the date/time along the route.
const AM := [[-16.0, "qwantani_night", 0.0], [-7.0, "qwantani_night", 0.0], [-3.0, "qwantani_dusk_2", 0.30], [2.1, "qwantani_sunrise", 0.75], [8.4, "qwantani_dawn", 0.92], [20.2, "qwantani_morning", 1.0], [40.1, "qwantani_mid_morning", 1.0], [55.0, "qwantani_noon", 1.0]]
const PM := [[-16.0, "qwantani_night", 0.0], [-7.0, "qwantani_night", 0.0], [-3.5, "qwantani_dusk_2", 0.24], [0.0, "qwantani_dusk_1", 0.55], [6.1, "qwantani_sunset", 0.9], [19.1, "qwantani_late_afternoon", 1.0], [40.8, "qwantani_afternoon", 1.0], [55.0, "qwantani_noon", 1.0]]
enum W { CLEAR, PARTLY, OVERCAST, RAIN, SNOW, FOG }
var meta: Dictionary; var tex := {}; var weather := 0; var doy := 290; var sun_geo := Vector3.UP; var sun_el := 45.0; var sun_az := 180.0; var night := 0.0; var overcast := 0.0; var wetness := 0.0; var exposure := 0.62; var sun_i := Vector3.ONE; var amb := Vector3.ONE; var gnd := Vector3.ONE; var fs := Vector3.ONE; var fa := Vector3.ONE; var dens := 1e-4; var tunnel := 0.0; var day := 1.0; var adapt := 1.0
var _last := {}
func _ready() -> void:
	meta = JSON.parse_string(FileAccess.get_file_as_string("res://sky/skies.json"))
	var mi := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 30.0; sm.height = 60.0; sm.radial_segments = 24; sm.rings = 12; mi.mesh = sm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/sky.gdshader"); m.render_priority = -100; mi.material_override = m; mi.extra_cull_margin = 16000.0; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
func gset(n: String, v) -> void:
	if _last.get(n) == v: return
	_last[n] = v; RenderingServer.global_shader_parameter_set(n, v)
func sky(n: String) -> Texture2D:
	if not tex.has(n): tex[n] = load("res://sky/%s.webp" % n)
	return tex[n]
static func season_of(d: int) -> float: # 0 spring 1 summer 2 autumn 3 winter, smooth
	var k := [[0, 3.0], [55, 3.0], [100, 0.0], [140, 0.6], [170, 1.0], [250, 1.15], [285, 1.75], [310, 2.05], [330, 2.45], [350, 3.0], [366, 3.0]]
	for i in range(k.size() - 1):
		if d < k[i + 1][0]:
			var f: float = float(d - k[i][0]) / float(k[i + 1][0] - k[i][0]); var a: float = k[i][1]; var b: float = k[i + 1][1]
			if a > b + 1.5: return lerpf(a - 4.0, b, f) if f > 0.5 else 3.0 # winter -> spring wrap
			return lerpf(a, b, f)
	return 3.0
static func solar(d: int, h: float, lat := 36.6, lon := 127.8) -> Vector2: # -> elevation, azimuth (deg, cw from north). h = KST hours
	var g := TAU / 365.0 * (d - 1 + (h - 12.0) / 24.0); var eq := 229.18 * (0.000075 + 0.001868 * cos(g) - 0.032077 * sin(g) - 0.014615 * cos(2 * g) - 0.040849 * sin(2 * g)); var dc := 0.006918 - 0.399912 * cos(g) + 0.070257 * sin(g) - 0.006758 * cos(2 * g) + 0.000907 * sin(2 * g) - 0.002697 * cos(3 * g) + 0.00148 * sin(3 * g)
	var ha := deg_to_rad(((h * 60.0 + eq + 4.0 * lon - 540.0) / 4.0) - 180.0); var la := deg_to_rad(lat); var se := sin(la) * sin(dc) + cos(la) * cos(dc) * cos(ha); var el := asin(se); var az := atan2(-sin(ha), tan(dc) * cos(la) - sin(la) * cos(ha)); return Vector2(rad_to_deg(el), fposmod(rad_to_deg(az), 360.0))
static func v3(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])
func warp(m: Dictionary, oc: float) -> float: return 0.0 if oc > 0.5 or sun_el < 0.5 else clampf(m["sun_el"], sun_el * 0.45, minf(sun_el * 2.2, 80.0))
func update(h: float, basis_world: Basis) -> void:
	var sp := solar(doy, h); sun_el = sp.x; sun_az = sp.y; var ce := cos(deg_to_rad(sun_el)); sun_geo = Vector3(sin(deg_to_rad(sun_az)) * ce, sin(deg_to_rad(sun_el)), -cos(deg_to_rad(sun_az)) * ce)
	var K: Array = AM if sun_az < 180.0 else PM; var i := 0
	while i < K.size() - 2 and sun_el > K[i + 1][0]: i += 1
	var f := clampf((sun_el - K[i][0]) / (K[i + 1][0] - K[i][0]), 0.0, 1.0); var na: String = K[i][1]; var nb: String = K[i + 1][1]; var ga: float = K[i][2]; var gb: float = K[i + 1][2]; var oc := 0.0
	night = smoothstep(1.0, -6.0, sun_el); day = 1.0 - night; var sun_vis := smoothstep(-0.6, 4.0, sun_el)
	match weather:
		W.PARTLY: if sun_el > 14.0: nb = "kloofendal_48d_partly_cloudy"; na = nb if sun_el > 26.0 else na; f = clampf((sun_el - 14.0) / 12.0, 0.0, 1.0); ga = 1.0; gb = 1.05
		W.OVERCAST, W.RAIN, W.SNOW, W.FOG: oc = 1.0; na = "overcast_soil" if weather != W.OVERCAST else "kloofendal_overcast"; nb = na; f = 0.0; ga = clampf((sun_el + 7.0) / 24.0, 0.0, 1.0); ga = ga * ga * (0.95 if weather == W.OVERCAST else 0.62); gb = ga
	overcast = oc; var ma: Dictionary = meta[na]; var mb: Dictionary = meta[nb]; var mix3 := func(k: String) -> Vector3: return (v3(ma[k]) * ga).lerp(v3(mb[k]) * gb, f)
	var hs: Vector3 = mix3.call("hsun"); var ha: Vector3 = mix3.call("hanti"); amb = mix3.call("amb"); var glow := Vector3(0.085, 0.074, 0.078) * night; amb += Vector3(0.060, 0.064, 0.088) * night; hs += glow; ha += glow
	var am := maxf(0.7, 1.0 / maxf(0.05, sin(deg_to_rad(maxf(sun_el, 0.5))) + 0.05)); var ext := Vector3(exp(-0.075 * am), exp(-0.125 * am), exp(-0.235 * am)); sun_i = Vector3(3.05, 2.95, 2.85) * ext * sun_vis * (1.0 - oc) * (0.92 if weather == W.PARTLY else 1.0)
	var alb := Vector3(0.13, 0.13, 0.10); if weather == W.SNOW: alb = Vector3(0.5, 0.5, 0.52)
	gnd = (sun_i * maxf(0.0, sun_geo.y) + amb) * alb + amb * 0.10; dens = [0.00006, 0.000075, 0.00012, 0.00028, 0.0006, 0.0045][weather]; if sun_el < 12.0: dens *= 1.0 + (12.0 - maxf(sun_el, 0.0)) / 9.0
	fs = hs.min(Vector3(1.9, 1.7, 1.5)); fa = ha.lerp(amb, 0.35) * 1.12; fs = fs.lerp(fa, 0.25 if weather < 2 else 0.8)
	var tw: float = [0.0, 0.0, 0.0, 1.0, 0.5, 0.35][weather]; wetness = tw; var ex := 0.68 * lerpf(1.0, 1.75, smoothstep(6.0, -5.0, sun_el) * 1.25); ex *= [1.0, 1.0, 1.3, 1.8, 1.55, 1.35][weather]
	ex *= adapt; exposure = ex; gset("sun_dir", (basis_world * sun_geo).normalized()); gset("sun_col", sun_i); gset("sky_amb", amb); gset("gnd_amb", gnd); gset("fog_sun", fs); gset("fog_anti", fa); gset("fog_dens", dens); gset("exposure", ex); gset("night", night); gset("wet", tw); gset("season", season_of(doy)); gset("to_geo", Transform3D(basis_world.inverse(), Vector3.ZERO)); gset("sky_a", sky(na)); gset("sky_b", sky(nb)); gset("sky_p", Vector4(ma["sun_az"] / 360.0 - sun_az / 360.0, mb["sun_az"] / 360.0 - sun_az / 360.0, f, sun_vis * (1.0 - oc))); gset("sky_gain", Vector4(ga + 0.05 * float(na == "qwantani_night"), gb + 0.05 * float(nb == "qwantani_night"), warp(ma, oc), warp(mb, oc))); gset("sky_sun", clampf(sun_el, 1.0, 85.0)); gset("haze", (0.30 if weather < 2 else 0.12) * (1.0 - night) * clampf(sun_el / 12.0, 0.05, 1.0)); gset("wtime", fmod(Time.get_ticks_msec() * 0.001, 3600.0))
