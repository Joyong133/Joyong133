shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_add;
#include "common.gdshaderinc"
varying vec3 wp; varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = mat3(MODEL_MATRIX) * NORMAL; POSITION = zout(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
void fragment() { vec3 v = wp - CAMERA_POSITION_WORLD; float dist = length(v); vec3 d = v / dist; vec3 n = normalize(wn); float c = abs(dot(d, n)); float fr = 0.05 + 0.95 * pow(1.0 - c, 5.0); vec3 col = sky_cheap(reflect(d, n)) * fr + (sky_amb + sun_col * 0.25) * 0.030 * (0.7 + 0.6 * vnoise(UV * vec2(3.0, 9.0))); ALBEDO = tonemap(col) * exp(-dist * 0.003); ALPHA = 1.0; }
