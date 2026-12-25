shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "common.gdshaderinc"
uniform sampler2DArray tex_alb : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tex_aux : filter_linear_mipmap, repeat_enable; // rg normal, b glass/metal
varying vec3 wp; varying vec3 wn; varying flat float ly; varying vec3 tint; varying vec3 tg;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = mat3(MODEL_MATRIX) * NORMAL; ly = floor(COLOR.a * 32.0); tint = COLOR.rgb; POSITION = zout(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
void fragment() {
	vec3 v = wp - CAMERA_POSITION_WORLD; float dist = length(v); vec3 d = v / dist; vec3 n = normalize(wn); vec3 a = texture(tex_alb, vec3(UV, ly)).rgb; vec4 x = texture(tex_aux, vec3(UV, ly)); a *= tint;
	vec3 t = abs(n.y) > 0.9 ? vec3(1.0, 0.0, 0.0) : normalize(vec3(n.z, 0.0, -n.x)); vec3 b = cross(n, t); vec2 nm = (x.rg * 2.0 - 1.0); vec3 N = normalize(n + (t * nm.x + b * nm.y) * 0.9); float g = x.b;
	if (ly == 22.0) { float r = night * 3.0 * exp(-dist * 0.012) + 0.0; ALBEDO = tonemap(fog(a * (sun_col * 0.4 + sky_amb) + tint * r, d, dist)); }
	else { float dirt = 0.90 + 0.16 * vnoise(vec2(wp.x + wp.z, wp.y) * 0.13 + UV * 0.5); float ndl = max(dot(N, sun_dir), 0.0); vec3 col = a * dirt * (sun_col * ndl + ambient(N) * 0.92 + headlight(wp, N));
		vec3 r = reflect(d, normalize(n + (t * nm.x + b * nm.y) * 0.15)); float fr = 0.05 + 0.95 * pow(1.0 - max(dot(-d, n), 0.0), 5.0); if (g > 0.05) { bool metal = ly == 12.0 || ly == 16.0; vec3 e = sky_cheap(r) + sun_col * pow(max(dot(r, sun_dir), 0.0), metal ? 24.0 : 300.0) * (metal ? 0.35 : 6.0); col = mix(col, e * (metal ? a * 1.6 : vec3(1.0)), g * (metal ? 0.22 : clamp(fr + 0.18, 0.0, 1.0))); }
		if (night > 0.02 && ly < 11.0 && g > 0.3) { vec2 cell = floor(UV * (ly == 7.0 ? vec2(4.0, 1.0) : vec2(8.0, 4.0))); float h = h21(cell + ly * 3.7 + floor(tint.rg * 40.0)); float on = ly == 7.0 ? step(0.25, h) * 2.2 : step(ly < 4.0 ? 0.52 : 0.66, h); col += mix(vec3(1.0, 0.72, 0.42), vec3(0.85, 0.95, 1.0), step(0.5, fract(h * 7.3))) * on * night * (0.25 + 0.5 * fract(h * 13.1)) * g; }
		if (ly == 7.0) col += a * night * 0.8; ALBEDO = tonemap(fog(col, d, dist)); }
}
