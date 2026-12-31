shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float width = 0.0016;
uniform float dissolve = 0.0;
uniform float ghost = 0.0;           // see-through when the camera is pressed against the back
uniform float near_cut = 0.0;        // seen from inside: what comes this close to the eyes gives way
uniform vec4 flash_col : source_color = vec4(1.0, 1.0, 1.0, 0.0);
varying vec3 wp;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float d = distance(w, CAMERA_POSITION_WORLD);
	// roughly constant on screen, thinner when very close so faces stay clean
	float k = clamp(d * 0.55, 0.35, 5.0);
	VERTEX += NORMAL * width * k * COLOR.g;
	wp = w;
	vec4 vp = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	// a little behind the cloth it belongs to, more so far away, where the mesh has fewer triangles
	vp.xyz *= 1.0 + (COLOR.b * 0.13 + clamp((d - 1.0) * 0.004, 0.0, 0.05)) / max(d, 0.05);
	POSITION = COLOR.a < 0.5 ? vec4(0.0, 0.0, -2.0, 1.0) : PROJECTION_MATRIX * vp;       // linings have no ink
}

void fragment() {
	float veil = near_cut > 0.0 ? max(ghost, 1.0 - smoothstep(near_cut, near_cut * 1.8, distance(wp, CAMERA_POSITION_WORLD))) : ghost;
	if (veil > 0.0 && screen_door(FRAGCOORD.xy) < veil) discard;
	if (dissolve > 0.0) {
		float d = fract(sin(dot(floor(wp * 42.0), vec3(12.9898, 78.233, 37.719))) * 43758.5453);
		if (d < dissolve) discard;
	}
	vec3 a = texture(albedo_tex, UV).rgb;
	vec3 col = a * a * 0.42 * mix(g_shade_col.rgb, g_sun_col.rgb, 0.35) + vec3(0.012, 0.006, 0.012);
	ALBEDO = mix(fog_only(col, wp, CAMERA_POSITION_WORLD), flash_col.rgb, flash_col.a);
}
