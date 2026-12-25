shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "cabin_common.gdshaderinc"
// simple lit object inside the cabin (tablet body, pointer, hands)
uniform vec3 tint = vec3(0.03); uniform float emis = 0.0; uniform float rough = 0.5; uniform float skin = 0.0;
varying vec3 wp; varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); POSITION = zin(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
void fragment() {
	vec3 n = normalize(wn), v = normalize(CAMERA_POSITION_WORLD - wp); vec3 e = (cab_l * (0.5 - 0.5 * n.x) + cab_r * (0.5 + 0.5 * n.x) + cab_f * 0.2) * 0.075 + cab_lamp * (0.20 + 0.14 * n.y) + cab_sweepc * (cab_sweep.z * (0.5 - 0.5 * n.x) + cab_sweep.w * (0.5 + 0.5 * n.x)) * sweep(wp.z) * 0.08; e *= cab_gain;
	float nds = dot(n, sun_dir); float sh = nds > -0.3 && cab_sun.x > 0.01 ? sun_shadow(wp, n) * sun_vis(wp) : 0.0; vec3 s = sun_col * GLASS_T * sh * 1.2; vec3 c = tint * (e + s * max(nds, 0.0)); if (skin > 0.5) c += tint * vec3(1.0, 0.25, 0.12) * s * 0.35 * smoothstep(-0.3, 0.2, nds) * (1.0 - clamp(nds, 0.0, 1.0));
	float fr = 0.035 + 0.4 * (1.0 - rough) * pow(1.0 - max(dot(n, v), 0.0), 5.0); c += (e * 0.8 + s * pow(max(dot(reflect(-v, n), sun_dir), 0.0), mix(60.0, 8.0, rough)) * 0.6) * fr; ALBEDO = mix(tonemap(adapt_in(c)), tint, emis);
}
