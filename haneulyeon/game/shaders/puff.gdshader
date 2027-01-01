shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, blend_premul_alpha;
#include "res://shaders/common.gdshaderinc"
// Smoke and steam that rises for ever: every quad is one puff that is born, swells, leans with the wind and dies. Basis of the instance = size, height of the column, width of the source. CUSTOM = phase, speed, strength, seed
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec2 lean = vec2(0.34, 0.14);
varying vec2 q;
varying flat vec4 c;
varying flat vec3 w;
varying flat vec2 at;
varying flat float age;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float size = length(MODEL_MATRIX[0].xyz); float H = length(MODEL_MATRIX[1].xyz); float wide = length(MODEL_MATRIX[2].xyz);
	vec4 k = INSTANCE_CUSTOM; float cyc = g_time * k.y + k.x; float t = fract(cyc); float n = floor(cyc) * 1.37 + k.w * 91.7; age = t;
	vec2 j = fract(sin(vec2(n * 12.9898, n * 78.233)) * 43758.5453) * 2.0 - 1.0; at = j;
	vec3 p = o + vec3(j.x, 0.0, j.y) * wide; float e = 1.0 - pow(1.0 - t, 1.6);
	p.y += H * e; p.xz += lean * H * t * t + vec2(sin(t * 5.0 + j.x * 6.0), cos(t * 4.3 + j.y * 6.0)) * size * 0.35 * t;
	float s = size * mix(0.40, 1.75, sqrt(t)) * (0.8 + 0.3 * j.y); q = UV * 2.0 - 1.0;
	vec4 vp = VIEW_MATRIX * vec4(p, 1.0); float d = length(vp.xyz);
	float al = k.z * smoothstep(0.0, 0.10, t) * pow(1.0 - t, 1.25) * smoothstep(1.2, 4.5, d - s) * (1.0 - smoothstep(190.0, 280.0, d));
	c = vec4(COLOR.rgb, al * COLOR.a); w = p; float r = n * 2.4 + t * j.x * 1.4; vp.xy += mat2(vec2(cos(r), sin(r)), vec2(-sin(r), cos(r))) * q * s;
	POSITION = al < 0.004 ? vec4(2.0, 2.0, 2.0, 1.0) : PROJECTION_MATRIX * vp;
}

void fragment() {
	float d = length(q); float n = texture(noise, q * 0.21 + at * 3.1 + age * 0.12).r * 0.6 + texture(noise, q * 0.47 - at * 1.7).a * 0.4;
	float body = d + (0.5 - n) * 1.9; float a = smoothstep(0.92, 0.50, body); a *= smoothstep(1.0, 0.82, d) * c.a;
	float lit = smoothstep(0.34, 0.66, n + (0.5 - body) * 0.35);
	vec3 col = mix(g_shade_col.rgb * 0.9 + g_amb_col.rgb * 0.7, g_sun_col.rgb, 0.25 + 0.65 * lit) * c.rgb;
	ALBEDO = fog_only(col, w, CAMERA_POSITION_WORLD) * a; ALPHA = a;
}
