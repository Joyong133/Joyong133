shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "cabin_common.gdshaderinc"
// Coach interior.  COLOR.rgb = sqrt(albedo tint), COLOR.a = (layer + 8 metal + 16 emissive + .5) / 32.  UV2 = lightmap (L, R, front/rear, lamps)
uniform sampler2DArray c_alb : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray c_nrm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D lm : filter_linear_mipmap, repeat_disable;
varying vec3 wp; varying vec3 wn; varying vec3 wt; varying vec3 wb; varying flat int code; varying vec3 tint;
void vertex() { wp = VERTEX; wn = NORMAL; wt = TANGENT; wb = BINORMAL; code = int(COLOR.a * 32.0); tint = COLOR.rgb * COLOR.rgb; POSITION = zin(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
void fragment() {
	int l = code & 7; bool metal = (code & 8) != 0; vec3 v = normalize(CAMERA_POSITION_WORLD - wp); vec3 L4;
	vec3 a = texture(c_alb, vec3(UV, float(l))).rgb * 2.0 * tint; vec3 nm = texture(c_nrm, vec3(UV, float(l))).rgb; vec2 q = nm.rg * 2.0 - 1.0; vec3 ng = normalize(wn); vec3 n = normalize(ng + (normalize(wt) * q.x - normalize(wb) * q.y) * 0.85); vec4 b = lm_dec(texture(lm, UV2));
	float rough = nm.b; if (l == 3) rough = mix(0.25, rough, 0.7);
	vec3 c = cabin_shade(wp, n, ng, v, a, rough, metal ? 1.0 : 0.0, b, float((code & 16) != 0));
	if (code == 31) { vec3 r = reflect(-v, ng); vec4 pr = env_probe(wp, r, 0.0); c = tonemap(mix(sky_cheap(r) * GLASS_T, probe_light(pr.rgb) * cab_gain, pr.a) * 0.82); } // mirrors
	ALBEDO = c;
}
