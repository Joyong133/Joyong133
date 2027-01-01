shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
// round map in a compass ring of lacquer, gold and mother-of-pearl
uniform sampler2D map : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 centre = vec2(0.5);
uniform float turn = 0.0;
uniform float span = 0.12;               // half width in map units
uniform float view = 0.0;                // heading of the view cone relative to the top
uniform float alpha = 1.0;
uniform float night = 0.0;
const float M = 0.845;                   // where the map ends
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float r = length(p); float w = fwidth(r) + 0.001; float in_ = 1.0 - smoothstep(0.985 - w, 0.985, r);
	float c = cos(turn), s = sin(turn); vec2 q = vec2(c * p.x - s * p.y, s * p.x + c * p.y) * span + centre;
	vec3 m = texture(map, clamp(q, 0.002, 0.998)).rgb; m = mix(m, m * vec3(0.55, 0.62, 0.92), night * 0.6); m *= 1.0 - 0.45 * smoothstep(0.55, M, r);
	float a = atan(p.x, -p.y) - view; a = abs(atan(sin(a), cos(a))); m += vec3(0.95, 0.97, 1.0) * (1.0 - smoothstep(0.50, 0.62, a)) * (1.0 - smoothstep(0.0, 0.80, r)) * 0.32;
	vec3 gold = vec3(0.94, 0.81, 0.54); vec3 lac = vec3(0.045, 0.065, 0.140) + vec3(0.05, 0.07, 0.13) * (0.5 - 0.5 * p.y);
	float band = smoothstep(M - w, M, r); m = mix(m, lac, band);
	float an = atan(p.x, -p.y) + turn; float u = an / 6.2831853;                          // turns with the land: north is the long mark
	float tk = abs(fract(u * 24.0 + 0.5) - 0.5) / 24.0 * 6.2831853 * r; m = mix(m, gold, (1.0 - smoothstep(0.004, 0.004 + w, tk)) * smoothstep(0.885, 0.890, r) * (1.0 - smoothstep(0.945, 0.950, r)) * 0.55);
	float l = max(1.0 - smoothstep(0.008, 0.008 + w, abs(r - M - 0.006)), 1.0 - smoothstep(0.011, 0.011 + w, abs(r - 0.972))); m = mix(m, gold * (0.92 + 0.22 * cos(an * 2.0 - turn * 2.0 + 0.8)), l);
	float f = fract(u * 4.0 + 0.5) - 0.5; vec2 k = vec2(f / 4.0 * 6.2831853 * 0.915, r - 0.915); float nn = 1.0 - step(0.125, abs(fract(u + 0.5) - 0.5)); float dd = abs(k.x) + abs(k.y) * mix(1.0, 0.72, nn); float sz = mix(0.040, 0.075, nn);
	m = mix(m, mix(gold, vec3(1.0, 0.96, 0.86), nn), 1.0 - smoothstep(sz - w, sz + w, dd)); m = mix(m, mix(lac, vec3(0.93, 0.33, 0.24), nn), 1.0 - smoothstep(sz * 0.55 - w, sz * 0.55 + w, dd));
	ALBEDO = m * in_ * alpha; ALPHA = in_ * alpha;
}
