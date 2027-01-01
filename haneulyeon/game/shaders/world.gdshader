shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// Everything static: buildings, props, trees, rocks. UV2.x = texture layer (+.5 = glows), UV2.y = wind weight, or below zero how open the sky is above, COLOR = tint / 1.25, COLOR.a = baked sun visibility
uniform sampler2DArray tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float wind = 1.0;
uniform float cover = 0.0;       // snow on everything that faces an open sky
varying vec3 wn;
varying vec3 wp;
varying flat float layer;
varying float glow;
varying float open_sky;

void vertex() {
	layer = floor(UV2.x + 0.01);
	glow = step(0.25, UV2.x - layer);
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize(mat3(MODEL_MATRIX) * NORMAL);
	float g = g_time * 1.25 + dot(w.xz, vec2(0.10, 0.07));
	float gust = 0.55 + 0.45 * sin(g * 0.37 + w.x * 0.02);
	vec3 off = vec3(sin(g + w.y * 0.35) + 0.45 * sin(g * 2.7 + w.z * 1.3), 0.30 * sin(g * 2.1 + w.x * 1.7), 0.7 * cos(g * 0.83 + w.y * 0.3) + 0.35 * sin(g * 3.1 + w.x * 1.1));
	w += off * max(UV2.y, 0.0) * gust * 0.16 * wind;
	open_sky = max(-UV2.y, 0.0) * cover;
	wp = w;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}

void fragment() {
	vec3 t = texture(tex, vec3(UV, layer)).rgb;
	vec3 a = t * COLOR.rgb * 1.25;
	vec3 n = normalize(wn);
	float own = 0.0;
	if (cover > 0.0 && layer < 0.5) {              // heaped snow: a smooth white body gets the strokes of the snow on the ground
		own = smoothstep(0.84, 0.93, COLOR.r / max(COLOR.b, 0.01)) * smoothstep(0.97, 0.985, COLOR.b / max(COLOR.r, 0.01)) * step(0.3, COLOR.b);
		if (own > 0.0) { float w = 1.0 + 3.4 * (texture(tex, vec3(wp.xz * 0.30 + wp.y * vec2(0.23, -0.19), 24.0)).r - 0.542); a *= mix(vec3(1.0), pow(vec3(w), vec3(1.35, 1.05, 0.55)), own * smoothstep(60.0, 12.0, distance(CAMERA_POSITION_WORLD, wp))); }
	}
	if (open_sky > 0.05) {
		float q = texture(tex, vec3(wp.xz * 0.31 + wp.y * 0.07, 24.0)).r;
		float s = smoothstep(0.50, 0.64, n.y * open_sky * 0.92 + (dot(t, vec3(0.34)) - 0.55) * 0.22 + (q - 0.5) * 0.50);
		a = mix(a, vec3(0.93, 0.95, 1.0) * (0.80 + 0.36 * q) * mix(vec3(0.80, 0.84, 0.95), vec3(1.0), dot(COLOR.rgb, vec3(0.42)) + 0.25), s * (1.0 - glow) * (1.0 - own));
	}
	float ndl = dot(n, g_sun_dir);
	float lit = smoothstep(-0.06, 0.16, ndl) * smoothstep(0.25, 0.75, COLOR.a);
	float half_l = ndl * 0.5 + 0.5;
	vec3 shade = g_shade_col.rgb * mix(0.80, 1.06, half_l) + g_amb_col.rgb * (0.35 + 0.35 * n.y);
	vec3 as = mix(a, a * a * 1.3, 0.30);      // richer, not greyer, in the shade
	vec3 col = mix(as * shade, a * g_sun_col.rgb * mix(0.94, 1.08, smoothstep(0.2, 0.9, ndl)), lit);
	vec3 v = normalize(CAMERA_POSITION_WORLD - wp);
	float fr = 1.0 - max(dot(n, v), 0.0);
	col += a * smoothstep(0.55, 0.95, fr) * lit * 0.22 * g_sun_col.rgb;
	col += a * fx_light(wp, n) * 1.5;
	col = mix(col, a * mix(1.0, 1.55, g_night) + vec3(0.30, 0.17, 0.05) * g_night, glow * mix(0.25, 1.0, g_night));
	ALBEDO = toon_fog(col, wp, CAMERA_POSITION_WORLD);
}
