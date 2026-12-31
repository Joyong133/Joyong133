shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
uniform sampler2D map : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 centre = vec2(0.5);
uniform float turn = 0.0;
uniform float span = 0.12;               // half width in map units
uniform float view = 0.0;                // heading of the view cone relative to the top
uniform float alpha = 1.0;
uniform float night = 0.0;
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float r = length(p); float w = fwidth(r) + 0.001; float in_ = 1.0 - smoothstep(0.985 - w, 0.985, r);
	float c = cos(turn), s = sin(turn); vec2 q = vec2(c * p.x - s * p.y, s * p.x + c * p.y) * span + centre;
	vec3 m = texture(map, clamp(q, 0.002, 0.998)).rgb; m = mix(m, m * vec3(0.55, 0.62, 0.92), night * 0.6);
	m *= 1.0 - 0.35 * smoothstep(0.6, 1.0, r);
	float a = atan(p.x, -p.y) - view; a = abs(atan(sin(a), cos(a))); m += vec3(0.95, 0.97, 1.0) * (1.0 - smoothstep(0.50, 0.62, a)) * (1.0 - smoothstep(0.0, 0.85, r)) * 0.32;
	float k = smoothstep(0.90 - w, 0.90, r); m = mix(m, vec3(0.98, 0.95, 0.86), k); float k2 = smoothstep(0.935 - w, 0.935, r); m = mix(m, vec3(0.10, 0.14, 0.24), k2 * 0.85);
	ALBEDO = m * in_ * alpha; ALPHA = in_ * alpha;
}
