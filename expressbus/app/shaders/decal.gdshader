shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, depth_draw_never, blend_mix;
#include "cabin_common.gdshaderinc"
// printed labels inside the coach, lit by the lightmap of the surface they sit on
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable; uniform sampler2D lm : filter_linear_mipmap, repeat_disable; uniform sampler2D lm2 : filter_linear_mipmap, repeat_disable;
varying vec3 wp; varying vec3 wn;
void vertex() { wp = VERTEX; wn = NORMAL; POSITION = zin(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
void fragment() {
	vec4 t = texture(tex, UV); if (t.a < 0.02) discard; vec3 n = normalize(wn); vec3 v = normalize(CAMERA_POSITION_WORLD - wp); bool seat = UV.x < 0.5 && UV.y < 0.22; vec4 b = lm_dec(seat ? texture(lm2, UV2) : texture(lm, UV2)); ALBEDO = cabin_shade(wp, n, n, v, t.rgb * 0.8, 0.5, 0.0, b, 0.0); ALPHA = t.a;
}
