shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// rising wind: curling white streaks on a cylinder wall. UV.x around, UV.y up in metres / 10
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec4 col = vec4(0.92, 1.0, 0.97, 1.0);
uniform float k = 1.0;
varying vec3 wp;
varying float up;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; up = UV2.x; }
void fragment() {
	float t = g_time; float n = texture(noise, vec2(UV.x * 1.0 + UV.y * 0.22, UV.y * 0.13 - t * 0.11)).r; float n2 = texture(noise, vec2(UV.x * 3.0 + UV.y * 0.55, UV.y * 0.07 - t * 0.22)).r;
	float l = fract(UV.x * 6.0 + UV.y * 0.50 + n * 0.35); float s = smoothstep(0.10, 0.0, abs(l - 0.5)) * smoothstep(0.52, 0.66, n2);
	float s2 = smoothstep(0.045, 0.0, abs(fract(UV.x * 9.0 + UV.y * 0.62 - n * 0.3) - 0.5)) * smoothstep(0.58, 0.70, texture(noise, vec2(UV.x * 2.0 - UV.y * 0.4, UV.y * 0.09 - t * 0.31)).r);
	float a = (s * 0.55 + s2 * 0.65) * smoothstep(0.0, 0.06, up) * (1.0 - smoothstep(0.55, 1.0, up)); vec3 d = CAMERA_POSITION_WORLD - wp; a *= smoothstep(0.6, 2.5, length(d)) * (1.0 - smoothstep(110.0, 190.0, length(d)));
	a = clamp(a, 0.0, 0.85) * k; ALBEDO = mix(col.rgb, col.rgb * vec3(0.55, 0.66, 0.95), g_night * 0.6) * a; ALPHA = a;
}
