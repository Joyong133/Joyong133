shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, blend_premul_alpha;
// The lotus tile under the companion on show, and the light that rises from it (kind 1)
uniform sampler2D art : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 tint = vec4(0.3, 0.84, 0.63, 1.0);
uniform int kind = 0;
uniform float clock = 0.0;
void fragment() {
	if (kind == 1) { float x = 1.0 - pow(abs(UV.x * 2.0 - 1.0), 2.0); float k = x * pow(UV.y, 2.6) * (0.30 + 0.05 * sin(clock * 1.3)); ALBEDO = tint.rgb * k; ALPHA = 0.0; }
	else {
		vec2 p = UV * 2.0 - 1.0; float r = length(p); vec3 a = texture(art, UV).rgb; float w = 0.5 + 0.5 * sin(r * 9.0 - clock * 1.6);
		float in_ = smoothstep(0.985, 0.965, r); vec3 c = vec3(0.030, 0.045, 0.095) + tint.rgb * a.g * (0.26 + 0.16 * w); c = mix(c, vec3(0.96, 0.82, 0.54) * (0.72 + 0.35 * w), a.r); c += tint.rgb * 0.45 * smoothstep(0.55, 0.0, r) * 0.5;
		float o = smoothstep(1.0, 0.95, r) * smoothstep(0.90, 0.97, r); ALBEDO = c * in_ * 0.96 + tint.rgb * o * 0.5; ALPHA = in_ * 0.96;
	}
}
