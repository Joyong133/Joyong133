shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_add, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// tall soft column of light, seen from afar
uniform vec4 col = vec4(1.0, 0.8, 0.4, 1.0);
uniform float k = 1.0;
uniform float width = 1.2;
uniform float height = 90.0;
varying vec2 u;
varying float far;
void vertex() {
	vec3 o = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz; vec3 d = CAMERA_POSITION_WORLD - o; d.y = 0.0; far = length(d); d /= max(far, 0.01); vec3 r = vec3(d.z, 0.0, -d.x);
	u = vec2(VERTEX.x * 2.0, VERTEX.y + 0.5); float w = width * (1.0 + far * 0.012);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(o + r * u.x * w + vec3(0.0, u.y * height, 0.0), 1.0);
}
void fragment() {
	float x = abs(u.x); float a = pow(1.0 - x, 2.4) * 0.55 + pow(max(1.0 - x * 3.5, 0.0), 2.0) * 0.45; a *= pow(1.0 - u.y, 1.6) * smoothstep(0.0, 0.01, u.y);
	a *= 0.85 + 0.15 * sin(u.y * 60.0 - g_time * 3.0); a *= smoothstep(4.0, 16.0, far) * 0.75 + 0.12;
	ALBEDO = col.rgb * a * k * mix(0.55, 0.9, g_night); ALPHA = 1.0;
}
