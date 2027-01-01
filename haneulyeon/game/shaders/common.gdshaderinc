// Shared lighting for the whole game: one global sun, baked occlusion, aerial fog. All materials are unshaded and single pass.
global uniform vec3 g_sun_dir;      // direction towards the light
global uniform vec4 g_sun_col : source_color;
global uniform vec4 g_shade_col : source_color;   // multiplies albedo in shadow
global uniform vec4 g_amb_col : source_color;     // extra ambient tint (sky bounce)
global uniform vec4 g_fog_col : source_color;     // horizon fog
global uniform vec4 g_fog_sun : source_color;     // fog towards the sun
global uniform vec4 g_fog_param;    // x start, y density, z height falloff base, w height strength
global uniform float g_time;
global uniform vec4 g_fx_light;     // xyz position, w radius  (spell flashes; below zero: a fire or lantern near the player)
global uniform vec4 g_fx_col : source_color;
global uniform float g_night;       // 0 day .. 1 night

vec3 fog_only(vec3 col, vec3 wp, vec3 cam) {
	vec3 d = wp - cam;
	float dist = length(d);
	float f = 1.0 - exp(-max(dist - g_fog_param.x, 0.0) * g_fog_param.y);
	float low = clamp((g_fog_param.z - wp.y) * 0.02, 0.0, 1.0) * g_fog_param.w;
	f = clamp(f + low * clamp(dist * 0.012, 0.0, 1.0), 0.0, 1.0);
	float s = pow(clamp(dot(d / max(dist, 0.001), g_sun_dir) * 0.5 + 0.5, 0.0, 1.0), 6.0);
	return mix(col, mix(g_fog_col.rgb, g_fog_sun.rgb, s), f);
}

vec3 grade(vec3 c) {
	// one painter for the whole landscape: softer greens and yellows, cool air in the dark parts, a gentle shoulder
	c = mat3(vec3(0.94, 0.03, 0.015), vec3(0.05, 0.93, 0.045), vec3(0.01, 0.04, 0.94)) * c;
	float l = 1.0 - min(dot(c, vec3(0.30, 0.59, 0.11)), 1.0);
	c += vec3(0.012, 0.018, 0.038) * l * l;
	return c * (1.07 - 0.07 * min(c, vec3(1.6)));
}

vec3 toon_fog(vec3 col, vec3 wp, vec3 cam) { return grade(fog_only(col, wp, cam)); }

vec3 fx_light(vec3 wp, vec3 n) {
	vec3 d = g_fx_light.xyz - wp;
	float r = length(d);
	float a = clamp(1.0 - r / max(abs(g_fx_light.w), 0.001), 0.0, 1.0);
	a *= a; if (g_fx_light.w < 0.0) a /= 1.0 + 1.9 * a * a;          // a steady light does not burn out what lies right under it
	return g_fx_col.rgb * a * (0.45 + 0.55 * max(dot(n, d / max(r, 0.001)), 0.0));
}

float screen_door(vec2 p) {                 // ordered 4x4 pattern, 0..1
	int i = (int(p.x) & 3) + (int(p.y) & 3) * 4;
	int m[16] = int[16](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
	return (float(m[i]) + 0.5) / 16.0;
}
