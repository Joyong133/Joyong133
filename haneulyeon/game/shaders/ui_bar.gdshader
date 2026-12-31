shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
// health bar: value, trailing loss, shield
uniform vec2 size = vec2(0.6, 0.02);
uniform float val = 1.0;
uniform float ghost = 1.0;
uniform float shield = 0.0;
uniform vec4 col = vec4(0.55, 0.85, 0.42, 1.0);
uniform float alpha = 1.0;
uniform float ticks = 0.0;
void fragment() {
	vec2 p = (UV - 0.5) * size; float r = size.y * 0.5; vec2 q = abs(p) - vec2(size.x * 0.5 - r, 0.0); float d = length(max(q, vec2(0.0))) - r; float w = fwidth(p.x) * 0.7 + fwidth(p.y) * 0.7;
	float in_ = 1.0 - smoothstep(-w, w, d); float core = 1.0 - smoothstep(-w, w, d + size.y * 0.16);
	vec3 c = vec3(0.03, 0.05, 0.09); float a = in_ * 0.72;
	float x = UV.x; float e = fwidth(x);
	c = mix(c, vec3(1.0, 0.93, 0.80), core * (1.0 - smoothstep(ghost - e, ghost + e, x)));
	vec3 k = col.rgb * mix(1.12, 0.86, UV.y) + 0.22 * (1.0 - smoothstep(0.0, 0.16, abs(UV.y - 0.30)));
	float f = core * (1.0 - smoothstep(val - e, val + e, x)); c = mix(c, k, f); a = mix(a, 1.0, max(f, core * step(x, ghost)));
	float sh = core * (1.0 - smoothstep(shield - e, shield + e, x)) * step(0.001, shield); c = mix(c, vec3(1.0, 0.90, 0.55), sh * (0.35 + 0.65 * step(UV.y, 0.42))); a = max(a, sh * 0.9);
	if (ticks > 0.0) { float t = abs(fract(x * ticks) - 0.5); c = mix(c, vec3(0.03, 0.05, 0.09), core * smoothstep(0.5 - e * ticks * 1.2, 0.5, t) * 0.8); }
	ALBEDO = c * a * alpha; ALPHA = a * alpha;
}
