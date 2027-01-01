shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// Waterfall sheet: UV = across, metres down. COLOR = opacity, flutter, no edge here
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float speed = 1.0;
varying vec3 wp;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w.xz += NORMAL.xz * 0.10 * sin(UV.y * 1.7 - g_time * 7.0 + UV.x * 5.0) * COLOR.g;
	wp = w;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}

void fragment() {
	float t = g_time * speed;
	float a = texture(noise, vec2(UV.x * 0.9, UV.y * 0.045 - t * 0.42)).a;
	float b = texture(noise, vec2(UV.x * 2.1 + 0.3, UV.y * 0.085 - t * 0.66)).b;
	float wide = COLOR.b * (texture(noise, vec2(wp.x + wp.z, wp.x - wp.z) * 0.006 + vec2(0.0, t * 0.02)).a - 0.5);       // broad bands: a long curtain is never the same twice
	float s = smoothstep(0.42, 0.62, a * 0.6 + b * 0.55 + wide * 0.5);
	vec3 col = mix(vec3(0.46, 0.78, 0.88), vec3(0.97, 1.0, 1.0), s) * mix(1.0, 0.42, g_night);
	float edge = max(smoothstep(0.0, 0.16, UV.x) * smoothstep(1.0, 0.84, UV.x), COLOR.b);       // blue: middle of a long curtain
	float al = mix(0.55, 0.98, s) * smoothstep(0.12, 0.42, edge + (b - 0.5) * 0.7);
	ALBEDO = toon_fog(col, wp, CAMERA_POSITION_WORLD);
	ALPHA = al * COLOR.r;
}
