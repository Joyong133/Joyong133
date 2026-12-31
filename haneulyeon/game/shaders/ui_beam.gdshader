shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, blend_premul_alpha, shadows_disabled;
varying float z;
void vertex() { z = 0.5 - VERTEX.z; }
void fragment() { float a = 0.85 * (1.0 - z * 0.55) * smoothstep(0.0, 0.06, z); ALBEDO = vec3(1.0, 0.90, 0.66) * a; ALPHA = a; }
