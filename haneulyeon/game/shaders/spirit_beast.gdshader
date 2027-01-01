shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_always, cull_back, shadows_disabled, fog_disabled;
#include "res://shaders/common.gdshaderinc"
// a beast made of light: a body of silver and moonlight, stripes of ink with burning edges; comes out of sparks and goes back to them
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec4 col : source_color = vec4(0.60, 0.70, 1.0, 1.0);      // its shaded side
uniform vec4 ink : source_color = vec4(0.07, 0.08, 0.24, 1.0);
uniform vec4 hot : source_color = vec4(1.0, 0.72, 0.24, 1.0);
uniform float life = 1.0;             // 0 nothing .. 1 whole
uniform float gain = 1.0;
varying vec3 wn;
varying vec3 wp;
void vertex() {
	wn = mat3(MODEL_MATRIX) * NORMAL; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX + NORMAL * 0.010, 1.0);
}
void fragment() {
	vec3 t = texture(albedo_tex, UV).rgb; vec3 n = normalize(wn); vec3 v = normalize(CAMERA_POSITION_WORLD - wp);
	float lum = dot(t, vec3(0.34, 0.50, 0.16)); float dark = smoothstep(0.46, 0.34, lum); float edge = smoothstep(0.66, 0.50, lum) * (1.0 - dark);
	float fr = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 2.6);
	float f = texture(noise, wp.xy * 0.33 + vec2(wp.z * 0.21, -g_time * 0.55)).r; float g = texture(noise, wp.zy * 0.9 + vec2(g_time * 0.35, -g_time * 0.9)).r;
	float er = (1.0 - life) * 1.25; float cut = smoothstep(er - 0.10, er + 0.02, f * 0.9 + 0.18); float burn = cut * (1.0 - smoothstep(er, er + 0.20, f * 0.9 + 0.18)) * step(0.01, er);
	float lit = smoothstep(-0.10, 0.06, dot(n, normalize(g_sun_dir + vec3(0.0, 0.6, 0.0))));
	vec3 c = mix(col.rgb * (0.86 + 0.3 * g), vec3(0.96, 0.98, 1.0), lit);
	c = mix(c, hot.rgb, edge); c = mix(c, ink.rgb + hot.rgb * 0.34 * smoothstep(0.50, 0.72, g), dark);
	c = mix(c, mix(vec3(1.0), hot.rgb, 0.45) * 1.05, fr * 0.85); c = mix(c, hot.rgb * 1.25, clamp(burn * 1.4, 0.0, 1.0));
	float a = clamp(0.90 + 0.10 * dark + fr * 0.1, 0.0, 1.0) * cut * gain;
	ALBEDO = c * a; ALPHA = a * 0.97;
}
