shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "res://shaders/common.gdshaderinc"
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
void fragment() {
	float n = texture(noise, vec2(UV.x * 1.6 - g_time * 2.6, UV.y * 0.6)).b; float e = abs(UV.y - 0.5) * 2.0;
	float a = smoothstep(1.0, 0.35, e + n * 0.35) * smoothstep(0.0, 0.05, UV.x); float hot = smoothstep(0.55, 0.05, e + n * 0.2);
	ALBEDO = mix(vec3(0.20, 0.52, 1.0), vec3(0.92, 0.98, 1.0), hot); ALBEDO *= a; ALPHA = a * 0.7;
}
