shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// The dragon pearl: light turning slowly inside a milky ball with a rainbow skin.
varying vec3 wn;
varying vec3 wp;

void vertex() {
	wn = normalize(mat3(MODEL_MATRIX) * NORMAL);
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 n = normalize(wn);
	vec3 v = normalize(CAMERA_POSITION_WORLD - wp);
	float f = 1.0 - max(dot(n, v), 0.0);
	float s = sin(n.y * 5.0 + g_time * 0.8 + sin(n.x * 4.0 + g_time * 0.5) * 1.4) * 0.5 + 0.5;
	vec3 hue = 0.5 + 0.5 * cos(6.2832 * (f * 0.9 + n.y * 0.25 + g_time * 0.05 + vec3(0.0, 0.33, 0.67)));
	vec3 col = mix(vec3(1.0, 0.80, 0.50), vec3(1.0, 0.95, 0.84), s);
	col = mix(col, vec3(0.90, 0.52, 0.30), smoothstep(0.10, 0.75, f) * 0.60);
	col += (hue - 0.5) * 0.34 * smoothstep(0.12, 0.8, f);
	col += smoothstep(0.90, 0.975, dot(normalize(v + normalize(vec3(-0.4, 0.8, 0.3))), n)) * vec3(0.9);
	col += smoothstep(0.74, 1.0, f) * vec3(1.0, 0.88, 0.55) * 0.60;
	ALBEDO = col;
}
