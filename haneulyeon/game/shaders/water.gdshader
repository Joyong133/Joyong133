shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
uniform sampler2D t_h : filter_linear;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable;
uniform vec4 shallow : source_color = vec4(0.36, 0.80, 0.78, 1.0);
uniform vec4 deep : source_color = vec4(0.07, 0.34, 0.58, 1.0);
uniform float lip = 0.70;             // how deep the foam of the shore reaches
uniform float mirror = 0.0;           // still water shows more of the sky
uniform vec3 bowl = vec3(0.0);        // and the walls round it: middle of the crater, radius of its crest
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
	float h = texture(t_h, (wp.xz / 640.0 + 0.5) * (512.0 / 513.0) + 0.5 / 513.0).r;
	float d = max(wp.y - h, 0.0);
	float t = g_time;
	vec2 f = fl * t;
	vec2 p = wp.xz;
	vec3 v = CAMERA_POSITION_WORLD - wp;
	float dist = length(v); v /= dist;
	float calm = clamp(1.0 - dist / 150.0, 0.16, 1.0);              // far away the ripples melt together
	vec4 n1 = texture(noise, p * 0.052 + vec2(t * 0.008, t * 0.005) - f * 0.052);
	vec4 n2 = texture(noise, p * 0.115 - vec2(t * 0.011, -t * 0.007) - f * 0.115);
	vec2 rip = (vec2(n1.r + n2.r, n1.a + n2.r * 0.5) - vec2(1.0, 0.75)) * calm * (1.0 - 0.72 * step(0.1, mirror));
	vec3 n = normalize(vec3(rip.x * 0.30, 1.0, rip.y * 0.30));
	float light = mix(1.0, 0.36, g_night);
	// clear at the shore, turquoise, then the blue of the deep
	float k = 1.0 - exp(-d * 0.55);
	vec3 col = mix(shallow.rgb, mix(mix(shallow.rgb, deep.rgb, 0.52) * vec3(0.92, 1.10, 1.04), deep.rgb, smoothstep(0.45, 1.0, k)), smoothstep(0.0, 0.6, k)) * light;
	// light nets on the bottom, two layers sliding over each other
	float l1 = texture(noise, p * 0.085 + rip * 0.10 - f * 0.085 + vec2(t * 0.006, 0.0)).g;
	float l2 = texture(noise, p * 0.061 - rip * 0.08 - f * 0.061 - vec2(0.0, t * 0.007)).g;
	float net = min(l1 + 0.18, l2 + 0.18) * 1.9;
	col += vec3(0.36, 0.46, 0.40) * smoothstep(0.22, 0.95, net) * exp(-d * 0.50) * light * g_sun_col.rgb * (1.0 - 0.8 * step(0.1, mirror));
	// sky and clouds in the mirror
	float fr = pow(1.0 - max(dot(n, v), 0.0), 3.4);
	vec3 r = reflect(-v, n); r.y = abs(r.y);
	vec3 sky = mix(g_sky_mid.rgb, g_sky_top.rgb, smoothstep(0.0, 0.7, r.y));
	float az = atan(r.x, -r.z) / 6.2831853;
	vec4 cl = textureLod(clouds, vec2(az, 1.0 - clamp((asin(clamp(r.y, 0.0, 1.0)) * 57.3 + 6.0) / 72.0, 0.0, 1.0)), 3.2);
	sky = mix(sky, mix(g_sky_mid.rgb * 0.94, g_sun_col.rgb, 0.35 + 0.65 * cl.r), smoothstep(0.15, 0.9, cl.a) * 0.62);
	if (bowl.z > 0.0) {          // the crest stands on its head in the lake
		vec2 o = wp.xz - bowl.xy; vec2 q = normalize(r.xz + vec2(1e-5)); float b = dot(o, q); float s = -b + sqrt(max(b * b - dot(o, o) + bowl.z * bowl.z, 0.0));
		float y = wp.y + s * r.y / max(length(r.xz), 1e-3); float top = textureLod(t_h, ((wp.xz + q * s) / 640.0 + 0.5) * (512.0 / 513.0) + 0.5 / 513.0, 0.0).r;
		float band = textureLod(noise, vec2(az * 9.0, y * 0.045), 1.0).r + 0.5 * textureLod(noise, vec2(az * 31.0, y * 0.16), 1.0).a;
		vec3 rock = mix(vec3(0.05, 0.19, 0.25), vec3(0.17, 0.33, 0.36), smoothstep(0.42, 1.05, band)) * mix(0.85, 1.25, clamp((y - wp.y) / 30.0, 0.0, 1.0));          // seen through so much blue
		sky = mix(sky, rock * light * mix(vec3(1.0), g_sun_col.rgb, 0.5), smoothstep(0.9, -0.9, y - mix(wp.y, top, 0.74)) * 0.90);
	}
	col = mix(col, sky, clamp(fr * 1.05 + 0.05 + mirror, 0.0, 0.88));
	// the path of the sun, broken into little stars
	float path = pow(max(dot(normalize(vec3(r.x, r.y * 0.8, r.z)), g_sun_dir), 0.0), 26.0);
	float star = n2.a * n1.r + n1.b * n2.r;
	col += g_sun_col.rgb * smoothstep(0.62, 0.80, star * (0.62 + 0.62 * path)) * (0.15 + path) * calm * light;
	// foam: a soft lip at the shore and lines that wander outwards
	float edge = 1.0 - clamp(d / lip, 0.0, 1.0);
	float wave = 0.5 + 0.5 * sin(d * 13.0 - t * 1.25 + n1.a * 5.0);
	float fm = smoothstep(0.55, 0.66, edge * 0.80 + n2.b * 0.34) * step(0.001, edge);
	fm = max(fm, smoothstep(0.80, 0.92, wave) * smoothstep(0.42, 0.56, n2.b * 0.6 + edge * 0.55) * edge * 0.85);
	// rings around whoever wades or swims
	float hd = length(wp.xz - g_hero.xz); float up = step(abs(wp.y - g_hero.y - 0.7), 0.75);
	float wob = n2.r * 0.35 + 0.05 * sin(atan(wp.x - g_hero.x, wp.z - g_hero.z) * 5.0 + t * 2.0);
	fm = max(fm, up * (smoothstep(0.10, 0.02, abs(hd - 0.52 - wob * 0.5)) + 0.65 * smoothstep(0.07, 0.01, abs(hd - 0.95 - 0.12 * sin(t * 1.7) - wob * 0.6)) * smoothstep(0.35, 0.6, n1.b + 0.15)));
	float strm = length(fl);
	fm = max(fm, smoothstep(0.62, 0.74, n1.b * 0.6 + n2.b * 0.5) * clamp(strm - 0.4, 0.0, 1.0) * 0.8);
	col = mix(col, vec3(0.96, 1.0, 1.0) * mix(1.0, 0.45, g_night), fm * 0.88);
	col += col * fx_light(wp, n);
	ALBEDO = toon_fog(col, wp, CAMERA_POSITION_WORLD);
	ALPHA = clamp(0.30 + d * 0.60 + fr * 0.5 + fm + mirror, 0.0, 0.97) * smoothstep(0.0, 0.06, d);
}
