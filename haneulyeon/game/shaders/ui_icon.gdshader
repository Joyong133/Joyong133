shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
// one cell of the icon atlas, optionally on a disc
uniform sampler2D atlas : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 cell = vec2(0.0);
uniform vec2 cells = vec2(8.0, 12.0);
uniform vec4 tint = vec4(1.0);
uniform vec4 disc = vec4(0.0);          // disc colour, alpha 0 = none
uniform vec4 rim = vec4(0.0);
uniform float inset = 1.0;              // icon size inside the quad
uniform float alpha = 1.0;
uniform float shadow = 0.45;
uniform float pop = 0.0;                // portraits: the head may stick out of the disc, the shoulders may not
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float r = length(p); float w = fwidth(r) + 0.001;
	vec4 c = vec4(0.0);
	float d = (1.0 - smoothstep(0.985 - w, 0.985, r)) * disc.a; c = vec4(disc.rgb * d, d);
	float k = (1.0 - smoothstep(0.985 - w, 0.985, r)) * smoothstep(0.915 - w, 0.915, r) * rim.a; c = mix(c, vec4(rim.rgb, 1.0), k);
	vec2 q = p / inset; 
	vec2 a = abs(q); float in_ = step(max(a.x, a.y), 1.0);
	vec2 u = clamp(q * 0.5 + 0.5, 0.01, 0.99); vec4 t = textureLod(atlas, (cell + u) / cells, clamp(log2(max(fwidth(UV.x), fwidth(UV.y)) * 128.0 / inset) - 0.3, 0.0, 4.0));
	vec2 u2 = clamp((q - vec2(0.03, 0.05)) * 0.5 + 0.5, 0.01, 0.99); float s = textureLod(atlas, (cell + u2) / cells, 1.5).a * shadow * in_;
	c = c * (1.0 - s) + vec4(0.02, 0.03, 0.07, 1.0) * s;
	t.a *= in_ * tint.a * mix(1.0, mix(1.0, 1.0 - smoothstep(0.93 - w, 0.93, r), step(0.0, p.y)), pop); c = c * (1.0 - t.a) + vec4(t.rgb * tint.rgb, 1.0) * t.a;
	ALBEDO = c.rgb * alpha; ALPHA = c.a * alpha;
}
