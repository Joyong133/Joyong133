shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, depth_draw_never, shadows_disabled, blend_mul;
uniform float a = 1.0;
void vertex() { vec4 p = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0); p.z = p.w * 0.9; POSITION = p; }
void fragment() { ALBEDO = vec3(1.0 - a); ALPHA = 1.0; }
