shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "res://shaders/fx.gdshaderinc"
// coloured light: covers part of what is behind, so it keeps its hue against a bright sky
void fragment() { vec4 c = fx(UV, CAMERA_POSITION_WORLD); ALBEDO = c.rgb * c.a; ALPHA = c.a * mix(0.72, 0.38, g_night); }
