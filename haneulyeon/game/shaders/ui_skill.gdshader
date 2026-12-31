shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
// round skill button: icon, cooldown sweep, energy filling up like water, bright rim when ready
uniform sampler2D atlas : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 cell = vec2(0.0);
uniform vec2 cells = vec2(8.0, 9.0);
uniform vec4 col = vec4(0.3, 0.84, 0.63, 1.0);
uniform float cd = 0.0;                  // 1 = just used, 0 = ready
uniform float energy = 1.0;
uniform float ready = 1.0;
uniform float alpha = 1.0;
uniform float clock = 0.0;
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float r = length(p); float w = fwidth(r) + 0.001; float in_ = 1.0 - smoothstep(0.98 - w, 0.98, r);
	float lev = 1.0 - energy * 2.0 + 0.0; float wave = 0.035 * sin(p.x * 7.0 + clock * 3.0) * step(energy, 0.999);
	float full = step(1.0 - energy, 1.0 - UV.y + wave * 0.5);
	vec3 c = vec3(0.05, 0.07, 0.13); float a = 0.78;
	vec3 lit = col.rgb * mix(1.02, 0.62, UV.y) ;
	c = mix(c, lit, full * mix(0.45, 0.92, ready)); a = mix(a, 0.96, full);
	float an = atan(p.x, -p.y) / 6.2831853; an = an < 0.0 ? an + 1.0 : an;
	c = mix(c, c * 0.38, step(an, cd) * step(0.001, cd));
	vec2 q = p / 0.72; vec2 u = clamp(q * 0.5 + 0.5, 0.01, 0.99); vec4 t = textureLod(atlas, (cell + u) / cells, clamp(log2(max(fwidth(UV.x), fwidth(UV.y)) * 178.0) - 0.3, 0.0, 4.0)); t.a *= step(max(abs(q.x), abs(q.y)), 1.0);
	c = mix(c, t.rgb * mix(vec3(0.62, 0.66, 0.74), vec3(1.0), ready), t.a);
	float rim = smoothstep(0.88 - w, 0.88, r); c = mix(c, mix(vec3(0.75, 0.78, 0.85), vec3(1.0, 0.96, 0.84), ready), rim * mix(0.55, 1.0, ready)); a = mix(a, 1.0, rim * ready);
	float pulse = ready * step(0.999, energy) * (0.5 + 0.5 * sin(clock * 4.0)); c += col.rgb * pulse * 0.30 * smoothstep(0.55, 1.0, r);
	a *= in_; ALBEDO = c * a * alpha; ALPHA = a * alpha;
}
