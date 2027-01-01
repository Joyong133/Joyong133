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
uniform float glint = 0.0;                        // snow and sand sparkle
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
	a *= mix(1.0, g * 1.5 + 0.25, near) * (0.86 + broad * 0.28);
	float w = mix(0.30, 0.07, near);
	float bare = smoothstep(0.5 - w, 0.5 + w, li.b + (0.5 - g) * 0.85 * near);
	if (bare > 0.004) {
		bool sand = wp.y + g < beach.y;
		float s = texture(tex, vec3(wp.xz * 0.27, sand ? beach.x : layers.y)).r;
		vec3 e = soil * mix(1.0, sand ? s * 0.8 + 0.60 : s * 1.7 + 0.15, near) * (0.90 + broad * 0.20);
		e *= 1.0 - 0.22 * near * smoothstep(0.98, 0.55, bare);              // the turf stands a little higher than the way
		a = mix(a, e, bare);
	}
	if (nr.b > 0.02) {
		vec2 k = abs(n.xz); k = k * k; k /= max(k.x + k.y, 0.0001);
		float top = smoothstep(0.72, 0.88, n.y); float fine = near > 0.35 ? smoothstep(0.35, 0.85, near) : 0.0;      // fine: close by, the same chisel marks once more in small
		vec3 r = vec3(0.0);
		if (top < 1.0) {
			r = texture(tex, vec3(wp.zy * vec2(0.125, -0.125), layers.z)).rgb * k.x + texture(tex, vec3(wp.xy * vec2(0.125, -0.125), layers.z)).rgb * k.y;
			if (fine > 0.0) r *= mix(vec3(1.0), 0.42 + 1.02 * (texture(tex, vec3(wp.zy * vec2(0.46, -0.46) + 0.37, layers.z)).rgb * k.x + texture(tex, vec3(wp.xy * vec2(0.46, -0.46) + 0.37, layers.z)).rgb * k.y), fine);
			if (strata.x > 0.0) {      // old flows lie on each other
				float q = wp.y * strata.y + broad * 1.9; float i = floor(q); float b = q - i;
				vec3 tone = mix(vec3(1.16, 0.95, 0.84), vec3(0.84, 0.94, 1.06), fract(sin(i * 78.2) * 43.7)) * (0.72 + 0.56 * fract(sin(i * 12.99) * 437.58)) * mix(0.58, 1.0, smoothstep(0.0, 0.09, b) * smoothstep(1.0, 0.84, b));
				r *= mix(vec3(1.0), tone, strata.x);
			}
			r *= 1.0 - top;
		}
		if (top > 0.0) {
			vec3 q = texture(tex, vec3(wp.xz * 0.11, layers.z)).rgb;
			if (fine > 0.0) q *= mix(vec3(1.0), 0.42 + 1.02 * texture(tex, vec3(wp.zx * 0.41 + 0.37, layers.z)).rgb, fine);
			r += q * top;
		}
		float h = dot(r, vec3(0.34)) - 0.50;
		float rk = smoothstep(0.5 - w * 1.4, 0.5 + w * 1.4, nr.b + (h * 1.3 + (0.5 - g) * 0.5) * mix(0.35, 1.0, near));
		a = mix(a, stone * mix(vec3(0.56), r * 1.32, mix(0.80, 1.0, near)) * (0.88 + broad * 0.24), rk);
	}
	float ndl = dot(n, g_sun_dir);
	float lit = smoothstep(0.02, 0.30, ndl) * smoothstep(0.34, 0.66, li.r);
	vec3 shade = g_shade_col.rgb * mix(0.82, 1.04, ndl * 0.5 + 0.5) + g_amb_col.rgb * (0.30 + 0.30 * n.y);
	vec3 as = mix(a, a * a * 1.5, 0.30) * mix(vec3(0.62, 0.60, 0.76), vec3(1.0), li.g);
	vec3 col = mix(as * shade, a * g_sun_col.rgb * mix(0.93, 1.07, smoothstep(0.2, 0.95, ndl)) * mix(0.86, 1.0, li.g), lit);
	if (glint > 0.0) {
		vec3 v = normalize(CAMERA_POSITION_WORLD - wp);
		col += g_sun_col.rgb * glint * near * lit * smoothstep(0.90, 0.99, fract(g * 7.0 + dot(v, vec3(3.1, 5.3, 2.7)))) * (1.0 - bare) * 0.5;
	}
	col += a * fx_light(wp, n) * 1.5;
	ALBEDO = toon_fog(col, wp, CAMERA_POSITION_WORLD);
}
