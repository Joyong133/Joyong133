shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, blend_mix, cull_disabled, shadows_disabled, fog_disabled;
uniform float k = 0.0;
varying vec2 p;
void vertex() { p = VERTEX.xy; POSITION = vec4(VERTEX.xy, 0.5, 1.0); }
void fragment() { ALBEDO = vec3(0.01, 0.015, 0.03); ALPHA = smoothstep(1.25 - k * 0.75, 1.45 - k * 0.55, length(p)); }
