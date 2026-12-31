shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_mix, depth_draw_never;
stencil_mode read, write, compare_not_equal, 1;
#include "res://shaders/common.gdshaderinc"
// Projects the already skinned mesh onto the ground plane along the sun. The stencil lets every pixel darken only once.
uniform vec3 ground_p = vec3(0.0, -1000.0, 0.0);
uniform vec3 ground_n = vec3(0.0, 1.0, 0.0);
uniform vec4 tint : source_color = vec4(0.10, 0.16, 0.22, 1.0);
uniform float strength = 0.5;
varying vec3 wp;
varying float hgt;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 l = normalize(vec3(g_sun_dir.x, max(g_sun_dir.y, 0.55), g_sun_dir.z));
	float h = dot(w - ground_p, ground_n);
	hgt = h;
	w -= l * (h / max(dot(l, ground_n), 0.2));
	wp = w;
	vec3 to_cam = CAMERA_POSITION_WORLD - w;
	w += normalize(to_cam) * min(0.05, length(to_cam) * 0.02) + ground_n * 0.012;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
	if (strength < 0.01) POSITION = vec4(2.0, 2.0, 2.0, 1.0);
}

void fragment() {
	if (hgt < -0.02) discard;
	ALBEDO = toon_fog(tint.rgb, wp, CAMERA_POSITION_WORLD);
	ALPHA = strength * (1.0 - smoothstep(2.5, 6.0, hgt));
}
