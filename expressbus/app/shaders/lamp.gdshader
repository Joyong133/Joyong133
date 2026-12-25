shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "common.gdshaderinc"
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; POSITION = zout(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
void fragment() { vec3 v = wp - CAMERA_POSITION_WORLD; float dist = length(v); ALBEDO = tonemap(fog(mix(vec3(0.5) * sky_amb, vec3(1.0, 0.86, 0.66) * 14.0, night), v / dist, dist)); }
