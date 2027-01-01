shader_type spatial;
render_mode unshaded, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// Stream of fire. UV2 = direction of the flow on the ground (x, z), about one metre per second; UV.x = across. The disc in the crater has no direction and turns in itself.
uniform sampler2DArray tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float speed = 0.55;
uniform float shore = 1.0;            // 1: the edges of the stream are crusted
varying vec3 wp;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w.y += 0.05 * sin(w.x * 1.1 + g_time * 0.9) * sin(w.z * 0.9 - g_time * 0.7);
	wp = w;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}

void fragment() {
	float n = texture(noise, wp.xz * 0.021 + g_time * 0.004).a;
	vec2 dir = UV2 * shore + (1.0 - shore) * 0.25 * vec2(sin(wp.z * 0.11 + n * 5.0), cos(wp.x * 0.11 + n * 5.0));
	float t = g_time * 0.11 + n * 0.6;
	float a = fract(t); float b = fract(t + 0.5);
	float k = abs(a * 2.0 - 1.0);
	float reach = speed / 0.11;
	vec2 p = wp.xz * 0.17;
	vec3 c = mix(texture(tex, vec3(p - dir * 0.17 * reach * a, 29.0)).rgb, texture(tex, vec3(p + 0.37 - dir * 0.17 * reach * b, 29.0)).rgb, k);
	float heat = smoothstep(0.30, 0.78, c.r);
	float beat = 0.80 + 0.20 * sin(g_time * 1.3 + n * 12.0);
	float core = texture(noise, wp.xz * 0.045 - dir * g_time * 0.045 * speed).a;             // wide hot places that wander
	heat = clamp(heat + smoothstep(0.50, 0.78, core) * 0.85, 0.0, 1.35) * beat;
	float edge = shore * (1.0 - smoothstep(0.02, 0.20, UV.x) * smoothstep(0.98, 0.80, UV.x));
	heat *= 1.0 - 0.75 * edge;
	vec3 dark = c * vec3(0.72, 0.62, 0.66);
	vec3 hot = mix(vec3(0.86, 0.17, 0.04), vec3(1.0, 0.72, 0.24), smoothstep(0.35, 1.05, heat));
	hot = mix(hot, vec3(1.0, 0.95, 0.66), smoothstep(1.0, 1.3, heat));
	vec3 col = mix(dark, hot, smoothstep(0.12, 0.60, heat));
	ALBEDO = mix(col, toon_fog(col, wp, CAMERA_POSITION_WORLD), 0.7);
}
