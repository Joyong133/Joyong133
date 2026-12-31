shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
// stamina: an arc like a bent bow
uniform float val = 1.0;
uniform float ghost = 1.0;
uniform vec4 col = vec4(1.0, 0.86, 0.36, 1.0);
uniform float alpha = 1.0;
void fragment() {
	vec2 p = UV * 2.0 - 1.0; p.x += 1.05; float r = length(p); float a = atan(-p.y, p.x); float w = fwidth(r) + 0.001;
	float t = a / 1.36 * 0.5 + 0.5; float in_ = (1.0 - smoothstep(0.085 - w, 0.085 + w, abs(r - 1.55))) * step(0.0, t) * step(t, 1.0);
	float core = (1.0 - smoothstep(0.055 - w, 0.055 + w, abs(r - 1.55))) * step(0.012, t) * step(t, 0.988);
	vec3 c = vec3(0.04, 0.06, 0.10); c = mix(c, vec3(0.95, 0.35, 0.25), core * step(t, ghost)); c = mix(c, col.rgb, core * step(t, val));
	float k = in_ * mix(0.55, 1.0, core * step(t, ghost)); ALBEDO = c * k * alpha; ALPHA = k * alpha;
}
