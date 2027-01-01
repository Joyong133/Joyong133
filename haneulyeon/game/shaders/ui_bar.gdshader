shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
// health bar: a slender blade in a gold setting with a diamond at each end; value, trailing loss, shield
uniform vec2 size = vec2(0.6, 0.034);    // the quad; the bar itself fills the middle
uniform float thick = 0.018;             // height of the bar
uniform float val = 1.0;
uniform float ghost = 1.0;
uniform float shield = 0.0;
uniform vec4 col = vec4(0.55, 0.85, 0.42, 1.0);
uniform float alpha = 1.0;
uniform float ticks = 0.0;
void fragment() {
	vec2 p = (UV - 0.5) * size; float t = thick * 0.5; float L = size.x * 0.5 - size.y * 0.5 - 0.004; float w = fwidth(p.x) * 0.7 + fwidth(p.y) * 0.7;
	float d = max(abs(p.y) - t, (abs(p.x) - L) * 0.75 + abs(p.y) * 0.75);              // pointed ends
	float in_ = 1.0 - smoothstep(-w, w, d); float core = 1.0 - smoothstep(-w, w, d + 0.0030);
	float x = (p.x + L) / (2.0 * L); float e = fwidth(x); float y = p.y / t;
	vec3 c = vec3(0.025, 0.036, 0.080); float a = in_ * 0.80;
	c = mix(c, vec3(1.0, 0.90, 0.72), core * (1.0 - smoothstep(ghost - e, ghost + e, x)));
	vec3 k = col.rgb * mix(0.80, 1.10, 0.5 - 0.5 * y) + 0.30 * (1.0 - smoothstep(0.0, 0.22, abs(y + 0.45))) + 0.35 * exp(-pow((x - val) * 60.0, 2.0)) * step(0.002, val);
	float f = core * (1.0 - smoothstep(val - e, val + e, x)); c = mix(c, k, f); a = mix(a, 1.0, max(f, core * step(x, ghost)));
	float sh = core * (1.0 - smoothstep(shield - e, shield + e, x)) * step(0.001, shield); c = mix(c, vec3(1.0, 0.92, 0.62), sh * (0.25 + 0.75 * step(y, -0.1))); a = max(a, sh * 0.9);
	if (ticks > 0.0) { float q = abs(fract(x * ticks) - 0.5); c = mix(c, vec3(0.03, 0.05, 0.09), core * smoothstep(0.5 - e * ticks * 1.2, 0.5, q) * 0.8); }
	float l = 1.0 - smoothstep(0.0009 - w * 0.6, 0.0009 + w * 0.6, abs(d + 0.0012)); c = mix(c, vec3(0.94, 0.81, 0.54), l * 0.95); a = max(a, l * 0.95);
	vec2 q = vec2(abs(p.x) - L - 0.003, p.y); float s = abs(q.x) + abs(q.y); float m = 1.0 - smoothstep(size.y * 0.42 - w, size.y * 0.42 + w, s); c = mix(c, vec3(0.94, 0.81, 0.54), m); a = max(a, m); m = 1.0 - smoothstep(size.y * 0.27 - w, size.y * 0.27 + w, s); c = mix(c, mix(vec3(0.03, 0.04, 0.09), col.rgb, 0.55), m); 
	ALBEDO = c * a * alpha; ALPHA = a * alpha;
}
