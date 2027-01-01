shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_add, shadows_disabled, fog_disabled;
#include "res://shaders/common.gdshaderinc"
// Light in the north wind: long curtains that hang over the mountain, fold and let their rays run along them. UV.x along the curtain, UV.y 0 hem .. 1 top, UV2.x which one. They stand still at the far plane like the stars.
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
global uniform float g_aurora;
varying vec2 uv;
varying float who;

void vertex() {
	float s = UV.x; float t = g_time; who = UV2.x; uv = UV; vec3 p = VERTEX;
	float a = who * 2.1;
	p.z += 0.75 * sin(s * 7.0 + t * 0.060 + a) + 0.34 * sin(s * 17.0 - t * 0.110 + a * 1.7) + 0.13 * sin(s * 41.0 + t * 0.19 + a);
	p.x += 0.40 * sin(s * 11.0 - t * 0.075 + a * 0.6);
	p.y += (0.22 * sin(s * 9.0 + t * 0.05 + a) + 0.10 * sin(s * 23.0 - t * 0.09)) * (1.0 - 0.5 * UV.y);
	p.y += UV.y * 0.55 * sin(s * 5.0 - t * 0.043 + a * 2.0);
	vec4 q = PROJECTION_MATRIX * vec4(mat3(VIEW_MATRIX) * (p * 20.0), 1.0);
	q.z = -q.w * 0.999995; POSITION = q;
}

void fragment() {
	float s = uv.x; float y = uv.y; float t = g_time; float a = who * 0.37;
	float ray = texture(noise, vec2(s * 2.6 + a + t * 0.0030, y * 0.030 + a)).r * 0.55 + texture(noise, vec2(s * 7.5 - t * 0.0070, 0.5 + a + y * 0.045)).a * 0.45;          // rays stand upright, long ones and fine ones
	ray = smoothstep(0.34, 0.72, ray);
	float part = smoothstep(0.34, 0.60, texture(noise, vec2(s * 0.85 - t * 0.0021, 0.13 + a)).r);                 // now here, now there
	float hem = smoothstep(0.0, 0.045, y);
	float tall = mix(0.35, 1.0, ray);
	float body = exp(-y / (0.30 * tall)) * hem;
	float edge = exp(-abs(y - 0.035) * 34.0) * 0.55;
	float top = exp(-pow((y - 0.44 * tall - 0.06) * 3.8, 2.0)) * 0.50;
	vec3 green = vec3(0.20, 1.0, 0.56); vec3 blue = vec3(0.16, 0.62, 0.98); vec3 pink = vec3(0.70, 0.30, 0.98);
	vec3 c = mix(green, blue, smoothstep(0.05, 0.42, y)) * body * (0.35 + 0.85 * ray) + mix(blue, pink, 0.75) * top * (0.25 + 0.9 * ray) + mix(green, vec3(0.86, 1.0, 0.78), 0.6) * edge * (0.3 + 0.9 * ray);
	float ends = smoothstep(0.0, 0.16, s) * smoothstep(1.0, 0.84, s);
	ALBEDO = c * part * ends * g_aurora * (who > 1.5 ? 0.45 : (who > 0.5 ? 0.72 : 1.0));
}
