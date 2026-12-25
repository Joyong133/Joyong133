shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_add;
#include "cabin_common.gdshaderinc"
varying vec3 wp; varying vec3 wn;
void vertex() { wp = VERTEX; wn = NORMAL; POSITION = zin(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
void fragment() {
	vec3 d = normalize(wp - CAMERA_POSITION_WORLD); vec3 n = normalize(wn); float nv = abs(dot(d, n)); float fr = 0.055 + 0.945 * pow(1.0 - nv, 5.0); vec3 r = reflect(d, n); vec4 pr = env_probe(wp + n * 0.01, r, 0.0);
	vec3 c = probe_light(pr.rgb) * pr.a * fr * cab_gain;
	float g = max(dot(d, sun_dir), 0.0); float dust = texture(noise_tex, UV * 0.9).g * 0.6 + texture(noise_tex, UV * 3.1).b * 0.4; c += sun_col * cab_sun.x * (pow(g, 24.0) * 0.030 + pow(g, 4.0) * 0.004) * dust; ALBEDO = tonemap(c); ALPHA = 1.0;
}
