shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
// many atlas icons in one draw: INSTANCE_CUSTOM = cell x, cell y, disc strength, alpha; COLOR = tint
uniform sampler2D atlas : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 cells = vec2(8.0, 12.0);
uniform float alpha = 1.0;
varying flat vec4 cu;
varying flat vec4 col;
void vertex() { cu = INSTANCE_CUSTOM; col = COLOR; }
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float r = length(p); float w = fwidth(r) + 0.001;
	float d = (1.0 - smoothstep(0.96 - w, 0.96, r)) * cu.z; vec4 c = vec4(vec3(0.06, 0.09, 0.17) * d, d);
	float k = (1.0 - smoothstep(0.96 - w, 0.96, r)) * smoothstep(0.84 - w, 0.84, r) * cu.z; c = mix(c, vec4(col.rgb, 1.0), k);
	vec2 q = p / mix(0.98, 0.70, step(0.01, cu.z)); float in_ = step(max(abs(q.x), abs(q.y)), 1.0);
	float l = clamp(log2(max(fwidth(UV.x), fwidth(UV.y)) * 128.0) - 0.3, 0.0, 4.0);
	vec4 t = textureLod(atlas, (floor(cu.xy + 0.1) + clamp(q * 0.5 + 0.5, 0.01, 0.99)) / cells, l); t.a *= in_;
	float s = textureLod(atlas, (floor(cu.xy + 0.1) + clamp(q * 0.47 + 0.5, 0.01, 0.99)) / cells, l + 1.2).a * in_ * 0.7 * (1.0 - cu.z); c = c * (1.0 - s) + vec4(0.02, 0.03, 0.07, 1.0) * s;
	c = c * (1.0 - t.a) + vec4(t.rgb * col.rgb, 1.0) * t.a;
	ALBEDO = c.rgb * cu.w * alpha; ALPHA = c.a * cu.w * alpha;
}
