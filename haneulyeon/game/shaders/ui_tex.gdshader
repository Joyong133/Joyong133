shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
uniform sampler2D tex : filter_linear_mipmap, repeat_disable;
uniform float alpha = 1.0;
uniform bool straight = false;
void fragment() {
	vec4 t = texture(tex, UV); if (straight) t.rgb *= t.a;
	ALBEDO = t.rgb * alpha; ALPHA = t.a * alpha;
}
