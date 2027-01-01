shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// Hot breath of the ground: soft white billows on a cylinder wall that come in gusts. UV.x around, UV.y up in metres / 10, UV2.x 0 foot .. 1 top
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec4 col = vec4(0.97, 0.99, 1.0, 1.0);
uniform float k = 1.0;
uniform float gust = 1.0;          // 0 resting, 1 full
varying vec3 wp;
varying vec3 wn;
varying float up;
void vertex() {
	up = UV2.x; float y = VERTEX.y; vec3 p = VERTEX; p.xz *= 0.42 + 0.58 * smoothstep(0.0, 0.16, up) + 0.18 * up;       // narrow at the vent, wide above
	p.x += 0.35 * sin(y * 0.22 - g_time * 1.3); p.z += 0.30 * cos(y * 0.19 - g_time * 1.1);
	wp = (MODEL_MATRIX * vec4(p, 1.0)).xyz; wn = normalize(vec3(VERTEX.x, 0.0, VERTEX.z)); POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
}
void fragment() {
	float t = g_time; vec3 v = CAMERA_POSITION_WORLD - wp; float d = length(v); v /= d;
	float rim = abs(dot(wn, normalize(vec3(v.x, 0.0001, v.z))));                       // 0 at the outline of the column
	float a = texture(noise, vec2(UV.x * 1.0, UV.y * 0.21 - t * 0.155)).r;
	float b = texture(noise, vec2(UV.x * 2.0 + 0.37, UV.y * 0.36 - t * 0.25)).a;
	float puff = a * 0.62 + b * 0.38;
	float body = smoothstep(0.46, 0.60, puff + rim * 0.24 - 0.12);
	float soft = smoothstep(0.34, 0.62, puff + rim * 0.14 - 0.02) * 0.40;
	float edge = smoothstep(0.10, 0.78, rim + (puff - 0.52) * 1.9);            // the outline is billows, not the wall of a pipe
	float al = max(body * 0.84, soft) * edge * smoothstep(0.0, 0.22, rim) * smoothstep(0.0, 0.03, up) * (1.0 - smoothstep(0.38, 1.0, up + (0.5 - puff) * 0.7));
	al *= mix(0.42, 1.0, gust) * k * smoothstep(0.8, 3.4, d) * (1.0 - smoothstep(120.0, 190.0, d));
	float lit = smoothstep(0.44, 0.52, a + dot(wn, g_sun_dir) * 0.16);
	vec3 c = mix(mix(g_shade_col.rgb, vec3(0.90, 0.95, 1.0), 0.45), mix(vec3(1.0), g_sun_col.rgb, 0.40), lit) * col.rgb * mix(1.0, 0.42, g_night);
	ALBEDO = c * al; ALPHA = al;
}
