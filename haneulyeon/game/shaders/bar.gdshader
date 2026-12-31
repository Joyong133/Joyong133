shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// health bar that always faces the viewer
uniform float k = 1.0;
uniform vec4 col : source_color = vec4(1.0, 0.3, 0.25, 1.0);
uniform vec4 mark : source_color = vec4(1.0);
uniform vec2 size = vec2(1.0, 0.09);
varying vec2 p;
void vertex() {
	vec4 v = VIEW_MATRIX * MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0); float s = clamp(-v.z / 7.0, 0.7, 2.6);
	p = VERTEX.xy * vec2(size.x + 0.30, 0.20); v.xy += p * s; POSITION = PROJECTION_MATRIX * v;
}
float box(vec2 q, vec2 b, float r) { vec2 d = abs(q) - b + r; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - r; }
void fragment() {
	vec2 q = p - vec2(0.06, 0.0); float aa = fwidth(p.x) * 1.2;
	float o = box(q, size * 0.5, size.y * 0.5); float x = (q.x + size.x * 0.5) / size.x;
	vec3 c = mix(vec3(0.05, 0.06, 0.10), col.rgb * (0.85 + 0.35 * smoothstep(-0.02, 0.04, q.y)), step(x, k) * smoothstep(-0.008, -0.008 - aa, o));
	float a = smoothstep(aa, 0.0, o) * 0.92;
	vec2 g = p + vec2(size.x * 0.5 - 0.02, 0.0); float d = abs(g.x) + abs(g.y); float m = smoothstep(0.085 + aa, 0.085, d);
	c = mix(c, mix(vec3(0.05, 0.06, 0.10), mark.rgb, smoothstep(0.066 + aa, 0.066, d)), m); a = max(a, m);
	ALBEDO = c; ALPHA = a;
}
