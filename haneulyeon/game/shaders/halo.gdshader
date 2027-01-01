shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, blend_add;
#include "res://shaders/common.gdshaderinc"
// Soft light around lamps after dark: one sprite per lamp, colour per instance
uniform float day = 0.0;          // how much of it is seen by day
uniform float far = 120.0;        // gone at this distance
varying vec2 q;
varying flat vec3 c;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float s = length(MODEL_MATRIX[0].xyz); vec3 v = CAMERA_POSITION_WORLD - o; float d = length(v); v /= d;
	q = UV * 2.0 - 1.0; vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), v)); vec3 up = cross(v, side); float k = max(g_night, day);
	c = COLOR.rgb * k * (0.92 + 0.08 * sin(g_time * 7.0 + INSTANCE_CUSTOM.x * 50.0)) * smoothstep(far, far * 0.58, d);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(o + (side * q.x + up * q.y) * s + v * s * 0.22, 1.0);
	if (k < 0.02) POSITION = vec4(2.0, 2.0, 2.0, 1.0);
}
void fragment() { float r = min(length(q), 1.0); float e = 1.0 - r; ALBEDO = c * (e * e * 0.42 + exp(-r * r * 26.0) * 0.35); }
