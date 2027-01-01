shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// The sea of clouds far below the island: real heaps (cloudsea.py), raised by their own height. UV.x = the mip level that fits the distance between the points of the mesh
uniform sampler2D sea : filter_linear_mipmap, repeat_enable;        // light, height, how deep between the heaps, bright rims
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
global uniform vec4 g_cloud_a : source_color;
global uniform vec4 g_cloud_b : source_color;
const float TILE = 1100.0;
varying vec3 wp;
varying float broad;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 p = w.xz + vec2(g_time * 0.55, 0.0);
	broad = textureLod(noise, p * 0.00037 + 0.2, 2.0).a;              // wide swell, so that the tile does not show
	float k = smoothstep(2250.0, 1100.0, length(w.xz)); float m = (0.50 + 0.62 * broad) * k;
	w.y += (textureLod(sea, p / TILE, UV.x).g * 112.0 - 42.0) * m + (broad - 0.5) * 70.0 * k;
	wp = w;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}

void fragment() {
	vec2 p = wp.xz + vec2(g_time * 0.55, 0.0);
	vec3 d = wp - CAMERA_POSITION_WORLD; float dist = length(d); d /= dist;
	vec4 a = texture(sea, p / TILE);
	float l = a.r;
	float near = smoothstep(820.0, 160.0, dist);
	if (near > 0.0) { vec4 b = texture(sea, p / 263.0 + 0.31); l = clamp(l + (b.r - 0.56) * 0.40 * near * (1.0 - a.b * 0.6), 0.0, 1.0); }      // the same heaps once more in small
	vec2 q = wp.xz + g_sun_dir.xz / g_sun_dir.y * (18.0 - wp.y);         // the island throws its shadow on them
	float isle = smoothstep(276.0, 244.0, length(q) + (a.g - 0.4) * 46.0);
	l *= 1.0 - 0.72 * isle;
	vec3 lo = g_cloud_b.rgb; vec3 hi = g_cloud_a.rgb;
	vec3 col = mix(lo * 0.90, mix(lo, hi, 0.5) * 1.02, smoothstep(0.0, 0.5, l)); col = mix(col, hi, smoothstep(0.42, 1.0, l));
	col = mix(col, lo * vec3(0.80, 0.86, 0.97), a.b * 0.55 * (1.0 - 0.5 * broad));
	float s = pow(clamp(dot(d, g_sun_dir) * 0.5 + 0.5, 0.0, 1.0), 6.0);
	vec3 fog = mix(g_fog_col.rgb, g_fog_sun.rgb, s);
	col += hi * a.a * (0.07 + 0.25 * s) * (1.0 - isle);                     // thin rims let the light through
	ALBEDO = grade(mix(col, fog, max(smoothstep(300.0, 1750.0, dist), a.b * 0.22)));
}
