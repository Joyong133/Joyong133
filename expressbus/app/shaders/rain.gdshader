shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_mix;
#include "cabin_common.gdshaderinc"
uniform float front = 0.0; uniform float speed = 0.0; uniform float amount = 1.0; uniform float run = 0.0;
varying vec3 wp; varying vec3 wn;
void vertex() { wp = VERTEX; wn = NORMAL; POSITION = zin(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
// one layer of drops. returns normal.xy, mask
vec3 layer(vec2 p, float sc, vec2 vel, float dens, float seed) {
	p = p * sc + vel; vec2 i = floor(p), f = fract(p) - 0.5; float h = h21(i + seed); if (h > dens) return vec3(0.0); vec2 o = (vec2(h21(i + seed + 3.7), h21(i + seed + 9.1)) - 0.5) * 0.55; float r = mix(0.10, 0.30, fract(h * 17.0)); vec2 q = (f - o) * vec2(1.0, 0.82); float l = length(q); float m = smoothstep(r, r * 0.78, l); return vec3(q / r * m, m); }
vec3 streak(vec2 p, float sc, float vel, float seed, float slope) { // runs driven back by the airflow
	p = vec2(p.x + p.y * slope, p.y); float row = floor(p.y * sc); float h = h21(vec2(row, seed)); float x = p.x * 1.3 - vel * (0.6 + h) + h * 17.0; float c = floor(x); float k = h21(vec2(c, row + seed)); if (k > 0.45 * amount) return vec3(0.0); float fx = fract(x); float w = 0.30 * smoothstep(0.0, 0.7, fx) * smoothstep(1.0, 0.93, fx) + 0.02; float y = fract(p.y * sc) - 0.5 + 0.18 * (texture(noise_tex, vec2(x * 0.05, row * 0.13)).r - 0.5); float br = smoothstep(0.25, 0.6, texture(noise_tex, vec2(x * 0.35, row * 0.31)).r + fx * 0.7); float m = smoothstep(w, w * 0.55, abs(y)) * br; return vec3(0.0, y / max(w, 0.01) * m, m); }
void fragment() {
	vec2 p = UV; vec3 d = normalize(wp - CAMERA_POSITION_WORLD); vec3 a = layer(p, 34.0, vec2(0.0), 0.34 * amount, 1.0); vec3 b = layer(p, 62.0, vec2(0.0), 0.42 * amount, 5.0); vec3 c = front > 0.5 ? layer(p, 22.0, vec2(0.0, run * 0.5), 0.12, 8.0) : streak(p, 26.0, run, 2.0, 0.35 * clamp(1.0 - speed / 25.0, 0.0, 1.0) + 0.10); vec3 q = a.z > 0.1 ? a : b; if (c.z > q.z) q = c; if (q.z < 0.04) discard;
	vec3 n = normalize(wn); vec3 t = abs(n.x) > 0.5 ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0); vec3 up = vec3(0.0, 1.0, 0.0); vec3 rd = normalize(d - t * q.x * 0.75 - up * q.y * 0.95); vec3 col = sky_cheap(rd) * GLASS_T; col = mix(col, col * 0.45, smoothstep(0.5, 1.0, length(q.xy))); col += sky_amb * pow(max(0.0, q.y * 0.8 + 0.25 - abs(q.x) * 0.5), 6.0) * 0.6 + vec3(1.0, 0.85, 0.6) * night * 0.05; ALBEDO = tonemap(col); ALPHA = clamp(q.z * 0.92, 0.0, 1.0);
}
