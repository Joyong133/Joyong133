shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// Island ground. col = painted colour; nrm = normal xz + rock mask; light = sun, occlusion, grass
uniform sampler2D t_col : source_color, filter_linear_mipmap;
uniform sampler2D t_nrm : filter_linear_mipmap;
uniform sampler2D t_light : filter_linear_mipmap;
uniform sampler2DArray tex : source_color, filter_linear_mipmap, repeat_enable;
varying vec3 wp;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uv = wp.xz / 640.0 + 0.5;
	vec4 nr = texture(t_nrm, uv);
	vec3 li = texture(t_light, uv).rgb;
	vec3 n; n.xz = nr.rg * 2.0 - 1.0; n.y = sqrt(max(1.0 - dot(n.xz, n.xz), 0.02));
	n = normalize(n);
	vec3 a = texture(t_col, uv).rgb;
	float dist = length(CAMERA_POSITION_WORLD - wp);
	float near = clamp(1.0 - dist / 90.0, 0.0, 1.0);
	float rock = nr.b;
	float g = texture(tex, vec3(wp.xz * 0.30, 16.0)).r;
	float s = texture(tex, vec3(wp.xz * 0.36, 17.0)).r;
	float d = mix(s, g, li.b) * 2.0;
	a *= mix(1.0, d * 0.62 + 0.38, near * (1.0 - rock));
	if (rock > 0.02) {
		vec2 w = abs(n.xz); w /= max(w.x + w.y, 0.001);
		vec3 r = texture(tex, vec3(wp.zy * vec2(0.23, -0.23), 8.0)).rgb * w.x + texture(tex, vec3(wp.xy * vec2(0.23, -0.23), 8.0)).rgb * w.y;
		a = mix(a, a * r * 2.05, rock * 0.85);
	}
	float ndl = dot(n, g_sun_dir);
	float lit = smoothstep(0.02, 0.30, ndl) * smoothstep(0.34, 0.66, li.r);
	vec3 shade = g_shade_col.rgb * mix(0.82, 1.04, ndl * 0.5 + 0.5) + g_amb_col.rgb * (0.30 + 0.30 * n.y);
	vec3 as = mix(a, a * a * 1.5, 0.30) * mix(vec3(0.62, 0.60, 0.76), vec3(1.0), li.g);
	vec3 col = mix(as * shade, a * g_sun_col.rgb * mix(0.93, 1.07, smoothstep(0.2, 0.95, ndl)) * mix(0.86, 1.0, li.g), lit);
	col += a * fx_light(wp, n) * 1.5;
	ALBEDO = toon_fog(col, wp, CAMERA_POSITION_WORLD);
}
