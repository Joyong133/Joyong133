shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// Flames all around the little sun, one sheet that turns to the viewer. The ball has a third of the sheet's half width
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec4 col = vec4(1.0, 0.60, 0.25, 1.0);
uniform float k = 1.0;
uniform float heat = 1.0;
uniform float star = 0.0;               // 1: nothing but a star is left
uniform float seed = 0.0;
varying vec2 q;
void vertex() {
	vec3 c = MODEL_MATRIX[3].xyz; float s = length(MODEL_MATRIX[0].xyz); vec3 v = CAMERA_POSITION_WORLD - c; v = normalize(v + vec3(0.0, 0.0001, 0.0)); vec3 r = normalize(cross(vec3(0.0, 1.0, 0.0), v)); vec3 u = cross(v, r);
	q = VERTEX.xy * 2.0; POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(c + (r * VERTEX.x + u * VERTEX.y) * s, 1.0);
}
void fragment() {
	float t = g_time; float r = length(q) * 3.0; float a = atan(q.y, q.x) * 0.159155; float l = min(length(q), 1.0); float edge = (1.0 - l * l) * smoothstep(1.0, 0.55, l);
	float n = textureLod(noise, vec2(a * 3.0 + seed, r * 0.16 - t * mix(0.12, 0.42, heat)), 1.0).r; float m = textureLod(noise, vec2(a * 5.0 - t * 0.05, r * 0.27 - t * mix(0.20, 0.80, heat)), 0.0).r;
	float reach = mix(0.42, 1.05, heat) * (1.0 + 0.55 * heat * q.y); float h = max(r - 0.94, 0.0) / reach; float f = 1.0 - h - (n * 1.05 + m * 0.55 - 0.42) * (0.35 + h * 0.9);
	float body = smoothstep(0.0, 0.10, f); float mid = smoothstep(0.26, 0.36, f); float core = smoothstep(0.52, 0.64, f);
	vec3 c = mix(col.rgb * vec3(1.0, 0.62, 0.42), col.rgb * vec3(1.0, 1.05, 1.0), mid); c = mix(c, vec3(1.0, 0.93, 0.66), core);
	float al = body * mix(0.50, 0.78, mid) * mix(0.75, 1.0, heat) * min(edge * 2.0, 1.0) * (1.0 - star);
	float halo = exp(-max(r - 1.0, 0.0) * 1.25) * 0.62 * edge; float ray = (exp(-abs(q.x) * 46.0) * exp(-abs(q.y) * 3.4) + exp(-abs(q.y) * 46.0) * exp(-abs(q.x) * 3.4)) * edge * star;
	vec3 gl = mix(col.rgb, vec3(1.0, 0.96, 0.84), 0.35 + 0.5 * star) * halo * mix(0.8, 1.15, heat) + vec3(1.0, 0.97, 0.88) * (ray + exp(-dot(q, q) * 150.0) * 1.6 * star);
	ALBEDO = (c * al + gl * (1.0 - al * 0.8)) * k; ALPHA = al * k;
}
