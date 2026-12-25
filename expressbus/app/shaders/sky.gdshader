shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_mix;
#include "common.gdshaderinc"
global uniform sampler2D sky_a : repeat_enable, filter_linear;
global uniform sampler2D sky_b : repeat_enable, filter_linear;
global uniform vec4 sky_p; // rot a, rot b, mix, sun disc
global uniform vec4 sky_gain; global uniform float sky_sun; global uniform float haze;
varying vec3 dirv;
void vertex() { dirv = CAMERA_POSITION_WORLD + VERTEX; vec4 q = PROJECTION_MATRIX * VIEW_MATRIX * vec4(dirv, 1.0); q.z = -q.w * 0.9999995; POSITION = q; }
vec3 dec(vec3 c) { c = min(c * c, vec3(0.985)); return c / (1.0 - c); }
float vv(float el, float img) { float se = sky_sun; if (img > 0.0) { el = el < se ? el * (el > 0.0 ? img / se : 1.0) : img + (el - se) * (90.0 - img) / (90.0 - se); } return clamp((90.0 - el) / 93.0, 0.001, 0.999); } // warp so the photographed sun sits on the computed sun
void fragment() {
	vec3 d = normalize(dirv - CAMERA_POSITION_WORLD); vec3 g = mat3(to_geo) * d; float az = atan(g.x, -g.z) / 6.2831853; float el = asin(clamp(g.y, -1.0, 1.0)) * 57.29578; vec3 a = dec(textureLod(sky_a, vec2(az + sky_p.x, vv(el, sky_gain.z)), 0.0).rgb) * sky_gain.x; vec3 b = dec(textureLod(sky_b, vec2(az + sky_p.y, vv(el, sky_gain.w)), 0.0).rgb) * sky_gain.y; vec3 c = mix(a, b, sky_p.z);
	c += (fog_anti * 0.55 + sky_amb * 0.25) * haze * (1.0 - 0.45 * clamp(el / 70.0, 0.0, 1.0)); c += fog_anti * night * exp(-max(el, 0.0) * 0.07) * 0.55; c = mix(c, horizon(d), smoothstep(6.0, 0.3, el) * 0.85); float cs = dot(d, sun_dir); c += sun_col * sky_p.w * (smoothstep(0.99994, 0.99998, cs) * 60.0 + pow(max(cs, 0.0), 2600.0) * 1.2);
	ALBEDO = tonemap(c) + (h21(FRAGCOORD.xy * 0.37) - 0.5) / 255.0; ALPHA = 1.0;
}
