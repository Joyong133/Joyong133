shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float width = 0.0016;
uniform float dissolve = 0.0;
uniform vec4 flash_col : source_color = vec4(1.0, 1.0, 1.0, 0.0);
varying vec3 wp;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float d = distance(w, CAMERA_POSITION_WORLD);
	// roughly constant on screen, thinner when very close so faces stay clean
	float k = clamp(d * 0.55, 0.35, 5.0);
	VERTEX += NORMAL * width * k * COLOR.g;
	wp = w;
	if (COLOR.g < 0.02) POSITION = vec4(2.0, 2.0, 2.0, 1.0);
}

void fragment() {
	if (dissolve > 0.0) {
		float d = fract(sin(dot(floor(wp * 42.0), vec3(12.9898, 78.233, 37.719))) * 43758.5453);
		if (d < dissolve) discard;
	}
	vec3 a = texture(albedo_tex, UV).rgb;
	vec3 col = a * a * 0.42 * mix(g_shade_col.rgb, g_sun_col.rgb, 0.35) + vec3(0.012, 0.006, 0.012);
	ALBEDO = mix(toon_fog(col, wp, CAMERA_POSITION_WORLD), flash_col.rgb, flash_col.a);
}
