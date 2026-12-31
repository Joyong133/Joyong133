shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, depth_test_disabled, blend_add;
#include "res://shaders/common.gdshaderinc"
// The glare of the sun over everything in front of it, in place of a bloom pass
uniform float k = 0.0;
varying vec2 q;
void vertex() { q = UV * 2.0 - 1.0; }
void fragment() {
	float r = length(q); float e = max(1.0 - r, 0.0);
	float g = e * e * e * 0.34 + exp(-r * r * 46.0) * 0.42;
	float a = atan(q.y, q.x); float ray = 0.5 + 0.5 * sin(a * 9.0 + sin(a * 4.0 + g_time * 0.05) * 2.0);
	g += e * e * ray * 0.05;
	ALBEDO = g_sun_col.rgb * g * k;
}
