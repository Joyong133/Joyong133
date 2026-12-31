shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_back, shadows_disabled, fog_disabled;
#include "res://shaders/common.gdshaderinc"
// spirit dragon: a tube that swims along a rising helix. UV.x along the body (0 head), UV.y around
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec4 col : source_color = vec4(0.3, 0.85, 0.6, 1.0);
uniform float t = 0.0;
uniform float radius = 3.0;
uniform float height = 6.0;
uniform float girth = 0.30;
varying vec3 wn;
varying vec3 wp;
varying float s;
vec3 path(float u) {
	float a = u * 11.0; float r = radius * (0.30 + 0.75 * sin(clamp(u, 0.0, 1.0) * 2.4));
	return vec3(cos(a) * r, 0.3 + height * u * u * 1.1 + 0.25 * sin(u * 26.0), sin(a) * r);
}
void vertex() {
	s = t * 1.75 - UV.x * 0.62;
	vec3 p = path(s); vec3 d = normalize(path(s + 0.01) - p); vec3 x = normalize(cross(d, vec3(0.0, 1.0, 0.0))); vec3 y = cross(x, d);
	float w = girth * (smoothstep(0.0, 0.06, UV.x) * 0.45 + 0.55) * pow(1.0 - UV.x, 0.55);
	float a = UV.y * TAU; vec3 o = x * cos(a) + y * sin(a);
	float crest = pow(max(sin(a), 0.0), 9.0) * (0.55 + 0.45 * sin(UV.x * 190.0));
	VERTEX = p + o * w * (1.0 + crest * 0.9) * step(0.0, s);
	wn = o; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 v = normalize(CAMERA_POSITION_WORLD - wp); float fr = 1.0 - max(dot(normalize(wn), v), 0.0);
	vec2 q = vec2(UV.x * 60.0, UV.y * 9.0); q.x += 0.5 * mod(floor(q.y), 2.0); vec2 c = fract(q) - 0.5;
	float scale_ = smoothstep(0.30, 0.52, length(c * vec2(0.9, 1.0)));
	float n = texture(noise, vec2(UV.x * 5.0 - t * 3.0, UV.y)).b;
	float a = (0.24 + 0.55 * fr + scale_ * 0.35 + n * 0.25) * smoothstep(0.0, 0.05, s) * smoothstep(1.0, 0.82, t);
	a = clamp(a, 0.0, 1.0); ALBEDO = mix(col.rgb * 0.85, mix(col.rgb, vec3(1.0), 0.8), clamp(fr * fr * 0.8 + scale_ * 0.25, 0.0, 1.0)) * a; ALPHA = a * 0.75;
}
