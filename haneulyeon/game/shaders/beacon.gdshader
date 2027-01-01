shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_add, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// Glow in the air over a great fire, seen over the whole land
uniform vec3 col : source_color = vec3(1.0, 0.42, 0.14);
uniform float k = 1.0;
varying vec2 q;
varying float near;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float s = length(MODEL_MATRIX[0].xyz); vec3 v = CAMERA_POSITION_WORLD - o; float d = length(v); v /= d; near = smoothstep(40.0, 110.0, d);
	q = UV * 2.0 - 1.0; vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), v)); vec3 up = cross(v, side); POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(o + (side * q.x + up * q.y) * s, 1.0);
}
void fragment() { float r = min(length(q), 1.0); float e = 1.0 - r; ALBEDO = col * k * near * e * e * mix(0.34, 0.80, g_night) * (0.94 + 0.06 * sin(g_time * 5.3) * sin(g_time * 2.1)); }
