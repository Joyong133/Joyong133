shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "common.gdshaderinc"
uniform sampler2D tex_color : source_color, filter_linear_mipmap, repeat_disable;
uniform int hide = 0; uniform float cell = 128.0;
varying vec3 wp; varying vec3 wn;
vec3 seas(vec3 sp, vec3 su, vec3 au, vec3 wi) { return season < 1.0 ? mix(sp, su, season) : (season < 2.0 ? mix(su, au, season - 1.0) : mix(au, wi, season - 2.0)); }
void vertex() { int id = int(UV2.x); wn = mat3(MODEL_MATRIX) * NORMAL; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float r2 = dot(wp.xz, wp.xz); wp.y -= r2 / 14800000.0 + cell * 0.02; vec4 q = zout(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); if (((hide >> id) & 1) == 1) q = vec4(0.0, 0.0, 5.0, 1.0); POSITION = q; }
void fragment() {
	vec3 v = wp - CAMERA_POSITION_WORLD; float dist = length(v); vec3 d = v / dist; vec3 n = normalize(wn); vec3 sat = texture(tex_color, UV).rgb * 0.5; float g = clamp((sat.g - max(sat.r, sat.b) * 0.86) * 60.0, 0.0, 1.0); float lum = dot(sat, vec3(0.3, 0.6, 0.1));
	vec3 cls = seas(vec3(0.056, 0.080, 0.026), vec3(0.030, 0.056, 0.017), vec3(0.088, 0.064, 0.022), vec3(0.068, 0.056, 0.040)) * clamp(lum / 0.052, 0.6, 1.6); vec3 alb = mix(sat, cls, g * 0.7);
	float ndl = max(dot(n, sun_dir), 0.0); ALBEDO = tonemap(fog(alb * (sun_col * ndl * 0.8 + ambient(n) * 0.85), d, dist));
}
