shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// The frozen lake: cracks that go down into blue dark, snow blown over it, and the mountains standing on their heads in it. COLOR.r = how far from the shore
uniform sampler2D cracks : filter_linear_mipmap_anisotropic, repeat_enable;      // tools/worldgen/ice_tex.py: open cracks, the walls below them, old cracks and bubbles, frost
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D t_h : filter_linear;
uniform sampler2D t_col : source_color, filter_linear;
uniform sampler2D t_light : filter_linear_mipmap;
global uniform vec4 g_sky_mid : source_color;
global uniform vec4 g_sky_top : source_color;
global uniform float g_aurora;
varying vec3 wp;
varying float inner;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	inner = COLOR.r;
}

float hill(vec2 p) { return textureLod(t_h, (p / 640.0 + 0.5) * (512.0 / 513.0) + 0.5 / 513.0, 0.0).r; }

void fragment() {
	vec3 v = CAMERA_POSITION_WORLD - wp;
	float dist = length(v); v /= dist;
	vec2 p = wp.xz;
	float near = clamp(1.0 - dist / 130.0, 0.0, 1.0);
	float sun = smoothstep(0.34, 0.66, texture(t_light, p / 640.0 + 0.5).r);
	vec2 par = v.xz / max(v.y, 0.34);                                 // what lies deeper slides under what lies above
	vec4 k0 = texture(cracks, p * 0.046);
	float wall = texture(cracks, (p - par * 0.10) * 0.046).g;
	float old = texture(cracks, mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * (p - par * 0.42) * 0.071 + 0.37).b;
	vec4 m = texture(noise, (p - par * 0.7) * 0.0085);
	vec4 s1 = texture(noise, p * 0.0125 + 0.21);
	vec4 s2 = texture(noise, p * 0.049);
	float broad = mix(m.r, m.b, 0.5);
	vec3 a = mix(vec3(0.085, 0.300, 0.450), vec3(0.270, 0.560, 0.700), smoothstep(0.36, 0.68, broad));
	a = mix(a, vec3(0.44, 0.74, 0.86), old * 0.62);
	a = mix(a, vec3(0.52, 0.84, 0.93), wall * 0.78);
	a = mix(a, vec3(0.66, 0.84, 0.93), k0.a * 0.60);                     // frost
	a = mix(a, vec3(0.93, 0.98, 1.0), smoothstep(0.10, 0.55, k0.r) * mix(0.45, 0.92, near));
	// blown snow: long tongues across the wind, thick at the shore
	float tongue = texture(noise, vec2(p.x * 0.0062 + p.y * 0.0016, p.y * 0.034 - p.x * 0.009)).b;
	float q = mix(mix(s1.r, s1.b, 0.5), tongue, 0.55) + (s2.a - 0.5) * 0.20 + 0.20 * smoothstep(0.55, 0.0, inner);
	float snow = smoothstep(0.555, 0.60, q);
	float thin = smoothstep(0.455, 0.60, q) * 0.55;
	vec3 white = vec3(0.90, 0.94, 1.0) * (0.90 + 0.18 * s2.r);
	float cov = max(snow, thin);
	a = mix(a, white, cov);
	vec3 shade = g_shade_col.rgb * 0.98 + g_amb_col.rgb * 0.60;
	vec3 col = mix(mix(a, a * a * 1.5, 0.30) * shade, a * g_sun_col.rgb, sun);
	// the sky, and the land against it
	vec2 rough = (vec2(s2.r, s2.a) - 0.5) * 0.020;
	vec3 r = normalize(vec3(-v.x + rough.x, max(v.y, 0.012), -v.z + rough.y));
	vec3 sky = mix(g_sky_mid.rgb, g_sky_top.rgb, smoothstep(0.0, 0.7, r.y));
	float fr = 0.05 + 0.80 * pow(1.0 - v.y, 3.2);
	if (g_aurora > 0.01) {             // the light in the north wind stands on its head in the ice
		float az = atan(r.x, -r.z); float band = texture(noise, vec2(az * 0.42 + g_time * 0.010, 0.31)).r - 0.5;
		float y = r.y / max(length(r.xz), 1e-3) - 0.42 - band * 1.5;
		float ray = 0.45 + 0.75 * texture(noise, vec2(az * 1.9 - g_time * 0.021, 0.77)).a;
		sky += (vec3(0.16, 0.95, 0.60) * exp(-max(y, 0.0) * 4.2) + vec3(0.42, 0.30, 0.95) * exp(-abs(y - 0.42) * 4.0) * 0.55) * smoothstep(-0.10, 0.02, y) * ray * g_aurora * 0.95;
	}
	if (cov < 0.98 && fr > 0.08) {
		vec2 k = r.xz / max(length(r.xz), 1e-3); float up = r.y / max(length(r.xz), 1e-3);
		float s0 = 0.0; float d0 = -1.0; float hit = -99.0; float at = 0.0;
		for (int i = 1; i < 8; i++) {
			float s = 11.0 * float(i) + 3.7 * float(i * i);               // 15 .. 258 m
			float d = hill(p + k * s) - (wp.y + up * s);
			if (d > 0.0) { at = mix(s0, s, clamp(-d0 / max(d - d0, 1e-3), 0.0, 1.0)); hit = 1.0; break; }
			s0 = s; d0 = d;
		}
		if (hit > 0.0) {
			vec2 h = p + k * (at + 2.0); vec2 uh = h / 640.0 + 0.5;
			vec3 c = textureLod(t_col, uh, 1.0).rgb; float l = smoothstep(0.34, 0.66, textureLod(t_light, uh, 1.0).r);
			float steep = smoothstep(0.5, 1.5, abs(hill(h + k * 2.5) - hill(h - k * 2.5)) * 0.2);
			c = mix(c, vec3(0.50, 0.53, 0.62), steep * 0.75);
			c *= mix(g_shade_col.rgb + g_amb_col.rgb * 0.4, g_sun_col.rgb, l);
			sky = mix(c, g_fog_col.rgb, 1.0 - exp(-at * 0.0026)) * vec3(0.86, 0.94, 1.0);
		}
	}
	col = mix(col, sky, fr * (1.0 - 0.92 * cov) * (1.0 - 0.65 * max(k0.a, k0.r)));
	// the sun on polished ice, and sparks in the snow
	float g = max(dot(r, g_sun_dir), 0.0);
	col += g_sun_col.rgb * sun * (pow(g, 90.0) * 0.55 + pow(g, 14.0) * 0.10) * (1.0 - 0.9 * cov);
	col += g_sun_col.rgb * sun * near * cov * smoothstep(0.93, 1.0, fract(s2.g * 9.0 + s2.r * 13.0 + dot(v, vec3(3.1, 5.3, 2.7)))) * 0.30;
	col += a * fx_light(wp, vec3(0.0, 1.0, 0.0)) * 1.5;
	ALBEDO = toon_fog(col, wp, CAMERA_POSITION_WORLD);
}
