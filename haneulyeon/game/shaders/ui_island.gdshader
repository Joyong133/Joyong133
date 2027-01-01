shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// The land as a small model on the table: kind 0 ground with its painted maps, 1 rock underneath, 2 water, 3 crowns of trees
uniform int kind = 0;
uniform sampler2D t_col : source_color, filter_linear_mipmap;
uniform sampler2D t_soil : source_color, filter_linear;
uniform sampler2D t_nrm : filter_linear_mipmap;
uniform sampler2D t_light : filter_linear_mipmap;
varying vec3 n0;
varying vec3 v0;
varying vec2 uv;
void vertex() { n0 = mat3(MODEL_MATRIX) * NORMAL; v0 = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; uv = VERTEX.xz / 640.0 + 0.5; }
void fragment() {
	vec3 a = COLOR.rgb; vec3 n; float sun = 1.0;
	if (kind == 0) {
		vec3 l = texture(t_light, uv).rgb; vec3 m = texture(t_nrm, uv).rgb; a = texture(t_col, uv).rgb; vec2 q = m.rg * 2.0 - 1.0; n = normalize(mat3(MODEL_MATRIX) * vec3(q.x, sqrt(max(1.0 - dot(q, q), 0.05)), q.y));
		a = mix(a, texture(t_soil, vec2(uv.x * 0.5, uv.y)).rgb, smoothstep(0.35, 0.65, l.b)); a = mix(a, texture(t_soil, vec2(uv.x * 0.5 + 0.5, uv.y)).rgb * 0.92, smoothstep(0.35, 0.65, m.b)); sun = smoothstep(0.3, 0.7, l.r); a *= mix(0.72, 1.0, l.g);
	} else n = normalize(n0);
	if (kind == 1) a = vec3(0.60, 0.55, 0.56) * (0.7 + 0.3 * n.y);
	if (kind == 2) { a = vec3(0.28, 0.62, 0.86); n = normalize(mat3(MODEL_MATRIX) * vec3(0.0, 1.0, 0.0)); }
	float ndl = dot(n, g_sun_dir); vec3 v = normalize(CAMERA_POSITION_WORLD - v0); float fr = pow(1.0 - max(dot(n, v), 0.0), 3.0);
	if (kind == 2) { ALBEDO = mix(a, vec3(0.75, 0.90, 1.0), 0.15 + 0.6 * fr); }
	else ALBEDO = mix(a * vec3(0.52, 0.54, 0.72), a * vec3(1.05, 1.02, 0.94), smoothstep(0.0, 0.35, ndl) * sun) + a * fr * 0.25;
}
