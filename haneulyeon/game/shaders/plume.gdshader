shader_type spatial;
render_mode unshaded, depth_draw_never, cull_back, blend_premul_alpha, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// A pillar of fire that turns to smoke on its way up. UV.x around, UV.y from the mouth to the top.
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float k = 1.0;
varying vec3 wp;
varying vec3 wn;
varying float lump;
void vertex() {
	vec3 p = VERTEX; float y = UV.y; float t = g_time;
	float a = textureLod(noise, vec2(UV.x * 2.0, y * 0.90 - t * 0.026), 5.0).r; float b = textureLod(noise, vec2(UV.x * 3.0 + 0.3, y * 1.9 - t * 0.055), 4.6).a; lump = a * 0.6 + b * 0.4;
	p.xz *= 1.0 + (lump - 0.50) * (1.5 + 2.2 * y);                                                // billows
	p.x += 34.0 * y * y + 2.4 * sin(y * 7.0 - t * 0.5); p.z += 10.0 * y * y + 2.0 * cos(y * 6.0 - t * 0.43);      // the wind leans on it
	wp = (MODEL_MATRIX * vec4(p, 1.0)).xyz; wn = NORMAL;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
}
void fragment() {
	float y = UV.y; float t = g_time; vec3 v = CAMERA_POSITION_WORLD - wp; float dist = length(v); v /= dist;
	float rim = clamp(dot(normalize(wn), v), 0.0, 1.0);
	float a = texture(noise, vec2(UV.x * 2.0 + y * 0.10, y * 0.90 - t * 0.026)).r;
	float b = texture(noise, vec2(UV.x * 4.0 - y * 0.16 + 0.4, y * 2.2 - t * 0.066)).a;
	float puff = a * 0.55 + b * 0.45;
	float body = smoothstep(0.16, 0.34, rim + (puff - 0.50) * 1.25);
	float al = body * smoothstep(1.02, 0.62, y + (0.5 - puff) * 0.9) * smoothstep(0.0, 0.03, y);
	float hot = smoothstep(0.62, 0.10, y + (0.5 - b) * 0.55);
	float lit = dot(normalize(wn + vec3(0.0, 0.45, 0.0)), g_sun_dir) * 0.5 + 0.42 + (puff - 0.5) * 1.5;
	float tone = smoothstep(0.50, 0.60, lit);                                                     // clear tones, as on the clouds
	float tone2 = smoothstep(0.78, 0.90, lit);
	vec3 dark = vec3(0.235, 0.185, 0.245); vec3 mid = vec3(0.43, 0.36, 0.43); vec3 pale = mix(vec3(0.66, 0.58, 0.62), g_sun_col.rgb * vec3(0.78, 0.70, 0.70), 0.6);
	vec3 smoke = mix(mix(dark, mid, tone), pale, tone2) * mix(1.0, 0.36, g_night);
	smoke += vec3(1.0, 0.33, 0.08) * smoothstep(0.74, 0.10, y) * (0.20 + 0.60 * (1.0 - tone)) * mix(0.75, 1.1, g_night);      // glow of the fire from below
	vec3 fire = mix(vec3(0.90, 0.17, 0.035), vec3(1.0, 0.56, 0.12), smoothstep(0.44, 0.52, b)); fire = mix(fire, vec3(1.0, 0.86, 0.46), smoothstep(0.56, 0.62, b * 0.7 + a * 0.3 + hot * 0.06));
	vec3 col = mix(smoke, fire, smoothstep(0.42, 0.58, hot * (0.42 + 1.0 * a)));
	al *= k * smoothstep(34.0, 78.0, dist);
	ALBEDO = mix(col, fog_only(col, wp, CAMERA_POSITION_WORLD), 0.45) * al; ALPHA = al;
}
