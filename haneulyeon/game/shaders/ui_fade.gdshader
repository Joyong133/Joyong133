shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled;
uniform vec4 col = vec4(0.0, 0.0, 0.0, 1.0);
void vertex() { POSITION = vec4(VERTEX.xy, 1.0, 1.0); }
void fragment() { ALBEDO = col.rgb; ALPHA = col.a; }
