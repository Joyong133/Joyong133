shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// A thread of wind between two places. UV.x 0 at the hand .. 1 far away, UV.y across
uniform vec3 from;
uniform vec3 to;
uniform vec4 col : source_color = vec4(0.85, 0.95, 1.0, 1.0);
uniform float k = 1.0;                  // how much of it has come, from the far end
uniform float wide = 0.05;
uniform float sway = 1.0;
uniform float sag = 0.0;
uniform float seed = 0.0;
uniform float pulse = -1.0;             // where a word travels along it, 1 far .. 0 here
varying vec2 uv;
vec3 at(float t) {
	// waves of silk: short ones near the hand, longer and longer ones out over the clouds, so that they never tangle before the eye
	float L = distance(from, to); float m = t * L; vec3 p = mix(from, to, t); vec3 d = normalize(to - from); vec3 s = normalize(vec3(d.z, 0.0001, -d.x)); float e = (1.0 - exp(-m * 0.5)) * (1.0 - smoothstep(0.80, 1.0, t)) * sway; float far = 1.0 + m * 0.065; float q = log(1.0 + m * 0.55);
	float a = sin(q * 4.1 - g_time * 1.5 + seed) * 0.26 + sin(q * 2.3 - g_time * 0.8 + seed * 2.3) * 0.34; float b = sin(q * 3.4 - g_time * 1.2 + seed * 1.7) * 0.16 + sin(q * 1.9 - g_time * 0.7 + seed) * 0.20;
	return p + s * a * e * far + vec3(0.0, b * e * far - sag * sin(3.14159 * clamp(t, 0.0, 1.0)), 0.0);
}
void vertex() {
	float t = UV.x * UV.x * UV.x; vec3 p = at(t); vec3 d = normalize(at(t + 0.01) - p); vec3 v = CAMERA_POSITION_WORLD - p; float far = length(v); vec3 s = normalize(cross(d, v / far));
	uv = vec2(t, UV.y * 2.0 - 1.0); p += s * uv.y * (wide + far * 0.0016) * 2.6; POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p, 1.0);
}
void fragment() {
	float y = abs(uv.y); float here = smoothstep(1.0 - k - 0.05, 1.0 - k + 0.02, uv.x) * smoothstep(1.0, 0.90, uv.x);
	float run = 0.62 + 0.38 * sin(uv.x * 60.0 + g_time * 9.0 + seed * 5.0); float line = smoothstep(0.34, 0.14, y); float glow = exp(-y * y * 7.0) * smoothstep(1.0, 0.6, y);
	float w = pulse < -0.5 ? 0.0 : exp(-pow((uv.x - pulse) * 16.0, 2.0)) * 2.2;
	vec3 c = mix(col.rgb, vec3(1.0), 0.55) * line * run + col.rgb * glow * (0.42 + w) + vec3(1.0) * line * w;
	ALBEDO = c * here * 0.85; ALPHA = line * here * 0.25;
}
