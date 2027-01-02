shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// Many kites in one call. INSTANCE_CUSTOM: colour of the paper, a = how strong
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 wn; varying vec3 wp; varying flat vec4 dye; varying float ao;
void vertex() {
	float tail = max(VERTEX.z - 0.35, 0.0); VERTEX.x += tail * tail * 0.16 * sin(g_time * 4.0 - VERTEX.z * 3.0 + MODEL_MATRIX[3].x); VERTEX.y += tail * 0.16 * sin(g_time * 3.1 - VERTEX.z * 2.4 + MODEL_MATRIX[3].z);
	wn = mat3(MODEL_MATRIX) * NORMAL; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; dye = INSTANCE_CUSTOM; ao = COLOR.r;
}
void fragment() {
	vec3 a = texture(albedo_tex, UV).rgb; float paper = smoothstep(0.50, 0.78, min(a.r, min(a.g, a.b))); a = mix(a, a * dye.rgb, paper * dye.a);
	vec3 n = normalize(wn); vec3 v = normalize(CAMERA_POSITION_WORLD - wp); if (dot(n, v) < 0.0) n = -n;
	float l = dot(n, g_sun_dir); float through = smoothstep(-0.1, 0.7, -l) * 0.55;          // the sun shines through paper
	vec3 c = a * mix(g_shade_col.rgb * ao + g_amb_col.rgb * 0.5, g_sun_col.rgb, max(smoothstep(-0.05, 0.10, l), through)); ALBEDO = fog_only(c, wp, CAMERA_POSITION_WORLD);
}
