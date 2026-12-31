shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, blend_add;
#include "res://shaders/common.gdshaderinc"
// Beams of light through gaps in the leaves. One instance = foot of the beam (origin) with its length and width as scale; the quad turns around the direction of the light.
uniform float k = 1.0;
varying vec2 q;
varying flat float s;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float len = length(MODEL_MATRIX[1].xyz); float wd = length(MODEL_MATRIX[0].xyz);
	q = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y); vec3 a = g_sun_dir; vec3 v = CAMERA_POSITION_WORLD - (o + a * len * 0.4); float d = length(v);
	vec3 side = normalize(cross(a, v)); vec3 w = o + a * len * q.y + side * q.x * wd * (1.0 - 0.35 * q.y);
	s = (0.65 + 0.35 * sin(g_time * 0.5 + INSTANCE_CUSTOM.x * 40.0)) * smoothstep(3.0, 9.0, d) * smoothstep(75.0, 45.0, d);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
	if (s * k < 0.01) POSITION = vec4(2.0, 2.0, 2.0, 1.0);
}
void fragment() {
	float x = 1.0 - q.x * q.x; float f = x * x * smoothstep(0.0, 0.18, q.y) * smoothstep(1.0, 0.45, q.y);
	f *= 0.75 + 0.25 * sin(q.x * 11.0 + s * 4.0);
	ALBEDO = g_sun_col.rgb * f * s * k * 0.17;
}
