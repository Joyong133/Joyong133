shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, blend_premul_alpha;
#include "res://shaders/common.gdshaderinc"
// Things carried by the wind around the viewer: 0 petals and leaves, 1 snow, 2 fireflies and spores, 3 blown sand, 4 rain, 5 rising sparks. All motion is computed here; the cloud of bits wraps around the eye.
uniform int kind = 0;
uniform vec4 col_a : source_color = vec4(1.0);
uniform vec4 col_b : source_color = vec4(1.0);
uniform float amount = 0.0;
uniform float size = 0.05;
uniform vec3 drift = vec3(0.9, -0.5, 0.3);
global uniform vec3 g_eye;
varying flat vec4 c;
varying vec2 q;

void vertex() {
	vec4 r = INSTANCE_CUSTOM; float t = g_time; float sp = 0.7 + 0.6 * fract(r.w * 7.31);
	vec3 box = vec3(28.0, 14.0, 28.0);
	float sway = kind == 0 ? 0.55 : (kind == 1 ? 0.35 : (kind == 2 ? 0.9 : (kind == 5 ? 0.4 : 0.05)));
	vec3 p = r.xyz * box + drift * t * sp + vec3(sin(t * 1.1 * sp + r.x * 50.0), 0.4 * sin(t * 1.7 + r.y * 40.0), cos(t * 0.9 * sp + r.z * 50.0)) * sway;
	p = mod(p - g_eye + box * 0.5, box) - box * 0.5;
	vec3 e = smoothstep(vec3(0.0), vec3(3.0, 1.5, 3.0), box * 0.5 - abs(p));
	float on = step(r.w, amount) * e.x * e.y * e.z * smoothstep(0.7, 2.0, length(p));
	vec3 w = g_eye + p; q = UV * 2.0 - 1.0; float s = size * (0.7 + 0.6 * fract(r.w * 13.7)); vec3 X; vec3 Y;
	vec3 v = normalize(-p); vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), v)); vec3 up = cross(v, side);
	c = mix(col_a, col_b, fract(r.w * 3.77));
	if (kind == 0) {
		float a = t * 2.1 * sp + r.x * 30.0; float b = t * 1.5 * sp + r.y * 30.0;
		X = normalize(vec3(cos(a), sin(b) * 0.8, sin(a))); vec3 N = normalize(cross(X, vec3(sin(b), 0.6 + cos(a * 0.7), cos(b)))); Y = cross(N, X);
		vec3 lit = mix(g_shade_col.rgb, g_sun_col.rgb, 0.55 + 0.45 * abs(dot(N, g_sun_dir))); c.rgb *= lit;
	} else if (kind == 3 || kind == 4) {
		X = normalize(drift) * (kind == 4 ? 9.0 : 7.0); Y = normalize(cross(v, X)) * (kind == 4 ? 0.22 : 0.5);
		c.rgb *= mix(g_shade_col.rgb, g_sun_col.rgb, 0.7);
	} else {
		X = side; Y = up;
		if (kind == 1) c.rgb *= mix(g_shade_col.rgb, g_sun_col.rgb, 0.8);
		else { float bl = 0.5 + 0.5 * sin(t * (0.8 + sp) + r.x * 60.0); on *= smoothstep(0.15, 0.8, bl); s *= 2.4; }
	}
	c.a *= on; w += (X * q.x + Y * q.y) * s;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
	if (on < 0.01) POSITION = vec4(2.0, 2.0, 2.0, 1.0);
}

void fragment() {
	float a; float add = 0.0; vec3 col = c.rgb;
	if (kind == 0) { float d = 0.78 * (1.0 - q.x * q.x) - abs(q.y); a = clamp(d / max(fwidth(d), 0.001) + 0.5, 0.0, 1.0); }
	else if (kind == 1) a = smoothstep(1.0, 0.35, length(q));
	else if (kind == 3 || kind == 4) a = (1.0 - q.x * q.x) * (1.0 - abs(q.y));
	else { float r = length(q); a = exp(-r * r * 5.0) * 0.55 + smoothstep(0.30, 0.10, r); a *= step(r, 1.0); col = mix(col, vec3(1.0), smoothstep(0.28, 0.05, r) * 0.7); add = 1.0; }
	a *= c.a; ALBEDO = col * a; ALPHA = a * (1.0 - add);
}
