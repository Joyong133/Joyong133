shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "common.gdshaderinc"
// glazed waiting hall: pre-rendered interior seen through glass that mirrors the bright side
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 wp; varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = mat3(MODEL_MATRIX) * NORMAL; POSITION = zout(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
void fragment() {
	vec3 v = wp - CAMERA_POSITION_WORLD; float dist = length(v); vec3 d = v / dist; vec3 n = normalize(wn); vec2 uv = UV; float gl = step(0.262, uv.y) * step(uv.y, 0.94); vec2 q = uv; vec3 in_ = texture(tex, q).rgb;
	vec3 r = reflect(d, n); float fr = 0.05 + 0.95 * pow(1.0 - max(dot(-d, n), 0.0), 5.0); vec3 e = mix(gnd_amb * 0.6, sky_cheap(r) * 0.45, smoothstep(-0.02, 0.10, r.y - 0.10)); float ll = mix(0.62, 0.95, 1.0 - night);
	vec3 am = ambient(n); am = mix(vec3(dot(am, vec3(0.3, 0.6, 0.1))), am, 0.35); vec3 col = mix(in_ * (sun_col * 0.02 + am * 0.75) * 1.6 + in_ * night * 0.4, in_ * ll + e * fr, gl); ALBEDO = tonemap(fog(col, d, dist));
}
