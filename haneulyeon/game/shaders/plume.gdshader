shader_type spatial;
render_mode unshaded, depth_draw_never, cull_back, blend_premul_alpha, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// A pillar of fire that turns to smoke on its way up. UV.x around, UV.y from the mouth to the top.
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float k = 1.0;
varying vec3 wp;
varying vec3 wn;
void vertex() {
	vec3 p = VERTEX; float y = UV.y;
	p.x += 26.0 * y * y + 2.4 * sin(y * 7.0 - g_time * 0.5); p.z += 8.0 * y * y + 2.0 * cos(y * 6.0 - g_time * 0.43);      // the wind leans on it
	wp = (MODEL_MATRIX * vec4(p, 1.0)).xyz; wn = NORMAL;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
}
void fragment() {
	float y = UV.y; float t = g_time; vec3 v = CAMERA_POSITION_WORLD - wp; float dist = length(v); v /= dist;
	float rim = clamp(dot(normalize(wn), v), 0.0, 1.0);
	vec4 a = texture(noise, vec2(UV.x * 2.0 + y * 0.12, y * 0.62 - t * 0.030));
	vec4 b = texture(noise, vec2(UV.x * 3.0 - y * 0.20 + 0.4, y * 1.15 - t * 0.055));
	float puff = a.r * 0.62 + b.a * 0.45;
	float body = smoothstep(0.02, 0.55, rim + (puff - 0.52) * 0.9);
	float al = body * smoothstep(1.0, 0.45, y + (1.0 - puff) * 0.30) * smoothstep(0.0, 0.05, y);
	float hot = smoothstep(0.46, 0.05, y + (0.5 - b.r) * 0.34) ;
	float lit = clamp(dot(normalize(wn + vec3(0.0, 0.5, 0.0)), g_sun_dir) * 0.5 + 0.5 + (puff - 0.5) * 1.1, 0.0, 1.0);
	float step_ = smoothstep(0.42, 0.56, lit);                                   // two clear tones, as on the clouds
	vec3 smoke = mix(vec3(0.20, 0.16, 0.20), mix(vec3(0.44, 0.38, 0.42), g_sun_col.rgb * vec3(0.66, 0.60, 0.60), 0.5), step_) * mix(1.0, 0.34, g_night);
	smoke += vec3(0.95, 0.30, 0.08) * smoothstep(0.62, 0.10, y) * (0.28 + 0.5 * (1.0 - lit)) * mix(0.7, 1.15, g_night);      // glow of the fire from below
	vec3 fire = mix(vec3(0.93, 0.20, 0.04), vec3(1.0, 0.76, 0.28), smoothstep(0.48, 0.72, b.r + hot * 0.22));
	vec3 col = mix(smoke, fire, smoothstep(0.35, 0.75, hot * (0.55 + 0.75 * b.a)));
	al *= k * smoothstep(34.0, 78.0, dist);
	ALBEDO = mix(col, fog_only(col, wp, CAMERA_POSITION_WORLD), 0.55) * al; ALPHA = al * 0.96;
}
