shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// The sea of clouds far below the island
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
global uniform vec4 g_cloud_a : source_color;
global uniform vec4 g_cloud_b : source_color;
varying vec3 wp;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 p = w.xz * 0.0011 + vec2(g_time * 0.0006, 0.0);
	float r = length(w.xz);
	w.y += (textureLod(noise, p, 1.0).r - 0.45) * 95.0 * smoothstep(1900.0, 700.0, r);
	wp = w;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}

void fragment() {
	vec2 p = wp.xz + vec2(g_time * 0.55, 0.0);
	vec2 e = vec2(0.012, 0.0);
	vec2 u1 = p * 0.0021; vec2 u2 = p * 0.0062 + 0.37;
	float a = texture(noise, u1).a; float b = texture(noise, u2).b;
	float a2 = texture(noise, u1 + g_sun_dir.xz * 0.016).a; float b2 = texture(noise, u2 + g_sun_dir.xz * 0.030).b;
	float hgt = a * 0.68 + b * 0.34;
	float l = (hgt - (a2 * 0.68 + b2 * 0.34)) * 5.2 + 0.46;
	l = 0.30 * smoothstep(0.10, 0.22, l) + 0.40 * smoothstep(0.40, 0.52, l) + 0.30 * smoothstep(0.66, 0.80, l);
	vec3 col = mix(g_cloud_b.rgb * mix(0.86, 1.0, hgt), g_cloud_a.rgb, l);
	vec3 d = wp - CAMERA_POSITION_WORLD;
	float dist = length(d);
	float s = pow(clamp(dot(d / dist, g_sun_dir) * 0.5 + 0.5, 0.0, 1.0), 6.0);
	ALBEDO = grade(mix(col, mix(g_fog_col.rgb, g_fog_sun.rgb, s), smoothstep(250.0, 1500.0, dist)));
}
