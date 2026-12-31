shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "res://shaders/motes.gdshaderinc"
void fragment() { vec4 c = mote(UV); ALBEDO = c.rgb * mix(vec3(1.0), g_shade_col.rgb, g_night * 0.8); ALPHA = c.a; }
