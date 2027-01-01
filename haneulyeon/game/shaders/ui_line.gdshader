shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
// a gold hairline that fades towards the right
uniform float alpha = 1.0;
uniform vec4 col = vec4(0.94, 0.81, 0.54, 0.75);
void fragment() {
	float w = fwidth(UV.y); float l = 1.0 - smoothstep(0.07, 0.07 + w, abs(UV.y - 0.5)); float k = l * col.a * (1.0 - UV.x) * alpha; ALBEDO = col.rgb * k; ALPHA = k;
}
