shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix, shadows_disabled, fog_disabled;
#include "res://shaders/common.gdshaderinc"
// Sky dome, drawn after everything solid. Painted cloud panorama tinted by the time of day.
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable;
global uniform vec4 g_sky_mid : source_color;
global uniform vec4 g_sky_top : source_color;
global uniform vec4 g_cloud_a : source_color;   // lit
global uniform vec4 g_cloud_b : source_color;   // shaded
uniform float star = 0.0;                       // the morning star
varying vec3 dir;

void vertex() {
	dir = VERTEX;
	vec4 p = PROJECTION_MATRIX * vec4(mat3(VIEW_MATRIX) * VERTEX, 1.0);
	p.z = -p.w * 0.999995;         // reversed depth, OpenGL clip range: far plane
	POSITION = p;
}

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

void fragment() {
	vec3 d = normalize(dir);
	float el = degrees(asin(clamp(d.y, -1.0, 1.0)));
	float az = atan(d.x, -d.z) / 6.2831853;
	float up = clamp(el / 70.0, 0.0, 1.0);
	vec3 col = mix(g_sky_mid.rgb, g_sky_top.rgb, smoothstep(0.0, 0.85, pow(up, 0.72)));
	float hz = exp(-max(el, 0.0) * 0.11);
	float sd = dot(d, g_sun_dir);
	float s6 = pow(clamp(sd * 0.5 + 0.5, 0.0, 1.0), 6.0);
	vec3 fogc = mix(g_fog_col.rgb, g_fog_sun.rgb, s6);
	col = mix(col, fogc, hz * 0.9);
	float open = g_sky_top.a;                      // 0 in a snowstorm: neither stars nor sun
	if (g_night * open > 0.05) {
		vec2 q = vec2(az * 220.0 * max(cos(radians(el)), 0.12), el * 0.62);
		vec2 c = floor(q); vec2 f = fract(q) - 0.5;
		float r = hash(c);
		vec2 o = vec2(hash(c + 3.1), hash(c + 7.7)) * 0.6 - 0.3;
		float tw = 0.65 + 0.35 * sin(g_time * (1.0 + r * 3.0) + r * 40.0);
		col += vec3(0.85, 0.92, 1.0) * smoothstep(0.10 * r + 0.02, 0.0, length(f - o)) * step(0.72, r) * tw * g_night * open * clamp(el * 0.06, 0.0, 1.0);
	}
	if (star > 0.0) {
		const vec3 S = vec3(-0.6595, 0.2998, 0.6895); float sk = dot(d, S);
		if (sk > 0.985) {
			vec3 r = normalize(vec3(S.z, 0.0, -S.x)); vec2 p = vec2(dot(d, r), dot(d, cross(S, r))) * 57.3; float l = length(p); float tw = 0.90 + 0.10 * sin(g_time * 2.3);
			float ray = exp(-abs(p.x) * 6.5) * exp(-abs(p.y) * 0.56) + exp(-abs(p.y) * 6.5) * exp(-abs(p.x) * 0.56);
			col += vec3(1.0, 0.95, 0.82) * (smoothstep(0.60, 0.30, l) * 1.3 + exp(-l * 0.80) * 0.46 + ray * 0.60 * tw) * smoothstep(0.985, 0.992, sk) * star * open * mix(0.12, 1.0, smoothstep(0.02, 0.55, g_night));
		}
	}
	float disc = smoothstep(0.99930, 0.99950, sd);
	col += g_sun_col.rgb * (pow(max(sd, 0.0), 90.0) * 0.35 + pow(max(sd, 0.0), 900.0) * 0.5) * mix(1.0, 0.4, g_night) * open;
	col = mix(col, mix(vec3(1.0, 0.99, 0.94), vec3(0.93, 0.96, 1.0), g_night), disc * open);
	vec2 uv = vec2(az + g_time * 0.00022, 1.0 - (el + 6.0) / 72.0);
	vec2 da = vec2(dFdx(az), dFdy(az)); da -= round(da);      // no seam where the angle wraps
	vec4 c = textureGrad(clouds, uv, vec2(da.x, dFdx(uv.y)), vec2(da.y, dFdy(uv.y)));
	float in_ = step(-6.0, el) * step(el, 66.0) * mix(0.25, 1.0, open);
	col = mix(col, g_cloud_a.rgb, c.b * 0.55 * in_);
	vec3 cc = mix(g_cloud_b.rgb, g_cloud_a.rgb, c.r);
	cc += g_sun_col.rgb * 0.10 * s6 * c.r;
	cc = mix(cc, fogc, clamp(c.g * 0.30 + hz * 0.45, 0.0, 1.0));
	col = mix(col, cc, c.a * in_);
	ALBEDO = grade(col);
	ALPHA = 1.0;
}
