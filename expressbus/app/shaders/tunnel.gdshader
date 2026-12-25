shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "common.gdshaderinc"
uniform sampler2DArray tex_alb : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 wp; varying vec3 wn; varying vec2 k;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = mat3(MODEL_MATRIX) * NORMAL; k = vec2(COLOR.r * 64.0, COLOR.g); POSITION = zout(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
void fragment() {
	float s = UV.x, v = UV.y, tot = k.x; float side = min(v, tot - v); vec3 vv = wp - CAMERA_POSITION_WORLD; float dist = length(vv); vec3 d = vv / dist; float panel = step(side, 3.25); float as_ = max(fwidth(s), 0.003), av = max(fwidth(v), 0.003);
	vec3 a = panel > 0.5 ? vec3(0.62, 0.61, 0.56) * (0.94 + 0.08 * h21(floor(vec2(s / 1.2, side / 0.65)))) : texture(tex_alb, vec3(s * 0.2, v * 0.2, 11.0)).rgb * 0.55; if (panel > 0.5) { a *= 1.0 - 0.35 * clamp(1.0 - abs(mod(s, 1.2) - 0.6) / max(0.008, as_), 0.0, 1.0) * min(1.0, 0.012 / as_); a *= mix(0.55, 1.0, smoothstep(0.0, 1.3, side)); a = mix(a, vec3(0.05, 0.16, 0.34), step(1.55, side) * step(side, 1.70)); } else a *= mix(0.55, 1.0, vnoise(vec2(s * 0.02, v * 0.6)));
	float lh = 4.35; float p = mod(s + 5.0, 10.0) - 5.0; float dv = side - lh; float glow = exp(-p * p * 0.10) * exp(-dv * dv * 0.16); vec3 lc = vec3(1.0, 0.90, 0.72); vec3 col = a * lc * (0.42 + 1.5 * glow); float lam = step(abs(p), 0.75) * step(abs(dv), 0.14); float far_ = smoothstep(0.3, 2.5, as_); col = mix(col, lc * 9.0, lam * (1.0 - far_)); col += lc * far_ * 0.9 * exp(-dv * dv * 8.0);
	float ex = mod(s, 250.0); if (side < 2.6 && side > 1.9 && v < tot * 0.5 && ex < 0.95) { vec2 q = vec2(ex / 0.95, (side - 1.9) / 0.7); col = vec3(0.02, 0.62, 0.24) * 2.4 * (0.6 + 0.6 * step(0.15, q.x) * step(q.x, 0.85) * step(0.2, q.y) * step(q.y, 0.8)); }
	float fr = pow(1.0 - abs(dot(d, normalize(wn))), 4.0) * panel; col += lc * fr * 0.22 * (0.5 + glow); ALBEDO = tonemap(col);
}
