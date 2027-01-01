shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// Ground of a land. col = growth (grass, snow, sand); soil = left half bare earth, right half rock; nrm = normal xz + rock mask; light = sun, occlusion, bare earth.
// Growth, earth and rock meet along crisp edges that follow the brush strokes of the detail layers.
uniform sampler2D t_col : source_color, filter_linear_mipmap;
uniform sampler2D t_soil : source_color, filter_linear;
uniform sampler2D t_nrm : filter_linear_mipmap;
uniform sampler2D t_light : filter_linear_mipmap;
uniform sampler2DArray tex : source_color, filter_linear_mipmap, repeat_enable;
uniform vec3 layers = vec3(16.0, 17.0, 8.0);      // growth, earth, rock
uniform vec2 beach = vec2(17.0, -1000.0);          // the bare ground below this height (y) shows another layer (x): sand at the sea
uniform vec2 strata = vec2(0.0, 0.2);               // layers on rock faces: strength, how many per metre
uniform sampler2D cracks : filter_linear_mipmap, repeat_enable;          // flat ice (ice_tex.py), only where there are walls of ice
uniform float glint = 0.0;                        // snow and sand sparkle
uniform float crisp = 1.5;                         // how clearly the growth layer shows close by
uniform float ledge = 0.0;                         // snow that lies on the layers of steep rock; walls of ice where the stone is blue
varying vec3 wp;
varying vec3 soil;
varying vec3 stone;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 uv = clamp(wp.xz / 640.0 + 0.5, 0.004, 0.996);
	soil = textureLod(t_soil, vec2(uv.x * 0.5, uv.y), 0.0).rgb;
	stone = textureLod(t_soil, vec2(uv.x * 0.5 + 0.5, uv.y), 0.0).rgb;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
}

void fragment() {
	vec2 uv = wp.xz / 640.0 + 0.5;
	vec4 nr = texture(t_nrm, uv);
	vec3 li = texture(t_light, uv).rgb;
	vec3 n; n.xz = nr.rg * 2.0 - 1.0; n.y = sqrt(max(1.0 - dot(n.xz, n.xz), 0.02));
	n = normalize(n);
	float dist = length(CAMERA_POSITION_WORLD - wp);
	float near = clamp(1.0 - dist / 90.0, 0.0, 1.0);
	vec3 a = texture(t_col, uv).rgb;
	float g = mix(texture(tex, vec3(wp.xz * 0.30, layers.x)).r, 0.5, smoothstep(0.68, 0.48, n.y));       // seen from above a steep face would be smeared: there the rock's own marks shape the growth
	float broad = texture(tex, vec3(wp.xz * 0.021, layers.x)).r;
	float ic = ledge > 0.0 ? smoothstep(0.0, 0.03, a.g - a.r - 0.5 * (a.b - a.r)) * smoothstep(0.84, 0.95, n.y) * (1.0 - smoothstep(0.1, 0.5, li.b)) : 0.0;          // a floor of old ice
	a *= mix(1.0, g * crisp + 1.0 - crisp * 0.5, near * (1.0 - ic * 0.9)) * (0.86 + broad * 0.28);
	if (ic > 0.01) {
		vec4 k = texture(cracks, wp.xz * 0.061);
		vec3 d = mix(a * vec3(0.66, 0.84, 0.90), vec3(0.66, 0.89, 0.96), clamp(k.g * 0.75 + k.b * 0.40 + k.a * 0.45, 0.0, 1.0)); d = mix(d, vec3(0.94, 0.985, 1.0), smoothstep(0.10, 0.50, k.r) * 0.9);
		a = mix(a, d, ic * smoothstep(0.0, 0.3, near));
	}
	float w = mix(0.30, 0.07, near);
	float bare = smoothstep(0.5 - w, 0.5 + w, li.b + (0.5 - g) * 0.85 * near);
	if (bare > 0.004) {
		bool sand = wp.y + g < beach.y;
		float s = texture(tex, vec3(wp.xz * 0.27, sand ? beach.x : layers.y)).r;
		vec3 e = soil * mix(1.0, sand ? s * 0.8 + 0.60 : s * 1.7 + 0.15, near) * (0.90 + broad * 0.20);
		e *= 1.0 - 0.22 * near * smoothstep(0.98, 0.55, bare);              // the turf stands a little higher than the way
		a = mix(a, e, bare);
	}
	float cool = ledge > 0.0 ? smoothstep(0.10, 0.42, a.b - a.r) : 0.0;
	if (nr.b > 0.02) {
		vec2 k = abs(n.xz); k = k * k; k /= max(k.x + k.y, 0.0001);
		float top = smoothstep(0.72, 0.88, n.y); float fine = near > 0.35 ? smoothstep(0.35, 0.85, near) : 0.0;      // fine: close by, the same chisel marks once more in small
		vec3 r = vec3(0.0); float lz = layers.z; float icy = 0.0; float lip = 0.0; vec3 stn = stone; float band = 0.0;
		if (ledge > 0.0) {
			stn = texture(t_soil, vec2(uv.x * 0.5 + 0.5, uv.y)).rgb;
			band = wp.y * strata.y + 0.75 * sin(wp.x * 0.061 + 1.7 * sin(wp.z * 0.043)) + 0.55 * sin(wp.z * 0.083 + 1.3 * sin(wp.x * 0.057)) + 0.16 * sin(wp.x * 0.33 + wp.z * 0.29);
			// curtains of ice hang over the stone: wide at a ledge, in tongues below it. where the picture is blue there is nothing but ice
			float mark = texture(tex, vec3(wp.zy * vec2(0.075, -0.075), 25.0)).g * k.x + texture(tex, vec3(wp.xy * vec2(0.075, -0.075), 25.0)).g * k.y;
			float c = sin(wp.x * 0.083 + 1.9 * sin(wp.z * 0.047)) * sin(wp.z * 0.091 + 1.7 * sin(wp.x * 0.053)) + 0.30 * sin(wp.x * 0.37 + 1.4 * sin(wp.z * 0.21)) * sin(wp.z * 0.41 + 1.3 * sin(wp.x * 0.19)) + 0.16 * sin((wp.x - wp.z) * 1.15 + 0.7 * sin(wp.y * 0.4));
			float f = 0.5 * c + 6.0 * (stn.b - stn.r - 0.232) + 0.35 * (fract(band) - 0.55) + 0.45 * (mark - 0.87);
			icy = smoothstep(-0.03, 0.05, f); lip = smoothstep(-0.11, -0.01, f) * smoothstep(0.13, 0.03, f);
			if (icy > 0.5) lz = 25.0;
		}
		if (top < 1.0) {
			r = texture(tex, vec3(wp.zy * vec2(0.125, -0.125), lz)).rgb * k.x + texture(tex, vec3(wp.xy * vec2(0.125, -0.125), lz)).rgb * k.y;
			if (fine > 0.0) r *= mix(vec3(1.0), 0.42 + 1.02 * (texture(tex, vec3(wp.zy * vec2(0.46, -0.46) + 0.37, layers.z)).rgb * k.x + texture(tex, vec3(wp.xy * vec2(0.46, -0.46) + 0.37, layers.z)).rgb * k.y), fine);
			if (ledge > 0.0) {         // a great wall shows great marks: the same strokes four times as large take over with distance
				vec3 m = texture(tex, vec3(wp.zy * vec2(0.029, -0.033) + 0.21, lz)).rgb * k.x + texture(tex, vec3(wp.xy * vec2(0.029, -0.033) + 0.21, lz)).rgb * k.y;
				r = mix(r * (0.62 + 0.80 * dot(m, vec3(0.34))), m, 0.72 * smoothstep(24.0, 120.0, dist));
			}
			if (strata.x > 0.0) {      // old flows lie on each other
				float q = ledge > 0.0 ? band : wp.y * strata.y + broad * 1.9; float i = floor(q); float b = q - i;
				vec3 tone = mix(ledge > 0.0 ? vec3(1.06, 1.0, 0.98) : vec3(1.16, 0.95, 0.84), vec3(0.84, 0.94, 1.06), fract(sin(i * 78.2) * 43.7)) * (0.72 + 0.56 * fract(sin(i * 12.99) * 437.58)) * mix(0.58, 1.0, smoothstep(0.0, 0.09, b) * smoothstep(1.0, 0.84, b));
				r *= mix(vec3(1.0), tone, strata.x * (1.0 - icy));
			}
			r *= 1.0 - top;
		}
		if (top > 0.0) {
			vec3 q = texture(tex, vec3(wp.xz * 0.11, lz)).rgb;
			if (fine > 0.0) q *= mix(vec3(1.0), 0.42 + 1.02 * texture(tex, vec3(wp.zx * 0.41 + 0.37, layers.z)).rgb, fine);
			r += q * top;
		}
		float h = dot(r, vec3(0.34)) - 0.50;
		float rk = smoothstep(0.5 - w * 1.4, 0.5 + w * 1.4, nr.b + (h * 1.3 + (0.5 - g) * 0.5) * mix(0.35, 1.0, near));
		if (ledge > 0.0) {             // snow on the step of every layer, torn open where the wind gets in
			float q = fract(band) + h * 0.85;
			float gap = 0.5 + 0.5 * sin(wp.x * 0.117 + wp.y * 0.21 + 1.6 * sin(wp.z * 0.071)) * sin(wp.z * 0.131 - wp.y * 0.13 + 1.9 * sin(wp.x * 0.053));
			rk *= 1.0 - ledge * (1.0 - icy * 0.7) * (1.0 - top) * smoothstep(0.50, 0.34, q + gap * 0.55) * smoothstep(0.02, 0.30, n.y + gap * 0.2 - 0.1);
		}
		stn = mix(stn, stn * 0.58 + 0.16, icy); stn = mix(stn, vec3(0.78, 0.86, 0.96), lip * 0.55); r = mix(r, vec3(dot(r, vec3(0.34)) * 0.5 + 0.36), lip * 0.6);
		a = mix(a, stn * mix(vec3(0.56), r * 1.32, mix(0.80, 1.0, near)) * (0.88 + broad * 0.24), rk); cool = mix(cool, max(icy, lip), rk);
	}
	float ndl = dot(n, g_sun_dir);
	float lit = smoothstep(0.02, 0.30, ndl) * smoothstep(0.34, 0.66, li.r);
	vec3 shade = g_shade_col.rgb * mix(0.82, 1.04, ndl * 0.5 + 0.5) + g_amb_col.rgb * (0.30 + 0.30 * n.y);
	vec3 as = mix(a, a * a * 1.5, 0.30) * mix(vec3(0.62, 0.60, 0.76), vec3(1.0), li.g);
	vec3 sun = g_sun_col.rgb;
	if (cool > 0.0) { sun = mix(sun, dot(sun, vec3(0.30, 0.50, 0.20)) * vec3(0.96, 1.0, 1.05), 0.85 * cool); as = mix(as, dot(as, vec3(0.30, 0.50, 0.20)) * vec3(0.80, 1.06, 1.10), 0.38 * cool); }      // ice stays blue in a yellow light, and does not turn to ink in the shade
	vec3 col = mix(as * shade, a * sun * mix(0.93, 1.07, smoothstep(0.2, 0.95, ndl)) * mix(0.86, 1.0, li.g), lit);
	if (glint > 0.0) {
		vec3 v = normalize(CAMERA_POSITION_WORLD - wp);
		vec2 c = floor(wp.xz * 9.0); vec2 r = fract(sin(vec2(dot(c, vec2(12.99, 78.23)), dot(c, vec2(39.35, 11.14)))) * 4375.85);          // one grain in every cell, a few of them turned to the eye
		float on = smoothstep(0.965, 1.0, fract(r.x + dot(v, vec3(2.1, 3.3, 1.7)))) * smoothstep(0.34, 0.0, length(fract(wp.xz * 9.0) - 0.25 - 0.5 * r));
		col += g_sun_col.rgb * glint * lit * on * smoothstep(0.55, 0.95, near) * (1.0 - bare) * (1.0 - smoothstep(0.1, 0.5, nr.b)) * 1.1;
	}
	col += a * fx_light(wp, n) * 1.5;
	ALBEDO = toon_fog(col, wp, CAMERA_POSITION_WORLD);
}
