shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "common.gdshaderinc"
uniform sampler2D tex_color : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D tex_weight : filter_linear_mipmap, repeat_disable;
uniform sampler2DArray tex_detail : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float field_dir;
varying vec3 wp; varying vec3 wn; varying vec2 lp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = mat3(MODEL_MATRIX) * NORMAL; lp = vec2(VERTEX.x, -VERTEX.z); POSITION = zout(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
vec3 seas(vec3 sp, vec3 su, vec3 au, vec3 wi) { return season < 1.0 ? mix(sp, su, season) : (season < 2.0 ? mix(su, au, season - 1.0) : mix(au, wi, season - 2.0)); }
void fragment() {
	vec3 v = wp - CAMERA_POSITION_WORLD; float dist = length(v); vec3 d = v / dist; vec3 n = normalize(wn);
	vec3 sat = texture(tex_color, UV).rgb * 0.5; vec4 w = texture(tex_weight, UV); float lum = dot(sat, vec3(0.3, 0.6, 0.1));
	float jit = vnoise(lp * 0.21) - 0.5; w += vec4(jit, -jit, jit * 0.6, 0.0) * 0.35 * step(0.02, w) * step(w, vec4(0.98));
	float near = exp(-dist / 260.0); float veg = clamp(1.0 - w.b - w.a, 0.0, 1.0);
	vec3 cg = seas(vec3(0.085, 0.115, 0.032), vec3(0.058, 0.098, 0.024), vec3(0.104, 0.100, 0.042), vec3(0.150, 0.125, 0.076));
	vec3 ct = seas(vec3(0.070, 0.082, 0.034), vec3(0.040, 0.060, 0.022), vec3(0.100, 0.072, 0.032), vec3(0.085, 0.068, 0.046));
	vec3 cp = seas(vec3(0.120, 0.105, 0.062), vec3(0.085, 0.140, 0.026), vec3(0.195, 0.145, 0.052), vec3(0.165, 0.135, 0.085));
	vec3 cls = mix(mix(cg, cp, smoothstep(0.35, 0.65, w.g)), ct, smoothstep(0.35, 0.65, w.r)); cls *= clamp(lum / 0.062, 0.62, 1.5);
	vec3 alb = mix(sat, cls, veg * 0.68); float layer = 0.0; vec3 mean = vec3(0.09); float sc = 0.22;
	if (w.b > 0.75) { layer = 4.0; sc = 0.25; alb = mix(alb, vec3(0.085), near * 0.85); } else if (w.r > 0.5) { layer = 1.0; sc = 0.3; } else if (w.g > 0.5) { layer = 3.0; sc = 0.24; }
	else if (w.b > 0.4) { layer = 5.0; sc = 0.2; alb = mix(alb, vec3(0.20, 0.185, 0.16), near * 0.5); }
	if (w.g > 0.4) { float a = field_dir; vec2 q = mat2(vec2(cos(a), -sin(a)), vec2(sin(a), cos(a))) * lp; vec2 cs = vec2(82.0, 27.0); q.x += floor(q.y / cs.y) * 31.0; vec2 id = floor(q / cs); vec2 f = (q / cs - id) * cs; float r = h21(id + 3.1); float e = min(min(f.x, cs.x - f.x), min(f.y, cs.y - f.y)); float aa = fwidth(q.y) + 0.02; float edge = 1.0 - smoothstep(0.35, 0.55 + aa, e); edge *= clamp(1.2 / aa, 0.0, 1.0); alb *= 0.84 + 0.34 * r; alb = mix(alb, cg * 0.95, edge * 0.85 * smoothstep(0.4, 0.7, w.g)); float rows = 0.5 + 0.5 * sin(q.y * 20.9); alb *= mix(1.0, 0.72 + 0.42 * rows, smoothstep(0.5, 0.1, aa * 3.3) * (1.0 - edge)); }
	vec3 det = texture(tex_detail, vec3(lp * sc, layer)).rgb; float dl = dot(det, vec3(0.3, 0.6, 0.1)); float dn = exp(-dist / 90.0); alb *= mix(1.0, clamp(pow(dl * 5.0, 1.9), 0.18, 2.4), dn * 0.85); alb = mix(alb, det * 5.0 * dot(alb, vec3(0.3, 0.6, 0.1)), dn * 0.35);
	if (dist < 70.0 && veg > 0.3) { // blades and tufts close to the road
		vec2 q = vec2(lp.x + wp.y * 0.55, lp.y + wp.y * 0.38); float h1 = dot(texture(tex_detail, vec3(q.yx * 0.83 + 0.31, layer), -0.7).rgb, vec3(0.3, 0.6, 0.1)); float tf = vnoise(q * 1.9) * 0.6 + vnoise(q * 5.3) * 0.4; float k = exp(-dist / 26.0); alb *= mix(1.0, clamp(h1 * 7.5, 0.30, 2.0), k * 0.8) * mix(1.0, 0.52 + 0.96 * tf, k * 0.85); alb = mix(alb, alb * vec3(1.18, 1.04, 0.72), k * smoothstep(0.55, 0.8, tf) * 0.6) * mix(1.0, 0.80, k); }
	float ml = dot(texture(tex_detail, vec3(lp * 0.043, layer)).rgb, vec3(0.3, 0.6, 0.1)); alb *= mix(1.0, clamp(ml * 5.0, 0.4, 1.8), 0.7 * exp(-dist / 700.0) * (1.0 - 0.75 * exp(-dist / 45.0))); vec4 nz = texture(noise_tex, lp * 0.0085); vec4 nz2 = texture(noise_tex, lp * 0.0013 + 0.3); alb *= mix(1.0, 0.55 + 0.9 * texture(noise_tex, lp * 0.041).b, exp(-dist / 160.0) * (1.0 - 0.6 * exp(-dist / 45.0))) * (0.62 + 0.76 * nz.b) * (0.72 + 0.56 * nz2.g); alb = mix(alb, alb * vec3(0.86, 1.02, 0.72), veg * smoothstep(0.45, 0.7, nz.g) * 0.8); alb *= mix(1.0, 0.74, veg);
	if (w.b > 0.7 && dist < 900.0) { // built-up ground: asphalt yards, paving slabs, trampled soil
		vec2 q = lp + vec2(vnoise(lp * 0.12), vnoise(lp * 0.12 + 7.0)) * 3.0; float k = h21(floor(q / vec2(23.0, 17.0))); vec3 as = texture(tex_detail, vec3(lp * 0.33, 4.0)).rgb; float al = dot(as, vec3(0.333)); vec3 u = vec3(0.092, 0.092, 0.095) * (0.55 + al * 4.2); vec2 g = abs(fract(lp / 0.6) - 0.5); float aw = fwidth(lp.x) + fwidth(lp.y); float gr = smoothstep(0.46, 0.49, max(g.x, g.y)) * clamp(0.12 / aw, 0.0, 1.0); vec3 pv = vec3(0.215, 0.205, 0.19) * (0.84 + 0.3 * h21(floor(lp / 0.6)) * clamp(0.4 / aw, 0.0, 1.0) + al * 0.5) * (1.0 - 0.45 * gr); vec3 so = texture(tex_detail, vec3(lp * 0.21, 5.0)).rgb * 1.1; u = mix(u, pv, step(0.60, k)); u = mix(u, so, step(0.86, k)); u *= 0.80 + 0.4 * vnoise(lp * 0.35); u = mix(u, u * 0.6, wet * 0.8); alb = mix(alb, u, smoothstep(0.7, 0.88, w.b) * exp(-dist / 420.0)); }
	float st = smoothstep(0.80, 0.66, n.y) * step(w.r, 0.55); if (st > 0.0) alb = mix(alb, texture(tex_detail, vec3(vec2(lp.x + lp.y, wp.y) * 0.12, 6.0)).rgb * 0.6, st);
	if (season > 2.6) alb = mix(alb, vec3(0.62, 0.64, 0.68), (season - 2.6) * 2.5 * smoothstep(0.35, 0.75, vnoise(lp * 0.03) + n.y * 0.3) * (1.0 - w.r * 0.7) * wet);
	float ndl = max(dot(n, sun_dir), 0.0); float ao = mix(1.0, 0.85, w.r * near); vec3 col = alb * (sun_col * ndl * mix(1.0, 0.55, w.r * near) + ambient(n) * ao + headlight(wp, n));
	if (w.a > 0.45) { vec2 q = lp * 0.35 + wtime * vec2(0.25, 0.16); vec3 wnm = normalize(vec3((vnoise(q) - 0.5) * 0.10, 1.0, (vnoise(q * 1.7 + 9.0) - 0.5) * 0.10)); vec3 r = reflect(d, wnm); r.y = abs(r.y); float fr = 0.03 + 0.97 * pow(1.0 - max(dot(-d, wnm), 0.0), 5.0); vec3 wc = vec3(0.018, 0.030, 0.030) * (sky_amb + sun_col * 0.3) + sat * 0.25 * ambient(vec3(0, 1, 0)); wc = mix(wc, sky_cheap(r), fr) + sun_col * pow(max(dot(r, sun_dir), 0.0), 220.0) * 3.0; col = mix(col, wc, smoothstep(0.45, 0.6, w.a)); }
	ALBEDO = tonemap(fog(col, d, dist));
}
