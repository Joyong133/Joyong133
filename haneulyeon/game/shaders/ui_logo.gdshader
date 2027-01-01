shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
uniform sampler2D tex : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float alpha = 1.0;
uniform float clock = 0.0;
void fragment() {
	vec4 t = texture(tex, UV); float s = UV.x * 1.5 + UV.y * 0.5 - (fract(clock * 0.16) * 4.0 - 1.0); float k = exp(-s * s * 60.0) * step(0.55, t.r);
	ALBEDO = (t.rgb + vec3(0.45, 0.42, 0.30) * k) * t.a * alpha; ALPHA = t.a * alpha;
}
