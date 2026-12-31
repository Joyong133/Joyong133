shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled;
// the disc of five elements: outer circle feeds (sangsaeng), inner star overcomes (sanggeuk)
uniform int pick = 0;
uniform float alpha = 1.0;
uniform float clock = 0.0;
uniform vec3 cols[5];
float seg(vec2 p, vec2 a, vec2 b) { vec2 q = p - a, d = b - a; return length(q - d * clamp(dot(q, d) / dot(d, d), 0.0, 1.0)); }
void fragment() {
	vec2 p = (UV * 2.0 - 1.0) * vec2(1.0, -1.0); float r = length(p); float w = fwidth(r) + 0.001;
	float d = 1.0 - smoothstep(0.97 - w, 0.97, r); vec3 c = mix(vec3(0.05, 0.07, 0.15), vec3(0.10, 0.13, 0.24), 1.0 - r); float a = 0.80 * d;
	float l = 1.0 - smoothstep(0.004, 0.004 + w, abs(r - 0.955)); c = mix(c, vec3(0.95, 0.82, 0.52), l * 0.9); a = max(a, l * d);
	l = (1.0 - smoothstep(0.002, 0.002 + w, abs(r - 0.925))) * 0.45; c = mix(c, vec3(0.95, 0.82, 0.52), l);
	float an = atan(p.x, p.y); float R = 0.66;
	// feeding arcs, clockwise, moving dashes
	float s = an / 1.2566371; float i = floor(s + 5.0); int k = int(mod(i, 5.0)); float f = fract(s + 5.0);
	float arc = (1.0 - smoothstep(0.010, 0.010 + w, abs(r - R))) * step(0.24, f) * step(f, 0.76);
	bool on = k == pick; float dash = on ? step(0.35, fract(f * 9.0 - clock * 1.6)) : 1.0; vec3 g = mix(cols[k], cols[(k + 1) % 5], smoothstep(0.2, 0.8, f)); c = mix(c, on ? g * 1.15 : vec3(0.55, 0.60, 0.72), arc * dash * (on ? 1.0 : 0.40)); a = max(a, arc * dash * (on ? 1.0 : 0.4) * d);
	float ha = (1.0 + float(k)) * 1.2566371 - 0.33; vec2 h = vec2(sin(ha), cos(ha)) * R; vec2 t = vec2(cos(ha), -sin(ha)); vec2 q = p - h; float x = dot(q, t), y = dot(q, vec2(-t.y, t.x)); float tip = step(-0.045, x) * (1.0 - smoothstep(0.0, w * 1.5, abs(y) - (0.030 - x) * 0.62)) * step(x, 0.03);
	c = mix(c, on ? cols[(k + 1) % 5] * 1.15 : vec3(0.55, 0.60, 0.72), tip * (on ? 1.0 : 0.45)); a = max(a, tip * (on ? 1.0 : 0.45));
	// the star
	for (int j = 0; j < 5; j++) {
		float a0 = float(j) * 1.2566371, a1 = float((j + 2) % 5) * 1.2566371; vec2 A = vec2(sin(a0), cos(a0)) * R, B = vec2(sin(a1), cos(a1)) * R; vec2 u = normalize(B - A); A += u * 0.24; B -= u * 0.24;
		float e = seg(p, A, B); bool o = j == pick; float z = (1.0 - smoothstep(o ? 0.007 : 0.003, (o ? 0.007 : 0.003) + w, e)); c = mix(c, o ? vec3(1.0, 0.52, 0.42) : vec3(0.55, 0.60, 0.72), z * (o ? 1.0 : 0.28));
		if (o) { vec2 qq = p - B; float xx = dot(qq, u), yy = dot(qq, vec2(-u.y, u.x)); float tt = step(-0.05, xx) * (1.0 - smoothstep(0.0, w * 1.5, abs(yy) - (0.02 - xx) * 0.55)) * step(xx, 0.02); c = mix(c, vec3(1.0, 0.52, 0.42), tt); }
	}
	float m = 1.0 - smoothstep(0.245 - w, 0.245, r); c = mix(c, vec3(0.04, 0.055, 0.115), m); l = 1.0 - smoothstep(0.003, 0.003 + w, abs(r - 0.245)); c = mix(c, mix(vec3(0.95, 0.82, 0.52), cols[pick], 0.6), l);
	ALBEDO = c * a * alpha; ALPHA = a * alpha;
}
