shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
// round skill button in a gold setting: icon, cooldown sweep, energy filling up like water; petals of light turn round it when it is ready
uniform sampler2D atlas : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 cell = vec2(0.0);
uniform vec2 cells = vec2(8.0, 12.0);
uniform vec4 col = vec4(0.3, 0.84, 0.63, 1.0);
uniform float cd = 0.0;                  // 1 = just used, 0 = ready
uniform float energy = 1.0;
uniform float ready = 1.0;
uniform float big = 0.0;                 // the great skill: petals when full
uniform float alpha = 1.0;
uniform float clock = 0.0;
void fragment() {
	vec2 p0 = UV * 2.0 - 1.0; vec2 p = p0 / 0.84; float r = length(p); float w = fwidth(r) + 0.001; float in_ = 1.0 - smoothstep(1.0 - w, 1.0, r);
	float wave = 0.035 * sin(p.x * 7.0 + clock * 3.0) * step(energy, 0.999); float y = p.y * 0.5 + 0.5;
	float full = step(1.0 - energy, 1.0 - y + wave * 0.5);
	vec3 c = mix(vec3(0.060, 0.085, 0.175), vec3(0.030, 0.042, 0.095), y); float a = 0.84;
	vec3 lit = mix(col.rgb * 1.06, col.rgb * 0.42, smoothstep(0.0, 1.0, y * 0.8 + r * 0.25));
	c = mix(c, lit, full * mix(0.45, 0.95, ready)); a = mix(a, 0.97, full);
	float edge = 1.0 - smoothstep(0.0, 0.03, abs((1.0 - y + wave * 0.5) - (1.0 - energy) - 0.0)); c += vec3(0.35) * edge * step(energy, 0.999) * step(0.02, energy);
	float an = atan(p.x, -p.y) / 6.2831853; an = an < 0.0 ? an + 1.0 : an;
	float sweep = step(an, cd) * step(0.001, cd); c = mix(c, c * 0.34, sweep);
	vec2 q = p / 0.70; vec2 u = clamp(q * 0.5 + 0.5, 0.01, 0.99); vec4 t = textureLod(atlas, (cell + u) / cells, clamp(log2(max(fwidth(UV.x), fwidth(UV.y)) * 218.0) - 0.3, 0.0, 4.0)); t.a *= step(max(abs(q.x), abs(q.y)), 1.0);
	c = mix(c, t.rgb * mix(vec3(0.60, 0.65, 0.76), vec3(1.0), ready), t.a);
	vec3 gold = mix(vec3(0.60, 0.60, 0.66), vec3(0.96, 0.84, 0.58), ready); float g2 = 0.88 + 0.24 * cos(an * 12.566 + 0.9);
	float rim = 1.0 - smoothstep(0.035, 0.035 + w, abs(r - 0.955)); c = mix(c, gold * g2, rim * mix(0.75, 1.0, ready)); a = mix(a, 1.0, rim);
	float hair = 1.0 - smoothstep(0.008, 0.008 + w, abs(r - 0.865)); c = mix(c, gold, hair * 0.45);
	if (cd > 0.001) { float hand = (1.0 - smoothstep(0.012, 0.012 + w, abs(r - 0.955))) * sweep; c = mix(c, vec3(1.0), hand * 0.5); }
	a *= in_; vec3 o = c * a;
	float R = length(p0); float th = atan(p0.x, -p0.y); float on = ready * big * step(0.999, energy);
	float pet = pow(abs(cos(th * 4.0 - clock * 0.7)), 3.0); float tip = 0.86 + 0.11 * pet; float glowr = (1.0 - smoothstep(tip - 0.03, tip + 0.01, R)) * (1.0 - in_) * on; o += mix(col.rgb, vec3(1.0, 0.93, 0.74), 0.55) * glowr * (0.55 + 0.35 * sin(clock * 4.0)); a = max(a, glowr * 0.5);
	o += col.rgb * on * (0.5 + 0.5 * sin(clock * 4.0)) * 0.26 * smoothstep(0.45, 1.0, r) * in_;
	ALBEDO = o * alpha; ALPHA = a * alpha;
}
