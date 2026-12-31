shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
// rounded panel with a double frame, or (kind 1) a soft ribbon that fades at both ends, or (kind 2) a pill
uniform vec2 size = vec2(1.0, 0.3);      // metres
uniform float radius = 0.02;
uniform vec4 top = vec4(0.07, 0.10, 0.18, 0.86);
uniform vec4 bottom = vec4(0.05, 0.07, 0.13, 0.86);
uniform vec4 line = vec4(0.91, 0.77, 0.46, 0.9);
uniform float width = 0.0016;
uniform int kind = 0;
uniform float alpha = 1.0;
uniform float glow = 0.0;
float box(vec2 p, vec2 b, float r) { vec2 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
void fragment() {
	vec2 p = (UV - 0.5) * size; float w = fwidth(p.x) * 0.8 + fwidth(p.y) * 0.4;
	vec4 g = mix(top, bottom, UV.y); vec4 c;
	if (kind == 1) {
		float x = abs(UV.x - 0.5) * 2.0; float k = 1.0 - smoothstep(0.30, 1.0, x); float y = smoothstep(0.0, 0.10, UV.y) * (1.0 - smoothstep(0.80, 1.0, UV.y));
		float a = g.a * k * y; c = vec4(g.rgb * a, a);
		float l = (1.0 - smoothstep(width - w, width + w, abs(p.y + size.y * 0.5 - size.y * 0.05))) * k * k * line.a; c = mix(c, vec4(line.rgb, 1.0), l);
	} else {
		float d = box(p, size * 0.5 - 0.002, radius); float in_ = 1.0 - smoothstep(-w, w, d);
		c = vec4(g.rgb, 1.0) * g.a * in_;
		float l = (1.0 - smoothstep(width - w, width + w, abs(d + width))) * line.a;
		if (kind == 0) l = max(l, (1.0 - smoothstep(width * 0.5 - w, width * 0.5 + w, abs(d + radius * 0.42))) * line.a * 0.40);
		c = mix(c, vec4(line.rgb, 1.0), l * in_);
		c.rgb += line.rgb * glow * in_ * (0.25 + 0.35 * (1.0 - UV.y));
	}
	ALBEDO = c.rgb * alpha; ALPHA = c.a * alpha;
}
