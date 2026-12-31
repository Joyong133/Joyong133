shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// painted flame that turns to the viewer around the upright axis. UV.y 1 at the foot
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec4 col = vec4(1.0, 0.48, 0.27, 1.0);
uniform float k = 1.0;                  // 0 out .. 1 burning
uniform float seed = 0.0;
varying vec2 p;
void vertex() {
	vec3 o = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz; float s = length(MODEL_MATRIX[0].xyz); vec3 d = CAMERA_POSITION_WORLD - o; d.y = 0.0; d = normalize(d + vec3(0.0001));
	vec3 r = vec3(d.z, 0.0, -d.x); p = VERTEX.xy; vec3 w = o + (r * VERTEX.x + vec3(0.0, VERTEX.y + 0.5, 0.0) * mix(0.25, 1.0, k)) * s;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}
void fragment() {
	float t = g_time * 1.0 + seed; float h = 1.0 - UV.y; float x = (UV.x - 0.5) * 2.0;
	float n = texture(noise, vec2(UV.x * 0.42 + seed, UV.y * 0.55 + t * 0.62)).r; float n2 = texture(noise, vec2(UV.x * 0.9 - seed, UV.y * 0.8 + t * 1.05)).r;
	x += (n - 0.5) * 0.75 * h + 0.06 * sin(t * 6.0 + h * 5.0) * h;
	float w = 0.62 * pow(max(sin(3.1416 * pow(clamp(h, 0.0, 1.0), 0.42) * 0.97 + 0.05), 0.0), 0.9) * (1.0 - 0.25 * h);
	float f = w - abs(x) - (n2 - 0.35) * 0.55 * h; float e = fwidth(f) + 0.02;
	float a = smoothstep(0.0, e + 0.03, f); float m = smoothstep(0.12, 0.17, f - h * 0.10); float c = smoothstep(0.26, 0.32, f - h * 0.22);
	vec3 q = mix(col.rgb * 0.92, mix(col.rgb, vec3(1.0, 0.93, 0.62), 0.62), m); q = mix(q, vec3(1.0, 0.99, 0.92), c);
	float g = exp(-dot(vec2(p.x, p.y + 0.12), vec2(p.x, p.y + 0.12)) * 9.0) * 0.34; float ga = max(g - 0.03, 0.0) * smoothstep(0.5, 0.36, max(abs(p.x), abs(p.y)));
	a *= 0.97; ALBEDO = (q * a + col.rgb * ga * (1.0 - a)) * k; ALPHA = (a + ga * 0.25 * (1.0 - a)) * k;
}
