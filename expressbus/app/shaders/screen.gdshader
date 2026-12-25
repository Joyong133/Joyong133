shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "cabin_common.gdshaderinc"
// tablet / television glass: emissive picture + cabin reflection
uniform sampler2D tex : source_color, filter_linear, repeat_disable;
uniform float level = 1.0; uniform float gloss = 1.0;
varying vec3 wp; varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); POSITION = zin(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
void fragment() { vec3 d = normalize(wp - CAMERA_POSITION_WORLD); vec3 r = reflect(d, wn); vec4 pr = env_probe(wp, r, 2.0); float fr = 0.04 + 0.5 * pow(1.0 - abs(dot(d, wn)), 5.0); vec3 c = tonemap(mix(sky_cheap(r) * 0.8, probe_light(pr.rgb) * cab_gain, pr.a) * fr); ALBEDO = texture(tex, UV).rgb * level * mix(0.92, 0.42, night) + c * gloss; }
