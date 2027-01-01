shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// Grass tufts, silver plumes and flowers. Placement, colour and light come from the ground maps, so the blades melt into the hill.
uniform sampler2D t_h : filter_linear;
uniform sampler2D t_mask : filter_linear_mipmap;   // grass, silver, flowers, light
uniform sampler2D t_col : source_color, filter_linear_mipmap;
uniform float kind = 0.0;          // 0 grass, 1 silver plume, 2 flowers
uniform float reach = 30.0;
uniform float inner = 0.0;
global uniform vec4 g_hero;        // xyz, w = push radius
varying vec3 c;
varying float fog_k;
varying vec3 wp;

void vertex() {
	vec3 o = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec2 uv = o.xz / 640.0 + 0.5;
	vec4 m = textureLod(t_mask, uv, 0.0);
	float dens = kind < 0.5 ? m.r * (1.0 - 0.72 * m.g) : (kind < 1.5 ? m.r * m.g : m.b);
	float dist = distance(o.xz, CAMERA_POSITION_WORLD.xz);
	float keep = step(INSTANCE_CUSTOM.x, dens * 1.04 - 0.02) * smoothstep(reach, reach * 0.82, dist) * (inner > 0.0 ? smoothstep(inner * 0.72, inner, dist) : 1.0);
	vec3 v = mat3(MODEL_MATRIX) * VERTEX * keep * mix(0.72, 1.0, dens);
	float t = UV.y;
	float g = g_time * 1.6 + dot(o.xz, vec2(0.16, 0.11));
	float gust = sin(g * 0.45 + o.x * 0.02) * 0.5 + 0.5;
	vec2 sway = vec2(sin(g) + 0.5 * sin(g * 2.3 + INSTANCE_CUSTOM.y * 6.0), 0.6 * cos(g * 0.9)) * (0.05 + 0.10 * gust) * t * t * (kind > 0.5 && kind < 1.5 ? 2.6 : 1.0);
	vec2 away = o.xz - g_hero.xz;
	float push = (1.0 - smoothstep(0.0, g_hero.w, length(away))) * step(abs(o.y - g_hero.y), 1000.0);
	sway += normalize(away + vec2(0.001)) * push * 0.42 * t;
	v.xz += sway;
	v.y *= 1.0 - push * (g_hero.w > 2.0 ? 0.92 : 0.45 * t);
	float h = textureLod(t_h, uv * (512.0 / 513.0) + 0.5 / 513.0, 0.0).r;
	wp = vec3(o.x, h - 0.03, o.z) + v;
	vec3 base = textureLod(t_col, uv, 1.0).rgb;
	float lit = m.a;
	vec3 a;
	if (kind < 0.5) {
		float roll = smoothstep(0.35, 1.0, sin(g * 0.45 + o.x * 0.02 + 0.6)) * 0.10;          // light runs over the meadow with the wind
		a = base * (mix(0.93, 1.10, t) + (INSTANCE_CUSTOM.z - 0.42) * 0.16 * t + roll * t) + vec3(0.030, 0.034, 0.004) * t;
	}
	else if (kind < 1.5) a = mix(base * 0.85, COLOR.rgb, clamp(t * 1.6 - 0.2, 0.0, 1.0));
	else a = mix(base * 0.8, COLOR.rgb, COLOR.a) ;
	vec3 as = mix(a, a * a * 1.5, 0.30);
	c = mix(as * (g_shade_col.rgb + g_amb_col.rgb * 0.55), a * g_sun_col.rgb * mix(1.0, 1.08, t), smoothstep(0.30, 0.70, lit));
	c += a * fx_light(wp, vec3(0.0, 1.0, 0.0)) * 1.4;
	c = toon_fog(c, wp, CAMERA_POSITION_WORLD);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
	if (keep < 0.02) POSITION = vec4(2.0, 2.0, 2.0, 1.0);
}

void fragment() {
	ALBEDO = c;
}
