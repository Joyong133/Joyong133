shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, blend_mix, depth_draw_never;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/crystal.gdshaderinc"
// the same ice, thin enough to see who sleeps in it
void fragment() { vec4 c = crystal(UV, COLOR, CAMERA_POSITION_WORLD); ALBEDO = toon_fog(c.rgb, wp, CAMERA_POSITION_WORLD); ALPHA = c.a; }
