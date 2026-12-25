shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_mix;
#include "common.gdshaderinc"
varying vec3 wp; varying float al;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; vec3 dr = normalize(mat3(MODEL_MATRIX) * NORMAL); vec3 v = wp - CAMERA_POSITION_WORLD; float dist = length(v); float px = dist * 0.0011; float w = max(0.022, px); al = 0.022 / w * 1.6; wp += normalize(cross(dr, v)) * UV2.x * w; POSITION = zout(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
void fragment() { vec3 v = wp - CAMERA_POSITION_WORLD; float dist = length(v); ALBEDO = tonemap(fog(vec3(0.03) * (sky_amb + sun_col * 0.3), v / dist, dist)); ALPHA = clamp(al, 0.0, 1.0) * 0.9 * smoothstep(2600.0, 1200.0, dist); }
