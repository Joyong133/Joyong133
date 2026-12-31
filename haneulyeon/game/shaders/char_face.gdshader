shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, alpha_to_coverage;
#include "res://shaders/common.gdshaderinc"
// vertex colour blue: .5 skin, .75 mouth, .9 brow and lash (cut out), 1 eye
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 flash_col : source_color = vec4(1.0, 1.0, 1.0, 0.0);
uniform float dissolve = 0.0;
uniform float ghost = 0.0;           // see-through when the camera is pressed against the back
uniform float sun = 1.0;            // 0 when the character stands in baked shade
uniform float eye_glow = 0.0;
varying vec3 wn;
varying vec3 wp;

void vertex() {
	wn = mat3(MODEL_MATRIX) * NORMAL;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// brows and lashes are pulled along the view ray so they read through the fringe
	float lift = step(0.85, COLOR.b) * step(COLOR.b, 0.95) * 0.030;
	vec3 cam_local = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
	VERTEX += normalize(cam_local - VERTEX) * lift;
}

void fragment() {
	vec4 t = texture(albedo_tex, UV);
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = 0.45;
	ALPHA_ANTIALIASING_EDGE = 0.25;
	ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(albedo_tex, 0));
	if (ghost > 0.0 && screen_door(FRAGCOORD.xy) < ghost) discard;
	if (dissolve > 0.0) {
		float d = fract(sin(dot(floor(wp * 42.0), vec3(12.9898, 78.233, 37.719))) * 43758.5453);
		if (d < dissolve) discard;
	}
	vec3 n = normalize(wn);
	vec3 v = normalize(CAMERA_POSITION_WORLD - wp);
	float skin = step(COLOR.b, 0.6);
	float eye = step(0.95, COLOR.b);
	float ndl = dot(n, g_sun_dir);
	float l = ndl + 0.16;
	float lit = (mix(smoothstep(-0.05, 0.07, l), 0.75 + 0.25 * smoothstep(-0.5, 0.2, l), 1.0 - skin)) * sun;
	float edge = smoothstep(-0.20, 0.02, l) * (1.0 - lit) * skin;
	vec3 shade = g_shade_col.rgb * vec3(1.24, 1.0, 0.86);
	vec3 a = t.rgb;
	vec3 col = a * mix(shade + g_amb_col.rgb * 0.5, g_sun_col.rgb, lit);
	col += a * a * edge * vec3(0.17, 0.045, 0.03) * g_sun_col.rgb;
	float fr = 1.0 - max(dot(n, v), 0.0);
	col += skin * smoothstep(0.66, 0.82, fr) * smoothstep(-0.2, 0.6, ndl) * (a * 0.5 + 0.08) * g_sun_col.rgb * 0.5;
	col += a * fx_light(wp, n) * 1.4;
	col += a * eye * (0.10 + eye_glow);
	col = fog_only(col, wp, CAMERA_POSITION_WORLD);
	ALBEDO = mix(col, flash_col.rgb, flash_col.a);
}
