shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "common.gdshaderinc"
// retro-reflective road sign / printed board.  COLOR.a: 0 plain, 1 self-lit
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float lit = 0.0;
varying vec3 wp; varying vec3 wn; varying vec4 cc;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = mat3(MODEL_MATRIX) * NORMAL; cc = COLOR; POSITION = zout(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
void fragment() {
	vec4 t = texture(tex, UV); if (t.a < 0.5) discard; vec3 v = wp - CAMERA_POSITION_WORLD; float dist = length(v); vec3 d = v / dist; vec3 n = normalize(wn); bool back = dot(n, d) > 0.0; vec3 a = t.rgb * cc.rgb; if (back) { a = vec3(0.32); n = -n; }
	vec3 col = a * (sun_col * max(dot(n, sun_dir), 0.0) + ambient(n)); if (!back) { col += a * night * (1.6 * exp(-dist * 0.006) * smoothstep(0.55, 0.95, -d.z) + 0.05); col += a * lit * mix(0.45, 1.5, night); }
	ALBEDO = tonemap(fog(col, d, dist));
}
