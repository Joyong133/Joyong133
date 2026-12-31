shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
uniform sampler2D t_h : filter_linear;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable;
uniform vec4 shallow : source_color = vec4(0.36, 0.80, 0.78, 1.0);
uniform vec4 deep : source_color = vec4(0.07, 0.34, 0.58, 1.0);
global uniform vec4 g_sky_mid : source_color;
global uniform vec4 g_sky_top : source_color;
global uniform vec4 g_hero;
varying vec3 wp;
varying vec2 fl;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	fl = UV2;          // flow direction and speed (stream), zero on the lake
}

void fragment() {
	float h = texture(t_h, wp.xz / 640.0 + 0.5).r;
	float d = max(wp.y - h, 0.0);
	float t = g_time;
	vec2 f = fl * t;
	vec2 p = wp.xz;
	vec4 n1 = texture(noise, p * 0.052 + vec2(t * 0.008, t * 0.005) - f * 0.052);
	vec4 n2 = texture(noise, p * 0.115 - vec2(t * 0.011, -t * 0.007) - f * 0.115);
	vec2 rip = (vec2(n1.r + n2.r, n1.a + n2.r * 0.5 + n1.g * 0.02) - vec2(1.0, 0.75));
	vec3 n = normalize(vec3(rip.x * 0.34, 1.0, rip.y * 0.34));
	vec3 v = normalize(CAMERA_POSITION_WORLD - wp);
	float k = 1.0 - exp(-d * 0.62);
	vec3 col = mix(shallow.rgb, deep.rgb, k);
	float light = mix(1.0, 0.36, g_night);
	col *= light;
	float lines = texture(noise, p * 0.085 + rip * 0.09 - f * 0.085 + vec2(t * 0.006, 0.0)).g;
	col += vec3(0.30, 0.42, 0.40) * lines * exp(-d * 0.45) * 0.75 * light;
	float fr = pow(1.0 - max(dot(n, v), 0.0), 3.2);
	vec3 r = reflect(-v, n);
	vec3 sky = mix(g_sky_mid.rgb, g_sky_top.rgb, smoothstep(0.0, 0.7, r.y));
	float az = atan(r.x, -r.z) / 6.2831853;
	vec4 cl = textureLod(clouds, vec2(az, 1.0 - clamp((asin(clamp(r.y, 0.0, 1.0)) * 57.3 + 6.0) / 72.0, 0.0, 1.0)), 2.0);
	sky = mix(sky, mix(g_sky_mid.rgb * 0.9, g_sun_col.rgb, cl.r), cl.a * 0.8);
	col = mix(col, sky, clamp(fr * 1.15 + 0.06, 0.0, 0.92));
	float sp = pow(max(dot(r, g_sun_dir), 0.0), 220.0);
	col += g_sun_col.rgb * smoothstep(0.25, 0.6, sp) * 0.9 * light;
	float glint = step(0.80, n1.r * n2.a * 1.9) * step(0.5, n2.g);
	col += vec3(0.5) * glint * light;
	float edge = 1.0 - clamp(d / 0.55, 0.0, 1.0);
	float fm = smoothstep(0.50, 0.56, n2.b * 0.55 + edge * 0.62 + 0.10 * sin(d * 16.0 - t * 1.4)) * step(0.001, edge);
	// ring of foam around whoever wades or swims
	float hd = length(wp.xz - g_hero.xz); float up = step(abs(wp.y - g_hero.y - 0.7), 0.75);
	float wob = n2.r * 0.35 + 0.05 * sin(atan(wp.x - g_hero.x, wp.z - g_hero.z) * 5.0 + t * 2.0);
	fm = max(fm, up * (smoothstep(0.10, 0.02, abs(hd - 0.52 - wob * 0.5)) + 0.65 * smoothstep(0.07, 0.01, abs(hd - 0.95 - 0.12 * sin(t * 1.7) - wob * 0.6)) * smoothstep(0.35, 0.6, n1.b + 0.15)));
	float strm = length(fl);
	fm = max(fm, smoothstep(0.66, 0.74, n1.b * 0.6 + n2.b * 0.5) * clamp(strm - 0.4, 0.0, 1.0) * 0.8);
	col = mix(col, vec3(0.96, 1.0, 1.0) * mix(1.0, 0.45, g_night), fm * 0.9);
	col += col * fx_light(wp, n);
	ALBEDO = toon_fog(col, wp, CAMERA_POSITION_WORLD);
	ALPHA = clamp(0.42 + d * 0.55 + fr * 0.4 + fm, 0.0, 0.96) * smoothstep(0.0, 0.05, d);
}
