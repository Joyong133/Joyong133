shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// a breath of winter: two flattened cones inside each other, torn into wisps that run away from the mouth
#include "res://shaders/common.gdshaderinc"
uniform vec3 col : source_color = vec3(0.36, 0.70, 1.0);
uniform vec3 core : source_color = vec3(0.95, 0.99, 1.0);
uniform float k = 1.0;          // how strong it blows
uniform float floor_y = -999.0; // it thins out where it touches the ground
uniform float rough = 1.0;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
varying vec3 w;
varying vec3 n_;
void vertex() {
	float u = UV.y; float a = UV.x * 6.2831853;
	float sway = sin(g_time * 9.0 - u * 7.0 + UV2.x * 2.0) * 0.05 * u; VERTEX.x += sway; VERTEX.y += cos(g_time * 7.0 - u * 6.0) * 0.03 * u;
	w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; n_ = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	float u = UV.y; float q = pow(u, 0.75); float s = UV2.x;
	float a1 = texture(noise, vec2(UV.x * 2.0 + s * 0.37 + g_time * 0.10, q * 1.25 - g_time * (1.5 - 0.3 * s))).b;
	float a2 = texture(noise, vec2(UV.x * 5.0 - g_time * 0.16 + s * 0.11, q * 2.4 - g_time * 2.3)).r;
	float n = a1 * 0.62 + a2 * 0.38;                                              // 0.3 .. 0.65
	float face = abs(dot(n_, normalize(INV_VIEW_MATRIX[3].xyz - w))); float rim = smoothstep(0.06, 0.55, face);
	float body = mix(0.34, 0.50, u) + (1.0 - k) * 0.30 + (1.0 - rim) * 0.16 * rough;            // more holes the farther it is, and where one looks along the skin
	float wisp = smoothstep(body, body + 0.055, n); float soft = smoothstep(body - 0.16, body + 0.10, n);
	float a = mix(soft * 0.34, 0.80, wisp) * rim;
	a *= smoothstep(0.0, 0.05, u) * smoothstep(1.0, 0.62, u + (n - 0.48) * 0.5); a *= smoothstep(0.0, 0.55, w.y - floor_y) * smoothstep(0.35, 1.6, distance(INV_VIEW_MATRIX[3].xyz, w)); a *= smoothstep(0.0, 0.35, k);
	float hot = smoothstep(0.02, 0.15, n - body) * (0.55 + 0.45 * (1.0 - u)) + 0.45 * smoothstep(0.30, 0.0, u);
	vec3 c = mix(col, core, clamp(hot, 0.0, 1.0)); ALBEDO = c * a; ALPHA = a * 0.80;
}
