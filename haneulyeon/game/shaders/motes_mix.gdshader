shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "res://shaders/motes.gdshaderinc"
void fragment() {
	vec4 c = mote(UV); vec3 dim = mix(vec3(1.0), g_shade_col.rgb, g_night * 0.8);
	if (shape == 3) {        // dust and snow stand in the same light as the ground they come from
		float l = clamp(dot(c.rgb - col.rgb, vec3(1.0)) / max(dot(core.rgb - col.rgb, vec3(1.0)), 0.001), 0.0, 1.0);
		c.rgb = mix(col.rgb * (mix(g_shade_col.rgb, g_sun_col.rgb, 0.50) + g_amb_col.rgb * 0.30), mix(col.rgb, core.rgb, 0.5) * (g_sun_col.rgb + g_amb_col.rgb * 0.25), l); dim = vec3(1.0);
	}
	ALBEDO = c.rgb * dim; ALPHA = c.a;
}
