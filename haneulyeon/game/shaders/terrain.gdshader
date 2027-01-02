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
uniform float snow = 0.0;                         // the growth is snow: its strokes go blue, not grey
uniform float ledge = 0.0;                         // growth (turf, snow) that lies on the layers of steep rock
uniform float frozen = 0.0;                        // floors of old ice, walls of ice where the stone is blue
varying vec3 wp;

// Inside a branch the hardware does not know how fine a picture has to be (its neighbours may not be there): specks along every edge. So the level is worked out once, by hand:
// mip(s) = level of a picture of 1024 points repeated s times per metre.
float mip(float lw, float s) { return max(lw + log2(s), 0.0); }
vec3 pic(vec2 p, float l, float lod) { return textureLod(tex, vec3(p, l), lod).rgb; }
vec3 flank(vec2 k, vec2 s, float o, float l, float lw) { float m = mip(lw, abs(s.x)); return pic(wp.zy * s + o, l, m) * k.x + pic(wp.xy * s + o, l, m) * k.y; }      // a picture on a steep face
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
	vec4 li = texture(t_light, uv);          // a = walls of ice
	vec3 n; n.xz = nr.rg * 2.0 - 1.0; n.y = sqrt(max(1.0 - dot(n.xz, n.xz), 0.02));
	n = normalize(n);
	float dist = length(CAMERA_POSITION_WORLD - wp);
	vec3 gx = dFdx(wp); vec3 gy = dFdy(wp); float lw = 9.75 + 0.5 * log2(max(max(dot(gx, gx), dot(gy, gy)), 1e-9));
	float near = clamp(1.0 - dist / 90.0, 0.0, 1.0);
	vec3 a = texture(t_col, uv).rgb;
	float g = mix(texture(tex, vec3(wp.xz * 0.30, layers.x)).r, 0.5, smoothstep(0.68, 0.48, n.y));       // seen from above a steep face would be smeared: there the rock's own marks shape the growth
	float broad = texture(tex, vec3(wp.xz * 0.021, layers.x)).r;
	float ic = frozen > 0.0 ? smoothstep(0.0, 0.03, a.g - a.r - 0.5 * (a.b - a.r)) * smoothstep(0.72, 0.84, n.y) * (1.0 - smoothstep(0.1, 0.5, li.b)) : 0.0;          // a floor of old ice
	float st = mix(1.0, g * crisp + 1.0 - crisp * 0.5, near * (1.0 - ic * 0.9)) * (0.86 + broad * 0.28);
	a *= mix(vec3(st), pow(vec3(st), vec3(1.35, 1.05, 0.55)), snow * smoothstep(0.0, 0.06, a.b - a.r) * smoothstep(0.45, 0.65, a.g));
	if (ic > 0.01) {
		vec4 k = textureLod(cracks, wp.xz * 0.061, mip(lw, 0.061));
		vec3 d = mix(a * vec3(0.66, 0.84, 0.90), vec3(0.66, 0.89, 0.96), clamp(k.g * 0.75 + k.b * 0.40 + k.a * 0.45, 0.0, 1.0)); d = mix(d, vec3(0.94, 0.985, 1.0), smoothstep(0.10, 0.50, k.r) * 0.9);
		a = mix(a, d, ic * smoothstep(0.0, 0.3, near));
	}
	float w = mix(0.30, 0.07, near);
	float bare = smoothstep(0.5 - w, 0.5 + w, li.b + (0.5 - g) * 0.85 * near);
	if (bare > 0.004) {
		bool sand = wp.y + g < beach.y;
		float s = pic(wp.xz * 0.27, sand ? beach.x : layers.y, mip(lw, 0.27)).r;
		vec3 e = soil * mix(1.0, sand ? s * 0.8 + 0.60 : s * 1.7 + 0.15, near) * (0.90 + broad * 0.20);
		e *= 1.0 - 0.22 * near * smoothstep(0.98, 0.55, bare);              // the turf stands a little higher than the way
		a = mix(a, e, bare);
	}
	float cool = frozen > 0.0 ? smoothstep(0.10, 0.42, a.b - a.r) : 0.0;
	if (nr.b > 0.02) {
		vec2 k = abs(n.xz); k = k * k; k /= max(k.x + k.y, 0.0001);
		float top = smoothstep(0.72, 0.88, n.y); float fine = near > 0.35 ? smoothstep(0.35, 0.85, near) : 0.0;      // fine: close by, the same chisel marks once more in small
		vec3 r = vec3(0.0); float icy = 0.0; float lip = 0.0; vec3 stn = stone; vec3 clear = vec3(0.0); float band = 0.0;
		if (ledge > 0.0) {
			stn = textureLod(t_soil, vec2(uv.x * 0.5 + 0.5, uv.y), 0.0).rgb;
			band = wp.y * strata.y + 0.75 * sin(wp.x * 0.061 + 1.7 * sin(wp.z * 0.043)) + 0.55 * sin(wp.z * 0.083 + 1.3 * sin(wp.x * 0.057)) + 0.16 * sin(wp.x * 0.33 + wp.z * 0.29);
		}
		if (frozen > 0.0) {
			// curtains of ice hang over the stone: wide at a ledge, in tongues below it. where the picture is blue there is nothing but ice
			float run = flank(k, vec2(0.110, -0.0170), 0.11, 25.0, lw).g;                // long streaks down the wall
			float c = sin(wp.x * 0.083 + 1.9 * sin(wp.z * 0.047)) * sin(wp.z * 0.091 + 1.7 * sin(wp.x * 0.053)) + 0.30 * sin(wp.x * 0.37 + 1.4 * sin(wp.z * 0.21)) * sin(wp.z * 0.41 + 1.3 * sin(wp.x * 0.19));
			float wd = mix(0.22, 0.12, near);
			float f = 0.5 * c - 0.16 + 1.5 * li.a + (0.30 * (abs(fract(band) * 2.0 - 1.0) - 0.5) + 0.7 * (run - 0.86)) * mix(0.3, 1.0, near);
			icy = smoothstep(-wd, wd, f); lip = smoothstep(0.02, 0.45, icy) * smoothstep(1.0, 0.6, icy);
			if (icy > 0.01) {
				vec3 m = flank(k, vec2(0.029, -0.033), 0.21, 25.0, lw);
				float e = dot(mix(flank(k, vec2(0.125, -0.125), 0.0, 25.0, lw), m, 0.6 * smoothstep(24.0, 120.0, dist)), vec3(0.34));
				if (fine > 0.0) e *= mix(1.0, 0.45 + 0.78 * flank(k, vec2(0.37, -0.31), 0.61, 25.0, lw).r, fine);
				float milk = smoothstep(0.66, 1.0, run * 0.65 + dot(m, vec3(0.34)) * 0.50 + (broad - 0.5) * 0.30);          // white where it is full of air, blue where it is old and clear
				clear = mix(mix(stn * 0.9, vec3(0.30, 0.56, 0.74), 0.5), vec3(0.80, 0.905, 0.965), milk) * (0.40 + 0.78 * e);
			}
		}
		if (top < 1.0 && icy < 0.99) {
			r = flank(k, vec2(0.125, -0.125), 0.0, layers.z, lw);
			if (fine > 0.0) r *= mix(vec3(1.0), 0.42 + 1.02 * flank(k, vec2(0.46, -0.46), 0.37, layers.z, lw), fine);
			vec3 m = flank(k, vec2(0.029, -0.033), 0.21, layers.z, lw);          // a great wall shows great marks: the same strokes four times as large take over with distance
			r = mix(r * (0.62 + 0.80 * dot(m, vec3(0.34))), m, 0.72 * smoothstep(24.0, 120.0, dist));
			if (ledge > 0.0) band += (dot(r, vec3(0.34)) - 0.5) * 0.42;            // a layer breaks along the marks of the stone, never in a clean line
			if (strata.x > 0.0) {      // old flows lie on each other
				float q = ledge > 0.0 ? band : wp.y * strata.y + broad * 1.9; float i = floor(q); float b = q - i;
				vec3 tone = mix(strata.x < 0.6 ? vec3(1.06, 1.0, 0.98) : vec3(1.16, 0.95, 0.84), vec3(0.84, 0.94, 1.06), fract(sin(i * 78.2) * 43.7)) * (0.72 + 0.56 * fract(sin(i * 12.99) * 437.58)) * mix(0.58, 1.0, smoothstep(0.0, 0.09, b) * smoothstep(1.0, 0.84, b));
				r *= mix(vec3(1.0), tone, strata.x);
			}
			r *= 1.0 - top;
		}
		if (top > 0.0) {
			vec3 q = pic(wp.xz * 0.11, layers.z, mip(lw, 0.11));
			if (fine > 0.0) q *= mix(vec3(1.0), 0.42 + 1.02 * pic(wp.zx * 0.41 + 0.37, layers.z, mip(lw, 0.41)), fine);
			r += q * top;
		}
		float h = mix(dot(r, vec3(0.34)) - 0.50, 0.25, icy);
		float wr = ledge > 0.0 ? mix(0.20, 0.10, near) : w * 1.4;
		float rk = smoothstep(0.5 - wr, 0.5 + wr, nr.b + (h * 1.3 + (0.5 - g) * 0.5) * mix(0.35, 1.0, near));
		if (ledge > 0.0) {             // snow on the step of every layer, torn open where the wind gets in
			float q = fract(band) + h * 0.85;
			float gap = 0.5 + 0.5 * sin(wp.x * 0.117 + wp.y * 0.21 + 1.6 * sin(wp.z * 0.071)) * sin(wp.z * 0.131 - wp.y * 0.13 + 1.9 * sin(wp.x * 0.053));
			rk *= 1.0 - ledge * (1.0 - icy * 0.7) * (1.0 - top) * smoothstep(0.50, 0.34, q + gap * 0.55) * smoothstep(0.02, 0.30, n.y + gap * 0.2 - 0.1);
		}
		vec3 e = stn * mix(vec3(0.56), r * 1.32, mix(0.80, 1.0, near)) * (0.88 + broad * 0.24);
		e = mix(mix(e, clear, icy), vec3(0.80, 0.87, 0.95), lip * 0.62);                   // frost along the edge of the ice
		a = mix(a, e, rk); cool = mix(cool, max(icy, lip), rk);
	}
	float ndl = dot(n, g_sun_dir);
	float lit = smoothstep(0.02, 0.30, ndl) * smoothstep(0.34, 0.66, li.r);
	vec3 shade = g_shade_col.rgb * mix(0.82, 1.04, ndl * 0.5 + 0.5) + g_amb_col.rgb * (0.30 + 0.30 * n.y);
	vec3 as = mix(a, a * a * 1.5, 0.30) * mix(vec3(0.62, 0.60, 0.76), vec3(1.0), li.g);
	vec3 sun = g_sun_col.rgb;
	if (cool > 0.0) { sun = mix(sun, dot(sun, vec3(0.30, 0.50, 0.20)) * vec3(0.96, 1.0, 1.05), 0.55 * cool); as = mix(as, dot(as, vec3(0.30, 0.50, 0.20)) * vec3(0.80, 1.08, 1.05), 0.75 * cool); }      // ice stays blue in a yellow light, and does not turn to ink in the shade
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
