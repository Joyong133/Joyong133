shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
// kind 0 a plate with stepped corners and a double gold line, 1 a band that fades at both ends between two hairlines with a diamond, 2 a pill, 3 a plate that fades to the right behind a gold stroke
uniform vec2 size = vec2(1.0, 0.3);      // metres
uniform float radius = 0.02;
uniform vec4 top = vec4(0.060, 0.088, 0.185, 0.90);
uniform vec4 bottom = vec4(0.030, 0.042, 0.095, 0.92);
uniform vec4 line = vec4(0.94, 0.81, 0.54, 0.9);
uniform float width = 0.0015;
uniform int kind = 0;
uniform float alpha = 1.0;
uniform float glow = 0.0;
float box(vec2 p, vec2 b, float r) { vec2 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
float dia(vec2 p, float s, float w) { return 1.0 - smoothstep(s - w, s + w, abs(p.x) + abs(p.y)); }
void fragment() {
	vec2 p = (UV - 0.5) * size; float w = fwidth(p.x) * 0.8 + fwidth(p.y) * 0.4;
	vec4 g = mix(top, bottom, UV.y); vec4 c = vec4(0.0); vec2 h = size * 0.5;
	if (kind == 1) {
		float x = abs(UV.x - 0.5) * 2.0; float k = 1.0 - smoothstep(0.25, 1.0, x); float y = smoothstep(0.02, 0.10, UV.y) * (1.0 - smoothstep(0.90, 0.98, UV.y));
		float a = g.a * k * y * 0.92; c = vec4(g.rgb * a, a);
		float e = h.y * 0.90; float l = (1.0 - smoothstep(width * 0.7 - w, width * 0.7 + w, abs(abs(p.y) - e))) * k * line.a * smoothstep(0.018, 0.026, abs(p.x)); c = mix(c, vec4(line.rgb, 1.0), l);
		vec2 q = vec2(p.x, abs(p.y) - e); l = max(dia(q, 0.0085, w), max(dia(q - vec2(0.022, 0.0), 0.0035, w), dia(q + vec2(0.022, 0.0), 0.0035, w))); c = mix(c, vec4(line.rgb, 1.0), l * line.a);
	} else if (kind == 3) {
		float k = 1.0 - smoothstep(0.35, 1.0, UV.x); float d = box(p, h - 0.001, radius); float in_ = 1.0 - smoothstep(-w, w, d); float a = g.a * k * in_; c = vec4(g.rgb * a, a);
		float l = (1.0 - smoothstep(width - w, width + w, abs(p.x + h.x - 0.004))) * line.a * in_ * smoothstep(0.0, 0.25, UV.y) * (1.0 - smoothstep(0.75, 1.0, UV.y)); c = mix(c, vec4(line.rgb, 1.0), l);
	} else {
		float n = kind == 0 ? min(radius * 0.55, 0.014) : 0.0;
		float d = kind == 0 ? min(box(p, h - vec2(0.002 + n, 0.002), 0.0), box(p, h - vec2(0.002, 0.002 + n), 0.0)) : box(p, h - 0.002, radius); float in_ = 1.0 - smoothstep(-w, w, d);
		float sheen = exp(-pow((UV.x * 1.2 + UV.y * 0.6 - 0.75) * 3.0, 2.0)); g.rgb += vec3(0.035, 0.050, 0.105) * sheen * step(0.1, g.a) * (1.0 - step(0.5, top.r));
		c = vec4(g.rgb, 1.0) * g.a * in_;
		float l = (1.0 - smoothstep(width - w, width + w, abs(d + width))) * line.a;
		if (kind == 0) { float d2 = box(p, h - 0.002 - n * 1.25 - 0.004, 0.0); l = max(l, (1.0 - smoothstep(width * 0.45 - w, width * 0.45 + w, abs(d2))) * line.a * 0.45); }
		c = mix(c, vec4(line.rgb, 1.0), l * in_);
		c.rgb += line.rgb * glow * in_ * (0.20 + 0.30 * (1.0 - UV.y));
	}
	ALBEDO = c.rgb * alpha; ALPHA = c.a * alpha;
}
