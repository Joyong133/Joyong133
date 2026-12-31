shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;
#include "res://shaders/common.gdshaderinc"
// rock painted with a brush: paper white, black ink strokes, gold on the lit crest
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
varying vec3 wn;
varying vec3 wp;
void vertex() { wn = normalize(mat3(MODEL_MATRIX) * NORMAL); wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 n = normalize(wn); vec3 v = normalize(CAMERA_POSITION_WORLD - wp);
	float l = smoothstep(-0.1, 0.15, dot(n, g_sun_dir));
	float ink = texture(noise, vec2(UV.x * 0.55, UV.y * 0.16)).b;
	float strokes = smoothstep(0.56, 0.34, ink + UV.y * 0.18 + l * 0.12);
	vec3 a = mix(vec3(0.95, 0.92, 0.84), vec3(0.14, 0.14, 0.19), clamp(strokes + (1.0 - l) * 0.35, 0.0, 1.0));
	a = mix(a, vec3(1.0, 0.80, 0.34), smoothstep(0.62, 0.95, UV.y) * 0.75);
	vec3 c = a * mix(g_shade_col.rgb, g_sun_col.rgb, l);
	c += pow(1.0 - max(dot(n, v), 0.0), 3.0) * vec3(1.0, 0.82, 0.42) * 0.7;
	ALBEDO = toon_fog(c, wp, CAMERA_POSITION_WORLD);
}
