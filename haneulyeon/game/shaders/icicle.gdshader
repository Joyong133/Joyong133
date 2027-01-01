shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// a spear of clear ice: every facet has one light, the core is deep, the edges shine, old cracks run through it. UV = (side, height 0 tip .. 1 head), UV2.x = a number of the facet
#include "res://shaders/common.gdshaderinc"
uniform vec3 pale : source_color = vec3(0.95, 0.99, 1.0);
uniform vec3 mid : source_color = vec3(0.44, 0.74, 1.0);
uniform vec3 deep : source_color = vec3(0.13, 0.36, 0.84);
uniform float gleam = 1.0;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
varying vec3 w; varying vec3 n_;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; n_ = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); }
void fragment() {
	vec3 v = normalize(INV_VIEW_MATRIX[3].xyz - w); float f = clamp(dot(n_, v), 0.0, 1.0); float l = dot(n_, normalize(vec3(g_sun_dir.x, 0.55, g_sun_dir.z))) * 0.5 + 0.5;
	float n = texture(noise, vec2(UV.x * 0.9 + UV2.x * 0.37, UV.y * 0.55 + UV2.x * 0.13) + v.xy * 0.12).b; float n2 = texture(noise, vec2(UV.x * 2.6 + UV2.x, UV.y * 0.9)).r;
	float e = min(UV.x, 1.0 - UV.x); float tone = l * 0.52 + fract(UV2.x * 0.618) * 0.36 + (n - 0.44) * 0.9 - 0.10 + 0.10 * UV.y;
	vec3 c = mix(deep, mid, smoothstep(0.26, 0.58, tone)); c = mix(c, pale, smoothstep(0.62, 0.82, tone) * 0.85);
	c = mix(c, pale, smoothstep(0.075, 0.030, e) * 0.85);                                                       // the edges catch the light
	c = mix(c, pale, smoothstep(0.018, 0.004, abs(n2 - 0.47)) * 0.45);                                           // cracks
	c = mix(c, pale, pow(1.0 - f, 3.5) * 0.55); c = mix(c, pale, smoothstep(0.84, 1.0, UV.y + (n - 0.44) * 0.5) * 0.9);      // frost on the head
	vec3 day = mix(vec3(1.0), g_sun_col.rgb * 0.45 + g_shade_col.rgb * 0.35 + 0.38, 0.8); ALBEDO = toon_fog(c * day * gleam, w, INV_VIEW_MATRIX[3].xyz);
}
