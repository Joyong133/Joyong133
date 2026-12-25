shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_add;
#include "common.gdshaderinc"
varying vec3 c; varying float k;
void vertex() { vec3 o = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; vec3 v = o - CAMERA_POSITION_WORLD; float d = length(v); vec3 f = v / d; vec3 r = normalize(cross(f, vec3(0.0, 1.0, 0.0))); vec3 u = cross(r, f); float on = smoothstep(0.12, 0.35, night); float sz = UV2.x * (0.9 + d * 0.0065) * on; vec2 q = UV * 2.0 - 1.0; o += (r * q.x + u * q.y) * sz - f * 0.3; c = COLOR.rgb * COLOR.a; k = exp(-d * (0.00025 + fog_dens * 2.0)) * on; POSITION = zout(PROJECTION_MATRIX * VIEW_MATRIX * vec4(o, 1.0)); }
void fragment() { vec2 q = UV * 2.0 - 1.0; float r = length(q); if (r > 1.0) discard; float core = smoothstep(0.16, 0.05, r); float h = pow(1.0 - r, 3.0) * 0.30; ALBEDO = (mix(c, vec3(1.0), 0.6) * core + c * h) * k; ALPHA = 1.0; }
