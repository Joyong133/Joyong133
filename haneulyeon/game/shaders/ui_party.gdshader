shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
// the whole party list in one quad: portrait, health, energy
uniform sampler2D faces : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D atlas : filter_linear_mipmap_anisotropic, repeat_disable;
uniform int count = 1;
uniform int cur = 0;
uniform vec4 row[5];                     // face index, health, energy, element
uniform vec3 cols[5];
uniform float alpha = 1.0;
uniform float clock = 0.0;
uniform float aspect = 2.4;              // width of a row / height
float seg(vec2 p, float a, float b, float r) { p.x -= clamp(p.x, a, b); return length(p) - r; }
void fragment() {
	float y = UV.y * 5.0; int i = int(y); if (i >= count) discard;
	vec4 R = row[i]; vec2 p = vec2(UV.x * aspect, fract(y)); bool on = i == cur; vec3 el = cols[int(R.w + 0.1)]; float dead = step(R.y, 0.001);
	float w = fwidth(p.x) * 0.9; vec4 c = vec4(0.0); vec3 gold = vec3(0.95, 0.82, 0.55); float u = p.x / aspect;
	float g = smoothstep(0.0, 0.55, u) * (1.0 - smoothstep(0.40, 0.44, abs(p.y - 0.5))); float ga = g * (on ? 0.86 : 0.42); c = vec4(mix(vec3(0.03, 0.045, 0.10), el * 0.40, on ? 0.75 * u : 0.0) * ga, ga);
	if (on) { float hl = (1.0 - smoothstep(0.010, 0.010 + w, abs(abs(p.y - 0.5) - 0.42))) * smoothstep(0.05, 0.6, u); c = mix(c, vec4(gold, 1.0), hl * 0.9); }
	vec2 o = p - vec2(aspect - 0.52, 0.5); float r = length(o); float rr = on ? 0.47 : 0.42;
	float in_ = 1.0 - smoothstep(rr - w, rr, r);
	vec4 t = textureLod(faces, vec2((mod(floor(R.x + 0.1), 5.0) + clamp(o.x / (rr * 2.0) * 0.98 + 0.5, 0.004, 0.996)) / 5.0, (floor((R.x + 0.1) / 5.0) + clamp(o.y / (rr * 2.0) * 0.98 + 0.5, 0.004, 0.996)) / 2.0), clamp(log2(fwidth(p.x) / (rr * 2.0) * 256.0), 0.0, 4.0));
	vec3 f = mix(mix(el * 0.95, el * 0.40, p.y), t.rgb, t.a); f = mix(f, vec3(dot(f, vec3(0.33))) * 0.55, dead);
	c = mix(c, vec4(f, 1.0), in_);
	float an = atan(o.x, -o.y) / 6.2831853; an = an < 0.0 ? an + 1.0 : an; float ring = smoothstep(rr - 0.062 - w, rr - 0.062, r) * in_;
	float full = step(0.999, R.z); vec3 rc = mix(vec3(0.08, 0.11, 0.20), el * (1.05 + 0.35 * full * sin(clock * 4.0 + float(i))), step(an, R.z)); c = mix(c, vec4(rc, 1.0), ring);
	float rim = 1.0 - smoothstep(0.010, 0.010 + w, abs(r - rr + 0.010)); c = mix(c, vec4(on ? gold : mix(gold, vec3(0.6, 0.65, 0.78), 0.6), 1.0), rim);
	float L = 0.16, M = aspect - 1.12; vec2 q = p - vec2(0.0, 0.5); float mx = (L + M) * 0.5, hx = (M - L) * 0.5; float hd = max(abs(q.y) - 0.066, (abs(q.x - mx) - hx) * 0.75 + abs(q.y) * 0.75);
	float hb = 1.0 - smoothstep(-w, w, hd); c = mix(c, vec4(0.02, 0.035, 0.08, 1.0), hb * 0.86);
	float x = (p.x - L) / (M - L); float hc = 1.0 - smoothstep(-w, w, hd + 0.022); vec3 hp = mix(vec3(0.96, 0.38, 0.28), vec3(0.60, 0.90, 0.46), smoothstep(0.18, 0.34, R.y)) * mix(1.14, 0.84, smoothstep(-0.05, 0.05, q.y)); c = mix(c, vec4(hp, 1.0), hc * step(x, R.y));
	c = mix(c, vec4(gold, 1.0), (1.0 - smoothstep(0.006, 0.006 + w, abs(hd + 0.006))) * (on ? 0.85 : 0.45));
	ALBEDO = c.rgb * alpha; ALPHA = c.a * alpha;
}
