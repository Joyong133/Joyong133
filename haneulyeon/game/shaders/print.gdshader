shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, blend_premul_alpha;
#include "res://shaders/common.gdshaderinc"
// Marks in the snow: 0 the sole of a shoe, 1 the groove of a sled, 2 a paw. CUSTOM = birth, kind, side, strength. They fill up again.
varying vec2 q;
varying flat vec4 k;
varying vec3 wp;
varying flat vec2 sun;

void vertex() {
	q = UV * 2.0 - 1.0; k = INSTANCE_CUSTOM; q.x *= k.z < 0.0 ? -1.0 : 1.0;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float d = length(wp - CAMERA_POSITION_WORLD);
	float age = g_time - k.x; float life = k.y > 0.5 && k.y < 1.5 ? 16.0 : 34.0;
	k.w *= smoothstep(life, life * 0.45, age) * step(0.0, age) * smoothstep(46.0, 30.0, d);
	vec3 X = normalize(MODEL_MATRIX[0].xyz); vec3 Z = normalize(MODEL_MATRIX[2].xyz); sun = vec2(dot(g_sun_dir, X), dot(g_sun_dir, Z));
	vec4 v = VIEW_MATRIX * vec4(wp, 1.0); v.xyz *= 1.0 - min(0.035, 0.06 / max(d, 0.1));       // a finger's breadth nearer, so that the slope does not swallow it
	POSITION = k.w < 0.01 ? vec4(2.0, 2.0, 2.0, 1.0) : PROJECTION_MATRIX * v;
}

float oval(vec2 p, vec2 c, vec2 r) { vec2 d = (p - c) / r; return 1.0 - dot(d, d); }

float mark(vec2 p) {
	if (k.y < 0.5) return max(oval(p, vec2(0.05, -0.34), vec2(0.60, 0.58)), oval(p, vec2(-0.02, 0.58), vec2(0.46, 0.36)));
	if (k.y < 1.5) return 1.0 - p.x * p.x * 1.6;
	float a = oval(p, vec2(0.0, 0.30), vec2(0.56, 0.44));
	a = max(a, max(oval(p, vec2(-0.62, -0.20), vec2(0.22, 0.28)), oval(p, vec2(0.62, -0.20), vec2(0.22, 0.28))));
	return max(a, max(oval(p, vec2(-0.24, -0.56), vec2(0.22, 0.30)), oval(p, vec2(0.24, -0.56), vec2(0.22, 0.30))));
}

void fragment() {
	float m = mark(q); float e = mark(q - sun * vec2(0.16, 0.10)); float w = fwidth(m) + 0.10;
	float hole = smoothstep(0.0, w, m); float rim = smoothstep(0.0, w, mark(q * 0.80)) - hole;
	float deep = hole * mix(0.52, 1.0, smoothstep(0.55, -0.1, e));
	vec3 dark = mix(g_shade_col.rgb, g_sun_col.rgb, 0.16) * vec3(0.78, 0.84, 0.99); vec3 lightc = g_sun_col.rgb;
	float a = clamp(deep * 0.62 + rim * 0.25, 0.0, 1.0) * k.w; vec3 col = mix(lightc, dark, clamp(hole, 0.0, 1.0));
	ALBEDO = grade(fog_only(col, wp, CAMERA_POSITION_WORLD)) * a; ALPHA = a;
}
