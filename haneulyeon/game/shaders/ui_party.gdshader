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
	float w = fwidth(p.x) * 0.9; vec4 c = vec4(0.0);
	float g = smoothstep(0.0, 0.5, p.x / aspect) * (1.0 - smoothstep(0.42, 0.50, abs(p.y - 0.5))); float ga = g * (on ? 0.78 : 0.40); c = vec4(mix(vec3(0.04, 0.06, 0.12), el * 0.35, on ? 0.7 : 0.0) * ga, ga);
	vec2 o = p - vec2(aspect - 0.52, 0.5); float r = length(o); float rr = on ? 0.46 : 0.41;
	float in_ = 1.0 - smoothstep(rr - w, rr, r);
	vec4 t = textureLod(faces, vec2((floor(R.x + 0.1) + clamp(o.x / (rr * 2.0) * 0.98 + 0.5, 0.004, 0.996)) / 5.0, clamp(o.y / (rr * 2.0) * 0.98 + 0.5, 0.0, 1.0)), clamp(log2(fwidth(p.x) / (rr * 2.0) * 256.0), 0.0, 4.0));
	vec3 f = mix(mix(el * 0.95, el * 0.45, p.y), t.rgb, t.a); f = mix(f, vec3(dot(f, vec3(0.33))) * 0.55, dead);
	c = mix(c, vec4(f, 1.0), in_);
	float an = atan(o.x, -o.y) / 6.2831853; an = an < 0.0 ? an + 1.0 : an; float ring = smoothstep(rr - 0.055 - w, rr - 0.055, r) * in_;
	float full = step(0.999, R.z); vec3 rc = mix(vec3(0.10, 0.13, 0.20), el * (1.0 + 0.35 * full * sin(clock * 4.0 + float(i))), step(an, R.z)); c = mix(c, vec4(rc, 1.0), ring);
	float h = seg(p - vec2(0.0, 0.5), 0.18, aspect - 1.16, 0.075); float hb = 1.0 - smoothstep(-w, w, h); c = mix(c, vec4(0.02, 0.04, 0.08, 1.0), hb * 0.8);
	float x = (p.x - 0.13) / (aspect - 1.24); float hc = 1.0 - smoothstep(-w, w, h + 0.018); c = mix(c, vec4(mix(vec3(0.95, 0.36, 0.28), vec3(0.62, 0.90, 0.45), smoothstep(0.18, 0.34, R.y)), 1.0), hc * step(x, R.y));
	ALBEDO = c.rgb * alpha; ALPHA = c.a * alpha;
}
