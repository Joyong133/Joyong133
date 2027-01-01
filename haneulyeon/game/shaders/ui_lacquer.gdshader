shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
// Black lacquer with mother-of-pearl: every piece of shell catches the light at its own angle, so the picture shimmers when the head moves
uniform sampler2D art : filter_linear_mipmap_anisotropic, repeat_disable;      // R shell, G which piece, B gold wire
uniform float alpha = 1.0;
uniform float body = 0.95;           // how dense the lacquer is
uniform float ends = 0.0;            // > 0: melts away at both ends
uniform float corner = 0.018;
uniform vec4 tint = vec4(0.10, 0.15, 0.30, 1.0);
varying vec3 vd;
void vertex() {
	mat3 m = mat3(MODEL_MATRIX); vec3 v = CAMERA_POSITION_WORLD - (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vd = vec3(dot(v, normalize(m[0])), dot(v, normalize(m[1])), dot(v, normalize(m[2])));
}
void fragment() {
	vec3 a = texture(art, UV).rgb; vec3 v = normalize(vd); float up = 1.0 - UV.y;
	vec3 c = mix(vec3(0.026, 0.036, 0.075), tint.rgb * 0.62, up * up * 0.75);
	float s = UV.x * 1.3 + UV.y * 0.55 - v.x * 1.5 - 0.85; float gl = exp(-s * s * 10.0);
	c += tint.rgb * gl * 0.42;
	float t = a.g * 0.85 + v.x * 1.5 + v.y * 1.1 + UV.x * 0.6;
	vec3 shell = vec3(0.79, 0.83, 0.86) + vec3(0.17, 0.14, 0.17) * cos(6.2831 * (t + vec3(0.0, 0.33, 0.67)));
	shell *= 0.74 + 0.42 * pow(abs(cos(3.1416 * (a.g * 2.0 + v.x * 2.2 + v.y))), 3.0);
	c = mix(c, shell, a.r);
	c = mix(c, vec3(0.93, 0.77, 0.47) * (0.84 + 0.40 * gl), a.b);
	float k = body; vec2 q = min(UV, 1.0 - UV);
	if (ends > 0.0) k *= smoothstep(0.0, ends, q.x);
	k = max(k, max(a.r, a.b) * smoothstep(0.0, 0.05, q.x + (1.0 - step(0.001, ends))));
	ALBEDO = c * k * alpha; ALPHA = k * alpha;
}
