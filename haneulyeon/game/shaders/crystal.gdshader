shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/crystal.gdshaderinc"
void fragment() { ALBEDO = toon_fog(crystal(UV, COLOR, CAMERA_POSITION_WORLD).rgb, wp, CAMERA_POSITION_WORLD); }
